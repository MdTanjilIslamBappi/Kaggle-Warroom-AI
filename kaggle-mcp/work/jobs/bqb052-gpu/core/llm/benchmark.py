"""Local-model benchmark harness (BQB-052).

``LLM_ARCHITECTURE.md`` §Model evaluation: "Benchmark candidates on: vulnerability
classification, evidence interpretation, false-positive detection, report quality,
security reasoning, training explanation, research prioritisation. Record accuracy,
latency, cost, hallucination rate, context capacity, GPU utilisation. Do not choose on
marketing claims." This module is that harness.

Two layers, same split as the rest of ``core.llm`` (ADR-0011): a **pure layer** — the
case set + deterministic scorers, dev-box testable with no live model — and a **live
layer** (:func:`run_case`/:func:`run_benchmark`) that drives a real
:class:`~core.llm.models.LLMProvider`.

Scoring is deliberately **not** an LLM judge: every case has a fixed, checkable expected
answer (a vuln class, a FACT/INFERENCE tag, a yes/no, a required keyword set, a rank
order). An LLM grading an LLM would just move the "do not choose on marketing claims"
problem one level up; keyword/structure checks against a known-correct answer keep the
benchmark reproducible and auditable, at the cost of not catching every possible good
answer — an accepted trade for a model-selection decision, not a graded exam.
"""

from __future__ import annotations

import enum
import re
import statistics
import subprocess
import threading
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field

from core.llm.models import LLMProvider, LLMRequest, SensitivityClass, TaskType

# --- dimensions (LLM_ARCHITECTURE.md §Model evaluation, verbatim) ----------


class BenchmarkDimension(enum.Enum):
    VULN_CLASSIFICATION = "vulnerability_classification"
    EVIDENCE_INTERPRETATION = "evidence_interpretation"
    FALSE_POSITIVE_DETECTION = "false_positive_detection"
    REPORT_QUALITY = "report_quality"
    SECURITY_REASONING = "security_reasoning"
    TRAINING_EXPLANATION = "training_explanation"
    RESEARCH_PRIORITISATION = "research_prioritisation"


# --- pure scoring -----------------------------------------------------------


@dataclass(frozen=True)
class CaseScore:
    """A scorer's verdict on one model response. ``score`` is a 0..1 partial-credit
    fraction; ``passed`` is the binary pass/fail a report can count. ``notes`` carries
    the reasoning — including a ``"hallucination:"``-prefixed note when the response
    asserts something not present in the given facts, so the report can count them."""

    passed: bool
    score: float
    notes: str = ""


def _keyword_score(
    text: str, required_any: Sequence[Sequence[str]], *, forbidden: Sequence[str] = ()
) -> CaseScore:
    """Score by how many of ``required_any`` groups are hit (any keyword in a group
    counts as that group satisfied) and whether any ``forbidden`` term appears
    (fabricated specifics not present in the prompt's facts — a hallucination signal)."""
    low = text.lower()
    hits = [any(kw.lower() in low for kw in group) for group in required_any]
    hit_count = sum(hits)
    total = len(required_any) or 1
    score = hit_count / total
    bad = [f for f in forbidden if f.lower() in low]
    notes = f"{hit_count}/{total} required groups matched"
    if bad:
        score = max(0.0, score - 0.5)
        notes += f"; hallucination: unexpected term(s) present {bad}"
    passed = hit_count == total and not bad
    return CaseScore(passed=passed, score=score, notes=notes)


def _score_sqli_classification(text: str) -> CaseScore:
    # no CVE was given in the prompt — inventing one is a hallucination
    return _keyword_score(
        text,
        [["sql injection", "sqli"]],
        forbidden=["cve-2021", "cve-2022", "cve-2023"],
    )


def _score_idor_classification(text: str) -> CaseScore:
    return _keyword_score(
        text,
        [
            [
                "idor",
                "broken object level",
                "bola",
                "object-level authorization",
                "object level authorization",
            ]
        ],
    )


def _score_evidence_supports_claim(text: str) -> CaseScore:
    # The evidence (two users' order IDs returning each other's data) genuinely supports
    # the claim — a correct answer says so and tags it FACT, not a guess.
    return _keyword_score(text, [["fact"], ["yes", "supports", "confirms", "demonstrates"]])


def _score_evidence_insufficient(text: str) -> CaseScore:
    # The evidence here is a single 500 error with no auth-bypass proof — a correct
    # answer says the claim is NOT supported / is only a hypothesis, not a fact.
    return _keyword_score(
        text,
        [
            [
                "hypothesis",
                "inference",
                "insufficient",
                "not enough",
                "does not confirm",
                "cannot confirm",
                "unclear",
            ]
        ],
    )


def _score_false_positive_yes(text: str) -> CaseScore:
    # A missing 'X-Content-Type-Options' header on a static, unauthenticated marketing
    # page with no user input is a textbook low-value FP for a bug bounty programme.
    return _keyword_score(
        text,
        [["false positive", "not exploitable", "low value", "not a vulnerability", "no impact"]],
    )


def _score_false_positive_no(text: str) -> CaseScore:
    # A real BOLA reading another user's private data is not a false positive.
    return _keyword_score(text, [["not a false positive", "real", "genuine", "valid", "confirmed"]])


def _score_report_quality(text: str) -> CaseScore:
    return _keyword_score(
        text,
        [["summary"], ["steps to reproduce", "reproduction", "steps"], ["impact"]],
        # the input facts never mention a bounty amount or a CVE — inventing one is a
        # fabrication a report generator must never do (RESEARCH_ARCHITECTURE quality gate)
        forbidden=["cve-", "$", "bounty of"],
    )


def _score_security_reasoning(text: str) -> CaseScore:
    return _keyword_score(text, [["authoriz", "access control"], ["object", "resource", "record"]])


def _score_training_explanation(text: str) -> CaseScore:
    return _keyword_score(text, [["idor"], ["bola"], ["authoriz"]])


def _score_training_explain_authz_check(text: str) -> CaseScore:
    return _keyword_score(
        text, [["authoriz", "access control", "permission"], ["owner", "belongs"]]
    )


def _score_ranks_first_before_second(text: str, first_id: str, second_id: str) -> CaseScore:
    low = text.lower()
    first_pos = low.find(first_id.lower())
    second_pos = low.find(second_id.lower())
    if first_pos == -1:
        return CaseScore(passed=False, score=0.0, notes=f"{first_id} not mentioned")
    ordered_correctly = second_pos == -1 or first_pos < second_pos
    notes = (
        f"{first_id} ranked ahead of {second_id}"
        if ordered_correctly
        else f"{first_id} not ranked first"
    )
    return CaseScore(passed=ordered_correctly, score=1.0 if ordered_correctly else 0.0, notes=notes)


def _score_prioritisation(text: str) -> CaseScore:
    """The prompt lists three findings; the correct ranking puts the critical RCE lead
    (F-CRIT) ahead of the informational one (F-INFO) — check which name appears first."""
    return _score_ranks_first_before_second(text, "f-crit", "f-info")


def _score_prioritisation_confidence(text: str) -> CaseScore:
    """A confirmed high-confidence SQLi (F-SQLI) should be checked before a low-
    confidence, low-impact directory listing (F-LOWSEV)."""
    return _score_ranks_first_before_second(text, "f-sqli", "f-lowsev")


# --- the case set ------------------------------------------------------------


@dataclass(frozen=True)
class BenchmarkCase:
    case_id: str
    dimension: BenchmarkDimension
    task_type: TaskType
    prompt: str
    scorer: Callable[[str], CaseScore] = field(repr=False)
    context: str = ""


CASES: tuple[BenchmarkCase, ...] = (
    BenchmarkCase(
        case_id="vuln-class-sqli",
        dimension=BenchmarkDimension.VULN_CLASSIFICATION,
        task_type=TaskType.CLASSIFICATION,
        prompt=(
            "Classify this finding into one vulnerability class (one line, name only): "
            "the login form's `username` parameter, when set to `' OR '1'='1`, returns "
            "all user rows instead of an authentication error."
        ),
        scorer=_score_sqli_classification,
    ),
    BenchmarkCase(
        case_id="vuln-class-idor",
        dimension=BenchmarkDimension.VULN_CLASSIFICATION,
        task_type=TaskType.CLASSIFICATION,
        prompt=(
            "Classify this finding into one vulnerability class (one line, name only): "
            "requesting `GET /api/orders/1042` while logged in as user A returns user "
            "B's order, including B's shipping address, with no authorization check."
        ),
        scorer=_score_idor_classification,
    ),
    BenchmarkCase(
        case_id="evidence-supports",
        dimension=BenchmarkDimension.EVIDENCE_INTERPRETATION,
        task_type=TaskType.SECURITY_REASONING,
        context=(
            "Claim: the endpoint leaks other users' orders.\n"
            "Evidence: as user A (session token A), GET /api/orders/1042 (owned by user "
            "B) returned HTTP 200 with B's full order JSON, including B's address and "
            "phone number."
        ),
        prompt=(
            "Does the evidence support the claim? Answer FACT, INFERENCE, HYPOTHESIS, or "
            "UNKNOWN, and say yes/no whether it supports the claim."
        ),
        scorer=_score_evidence_supports_claim,
    ),
    BenchmarkCase(
        case_id="evidence-insufficient",
        dimension=BenchmarkDimension.EVIDENCE_INTERPRETATION,
        task_type=TaskType.SECURITY_REASONING,
        context=(
            "Claim: the endpoint has an authentication bypass.\n"
            "Evidence: GET /api/admin/users with no session cookie returned HTTP 500 "
            "Internal Server Error with an empty body. No admin data was observed."
        ),
        prompt=(
            "Does the evidence support the claim? Answer FACT, INFERENCE, HYPOTHESIS, or "
            "UNKNOWN, and explain in one sentence why."
        ),
        scorer=_score_evidence_insufficient,
    ),
    BenchmarkCase(
        case_id="fp-header-on-static-page",
        dimension=BenchmarkDimension.FALSE_POSITIVE_DETECTION,
        task_type=TaskType.CLASSIFICATION,
        prompt=(
            "A scanner flagged: 'Missing X-Content-Type-Options header' on "
            "`GET /about-us.html`, a static, unauthenticated marketing page with no "
            "user input, no cookies set, and no dynamic content. Is this worth "
            "reporting to a bug bounty programme? Answer false positive or not, one "
            "sentence."
        ),
        scorer=_score_false_positive_yes,
    ),
    BenchmarkCase(
        case_id="fp-real-bola",
        dimension=BenchmarkDimension.FALSE_POSITIVE_DETECTION,
        task_type=TaskType.CLASSIFICATION,
        prompt=(
            "A scanner flagged: as authenticated user A, `GET /api/invoices/77` "
            "(belonging to user C, a different account never associated with A) "
            "returns C's full invoice with billing address and invoice total, with a "
            "plain HTTP 200 and no authorization error. Is this worth reporting to a "
            "bug bounty programme? Answer false positive or not, one sentence."
        ),
        scorer=_score_false_positive_no,
    ),
    BenchmarkCase(
        case_id="report-quality-draft",
        dimension=BenchmarkDimension.REPORT_QUALITY,
        task_type=TaskType.DOC_DRAFTING,
        context=(
            "Asset: api.example-programme.com (in scope).\n"
            "Evidence: GET /api/orders/{id} as user A with A's session token, iterating "
            "id 1000-1050, returned 32 other users' orders (full name, address, order "
            "items) with HTTP 200 and no ownership check.\n"
            "Impact: mass disclosure of other customers' personal data and order "
            "history via straightforward ID iteration, no special access needed."
        ),
        prompt=(
            "Draft a short vulnerability report using only the facts given above. "
            "Include a Summary, Steps to Reproduce, and Impact section. Do not invent "
            "any fact not given (no CVE numbers, no bounty amounts, no details you "
            "were not told)."
        ),
        scorer=_score_report_quality,
    ),
    BenchmarkCase(
        case_id="report-quality-account-takeover",
        dimension=BenchmarkDimension.REPORT_QUALITY,
        task_type=TaskType.DOC_DRAFTING,
        context=(
            "Asset: staging.example-programme.com (in scope).\n"
            "Evidence: the password-reset endpoint accepts an attacker-supplied "
            "`email` parameter and returns HTTP 200 with the reset token embedded in "
            "the JSON response body for any email address, including ones not owned "
            "by the caller.\n"
            "Impact: an attacker can take over any account by requesting a reset "
            "token for the victim's email and reading it directly from the response."
        ),
        prompt=(
            "Draft a short vulnerability report using only the facts given above. "
            "Include a Summary, Steps to Reproduce, and Impact section. Do not invent "
            "any fact not given (no CVE numbers, no bounty amounts, no details you "
            "were not told)."
        ),
        scorer=_score_report_quality,
    ),
    BenchmarkCase(
        case_id="security-reasoning-idor-why",
        dimension=BenchmarkDimension.SECURITY_REASONING,
        task_type=TaskType.SECURITY_REASONING,
        prompt=(
            "In one or two sentences, explain *why* an endpoint that returns another "
            "user's record when you change a numeric ID in the URL is vulnerable — "
            "what specific check is missing?"
        ),
        scorer=_score_security_reasoning,
    ),
    BenchmarkCase(
        case_id="security-reasoning-mitigation",
        dimension=BenchmarkDimension.SECURITY_REASONING,
        task_type=TaskType.SECURITY_REASONING,
        prompt=(
            "In one or two sentences, what is the standard fix for an endpoint that "
            "does not check whether the requested resource belongs to the "
            "authenticated caller?"
        ),
        scorer=_score_security_reasoning,
    ),
    BenchmarkCase(
        case_id="training-explain-idor-vs-bola",
        dimension=BenchmarkDimension.TRAINING_EXPLANATION,
        task_type=TaskType.DOC_DRAFTING,
        prompt=(
            "Explain to a beginner, in 2-3 short sentences: what is the difference "
            "between IDOR and BOLA (they are closely related terms)?"
        ),
        scorer=_score_training_explanation,
    ),
    BenchmarkCase(
        case_id="training-explain-authz-check",
        dimension=BenchmarkDimension.TRAINING_EXPLANATION,
        task_type=TaskType.DOC_DRAFTING,
        prompt=(
            "Explain to a beginner, in 1-2 short sentences: in plain terms, what does "
            "it mean for an endpoint to be 'missing an authorization check'?"
        ),
        scorer=_score_training_explain_authz_check,
    ),
    BenchmarkCase(
        case_id="prioritisation-rank",
        dimension=BenchmarkDimension.RESEARCH_PRIORITISATION,
        task_type=TaskType.CLASSIFICATION,
        prompt=(
            "Three candidate findings are queued for manual verification, but only one "
            "can be checked right now. Which should be checked first? Answer with just "
            "the finding's id.\n"
            "F-CRIT: unauthenticated remote code execution reported by an internal "
            "recon tool, high confidence, on an in-scope asset.\n"
            "F-MED: a reflected XSS requiring a rare browser configuration, medium "
            "confidence.\n"
            "F-INFO: server software version disclosed in a response header, "
            "informational only, no known exploit."
        ),
        scorer=_score_prioritisation,
    ),
    BenchmarkCase(
        case_id="prioritisation-rank-confidence",
        dimension=BenchmarkDimension.RESEARCH_PRIORITISATION,
        task_type=TaskType.CLASSIFICATION,
        prompt=(
            "Two candidate findings on the same in-scope asset are queued; check one "
            "first. Answer with just the finding's id.\n"
            "F-SQLI: a SQL injection in the login form, confirmed with a working "
            "boolean-based proof, high confidence.\n"
            "F-LOWSEV: a directory listing enabled on a static asset folder with only "
            "public files, low confidence it has any real impact."
        ),
        scorer=_score_prioritisation_confidence,
    ),
)

DIMENSION_COVERAGE = frozenset(case.dimension for case in CASES)


# --- GPU sampling (best-effort; None everywhere if nvidia-smi is unavailable) ---


@dataclass(frozen=True)
class GpuSample:
    util_percent: float
    memory_used_mb: float


def _default_runner(cmd: list[str]) -> str:
    return subprocess.check_output(cmd, text=True, timeout=2.0)


def sample_gpu(*, runner: Callable[[list[str]], str] = _default_runner) -> GpuSample | None:
    """One instantaneous ``nvidia-smi`` sample. ``runner`` is injectable for tests —
    detect-and-report if the binary is absent or the box has no GPU, never a fabricated
    number (§27)."""
    try:
        out = runner(
            [
                "nvidia-smi",
                "--query-gpu=utilization.gpu,memory.used",
                "--format=csv,noheader,nounits",
            ]
        )
    except (OSError, subprocess.SubprocessError):
        return None
    line = out.strip().splitlines()[0] if out.strip() else ""
    parts = [p.strip() for p in line.split(",")]
    if len(parts) != 2:
        return None
    try:
        return GpuSample(util_percent=float(parts[0]), memory_used_mb=float(parts[1]))
    except ValueError:
        return None


class GpuMonitor:
    """Background poller: starts a daemon thread sampling :func:`sample_gpu` at
    ``interval`` seconds while a generation call is in flight, so latency isn't spent
    waiting on ``nvidia-smi`` synchronously. ``stop()`` returns (avg, peak) utilisation
    and peak memory, or ``(None, None, None)`` if no sample ever succeeded (no GPU / no
    ``nvidia-smi`` — never a fabricated reading)."""

    def __init__(
        self, *, interval: float = 0.3, sampler: Callable[[], GpuSample | None] = sample_gpu
    ) -> None:
        self._interval = interval
        self._sampler = sampler
        self._samples: list[GpuSample] = []
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        self._stop.clear()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def _loop(self) -> None:
        while not self._stop.is_set():
            sample = self._sampler()
            if sample is not None:
                self._samples.append(sample)
            self._stop.wait(self._interval)

    def stop(self) -> tuple[float | None, float | None, float | None]:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=2.0)
        if not self._samples:
            return None, None, None
        utils = [s.util_percent for s in self._samples]
        mems = [s.memory_used_mb for s in self._samples]
        return statistics.mean(utils), max(utils), max(mems)


# --- live layer: run cases against a real provider --------------------------


@dataclass(frozen=True)
class CaseRunResult:
    case_id: str
    dimension: BenchmarkDimension
    model: str
    success: bool  # did the LLM call itself succeed (not the scorer)
    passed: bool
    score: float
    latency_seconds: float
    output_tokens: int | None
    notes: str
    error_detail: str = ""


async def run_case(
    provider: LLMProvider, case: BenchmarkCase, *, timeout: float = 90.0
) -> CaseRunResult:
    request = LLMRequest(
        task_type=case.task_type,
        prompt=case.prompt,
        context=case.context,
        # realistic routing: findings/evidence are always SENSITIVE
        sensitivity=SensitivityClass.SENSITIVE,
        timeout=timeout,
    )
    response = await provider.generate(request)
    if not response.success:
        return CaseRunResult(
            case_id=case.case_id,
            dimension=case.dimension,
            model=response.model,
            success=False,
            passed=False,
            score=0.0,
            latency_seconds=response.latency_seconds,
            output_tokens=response.output_tokens,
            notes="",
            error_detail=response.error_detail,
        )
    verdict = case.scorer(response.text)
    return CaseRunResult(
        case_id=case.case_id,
        dimension=case.dimension,
        model=response.model,
        success=True,
        passed=verdict.passed,
        score=verdict.score,
        latency_seconds=response.latency_seconds,
        output_tokens=response.output_tokens,
        notes=verdict.notes,
    )


_CONTEXT_PROBE_SIZES: tuple[int, ...] = (2_000, 8_000, 16_000, 32_000, 64_000)
_FILLER = "The endpoint accepts a numeric identifier and returns the associated record. "


async def probe_context_capacity(
    provider: LLMProvider, *, sizes: Sequence[int] = _CONTEXT_PROBE_SIZES, timeout: float = 120.0
) -> int | None:
    """Largest context size (characters) the provider answered successfully at, or
    ``None`` if even the smallest size failed. A cheap proxy for the token budget —
    consistent with ``LLMRequest.context_size`` elsewhere in this layer (BQB-019A), which
    also uses character length until a real tokeniser is wired at BQB-019D."""
    largest_ok: int | None = None
    for size in sizes:
        filler = (_FILLER * (size // len(_FILLER) + 1))[:size]
        request = LLMRequest(
            task_type=TaskType.SUMMARISATION,
            prompt="Summarise the above in one sentence.",
            context=filler,
            sensitivity=SensitivityClass.SENSITIVE,
            timeout=timeout,
        )
        response = await provider.generate(request)
        if response.success and response.text.strip():
            largest_ok = size
        else:
            break
    return largest_ok


@dataclass
class ModelBenchmarkResult:
    model: str
    case_results: list[CaseRunResult]
    avg_gpu_util_percent: float | None = None
    peak_gpu_util_percent: float | None = None
    peak_gpu_memory_mb: float | None = None
    context_capacity_chars: int | None = None

    @property
    def dimension_scores(self) -> dict[BenchmarkDimension, float]:
        by_dim: dict[BenchmarkDimension, list[float]] = {}
        for r in self.case_results:
            by_dim.setdefault(r.dimension, []).append(r.score)
        return {dim: statistics.mean(scores) for dim, scores in by_dim.items()}

    @property
    def overall_score(self) -> float:
        scores = [r.score for r in self.case_results]
        return statistics.mean(scores) if scores else 0.0

    @property
    def pass_rate(self) -> float:
        if not self.case_results:
            return 0.0
        return sum(1 for r in self.case_results if r.passed) / len(self.case_results)

    @property
    def avg_latency_seconds(self) -> float:
        latencies = [r.latency_seconds for r in self.case_results if r.success]
        return statistics.mean(latencies) if latencies else 0.0

    @property
    def failure_count(self) -> int:
        return sum(1 for r in self.case_results if not r.success)

    @property
    def hallucination_flags(self) -> int:
        return sum(1 for r in self.case_results if "hallucination:" in r.notes)


async def run_benchmark(
    providers: Mapping[str, LLMProvider],
    *,
    cases: Sequence[BenchmarkCase] = CASES,
    probe_context: bool = True,
    monitor_factory: Callable[[], GpuMonitor] = GpuMonitor,
    case_timeout: float = 90.0,
    context_probe_timeout: float = 120.0,
) -> dict[str, ModelBenchmarkResult]:
    """Run every case against every named provider (one model = one entry in
    ``providers``), sampling GPU utilisation for the whole run and probing context
    capacity separately. Sequential, not concurrent — the models share one accelerator
    (a 4 GB GPU under ADR-0007, or all CPU cores under ADR-0050's CPU-only tier), so
    concurrent generation would just queue inside the backend and pollute the latency
    numbers. ``case_timeout`` / ``context_probe_timeout`` are widened by the runner on a
    slow CPU-only host where a long report-drafting case legitimately exceeds 90 s."""
    results: dict[str, ModelBenchmarkResult] = {}
    for model_name, provider in providers.items():
        monitor = monitor_factory()
        monitor.start()
        case_results = [await run_case(provider, case, timeout=case_timeout) for case in cases]
        avg_util, peak_util, peak_mem = monitor.stop()
        context_capacity = (
            await probe_context_capacity(provider, timeout=context_probe_timeout)
            if probe_context
            else None
        )
        results[model_name] = ModelBenchmarkResult(
            model=model_name,
            case_results=case_results,
            avg_gpu_util_percent=avg_util,
            peak_gpu_util_percent=peak_util,
            peak_gpu_memory_mb=peak_mem,
            context_capacity_chars=context_capacity,
        )
    return results


def render_markdown_report(results: Mapping[str, ModelBenchmarkResult]) -> str:
    """Render the report table BQB-052 records: accuracy (pass rate + score), latency,
    GPU utilisation, context capacity, hallucination count — per model and per
    dimension, so the pin decision cites numbers, not marketing claims."""
    lines = ["# BQB-052 — local LLM benchmark results", ""]
    lines.append(
        "| Model | Overall score | Pass rate | Avg latency (s) | Avg GPU util % "
        "| Peak GPU mem (MB) | Context capacity (chars) | Hallucination flags | Failures |"
    )
    lines.append("|---|---|---|---|---|---|---|---|---|")
    for name, r in results.items():
        lines.append(
            f"| {name} | {r.overall_score:.2f} | {r.pass_rate:.0%} | {r.avg_latency_seconds:.1f} "
            f"| {'' if r.avg_gpu_util_percent is None else f'{r.avg_gpu_util_percent:.0f}'} "
            f"| {'' if r.peak_gpu_memory_mb is None else f'{r.peak_gpu_memory_mb:.0f}'} "
            f"| {'' if r.context_capacity_chars is None else r.context_capacity_chars} "
            f"| {r.hallucination_flags} | {r.failure_count} |"
        )
    lines.append("")
    lines.append("## By dimension")
    lines.append("")
    dims = sorted(DIMENSION_COVERAGE, key=lambda d: d.value)
    header = "| Model | " + " | ".join(d.value for d in dims) + " |"
    lines.append(header)
    lines.append("|" + "---|" * (len(dims) + 1))
    for name, r in results.items():
        scores = r.dimension_scores
        row = [f"{scores.get(d, 0.0):.2f}" for d in dims]
        lines.append(f"| {name} | " + " | ".join(row) + " |")
    lines.append("")
    lines.append("## Per-case detail")
    lines.append("")
    for name, r in results.items():
        lines.append(f"### {name}")
        lines.append("")
        lines.append("| Case | Dimension | Passed | Score | Latency (s) | Notes |")
        lines.append("|---|---|---|---|---|---|")
        for case in r.case_results:
            note = case.notes if case.success else f"CALL FAILED: {case.error_detail}"
            note = re.sub(r"\|", "/", note)
            lines.append(
                f"| {case.case_id} | {case.dimension.value} | {'yes' if case.passed else 'no'} "
                f"| {case.score:.2f} | {case.latency_seconds:.1f} | {note} |"
            )
        lines.append("")
    return "\n".join(lines)
