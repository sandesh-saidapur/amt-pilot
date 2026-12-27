"""Action checklist and calendar (.ics) export.

Every item is derived from the letter's own facts, or points to a cited source.
Nothing here decides what the user must legally do; items say what the letter
asks for and where to check.
"""

from __future__ import annotations

import hashlib
from datetime import date, datetime, timedelta, timezone

from pydantic import BaseModel

from amt_docai import LetterExtraction


class ActionItem(BaseModel):
    text: str
    due_date: date | None = None


def build_checklist(letter: LetterExtraction, citations: list[tuple[int, str]]) -> list[ActionItem]:
    """`citations` is a list of (number, title) for the sources used in the explanation."""
    items: list[ActionItem] = []

    if letter.deadline:
        items.append(
            ActionItem(
                text=f"Respond or pay by {letter.deadline.strftime('%d.%m.%Y')} (as stated in the letter).",
                due_date=letter.deadline,
            )
        )
    else:
        items.append(ActionItem(text="No deadline was found. Read the letter for a date before you act."))

    for amount in letter.amounts:
        items.append(ActionItem(text=f"The letter asks for {amount.value:.2f} {amount.currency}. Check it matches your records."))

    if letter.reference_number:
        items.append(ActionItem(text=f"Quote reference {letter.reference_number} in every reply."))

    for number, title in citations:
        items.append(ActionItem(text=f"Check the official source [{number}]: {title}."))

    items.append(ActionItem(text="Keep a copy of the letter and of anything you send back."))
    return items


def _escape(value: str) -> str:
    return (
        value.replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\r\n", "\\n")
        .replace("\n", "\\n")
    )


def _fold(line: str) -> str:
    """RFC 5545: lines longer than 75 octets are folded with CRLF followed by a space."""
    out: list[str] = []
    while len(line.encode("utf-8")) > 75:
        cut = 75
        while len(line[:cut].encode("utf-8")) > 75:
            cut -= 1
        out.append(line[:cut])
        line = " " + line[cut:]
    out.append(line)
    return "\r\n".join(out)


def make_deadline_ics(
    due: date,
    summary: str,
    description: str,
    *,
    reminder_days: int = 3,
    now: datetime | None = None,
) -> str:
    """Return an all-day calendar event on `due` with a reminder `reminder_days` before."""
    stamp = (now or datetime.now(timezone.utc)).strftime("%Y%m%dT%H%M%SZ")
    uid_source = f"{due.isoformat()}|{summary}|{description}".encode("utf-8")
    uid = hashlib.sha256(uid_source).hexdigest()[:32] + "@amt-pilot"
    next_day = due + timedelta(days=1)

    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Amt-Pilot//Deadlines//EN",
        "CALSCALE:GREGORIAN",
        "BEGIN:VEVENT",
        f"UID:{uid}",
        f"DTSTAMP:{stamp}",
        f"DTSTART;VALUE=DATE:{due.strftime('%Y%m%d')}",
        f"DTEND;VALUE=DATE:{next_day.strftime('%Y%m%d')}",
        f"SUMMARY:{_escape(summary)}",
        f"DESCRIPTION:{_escape(description)}",
        "BEGIN:VALARM",
        f"TRIGGER:-P{reminder_days}D",
        "ACTION:DISPLAY",
        f"DESCRIPTION:{_escape(summary)}",
        "END:VALARM",
        "END:VEVENT",
        "END:VCALENDAR",
    ]
    return "\r\n".join(_fold(line) for line in lines) + "\r\n"
