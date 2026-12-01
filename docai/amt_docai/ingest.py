"""Load letter text from a PDF.

Strategy: read the PDF text layer first (fast, exact). If a page has no text
layer (scanned letter or photo), fall back to an OCR backend. The OCR backend is
pluggable; Tesseract is used when its binary is installed. Vision-LLM OCR
(Qwen2.5-VL via Ollama) is the planned upgrade for handwriting and layout.
"""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from pypdf import PdfReader


class OCRBackend(Protocol):
    name: str

    def ocr_page(self, pdf_path: Path, page_index: int) -> str: ...


class TesseractOCR:
    name = "ocr"

    def __init__(self, lang: str = "deu+eng") -> None:
        if shutil.which("tesseract") is None:
            raise RuntimeError("tesseract binary not found on PATH")
        self.lang = lang

    def ocr_page(self, pdf_path: Path, page_index: int) -> str:
        import subprocess
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "page"
            subprocess.run(
                ["pdftoppm", "-r", "300", "-f", str(page_index + 1), "-l", str(page_index + 1),
                 "-png", str(pdf_path), str(out)],
                check=True,
            )
            images = sorted(Path(tmp).glob("page*.png"))
            if not images:
                return ""
            result = subprocess.run(
                ["tesseract", str(images[0]), "-", "-l", self.lang],
                check=True,
                capture_output=True,
                text=True,
            )
            return result.stdout


@dataclass
class LoadedLetter:
    text: str
    page_count: int
    text_source: str


def load_letter_text(pdf_path: Path, ocr: OCRBackend | None = None) -> LoadedLetter:
    """Return the full letter text and how it was obtained.

    Pages without a usable text layer are sent to `ocr` if one is given; otherwise
    they contribute nothing and the source is reported as pdf_text_layer.
    """
    reader = PdfReader(str(pdf_path))
    page_texts: list[str] = []
    used_ocr = False

    for index, page in enumerate(reader.pages):
        text = (page.extract_text() or "").strip()
        if not text and ocr is not None:
            text = ocr.ocr_page(pdf_path, index).strip()
            used_ocr = True
        if text:
            page_texts.append(text)

    return LoadedLetter(
        text="\n".join(page_texts),
        page_count=len(reader.pages),
        text_source="ocr" if used_ocr else "pdf_text_layer",
    )
