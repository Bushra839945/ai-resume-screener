# Matchlab social launch posts

Replace bracketed placeholders, add your deployed URL/screenshots, and publish all
required posts within the assignment’s 48-hour window.

## LinkedIn post 1 — The project

I built **Matchlab**, an AI resume screener that compares a resume with a job
description and returns a 0–100 match score, missing keywords, and focused rewrite
suggestions.

The stack is Next.js, FastAPI, Pydantic, and Google Gemini. I built the project
independently—from document extraction and prompt design to frontend UX, testing,
and documentation.

The goal was simple: turn vague resume advice into an actionable report for one
specific role.

Demo: [LINK]

#BuildInPublic #NextJS #FastAPI #GeminiAI #CareerTech

## LinkedIn post 2 — Backend lesson

One lesson from building Matchlab: getting an LLM response is easy; trusting it is
not.

The API forces JSON output, validates the response with Pydantic, rejects scores
outside 0–100, blocks unexpected fields, and retries malformed responses up to
three times. The application only sends validated data to the UI.

Reliable AI products need ordinary software engineering around the model.

#AIEngineering #Python #Pydantic #FastAPI #LLM

## LinkedIn post 3 — Document extraction

Resumes do not arrive in one clean format, so Matchlab handles both PDF and DOCX
files. Text-based PDFs use direct extraction; image-only PDFs fall back to
Tesseract OCR.

The application validates file types and size, processes uploads in memory, and
does not store resume files.

This part of the project reminded me that the “input layer” often matters as much
as the AI model.

#OCR #DocumentAI #PythonDevelopment #SoftwareEngineering

## LinkedIn post 4 — UX

I wanted Matchlab to feel like a focused editing workspace—not another generic AI
dashboard.

The interface supports drag-and-drop resume uploads, pasted or uploaded job
descriptions, clear loading/error states, a visual match score, missing-keyword
chips, and a numbered rewrite plan. It is responsive across desktop and mobile.

Built with Next.js, React, TypeScript, and custom CSS.

Demo: [LINK]

#FrontendDevelopment #UXDesign #React #NextJS #WebDesign

## LinkedIn post 5 — Reflection

Week 2 project complete: an end-to-end AI resume screener.

What I practiced:

- Designing a strict JSON prompt
- Validating and retrying LLM output
- Extracting PDF and DOCX text
- Adding OCR fallback
- Connecting Next.js to FastAPI
- Writing automated tests and setup documentation

The biggest takeaway: a useful AI feature is a complete product flow, not just a
prompt.

Code: [GITHUB LINK]  
Demo: [DEMO LINK]

#100DaysOfCode #BuildInPublic #FullStackDevelopment #GenerativeAI

## Instagram post 1 — Launch

Built my Week 2 project: **Matchlab** 🎯

Upload a resume + add a job description → get:

✅ Match score from 0–100  
✅ Missing keywords  
✅ Resume rewrite suggestions

Built solo with Next.js, FastAPI, and Gemini.

[Add product screenshot]

#codingproject #buildinpublic #nextjs #fastapi #geminiai

## Instagram post 2 — How it works

How Matchlab works ⚙️

1️⃣ Extracts text from PDF or DOCX  
2️⃣ Compares it with the job description  
3️⃣ Forces the AI to return structured JSON  
4️⃣ Validates the score and feedback  
5️⃣ Shows a clear action plan

AI output still needs validation—that was one of my biggest lessons.

#aiproject #pythondeveloper #webdevelopment #llm

## Instagram post 3 — Design

Designed a resume tool that feels like an editorial workspace 🟢

I used a high-contrast palette, strong typography, drag-and-drop upload, responsive
layouts, and a visual score report.

No UI kit. No template. Built in Next.js + custom CSS.

[Add desktop and mobile screenshots]

#uidesign #frontenddeveloper #reactjs #webdesigninspiration

## Instagram post 4 — Backend

Behind this screen:

🐍 FastAPI backend  
📄 PDF + DOCX extraction  
👁 OCR for scanned PDFs  
🤖 Gemini analysis  
🛡 Pydantic JSON validation  
🔁 Retry logic  

The polished UI is only half the project—the reliability work happens behind it.

#backenddeveloper #fastapi #pythonprogramming #softwareengineering

## Instagram post 5 — Finished

From assignment brief to working full-stack AI product ✅

Matchlab helped me practice product thinking, AI integration, backend validation,
frontend design, testing, and technical documentation in one build.

Next step: deploy it and keep improving the quality of the feedback.

Demo: [LINK IN BIO]

#fullstackdeveloper #studentdeveloper #codingjourney #buildinpublic

