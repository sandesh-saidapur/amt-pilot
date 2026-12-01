"""Amt-Pilot FastAPI backend.

Week 1 endpoints:
  GET  /health                 liveness check
  POST /api/letters/extract    upload a letter PDF, receive the extraction JSON

Privacy: uploads are read into a temporary file, processed, and deleted. Letters
and their text are never stored.
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile

from amt_docai import LetterExtraction, extract_letter

MAX_UPLOAD_BYTES = int(os.environ.get("AMT_MAX_UPLOAD_BYTES", 10 * 1024 * 1024))

app = FastAPI(
    title="Amt-Pilot API",
    version="0.1.0",
    description="Explains German official letters. Information only, not legal advice.",
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/letters/extract", response_model=LetterExtraction)
async def extract(file: UploadFile = File(...)) -> LetterExtraction:
    if file.content_type not in {"application/pdf", "application/octet-stream"}:
        raise HTTPException(status_code=415, detail="Only PDF uploads are supported in Week 1.")

    data = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File is too large.")
    if not data.startswith(b"%PDF"):
        raise HTTPException(status_code=422, detail="File is not a PDF.")

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as handle:
        handle.write(data)
        temp_path = Path(handle.name)
    try:
        return extract_letter(temp_path)
    except Exception as exc:  # unreadable PDF
        raise HTTPException(status_code=422, detail=f"Could not read PDF: {exc}") from exc
    finally:
        temp_path.unlink(missing_ok=True)
