from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
LETTERS_DIR = Path(__file__).resolve().parents[3] / "eval" / "letters"


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_extract_returns_schema() -> None:
    pdf = LETTERS_DIR / "02_tax_office.pdf"
    with pdf.open("rb") as handle:
        response = client.post(
            "/api/letters/extract", files={"file": ("letter.pdf", handle, "application/pdf")}
        )
    assert response.status_code == 200
    body = response.json()
    assert body["letter_type"] == "tax"
    assert body["deadline"] == "2027-03-10"
    assert body["amounts"] == [{"value": 412.0, "currency": "EUR"}]
    assert body["reference_number"] == "12/345/67890"


def test_rejects_non_pdf() -> None:
    response = client.post(
        "/api/letters/extract",
        files={"file": ("letter.pdf", b"hello world", "application/pdf")},
    )
    assert response.status_code == 422


def test_explain_returns_citations_and_disclaimer() -> None:
    pdf = LETTERS_DIR / "04_broadcast_fee.pdf"
    with pdf.open("rb") as handle:
        response = client.post(
            "/api/letters/explain", files={"file": ("letter.pdf", handle, "application/pdf")}
        )
    assert response.status_code == 200
    body = response.json()
    assert body["official_info"]
    assert body["citations"][0]["url"].startswith("https://")
    assert body["citations"][0]["retrieved"] == "2026-12-01"
    assert "not legal advice" in body["disclaimer"]


def test_explain_states_missing_source_instead_of_guessing() -> None:
    pdf = LETTERS_DIR / "01_residence_permit.pdf"
    with pdf.open("rb") as handle:
        response = client.post(
            "/api/letters/explain", files={"file": ("letter.pdf", handle, "application/pdf")}
        )
    body = response.json()
    assert body["official_info"] == []
    assert body["no_source_note"]


def test_deadline_ics_downloads_calendar_event() -> None:
    pdf = LETTERS_DIR / "02_tax_office.pdf"
    with pdf.open("rb") as handle:
        response = client.post(
            "/api/letters/deadline.ics", files={"file": ("letter.pdf", handle, "application/pdf")}
        )
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/calendar")
    assert "DTSTART;VALUE=DATE:20270310" in response.text


def test_deadline_ics_404_when_no_deadline() -> None:
    # A blank PDF has no text, so no deadline can be found.
    response = client.post(
        "/api/letters/deadline.ics", files={"file": ("blank.pdf", _blank_pdf(), "application/pdf")}
    )
    assert response.status_code == 404


def _blank_pdf() -> bytes:
    import io

    from pypdf import PdfWriter

    buffer = io.BytesIO()
    writer = PdfWriter()
    writer.add_blank_page(width=300, height=300)
    writer.write(buffer)
    return buffer.getvalue()
