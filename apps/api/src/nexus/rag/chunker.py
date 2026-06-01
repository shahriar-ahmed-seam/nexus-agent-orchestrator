"""Token-aware text chunker.

Uses tiktoken (cl100k_base) when available — it matches OpenAI embedding
tokenisation. Falls back to a 4-char-per-token approximation otherwise. The
fallback is acceptable for offline/dev runs where embeddings are hashed.
"""

from __future__ import annotations

from dataclasses import dataclass

try:  # pragma: no cover - import guard
    import tiktoken

    _ENC = tiktoken.get_encoding("cl100k_base")

    def _encode(s: str) -> list[int]:
        return _ENC.encode(s)

    def _decode(tokens: list[int]) -> str:
        return _ENC.decode(tokens)

    _TOKEN_MODE = True
except Exception:  # pragma: no cover

    def _encode(s: str) -> list[int]:
        # Treat each 4 chars as a "token" — rough but stable.
        return [ord(c) for c in s]

    def _decode(tokens: list[int]) -> str:
        return "".join(chr(t) for t in tokens)

    _TOKEN_MODE = False


@dataclass(slots=True)
class Chunk:
    index: int
    text: str
    token_count: int


def chunk_text(
    text: str, *, max_tokens: int = 512, overlap: int = 64
) -> list[Chunk]:
    """Split `text` into overlapping windows of <= `max_tokens` tokens."""
    if max_tokens <= 0:
        raise ValueError("max_tokens must be positive")
    if overlap < 0 or overlap >= max_tokens:
        raise ValueError("overlap must be >= 0 and < max_tokens")

    text = text.strip()
    if not text:
        return []

    tokens = _encode(text)
    chunks: list[Chunk] = []
    step = max_tokens - overlap
    i = 0
    idx = 0
    while i < len(tokens):
        window = tokens[i : i + max_tokens]
        chunk_text_value = _decode(window).strip()
        if chunk_text_value:
            chunks.append(Chunk(index=idx, text=chunk_text_value, token_count=len(window)))
            idx += 1
        i += step
    return chunks
