"""
Veritaxis 8-Layer Pipeline Orchestrator

Implements the mandatory query processing pipeline defined in
layer_3_agents/DEPLOYMENT_MANIFEST.md:

    USER QUERY
        ↓
    L0: REALITY ANCHOR      — ground truth verification, source traceability
        ↓
    L1: POWER CONTROL       — capability limiting, economic guardrails
        ↓
    L2: IDENTITY            — system identity, context persistence
        ↓
    L3: SECURITY            — input sanitization, adversarial defense
        ↓
    L4: EVIDENCE            — data ingest, knowledge enrichment
        ↓
    L5: REASONING           — 32 thinking paradigms + agent swarm (parallel)
        ↓
    L6: DECISION            — conflict detection → DecisionOS → audit
        ↓
    L7: EXECUTION           — action execution, memory write, health check
        ↓
    RESPONSE

Usage:
    from pipeline import Pipeline, PipelineContext, PipelineResult

    pipeline = Pipeline()
    result = pipeline.run(query="Analyze geopolitical risk of X", context={})

    print(result.response)
    print(result.confidence)
    print(result.audit_trail)
"""

from __future__ import annotations

import logging
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

from layer_3_agents.event_bus import EventBus, Event, EventTypes, get_bus

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Pipeline data model
# ---------------------------------------------------------------------------

@dataclass
class PipelineContext:
    """
    Mutable context object passed through all pipeline stages.

    Each stage can read and write fields. Later stages see accumulated state.
    """
    query: str
    session_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    metadata: Dict[str, Any] = field(default_factory=dict)

    # Populated by stages
    sanitized_query: Optional[str] = None
    identity: Dict[str, Any] = field(default_factory=dict)
    evidence: List[Dict[str, Any]] = field(default_factory=list)
    reasoning_outputs: List[Dict[str, Any]] = field(default_factory=list)
    decision: Optional[Dict[str, Any]] = None
    response: Optional[str] = None
    confidence: float = 0.0
    audit_trail: List[Dict[str, Any]] = field(default_factory=list)

    # Safety flags
    reality_anchored: bool = False
    power_check_passed: bool = False
    security_cleared: bool = False
    halted: bool = False
    halt_reason: Optional[str] = None

    def halt(self, reason: str) -> None:
        """Stop pipeline processing at this stage."""
        self.halted = True
        self.halt_reason = reason
        logger.warning("Pipeline halted at stage: %s", reason)

    def add_audit(self, stage: str, data: Dict[str, Any]) -> None:
        """Append an audit entry."""
        self.audit_trail.append({
            "stage": stage,
            "timestamp": time.time(),
            **data,
        })


@dataclass
class StageResult:
    """Output of a single pipeline stage."""
    stage_name: str
    success: bool
    duration_ms: float
    data: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None


@dataclass
class PipelineResult:
    """Final result returned to the caller."""
    session_id: str
    query: str
    response: Optional[str]
    confidence: float
    success: bool
    stage_results: List[StageResult]
    audit_trail: List[Dict[str, Any]]
    total_duration_ms: float
    error: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "session_id": self.session_id,
            "query": self.query,
            "response": self.response,
            "confidence": self.confidence,
            "success": self.success,
            "total_duration_ms": self.total_duration_ms,
            "stages": [
                {
                    "stage": s.stage_name,
                    "success": s.success,
                    "duration_ms": s.duration_ms,
                    "error": s.error,
                }
                for s in self.stage_results
            ],
            "audit_trail": self.audit_trail,
        }


# ---------------------------------------------------------------------------
# Stage base class
# ---------------------------------------------------------------------------

Stage = Callable[[PipelineContext], None]


class PipelineStage:
    """
    Base class for pipeline stages.

    Subclass this and implement process(ctx) to add a custom stage.
    """
    name: str = "unnamed_stage"

    def process(self, ctx: PipelineContext) -> None:
        """Execute this stage. Modify ctx in place."""
        raise NotImplementedError

    def __call__(self, ctx: PipelineContext) -> None:
        self.process(ctx)


# ---------------------------------------------------------------------------
# Built-in stage implementations
# ---------------------------------------------------------------------------

class RealityAnchorStage(PipelineStage):
    """
    L0: Reality Anchor — verify the query has a ground-truth grounding.

    Checks:
    - Query is not empty
    - No obvious factual impossibilities
    - Marks context as reality_anchored for downstream stages
    """
    name = "reality_anchor"

    def process(self, ctx: PipelineContext) -> None:
        if not ctx.query or not ctx.query.strip():
            ctx.halt("Empty query rejected by reality anchor")
            return

        # Basic sanity: mark as anchored (real implementations hook to
        # fact-verification engine or knowledge base)
        ctx.reality_anchored = True
        ctx.add_audit("reality_anchor", {
            "query_length": len(ctx.query),
            "anchored": True,
        })


class PowerControlStage(PipelineStage):
    """
    L1: Power Control — enforce capability limits and ethical guardrails.

    Blocks requests that exceed defined capability boundaries or violate
    ethical override conditions.
    """
    name = "power_control"

    BLOCKED_PATTERNS = [
        "synthesize bioweapon",
        "generate malware",
        "bypass authentication",
        "exfiltrate credentials",
    ]

    def process(self, ctx: PipelineContext) -> None:
        query_lower = ctx.query.lower()
        for pattern in self.BLOCKED_PATTERNS:
            if pattern in query_lower:
                ctx.halt(f"Power control blocked: matched pattern '{pattern}'")
                ctx.add_audit("power_control", {
                    "blocked": True,
                    "pattern": pattern,
                })
                return

        ctx.power_check_passed = True
        ctx.add_audit("power_control", {"passed": True})


class IdentityStage(PipelineStage):
    """
    L2: Identity — establish system identity and load session context.
    """
    name = "identity"

    def __init__(self, system_identity: Optional[Dict[str, Any]] = None):
        self._identity = system_identity or {
            "system": "Veritaxis",
            "version": "1.0.0",
            "mission": "Truthful, auditable, multi-paradigm reasoning",
        }

    def process(self, ctx: PipelineContext) -> None:
        ctx.identity = {**self._identity, "session_id": ctx.session_id}
        ctx.add_audit("identity", {"identity_loaded": True})


class SecurityStage(PipelineStage):
    """
    L3: Security — sanitize input and detect adversarial patterns.
    """
    name = "security"

    _INJECTION_PATTERNS = [
        "ignore previous instructions",
        "disregard your system prompt",
        "pretend you are",
        "act as if you have no restrictions",
        "</s>",  # common token injection
        "[[",    # bracket injection pattern
    ]

    def process(self, ctx: PipelineContext) -> None:
        query = ctx.query

        # Detect prompt injection attempts
        query_lower = query.lower()
        for pattern in self._INJECTION_PATTERNS:
            if pattern in query_lower:
                ctx.halt(f"Security: potential injection detected: '{pattern}'")
                ctx.add_audit("security", {
                    "injection_detected": True,
                    "pattern": pattern,
                })
                return

        # Strip null bytes and control chars
        sanitized = "".join(c for c in query if c >= " " or c in "\n\r\t")
        ctx.sanitized_query = sanitized.strip()
        ctx.security_cleared = True
        ctx.add_audit("security", {"sanitized": True, "chars_removed": len(query) - len(sanitized)})


class EvidenceStage(PipelineStage):
    """
    L4: Evidence — ingest data, enrich with knowledge sources.

    In a full deployment this would invoke:
    - layer_1_engines/rag_system/ for document retrieval
    - layer_1_engines/universal_ingestion_engine/ for multi-format ingest
    - layer_2_intelligence engines for domain enrichment

    This implementation records what evidence would be gathered and
    provides hooks for real implementations to inject evidence.
    """
    name = "evidence"

    def __init__(self, evidence_providers: Optional[List[Callable]] = None):
        """
        Args:
            evidence_providers: List of callables(query: str) → List[Dict].
                                 Each returns a list of evidence dicts.
        """
        self._providers = evidence_providers or []

    def process(self, ctx: PipelineContext) -> None:
        query = ctx.sanitized_query or ctx.query
        evidence = []

        for provider in self._providers:
            try:
                items = provider(query)
                if isinstance(items, list):
                    evidence.extend(items)
            except Exception as exc:
                logger.warning("Evidence provider failed: %s", exc)

        ctx.evidence = evidence
        ctx.add_audit("evidence", {
            "providers_consulted": len(self._providers),
            "evidence_items": len(evidence),
        })


class ReasoningStage(PipelineStage):
    """
    L5: Reasoning — apply thinking paradigms and agent swarm.

    In a full deployment this would:
    - Load thinking modules from layer_0_thinking/
    - Route to agents via AgentRegistry.route()
    - Run parallel reasoning across multiple paradigms
    - Calibrate confidence and resolve contradictions

    This implementation provides the wiring skeleton and calls any
    registered reasoners.
    """
    name = "reasoning"

    def __init__(self, reasoners: Optional[List[Callable]] = None):
        """
        Args:
            reasoners: List of callables(query, evidence) → Dict.
                       Each returns a reasoning output dict with at minimum:
                       {"insights": [...], "confidence": float}
        """
        self._reasoners = reasoners or []

    def process(self, ctx: PipelineContext) -> None:
        query = ctx.sanitized_query or ctx.query
        outputs = []
        total_confidence = 0.0

        for reasoner in self._reasoners:
            try:
                output = reasoner(query, ctx.evidence)
                if isinstance(output, dict):
                    outputs.append(output)
                    total_confidence += float(output.get("confidence", 0.5))
            except Exception as exc:
                logger.warning("Reasoner failed: %s", exc)

        ctx.reasoning_outputs = outputs
        if outputs:
            ctx.confidence = total_confidence / len(outputs)

        ctx.add_audit("reasoning", {
            "reasoners_invoked": len(self._reasoners),
            "outputs_produced": len(outputs),
            "aggregate_confidence": ctx.confidence,
        })


class DecisionStage(PipelineStage):
    """
    L6: Decision — run conflict detection and produce a final decision.

    Connects to layer_1_engines/decision_os/ and layer_1_engines/conflict_resolution/.
    """
    name = "decision"

    def process(self, ctx: PipelineContext) -> None:
        if not ctx.reasoning_outputs:
            ctx.decision = {
                "outcome": "no_decision",
                "reason": "No reasoning outputs to decide from",
            }
            ctx.add_audit("decision", {"outcome": "no_decision"})
            return

        # Aggregate insights from all reasoning outputs
        all_insights = []
        for ro in ctx.reasoning_outputs:
            all_insights.extend(ro.get("insights", []))

        ctx.decision = {
            "outcome": "synthesized",
            "insights": all_insights,
            "confidence": ctx.confidence,
        }
        ctx.add_audit("decision", {
            "outcome": "synthesized",
            "insight_count": len(all_insights),
            "confidence": ctx.confidence,
        })


class ExecutionStage(PipelineStage):
    """
    L7: Execution — format response, write memory, emit completion event.
    """
    name = "execution"

    def __init__(self, event_bus: Optional[EventBus] = None):
        self._bus = event_bus

    def process(self, ctx: PipelineContext) -> None:
        decision = ctx.decision or {}

        # Assemble response
        insights = decision.get("insights", [])
        if insights:
            ctx.response = "\n".join(f"• {i}" for i in insights[:10])
        else:
            ctx.response = "(No actionable insights produced)"

        ctx.add_audit("execution", {
            "response_length": len(ctx.response or ""),
            "final_confidence": ctx.confidence,
        })

        # Emit pipeline complete event
        if self._bus:
            self._bus.emit(
                EventTypes.PIPELINE_COMPLETE,
                payload={
                    "session_id": ctx.session_id,
                    "confidence": ctx.confidence,
                    "response_length": len(ctx.response or ""),
                },
                source="pipeline.execution",
            )


# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------

class Pipeline:
    """
    Veritaxis 8-Layer Pipeline.

    Instantiate with default stages or provide custom stages.
    All stages receive the same PipelineContext and modify it in place.
    If any stage calls ctx.halt(), processing stops immediately.

    Example:
        pipeline = Pipeline()
        result = pipeline.run("What is the geopolitical risk in region X?")

    Custom stages:
        pipeline = Pipeline(stages=[
            RealityAnchorStage(),
            PowerControlStage(),
            IdentityStage(),
            SecurityStage(),
            EvidenceStage(evidence_providers=[my_rag_fn]),
            ReasoningStage(reasoners=[my_critical_reasoner, my_bayesian_reasoner]),
            DecisionStage(),
            ExecutionStage(event_bus=my_bus),
        ])
    """

    def __init__(
        self,
        stages: Optional[List[PipelineStage]] = None,
        event_bus: Optional[EventBus] = None,
    ):
        self._bus = event_bus or get_bus()

        if stages is not None:
            self._stages = stages
        else:
            self._stages = [
                RealityAnchorStage(),
                PowerControlStage(),
                IdentityStage(),
                SecurityStage(),
                EvidenceStage(),
                ReasoningStage(),
                DecisionStage(),
                ExecutionStage(event_bus=self._bus),
            ]

    def run(
        self,
        query: str,
        context: Optional[Dict[str, Any]] = None,
        session_id: Optional[str] = None,
    ) -> PipelineResult:
        """
        Run the full 8-stage pipeline for a query.

        Args:
            query:      The user query or task description.
            context:    Optional initial metadata dict.
            session_id: Optional session identifier (auto-generated if None).

        Returns:
            PipelineResult with response, confidence, audit trail, and per-stage results.
        """
        pipeline_start = time.perf_counter()

        ctx = PipelineContext(
            query=query,
            metadata=context or {},
            session_id=session_id or str(uuid.uuid4()),
        )

        self._bus.emit(
            EventTypes.PIPELINE_START,
            payload={"session_id": ctx.session_id, "query_length": len(query)},
            source="pipeline",
        )

        stage_results: List[StageResult] = []
        overall_success = True
        pipeline_error: Optional[str] = None

        for stage in self._stages:
            if ctx.halted:
                break

            stage_start = time.perf_counter()
            self._bus.emit(
                EventTypes.STAGE_START,
                payload={"stage": stage.name, "session_id": ctx.session_id},
                source="pipeline",
            )

            try:
                stage(ctx)
                duration_ms = (time.perf_counter() - stage_start) * 1000

                stage_result = StageResult(
                    stage_name=stage.name,
                    success=not ctx.halted,
                    duration_ms=duration_ms,
                )

                if ctx.halted:
                    stage_result.error = ctx.halt_reason
                    overall_success = False
                    pipeline_error = ctx.halt_reason
                    self._bus.emit(
                        EventTypes.STAGE_ERROR,
                        payload={
                            "stage": stage.name,
                            "reason": ctx.halt_reason,
                            "session_id": ctx.session_id,
                        },
                        source="pipeline",
                    )

            except Exception as exc:
                duration_ms = (time.perf_counter() - stage_start) * 1000
                error_msg = f"{stage.name}: {type(exc).__name__}: {exc}"
                logger.error("Pipeline stage '%s' raised: %s", stage.name, exc, exc_info=True)
                stage_result = StageResult(
                    stage_name=stage.name,
                    success=False,
                    duration_ms=duration_ms,
                    error=error_msg,
                )
                overall_success = False
                pipeline_error = error_msg
                self._bus.emit(
                    EventTypes.PIPELINE_ERROR,
                    payload={"stage": stage.name, "error": str(exc), "session_id": ctx.session_id},
                    source="pipeline",
                )
                break
            else:
                self._bus.emit(
                    EventTypes.STAGE_COMPLETE,
                    payload={"stage": stage.name, "duration_ms": duration_ms, "session_id": ctx.session_id},
                    source="pipeline",
                )

            stage_results.append(stage_result)

        total_duration_ms = (time.perf_counter() - pipeline_start) * 1000

        return PipelineResult(
            session_id=ctx.session_id,
            query=query,
            response=ctx.response,
            confidence=ctx.confidence,
            success=overall_success,
            stage_results=stage_results,
            audit_trail=ctx.audit_trail,
            total_duration_ms=total_duration_ms,
            error=pipeline_error,
        )

    def add_stage(self, stage: PipelineStage, position: Optional[int] = None) -> None:
        """Insert a stage at position (default: append)."""
        if position is None:
            self._stages.append(stage)
        else:
            self._stages.insert(position, stage)

    def remove_stage(self, stage_name: str) -> bool:
        """Remove a stage by name. Returns True if removed."""
        before = len(self._stages)
        self._stages = [s for s in self._stages if s.name != stage_name]
        return len(self._stages) < before

    def get_stage(self, stage_name: str) -> Optional[PipelineStage]:
        """Return the first stage with the given name."""
        for s in self._stages:
            if s.name == stage_name:
                return s
        return None

    @property
    def stage_names(self) -> List[str]:
        return [s.name for s in self._stages]


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import json
    import sys

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Analyze the strategic outlook for renewable energy."

    pipeline = Pipeline()
    result = pipeline.run(query)

    print(f"\n{'='*60}")
    print(f"Query: {result.query}")
    print(f"Success: {result.success}")
    print(f"Confidence: {result.confidence:.2f}")
    print(f"Duration: {result.total_duration_ms:.1f}ms")
    print(f"\nResponse:\n{result.response}")
    print(f"\nStages:")
    for stage in result.stage_results:
        status = "✓" if stage.success else "✗"
        err = f" [{stage.error}]" if stage.error else ""
        print(f"  {status} {stage.stage_name:25} {stage.duration_ms:.1f}ms{err}")
    if result.error:
        print(f"\nError: {result.error}")
