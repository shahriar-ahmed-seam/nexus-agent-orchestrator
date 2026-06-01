"""Coder/synthesis node — produces the final answer from plan + research."""

from __future__ import annotations

import json

from langchain_core.messages import HumanMessage, SystemMessage

from ..llm import get_chat_llm
from ..state import OrchestratorState

_SYSTEM = (
    "You are a senior synthesis agent. Given an objective, a plan, and "
    "research findings, produce a clear, complete answer. Cite tool outputs "
    "where relevant. Do not invent facts beyond the research."
)


async def coder_node(state: OrchestratorState) -> OrchestratorState:
    llm = get_chat_llm(temperature=0.2)
    payload = {
        "objective": state.get("objective", ""),
        "plan": state.get("plan", []),
        "research": state.get("research", []),
    }
    msgs = [
        SystemMessage(content=_SYSTEM),
        HumanMessage(content=json.dumps(payload, indent=2, default=str)),
    ]
    resp = await llm.ainvoke(msgs)
    text = resp.content if hasattr(resp, "content") else str(resp)
    return {
        "code": text,
        "final": text,
        "messages": [{"role": "assistant", "node": "coder", "content": text}],
    }
