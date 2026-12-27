"""Draft-letter templates.

These are NOT official forms. They are short German cover letters the user
reviews, signs and sends themselves. Amt-Pilot never submits anything.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Form:
    id: str
    title: str
    fields: dict[str, str]  # field name -> what to enter
    body: str  # German template using str.format placeholders
    note: str
    source_ids: tuple[str, ...] = ()


_HEADER = "{full_name}\n{address}\n\nBeitragsservice\n\n{date}\n\nBeitragsnummer: {contribution_number}\n\n"
_FOOTER = "\n\nMit freundlichen Grüßen\n\n\n{full_name}\n"

_COMMON = {
    "full_name": "Your name",
    "date": "Date of the letter, e.g. 15.01.2027",
    "contribution_number": "The 9-digit Beitragsnummer on your letter",
}

FORMS: dict[str, Form] = {
    form.id: form
    for form in (
        Form(
            id="rundfunk_exemption_cover_letter",
            title="Cover letter for a broadcast fee exemption or reduction application",
            fields={**_COMMON, "address": "Your postal address", "evidence": "Documents you attach, in German"},
            body=_HEADER
            + "Antrag auf Befreiung oder Ermäßigung vom Rundfunkbeitrag\n\n"
            + "Sehr geehrte Damen und Herren,\n\n"
            + "hiermit reiche ich meinen Antrag auf Befreiung oder Ermäßigung ein. "
            + "Folgende Nachweise füge ich bei: {evidence}."
            + _FOOTER,
            note="This letter goes with the official application form and does not replace it. "
            "Check on rundfunkbeitrag.de whether you qualify and which evidence is accepted.",
            source_ids=("rundfunkbeitrag-home",),
        ),
        Form(
            id="rundfunk_address_change",
            title="Letter telling the Beitragsservice about a new address",
            fields={**_COMMON, "address": "Your NEW postal address", "moving_date": "Date you moved"},
            body=_HEADER
            + "Änderung meiner Anschrift\n\n"
            + "Sehr geehrte Damen und Herren,\n\n"
            + "seit dem {moving_date} lautet meine Anschrift:\n{address}\n\n"
            + "Bitte ändern Sie Ihre Unterlagen entsprechend."
            + _FOOTER,
            note="A draft only. It does not replace registering your new address with the Bürgeramt.",
        ),
    )
}
