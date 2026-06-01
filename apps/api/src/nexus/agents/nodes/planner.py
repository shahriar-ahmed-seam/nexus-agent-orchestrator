"""Planner node — turns the objective into an ordered list of steps."""

from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage

from ..llm import get_chat_llm
from ..state import OrchestratorState

_SYSTEM = (
    "You are a senior planning agent. Given an objective, produce a concise "
    "numbered plan (3-6 steps). Output ONLY the plan, one step per line, "
    "prefixed with '1.', '2.', etc."
)


def _parse_plan(text: str) -> list[str]:
    steps: list[str] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line[:2].rstrip(".").isdigit() or line.startswith(("-", "*")):
            cleaned = line.lstrip("-*0123456789. ").strip()
            if cleaned:
                steps.append(cleaned)
    return steps or [text.strip()]


async def planner_node(state: OrchestratorState) -> OrchestratorState:
    llm = get_chat_llm(temperature=0.1)
    msgs = [
        SystemMessage(content=_SYSTEM),
        HumanMessage(content=f"Objective: {state['objective']}"),
    ]
    resp = await llm.ainvoke(msgs)
    text = resp.content if hasattr(resp, "content") else str(resp)
    plan = _parse_plan(text)
    return {
        "plan": plan,
        "messages": [{"role": "assistant", "node": "planner", "content": text}],
    }
