"""HashEmbedder determinism tests."""

from __future__ import annotations

import math

import pytest

from nexus.rag.embedder import HashEmbedder


@pytest.mark.asyncio
async def test_hash_embedder_dimension() -> None:
    e = HashEmbedder(dim=128)
    [v] = await e.embed(["hello"])
    assert len(v) == 128


@pytest.mark.asyncio
async def test_hash_embedder_unit_norm() -> None:
    e = HashEmbedder(dim=64)
    [v] = await e.embed(["payload"])
    norm = math.sqrt(sum(x * x for x in v))
    assert norm == pytest.approx(1.0, abs=1e-6)


@pytest.mark.asyncio
async def test_hash_embedder_deterministic() -> None:
    e = HashEmbedder(dim=64)
    [a] = await e.embed(["same input"])
    [b] = await e.embed(["same input"])
    assert a == b


@pytest.mark.asyncio
async def test_hash_embedder_distinguishes_inputs() -> None:
    e = HashEmbedder(dim=64)
    [a] = await e.embed(["first"])
    [b] = await e.embed(["second"])
    assert a != b
