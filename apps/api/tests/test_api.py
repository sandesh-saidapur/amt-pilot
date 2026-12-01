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
