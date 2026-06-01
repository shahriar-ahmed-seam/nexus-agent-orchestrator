"""Embedding provider.

Two implementations behind one interface:

- `OpenAIEmbedder` — calls the OpenAI embeddings API.
- `HashEmbedder` — deterministic, dependency-free, dimension-stable. Used when
  no API key is configured so the rest of the stack still works end-to-end.
"""

from __future__ import annotations

import hashlib
import math
from abc import ABC, abstractmethod
from collections.abc import Iterable

from ..core.config import get_settings
from ..core.logging import get_logger

log = get_logger(__name__)


class Embedder(ABC):
    dim: int

    @abstractmethod
    async def embed(self, texts: list[str]) -> list[list[float]]: ...

    async def embed_one(self, text: str) -> list[float]:
        return (await self.embed([text]))[0]


class HashEmbedder(Embedder):
    """Deterministic SHA-256-derived vectors normalised to unit length.

    Not a real semantic embedding — but stable across processes, has correct
    dimensionality, and produces meaningful cosine similarity for identical
    or near-identical strings (good enough for hermetic dev/testing).
    """

    def __init__(self, dim: int) -> None:
        self.dim = dim

    async def embed(self, texts: list[str]) -> list[list[float]]:
        return [self._embed_single(t) for t in texts]

    def _embed_single(self, text: str) -> list[float]:
        out: list[float] = []
        seed = text.encode("utf-8")
        i = 0
        while len(out) < self.dim:
            h = hashlib.sha256(seed + i.to_bytes(4, "big")).digest()
            for b in h:
                # Map byte (0..255) -> float in [-1, 1]
                out.append((b - 127.5) / 127.5)
                if len(out) >= self.dim:
                    break
            i += 1
        norm = math.sqrt(sum(v * v for v in out)) or 1.0
        return [v / norm for v in out]


class OpenAIEmbedder(Embedder):
    def __init__(self, model: str, dim: int) -> None:
        self.model = model
        self.dim = dim
        # Imported lazily so the dep is optional in offline mode.
        from langchain_openai import OpenAIEmbeddings

        self._client = OpenAIEmbeddings(model=model)

    async def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        vectors = await self._client.aembed_documents(list(texts))
        return [list(v) for v in vectors]


_embedder: Embedder | None = None


def get_embedder() -> Embedder:
    global _embedder
    if _embedder is not None:
        return _embedder
    settings = get_settings()
    if settings.has_openai:
        try:
            _embedder = OpenAIEmbedder(settings.openai_embedding_model, settings.embedding_dim)
            log.info("embedder.openai", model=settings.openai_embedding_model)
            return _embedder
        except Exception as exc:  # pragma: no cover
            log.warning("embedder.openai_init_failed", error=str(exc))
    _embedder = HashEmbedder(settings.embedding_dim)
    log.info("embedder.hash_fallback", dim=settings.embedding_dim)
    return _embedder


def reset_embedder_for_tests() -> None:
    global _embedder
    _embedder = None


def chunked(iterable: Iterable[str], n: int) -> Iterable[list[str]]:
    batch: list[str] = []
    for x in iterable:
        batch.append(x)
        if len(batch) >= n:
            yield batch
            batch = []
    if batch:
        yield batch
