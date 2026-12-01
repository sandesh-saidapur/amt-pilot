"""Generate the synthetic test letters and their ground truth.

All authorities, names, numbers and addresses are fictional. Nothing here is
taken from a real letter. Run with:

    uv run python eval/make_letters.py

It writes eval/letters/<name>.pdf and eval/letters/<name>.json.
"""

from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

OUT_DIR = Path(__file__).parent / "letters"

FOOTER = "SYNTHETISCH ERZEUGTES TESTDOKUMENT - NUR FÜR DIE AMT-PILOT-AUSWERTUNG"

LETTERS = {
    "01_residence_permit": {
        "lines": [
            "Ausländerbehörde Musterstadt",
            "Sachbearbeitung Aufenthaltsangelegenheiten",
            "",
            "Musterstadt, 01.12.2026",
            "",
            "Betreff: Verlängerung Ihres Aufenthaltstitels",
            "Aktenzeichen: AZ 4711/2026-B",
            "",
            "Sehr geehrte Studentin, sehr geehrter Student,",
            "Ihre Aufenthaltserlaubnis ist gültig bis 30.09.2027.",
            "Für die Verlängerung benötigen wir folgende Unterlagen:",
            "Kopie Ihres Reisepasses, Immatrikulationsbescheinigung und Nachweis der Krankenversicherung.",
            "Frist: Bitte reichen Sie die Unterlagen bis zum 15.02.2027 bei uns ein.",
            "Mit freundlichen Grüßen",
            "Sachbearbeitung Musterstadt",
        ],
        "expected": {
            "sender": "Ausländerbehörde Musterstadt",
            "letter_type": "residence_permit",
            "deadline": "2027-02-15",
            "amounts": [],
            "reference_number": "AZ 4711/2026-B",
        },
    },
    "02_tax_office": {
        "lines": [
            "Finanzamt Beispielhausen",
            "Abteilung Einkommensteuer",
            "",
            "Beispielhausen, 01.12.2026",
            "",
            "Bescheid über Einkommensteuer-Vorauszahlung",
            "Steuernummer: 12/345/67890",
            "",
            "Für das Jahr 2027 setzen wir eine Vorauszahlung in Höhe von EUR 412,00 fest.",
            "Bitte zahlen Sie den Betrag spätestens bis zum 10.03.2027 auf das in diesem Bescheid genannte Konto.",
            "Für Rückfragen steht Ihnen unser Service unter Angabe der Steuernummer zur Verfügung.",
            "Mit freundlichen Grüßen",
            "Ihr Finanzamt Beispielhausen",
        ],
        "expected": {
            "sender": "Finanzamt Beispielhausen",
            "letter_type": "tax",
            "deadline": "2027-03-10",
            "amounts": [412.00],
            "reference_number": "12/345/67890",
        },
    },
    "03_health_insurance": {
        "lines": [
            "Muster-Krankenkasse Nord",
            "Mitgliederservice",
            "",
            "Hamburg-Musterhausen, 01.12.2026",
            "",
            "Ihr Beitrag zur Krankenversicherung ab Januar 2027",
            "Versichertennummer: A123456789",
            "",
            "Ihr monatlicher Beitrag beträgt 186,45 € inklusive Zusatzbeitrag.",
            "Bitte senden Sie uns bis spätestens 28.01.2027 eine aktuelle Immatrikulationsbescheinigung zurück.",
            "Ohne diese Bescheinigung können wir Ihren Studierendenstatus nicht prüfen.",
            "Mit freundlichen Grüßen",
            "Ihre Muster-Krankenkasse Nord",
        ],
        "expected": {
            "sender": "Muster-Krankenkasse Nord",
            "letter_type": "health_insurance",
            "deadline": "2027-01-28",
            "amounts": [186.45],
            "reference_number": "A123456789",
        },
    },
    "04_broadcast_fee": {
        "lines": [
            "Rundfunkbeitrag-Stelle Musterland",
            "Beitragsservice Musterland",
            "",
            "Musterland, 01.12.2026",
            "",
            "Ihr Rundfunkbeitrag für das laufende Quartal",
            "Kundennummer: RB-998877",
            "",
            "Der Beitrag für Ihre Wohnung beträgt 55,08 EUR für das Quartal.",
            "Zahlungsfrist: 31.12.2026. Bitte überweisen Sie den Betrag bis zu diesem Datum.",
            "Sollten Sie von der Beitragspflicht befreit sein, reichen Sie bitte einen Nachweis ein.",
            "Mit freundlichen Grüßen",
            "Ihre Rundfunkbeitrag-Stelle Musterland",
        ],
        "expected": {
            "sender": "Rundfunkbeitrag-Stelle Musterland",
            "letter_type": "broadcast_fee",
            "deadline": "2026-12-31",
            "amounts": [55.08],
            "reference_number": "RB-998877",
        },
    },
    "05_university": {
        "lines": [
            "Hochschule Musterstadt – Internationales Büro",
            "Team Studierende aus dem Ausland",
            "",
            "Musterstadt, 01.12.2026",
            "",
            "Ihre Immatrikulation im Wintersemester 2026/27",
            "Matrikelnummer: 1234567",
            "",
            "Bitte laden Sie bis zum 15.04.2027 Ihre aktuelle Versicherungsbestätigung im Studierendenportal hoch.",
            "Der Semesterbeitrag in Höhe von EUR 311,20 ist bis dahin ebenfalls zu entrichten.",
            "Bei Fragen wenden Sie sich bitte an unser Internationales Büro.",
            "Mit freundlichen Grüßen",
            "Ihr Team Internationales Büro",
        ],
        "expected": {
            "sender": "Hochschule Musterstadt – Internationales Büro",
            "letter_type": "university",
            "deadline": "2027-04-15",
            "amounts": [311.20],
            "reference_number": "1234567",
        },
    },
}


def write_letter(name: str, spec: dict) -> None:
    pdf_path = OUT_DIR / f"{name}.pdf"
    canvas_obj = canvas.Canvas(str(pdf_path), pagesize=A4)
    canvas_obj.setFont("Helvetica", 11)
    y = 780
    for line in spec["lines"]:
        canvas_obj.drawString(72, y, line)
        y -= 18
    canvas_obj.setFont("Helvetica", 7)
    canvas_obj.drawString(72, 40, FOOTER)
    canvas_obj.showPage()
    canvas_obj.save()

    (OUT_DIR / f"{name}.json").write_text(
        json.dumps(spec["expected"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, spec in LETTERS.items():
        write_letter(name, spec)
        print(f"wrote {name}")


if __name__ == "__main__":
    main()
