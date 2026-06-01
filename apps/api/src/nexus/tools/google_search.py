"""Google Search tool.

When `GOOGLE_API_KEY` and `GOOGLE_CSE_ID` are configured, queries the Custom
Search JSON API. Otherwise returns a deterministic offline fixture so graphs
still execute and tests stay hermetic.
"""

from __future__ import annotations

from typing import Any

import httpx

from ..core.config import get_settings
from ..core.logging import get_logger
from .base import Tool, ToolResult

log = get_logger(__name__)

_ENDPOINT = "https://www.googleapis.com/customsearch/v1"


def _offline_fixture(query: str, n: int) -> list[dict[str, str]]:
    return [
        {
            "title": f"[offline #{i + 1}] {query}",
            "link": f"https://example.invalid/search?q={query}&i={i + 1}",
            "snippet": (
                f"Offline fixture result {i + 1} for '{query}'. "
                "Set GOOGLE_API_KEY + GOOGLE_CSE_ID for real search."
            ),
        }
        for i in range(n)
    ]


class GoogleSearchTool(Tool):
    name = "google_search"
    description = (
        "Search the web via Google Custom Search and return the top results "
        "(title, link, snippet). Use for factual lookups."
    )
    input_schema: dict[str, Any] = {
        "type": "object",
        "properties": {
            "query": {"type": "string", "description": "Search query."},
            "num": {
                "type": "integer",
                "description": "Number of results (1-10).",
                "minimum": 1,
                "maximum": 10,
                "default": 3,
            },
        },
        "required": ["query"],
        "additionalProperties": False,
    }

    async def run(self, *, query: str, num: int = 3, **_: Any) -> ToolResult:
        settings = get_settings()
        num = max(1, min(10, int(num)))

        if not settings.has_google_search:
            return ToolResult(
                ok=True,
                output=_offline_fixture(query, num),
                meta={"mode": "offline_fixture"},
            )

        params = {
            "key": settings.google_api_key,
            "cx": settings.google_cse_id,
            "q": query,
            "num": num,
        }
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(_ENDPOINT, params=params)
                resp.raise_for_status()
                data = resp.json()
        except httpx.HTTPError as exc:
            log.warning("google_search.http_error", error=str(exc))
            return ToolResult(ok=False, output=None, error=str(exc))

        items = [
            {
                "title": item.get("title", ""),
                "link": item.get("link", ""),
                "snippet": item.get("snippet", ""),
            }
            for item in data.get("items", [])
        ]
        return ToolResult(ok=True, output=items, meta={"mode": "live"})
