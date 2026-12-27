"""English explanation of a letter, with citations and a citation guardrail.

Rules enforced here:
- Facts about the letter itself come from the letter (extraction), no citation needed.
- Any statement about official rules is a sentence from a retrieved source and
  carries its citation number.
- If no source covers the letter's type, the explanation says so instead of
  guessing. An answer is never given without a source for its official-rule part.
- Output is information, not legal advice. The disclaimer is always included.
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from amt_docai import LetterExtraction, LetterType
from amt_knowledge.actions import ActionItem, build_checklist
from amt_knowledge.retriever import Citation, Retriever, default_retriever

DISCLAIMER = (
    "This is general information with sources, not legal advice. "
    "For decisions or deadlines, contact the issuing office."
)

TYPE_TITLES: dict[str, str] = {
    "residence_permit": "a residence permit letter from the Ausländerbehörde (immigration office)",
    "tax": "a tax letter from the Finanzamt (tax office)",
    "health_insurance": "a health insurance letter from a Krankenkasse",
    "broadcast_fee": "a broadcast fee (Rundfunkbeitrag) letter",
    "university": "a university letter",
    "other": "a letter from an official body",
    "unknown": "a letter that could not be classified",
}


class SourceRef(BaseModel):
    number: int
    title: str
    url: str
    authority: str
    retrieved: str


class Explanation(BaseModel):
    summary: str
    deadline_note: str | None
    official_info: list[str] = Field(default_factory=list, description="Sentences from sources, each cited")
    citations: list[SourceRef] = Field(default_factory=list)
    no_source_note: str | None = None
    checklist: list[ActionItem] = Field(default_factory=list)
    disclaimer: str = DISCLAIMER


def _cite_map(hits_citations: list[Citation]) -> dict[str, int]:
    numbers: dict[str, int] = {}
    for citation in hits_citations:
        numbers.setdefault(citation.source_id, len(numbers) + 1)
    return numbers


def explain(
    letter: LetterExtraction,
    letter_text_hint: str = "",
    retriever: Retriever | None = None,
) -> Explanation:
    """Build an English explanation. `letter_text_hint` is extra text used only for retrieval."""
    retriever = retriever or default_retriever()
    type_name = letter.letter_type.value
    sender = letter.sender or "an unknown sender"

    summary = f"This is {TYPE_TITLES.get(type_name, TYPE_TITLES['unknown'])} from {sender}."
    if letter.reference_number:
        summary += f" Reference number: {letter.reference_number}."
    if letter.amounts:
        amounts = ", ".join(f"{a.value:.2f} {a.currency}" for a in letter.amounts)
        summary += f" Amounts stated in the letter: {amounts}."

    deadline_note = None
    if letter.deadline:
        deadline_note = f"The letter states a deadline of {letter.deadline.strftime('%d.%m.%Y')}."
    else:
        deadline_note = "No deadline was found in the letter. Check the letter for a date before you act."

    query = " ".join(filter(None, [letter.sender, letter_text_hint, type_name]))
    hits = retriever.search(query, topic=type_name, k=3) if type_name != LetterType.UNKNOWN.value else []

    if not hits:
        return Explanation(
            summary=summary,
            deadline_note=deadline_note,
            no_source_note=(
                "Amt-Pilot has no official source for this type of letter yet, so it cannot explain the "
                "rules that apply. Please check with the issuing office."
            ),
            checklist=build_checklist(letter, []),
        )

    numbers = _cite_map([h.chunk.citation for h in hits])
    official_info = [f"{h.chunk.text} [{numbers[h.chunk.citation.source_id]}]" for h in hits]
    citations = [
        SourceRef(
            number=numbers[cid],
            title=c.title,
            url=c.url,
            authority=c.authority,
            retrieved=c.retrieved,
        )
        for cid, c in {h.chunk.citation.source_id: h.chunk.citation for h in hits}.items()
    ]
    citations.sort(key=lambda s: s.number)
    return Explanation(
        summary=summary,
        deadline_note=deadline_note,
        official_info=official_info,
        citations=citations,
        checklist=build_checklist(letter, [(c.number, c.title) for c in citations]),
    )
