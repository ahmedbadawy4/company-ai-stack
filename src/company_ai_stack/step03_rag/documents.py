"""Step 3, part 1: load the company documents."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "policies"


@dataclass(frozen=True)
class Document:
    id: str
    title: str
    status: str  # "current" or "superseded"
    audience: str  # "all", or a role such as "hr" (step 5 uses it)
    text: str


def parse_document(doc_id: str, raw: str) -> Document:
    """A document is a few `key: value` lines, a blank line, then the text."""
    head, _, body = raw.partition("\n\n")
    meta: dict[str, str] = {}
    for line in head.splitlines():
        key, _, value = line.partition(":")
        meta[key.strip().lower()] = value.strip()
    return Document(
        id=doc_id,
        title=meta.get("title", doc_id),
        status=meta.get("status", "current"),
        audience=meta.get("audience", "all"),
        text=body.strip(),
    )


def load_documents(directory: Path = DATA_DIR) -> list[Document]:
    return [
        parse_document(path.stem, path.read_text(encoding="utf-8"))
        for path in sorted(directory.glob("*.md"))
    ]
