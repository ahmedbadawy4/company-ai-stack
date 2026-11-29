"""Step 8: a trace is the record of one request, step by step.

A real system sends spans like these to an observability backend (OpenTelemetry is the
common standard). Here they are plain objects you can print.

Prompts are logged too, because without them "why was it wrong?" has no answer. They
also hold what employees typed. A real system decides who may read them and for how
long they are kept.
"""

from __future__ import annotations

import json
import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Span:
    name: str
    attributes: dict[str, object] = field(default_factory=dict)
    started: float = 0.0
    ended: float = 0.0

    def set(self, **attributes: object) -> None:
        self.attributes.update(attributes)


@dataclass
class Trace:
    id: str
    attributes: dict[str, object]
    spans: list[Span] = field(default_factory=list)

    @contextmanager
    def span(self, name: str) -> Iterator[Span]:
        span = Span(name, started=time.perf_counter())
        try:
            yield span
        finally:
            span.ended = time.perf_counter()
            self.spans.append(span)

    def explain(self, *, show_prompts: bool = False) -> str:
        """The answer to "why was it wrong?": every step and what it saw."""
        head = "  ".join(f"{key}={value}" for key, value in self.attributes.items())
        lines = [f"trace {self.id}  {head}"]
        for span in self.spans:
            shown = {
                key: value
                for key, value in span.attributes.items()
                if show_prompts or key != "prompt"
            }
            detail = "  ".join(f"{key}={value}" for key, value in shown.items())
            lines.append(f"  {span.name:<13} {detail}")
        return "\n".join(lines)

    def as_dict(self) -> dict[str, object]:
        return {
            "trace_id": self.id,
            "attributes": self.attributes,
            "spans": [
                {
                    "name": span.name,
                    "ms": round((span.ended - span.started) * 1000, 3),
                    **span.attributes,
                }
                for span in self.spans
            ],
        }


class Tracer:
    """Keeps finished traces in memory, and in a JSON Lines file if you give a path."""

    def __init__(self, enabled: bool = True, path: Path | None = None) -> None:
        self.enabled = enabled
        self.path = path
        self.traces: list[Trace] = []

    def begin(self, **attributes: object) -> Trace:
        number = len(self.traces) + 1
        return Trace(f"t-{number:04d}", dict(attributes))

    def finish(self, trace: Trace) -> str | None:
        """Keep the trace. Returns its id, or None when tracing is off."""
        if not self.enabled:
            return None
        self.traces.append(trace)
        if self.path is not None:
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(trace.as_dict(), default=str) + "\n")
        return trace.id
