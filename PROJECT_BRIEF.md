# Amt-Pilot: an AI guide through German bureaucracy for international students

## One-line pitch
Upload a German official letter (Ausländerbehörde, Finanzamt, Krankenkasse, Rundfunkbeitrag, university). Amt-Pilot
reads it, explains it in plain English, tells you the deadline and what to do, cites the official source, and
pre-fills the reply or form. It runs fully on a **local LLM**, so personal documents never leave the laptop.

## Why it matters (the story for recruiters)
- Real problem you have lived through as an Indian student in Germany: letters in legal German, short deadlines,
  costly mistakes.
- Real users: thousands of international students at TH Deggendorf and other universities, so you can collect
  feedback and usage numbers.
- Technically it covers what German employers ask for most: **AI agents, MCP, A2A, GraphRAG, Document AI,
  local LLMs, guardrails, evaluation, GDPR**.

## Scope
**MVP (weeks 1–3)**
1. Upload a PDF or photo of a letter → OCR + layout extraction.
2. Classify the letter (sender, type, deadline, amounts, reference number).
3. Explain it in English (and optionally Hindi/Kannada) with **citations to official sources**.
4. Action checklist + deadline added to a calendar file (.ics).
5. Draft a reply or fill a known form (e.g. Rundfunkbeitrag exemption, change of address).

**v2 (weeks 4–5)**
- Specialist agents per authority (Ausländerbehörde, Finanzamt, Krankenkasse, Beitragsservice, University) that
  coordinate via **A2A**.
- Official knowledge as a **graph (GraphRAG)**: laws → procedures → forms → deadlines → offices.
- Evaluation set + guardrails; public demo with anonymised sample letters.

**Out of scope:** submitting anything to authorities; legal advice (see Risks).

## Architecture
```
Letter (PDF/photo)
  → Document AI: Docling or PaddleOCR + a vision LLM (e.g. Qwen2.5-VL via Ollama) → structured JSON
  → Router agent (LangGraph) ──A2A──► specialist agents (Ausländerbehörde | Finanzamt | Krankenkasse | Beitragsservice)
        │                                   │
        └── MCP tools (your own MCP server): search_official_sources, get_form, fill_form, create_deadline_ics
  → Knowledge: GraphRAG (Neo4j or Microsoft GraphRAG) + vector index (Qdrant) over official pages
  → Guardrails: answer only from cited sources, refuse legal advice, PII stays local
  → FastAPI backend (async, OAuth2 for multi-user mode) → React + TypeScript frontend
```

## Tech stack
| Area | Tools |
|---|---|
| Agents | LangGraph, **MCP** (official Python SDK `mcp`), **A2A** protocol (Linux Foundation / Google spec) |
| LLMs | **Ollama** locally (Llama 3.x / Qwen 2.5 / Mistral), optional Claude/OpenAI API for comparison |
| Document AI | Docling, PaddleOCR or Tesseract, a vision LLM for layout and handwriting |
| Retrieval | **GraphRAG** (Neo4j + LangChain graph tools or Microsoft GraphRAG), Qdrant for vectors |
| Backend / frontend | FastAPI (async), Pydantic, **React + TypeScript** (Vite) |
| Quality | Evaluation set (pytest + DeepEval or Ragas), guardrails (refusals, citation check) |
| Ops | Docker Compose, GitHub Actions CI |

## Data and sources (all public)
- Official pages only: BAMF, make-it-in-germany.com, Bundesministerium der Finanzen / ELSTER help,
  rundfunkbeitrag.de, Bürgerservice and Ausländerbehörde Landkreis Deggendorf, your university's international office.
- Store each source with URL + retrieval date so every answer can cite it.
- Sample letters: create **synthetic** letters from public templates, plus your own letters with all personal
  data blacked out. Never commit real personal documents to Git.

## Milestones
| Week | Deliverable |
|---|---|
| 1 | OCR pipeline + letter classifier on 20 sample letters; JSON schema for extracted fields |
| 2 | RAG over official sources with citations; English explanation + deadline extraction |
| 3 | MCP server (search, forms, .ics); React UI; first users from your university |
| 4 | Specialist agents + **A2A**; knowledge graph (GraphRAG) |
| 5 | Evaluation set (≥60 letters), guardrails, demo video, README in English + German summary |

## Numbers to aim for (put them in the README and CV)
- Field extraction accuracy (sender, deadline, amount, reference) ≥ 95% on the test set.
- ≥ 90% of answers with a correct official citation; 0 answers without a source.
- Local vs. cloud LLM: latency and quality side by side.
- Real users: e.g. "used by 40 students in the first month".

## Risks and rules
- **Legal advice:** in Germany, legal advice is regulated (Rechtsdienstleistungsgesetz). Present answers as
  *information with sources*, add a clear disclaimer, and point users to the official office for decisions.
- **Privacy / GDPR:** process documents locally; don't store letters by default; anonymise anything used for evaluation.
- Keep it separate from any AgilXAI work (NDA).

## Repo layout
```
amt-pilot/
  apps/api/            FastAPI, agents, MCP client
  apps/web/            React + TypeScript
  mcp_server/          MCP tools (sources, forms, ics)
  agents/              router + specialist agents, A2A cards
  knowledge/           crawlers, graph builder, vector index
  docai/               OCR + extraction
  eval/                test letters (synthetic/anonymised) + metrics
  docker-compose.yml   README.md   README.de.md
```

## Kickoff prompt for the first Cowork chat in this folder
> Read PROJECT_BRIEF.md. Set up the repo skeleton from "Repo layout" with Python 3.12 (uv), FastAPI, a React +
> TypeScript app, Docker Compose with Ollama and Qdrant, and GitHub Actions running tests. Then build Week 1:
> an OCR + extraction pipeline that turns a letter PDF into the JSON schema below, tested on 5 synthetic letters.
> Don't use any real personal data.

## CV bullet (fill in real numbers when done)
**Amt-Pilot** — privacy-first AI assistant for German bureaucracy: local LLM, Document AI, multi-agent system
(LangGraph, MCP, A2A) with GraphRAG citations; XX% field-extraction accuracy, used by XX students.
