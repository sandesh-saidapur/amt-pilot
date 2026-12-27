"""Amt-Pilot MCP server (stdio).

Tools: search_official_sources, list_forms, get_form, fill_form,
create_deadline_ics. Everything runs locally and nothing is stored or sent.

Run with:
    PYTHONPATH=docai:knowledge:mcp_server uv run python -m amt_mcp.server
"""

from __future__ import annotations

from datetime import date

from mcp.server.mcpserver import MCPServer
from pydantic import BaseModel

from amt_knowledge import DISCLAIMER, default_retriever
from amt_knowledge.actions import make_deadline_ics

from .forms import FORMS, Form

server = MCPServer(
    "amt-pilot",
    instructions="Tools for German official letters. Results are information, not legal advice. "
    "Cite the URL of every source used. Never claim anything was submitted to an authority.",
)


class SourceHit(BaseModel):
    text: str
    title: str
    url: str
    authority: str
    retrieved: str


class FormInfo(BaseModel):
    id: str
    title: str
    fields: dict[str, str]
    note: str
    source_urls: list[str]


class Draft(BaseModel):
    letter: str
    note: str
    disclaimer: str = DISCLAIMER


def _info(form: Form) -> FormInfo:
    urls = {c.citation.source_id: c.citation.url for c in default_retriever().chunks}
    return FormInfo(
        id=form.id,
        title=form.title,
        fields=form.fields,
        note=form.note,
        source_urls=[urls[s] for s in form.source_ids],
    )


def _form(form_id: str) -> Form:
    if form_id not in FORMS:
        raise ValueError(f"Unknown form '{form_id}'. Available: {', '.join(FORMS)}")
    return FORMS[form_id]


@server.tool()
def search_official_sources(query: str, topic: str) -> list[SourceHit]:
    """Search the official-source corpus. topic is one of: residence_permit, tax,
    health_insurance, broadcast_fee, university. An empty list means there is no
    source: say so, do not answer from memory."""
    return [
        SourceHit(
            text=h.chunk.text,
            title=h.chunk.citation.title,
            url=h.chunk.citation.url,
            authority=h.chunk.citation.authority,
            retrieved=h.chunk.citation.retrieved,
        )
        for h in default_retriever().search(query, topic=topic)
    ]


@server.tool()
def list_forms() -> list[FormInfo]:
    """List the draft letters that can be filled."""
    return [_info(f) for f in FORMS.values()]


@server.tool()
def get_form(form_id: str) -> FormInfo:
    """Show the fields a draft letter needs."""
    return _info(_form(form_id))


@server.tool()
def fill_form(form_id: str, values: dict[str, str]) -> Draft:
    """Fill a draft letter. The user must review, sign and send it themselves."""
    form = _form(form_id)
    missing = [name for name in form.fields if not values.get(name, "").strip()]
    unknown = [name for name in values if name not in form.fields]
    if missing or unknown:
        raise ValueError(f"Missing fields: {missing}. Unknown fields: {unknown}.")
    return Draft(letter=form.body.format(**{k: v.strip() for k, v in values.items()}), note=form.note)


@server.tool()
def create_deadline_ics(due_date: date, summary: str, description: str = "", reminder_days: int = 3) -> str:
    """Return .ics calendar text for a deadline (due_date as YYYY-MM-DD)."""
    if not 0 <= reminder_days <= 60:
        raise ValueError("reminder_days must be between 0 and 60.")
    return make_deadline_ics(due_date, summary, description, reminder_days=reminder_days)


if __name__ == "__main__":
    server.run("stdio")
