"""Week 2 tests: retrieval, explanation, citations and the no-source guardrail."""

from __future__ import annotations

from pathlib import Path

import pytest

from amt_docai import LetterExtraction, LetterType, read_letter
from amt_knowledge import Retriever, explain, load_chunks
from amt_knowledge.retriever import tokenize

LETTERS = Path(__file__).resolve().parents[2] / "eval" / "letters"


@pytest.fixture(scope="module")
def retriever() -> Retriever:
    return Retriever(load_chunks())


def _explain_pdf(name: str, retriever: Retriever):
    extraction, text = read_letter(LETTERS / f"{name}.pdf")
    return explain(extraction, letter_text_hint=text, retriever=retriever)


def test_corpus_loads_with_urls_and_retrieval_dates() -> None:
    chunks = load_chunks()
    assert chunks, "corpus must not be empty"
    for chunk in chunks:
        assert chunk.citation.url.startswith("https://")
        assert chunk.citation.retrieved == "2026-12-01"


def test_failed_pages_are_not_in_corpus() -> None:
    # make-it-in-germany.com (bot check) and bamf.de (404) were never read, so they must not be cited.
    urls = {c.citation.url for c in load_chunks()}
    assert not any("make-it-in-germany" in u for u in urls)
    assert not any("bamf.de" in u for u in urls)


def test_tokenizer_drops_stopwords_and_keeps_umlauts() -> None:
    assert tokenize("Die Ermäßigung der Gebühr") == ["ermäßigung", "gebühr"]


def test_retrieval_is_restricted_to_topic(retriever: Retriever) -> None:
    hits = retriever.search("beitrag rundfunk zahlung", topic="broadcast_fee")
    assert hits
    assert all(h.chunk.topic == "broadcast_fee" for h in hits)


def test_retrieval_returns_nothing_for_topic_without_sources(retriever: Retriever) -> None:
    assert retriever.search("residence permit visa", topic="residence_permit") == []


def test_broadcast_letter_gets_cited_official_facts(retriever: Retriever) -> None:
    result = _explain_pdf("04_broadcast_fee", retriever)
    assert result.official_info, "expected official facts for a broadcast-fee letter"
    assert result.citations
    assert result.no_source_note is None


def test_every_official_statement_has_a_citation(retriever: Retriever) -> None:
    for name in ("02_tax_office", "03_health_insurance", "04_broadcast_fee"):
        result = _explain_pdf(name, retriever)
        cited_numbers = {c.number for c in result.citations}
        for sentence in result.official_info:
            assert sentence.endswith("]"), sentence
            number = int(sentence.rsplit("[", 1)[1].rstrip("]"))
            assert number in cited_numbers


def test_residence_permit_has_no_source_and_says_so(retriever: Retriever) -> None:
    # Known gap: no residence-permit source is in the corpus yet. The answer must not invent rules.
    result = _explain_pdf("01_residence_permit", retriever)
    assert result.official_info == []
    assert result.citations == []
    assert result.no_source_note is not None


def test_unknown_letter_type_gets_no_official_claims(retriever: Retriever) -> None:
    letter = LetterExtraction(sender=None, letter_type=LetterType.UNKNOWN)
    result = explain(letter, letter_text_hint="Beitrag Rundfunk", retriever=retriever)
    assert result.official_info == []
    assert result.no_source_note is not None


def test_summary_and_deadline_come_from_the_letter(retriever: Retriever) -> None:
    result = _explain_pdf("02_tax_office", retriever)
    assert "Finanzamt Beispielhausen" in result.summary
    assert "412.00 EUR" in result.summary
    assert result.deadline_note == "The letter states a deadline of 10.03.2027."


def test_disclaimer_is_always_present(retriever: Retriever) -> None:
    for name in ("01_residence_permit", "04_broadcast_fee"):
        assert "not legal advice" in _explain_pdf(name, retriever).disclaimer
