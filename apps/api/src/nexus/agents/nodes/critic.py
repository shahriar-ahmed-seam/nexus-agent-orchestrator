"""Critic node — short QA verdict on the coder's output."""

from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage

from ..llm import get_chat_llm
from ..state import OrchestratorState

_SYSTEM = (
    "You are a critical reviewer. Given an objective and a draft answer, "
    "respond with: 'APPROVE' or 'REVISE: <reason>'. Keep it under 200 chars."
)


async def critic_node(state: OrchestratorState) -> OrchestratorState:
    llm = get_chat_llm(temperature=0.0)
    msgs = [
        SystemMessage(content=_SYSTEM),
        HumanMessage(
            content=(
                f"Objective: {state.get('objective', '')}\n\n"
                f"Draft:\n{state.get('code', '')}"
            )
        ),
    ]
    resp = await llm.ainvoke(msgs)
    text = resp.content if hasattr(resp, "content") else str(resp)
    return {
        "critique": text,
        "messages": [{"role": "assistant", "node": "critic", "content": text}],
    }
