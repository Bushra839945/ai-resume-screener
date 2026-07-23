import asyncio
import io
import json
import logging
import os
import re
from pathlib import Path
from typing import Optional

import pdfplumber
from docx import Document
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MAX_FILE_SIZE = 10 * 1024 * 1024
SUPPORTED_RESUME_EXTENSIONS = {".pdf", ".docx"}
SUPPORTED_JD_EXTENSIONS = {".txt", ".pdf", ".docx"}

app = FastAPI(
    title="AI Resume Screener API",
    description="Score resumes against job descriptions using Gemini.",
    version="2.0.0",
)

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class AnalysisResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    match_score: int = Field(ge=0, le=100)
    missing_keywords: list[str] = Field(default_factory=list, max_length=30)
    suggestions: list[str] = Field(default_factory=list, min_length=1, max_length=12)

    @field_validator("missing_keywords", "suggestions")
    @classmethod
    def clean_list_items(cls, values: list[str]) -> list[str]:
        cleaned = [value.strip() for value in values if value and value.strip()]
        if len(cleaned) != len(values):
            raise ValueError("List values must be non-empty strings")
        return cleaned


class HealthResponse(BaseModel):
    status: str
    version: str


class ExtractionError(ValueError):
    """Raised when an uploaded document cannot be converted to text."""


@app.get("/api/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    return HealthResponse(status="healthy", version="2.0.0")


async def read_upload(upload: UploadFile) -> bytes:
    contents = await upload.read(MAX_FILE_SIZE + 1)
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File must be 10 MB or smaller")
    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")
    return contents


def ocr_pdf(pdf_bytes: bytes) -> str:
    """OCR an image-only PDF. Tesseract must be installed on the host."""
    try:
        import pypdfium2 as pdfium
        import pytesseract

        document = pdfium.PdfDocument(pdf_bytes)
        pages: list[str] = []
        for page in document:
            image = page.render(scale=2.2).to_pil()
            pages.append(pytesseract.image_to_string(image))
        return "\n".join(pages).strip()
    except Exception as exc:
        logger.warning("OCR fallback failed: %s", exc)
        raise ExtractionError(
            "This PDF appears to be scanned and OCR is unavailable. "
            "Install Tesseract or upload a text-based PDF/DOCX."
        ) from exc


def extract_pdf_text(contents: bytes) -> str:
    try:
        with pdfplumber.open(io.BytesIO(contents)) as pdf:
            text = "\n".join(page.extract_text() or "" for page in pdf.pages).strip()
    except Exception as exc:
        raise ExtractionError("The uploaded PDF is invalid or corrupted") from exc

    if len(re.sub(r"\s+", "", text)) < 20:
        text = ocr_pdf(contents)
    return text


def extract_docx_text(contents: bytes) -> str:
    try:
        document = Document(io.BytesIO(contents))
        paragraphs = [paragraph.text for paragraph in document.paragraphs]
        table_cells = [
            cell.text
            for table in document.tables
            for row in table.rows
            for cell in row.cells
        ]
        return "\n".join(paragraphs + table_cells).strip()
    except Exception as exc:
        raise ExtractionError("The uploaded DOCX is invalid or corrupted") from exc


def extract_text(contents: bytes, filename: str, allowed: set[str]) -> str:
    extension = Path(filename or "").suffix.lower()
    if extension not in allowed:
        supported = ", ".join(sorted(allowed))
        raise HTTPException(
            status_code=415, detail=f"Unsupported file type. Use: {supported}"
        )

    try:
        if extension == ".pdf":
            text = extract_pdf_text(contents)
        elif extension == ".docx":
            text = extract_docx_text(contents)
        else:
            text = contents.decode("utf-8-sig").strip()
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=400, detail="Text file must use UTF-8") from exc
    except ExtractionError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    if not text.strip():
        raise HTTPException(status_code=422, detail="No readable text found in the file")
    return text


def build_prompt(resume_text: str, job_description: str) -> str:
    return f"""
You are an expert resume reviewer. Compare the resume with the job description.

Evaluate relevant skills, tools, experience, responsibilities, and terminology.
If the user provided only a job title, compare the resume against common,
widely accepted expectations for that role and do not assume a specific employer.
Give a realistic match score from 0 to 100. Missing keywords must be important
terms from the job description that are absent from the resume. Suggestions must
be specific, truthful rewrites or improvements; never invent experience.

Return ONLY one JSON object with exactly this schema:
{{
  "match_score": 0,
  "missing_keywords": ["keyword"],
  "suggestions": ["specific improvement"]
}}

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}
""".strip()


def parse_analysis(text: str) -> AnalysisResult:
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise ValueError("Model response did not contain a JSON object")
    payload = json.loads(cleaned[start : end + 1])
    return AnalysisResult.model_validate(payload)


async def generate_llm_content(prompt: str) -> str:
    from google import genai
    from google.genai import types

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        raise HTTPException(status_code=503, detail="Gemini API key is not configured")

    def generate() -> str:
        client = genai.Client(api_key=api_key)
        model_name = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.2,
                response_mime_type="application/json",
                response_schema={
                    "type": "object",
                    "properties": {
                        "match_score": {
                            "type": "integer",
                            "minimum": 0,
                            "maximum": 100,
                        },
                        "missing_keywords": {
                            "type": "array",
                            "items": {"type": "string"},
                            "maxItems": 30,
                        },
                        "suggestions": {
                            "type": "array",
                            "items": {"type": "string"},
                            "minItems": 1,
                            "maxItems": 12,
                        },
                    },
                    "required": [
                        "match_score",
                        "missing_keywords",
                        "suggestions",
                    ],
                },
            ),
        )
        return response.text or ""

    try:
        return await asyncio.to_thread(generate)
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Gemini request failed")
        if getattr(exc, "code", None) == 429:
            raise HTTPException(
                status_code=429,
                detail=(
                    "Gemini quota is exhausted for this API key. "
                    "Check the project quota or billing in Google AI Studio."
                ),
            ) from exc
        raise HTTPException(status_code=502, detail="Gemini request failed") from exc


async def call_llm_with_retry(
    resume_text: str, job_description: str, max_retries: int = 3
) -> AnalysisResult:
    prompt = build_prompt(resume_text, job_description)
    last_error: Exception | None = None

    for attempt in range(1, max_retries + 1):
        response_text = await generate_llm_content(prompt)
        try:
            return parse_analysis(response_text)
        except (json.JSONDecodeError, ValidationError, ValueError, TypeError) as exc:
            last_error = exc
            logger.warning(
                "Invalid model output on attempt %s/%s: %s",
                attempt,
                max_retries,
                exc,
            )
            if attempt < max_retries:
                prompt += (
                    "\n\nYour previous response was invalid. Return only valid JSON "
                    "matching the exact schema, with a score from 0 to 100."
                )

    raise HTTPException(
        status_code=502,
        detail="The AI returned an invalid response after three attempts",
    ) from last_error


@app.post("/api/scan", response_model=AnalysisResult)
async def scan_resume(
    resume: UploadFile = File(...),
    job_description: Optional[str] = Form(default=None),
    job_description_file: Optional[UploadFile] = File(default=None),
) -> AnalysisResult:
    resume_contents = await read_upload(resume)
    resume_text = extract_text(
        resume_contents, resume.filename or "", SUPPORTED_RESUME_EXTENSIONS
    )

    pasted_description = (job_description or "").strip()
    uploaded_description = ""
    if job_description_file and job_description_file.filename:
        jd_contents = await read_upload(job_description_file)
        uploaded_description = extract_text(
            jd_contents,
            job_description_file.filename,
            SUPPORTED_JD_EXTENSIONS,
        )

    description = pasted_description or uploaded_description
    if not description:
        raise HTTPException(
            status_code=400,
            detail="Paste a job description or upload a TXT, PDF, or DOCX file",
        )
    return await call_llm_with_retry(resume_text, description)


@app.post("/api/demo", response_model=AnalysisResult)
async def demo_scan(job_description: str = Form(...)) -> AnalysisResult:
    if not job_description.strip():
        raise HTTPException(
            status_code=400, detail="Enter a job title or job description"
        )
    sample_resume = """
John Doe
Senior Software Engineer

EXPERIENCE
Senior Software Engineer, Tech Corp, 2020–Present
- Led a team of five developers delivering customer-facing services.
- Implemented a microservices architecture on AWS.

SKILLS
Python, JavaScript, TypeScript, Java, Docker, Kubernetes, Git, AWS
""".strip()
    return await call_llm_with_retry(sample_resume, job_description.strip())


@app.get("/")
async def root() -> dict:
    return {
        "message": "AI Resume Screener API",
        "version": "2.0.0",
        "docs": "/docs",
        "health": "/api/health",
    }
