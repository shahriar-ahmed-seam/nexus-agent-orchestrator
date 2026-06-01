"""Researcher node — invokes GoogleSearch and Calculator tools per plan step."""

from __future__ import annotations

import re
from typing import Any

from ...tools.registry import get_default_registry
from ..state import OrchestratorState

_NUMERIC_RE = re.compile(r"^\s*[-+(]?\s*\d")


def _looks_numeric(step: str) -> bool:
    """Heuristic: step that mentions arithmetic / numeric reasoning."""
    keywords = ("calculate", "compute", "sum", "total", "%", "percent")
    return any(k in step.lower() for k in keywords) or bool(_NUMERIC_RE.match(step))


async def researcher_node(state: OrchestratorState) -> OrchestratorState:
    registry = get_default_registry()
    search = registry.get("google_search")
    calc = registry.get("calculator")
    plan = state.get("plan") or [state.get("objective", "")]

    findings: list[dict[str, Any]] = []
    msg_log: list[dict[str, Any]] = []

    for step in plan[:4]:  # cap iterations to keep runs bounded
        if _looks_numeric(step) and calc is not None:
            # Pull a candidate expression out of the step text.
            expr = re.sub(r"[^0-9+\-*/().% ]", "", step).strip()
            if expr:
                result = await calc.run(expression=expr)
                findings.append(
                    {"step": step, "tool": "calculator", "result": result.output, "ok": result.ok}
                )
                msg_log.append(
                    {
                        "role": "tool",
                        "node": "researcher",
                        "content": f"calculator({expr}) -> {result.output}",
                    }
                )
                continue

        if search is not None:
            result = await search.run(query=step, num=3)
            findings.append(
                {"step": step, "tool": "google_search", "result": result.output, "ok": result.ok}
            )
            msg_log.append(
                {
                    "role": "tool",
                    "node": "researcher",
                    "content": f"google_search({step!r}) -> {len(result.output or [])} results",
                }
            )

    return {"research": findings, "messages": msg_log}
