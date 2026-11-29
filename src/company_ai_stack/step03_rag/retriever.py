"""Step 3, part 5: question in, best passages out."""

from __future__ import annotations

from collections.abc import Sequence

from .chunking import chunk_document
from .documents import Document
from .embeddings import HashingEmbedder
from .store import Hit, VectorStore


class Retriever:
    def __init__(
        self,
        embedder: HashingEmbedder,
        store: VectorStore,
        min_score: float = 0.2,
    ) -> None:
        self.embedder = embedder
        self.store = store
        self.min_score = min_score

    @classmethod
    def from_documents(
        cls,
        documents: Sequence[Document],
        embedder: HashingEmbedder | None = None,
        min_score: float = 0.2,
    ) -> Retriever:
        """The ingestion pipeline in four lines: chunk, embed, store."""
        embedder = embedder or HashingEmbedder()
        store = VectorStore()
        for document in documents:
            for chunk in chunk_document(document):
                store.add(embedder.embed(f"{chunk.title} {chunk.text}"), chunk)
        return cls(embedder, store, min_score)

    def retrieve(
        self, question: str, k: int = 3, audiences: set[str] | None = None
    ) -> list[Hit]:
        """`audiences` limits the search to documents this person may read (step 5)."""
        allow = None if audiences is None else (lambda c: c.audience in audiences)
        hits = self.store.search(self.embedder.embed(question), k, allow)
        return [hit for hit in hits if hit.score >= self.min_score]
