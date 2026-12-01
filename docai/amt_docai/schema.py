"""JSON schema for a letter extracted by the Document AI pipeline.

This is the Week 1 output contract. Every field is optional except `letter_type`
and `language`, because a letter may not contain every item (for example, a
notice with no payment has no amounts).
"""

from __future__ import annotations

from datetime import date
from enum import StrEnum

from pydantic import BaseModel, Field


class LetterType(StrEnum):
    RESIDENCE_PERMIT = "residence_permit"  # Ausländerbehörde
    TAX = "tax"  # Finanzamt
    HEALTH_INSURANCE = "health_insurance"  # Krankenkasse
    BROADCAST_FEE = "broadcast_fee"  # Rundfunkbeitrag
    UNIVERSITY = "university"  # Hochschule / international office
    OTHER = "other"
    UNKNOWN = "unknown"


class Amount(BaseModel):
    value: float = Field(description="Amount as a decimal number, e.g. 412.00")
    currency: str = Field(default="EUR")


class LetterExtraction(BaseModel):
    sender: str | None = Field(default=None, description="Name of the authority or organisation")
    letter_type: LetterType = LetterType.UNKNOWN
    deadline: date | None = Field(default=None, description="Response or payment deadline")
    amounts: list[Amount] = Field(default_factory=list)
    reference_number: str | None = Field(
        default=None, description="Aktenzeichen, Kundennummer, Versichertennummer or similar"
    )
    language: str = Field(default="de")
    page_count: int = Field(default=0, ge=0)
    text_source: str = Field(
        default="pdf_text_layer",
        description="How the text was obtained: pdf_text_layer or ocr",
    )
