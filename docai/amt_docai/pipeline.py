"""End-to-end pipeline: letter PDF -> LetterExtraction JSON.

Privacy: the pipeline only reads the file and returns data. It never writes the
letter or its text to disk. Callers decide whether to persist anything.
"""

from __future__ import annotations

from pathlib import Path

from .extract import (
    classify,
    extract_amounts,
    extract_deadline,
    extract_reference_number,
    extract_sender,
)
from .ingest import OCRBackend, load_letter_text
from .schema import LetterExtraction


def read_letter(pdf_path: Path | str, ocr: OCRBackend | None = None) -> tuple[LetterExtraction, str]:
    """Return the extraction and the letter text. The text is for in-memory use only; do not persist it."""
    loaded = load_letter_text(Path(pdf_path), ocr=ocr)
    text = loaded.text
    extraction = LetterExtraction(
        sender=extract_sender(text),
        letter_type=classify(text),
        deadline=extract_deadline(text),
        amounts=extract_amounts(text),
        reference_number=extract_reference_number(text),
        page_count=loaded.page_count,
        text_source=loaded.text_source,
    )
    return extraction, text


def extract_letter(pdf_path: Path | str, ocr: OCRBackend | None = None) -> LetterExtraction:
    return read_letter(pdf_path, ocr=ocr)[0]
