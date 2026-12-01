"""Evaluation of the Week 1 extraction pipeline against the synthetic letters.

Target from PROJECT_BRIEF.md: field extraction accuracy (sender, deadline,
amount, reference) >= 95%. The synthetic set is small, so every letter must
match exactly, and the aggregate check enforces the brief's threshold.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest

from amt_docai import extract_letter

LETTERS_DIR = Path(__file__).resolve().parents[2] / "eval" / "letters"
CASES = sorted(LETTERS_DIR.glob("*.pdf"))
KEY_FIELDS = ("sender", "deadline", "amounts", "reference_number")


def _expected(pdf: Path) -> dict:
    return json.loads(pdf.with_suffix(".json").read_text(encoding="utf-8"))


def _actual_as_expected(pdf: Path) -> dict:
    result = extract_letter(pdf).model_dump(mode="json")
    return {
        "sender": result["sender"],
        "letter_type": result["letter_type"],
        "deadline": result["deadline"],
        "amounts": [amount["value"] for amount in result["amounts"]],
        "reference_number": result["reference_number"],
    }


def test_there_are_five_synthetic_letters() -> None:
    assert len(CASES) == 5


@pytest.mark.parametrize("pdf", CASES, ids=lambda p: p.stem)
def test_letter_matches_ground_truth(pdf: Path) -> None:
    assert _actual_as_expected(pdf) == _expected(pdf)


def test_key_field_accuracy_meets_brief_target() -> None:
    correct = 0
    total = 0
    for pdf in CASES:
        expected, actual = _expected(pdf), _actual_as_expected(pdf)
        for field in KEY_FIELDS:
            total += 1
            correct += expected[field] == actual[field]
    accuracy = correct / total
    assert accuracy >= 0.95, f"key-field accuracy {accuracy:.1%} is below 95%"


def test_validity_date_is_not_taken_as_deadline() -> None:
    # 01_residence_permit has "gültig bis 30.09.2027" and a real deadline 15.02.2027.
    pdf = LETTERS_DIR / "01_residence_permit.pdf"
    assert extract_letter(pdf).deadline == date(2027, 2, 15)


def test_no_text_layer_without_ocr_reports_zero_content(tmp_path: Path) -> None:
    from pypdf import PdfWriter

    blank = tmp_path / "blank.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=300, height=300)
    with blank.open("wb") as handle:
        writer.write(handle)

    result = extract_letter(blank)
    assert result.page_count == 1
    assert result.sender is None
    assert result.amounts == []
    assert result.text_source == "pdf_text_layer"
