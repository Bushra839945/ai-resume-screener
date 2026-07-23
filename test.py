import asyncio
import io
import json
import unittest
from unittest.mock import AsyncMock, patch

from docx import Document
from fastapi import HTTPException
from pydantic import ValidationError

import main


class AnalysisValidationTests(unittest.TestCase):
    def test_valid_analysis(self):
        result = main.parse_analysis(
            '```json\n{"match_score": 84, "missing_keywords": ["Redis"], '
            '"suggestions": ["Add measurable API performance results."]}\n```'
        )
        self.assertEqual(result.match_score, 84)
        self.assertEqual(result.missing_keywords, ["Redis"])

    def test_rejects_out_of_range_score(self):
        with self.assertRaises(ValidationError):
            main.parse_analysis(
                json.dumps(
                    {
                        "match_score": 120,
                        "missing_keywords": [],
                        "suggestions": ["Clarify impact."],
                    }
                )
            )

    def test_rejects_extra_fields(self):
        with self.assertRaises(ValidationError):
            main.parse_analysis(
                json.dumps(
                    {
                        "match_score": 50,
                        "missing_keywords": [],
                        "suggestions": ["Clarify impact."],
                        "summary": "Unexpected",
                    }
                )
            )


class ExtractionTests(unittest.TestCase):
    def test_extracts_docx_paragraphs_and_tables(self):
        document = Document()
        document.add_paragraph("Python developer with FastAPI experience")
        table = document.add_table(rows=1, cols=1)
        table.cell(0, 0).text = "Docker and AWS"
        buffer = io.BytesIO()
        document.save(buffer)

        text = main.extract_docx_text(buffer.getvalue())
        self.assertIn("FastAPI", text)
        self.assertIn("Docker", text)

    def test_rejects_unsupported_resume_type(self):
        with self.assertRaises(HTTPException) as context:
            main.extract_text(b"hello", "resume.txt", {".pdf", ".docx"})
        self.assertEqual(context.exception.status_code, 415)


class RetryTests(unittest.IsolatedAsyncioTestCase):
    async def test_retries_invalid_json(self):
        responses = [
            "not json",
            json.dumps(
                {
                    "match_score": 76,
                    "missing_keywords": ["Terraform"],
                    "suggestions": ["Quantify cloud infrastructure outcomes."],
                }
            ),
        ]
        with patch(
            "main.generate_llm_content",
            new=AsyncMock(side_effect=responses),
        ) as generate:
            result = await main.call_llm_with_retry("resume text", "job text")
        self.assertEqual(result.match_score, 76)
        self.assertEqual(generate.await_count, 2)

    async def test_fails_after_three_invalid_responses(self):
        with patch(
            "main.generate_llm_content",
            new=AsyncMock(return_value="invalid"),
        ) as generate:
            with self.assertRaises(HTTPException) as context:
                await main.call_llm_with_retry("resume text", "job text")
        self.assertEqual(context.exception.status_code, 502)
        self.assertEqual(generate.await_count, 3)


class HealthTests(unittest.TestCase):
    def test_health(self):
        response = asyncio.run(main.health_check())
        self.assertEqual(response.status, "healthy")
        self.assertEqual(response.version, "2.0.0")


if __name__ == "__main__":
    unittest.main()
