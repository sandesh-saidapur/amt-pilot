"""Rule-based classification and field extraction for German official letters.

Rules are deliberately transparent and testable. They are the baseline the
vision-LLM extractor will be compared against in the evaluation set.
"""

from __future__ import annotations

import re
from datetime import date

from .schema import Amount, LetterType

# Keyword lists are lowercase; matching is case-insensitive on the whole text.
TYPE_KEYWORDS: dict[LetterType, list[str]] = {
    LetterType.RESIDENCE_PERMIT: [
        "ausländerbehörde", "aufenthalt", "aufenthaltstitel", "aufenthaltserlaubnis", "visum",
    ],
    LetterType.TAX: ["finanzamt", "steuer", "einkommensteuer", "steuernummer", "elster"],
    LetterType.HEALTH_INSURANCE: [
        "krankenkasse", "krankenversicherung", "versichertennummer", "pflegeversicherung",
    ],
    LetterType.BROADCAST_FEE: ["rundfunkbeitrag", "rundfunk", "beitragsservice"],
    LetterType.UNIVERSITY: ["hochschule", "universität", "immatrikulation", "matrikel", "internationales büro"],
}

DATE_RE = r"(\d{1,2})\.(\d{1,2})\.(\d{4})"
DEADLINE_HINT_RE = re.compile(r"frist|spätestens|bis zum|bis spätestens|fällig|zahlen bis|antwort bis", re.IGNORECASE)
VALIDITY_HINT_RE = re.compile(r"gültig|gueltig|ausgestellt", re.IGNORECASE)

AMOUNT_RE = re.compile(
    r"(?:EUR|€)\s*(\d{1,3}(?:\.\d{3})*,\d{2})|(\d{1,3}(?:\.\d{3})*,\d{2})\s*(?:EUR|€)"
)

REFERENCE_RE = re.compile(
    r"(?:Aktenzeichen|Geschäftszeichen|Kundennummer|Versichertennummer|Matrikelnummer|"
    r"Steuernummer|Referenz(?:nummer)?)\s*[:.]?\s*([A-Za-z0-9][A-Za-z0-9/\-. ]*[A-Za-z0-9])",
    re.IGNORECASE,
)


def classify(text: str) -> LetterType:
    lowered = text.lower()
    scores = {
        letter_type: sum(lowered.count(keyword) for keyword in keywords)
        for letter_type, keywords in TYPE_KEYWORDS.items()
    }
    best_type, best_score = max(scores.items(), key=lambda item: item[1])
    if best_score == 0:
        return LetterType.UNKNOWN
    return best_type


def extract_sender(text: str) -> str | None:
    """The sender is the first non-empty line of the letterhead."""
    for line in text.splitlines():
        stripped = line.strip()
        if stripped:
            return stripped
    return None


def extract_deadline(text: str) -> date | None:
    """Return the first date on a line that signals a deadline and is not a validity date."""
    for line in text.splitlines():
        if not DEADLINE_HINT_RE.search(line) or VALIDITY_HINT_RE.search(line):
            continue
        match = re.search(DATE_RE, line)
        if match:
            day, month, year = (int(part) for part in match.groups())
            return date(year, month, day)
    return None


def _parse_german_number(raw: str) -> float:
    return float(raw.replace(".", "").replace(",", "."))


def extract_amounts(text: str) -> list[Amount]:
    seen: list[float] = []
    for match in AMOUNT_RE.finditer(text):
        raw = match.group(1) or match.group(2)
        value = _parse_german_number(raw)
        if value not in seen:
            seen.append(value)
    return [Amount(value=value) for value in seen]


def extract_reference_number(text: str) -> str | None:
    match = REFERENCE_RE.search(text)
    if not match:
        return None
    return match.group(1).strip()
