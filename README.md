# Matchlab — AI Resume Screener & Feedback

Matchlab compares a PDF or DOCX resume with a job description, returns a realistic
match score from 0–100, identifies missing keywords, and suggests focused,
truthful resume improvements.

> This submission was completed independently. The original assignment describes
> a five-person workflow; collaborator, multi-account commit, and external PR-review
> evidence require a mentor-approved solo-work exception.

## Features

- PDF and DOCX resume upload with text extraction
- OCR fallback for image-only/scanned PDFs
- Job title, pasted description, or uploaded (`.txt`, `.pdf`, `.docx`) job description
- Gemini analysis constrained to a strict JSON schema
- Pydantic validation for scores, keywords, suggestions, and unexpected fields
- Up to three attempts when the model returns malformed or invalid JSON
- Responsive Next.js results interface with loading and error states
- 10 MB upload limit and no persistent file storage
- Interactive API documentation through FastAPI
- Unit tests for extraction, validation, retry behavior, and health status

## Tech stack

| Layer | Technology |
| --- | --- |
| Frontend | Next.js 15, React 19, TypeScript, CSS |
| Backend | FastAPI, Python 3.12+, Pydantic |
| AI | Google Gemini through the supported Google GenAI SDK |
| Extraction | pdfplumber, python-docx |
| OCR | pypdfium2, Tesseract, pytesseract |
| Deployment | Docker-ready backend |

## Project structure

```text
.
├── frontend/
│   ├── app/
│   │   ├── globals.css
│   │   ├── layout.tsx
│   │   └── page.tsx
│   ├── .env.local.example
│   └── package.json
├── docs/
│   └── SOCIAL_POSTS.md
├── main.py
├── test.py
├── requirements.txt
├── Dockerfile
└── .env.example
```

## Local setup

### Prerequisites

- Python 3.12 or later
- Node.js 20 or later
- A Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)
- Tesseract OCR (only required for scanned PDFs)

Install Tesseract on macOS:

```bash
brew install tesseract
```

On Ubuntu/Debian:

```bash
sudo apt-get install tesseract-ocr
```

### 1. Backend

From the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Replace `your_gemini_api_key_here` in `.env` with a real key. Never commit `.env`.

Start the API:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Useful URLs:

- API health: <http://localhost:8000/api/health>
- Swagger documentation: <http://localhost:8000/docs>

### 2. Frontend

In a second terminal:

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

Open <http://localhost:3000>.

## Environment variables

Backend `.env`:

| Variable | Required | Default |
| --- | --- | --- |
| `GEMINI_API_KEY` | Yes | None |
| `GEMINI_MODEL` | No | `gemini-3.1-flash-lite` |
| `ALLOWED_ORIGINS` | No | Local frontend origins |

Frontend `.env.local`:

| Variable | Required | Default |
| --- | --- | --- |
| `NEXT_PUBLIC_API_URL` | No | `http://localhost:8000` |

## API

### `POST /api/scan`

Multipart form fields:

- `resume`: required PDF or DOCX
- `job_description`: pasted job-description text
- `job_description_file`: alternative TXT, PDF, or DOCX job description

Use either `job_description` or `job_description_file`.

Example response:

```json
{
  "match_score": 78,
  "missing_keywords": ["Redis", "Terraform"],
  "suggestions": [
    "Quantify the reliability improvement achieved by your API work.",
    "Mention Terraform only if you have genuine hands-on experience."
  ]
}
```

### `POST /api/demo`

Accepts `job_description` as a multipart form field and analyzes a built-in sample
resume. The frontend’s “Try the sample” action uses this endpoint.

## Tests and production build

Run backend tests:

```bash
python -m unittest -v test.py
```

Check the frontend production build:

```bash
cd frontend
npm run build
```

## Docker backend

The Docker image includes Tesseract:

```bash
docker build -t matchlab-api .
docker run --env-file .env -p 8000:8000 matchlab-api
```

## Privacy and responsible use

- Uploaded files are processed in memory and are not saved by the application.
- Resume suggestions must remain truthful; the prompt explicitly prohibits
  inventing experience.
- The score is AI guidance, not a hiring decision or a guarantee of selection.
- For production use, add authentication, rate limiting, malware scanning, and a
  formal data-retention policy.

## Solo developer role

| Role | Responsibility |
| --- | --- |
| Product and UX | Requirements, user flow, responsive interface |
| Frontend developer | Next.js implementation and API integration |
| Backend developer | FastAPI endpoints, extraction, OCR, validation |
| AI engineer | Gemini prompt, JSON constraint, retry strategy |
| QA and documentation | Tests, setup guide, demo and submission material |

## Submission material

- Product screenshots should be placed in `docs/screenshots/`.
- Ten ready-to-customize social captions are in
  [`docs/SOCIAL_POSTS.md`](docs/SOCIAL_POSTS.md).
- Git collaborator, branch, commit, and PR screenshots are intentionally not
  fabricated and remain outside this solo implementation.
