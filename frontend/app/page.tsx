"use client";

import { ChangeEvent, DragEvent, useRef, useState } from "react";

type AnalysisResult = {
  match_score: number;
  missing_keywords: string[];
  suggestions: string[];
};

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const SAMPLE_JOB = `We are hiring a Senior Backend Engineer to build reliable APIs and cloud services.
The ideal candidate has strong Python and FastAPI experience, works with PostgreSQL,
Redis, Docker, Kubernetes, AWS, CI/CD, and automated testing, and can mentor engineers.
You will improve service performance, observability, and system reliability.`;

function FileIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M7 3.5h7l4 4V20.5H7z" />
      <path d="M14 3.5v4h4M9.5 12h6M9.5 15.5h4" />
    </svg>
  );
}

function ArrowIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M5 12h13M13 7l5 5-5 5" />
    </svg>
  );
}

function LogoMark() {
  return (
    <span className="logo-mark" aria-hidden="true">
      <span />
      <span />
      <span />
    </span>
  );
}

function getScoreLabel(score: number) {
  if (score >= 80) return "Strong match";
  if (score >= 60) return "Good foundation";
  if (score >= 40) return "Needs targeting";
  return "Major rewrite";
}

async function readError(response: Response) {
  try {
    const body = await response.json();
    return body.detail || "Analysis failed. Please try again.";
  } catch {
    return "Analysis failed. Please try again.";
  }
}

export default function Home() {
  const [resume, setResume] = useState<File | null>(null);
  const [jobDescription, setJobDescription] = useState("");
  const [jobFile, setJobFile] = useState<File | null>(null);
  const [jdMode, setJdMode] = useState<"paste" | "upload">("paste");
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [dragging, setDragging] = useState(false);
  const resultRef = useRef<HTMLElement>(null);

  function acceptResume(file?: File) {
    if (!file) return;
    const extension = file.name.split(".").pop()?.toLowerCase();
    if (!["pdf", "docx"].includes(extension || "")) {
      setError("Resume must be a PDF or DOCX file.");
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      setError("Resume must be 10 MB or smaller.");
      return;
    }
    setResume(file);
    setError("");
  }

  function onDrop(event: DragEvent<HTMLLabelElement>) {
    event.preventDefault();
    setDragging(false);
    acceptResume(event.dataTransfer.files[0]);
  }

  function selectJobFile(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0] || null;
    setJobFile(file);
    setError("");
  }

  async function analyze(event: React.FormEvent) {
    event.preventDefault();
    if (!resume) {
      setError("Add your resume before running the match.");
      return;
    }
    if (jdMode === "paste" && !jobDescription.trim()) {
      setError("Enter a job title or paste a job description.");
      return;
    }
    if (jdMode === "upload" && !jobFile) {
      setError("Choose a job-description file.");
      return;
    }

    const form = new FormData();
    form.append("resume", resume);
    if (jdMode === "paste") form.append("job_description", jobDescription);
    if (jdMode === "upload" && jobFile) {
      form.append("job_description_file", jobFile);
    }

    setLoading(true);
    setError("");
    setResult(null);
    try {
      const response = await fetch(`${API_URL}/api/scan`, {
        method: "POST",
        body: form,
      });
      if (!response.ok) throw new Error(await readError(response));
      setResult(await response.json());
      window.setTimeout(
        () => resultRef.current?.scrollIntoView({ behavior: "smooth" }),
        120,
      );
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Could not reach the analysis service.",
      );
    } finally {
      setLoading(false);
    }
  }

  async function runSample() {
    setLoading(true);
    setError("");
    setResult(null);
    setJobDescription(SAMPLE_JOB);
    setJdMode("paste");
    const form = new FormData();
    form.append("job_description", SAMPLE_JOB);
    try {
      const response = await fetch(`${API_URL}/api/demo`, {
        method: "POST",
        body: form,
      });
      if (!response.ok) throw new Error(await readError(response));
      setResult(await response.json());
      window.setTimeout(
        () => resultRef.current?.scrollIntoView({ behavior: "smooth" }),
        120,
      );
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Could not run the sample.",
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <main>
      <div className="grain" aria-hidden="true" />
      <nav className="nav shell" aria-label="Primary navigation">
        <a className="brand" href="#top" aria-label="Matchlab home">
          <LogoMark />
          <span>MATCHLAB</span>
        </a>
        <div className="nav-meta">
          <span className="status-dot" />
          AI resume intelligence
        </div>
      </nav>

      <section className="hero shell" id="top">
        <div className="eyebrow reveal">Built for the job you actually want</div>
        <h1 className="reveal delay-1">
          Stop guessing.
          <br />
          <em>Start matching.</em>
        </h1>
        <div className="hero-bottom reveal delay-2">
          <p>
            Compare your resume to any role. Get a clear match score, uncover
            missing keywords, and leave with edits you can use.
          </p>
          <div className="proof">
            <span>01</span>
            <p>Private by design. Files are analyzed, never stored.</p>
          </div>
        </div>
      </section>

      <section className="workspace shell">
        <div className="section-label">
          <span>THE MATCH WORKSPACE</span>
          <span>01 — 02</span>
        </div>

        <form onSubmit={analyze}>
          <div className="input-grid">
            <article className="panel upload-panel">
              <header>
                <span className="step-number">01</span>
                <div>
                  <h2>Add your resume</h2>
                  <p>PDF or DOCX · up to 10 MB</p>
                </div>
              </header>

              <label
                className={`dropzone ${dragging ? "dragging" : ""} ${
                  resume ? "has-file" : ""
                }`}
                onDragOver={(event) => {
                  event.preventDefault();
                  setDragging(true);
                }}
                onDragLeave={() => setDragging(false)}
                onDrop={onDrop}
              >
                <input
                  type="file"
                  accept=".pdf,.docx"
                  onChange={(event) => acceptResume(event.target.files?.[0])}
                />
                <span className="file-icon">
                  <FileIcon />
                </span>
                {resume ? (
                  <>
                    <strong>{resume.name}</strong>
                    <small>{(resume.size / 1024 / 1024).toFixed(2)} MB · Ready</small>
                    <span className="replace">Choose a different file</span>
                  </>
                ) : (
                  <>
                    <strong>Drop your resume here</strong>
                    <small>or click to browse your files</small>
                    <span className="browse">Browse files</span>
                  </>
                )}
              </label>
            </article>

            <article className="panel jd-panel">
              <header>
                <span className="step-number">02</span>
                <div>
                  <h2>Add the job description</h2>
                  <p>Paste the role or upload a document</p>
                </div>
              </header>

              <div className="tabs" role="tablist" aria-label="Job description input">
                <button
                  type="button"
                  role="tab"
                  aria-selected={jdMode === "paste"}
                  className={jdMode === "paste" ? "active" : ""}
                  onClick={() => setJdMode("paste")}
                >
                  Paste text
                </button>
                <button
                  type="button"
                  role="tab"
                  aria-selected={jdMode === "upload"}
                  className={jdMode === "upload" ? "active" : ""}
                  onClick={() => setJdMode("upload")}
                >
                  Upload file
                </button>
              </div>

              {jdMode === "paste" ? (
                <div className="textarea-wrap">
                  <textarea
                    aria-label="Job description"
                    placeholder="Enter a job title or paste the complete description…"
                    value={jobDescription}
                    onChange={(event) => setJobDescription(event.target.value)}
                  />
                  <span>{jobDescription.length} characters</span>
                </div>
              ) : (
                <label className={`jd-upload ${jobFile ? "has-file" : ""}`}>
                  <input
                    type="file"
                    accept=".txt,.pdf,.docx"
                    onChange={selectJobFile}
                  />
                  <FileIcon />
                  <strong>{jobFile ? jobFile.name : "Choose TXT, PDF, or DOCX"}</strong>
                  <span>{jobFile ? "Ready to analyze" : "Click to browse"}</span>
                </label>
              )}
            </article>
          </div>

          {error && (
            <div className="error-message" role="alert">
              <span>!</span>
              {error}
            </div>
          )}

          <div className="actions">
            <button className="sample-button" type="button" onClick={runSample}>
              No resume handy? Try the sample
            </button>
            <button className="analyze-button" type="submit" disabled={loading}>
              <span>{loading ? "Analyzing your match…" : "Analyze my match"}</span>
              {!loading && <ArrowIcon />}
              {loading && <span className="spinner" aria-hidden="true" />}
            </button>
          </div>
        </form>
      </section>

      {result && (
        <section className="results shell" ref={resultRef}>
          <div className="section-label light">
            <span>YOUR MATCH REPORT</span>
            <span>ANALYSIS COMPLETE</span>
          </div>

          <div className="result-grid">
            <article className="score-card">
              <div
                className="score-ring"
                style={
                  {
                    "--score": `${result.match_score * 3.6}deg`,
                  } as React.CSSProperties
                }
              >
                <div>
                  <strong>{result.match_score}</strong>
                  <span>/ 100</span>
                </div>
              </div>
              <div className="score-copy">
                <span>Overall match</span>
                <h2>{getScoreLabel(result.match_score)}</h2>
                <p>
                  Your score reflects skills, experience, tools, and language
                  alignment with this specific role.
                </p>
              </div>
            </article>

            <article className="keyword-card">
              <span className="result-kicker">Missing keywords</span>
              <h3>Close the language gap.</h3>
              <div className="keyword-list">
                {result.missing_keywords.length ? (
                  result.missing_keywords.map((keyword) => (
                    <span key={keyword}>{keyword}</span>
                  ))
                ) : (
                  <p>No significant keywords are missing.</p>
                )}
              </div>
            </article>
          </div>

          <article className="suggestion-card">
            <div className="suggestion-heading">
              <span className="result-kicker">Rewrite plan</span>
              <h3>Make every line earn its place.</h3>
            </div>
            <ol>
              {result.suggestions.map((suggestion, index) => (
                <li key={`${index}-${suggestion}`}>
                  <span>{String(index + 1).padStart(2, "0")}</span>
                  <p>{suggestion}</p>
                </li>
              ))}
            </ol>
          </article>

          <button
            className="reset-button"
            type="button"
            onClick={() => {
              setResult(null);
              window.scrollTo({ top: 0, behavior: "smooth" });
            }}
          >
            Run another comparison <ArrowIcon />
          </button>
        </section>
      )}

      <footer className="shell">
        <div className="brand">
          <LogoMark />
          <span>MATCHLAB</span>
        </div>
        <p>AI guidance, human judgment. Always keep your resume truthful.</p>
        <span>© 2026</span>
      </footer>
    </main>
  );
}
