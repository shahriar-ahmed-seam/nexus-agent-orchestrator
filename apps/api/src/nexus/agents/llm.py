"""LLM provider with offline fallback.

Returns a `langchain_core.language_models.BaseChatModel`-shaped client.
- With `OPENAI_API_KEY`: ChatOpenAI.
- Without: a deterministic FakeListChatModel cycling canned responses, so the
  whole graph can be exercised in CI / dev without network.
"""

from __future__ import annotations

from typing import Any

from ..core.config import get_settings
from ..core.logging import get_logger

log = get_logger(__name__)

_FAKE_RESPONSES = [
    (
        "PLAN:\n"
        "1. Identify the core question.\n"
        "2. Gather supporting facts via search.\n"
        "3. Draft a concise answer."
    ),
    (
        "RESEARCH:\n"
        "- Result A: relevant background.\n"
        "- Result B: corroborating data.\n"
        "Recommendation: synthesise A and B."
    ),
    (
        "ANSWER:\n"
        "Based on the plan and research, the response is structured, "
        "complete, and addresses the objective directly."
    ),
    (
        "CRITIQUE:\n"
        "Strengths: clear structure, on-topic.\n"
        "Weaknesses: none blocking.\n"
        "Verdict: APPROVE."
    ),
]


def get_chat_llm(*, temperature: float = 0.2, model: str | None = None) -> Any:
    settings = get_settings()
    if settings.has_openai:
        try:
            from langchain_openai import ChatOpenAI

            return ChatOpenAI(
                model=model or settings.openai_chat_model,
                temperature=temperature,
                streaming=True,
            )
        except Exception as exc:  # pragma: no cover
            log.warning("llm.openai_init_failed", error=str(exc))

    from langchain_community.chat_models.fake import FakeListChatModel

    return FakeListChatModel(responses=_FAKE_RESPONSES)
