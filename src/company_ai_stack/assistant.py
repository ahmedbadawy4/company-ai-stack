"""The assistant: one request path with a switch for every layer.

Read `Assistant.ask` from top to bottom. It is the picture of the whole stack.
`Features.up_to(n)` switches on the layers of steps 1 to n, so the same assistant can
be shown with and without any layer. That is how every demo and test in this repo
shows a failure first and the fix second.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from pathlib import Path

from .core import (
    ANONYMOUS,
    SERVICE_ACCOUNT,
    Identity,
    Message,
    Model,
    Reply,
    ToolResult,
)
from .fake_model import FakeModel
from .step02_persona.persona import Persona, build_system_prompt
from .step03_rag.documents import load_documents
from .step03_rag.embeddings import HashingEmbedder
from .step03_rag.retriever import Retriever
from .step03_rag.store import Hit
from .step04_tools.registry import ToolRegistry
from .step04_tools.servers import HRServer, JiraServer, SlackServer
from .step05_access.policy import Policy
from .step06_guardrails.guards import Guardrails
from .step07_cost.cache import SemanticCache
from .step07_cost.meter import CostMeter
from .step07_cost.router import Router
from .step08_observability.tracing import Trace, Tracer

MAX_TOOL_TURNS = 3
REFUSAL = "I can't help with that request."
SOURCE_TAG = re.compile(r"\[source: ([^\]]+)\]")


@dataclass(frozen=True)
class Features:
    """Which layers are on. Step 1 is all off: the plain wrapper."""

    persona: bool = False  # step 2
    retrieval: bool = False  # step 3
    tools: bool = False  # step 4
    access_control: bool = False  # step 5
    guardrails: bool = False  # step 6
    cost_controls: bool = False  # step 7
    tracing: bool = (
        False  # step 8 (steps 9 and 10 test the assistant, they add no layer)
    )

    @classmethod
    def up_to(cls, step: int) -> Features:
        return cls(
            persona=step >= 2,
            retrieval=step >= 3,
            tools=step >= 4,
            access_control=step >= 5,
            guardrails=step >= 6,
            cost_controls=step >= 7,
            tracing=step >= 8,
        )


def format_context(hits: list[Hit]) -> str:
    """The passages the model may answer from, one per line, each with its id."""
    if not hits:
        return "Context: (nothing found)"
    return "Context:\n" + "\n".join(f"[{h.chunk.id}] {h.chunk.text}" for h in hits)


class Assistant:
    """A layer is on when its part is given. Use `build_assistant` to get one."""

    def __init__(
        self,
        *,
        models: dict[str, Model],
        system_prompt: str | None = None,
        retriever: Retriever | None = None,
        registry: ToolRegistry | None = None,
        policy: Policy | None = None,
        guardrails: Guardrails | None = None,
        cache: SemanticCache | None = None,
        router: Router | None = None,
        meter: CostMeter | None = None,
        tracer: Tracer | None = None,
    ) -> None:
        self.models = models
        self.system_prompt = system_prompt
        self.retriever = retriever
        self.registry = registry
        self.policy = policy
        self.guardrails = guardrails
        self.cache = cache
        self.router = router
        self.meter = meter or CostMeter()
        self.tracer = tracer or Tracer(enabled=False)

    def ask(self, text: str, identity: Identity | None = None) -> Reply:
        who = identity or ANONYMOUS
        trace = self.tracer.begin(user=who.user_id, text=text)
        reply = self._answer(text, who, trace)
        reply.trace_id = self.tracer.finish(trace)
        return reply

    def _answer(self, text: str, who: Identity, trace: Trace) -> Reply:
        # Step 6, layer 1: look at the question before the model does.
        if self.guardrails:
            with trace.span("input_guard") as span:
                verdict = self.guardrails.check_input(text)
                span.set(blocked=verdict.blocked, reason=verdict.reason)
            if verdict.blocked:
                return Reply(REFUSAL, blocked_by=verdict.reason)

        # Step 7: reuse an answer made for the same kind of person.
        scope = ",".join(sorted(who.roles))
        if self.cache:
            with trace.span("cache") as span:
                cached = self.cache.get(scope, text)
                span.set(hit=cached is not None)
            if cached is not None:
                return replace(
                    cached, cache_hit=True, model="cache", cost=0.0, trace_id=None
                )

        # Step 7: choose the cheapest model that can do the job.
        model_name = "frontier"
        if self.router:
            with trace.span("route") as span:
                model_name = self.router.choose(text)
                span.set(model=model_name)

        # Steps 2 and 3: the persona, then what the company documents say.
        messages: list[Message] = []
        if self.system_prompt:
            messages.append(Message("system", self.system_prompt))
        if self.retriever:
            audiences = self.policy.audiences(who) if self.policy else None
            with trace.span("retrieve") as span:
                hits = self.retriever.retrieve(text, audiences=audiences)
                span.set(
                    audiences=sorted(audiences) if audiences else "no filter",
                    hits=[
                        f"{h.chunk.id} ({h.chunk.status}, {h.score:.2f})" for h in hits
                    ],
                )
            messages.append(Message("system", format_context(hits)))
        messages.append(Message("user", text))

        reply = self._call_model(self.models[model_name], messages, who, trace)

        # Step 6, layer 3: look at the answer before the person does.
        if self.guardrails:
            with trace.span("output_guard") as span:
                may_see = bool(self.policy and self.policy.allows(who, "salary:read"))
                reply.text, hidden = self.guardrails.filter_output(
                    reply.text, allow_sensitive=may_see
                )
                span.set(hidden=hidden)
        reply.sources = SOURCE_TAG.findall(reply.text)

        if self.cache and not reply.tool_results:  # never cache what a tool returned
            self.cache.put(scope, text, reply)
        return reply

    def _call_model(
        self, model: Model, messages: list[Message], who: Identity, trace: Trace
    ) -> Reply:
        specs = self.registry.specs() if self.registry else ()
        # Step 5: which account do the tools see, the person or the assistant itself?
        acting_as = who if self.policy else SERVICE_ACCOUNT
        results: list[ToolResult] = []
        cost = 0.0
        for _ in range(MAX_TOOL_TURNS):
            with trace.span("model") as span:
                out = model.complete(messages, specs)
                spent = self.meter.record(
                    model.name, out.input_tokens, out.output_tokens
                )
                span.set(
                    model=model.name,
                    input_tokens=out.input_tokens,
                    output_tokens=out.output_tokens,
                    cost=f"{spent:.6f}",
                    prompt=" | ".join(m.content for m in messages),
                )
            cost += spent
            if not out.tool_calls or self.registry is None:
                return Reply(
                    out.text, tool_results=results, model=model.name, cost=cost
                )
            for call in out.tool_calls:
                with trace.span("tool") as span:
                    result = self.registry.call(call, acting_as)
                    span.set(
                        tool=call.name,
                        arguments=call.arguments,
                        acting_as=acting_as.user_id,
                        ok=result.ok,
                    )
                results.append(result)
                messages.append(Message("tool", result.output))
        return Reply(
            "I could not finish that.",
            tool_results=results,
            model=model.name,
            cost=cost,
        )


def build_assistant(
    step: int | Features = 8,
    *,
    persona: Persona | None = None,
    template: str | None = None,
    trace_file: Path | None = None,
) -> Assistant:
    """Put the parts of steps 1 to `step` together (or the layers you pick)."""
    features = step if isinstance(step, Features) else Features.up_to(step)
    embedder = HashingEmbedder()
    policy = Policy() if features.access_control else None
    system_prompt = None
    if features.persona:
        system_prompt = build_system_prompt(
            persona or Persona(), grounded=features.retrieval, template=template
        )
    retriever = None
    if features.retrieval:
        retriever = Retriever.from_documents(load_documents(), embedder)
    registry = None
    if features.tools:
        # The tools get the policy only when access control is on (step 5).
        registry = ToolRegistry(
            [HRServer(policy), JiraServer(policy), SlackServer(policy)]
        )
    return Assistant(
        models={"frontier": FakeModel("frontier"), "small": FakeModel("small")},
        system_prompt=system_prompt,
        retriever=retriever,
        registry=registry,
        policy=policy,
        guardrails=Guardrails() if features.guardrails else None,
        cache=SemanticCache(embedder) if features.cost_controls else None,
        router=Router() if features.cost_controls else None,
        tracer=Tracer(enabled=features.tracing, path=trace_file),
    )
