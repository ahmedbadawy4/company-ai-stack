"""Step 3, part 4: a vector store that finds the chunks closest to a question."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from .chunking import Chunk
from .embeddings import cosine


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float


class VectorStore:
    """A list in memory that is searched one by one.

    A company uses a vector database (or a database with a vector index) that can
    search millions of chunks quickly and filter by metadata. The idea is the same.
    """

    def __init__(self) -> None:
        self._items: list[tuple[list[float], Chunk]] = []

    def add(self, vector: list[float], chunk: Chunk) -> None:
        self._items.append((vector, chunk))

    def search(
        self,
        vector: list[float],
        k: int = 3,
        allow: Callable[[Chunk], bool] | None = None,
    ) -> list[Hit]:
        hits = [
            Hit(chunk, cosine(vector, stored))
            for stored, chunk in self._items
            if allow is None or allow(chunk)
        ]
        hits.sort(key=lambda hit: (-hit.score, hit.chunk.id))
        return hits[:k]
