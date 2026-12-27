"""Week 3 precursor tests: checklist items and RFC 5545 calendar output."""

from __future__ import annotations

from datetime import date, datetime, timezone
from pathlib import Path

from amt_docai import Amount, LetterExtraction, LetterType, read_letter
from amt_knowledge import explain
from amt_knowledge.actions import build_checklist, make_deadline_ics

LETTERS = Path(__file__).resolve().parents[2] / "eval" / "letters"
FIXED_NOW = datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc)


def test_checklist_uses_deadline_amount_and_reference() -> None:
    letter = LetterExtraction(
        sender="Finanzamt Beispielhausen",
        letter_type=LetterType.TAX,
        deadline=date(2027, 3, 10),
        amounts=[Amount(value=412.0)],
        reference_number="12/345/67890",
    )
    items = build_checklist(letter, [(1, "BZSt - Homepage")])
    assert items[0].due_date == date(2027, 3, 10)
    assert "10.03.2027" in items[0].text
    assert any("412.00 EUR" in i.text for i in items)
    assert any("12/345/67890" in i.text for i in items)
    assert any("[1]" in i.text for i in items)


def test_checklist_without_deadline_says_so() -> None:
    items = build_checklist(LetterExtraction(letter_type=LetterType.UNKNOWN), [])
    assert items[0].due_date is None
    assert "No deadline was found" in items[0].text


def test_explanation_includes_checklist_for_letter_with_no_source() -> None:
    letter, text = read_letter(LETTERS / "01_residence_permit.pdf")
    result = explain(letter, letter_text_hint=text)
    assert result.checklist
    assert result.checklist[0].due_date == date(2027, 2, 15)


def test_ics_has_all_day_event_and_reminder() -> None:
    body = make_deadline_ics(date(2027, 3, 10), "Deadline", "Pay the fee", now=FIXED_NOW)
    assert body.startswith("BEGIN:VCALENDAR\r\n")
    assert body.endswith("END:VCALENDAR\r\n")
    assert "DTSTART;VALUE=DATE:20270310" in body
    assert "DTEND;VALUE=DATE:20270311" in body
    assert "TRIGGER:-P3D" in body
    assert "DTSTAMP:20261203T120000Z" in body


def test_ics_escapes_special_characters() -> None:
    body = make_deadline_ics(date(2027, 3, 10), "Tax, final; 2027", "line1\nline2", now=FIXED_NOW)
    assert "SUMMARY:Tax\\, final\\; 2027" in body
    assert "DESCRIPTION:line1\\nline2" in body


def test_ics_folds_long_lines_at_75_octets() -> None:
    long_summary = "Ä" * 100  # 2 bytes each, so folding must respect UTF-8 boundaries
    body = make_deadline_ics(date(2027, 3, 10), long_summary, "x", now=FIXED_NOW)
    for raw in body.split("\r\n"):
        assert len(raw.encode("utf-8")) <= 75
    unfolded = body.replace("\r\n ", "")
    assert "Ä" * 100 in unfolded


def test_ics_uid_is_stable_for_same_input() -> None:
    a = make_deadline_ics(date(2027, 3, 10), "S", "D", now=FIXED_NOW)
    b = make_deadline_ics(date(2027, 3, 10), "S", "D", now=FIXED_NOW)
    assert [l for l in a.split("\r\n") if l.startswith("UID:")] == [
        l for l in b.split("\r\n") if l.startswith("UID:")
    ]
