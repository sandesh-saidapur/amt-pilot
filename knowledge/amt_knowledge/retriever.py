"""Source corpus loading and citation-carrying retrieval.

Week 2 retriever is lexical (TF-IDF with cosine similarity), so it runs with no
network and no model. It is restricted to the source topic that matches the
letter's classified type. Qdrant plus embeddings is the planned upgrade; the
`Retriever` interface stays the same when it arrives.
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

DEFAULT_SOURCES = Path(__file__).resolve().parents[1] / "sources.json"
TOKEN_RE = re.compile(r"[a-zäöüß0-9]+", re.IGNORECASE)
STOPWORDS = {
    "the", "and", "or", "of", "to", "a", "an", "in", "on", "for", "is", "are", "be", "by", "with",
    "der", "die", "das", "und", "oder", "zu", "in", "ist", "sind", "für", "mit", "von", "den", "dem",
    "ein", "eine", "auf", "im", "es", "wird", "werden", "bei", "an", "als", "so", "sie", "wenn",
}


@dataclass(frozen=True)
class Citation:
    source_id: str
    title: str
    url: str
    authority: str
    retrieved: str


@dataclass(frozen=True)
class Chunk:
    text: str
    citation: Citation
    topic: str


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float


def tokenize(text: str) -> list[str]:
    return [t for t in (m.group(0).lower() for m in TOKEN_RE.finditer(text)) if t not in STOPWORDS and len(t) > 1]


def load_chunks(path: Path = DEFAULT_SOURCES) -> list[Chunk]:
    data = json.loads(path.read_text(encoding="utf-8"))
    chunks: list[Chunk] = []
    for source in data["sources"]:
        citation = Citation(
            source_id=source["id"],
            title=source["title"],
            url=source["url"],
            authority=source["authority"],
            retrieved=source["retrieved"],
        )
        for fact in source["facts"]:
            chunks.append(Chunk(text=fact, citation=citation, topic=source["topic"]))
    return chunks


class Retriever:
    def __init__(self, chunks: list[Chunk]) -> None:
        self.chunks = chunks
        self._doc_tokens = [Counter(tokenize(c.text)) for c in chunks]
        n = len(chunks)
        df: Counter[str] = Counter()
        for tokens in self._doc_tokens:
            df.update(tokens.keys())
        self._idf = {term: math.log((1 + n) / (1 + count)) + 1 for term, count in df.items()}

    def _vector(self, tokens: Counter[str]) -> dict[str, float]:
        vec = {t: tf * self._idf.get(t, 0.0) for t, tf in tokens.items() if t in self._idf}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {t: v / norm for t, v in vec.items()}

    def search(self, query: str, topic: str, k: int = 3, min_score: float = 0.05) -> list[Hit]:
        """Return up to k chunks for `topic`, best first. Chunks from other topics are never returned."""
        query_vec = self._vector(Counter(tokenize(query)))
        if not query_vec:
            return []
        hits: list[Hit] = []
        for chunk, tokens in zip(self.chunks, self._doc_tokens):
            if chunk.topic != topic:
                continue
            doc_vec = self._vector(tokens)
            score = sum(weight * doc_vec.get(term, 0.0) for term, weight in query_vec.items())
            if score >= min_score:
                hits.append(Hit(chunk=chunk, score=score))
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:k]


def default_retriever() -> Retriever:
    return Retriever(load_chunks())
