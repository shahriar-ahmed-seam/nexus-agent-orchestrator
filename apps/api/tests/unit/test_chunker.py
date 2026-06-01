"""Chunker unit tests."""

from __future__ import annotations

import pytest

from nexus.rag.chunker import chunk_text


def test_chunk_text_empty() -> None:
    assert chunk_text("") == []
    assert chunk_text("   \n\n   ") == []


def test_chunk_text_single_chunk_for_short_input() -> None:
    chunks = chunk_text("hello world", max_tokens=512, overlap=0)
    assert len(chunks) == 1
    assert chunks[0].text == "hello world"
    assert chunks[0].index == 0


def test_chunk_text_overlapping_windows() -> None:
    text = " ".join(f"word{i}" for i in range(200))
    chunks = chunk_text(text, max_tokens=64, overlap=8)
    assert len(chunks) >= 2
    for i, c in enumerate(chunks):
        assert c.index == i
        assert c.token_count <= 64


def test_chunk_text_invalid_overlap() -> None:
    with pytest.raises(ValueError):
        chunk_text("x", max_tokens=10, overlap=10)
    with pytest.raises(ValueError):
        chunk_text("x", max_tokens=0, overlap=0)
