"""Exercise the tools through real MCP client sessions, in memory and over stdio."""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters

from amt_mcp.server import server

ROOT = Path(__file__).resolve().parents[2]
TOOLS = {"search_official_sources", "list_forms", "get_form", "fill_form", "create_deadline_ics"}
VALUES = {
    "full_name": "Erika Muster",
    "address": "Musterweg 1, 12345 Musterstadt",
    "date": "15.01.2027",
    "contribution_number": "000000000",
    "evidence": "Musterbescheinigung",
}


def call(name: str, arguments: dict):
    async def run():
        async with Client(server) as client:
            return await client.call_tool(name, arguments)

    return asyncio.run(run())


def test_stdio_server_lists_all_tools() -> None:
    path = os.pathsep.join(str(ROOT / d) for d in ("docai", "knowledge", "mcp_server"))
    params = StdioServerParameters(
        command=sys.executable, args=["-m", "amt_mcp.server"], env={**os.environ, "PYTHONPATH": path}
    )

    async def run():
        async with Client(params, read_timeout_seconds=20) as client:
            return await client.list_tools()

    assert {t.name for t in asyncio.run(run()).tools} == TOOLS


def test_search_returns_cited_hits() -> None:
    result = call("search_official_sources", {"query": "Rundfunkbeitrag Zahlung", "topic": "broadcast_fee"})
    assert not result.is_error
    hits = result.structured_content["result"]
    assert hits and all(h["url"].startswith("https://") for h in hits)


def test_search_without_source_returns_empty() -> None:
    result = call("search_official_sources", {"query": "visa", "topic": "residence_permit"})
    assert result.structured_content["result"] == []


def test_fill_form_builds_german_draft() -> None:
    result = call("fill_form", {"form_id": "rundfunk_exemption_cover_letter", "values": VALUES})
    assert not result.is_error
    letter = result.structured_content["letter"]
    assert "Erika Muster" in letter and "000000000" in letter and "{" not in letter
    assert "not legal advice" in result.structured_content["disclaimer"]


def test_fill_form_rejects_missing_fields() -> None:
    result = call("fill_form", {"form_id": "rundfunk_exemption_cover_letter", "values": {"full_name": "E"}})
    assert result.is_error


def test_unknown_form_is_an_error() -> None:
    assert call("get_form", {"form_id": "nope"}).is_error


def test_create_deadline_ics() -> None:
    result = call("create_deadline_ics", {"due_date": "2027-03-10", "summary": "Pay"})
    assert "DTSTART;VALUE=DATE:20270310" in result.content[0].text
