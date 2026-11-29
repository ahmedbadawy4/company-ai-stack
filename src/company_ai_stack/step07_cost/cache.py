"""Step 7, part 1: reuse an earlier answer for a question that means the same."""

from __future__ import annotations

from ..core import Reply
from ..step03_rag.embeddings import HashingEmbedder, cosine


class SemanticCache:
    """Matches by similarity of meaning, not by exact text ("Hi", "hi!", "hello").

    The cache is split by `scope`. Without that, an answer made for an HR user could
    be served to an intern who asks the same thing. Cache hits skip every check in
    the model call, so the scope must carry everything that decides who may see what.
    """

    def __init__(
        self, embedder: HashingEmbedder | None = None, threshold: float = 0.9
    ) -> None:
        self.embedder = embedder or HashingEmbedder()
        self.threshold = threshold
        self._entries: list[tuple[str, list[float], Reply]] = []

    def get(self, scope: str, text: str) -> Reply | None:
        vector = self.embedder.embed(text)
        best: Reply | None = None
        best_score = 0.0
        for entry_scope, stored, reply in self._entries:
            if entry_scope != scope:
                continue
            score = cosine(vector, stored)
            if score > best_score:
                best, best_score = reply, score
        return best if best_score >= self.threshold else None

    def put(self, scope: str, text: str, reply: Reply) -> None:
        self._entries.append((scope, self.embedder.embed(text), reply))
