# Amt-Pilot

An AI guide through German bureaucracy for international students. Upload an official letter; Amt-Pilot
explains it in plain English, extracts the deadline, amounts and reference number, and cites sources.

**Information only, not legal advice.** For decisions, contact the issuing office.

## Status: Week 2

Week 1 (done):
- Document AI pipeline (`docai/`): PDF text layer first, OCR fallback hook, classifier, and field extraction to
  the `LetterExtraction` JSON schema (`docai/amt_docai/schema.py`).
- Evaluation on 5 synthetic letters (`eval/`). The test gate is 95% key-field accuracy (sender, deadline,
  amount, reference number).
- React + TypeScript upload UI (`apps/web/`), Docker Compose with Ollama and Qdrant, GitHub Actions CI.

Week 2 (in progress):
- Official-source corpus (`knowledge/sources.json`). Each fact is paraphrased from a page we fetched on
  2026-12-01, with its URL and retrieval date. Known gaps are listed in the file.
- Retrieval (`knowledge/amt_knowledge/retriever.py`): lexical TF-IDF, restricted to the letter's topic.
  It runs with no network or model. Qdrant and embeddings are the planned upgrade.
- English explanation with numbered citations (`knowledge/amt_knowledge/explain.py`). The guardrail: if no
  source covers the letter type, the answer says so instead of guessing.
- `POST /api/letters/explain` returns the explanation, citations and disclaimer.

Week 3 (in progress):
- Action checklist and calendar download (`POST /api/letters/deadline.ics`).
- MCP server (`mcp_server/`): source search, draft letters (not official forms) and `.ics` deadlines.

Not built yet: first users, OCR for scans and photos (Tesseract is optional and not installed here), local LLM wording,
residence-permit and university sources, and the agents.

## Layout

```
apps/api/      FastAPI backend
apps/web/      React + TypeScript (Vite)
docai/         OCR and extraction
eval/          synthetic test letters and generator
mcp_server/    MCP tools
agents/        router and specialist agents (v2)
knowledge/     crawlers, graph, vector index (v2)
```

## Run the tests

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv sync --extra dev
uv run pytest -q
```

## Run locally

```bash
PYTHONPATH=docai:knowledge:apps/api uv run uvicorn app.main:app --app-dir apps/api --port 8000
```

```bash
cd apps/web && npm install && npm run dev
```

Open http://localhost:5173. Dev requests to `/api` are proxied to port 8000.

## Run with Docker

```bash
docker compose up --build
```

## Privacy

- Letters are processed locally and are not stored. Uploads go to a temp file that is deleted after parsing.
- Test data is synthetic. Fictional authorities, names and numbers are used throughout `eval/letters/`.
  Never commit real letters.
