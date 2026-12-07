"""Value types + the provider-neutral interface for the LLM layer (BQB-019A).

Local-first, provider-agnostic (ADR-0003). These are the shared vocabulary every
later LLM task builds on: the concrete providers (``LocalOllamaProvider`` BQB-019B,
``ClaudeProvider`` BQB-019C), the ``LLMGateway`` (BQB-019D) and the ``ModelRouter``
(BQB-020). Nothing here imports Ollama or Anthropic — the platform depends only on the
:class:`LLMProvider` seam (instruction §5), so a backend can be swapped without touching
business logic.

Plain stdlib dataclasses / enums (no third-party imports), exactly like the deterministic
safety layer (``core.scope`` / ``core.policy`` / ``core.autonomy``, ADR-0011/0013), so
the type + boundary matrix runs on the pip-less dev box with zero skips.

**Sensitivity is a hard security boundary (ADR-0014).** The four classes below fix where
content may go: SENSITIVE never leaves the box, SECRET reaches no model without explicit
authorisation. This binds ``LLM_ARCHITECTURE.md`` §Sensitivity and ``THREAT_MODEL.md`` T4
(credential/data leakage) and reconciles the hybrid-LLM instruction's §10 with the
existing local-only boundary — the LLM is an advisory assistant, never an exfiltration
path.
"""

from __future__ import annotations

import enum
import uuid
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from typing import Protocol, runtime_checkable

# --- sensitivity (the hard boundary) ---------------------------------------


class SensitivityClass(enum.IntEnum):
    """Where content is allowed to be sent (instruction §10; ADR-0014). Ordered, so a
    threshold comparison ("at least SENSITIVE") reads naturally. Default routing:

    * ``PUBLIC``    — local allowed; external allowed.
    * ``INTERNAL``  — local allowed; external allowed (subject to policy).
    * ``SENSITIVE`` — **local only** (targets, live scope, evidence, findings). Never to
      an external provider — the existing hard boundary wins over the instruction's
      "prefer CLAUDE" (ADR-0014).
    * ``SECRET``    — **no model at all** (credentials, tokens, keys) unless a human
      explicitly authorises it.
    """

    PUBLIC = 0
    INTERNAL = 1
    SENSITIVE = 2
    SECRET = 3

    @property
    def local_allowed(self) -> bool:
        """May this content be sent to a LOCAL model? Everything except ``SECRET``,
        which needs explicit authorisation even on-device."""
        return self is not SensitivityClass.SECRET

    @property
    def external_allowed(self) -> bool:
        """May this content leave the box to an EXTERNAL provider (e.g. Claude)? Only the
        non-sensitive classes; ``SENSITIVE``/``SECRET`` never do (ADR-0014, T4)."""
        return self in (SensitivityClass.PUBLIC, SensitivityClass.INTERNAL)


# --- providers & routing ---------------------------------------------------


class Provider(enum.Enum):
    """A concrete inference backend behind the gateway. Extensible: adding a provider
    must not require changing the router (instruction §5).

    ``LOCAL_OLLAMA`` and ``LOCAL_XINFERENCE`` are the two interchangeable on-device
    backends (ADR-0050): both are loopback-only, both serve the same
    ``RoutingMode.LOCAL`` slot, and exactly one is registered per deployment
    (``LOCAL_LLM_BACKEND`` env var, :func:`core.llm.factory.local_provider_from_env`).
    The router never distinguishes them — only ``.is_local`` matters to routing."""

    LOCAL_OLLAMA = "local_ollama"
    LOCAL_XINFERENCE = "local_xinference"
    CLAUDE = "claude"

    @property
    def is_local(self) -> bool:
        return self in (Provider.LOCAL_OLLAMA, Provider.LOCAL_XINFERENCE)


class RoutingMode(enum.Enum):
    """The ``ModelRouter``'s four modes (instruction §3/§8). ``HYBRID`` = local drafts,
    Claude validates; ``HUMAN`` = escalate to a person (never an LLM-only decision)."""

    LOCAL = "local"
    CLAUDE = "claude"
    HYBRID = "hybrid"
    HUMAN = "human"


class TaskType(enum.Enum):
    """What the caller is asking for — the routing input the ``ModelRouter`` classifies
    (instruction §8). Only the vocabulary lives here; the task→mode policy is BQB-020.
    ``UNKNOWN`` exists so an unrecognised task fails closed (escalate, never silently
    run LOCAL)."""

    # local-suitable — cheap / simple
    SUMMARISATION = "summarisation"
    LOG_SUMMARISATION = "log_summarisation"
    EXTRACTION = "extraction"
    CLASSIFICATION = "classification"
    TRANSFORMATION = "transformation"
    DOC_DRAFTING = "doc_drafting"
    CODE_EXPLAIN = "code_explain"
    FORMATTING = "formatting"
    CHAT = "chat"  # interactive dashboard chat against the local model (ad hoc, 2026-08-12)
    # claude-required — complex / security / architecture
    ARCHITECTURE = "architecture"
    DEBUGGING = "debugging"
    REFACTORING = "refactoring"
    SECURITY_REASONING = "security_reasoning"
    THREAT_MODELLING = "threat_modelling"
    CODE_REVIEW = "code_review"
    RAG_REASONING = "rag_reasoning"
    # hybrid — local candidates → Claude validates
    TEST_GENERATION = "test_generation"
    LOG_ANALYSIS = "log_analysis"
    RESEARCH_SUMMARY = "research_summary"
    DUPLICATE_ANALYSIS = "duplicate_analysis"
    CANDIDATE_FINDING = "candidate_finding"
    # fail-closed
    UNKNOWN = "unknown"


# --- provenance & errors ---------------------------------------------------


class ProvenanceClass(enum.Enum):
    """The evidence discipline every model conclusion carries (``LLM_ARCHITECTURE.md``
    §Evidence; instruction §13). An ``INFERENCE`` is never treated as a ``FACT``; a
    ``HYPOTHESIS`` never becomes a report without validation."""

    FACT = "fact"
    INFERENCE = "inference"
    HYPOTHESIS = "hypothesis"
    UNKNOWN = "unknown"


class ErrorClass(enum.Enum):
    """Typed failure classification (instruction §4/§16/§17), so the gateway/router can
    decide fallback vs stop without string-matching. ``QUALITY_BELOW_THRESHOLD`` is the
    quality-gate reject (instruction §20)."""

    TIMEOUT = "timeout"
    UNAVAILABLE = "unavailable"
    OUT_OF_MEMORY = "out_of_memory"
    CONTEXT_TOO_LARGE = "context_too_large"
    MALFORMED_RESPONSE = "malformed_response"
    QUALITY_BELOW_THRESHOLD = "quality_below_threshold"
    RATE_LIMITED = "rate_limited"
    AUTH = "auth"
    UNKNOWN = "unknown"


# --- request / response ----------------------------------------------------


def _new_request_id() -> str:
    return uuid.uuid4().hex


@dataclass(frozen=True)
class LLMRequest:
    """One inference request handed to the gateway. Carries the routing inputs
    (``task_type``, ``sensitivity``, context size) but **no secrets** — credentials are
    never placed in a prompt (``SECURITY.md``; instruction §10). ``sensitivity`` defaults
    to ``SENSITIVE`` so a caller who forgets to classify keeps content on-device — fail
    closed (ADR-0014)."""

    task_type: TaskType
    prompt: str
    context: str = ""
    sensitivity: SensitivityClass = SensitivityClass.SENSITIVE
    max_tokens: int | None = None
    temperature: float = 0.0  # deterministic by default
    timeout: float = 30.0
    request_id: str = field(default_factory=_new_request_id)
    metadata: Mapping[str, str] = field(default_factory=dict)

    @property
    def context_size(self) -> int:
        """Character length of ``prompt`` + ``context`` — a cheap proxy for the token
        budget / context-window routing input until a real tokeniser is wired at
        BQB-019D."""
        return len(self.prompt) + len(self.context)


@dataclass(frozen=True)
class LLMResponse:
    """The gateway's answer, plus the full accounting the metering layer (BQB-019D) and
    the observability trail need: which provider/model produced it, the routing mode,
    token/latency/cost, and the provenance/validation state. ``estimated_cost`` is
    ``0.0`` for local inference (still track latency/tokens for cost-saved metrics,
    instruction §17/§18). ``validated`` starts ``False`` — local output is not a trusted
    fact until a validator or human confirms it (instruction §20)."""

    request_id: str
    provider: Provider
    model: str
    routing: RoutingMode
    task_type: TaskType
    sensitivity: SensitivityClass
    text: str = ""
    success: bool = True
    error_class: ErrorClass | None = None
    error_detail: str = ""
    input_tokens: int | None = None
    output_tokens: int | None = None
    context_size: int | None = None
    latency_seconds: float = 0.0
    estimated_cost: float = 0.0
    provenance: ProvenanceClass = ProvenanceClass.UNKNOWN
    validated: bool = False
    confidence: float | None = None
    fallback: bool = False  # produced after a LOCAL failure fell back (instruction §16)
    timestamp: datetime | None = None

    @property
    def failed(self) -> bool:
        return not self.success

    @property
    def is_local(self) -> bool:
        return self.provider.is_local

    @classmethod
    def failure(
        cls,
        request: LLMRequest,
        *,
        provider: Provider,
        model: str,
        routing: RoutingMode,
        error_class: ErrorClass,
        detail: str = "",
        latency_seconds: float = 0.0,
        fallback: bool = False,
    ) -> LLMResponse:
        """Build a typed failure response carrying the request's identity, so a failed
        call is still fully auditable (instruction §16). Never trusted, never validated."""
        return cls(
            request_id=request.request_id,
            provider=provider,
            model=model,
            routing=routing,
            task_type=request.task_type,
            sensitivity=request.sensitivity,
            success=False,
            error_class=error_class,
            error_detail=detail,
            context_size=request.context_size,
            latency_seconds=latency_seconds,
            fallback=fallback,
        )


# --- provider-neutral interface --------------------------------------------


@runtime_checkable
class LLMProvider(Protocol):
    """The seam the gateway depends on. Concrete providers (``LocalOllamaProvider``,
    ``ClaudeProvider``) implement it; the rest of the platform never imports a vendor SDK
    directly (instruction §5). ``available`` is the detect-and-report probe (instruction
    §7/§16) — the gateway asks before routing and surfaces a clear setup message rather
    than crashing when a backend (e.g. Ollama) is absent."""

    @property
    def name(self) -> Provider: ...

    async def available(self) -> bool:
        """Whether this backend is reachable right now."""
        ...

    async def generate(self, request: LLMRequest) -> LLMResponse:
        """Run one inference request and return a fully-populated :class:`LLMResponse`."""
        ...


@runtime_checkable
class LocalLLMProvider(LLMProvider, Protocol):
    """The seam for the *interchangeable on-device backends* specifically
    (:class:`~core.llm.ollama.LocalOllamaProvider`,
    :class:`~core.llm.xinference.XinferenceProvider` — ADR-0050). Extends
    :class:`LLMProvider` with the small surface a backend-agnostic composition root needs
    beyond ``generate`` — the pinned model UID and a launched/pulled-model listing for a
    model-picker UI. :func:`core.llm.factory.local_provider_from_env` returns this."""

    @property
    def model(self) -> str: ...

    @property
    def base_url(self) -> str:
        """The loopback base URL this backend talks to — for actionable error messages."""
        ...

    async def list_models(self) -> list[str]:
        """Model ids this local backend can serve right now (pulled, for Ollama; launched,
        for Xinference). Degrades to ``[]`` when the backend is unreachable, never raises."""
        ...
