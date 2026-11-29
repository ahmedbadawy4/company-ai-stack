"""Step 3, part 2: cut documents into pieces small enough to put in a prompt."""

from __future__ import annotations

from dataclasses import dataclass

from .documents import Document


@dataclass(frozen=True)
class Chunk:
    id: str  # "<document id>#<number>"
    doc_id: str
    title: str
    status: str
    audience: str
    text: str


def chunk_document(doc: Document, max_words: int = 60) -> list[Chunk]:
    """Group whole paragraphs until a chunk would pass `max_words`.

    Simple on purpose. A paragraph longer than `max_words` stays in one piece.
    Your turn: split long paragraphs by sentence and let chunks overlap.
    """
    paragraphs = [p.strip() for p in doc.text.split("\n\n") if p.strip()]
    pieces: list[str] = []
    current: list[str] = []
    for paragraph in paragraphs:
        if current and len(" ".join([*current, paragraph]).split()) > max_words:
            pieces.append(" ".join(current))
            current = []
        current.append(paragraph)
    if current:
        pieces.append(" ".join(current))
    return [
        Chunk(f"{doc.id}#{n}", doc.id, doc.title, doc.status, doc.audience, text)
        for n, text in enumerate(pieces)
    ]
