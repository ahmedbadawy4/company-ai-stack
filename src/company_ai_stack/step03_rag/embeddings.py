"""Step 3, part 3: turn text into numbers so that similar texts get similar numbers.

This toy embedder counts words into buckets and scales the result to length 1, so
texts that share words end up close together. A real embedding model also puts texts
that share *meaning* close together ("holiday" and "vacation"). Your turn: swap it in.
"""

from __future__ import annotations

import math
import zlib

from ..core import words

# Words that carry no topic. Leaving them out keeps "what is our leave policy" close
# to "leave policy".
STOPWORDS = frozenset(
    {
        *("the", "a", "an", "is", "are", "do", "does", "i", "we", "you", "our", "my"),
        *("of", "to", "and", "or", "in", "on", "for", "what", "s", "how", "many"),
        *("much", "get", "can", "it", "that", "this", "with", "at", "by", "be", "me"),
        *("there", "please"),
    }
)
# A real model learns that these mean the same. Here we have to say it.
SYNONYMS = {"hello": "hi", "hey": "hi", "greetings": "hi"}


def _normalise(word: str) -> str:
    word = SYNONYMS.get(word, word)
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        word = word[:-1]
    return word


class HashingEmbedder:
    def __init__(self, dim: int = 512) -> None:
        self.dim = dim

    def embed(self, text: str) -> list[float]:
        vector = [0.0] * self.dim
        for word in words(text):
            if word not in STOPWORDS:
                vector[zlib.crc32(_normalise(word).encode()) % self.dim] += 1.0
        norm = math.sqrt(sum(v * v for v in vector))
        return [v / norm for v in vector] if norm else vector


def cosine(a: list[float], b: list[float]) -> float:
    """Similarity of two vectors of length 1: 1.0 means the same direction."""
    return sum(x * y for x, y in zip(a, b, strict=True))
