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

from amt_docai import LetterExtraction, read_letter
from amt_knowledge import Explanation, explain

MAX_UPLOAD_BYTES = int(os.environ.get("AMT_MAX_UPLOAD_BYTES", 10 * 1024 * 1024))

app = FastAPI(
    title="Amt-Pilot API",
    version="0.2.0",
    description="Explains German official letters. Information only, not legal advice.",
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


async def _read_upload(file: UploadFile):
    """Validate the upload, parse it in a temp file, delete the file, and return (extraction, text)."""
    if file.content_type not in {"application/pdf", "application/octet-stream"}:
        raise HTTPException(status_code=415, detail="Only PDF uploads are supported.")

    data = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File is too large.")
    if not data.startswith(b"%PDF"):
        raise HTTPException(status_code=422, detail="File is not a PDF.")

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as handle:
        handle.write(data)
        temp_path = Path(handle.name)
    try:
        return read_letter(temp_path)
    except Exception as exc:  # unreadable PDF
        raise HTTPException(status_code=422, detail=f"Could not read PDF: {exc}") from exc
    finally:
        temp_path.unlink(missing_ok=True)


@app.post("/api/letters/extract", response_model=LetterExtraction)
async def extract(file: UploadFile = File(...)) -> LetterExtraction:
    extraction, _text = await _read_upload(file)
    return extraction


@app.post("/api/letters/explain", response_model=Explanation)
async def explain_letter(file: UploadFile = File(...)) -> Explanation:
    """Extraction plus an English explanation with citations. The letter text is used in memory only."""
    extraction, text = await _read_upload(file)
    return explain(extraction, letter_text_hint=text)
