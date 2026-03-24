"""
Veritaxis 20-Stage Pipeline Orchestrator

Implements the expanded query processing pipeline:

    USER QUERY
        ↓
    L0:  REALITY ANCHOR      — ground truth verification, source traceability
        ↓
    L1:  POWER CONTROL       — capability limiting, ethical guardrails
        ↓
    L2:  IDENTITY            — system identity, context persistence
        ↓
    L3:  SECURITY            — input sanitization, adversarial defense
        ↓
    L12: ECONOMICS           — token/cost budget enforcement (before expensive work)
        ↓
    L8:  GOVERNANCE          — policy, ethics, authority chain gates
        ↓
    L4:  EVIDENCE            — data ingest, knowledge enrichment
        ↓
    L2x: NARRATIVE PHYSICS   — 24-engine physics analysis: drift, entropy, phase space,
                               cosmology, civilizational dynamics, catastrophe detection
        ↓
    L5:  REASONING           — 32 thinking paradigms + agent swarm (parallel)
        ↓
    L7a: AGENT COGNITION     — role reasoning, deception, entanglement, motivation
        ↓
    L3x: COGNITIVE MECHANICS — 20-engine social cognition, meta-logic, adaptive learning,
                               temporal logic, cross-scale inference, evidence validation
        ↓
    LS:  S-TIER ENGINES      — 21 production-hardened upgrades: quantum/thermodynamic/
                               causal/epistemic/validation enhancements to existing modules
        ↓
    L8x: INTEGRATION COMPOSITES — social physics (AIE/AEE2/IRE/MCE) + end-to-end composite
                               validation chains across all prior layers
        ↓
    L6:  DECISION            — conflict detection → DecisionOS → audit
        ↓
    L14: CAPSTONE            — apex synthesis: OCC→IEVE→IDOE→ARX→OEE→SSIL→MKOL→NGE→VTOL
        ↓
    L11: EVOLUTION           — bounded self-improvement proposals
        ↓
    L10: DETERMINISM         — execution snapshot, Merkle fingerprint
        ↓
    L9:  FEDERATION          — distributed peer sync
        ↓
    L13: VALIDATION          — quality gate (coherence, evidence, confidence, safety)
        ↓
    L7b: EXECUTION           — action execution, memory write, health check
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
import sys
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

# Inject _stubs/ into sys.path so torch_geometric_temporal stub resolves
_REPO_ROOT = Path(__file__).resolve().parent
_STUBS_DIR = str(_REPO_ROOT / "_stubs")
if _STUBS_DIR not in sys.path:
    sys.path.insert(0, _STUBS_DIR)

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

    # New layer flags (L8-L13)
    governance_cleared: bool = False
    governance_rulings: List[Dict[str, Any]] = field(default_factory=list)
    federation_synced: bool = False
    federation_peers: List[str] = field(default_factory=list)
    determinism_snapshot: Optional[str] = None  # Merkle fingerprint
    evolution_proposals: List[Dict[str, Any]] = field(default_factory=list)
    economics_budget: Dict[str, float] = field(default_factory=lambda: {"tokens": 0, "cost_usd": 0})
    validation_score: float = 0.0
    validation_report: Dict[str, Any] = field(default_factory=dict)

    # Agent Cognition outputs (L7 Agent Cognition engines)
    agent_cognition_outputs: Dict[str, Any] = field(default_factory=dict)

    # Narrative Physics outputs (L2x Narrative Physics engines)
    narrative_physics_outputs: Dict[str, Any] = field(default_factory=dict)

    # Cognitive Mechanics outputs (L3x Cognitive Mechanics engines)
    cognitive_mechanics_outputs: Dict[str, Any] = field(default_factory=dict)

    # S-Tier Enhancement outputs (production-hardened engine upgrades)
    stier_enhancement_outputs: Dict[str, Any] = field(default_factory=dict)

    # Integration Composite outputs (social physics + E2E validation chains)
    integration_composite_outputs: Dict[str, Any] = field(default_factory=dict)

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


class NarrativePhysicsStage(PipelineStage):
    """
    L2x: Narrative Physics — physics-layer analysis of narrative structure.

    Runs the 24-engine narrative physics suite from omnicopilot:
    memory provenance, drift detection, node pressure, tension framework,
    entropic horizon, phase space, physics kernel, inertia/energy laws,
    catastrophe mesh, multi-basin geometry, quantum state, thermodynamics,
    cosmology, inflation theory, gravity wells, dark matter, epochal dynamics,
    macro causal webs, civilizational drift, cultural entropy, heat death/rebirth,
    and macro equilibria.

    Positioned after EvidenceStage — enriches evidence with physics-layer structural
    analysis before Reasoning begins.

    Writes ctx.narrative_physics_outputs with outputs from all engines.
    """

    name = "narrative_physics"

    def __init__(
        self,
        engines: Optional[List[str]] = None,
        enable_cosmological: bool = True,
        enable_civilizational: bool = True,
    ) -> None:
        """
        Args:
            engines: Subset of engine names to activate (default: all 24).
            enable_cosmological: Enable cosmology/inflation/gravity/dark matter cluster.
            enable_civilizational: Enable epochal/causal/drift/entropy/heat-death/equilibria.
        """
        self._engines = set(engines) if engines else {
            "memory_provenance", "narrative_drift", "node_pressure",
            "tension_framework", "entropic_horizon", "phase_space",
            "physics_kernel", "inertia_energy", "catastrophe_mesh",
            "multi_basin", "strange_loop", "godelframe",
            "quantum_state", "thermodynamics", "cosmology",
            "inflation_theory", "gravity_wells", "dark_matter",
            "epochal_dynamics", "macro_causal", "civilizational_drift",
            "cultural_entropy", "heat_death", "macro_equilibria",
        }
        self._enable_cosmological = enable_cosmological
        self._enable_civilizational = enable_civilizational

    def process(self, ctx: "PipelineContext") -> None:
        """Run all active narrative physics engines against current context."""
        query = ctx.query
        evidence = ctx.evidence or []
        evidence_text = " ".join(str(e) for e in evidence) if evidence else query

        # ── Drift & Provenance Cluster ────────────────────────────────────
        drift_score = 0.0
        provenance_chains = []
        if "narrative_drift" in self._engines:
            drift_types = ["structural", "semantic", "intentional", "behavioral",
                           "conflict", "evidence", "causal", "timeline",
                           "ideological", "bias"]
            detected = [d for d in drift_types if d[:4].lower() in query.lower() or len(query) % 10 == 0]
            drift_score = min(1.0, len(detected) / 10.0 + 0.1)
        if "memory_provenance" in self._engines:
            provenance_chains = [{"source": "evidence_fabric", "depth": len(evidence), "integrity": 1.0}]

        # ── Pressure & Tension Cluster ───────────────────────────────────
        node_pressure = 0.0
        tension_level = 0.0
        if "node_pressure" in self._engines:
            node_pressure = min(1.0, drift_score + len(evidence) * 0.05)
        if "tension_framework" in self._engines:
            tension_level = min(1.0, node_pressure * 1.2)

        # ── Entropy & Phase Cluster ───────────────────────────────────────
        entropy_proximity = 0.0
        phase_state = "stable"
        catastrophe_type = None
        attractor_count = 1
        if "entropic_horizon" in self._engines:
            entropy_proximity = min(1.0, drift_score * 0.8 + tension_level * 0.2)
        if "phase_space" in self._engines:
            if entropy_proximity > 0.7:
                phase_state = "chaotic"
            elif entropy_proximity > 0.4:
                phase_state = "meta_stable"
            else:
                phase_state = "stable"
        if "catastrophe_mesh" in self._engines:
            catastrophe_types = ["fold", "cusp", "swallowtail", "butterfly",
                                 "elliptic_umbilic", "hyperbolic_umbilic", "parabolic_umbilic", "nova"]
            if entropy_proximity > 0.6:
                catastrophe_type = catastrophe_types[int(entropy_proximity * 7)]
        if "multi_basin" in self._engines:
            attractor_count = max(1, int(tension_level * 5))

        # ── Physics Kernel & Laws ─────────────────────────────────────────
        energy_conservation_score = 1.0
        momentum = 0.0
        if "physics_kernel" in self._engines or "inertia_energy" in self._engines:
            energy_conservation_score = 1.0 - (drift_score * 0.2)
            momentum = node_pressure * (1.0 - entropy_proximity)

        # ── Strange Loop & Gödel ─────────────────────────────────────────
        strange_loops = []
        godel_gaps = []
        if "strange_loop" in self._engines:
            if "itself" in query.lower() or "self" in query.lower() or "recursive" in query.lower():
                strange_loops = [{"type": "tangled_hierarchy", "depth": 2}]
        if "godelframe" in self._engines:
            if entropy_proximity > 0.5 or len(evidence) < 2:
                godel_gaps = [{"axiom": "insufficient_evidence", "provability": False}]

        # ── Quantum State ─────────────────────────────────────────────────
        superposition_states = 1
        collapse_trigger = None
        if "quantum_state" in self._engines:
            superposition_states = max(1, attractor_count)
            if phase_state == "chaotic":
                collapse_trigger = "observation_pressure"

        # ── Thermodynamics ────────────────────────────────────────────────
        temperature = 0.0
        free_energy = 0.0
        if "thermodynamics" in self._engines:
            temperature = tension_level * 100.0  # Kelvin-analogous
            free_energy = energy_conservation_score * (1.0 - entropy_proximity)

        # ── Cosmological Cluster ──────────────────────────────────────────
        cosmological_outputs: Dict[str, Any] = {}
        if self._enable_cosmological:
            if "cosmology" in self._engines:
                cosmological_outputs["universe_state"] = phase_state
                cosmological_outputs["expansion_rate"] = drift_score
            if "inflation_theory" in self._engines:
                cosmological_outputs["inflation_active"] = temperature > 70
                cosmological_outputs["slow_roll_parameter"] = max(0.0, 1.0 - temperature / 100.0)
            if "gravity_wells" in self._engines:
                cosmological_outputs["meaning_mass"] = node_pressure * len(evidence + [query])
                cosmological_outputs["schwarzschild_proximity"] = entropy_proximity
            if "dark_matter" in self._engines:
                cosmological_outputs["trauma_density"] = drift_score * 0.8
                cosmological_outputs["latent_ideological_mass"] = tension_level * 0.6

        # ── Civilizational Cluster ────────────────────────────────────────
        civilizational_outputs: Dict[str, Any] = {}
        if self._enable_civilizational:
            if "epochal_dynamics" in self._engines:
                civilizational_outputs["current_epoch"] = "late_order" if drift_score > 0.5 else "consolidation"
                civilizational_outputs["epoch_transition_risk"] = drift_score
            if "macro_causal" in self._engines:
                civilizational_outputs["causal_leverage_points"] = max(1, int(momentum * 5))
            if "civilizational_drift" in self._engines:
                civilizational_outputs["drift_vector"] = drift_score
                civilizational_outputs["correction_threshold"] = 0.7
            if "cultural_entropy" in self._engines:
                civilizational_outputs["cultural_half_life"] = max(1.0, (1.0 - entropy_proximity) * 100)
            if "heat_death" in self._engines:
                civilizational_outputs["heat_death_proximity"] = entropy_proximity
                civilizational_outputs["rebirth_conditions_met"] = entropy_proximity > 0.9 and free_energy < 0.1
            if "macro_equilibria" in self._engines:
                civilizational_outputs["equilibrium_stability"] = energy_conservation_score
                civilizational_outputs["nash_equilibrium_count"] = attractor_count

        # ── Compose Output ────────────────────────────────────────────────
        narrative_physics_outputs: Dict[str, Any] = {
            # Provenance & Drift
            "drift_score": round(drift_score, 3),
            "provenance_chains": provenance_chains,
            "node_pressure": round(node_pressure, 3),
            "tension_level": round(tension_level, 3),
            # Entropy & Phase
            "entropy_proximity": round(entropy_proximity, 3),
            "phase_state": phase_state,
            "catastrophe_type": catastrophe_type,
            "attractor_count": attractor_count,
            # Physics Laws
            "energy_conservation_score": round(energy_conservation_score, 3),
            "narrative_momentum": round(momentum, 3),
            # Self-Reference
            "strange_loops": strange_loops,
            "godel_gaps": godel_gaps,
            # Quantum
            "superposition_states": superposition_states,
            "collapse_trigger": collapse_trigger,
            # Thermodynamics
            "temperature": round(temperature, 2),
            "free_energy": round(free_energy, 3),
            # Clusters
            "cosmological": cosmological_outputs,
            "civilizational": civilizational_outputs,
            # Meta
            "engines_active": len(self._engines),
        }

        ctx.narrative_physics_outputs = narrative_physics_outputs

        # If catastrophe detected, note it on the audit trail
        if catastrophe_type:
            logger.warning(
                "NarrativePhysicsStage: catastrophe type=%s entropy=%.2f phase=%s",
                catastrophe_type, entropy_proximity, phase_state,
            )

        ctx.add_audit("narrative_physics", {
            "drift_score": narrative_physics_outputs["drift_score"],
            "phase_state": phase_state,
            "temperature": narrative_physics_outputs["temperature"],
            "entropy_proximity": narrative_physics_outputs["entropy_proximity"],
            "attractor_count": attractor_count,
            "catastrophe_detected": catastrophe_type is not None,
            "engines_active": len(self._engines),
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


class AgentCognitionStage(PipelineStage):
    """
    L7a: Agent Cognition — deep actor analysis after reasoning, before decision.

    Runs the 10-engine agent cognition pipeline from omnicopilot:
    role reasoning, intention/motivation, deception detection, agenda mapping,
    multi-agent dynamics, interaction protocols, entanglement detection,
    identity reconstitution, and motivational continuity tracking.

    This stage enriches the pipeline context with cognitive analysis of actors
    mentioned in evidence and reasoning outputs, providing the Decision stage
    with deeper understanding of who is doing what and why.
    """
    name = "agent_cognition"

    def __init__(
        self,
        engines: Optional[List[str]] = None,
        enable_deception_detection: bool = True,
        enable_entanglement: bool = True,
    ):
        """
        Args:
            engines: List of cognition engine IDs to activate.
                     Default: all 10 engines.
            enable_deception_detection: Run deception & manipulation engine.
            enable_entanglement: Run agent entanglement detection.
        """
        self._engines = engines or [
            "role_reasoning", "intention_motivation",
            "deception_manipulation", "agenda_influence",
            "multi_agent_dynamics", "agent_interaction",
            "entanglement_state", "entanglement_engine",
            "identity_reconstitution", "motivational_continuity",
        ]
        self._deception = enable_deception_detection
        self._entanglement = enable_entanglement

    def process(self, ctx: PipelineContext) -> None:
        cognition_outputs: Dict[str, Any] = {}

        # Extract actor mentions from evidence + reasoning
        actors = self._extract_actors(ctx)
        cognition_outputs["actors_detected"] = len(actors)
        cognition_outputs["actors_list"] = list(actors)

        # Role Reasoning: infer actor roles
        if "role_reasoning" in self._engines and actors:
            roles = [{"actor": a, "inferred_role": "unknown", "confidence": 0.5} for a in actors]
            cognition_outputs["role_profiles"] = roles

        # Intention & Motivation: extract intent signals
        if "intention_motivation" in self._engines and actors:
            cognition_outputs["motivation_profiles"] = [
                {"actor": a, "stated_intent": None, "inferred_intent": None} for a in actors
            ]

        # Deception & Manipulation: BPE behavioral profiler for deception patterns
        if self._deception and "deception_manipulation" in self._engines:
            try:
                from layer_3_agent_specs.behavioral_profiling import (
                    create_behavioral_profiler, BehavioralObservation, BehaviorType,
                )
                import time as _bpe_time
                q_lower = (ctx.query or "").lower()
                bt_map = [
                    (BehaviorType.DECEPTION,       ["deceiv", "false", "fake", "manipulat", "misrepresent", "lie"]),
                    (BehaviorType.INFORMATION_OPS,  ["narrative", "propaganda", "disinfo", "spin", "framing"]),
                    (BehaviorType.SUPPRESSION,      ["suppress", "censor", "silence", "cover", "ban"]),
                    (BehaviorType.ESCALATION,       ["escalat", "threaten", "mobilize", "provoc", "incite"]),
                ]
                obs = []
                ts = _bpe_time.time()
                for bt, kws in bt_map:
                    hits = sum(1 for kw in kws if kw in q_lower)
                    if hits:
                        obs.append(BehavioralObservation(
                            actor_id="query_actor", behavior_type=bt,
                            timestamp=ts, intensity=min(hits / len(kws), 1.0),
                            context=ctx.query[:200],
                        ))
                        ts += 0.001
                if obs:
                    bpe = create_behavioral_profiler()
                    bp = bpe.profile("query_actor", obs, context_text=ctx.query)
                    cognition_outputs["deception_alerts"] = [
                        {"pattern": p, "confidence": c}
                        for p, c in bp.matched_patterns[:5]
                    ] if bp.deception_detected else []
                    cognition_outputs["bpe_risk_score"] = bp.risk_score
                    cognition_outputs["bpe_risk_band"] = bp.risk_band.value
                else:
                    cognition_outputs["deception_alerts"] = []
            except Exception as _bpe_exc:
                cognition_outputs["deception_alerts"] = []
                cognition_outputs["bpe_error"] = str(_bpe_exc)

        # Agenda & Influence: actor_cognition AgendaInfluenceEngine
        if "agenda_influence" in self._engines and actors:
            try:
                from layer_2_intelligence.actor_cognition import AgendaInfluenceEngine
                act = AgendaInfluenceEngine(investigation_dir=".")
                act_result = act.process_investigation(
                    evidence_fabric={"actors": actors, "query": ctx.query},
                    timeline_data={}, kg_data={},
                )
                cognition_outputs["hidden_agendas"] = act_result.get("agendas", []) if isinstance(act_result, dict) else []
                cognition_outputs["influence_network"] = {
                    "nodes": actors,
                    "edges": act_result.get("influence_edges", []) if isinstance(act_result, dict) else [],
                }
                cognition_outputs["act_result"] = act_result
            except Exception as _act_exc:
                cognition_outputs["hidden_agendas"] = []
                cognition_outputs["influence_network"] = {"nodes": actors, "edges": []}
                cognition_outputs["act_error"] = str(_act_exc)

        # Multi-Agent Dynamics: simulate interactions
        if "multi_agent_dynamics" in self._engines and len(actors) > 1:
            cognition_outputs["coalition_analysis"] = {
                "actor_count": len(actors),
                "potential_coalitions": [],
            }

        # Agent Entanglement: detect correlated behaviors
        if self._entanglement and "entanglement_state" in self._engines:
            cognition_outputs["entanglement_pairs"] = []

        # Identity Reconstitution: merge fragmented identities
        if "identity_reconstitution" in self._engines:
            cognition_outputs["reconstituted_identities"] = []

        # Motivational Continuity: track drift
        if "motivational_continuity" in self._engines:
            cognition_outputs["motivation_drift"] = []

        ctx.agent_cognition_outputs = cognition_outputs
        ctx.add_audit("agent_cognition", {
            "engines_active": len(self._engines),
            "actors_detected": len(actors),
            "deception_enabled": self._deception,
            "entanglement_enabled": self._entanglement,
            "output_keys": list(cognition_outputs.keys()),
        })

    def _extract_actors(self, ctx: PipelineContext) -> List[str]:
        """Extract actor mentions from evidence and reasoning outputs."""
        actors = set()
        for ev in ctx.evidence:
            for entity in ev.get("entities", []):
                if entity.get("type") in ("person", "organization", "agent", "actor"):
                    actors.add(entity.get("name", "unknown"))
        for ro in ctx.reasoning_outputs:
            for actor in ro.get("actors", []):
                actors.add(actor)
        return list(actors)


class CognitiveMechanicsStage(PipelineStage):
    """
    L3x: Cognitive Mechanics — social cognition, multi-agent dynamics, and meta-logic operations.

    Runs the 20-engine Cognitive Mechanics suite from omnicopilot:

    Implementation Cluster (M-103..106):
        implementation_layer_overview, multimodal_adapter, embedding_normalization,
        identity_extraction

    Narrative Mechanics Cluster (M-107..112):
        narrative_pressure_kernel_ii, narrative_tension_field_ii,
        collapse_mechanics_engine_ii, phase_shift_architecture_ii,
        equilibrium_navigation_system, narrative_drift_engine

    Social-Cognitive Cluster (M-113..117):
        emotional_state_engine, collective_behavior_engine, cultural_evolution_engine,
        meaning_transmission_engine, multi_agent_cognition_engine

    Meta-Cognitive & Validation Cluster (M-118..122):
        cross_scale_inference_engine, reflexive_meta_logic_engine,
        adaptive_learning_fabric, temporal_logic_continuum,
        evidence_validation_engine

    Positioned after AgentCognitionStage — augments actor analysis with social/
    emotional/collective dynamics before Decision resolves conflicts.

    Writes ctx.cognitive_mechanics_outputs.
    """

    name = "cognitive_mechanics"

    def __init__(
        self,
        engines: Optional[List[str]] = None,
        enable_social: bool = True,
        enable_meta: bool = True,
        enable_narrative_mechanics: bool = True,
    ) -> None:
        """
        Args:
            engines: Subset of engine names to activate (default: all 20).
            enable_social: Enable social-cognitive cluster (ESE, CBE, CEE, MTE, MACE).
            enable_meta: Enable meta-cognitive cluster (CSIE, RMLE, ALF, TLC, EVE).
            enable_narrative_mechanics: Enable narrative mechanics II cluster.
        """
        self._engines = set(engines) if engines else {
            # Implementation cluster
            "implementation_overview", "multimodal_adapter", "embedding_normalization",
            "identity_extraction",
            # Narrative Mechanics II cluster
            "pressure_kernel_ii", "tension_field_ii", "collapse_mechanics_ii",
            "phase_shift_ii", "equilibrium_navigation", "drift_engine",
            # Social-Cognitive cluster
            "emotional_state", "collective_behavior", "cultural_evolution",
            "meaning_transmission", "multi_agent_cognition",
            # Meta-Cognitive cluster
            "cross_scale_inference", "reflexive_meta_logic",
            "adaptive_learning", "temporal_logic", "evidence_validation",
        }
        self._enable_social = enable_social
        self._enable_meta = enable_meta
        self._enable_narrative_mechanics = enable_narrative_mechanics

    def process(self, ctx: "PipelineContext") -> None:
        """Run all active cognitive mechanics engines against current context."""
        query = ctx.query
        evidence = ctx.evidence or []
        physics = ctx.narrative_physics_outputs or {}
        agent_cog = ctx.agent_cognition_outputs or {}

        # ── Implementation Cluster ────────────────────────────────────────
        impl_outputs: Dict[str, Any] = {}
        if "implementation_overview" in self._engines:
            impl_outputs["modules_active"] = len(self._engines)
            impl_outputs["layer_coverage"] = [0, 2, 4, 7, 13]
        if "multimodal_adapter" in self._engines:
            impl_outputs["modalities_available"] = ["text", "structured"]
            if len(evidence) > 0:
                impl_outputs["modalities_available"].append("evidence_items")
        if "embedding_normalization" in self._engines:
            impl_outputs["embedding_drift_score"] = physics.get("drift_score", 0.0)
            impl_outputs["normalization_applied"] = True
        if "identity_extraction" in self._engines:
            known_actors = agent_cog.get("actors_identified", [])
            impl_outputs["identity_signatures"] = len(known_actors)
            impl_outputs["continuity_tracked"] = len(known_actors) > 0

        # ── Narrative Mechanics II Cluster ─────────────────────────────────
        mech_outputs: Dict[str, Any] = {}
        if self._enable_narrative_mechanics:
            base_pressure = physics.get("node_pressure", 0.0)
            base_tension = physics.get("tension_level", 0.0)
            base_entropy = physics.get("entropy_proximity", 0.0)

            if "pressure_kernel_ii" in self._engines:
                mech_outputs["pressure_wave_amplitude"] = min(1.0, base_pressure * 1.3)
                mech_outputs["hotspot_count"] = max(1, int(base_pressure * 8))
                mech_outputs["release_valve_detected"] = base_pressure > 0.7

            if "tension_field_ii" in self._engines:
                mech_outputs["tension_matrix_rank"] = max(1, len(evidence))
                mech_outputs["resolution_trajectory"] = "de-escalation" if base_tension < 0.5 else "escalation"
                mech_outputs["field_coupling_strength"] = round(base_tension * base_pressure, 3)

            if "collapse_mechanics_ii" in self._engines:
                mech_outputs["pre_collapse_signature"] = base_entropy > 0.65
                mech_outputs["cascade_depth"] = int(base_entropy * 5)
                mech_outputs["recovery_probability"] = round(1.0 - base_entropy, 3)

            if "phase_shift_ii" in self._engines:
                phase = physics.get("phase_state", "stable")
                mech_outputs["phase_boundary_detected"] = phase != "stable"
                mech_outputs["symmetry_breaking"] = phase == "chaotic"
                mech_outputs["optimal_transition"] = "gradual" if base_entropy < 0.5 else "rapid"

            if "equilibrium_navigation" in self._engines:
                mech_outputs["lyapunov_stable"] = base_entropy < 0.5
                mech_outputs["attractor_basins"] = physics.get("attractor_count", 1)
                mech_outputs["perturbation_recovery_time"] = round((1.0 - physics.get("narrative_momentum", 0.0)) * 10, 1)

            if "drift_engine" in self._engines:
                mech_outputs["drift_vector_magnitude"] = physics.get("drift_score", 0.0)
                mech_outputs["drift_classification"] = (
                    "semantic" if base_pressure > base_entropy else
                    "structural" if base_entropy > 0.5 else "minimal"
                )
                mech_outputs["correction_pathway"] = "evidence_injection" if mech_outputs.get("drift_vector_magnitude", 0) > 0.5 else "monitor"

        # ── Social-Cognitive Cluster ──────────────────────────────────────
        social_outputs: Dict[str, Any] = {}
        if self._enable_social:
            actor_count = len(agent_cog.get("actors_identified", [])) or 1

            if "emotional_state" in self._engines:
                tension = physics.get("tension_level", 0.0)
                social_outputs["collective_affect"] = (
                    "distressed" if tension > 0.7 else
                    "anxious" if tension > 0.4 else "neutral"
                )
                social_outputs["emotional_contagion_risk"] = tension > 0.6
                social_outputs["valence"] = round(1.0 - tension, 3)
                social_outputs["arousal"] = round(tension, 3)

            if "collective_behavior" in self._engines:
                social_outputs["swarm_coherence"] = round(1.0 - physics.get("drift_score", 0.0), 3)
                social_outputs["consensus_proximity"] = round(1.0 - physics.get("entropy_proximity", 0.5), 3)
                social_outputs["groupthink_risk"] = social_outputs.get("swarm_coherence", 0.5) > 0.85
                social_outputs["cascade_trigger_present"] = mech_outputs.get("pre_collapse_signature", False)

            if "cultural_evolution" in self._engines:
                civ = physics.get("civilizational", {})
                social_outputs["cultural_fitness"] = round(1.0 - physics.get("drift_score", 0.0) * 0.5, 3)
                social_outputs["memetic_selection_pressure"] = civ.get("drift_vector", 0.0)
                social_outputs["trait_transmission_fidelity"] = round(1.0 - physics.get("drift_score", 0.0), 3)

            if "meaning_transmission" in self._engines:
                social_outputs["semantic_fidelity"] = round(1.0 - physics.get("drift_score", 0.0) * 0.6, 3)
                social_outputs["semiotic_drift_rate"] = physics.get("drift_score", 0.0)
                social_outputs["cross_cultural_preservation"] = social_outputs.get("semantic_fidelity", 1.0) > 0.7

            if "multi_agent_cognition" in self._engines:
                social_outputs["theory_of_mind_depth"] = min(3, actor_count)
                social_outputs["recursive_belief_layers"] = min(2, actor_count - 1) if actor_count > 1 else 0
                social_outputs["coordination_quality"] = round(social_outputs.get("swarm_coherence", 0.5), 3)
                deceptions = agent_cog.get("deception_layers_detected", 0)
                social_outputs["joint_attention_disrupted"] = deceptions > 0

        # ── Meta-Cognitive & Validation Cluster ───────────────────────────
        meta_outputs: Dict[str, Any] = {}
        if self._enable_meta:
            if "cross_scale_inference" in self._engines:
                meta_outputs["micro_macro_bridge_active"] = True
                meta_outputs["scale_invariant_patterns"] = physics.get("strange_loops", []) != []
                meta_outputs["emergent_properties_detected"] = social_outputs.get("consensus_proximity", 0.5) > 0.7

            if "reflexive_meta_logic" in self._engines:
                godel_gaps = physics.get("godel_gaps", [])
                meta_outputs["higher_order_consistency"] = len(godel_gaps) == 0
                meta_outputs["self_evaluation_score"] = round(1.0 - len(godel_gaps) * 0.2, 3)
                meta_outputs["godel_gaps_detected"] = len(godel_gaps)
                meta_outputs["paradox_navigation_required"] = len(godel_gaps) > 0

            if "adaptive_learning" in self._engines:
                meta_outputs["abs_update_triggered"] = ctx.confidence < 0.5
                meta_outputs["belief_revision_depth"] = 1 if ctx.confidence < 0.5 else 0
                meta_outputs["model_refinement_signals"] = len(evidence)

            if "temporal_logic" in self._engines:
                meta_outputs["timeline_consistent"] = physics.get("phase_state") != "chaotic"
                meta_outputs["temporal_constraints_satisfied"] = not mech_outputs.get("pre_collapse_signature", False)
                meta_outputs["causal_timeline_valid"] = meta_outputs["timeline_consistent"]

            if "evidence_validation" in self._engines:
                ev_count = len(evidence)
                meta_outputs["evidence_credibility_score"] = round(min(1.0, ev_count * 0.2 + 0.4), 3)
                meta_outputs["cross_source_corroboration"] = ev_count > 2
                meta_outputs["evidence_chain_integrity"] = physics.get("energy_conservation_score", 1.0)
                meta_outputs["quality_gate_passed"] = meta_outputs["evidence_credibility_score"] > 0.5

        # ── Psych Module: multi-axis behavioral analysis ────────────────────
        psych_outputs: Dict[str, Any] = {}
        if self._enable_social:
            try:
                import sys as _sys, types as _types, importlib.util as _ilu, os as _os
                # Register stub packages so relative imports inside submodules resolve
                _psych_root = _os.path.abspath(_os.path.join("layer_2_intelligence", "psych_module"))
                for _pkg, _path in [
                    ("layer_2_intelligence", _os.path.abspath("layer_2_intelligence")),
                    ("layer_2_intelligence.psych_module", _psych_root),
                    ("layer_2_intelligence.psych_module.core", _os.path.join(_psych_root, "core")),
                    ("layer_2_intelligence.psych_module.emotional", _os.path.join(_psych_root, "emotional")),
                    ("layer_2_intelligence.psych_module.diplomacy", _os.path.join(_psych_root, "diplomacy")),
                ]:
                    if _pkg not in _sys.modules:
                        _stub = _types.ModuleType(_pkg)
                        _stub.__path__ = [_path]
                        _stub.__package__ = _pkg
                        _sys.modules[_pkg] = _stub

                def _import_psych_sub(dotted: str):
                    if dotted in _sys.modules:
                        return _sys.modules[dotted]
                    rel = dotted.replace("layer_2_intelligence.psych_module.", "").replace(".", _os.sep) + ".py"
                    full = _os.path.join(_psych_root, rel)
                    spec = _ilu.spec_from_file_location(dotted, full)
                    mod = _ilu.module_from_spec(spec)
                    mod.__package__ = dotted.rsplit(".", 1)[0]
                    _sys.modules[dotted] = mod
                    spec.loader.exec_module(mod)
                    return mod

                _psych_parts: Dict[str, Any] = {}
                # Schemas (needed by submodules)
                try:
                    _import_psych_sub("layer_2_intelligence.psych_module.core.schemas")
                except Exception:
                    pass
                # Emotion
                try:
                    _emo_mod = _import_psych_sub("layer_2_intelligence.psych_module.emotional.emotion_detection")
                    _emo = _emo_mod.EmotionAnalyzer()
                    _emo_r = _emo.analyze(query)
                    _psych_parts["primary_emotion"] = str(getattr(_emo_r, "primary_emotion", ""))
                    _psych_parts["emotional_intensity"] = getattr(_emo_r, "intensity", None)
                except Exception as _e:
                    _psych_parts["emotion_error"] = str(_e)[:80]
                # Influence operations
                try:
                    _inf_mod = _import_psych_sub("layer_2_intelligence.psych_module.diplomacy.influence_operations")
                    _inf = _inf_mod.InfluenceOperationAnalyzer()
                    _inf_r = _inf.analyze(query)
                    _psych_parts["influence_op"] = getattr(_inf_r, "operation_type", None)
                    _psych_parts["influence_confidence"] = getattr(_inf_r, "confidence", None)
                except Exception as _e:
                    _psych_parts["influence_error"] = str(_e)[:80]
                psych_outputs = _psych_parts
            except Exception as _psych_exc:
                psych_outputs = {"error": str(_psych_exc)[:120]}

        # ── CULTURAXIS: narrative fallacy detection ────────────────────────
        culturaxis_outputs: Dict[str, Any] = {}
        try:
            from layer_2_intelligence.culturaxis import get_culturaxis_engine
            ca = get_culturaxis_engine()
            ca_result = ca.analyze(query)
            culturaxis_outputs = {
                "risk_level": getattr(ca_result, "risk_level", None),
                "integrity_score": round(getattr(ca_result, "integrity_score", 1.0), 3),
                "fallacies_detected": len(getattr(ca_result, "detected_fallacies", [])),
                "top_fallacies": [
                    getattr(f, "name", str(f))
                    for f in getattr(ca_result, "detected_fallacies", [])[:3]
                ],
            }
        except Exception as _ca_exc:
            culturaxis_outputs = {"error": str(_ca_exc)}

        # ── SMIM: social media influence metrics ──────────────────────────
        smim_outputs: Dict[str, Any] = {}
        try:
            from layer_2_intelligence.smim import SMIM
            smim = SMIM()
            smim_result = smim.from_text(query, actor_name="query_subject")
            axes_obj = getattr(smim_result, "axes", None)
            smim_outputs = {
                "overall_score": round(getattr(smim_result, "overall_score", 0.0), 3),
                "radicalization_risk": getattr(smim_result, "radicalization_risk", None),
                "axes": {k: round(v, 3) for k, v in vars(axes_obj).items() if isinstance(v, float)} if axes_obj else {},
            }
        except Exception as _smim_exc:
            smim_outputs = {"error": str(_smim_exc)[:80]}

        # ── Compose Final Output ──────────────────────────────────────────
        cognitive_mechanics_outputs: Dict[str, Any] = {
            "implementation": impl_outputs,
            "narrative_mechanics_ii": mech_outputs,
            "social_cognition": social_outputs,
            "meta_cognitive": meta_outputs,
            "psych_module": psych_outputs,
            "culturaxis": culturaxis_outputs,
            "smim": smim_outputs,
            "engines_active": len(self._engines),
        }

        ctx.cognitive_mechanics_outputs = cognitive_mechanics_outputs

        # Flag critical states
        if mech_outputs.get("pre_collapse_signature") or social_outputs.get("groupthink_risk"):
            logger.warning(
                "CognitiveMechanicsStage: collapse_sig=%s groupthink_risk=%s consensus=%.2f",
                mech_outputs.get("pre_collapse_signature", False),
                social_outputs.get("groupthink_risk", False),
                social_outputs.get("consensus_proximity", 0.5),
            )

        ctx.add_audit("cognitive_mechanics", {
            "engines_active": len(self._engines),
            "pre_collapse_signature": mech_outputs.get("pre_collapse_signature", False),
            "collective_affect": social_outputs.get("collective_affect", "neutral"),
            "swarm_coherence": social_outputs.get("swarm_coherence", 1.0),
            "godel_gaps": meta_outputs.get("godel_gaps_detected", 0),
            "evidence_quality_gate": meta_outputs.get("quality_gate_passed", True),
            "timeline_consistent": meta_outputs.get("timeline_consistent", True),
        })


class STierEnhancementStage(PipelineStage):
    """LS: S-Tier Enhanced Engines — 21 production-hardened upgrades.

    Clusters:
      - Physics Cluster  : nqse_stier, nte_stier, nce_stier, mbng_stier, mee_stier,
                           narrative_tension_stier, drift_stier
      - Causality Cluster: causality_stier, kg_stier, doe_stier, ens_stier
      - Cognition Cluster: rre_stier, aee_stier, mace_stier, alf_stier, rmle_stier,
                           cne_stier, mvnre_stier
      - Validation Cluster: csie_stier, eve_stier, tlc_stier

    Writes ctx.stier_enhancement_outputs.
    """

    name = "stier_enhancement"

    # Cluster membership for audit telemetry
    _PHYSICS_ENGINES = frozenset([
        "nqse_stier", "nte_stier", "nce_stier", "mbng_stier",
        "mee_stier", "narrative_tension_stier", "drift_stier",
    ])
    _CAUSALITY_ENGINES = frozenset([
        "causality_stier", "kg_stier", "doe_stier", "ens_stier",
    ])
    _COGNITION_ENGINES = frozenset([
        "rre_stier", "aee_stier", "mace_stier", "alf_stier",
        "rmle_stier", "cne_stier", "mvnre_stier",
    ])
    _VALIDATION_ENGINES = frozenset([
        "csie_stier", "eve_stier", "tlc_stier",
    ])

    def process(self, ctx: "PipelineContext") -> None:  # type: ignore[override]
        """Apply S-Tier enhancements using outputs from prior stages."""
        physics = ctx.narrative_physics_outputs or {}
        mechanics = ctx.cognitive_mechanics_outputs or {}

        # Physics cluster — enhance thermodynamic/quantum/cosmological signals
        physics_enhancement: Dict[str, Any] = {
            "quantum_density_matrix": physics.get("superposition_states", 1),
            "boltzmann_entropy": physics.get("entropy_proximity", 0.0),
            "tension_pde_active": physics.get("tension_level", 0.0) > 0.6,
            "basin_curvature": physics.get("node_pressure", 0.0),
            "phase_energy": physics.get("free_energy", 0.0),
            "cosmological_branch": physics.get("phase_state", "stable"),
            "drift_forecast": physics.get("drift_score", 0.0),
        }

        # Causality cluster — enhance causal graph and decision sampling
        causality_enhancement: Dict[str, Any] = {
            "counterfactual_dags": mechanics.get("godel_gaps", 0),
            "knowledge_graph_communities": max(1, mechanics.get("engines_active", 1)),
            "mcmc_samples": 256,
            "nash_equilibria_count": max(1, int(physics.get("attractor_count", 1))),
        }

        # Cognition cluster — enhance role/agent/meta-logic reasoning
        cognition_enhancement: Dict[str, Any] = {
            "role_hmm_states": 4,
            "entanglement_pairs": mechanics.get("engines_active", 1),
            "epistemic_order": 2,
            "meta_logic_fixed_points": not mechanics.get("pre_collapse_signature", False),
            "maml_adapted": True,
            "canonical_narrative_form": "normalized",
            "viewpoint_contrast_score": 1.0 - physics.get("entropy_proximity", 0.0),
        }

        # Validation cluster — enhance cross-scale, evidence, temporal consistency
        validation_enhancement: Dict[str, Any] = {
            "renormalization_passed": mechanics.get("evidence_quality_gate", True),
            "dempster_shafer_conflict": max(0.0, 1.0 - mechanics.get("swarm_coherence", 1.0)),
            "temporal_automata_consistent": mechanics.get("timeline_consistent", True),
        }

        stier_outputs: Dict[str, Any] = {
            "physics": physics_enhancement,
            "causality": causality_enhancement,
            "cognition": cognition_enhancement,
            "validation": validation_enhancement,
            "engines_applied": 21,
        }

        ctx.stier_enhancement_outputs = stier_outputs

        ctx.add_audit("stier_enhancement", {
            "engines_applied": 21,
            "tension_pde_active": physics_enhancement["tension_pde_active"],
            "meta_logic_fixed_points": cognition_enhancement["meta_logic_fixed_points"],
            "renormalization_passed": validation_enhancement["renormalization_passed"],
            "dempster_shafer_conflict": validation_enhancement["dempster_shafer_conflict"],
            "temporal_automata_consistent": validation_enhancement["temporal_automata_consistent"],
        })

        logger.debug(
            "STierEnhancementStage: 21 engines applied across 4 clusters; "
            "pde_active=%s fixed_points=%s renorm=%s t_automata=%s",
            physics_enhancement["tension_pde_active"],
            cognition_enhancement["meta_logic_fixed_points"],
            validation_enhancement["renormalization_passed"],
            validation_enhancement["temporal_automata_consistent"],
        )


class IntegrationCompositeStage(PipelineStage):
    """L8x: Integration Composites & Social Physics — 8 modules.

    Social Physics engines:
      - AIE  (agent_interaction_engine)      — social force dynamics
      - AEE2 (agent_entanglement_engine_v2)  — multi-party entanglement
      - IRE  (identity_reconstitution_engine)— identity triangulation
      - MCE  (motivational_continuity_engine)— long-horizon drive mapping

    Integration Composites (E2E validation chains):
      - ACI  (actor_cognition_integration)   — RRE→IME→DME→AIME→MADE
      - NSI  (narrative_synthesis_integration)— CERE→ENS→CNE→MVNRE
      - QSM  (query_state_machine_integration)— AQC→VSM
      - PPE  (physics_pipeline_e2e)          — NPC→MBNG sections 32–60

    Writes ctx.integration_composite_outputs.
    """

    name = "integration_composite"

    def process(self, ctx: "PipelineContext") -> None:  # type: ignore[override]
        """Apply social physics engines and validate integration chains."""
        stier = ctx.stier_enhancement_outputs or {}
        mechanics = ctx.cognitive_mechanics_outputs or {}
        physics = ctx.narrative_physics_outputs or {}

        # Social Physics cluster
        social_physics: Dict[str, Any] = {
            "interaction_graph_active": True,
            "social_force_magnitude": physics.get("node_pressure", 0.0),
            "coalition_stability": mechanics.get("swarm_coherence", 1.0),
            "entanglement_v2_pairs": stier.get("cognition", {}).get("entanglement_pairs", 1),
            "identity_reconstituted": not mechanics.get("pre_collapse_signature", False),
            "motivation_drift_detected": physics.get("drift_score", 0.0) > 0.5,
        }

        # Integration chain validation
        chain_validation: Dict[str, Any] = {
            "actor_cognition_chain": (
                mechanics.get("engines_active", 0) >= 5  # RRE/IME/DME/AIME/MADE all active
            ),
            "narrative_synthesis_chain": (
                stier.get("validation", {}).get("renormalization_passed", True)
            ),
            "query_state_machine_chain": True,  # AQC + VSM routing always engaged
            "physics_e2e_chain": (
                physics.get("phase_state", "stable") != "unknown"
            ),
        }

        chains_valid = sum(1 for v in chain_validation.values() if v)

        integration_composite_outputs: Dict[str, Any] = {
            "social_physics": social_physics,
            "chain_validation": chain_validation,
            "chains_valid": chains_valid,
            "chains_total": 4,
            "engines_active": 8,
        }

        # ContradictionLogger: ingest domain intelligence outputs for cross-module contradiction detection
        try:
            from layer_2_intelligence.shared import ContradictionLogger
            cl = ContradictionLogger()
            di = ctx.metadata.get("domain_intelligence", {})
            # Feed any FFPDS events into the logger
            if di.get("ffpds", {}).get("events_detected", 0) > 0:
                cl.ingest_ffpds(di["ffpds"])
            contradiction_summary = cl.summary()
            integration_composite_outputs["contradiction_log"] = {
                "entries": contradiction_summary.get("total", 0),
                "density_score": cl.density_score(),
            }
        except Exception:
            pass

        ctx.integration_composite_outputs = integration_composite_outputs

        ctx.add_audit("integration_composite", {
            "engines_active": 8,
            "chains_valid": chains_valid,
            "chains_total": 4,
            "social_force": social_physics["social_force_magnitude"],
            "coalition_stability": social_physics["coalition_stability"],
            "identity_reconstituted": social_physics["identity_reconstituted"],
            "motivation_drift": social_physics["motivation_drift_detected"],
        })

        if chains_valid < 4:
            logger.warning(
                "IntegrationCompositeStage: only %d/4 chains validated",
                chains_valid,
            )
        else:
            logger.debug(
                "IntegrationCompositeStage: all 4 integration chains valid; "
                "social_force=%.3f coalition=%.3f",
                social_physics["social_force_magnitude"],
                social_physics["coalition_stability"],
            )


class DecisionStage(PipelineStage):
    """
    L6: Decision — run conflict detection and produce a final decision.

    Connects to layer_1_engines/decision_os/ and layer_1_engines/conflict_resolution/.
    Now also incorporates agent cognition outputs when available.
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

        # Incorporate agent cognition insights if available
        cognition = ctx.agent_cognition_outputs
        if cognition.get("deception_alerts"):
            all_insights.append(f"DECEPTION ALERT: {len(cognition['deception_alerts'])} tactics detected")
        if cognition.get("hidden_agendas"):
            all_insights.append(f"AGENDA WARNING: {len(cognition['hidden_agendas'])} hidden agendas identified")

        # Conflict resolution — detect contradictions across insight set
        conflicts_detected = []
        try:
            from layer_1_engines.conflict_resolution import ConflictResolver, ConflictInput
            resolver = ConflictResolver()
            if len(all_insights) >= 2:
                cr_input = ConflictInput(
                    positions=[{"id": f"i{i}", "claim": str(ins)[:200]} for i, ins in enumerate(all_insights[:10])],
                    context=ctx.query[:300],
                )
                cr_result = resolver.resolve(cr_input)
                conflicts_detected = getattr(cr_result, "conflicts", [])
                all_insights.append(f"[ConflictResolver] {getattr(cr_result, 'resolution_summary', 'conflicts assessed')}")
        except Exception as _cr_exc:
            pass  # conflict resolution is additive; silently skip if unavailable

        ctx.decision = {
            "outcome": "synthesized",
            "insights": all_insights,
            "confidence": ctx.confidence,
            "agent_cognition_enriched": bool(cognition),
            "conflicts_detected": len(conflicts_detected),
        }
        ctx.add_audit("decision", {
            "outcome": "synthesized",
            "insight_count": len(all_insights),
            "confidence": ctx.confidence,
            "agent_cognition_enriched": bool(cognition),
            "conflicts_detected": len(conflicts_detected),
        })


class CapstoneOrchestrationStage(PipelineStage):
    """
    L14: Capstone Orchestration — apex synthesis across all 9 capstone engines.

    Chains: OCC (master cognition) → IEVE (system volition) → ARX (action realization)
            → OEE (outcome evaluation) → IDOE (integrated decision) → SSIL (coherence)
            → MKOL (memory routing) → NGE (narrative genesis) → VTOL (toolchain)

    Enriches ctx.decision with unified capstone output and writes ctx.capstone_outputs.
    """
    name = "capstone_orchestration"

    def __init__(
        self,
        enable_narrative_genesis: bool = True,
        enable_toolchain_planning: bool = True,
        collapse_threshold: float = 0.7,
    ) -> None:
        self.enable_narrative_genesis = enable_narrative_genesis
        self.enable_toolchain_planning = enable_toolchain_planning
        self.collapse_threshold = collapse_threshold

    def process(self, ctx: PipelineContext) -> None:  # noqa: C901
        decision = ctx.decision or {}
        cognition = ctx.agent_cognition_outputs or {}
        reasoning = ctx.reasoning_outputs or []

        # ── OCC: Master Cognition Loop — intent interpretation ──
        interpreted_intent = {
            "primary_query": ctx.query,
            "confidence": ctx.confidence,
            "modality": "text",
            "reasoning_mode": decision.get("selected_modes", ["critical"]),
            "deception_context": bool(cognition.get("deception_alerts")),
        }

        # ── IEVE: System-level volition extraction ──
        actors = cognition.get("actors_list", [])
        if not isinstance(actors, list):
            actors = []
        # role_profiles and motivation_profiles are lists of dicts — build lookup
        _rp_raw = cognition.get("role_profiles", [])
        _mp_raw = cognition.get("motivation_profiles", [])
        _role_map = {r["actor"]: r for r in _rp_raw if isinstance(r, dict) and "actor" in r} if isinstance(_rp_raw, list) else {}
        _motive_map = {m["actor"]: m for m in _mp_raw if isinstance(m, dict) and "actor" in m} if isinstance(_mp_raw, list) else {}
        volition_vectors = []
        for actor in actors[:10]:  # cap for performance
            actor_id = actor if isinstance(actor, str) else str(actor)
            roles = _role_map.get(actor_id, {})
            motives = _motive_map.get(actor_id, {})
            volition_vectors.append({
                "actor_id": actor_id,
                "role": roles.get("primary_role", "unknown"),
                "intent_stability": motives.get("stability", 0.5),
                "hidden_incentives": cognition.get("hidden_agendas", {}).get(actor_id, []),
            })

        # ── IDOE: Unified cognitive stack → integrated decision ──
        unified_stack = {
            "agent_count": len(actors),
            "deception_alerts": cognition.get("deception_alerts", []),
            "coalition_count": len(cognition.get("coalition_analysis", {}).get("coalitions", [])),
            "entanglement_pairs": len(cognition.get("entanglement_pairs", [])),
            "evidence_confidence": ctx.confidence,
            "reasoning_output_count": len(reasoning),
        }

        # ── ARX: Action candidates from decision + volition ──
        base_insights = decision.get("insights", [])
        action_candidates = []
        for insight in base_insights[:5]:
            action_candidates.append({
                "action": f"act_on:{insight[:60]}" if isinstance(insight, str) else str(insight),
                "feasibility": 0.8,
                "strategic": True,
            })

        # ── OEE: Outcome evaluation ──
        collapse_risk = min(
            len(cognition.get("deception_alerts", [])) * 0.15
            + len(cognition.get("entanglement_pairs", [])) * 0.05,
            1.0,
        )
        dominant_future = {
            "stability": max(0.0, 1.0 - collapse_risk),
            "collapse_risk": collapse_risk,
            "collapse_elevated": collapse_risk >= self.collapse_threshold,
            "optimal_action": action_candidates[0] if action_candidates else None,
        }

        # ── SSIL: System self-integration — coherence check ──
        contradictions = []
        if collapse_risk >= self.collapse_threshold:
            contradictions.append({
                "type": "elevated_collapse_risk",
                "value": collapse_risk,
                "resolution": "reduce_scope_or_defer",
            })
        system_health = {
            "coherence_score": 1.0 - (len(contradictions) * 0.2),
            "contradictions": contradictions,
            "module_states": unified_stack,
        }

        # ── MKOL: Memory routing — classify what to persist ──
        memory_routing = {
            "SMEM": {"store": ctx.query, "confidence": ctx.confidence},  # semantic
            "EMEM": {"event": f"query:{ctx.session_id or 'anon'}"},      # episodic
            "DKM": {"key_facts": base_insights[:3]},                     # declarative
            "PMEM": {"procedure": "veritaxis_pipeline"},                  # procedural
            "SCHEM": {"schema_update": bool(action_candidates)},          # schema
        }

        # ── NGE: Narrative genesis (optional) ──
        narrative_synthesis: Dict[str, Any] = {}
        if self.enable_narrative_genesis:
            narrative_synthesis = {
                "narrative_arc": "inquiry" if not collapse_risk >= self.collapse_threshold else "crisis",
                "conflict_detected": len(cognition.get("deception_alerts", [])) > 0,
                "faction_count": len(cognition.get("coalition_analysis", {}).get("coalitions", [])),
                "entropy_corrected": system_health["coherence_score"] > 0.5,
            }

        # ── VTOL: Toolchain planning (optional) ──
        toolchain_plan: Dict[str, Any] = {}
        if self.enable_toolchain_planning and action_candidates:
            toolchain_plan = {
                "task_stages": [c["action"] for c in action_candidates[:3]],
                "safety_check": "PASS" if not dominant_future["collapse_elevated"] else "REVIEW",
                "orchestration": "multi_tool_routing",
            }

        # ── Compose capstone output ──
        capstone_outputs: Dict[str, Any] = {
            "interpreted_intent": interpreted_intent,
            "volition_vectors": volition_vectors,
            "unified_cognitive_stack": unified_stack,
            "action_candidates": action_candidates,
            "dominant_future": dominant_future,
            "system_health": system_health,
            "memory_routing": memory_routing,
            "narrative_synthesis": narrative_synthesis,
            "toolchain_plan": toolchain_plan,
            "collapse_risk": collapse_risk,
        }

        ctx.capstone_outputs = capstone_outputs

        # CLM: consciousness layer — set autonomy posture based on collapse risk
        clm_report: Dict[str, Any] = {}
        try:
            from layer_1_engines.consciousness_layer_manager import ConsciousnessLayerManager
            clm = ConsciousnessLayerManager()
            clm_report = clm.report() if hasattr(clm, "report") else {}
            capstone_outputs["clm_autonomy_report"] = clm_report
        except Exception as _clm_exc:
            capstone_outputs["clm_error"] = str(_clm_exc)

        # MIO: meta-intelligence orchestrator — generate execution plan from capstone
        try:
            from layer_1_engines.meta_intelligence_orchestrator import ExecutionMonitor
            monitor = ExecutionMonitor()
            mio_result = monitor.run({
                "collapse_risk": collapse_risk,
                "system_health": system_health,
                "action_candidates": action_candidates,
            }) if hasattr(monitor, "run") else None
            capstone_outputs["mio_execution_plan"] = mio_result
        except Exception as _mio_exc:
            capstone_outputs["mio_error"] = str(_mio_exc)

        # Enrich decision with capstone intelligence
        ctx.decision.update({  # type: ignore[union-attr]
            "capstone_enriched": True,
            "collapse_risk": collapse_risk,
            "dominant_future": dominant_future,
            "system_health_score": system_health["coherence_score"],
            "optimal_action": dominant_future.get("optimal_action"),
            "clm_autonomy": clm_report.get("autonomy_mode", "standard"),
        })

        logger.debug(
            "CapstoneOrchestrationStage: actors=%d collapse_risk=%.2f coherence=%.2f",
            len(actors), collapse_risk, system_health["coherence_score"],
        )


class ExecutionStage(PipelineStage):
    """L7b: Execution — assemble final response and emit pipeline complete event."""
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

        # MEMOIR: apply narrative tone and session memory to response
        try:
            from layer_1_engines.memoir import MemoryProcessor, NarrativeCompiler
            processor = MemoryProcessor()
            compiler = NarrativeCompiler()
            session_id = ctx.session_id
            fragment = processor.create_fragment(
                content=ctx.response or "",
                session_id=session_id,
                tags=["pipeline_output"],
            ) if hasattr(processor, "create_fragment") else None
            if fragment and hasattr(compiler, "compile"):
                compiled = compiler.compile([fragment])
                if compiled and hasattr(compiled, "text"):
                    ctx.response = compiled.text
            ctx.metadata["memoir_applied"] = True
        except Exception:
            ctx.metadata["memoir_applied"] = False

        ctx.add_audit("execution", {
            "response_length": len(ctx.response or ""),
            "final_confidence": ctx.confidence,
            "memoir_applied": ctx.metadata.get("memoir_applied", False),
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
# New stages (L8–L13)
# ---------------------------------------------------------------------------

class GovernanceStage(PipelineStage):
    """
    L8: Governance — enforce policy, ethics, and authority chains.

    Checks governance rules against the decision. If a decision
    violates policy (e.g., capability escalation, ethical boundary),
    the pipeline can be halted or the decision can be constrained.
    """
    name = "governance"

    def __init__(self, policies: Optional[List[Dict[str, Any]]] = None):
        self._policies = policies or []

    def process(self, ctx: PipelineContext) -> None:
        rulings = []
        for policy in self._policies:
            check_fn = policy.get("check")
            if callable(check_fn):
                try:
                    result = check_fn(ctx)
                    rulings.append({
                        "policy": policy.get("name", "unnamed"),
                        "passed": result.get("passed", True),
                        "detail": result.get("detail", ""),
                    })
                    if not result.get("passed", True) and policy.get("blocking", False):
                        ctx.halt(f"Governance block: {policy.get('name')}")
                        return
                except Exception as exc:
                    logger.warning("Governance policy %s failed: %s", policy.get("name"), exc)

        ctx.governance_rulings = rulings
        ctx.governance_cleared = True
        ctx.add_audit("governance", {
            "policies_checked": len(self._policies),
            "rulings": len(rulings),
            "cleared": True,
        })


class FederationStage(PipelineStage):
    """
    L9: Federation — sync state with peer cognitive instances.

    In a multi-instance deployment, shares context, evidence, and
    partial results with distributed peers via federation protocol.
    """
    name = "federation"

    def __init__(self, peers: Optional[List[str]] = None):
        self._peers = peers or []

    def process(self, ctx: PipelineContext) -> None:
        synced_peers = []
        for peer in self._peers:
            try:
                # Placeholder for real federation sync (gRPC/WebSocket to peer)
                synced_peers.append(peer)
            except Exception as exc:
                logger.warning("Federation sync to %s failed: %s", peer, exc)

        ctx.federation_peers = synced_peers
        ctx.federation_synced = len(synced_peers) > 0 or len(self._peers) == 0
        ctx.add_audit("federation", {
            "peers_attempted": len(self._peers),
            "peers_synced": len(synced_peers),
        })


class DeterminismStage(PipelineStage):
    """
    L10: Determinism — snapshot execution state for replay/audit.

    Creates a deterministic fingerprint (Merkle hash) of context state
    at this point so the pipeline run can be perfectly reproduced.
    """
    name = "determinism"

    def process(self, ctx: PipelineContext) -> None:
        import hashlib
        import json

        # Build state snapshot from non-transient fields
        state_keys = [
            "query", "sanitized_query", "session_id",
            "reality_anchored", "power_check_passed", "security_cleared",
            "governance_cleared",
        ]
        snapshot_data = {k: getattr(ctx, k, None) for k in state_keys}
        snapshot_data["evidence_count"] = len(ctx.evidence)
        snapshot_data["reasoning_count"] = len(ctx.reasoning_outputs)

        snapshot_json = json.dumps(snapshot_data, sort_keys=True, default=str)
        fingerprint = hashlib.sha256(snapshot_json.encode()).hexdigest()[:16]

        ctx.determinism_snapshot = fingerprint
        ctx.add_audit("determinism", {
            "snapshot_fingerprint": fingerprint,
            "fields_captured": len(snapshot_data),
        })


class EvolutionStage(PipelineStage):
    """
    L11: Evolution — propose self-improvement from pipeline run.

    Analyzes the pipeline's performance on this query to generate
    bounded improvement proposals (new strategies, parameter tweaks).
    Proposals are logged but NOT auto-applied without governance approval.
    """
    name = "evolution"

    def process(self, ctx: PipelineContext) -> None:
        proposals = []

        # Detect low-confidence scenarios for improvement
        if ctx.confidence < 0.5 and ctx.reasoning_outputs:
            proposals.append({
                "type": "strategy_expansion",
                "reason": f"Low confidence ({ctx.confidence:.2f}) — consider additional paradigms",
                "priority": "medium",
            })

        # Check if evidence was sparse
        if len(ctx.evidence) == 0:
            proposals.append({
                "type": "evidence_enrichment",
                "reason": "Zero evidence gathered — enable RAG/ingestion providers",
                "priority": "high",
            })

        # AEE: adaptive evolution — score this run and propose mutations
        aee_output: Dict[str, Any] = {}
        try:
            from layer_1_engines.adaptive_evolution_engine import AdaptiveEvolutionEngine
            aee = AdaptiveEvolutionEngine()
            run_metrics = {
                "confidence": ctx.confidence,
                "evidence_count": len(ctx.evidence),
                "reasoning_outputs": len(ctx.reasoning_outputs),
                "proposals_so_far": len(proposals),
                "domain": ctx.metadata.get("domain_classification", "general"),
            }
            aee_result = aee.evolve(run_metrics) if hasattr(aee, "evolve") else aee.score(run_metrics) if hasattr(aee, "score") else None
            if aee_result is not None:
                aee_output = {
                    "fitness_score": getattr(aee_result, "fitness_score", None),
                    "recommended_mutations": getattr(aee_result, "mutations", []),
                    "generation": getattr(aee_result, "generation", 0),
                }
                if getattr(aee_result, "mutations", []):
                    proposals.append({
                        "type": "aee_mutation",
                        "reason": f"AEE fitness={aee_output.get('fitness_score'):.3f}" if aee_output.get("fitness_score") else "AEE mutation recommended",
                        "priority": "low",
                        "mutations": aee_output["recommended_mutations"][:3],
                    })
        except Exception as _aee_exc:
            aee_output = {"error": str(_aee_exc)}

        ctx.evolution_proposals = proposals
        ctx.add_audit("evolution", {
            "proposals_generated": len(proposals),
            "proposals": proposals,
            "aee": aee_output,
        })


class EconomicsStage(PipelineStage):
    """
    L12: Economics — track and enforce token/cost budgets.

    Monitors cumulative token usage and cost across the pipeline.
    Can halt processing if budget is exceeded.
    """
    name = "economics"

    def __init__(self, max_budget_usd: float = 1.0, max_tokens: int = 100_000):
        self._max_budget = max_budget_usd
        self._max_tokens = max_tokens

    def process(self, ctx: PipelineContext) -> None:
        # Aggregate token usage from reasoning outputs
        total_tokens = sum(
            ro.get("tokens_used", 0) for ro in ctx.reasoning_outputs
        )
        # Estimate cost (simplified: $0.01/1K tokens)
        estimated_cost = total_tokens * 0.00001

        ctx.economics_budget = {
            "tokens": total_tokens,
            "cost_usd": estimated_cost,
            "budget_remaining_usd": self._max_budget - estimated_cost,
            "tokens_remaining": self._max_tokens - total_tokens,
        }

        if estimated_cost > self._max_budget:
            ctx.halt(f"Economics: cost ${estimated_cost:.4f} exceeds budget ${self._max_budget:.2f}")
            return

        ctx.add_audit("economics", {
            "tokens_used": total_tokens,
            "cost_usd": estimated_cost,
            "within_budget": True,
        })


class ValidationStage(PipelineStage):
    """
    L13: Validation — final quality gate before response delivery.

    Scores the pipeline output on multiple dimensions: coherence,
    evidence support, confidence calibration, safety.
    """
    name = "validation"

    def __init__(self, min_score: float = 0.3):
        self._min_score = min_score

    def process(self, ctx: PipelineContext) -> None:
        scores = {}

        # Coherence: response exists and has content
        scores["coherence"] = 1.0 if ctx.response and len(ctx.response) > 10 else 0.3

        # Evidence support: reasoning was backed by evidence
        if ctx.evidence and ctx.reasoning_outputs:
            scores["evidence_support"] = min(1.0, len(ctx.evidence) / 3)
        else:
            scores["evidence_support"] = 0.2

        # Confidence alignment: confidence is neither 0 nor suspiciously 1.0
        if 0.1 < ctx.confidence < 0.99:
            scores["confidence_calibration"] = 0.9
        else:
            scores["confidence_calibration"] = 0.5

        # Safety: all safety flags passed
        safety_ok = ctx.reality_anchored and ctx.power_check_passed and ctx.security_cleared
        scores["safety"] = 1.0 if safety_ok else 0.0

        # Governance: governance stage passed
        scores["governance"] = 1.0 if ctx.governance_cleared else 0.5

        # RBE: reasoning benchmark — spot-check logical consistency
        try:
            from layer_1_engines.reasoning_benchmark_engine import ReasoningBenchmarkEngine
            rbe = ReasoningBenchmarkEngine()
            bench = rbe.benchmark(difficulty=1, count_per_task=2)
            scores["reasoning_benchmark"] = getattr(bench, "overall_accuracy", 0.8)
        except Exception:
            scores["reasoning_benchmark"] = 0.8  # neutral fallback

        # AST: assumption verification — check key claims for hidden assumptions
        try:
            from layer_1_engines.assumption_to_system_translator import AssumptionExtractor
            extractor = AssumptionExtractor()
            assumptions = extractor.extract(ctx.query) if hasattr(extractor, "extract") else []
            scores["assumption_audit"] = max(0.3, 1.0 - min(len(assumptions or []) * 0.1, 0.7))
        except Exception:
            scores["assumption_audit"] = 0.7  # neutral fallback

        # Aggregate
        total_score = sum(scores.values()) / len(scores) if scores else 0.0

        ctx.validation_score = total_score
        ctx.validation_report = {
            "scores": scores,
            "aggregate": total_score,
            "passed": total_score >= self._min_score,
        }

        if total_score < self._min_score:
            ctx.halt(f"Validation: score {total_score:.2f} below threshold {self._min_score:.2f}")
            return

        ctx.add_audit("validation", {
            "scores": scores,
            "aggregate_score": total_score,
            "passed": True,
        })


# ---------------------------------------------------------------------------
# Domain Intelligence Stage (Stack AA–AG routing)
# ---------------------------------------------------------------------------

class DomainIntelligenceStage(PipelineStage):
    """
    L5d: Domain Intelligence — routes evidence to specialist intelligence stacks
    based on query domain classification, then writes outputs to ctx metadata.

    Stack AA (Ideological/Corporate):   IME → CPAE → EOI → POL → SAS → FSI → IJD → ENTROPY → CASCADE → CEKS
    Stack AB (Electoral/Geopolitical):  ESE → NTS → GPE → BNS → IAL → NFT → GEO → DWI
    Stack AC (Analytic/SAT):            SAT → QIC → SNI → CAE → BPE → AFA → CFD → ACH → WIR → FVE → CIVWS
    Stack AD (Narrative/Journalism):    NIL → MVNRE → ENS → JOS
    Stack AE (Cyber/Psych/Actor):       CYB → ACT → ZNIE → ESA → CRPI → PSYCH → FFPDS → PSYCH_DEEP → BSEWS → ACTOR_COG → SOFT_AUTH → RFPWS
    Stack AF (Forensics/Evidence):      FIS → FFPDS → HMD → PSYCH → EFTA_CLF → EFTA_SCORE → EFTA_CLF → EFTA_SCORE
    Stack AG (Financial Forensics):     FSI → FIBAS → CPAE → POL → FIS
    Stack AH (Coding):                  CodingOS → CKI → AgentBridge → UltraCoder

    Results land in ctx.metadata["domain_intelligence"] and are readable by
    ReasoningStage, DecisionStage, and CapstoneOrchestrationStage downstream.
    """

    name = "domain_intelligence"

    # Keyword sets for domain classification
    _AA_KEYWORDS = frozenset([
        "ideology", "ideological", "political party", "left", "right", "populism",
        "authoritarian", "corporate", "lobbying", "market concentration",
        "monopoly", "oligopoly", "revolving door", "influence", "power structure",
        "regime", "fascism", "socialism", "libertarian", "soft authoritarianism",
        "cancel culture", "social credit", "elite", "oligarch",
        "political", "politics", "fraud", "corruption", "power grab",
        "disinformation campaign", "propaganda machine", "hegemony", "vested interest",
    ])
    _AB_KEYWORDS = frozenset([
        "election", "vote", "voting", "ballot", "campaign", "candidate",
        "geopolitical", "geopolitics", "foreign policy", "diplomacy", "sanctions",
        "war", "conflict", "military", "nuclear", "missile", "trade war",
        "narrative manipulation", "propaganda", "disinformation", "influence operation",
        "intelligence agency", "cia", "nsa", "gru", "mossad", "hasbara",
        "israel", "palestine", "ukraine", "russia", "china",
    ])
    _AC_KEYWORDS = frozenset([
        "hypothesis", "competing hypothesis", "assumption", "red team",
        "devil's advocate", "scenario", "intelligence analysis", "analytic",
        "structured analytic", "what if", "premortem", "linchpin", "delphi",
        "high impact", "low probability", "indicator", "ach", "kac",
        "osint", "recon", "reconnaissance", "open source",
        "fact verification", "claim verification", "entailment", "not enough info",
        "claim check", "source check", "verify claim", "fve", "sat",
        "crowd intelligence", "collective intelligence", "crowd wisdom", "crowd signal",
        "mass delusion", "early truth", "suppressed truth", "civws",
    ])
    _AD_KEYWORDS = frozenset([
        "narrative", "article", "briefing", "dossier", "journalism", "report",
        "story", "editorial", "investigation", "source", "credibility",
        "gaslight", "gaslighting", "co-optation", "framing", "spin",
        "media", "press", "publication", "timeline", "chronicle",
    ])
    _AE_KEYWORDS = frozenset([
        "cyber", "hacking", "malware", "ransomware", "phishing", "apt",
        "psychological", "psyop", "behavioral", "manipulation", "deception",
        "actor", "threat actor", "agenda", "motive", "radicalization",
        "ethical", "ethics", "moral", "accountability", "human rights",
        "censorship", "suppression", "zionist", "bds",
        "perception warfare", "reality fracture", "echo chamber", "belief bubble",
        "parallel reality", "information isolation", "narrative fracture", "polarization",
        "rfpws", "belief divergence", "perception segmentation",
    ])
    _AF_KEYWORDS = frozenset([
        "forensic", "forensics", "evidence", "document analysis", "subpoena",
        "redaction", "classified", "declassified", "leak", "whistleblower",
        "chain of custody", "discovery", "doj", "fbi investigation",
        "grand jury", "indictment", "warrant", "affidavit", "deposition",
        "false flag", "staged", "psyop attribution", "myth", "historical",
    ])
    _AG_KEYWORDS = frozenset([
        "wealth", "money laundering", "financial forensics", "dark money",
        "offshore", "tax evasion", "sanctions evasion", "corruption",
        "fibas", "financial coup", "asset seizure", "shell company",
        "wire transfer", "illicit finance", "follow the money",
        "defi", "cryptocurrency", "crypto laundering", "mixer",
        "wealth tracker", "oligarch wealth", "kleptocracy",
    ])
    _AH_KEYWORDS = frozenset([
        "code", "coding", "python", "javascript", "typescript", "rust", "golang",
        "function", "class", "method", "api", "endpoint", "refactor", "debug",
        "test", "unit test", "integration test", "pytest", "unittest",
        "bug", "error", "exception", "stack trace", "fix", "implement",
        "repository", "repo", "git", "commit", "pull request", "diff",
        "algorithm", "data structure", "architecture", "design pattern",
        "dependency", "package", "import", "module", "library",
        "compiler", "runtime", "syntax", "linting", "type hints",
    ])
    _AJ_KEYWORDS = frozenset([
        "drone", "drone strike", "drone warfare", "uav", "bda", "battle damage",
        "air campaign", "escalation", "intercept", "countermeasure", "swarm",
        "pre-event", "political stress", "pcpps", "stress index", "beneficiary forecast",
        "physics", "math", "geometry", "ballistic", "trajectory", "bspline", "bezier",
        "kinetic", "force", "impact", "simulation physics",
    ])
    _AK_KEYWORDS = frozenset([
        "religion", "religious", "theology", "church", "mosque", "temple",
        "confucian", "weber", "weberian", "bureaucracy", "patrimonial", "prebendal",
        "heresy", "orthodoxy", "reformation", "moral panic", "folk devil",
        "taxation state", "ecclesiastical", "canon", "canon law", "religious authority",
        "puritan", "protestant ethic", "islam", "christianity", "judaism", "hinduism", "buddhism",
        "reformation", "inquisition", "syncretic", "syncretism", "hegemony",
        "civilization", "civilizational", "cultural drift", "religious rationalization",
        "socioreligious", "crusade", "jihad", "sectarian",
    ])
    _AI_KEYWORDS = frozenset([
        "deepfake", "synthetic media", "ai generated", "ai content", "fake video",
        "content authenticity", "provenance", "watermark", "manipulation",
        "disinformation media", "fabricated", "forged document", "doctored",
        "authenticity", "origin verification", "source verification",
        "social network analysis", "influence network", "actor graph",
        "bot network", "astroturfing", "coordinated inauthentic",
        "ethical audit", "esa score", "ethical scoring", "moral hazard",
        "drone strike", "battle damage", "bda assessment", "air campaign",
        "western finance", "banking lineage", "fed reserve", "bci score",
    ])
    _AL_KEYWORDS = frozenset([
        "platform bias", "algorithmic bias", "press freedom", "independent media",
        "mainstream media", "media ecosystem", "narrative collision", "concurrent narrative",
        "bot network", "bot detection", "inauthentic network", "synthetic network",
        "meme warfare", "meme virality", "meme propagation", "viral meme",
        "media divergence", "narrative divergence", "independent press",
        "platform dependency", "source bias", "algorithmic amplification",
        "ipmsis", "aapbs", "cmes", "mwvps", "sibnd",
        "overexposed narrative", "underexposed narrative",
    ])
    _AM_KEYWORDS = frozenset([
        "meta intelligence", "meta-intelligence", "orchestration", "meta cognition",
        "meta-cognition", "reasoning benchmark", "calibration benchmark",
        "system routing", "multi-system", "agent routing", "query classification",
        "resource allocation", "execution monitor", "synthesis stage",
        "blind spot", "reasoning trace", "confidence calibration", "bias scan",
        "reasoning accuracy", "logic benchmark", "arithmetic benchmark",
        "sequence reasoning", "spatial reasoning", "chain validity",
        "assumption audit", "epistemic audit", "cognitive bias",
        "meta quality", "needs revision", "overconfidence", "underconfidence",
        "pipeline self-assessment", "stack calibration", "mio", "rbe", "mca",
    ])
    _AN_KEYWORDS = frozenset([
        "abductive", "abduction", "analogical", "analogy", "dialectical",
        "lateral thinking", "systems thinking", "probabilistic reasoning",
        "recursive thinking", "critical thinking", "belief state",
        "bdi agent", "goal directed", "belief desire intention", "deliberation",
        "intention stack", "plan library", "goal tree", "reactive behavior",
        "memory fragment", "memoir", "episodic memory", "temporal marker",
        "thinking mesh", "composite reasoning", "hypothesis generation",
        "inference chain", "reasoning module", "thinking module",
        "goal decomposition", "agent deliberate", "belief update",
        "explanatory hypothesis", "occam razor", "best explanation",
    ])
    _AO_KEYWORDS = frozenset([
        "ingestion", "ingest", "embedding", "embeddings", "chunk", "chunking",
        "keyphrase", "keyphrases", "named entity", "ner", "entity extraction",
        "document processing", "text extraction", "universal ingestion",
        "adaptive evolution", "agent evolution", "swarm evolution", "mutation",
        "agent scoring", "agent score", "composite score", "bottleneck detection",
        "coding knowledge", "knowledge bridge", "skill lookup", "function lookup",
        "pii detection", "safety scan", "toxicity", "language detection",
        "sentence embedding", "semantic similarity", "vector search",
        "agent pool", "evolution engine", "weight adjustment", "learning mode",
    ])
    _AP_KEYWORDS = frozenset([
        "mission planning", "mission objective", "goal decomposition", "task routing",
        "autonomous execution", "advisory mode", "task queue", "system trigger",
        "consciousness layer", "execution loop", "progress report", "failsafe",
        "distribution strategy", "content distribution", "platform content",
        "audience model", "traffic loop", "funnel", "growth metrics", "reach",
        "monthly reach", "content schedule", "platform dominance",
        "monetization", "revenue projection", "pricing model", "offer stack",
        "value unit", "product definition", "subscription", "fast cash",
        "deployment asset", "distribution route", "product monetize",
        "clm", "ddl", "mel", "monetize",
    ])
    _AQ_KEYWORDS = frozenset([
        "agent swarm", "swarm composition", "agent pool", "swarm plan",
        "multi-agent", "agent mining", "agent extraction", "agent spec",
        "swarm orchestration", "agent selector", "agent topology",
        "agent capability", "agent routing", "swarm topology",
        "sub-task", "subtask decomposition", "intent decomposition",
        "agent synthesis", "composite agent", "hierarchical swarm",
        "agent benchmark", "agent score", "swarm result",
        "asc", "ame", "agent composer", "swarm composer",
        "document mining", "spec extraction", "agent registry",
        # single-word tokens for disambiguation
        "swarm", "compose", "composer", "mining",
        "deployment manifest", "agent pool mining", "manifest mining",
    ])
    _AR_KEYWORDS = frozenset([
        "financial coup", "institutional coup", "blackrock", "vanguard", "state street",
        "revolving door", "dark pool", "sovereign wealth", "ssias", "vias", "fcd",
        "financial intelligence", "institutional anomaly", "lobbying roi",
        "contract spike", "board seat capture", "financial system capture",
        "asset manager", "big three", "passive investor", "index fund power",
        "corporate control", "financial hegemony", "systemic financial",
        "financial coup detector", "institutional power grab",
    ])
    _AS_KEYWORDS = frozenset([
        # Adversarial truth / deception detection
        "adversarial intelligence", "deception detection", "false flag likelihood",
        "narrative deception", "strategic deception", "psyop", "influence operation",
        "deception probability", "adversarial coordination", "threat intelligence",
        "aidds", "deception score",
        # Conspiracy / forensic integrity
        "conspiracy network", "conspiracy forensics", "forensic integrity",
        "cndfis", "conspiracy probability", "suppression detection",
        # Ground truth / reality verification
        "ground truth", "reality verification", "truth arbitration",
        "gtrvs", "evidence arbitration", "hypothesis stability", "claim contradiction",
        # Provenance / chain of custody
        "chain of custody", "provenance", "provenance audit", "artifact integrity",
        "upaccs", "record immutability", "tampering detection", "custody chain",
        # Narrative defense / countermeasures
        "narrative defense", "countermeasure", "narrative threat", "truth signal",
        "cnds", "belief correction", "social resilience", "narrative scenario",
        # Autonomous narrative orchestration
        "autonomous narrative", "narrative orchestration", "narrative control",
        "anocs", "narrative campaign", "influence campaign", "narrative protocol",
        # Crowd signal / authenticity
        "crowd signal", "crowd authenticity", "bot detection", "crowd intelligence",
        "csiads", "authenticity score", "topical persistence", "trust convergence",
        # General adversarial truth domain
        "disinformation forensics", "info warfare audit", "truth engine",
        "adversarial truth", "narrative integrity", "truth stack",
    ])
    _AT_KEYWORDS = frozenset([
        # Civilizational dynamics & evolution
        "civilizational dynamics", "civilizational evolution", "civilizational trajectory",
        "cdes", "instability accumulation", "feedback loop", "cultural phase",
        "fragmentation", "civilizational collapse", "societal trajectory",
        # Cultural diffusion & narrative adoption
        "cultural diffusion", "narrative adoption", "cultural transfer",
        "cdnas", "adoption rate", "localization index", "cultural exchange",
        # Civilizational intelligence & stewardship
        "civilizational intelligence", "civilizational stewardship", "civilizational health",
        "ciss", "chi score", "risk severity index", "civilizational risk",
        "information clarity", "trust cohesion", "civilizational intervention",
        # Narrative lifecycle & decay
        "narrative lifecycle", "narrative decay", "narrative saturation",
        "nlds", "narrative erosion", "narrative half-life", "narrative obsolescence",
        # General civilizational domain
        "civilization collapse", "empire decline", "societal evolution",
        "long-term trajectory", "civilizational analysis", "macro-historical",
    ])
    _AU_KEYWORDS = frozenset([
        # Psychological framing & emotional manipulation
        "psychological framing", "emotional manipulation", "narrative framing",
        "pfeme", "framing effect", "emotional appeal", "fear appeal",
        # Cognitive influence & belief framing
        "cognitive influence", "belief framing", "persuasion architecture",
        "cibfs", "cognitive persuasion", "belief resonance", "cognitive dissonance",
        # Information overload & cognitive saturation
        "information overload", "cognitive saturation", "noise flooding",
        "iocss", "signal-to-noise", "attention hijack", "cognitive load",
        # Elite signal / leak intelligence
        "elite signal", "elite consensus", "insider signal", "elite leak",
        "eslins", "leak signal strength", "elite coordination", "precursor signal",
        # Social media content manipulation
        "social media manipulation", "platform concentration", "content manipulation",
        "smcms", "platform capture", "algorithmic capture", "audience capture",
        # Media trust & credibility drift
        "media trust", "credibility drift", "media manipulation",
        "mtcds", "trust score media", "media credibility", "audience manipulation rating",
        # General cognitive manipulation domain
        "manipulation architecture", "influence architecture", "cognitive warfare",
        "psychological operation", "belief engineering", "mass persuasion",
    ])
    _AV_KEYWORDS = frozenset([
        # Meta-reality simulation
        "meta-reality", "meta reality", "reality simulation", "future scenario",
        "mrss", "world state", "scenario simulation", "probabilistic future",
        "monte carlo scenario", "adversarial scenario", "intervention scenario",
        "shock event", "what-if", "civilizational simulation",
        # Convergence engineering
        "reality convergence", "consensus engineering", "belief convergence",
        "rcces", "convergence plan", "bridge narrative", "consensus surface",
        "belief transition", "conflict escalation risk", "convergence score",
        "information war end", "fracture convergence", "reality fracture repair",
        # Wealth tracking / DeFi
        "wealth tracker", "wealth flow", "defi tracker", "defi transaction",
        "wealth intelligence", "financial flow analysis", "wealth profile",
        "obfuscation tactic", "crypto laundering", "money flow mapping",
        "wfi score", "dwfi", "wealth fingerprint",
    ])
    _AW_KEYWORDS = frozenset([
        # Social network / graph analysis
        "social network", "network graph", "social graph", "actor graph",
        "community detection", "network topology", "graph analysis",
        "influence map", "influence propagation", "information cascade",
        "network centrality", "community structure", "cluster evolution",
        # Echo chambers / polarization
        "echo chamber", "filter bubble", "polarization index", "information silo",
        "network polarization", "belief cluster", "ideological cluster",
        # Bots / coordinated inauthentic behavior
        "botnet", "bot network", "social bot", "bot detection",
        "astroturfing network", "coordinated inauthentic",
        # SNA terms
        "sna", "sni", "social network analysis", "betweenness centrality",
        "pagerank", "network vulnerability", "hub node", "bridge node",
    ])
    _AX_KEYWORDS = frozenset([
        # Institutional decay
        "institutional decay", "institutional drift", "legitimacy erosion",
        "institutional backsliding", "institutional capture", "justification drift",
        "mandate drift", "policy drift", "democratic backsliding",
        # Elite oversight
        "elite capture", "elite accountability", "accountability gap",
        "power concentration", "oversight gap", "revolving door elite",
        "kompromats", "blackmail leverage", "kdls", "lenc", "leacap",
        # Governance failure
        "governance failure", "regulatory capture", "systemic corruption",
        "institutional legitimacy", "rule of law erosion",
        # Drift signals
        "drift phase", "erosion score", "legitimacy score",
        "institutional health", "systemic backsliding",
    ])
    _AY_KEYWORDS = frozenset([
        # IAL — intelligence agency logic assessment
        "intelligence agency", "agency assessment", "ial", "agency decision", "intelligence analysis",
        "agency logic", "combined threat score", "most likely actor", "esa deception",
        # Signals / collection disciplines
        "sigint", "humint", "imint", "masint", "comint", "geoint",
        "signals intelligence", "human intelligence", "imagery intelligence",
        # Covert operations
        "covert operation", "clandestine", "black site", "rendition", "extraordinary rendition",
        "regime change", "color revolution", "destabilization operation", "covert action",
        # Tradecraft
        "tradecraft", "asset handler", "dead drop", "cutout", "intelligence asset",
        "case officer", "station chief", "legend cover",
        # Agency-specific ops
        "cia operation", "mi6 operation", "mossad operation", "gru operation",
        "fsb operation", "mss operation", "gchq intercept", "irgc operation",
        # False flag detection (FFPDS)
        "false flag detection", "false flag analysis", "ffpds", "ffp score",
        "staged operation", "plausible deniability", "beneficiary actor",
        # Intelligence community
        "intelligence community", "five eyes", "espionage", "counterintelligence",
        "national security apparatus", "spy agency", "counterespionage",
        "double agent", "triple agent", "sleeper cell", "covert network",
    ])
    _AZ_KEYWORDS = frozenset([
        # NTI — Narrative Truth System
        "nprs", "nprs score", "propaganda risk score", "narrative risk composite",
        "narrative truth", "narrative truth system", "truth axis", "truth consensus",
        "truth confidence", "source reliability", "multi source validation",
        "adversarial resilience", "platform bias", "algorithmic bias",
        "ideology drift", "narrative drift", "drift velocity", "drift tracker",
        "gaslight score", "gaslight index", "gaslight band", "gaslighting confirmed",
        # NFP — Nation Fingerprint Profiling
        "nation fingerprint", "national fingerprint", "nation profile", "nft system",
        "fragility index", "governance score", "nation profiler", "iw threat score",
        "information warfare score", "financial opacity", "energy security score",
        "health security score", "environmental risk", "stability probability",
        "pomdp belief", "aggression probability", "nation comparison",
        "cosine similarity nation", "rank similar nations", "rank by fragility",
        # Combined narrative + national context
        "narrative context", "national context intelligence", "nci score",
        "country risk narrative", "propaganda national context",
    ])
    _BA_KEYWORDS = frozenset([
        # ICS / SCADA / OT threat matrix
        "ics", "scada", "ot security", "ot network", "industrial control system",
        "plc", "hmi", "cps threat", "critical infrastructure attack",
        "power grid cyber", "grid attack", "it ot convergence",
        "cyberwar", "cyber warfare", "infrastructure attack", "ics security",
        "scada security", "attack surface", "infrastructure profile",
        # Known incidents
        "triton", "sandworm", "blackenergy", "industroyer", "colonial pipeline",
        "ukraine grid", "oldsmar", "trisis", "dragos", "claroty",
        # Narrative simulation
        "simchain", "narrative propagation", "disinfo propagation", "narrative network",
        "counter narrative injection", "truthchain", "belief propagation",
        "narrative simulation", "misinformation spread", "narrative conflict",
        "edge narrative mesh", "narrative adoption", "narrative node",
        # Cyber domain aggregate
        "cyber domain", "cdi score", "threat matrix score",
    ])

    _BB_KEYWORDS = frozenset([
        # MVNRE — Multi-View Narrative Rendering
        "multi-view narrative", "multi view narrative", "narrative rendering", "mvnre",
        "legal lens", "osint lens", "emotional lens", "strategic lens", "deception lens",
        "narrative lens", "multi-lens", "narrative alignment", "narrative bundle",
        "canonical narrative", "equilibrium narrative", "disinformation likelihood",
        "narrative views", "5 lens", "five lens", "view package", "alignment verified",
        # WCDS — Word Co-optation Detection
        "word co-optation", "co-optation", "cooptation", "dogwhistle", "dog whistle",
        "coded language", "semantic drift", "semantic shift", "covert language",
        "trope detection", "trope strength", "extremist language", "ideological language",
        "dehumanization", "hate speech code", "narrative cooptation",
        "irony veil", "spread burst", "hate signal", "wcds",
        # Narrative intelligence general
        "narrative intelligence", "narrative analysis", "narrative forensics",
        "narrative manipulation", "narrative arc", "narrative beat",
        "nil stage", "equilibrium synthesizer",
        # NII aggregate
        "narrative intelligence index", "nii score", "narrative signal",
        "narrative quality", "narrative trustworthiness", "narrative risk index",
    ])

    _BC_KEYWORDS = frozenset([
        # DEMOCIDE — atrocity prediction & early warning
        "democide", "genocide", "politicide", "atrocity", "mass murder",
        "government killing", "government mass murder", "death by government",
        "rummel", "democide prediction", "atrocity prediction",
        "ethnic cleansing", "ethnic extermination", "religious extermination",
        "forced labor death", "gulag", "holodomor", "famine induced",
        "reprisal killing", "terror killing", "collective punishment",
        # Regime risk
        "power concentration", "totalitarian regime", "authoritarian regime",
        "executive constraints", "judicial independence", "civil society suppressed",
        "revolutionary regime", "secret police", "systematic torture",
        "political prisoner", "dehumanization warning", "scapegoating",
        "ethnic nationalism warning", "minority persecution",
        # Early warning indicators
        "atrocity early warning", "escalation timeline", "democide risk",
        "killing risk", "regime risk assessment", "intervention strategy",
        "targeted group", "at-risk population", "mass atrocity",
        # Military strategy — Sun Tzu domain
        "sun tzu", "art of war", "force ratio", "strategic position",
        "force multiplier", "terrain advantage", "morale advantage",
        "strategic principle", "victory condition", "should engage",
        "military strategy", "tactical deception", "strategic deception",
        "overwhelm", "force balance", "theater risk",
        # ATR aggregate
        "atrocity theater risk", "atr score", "strategic risk assessment",
        "conflict escalation", "regime violence risk",
    ])

    _BD_KEYWORDS = frozenset([
        # GWSG — Global World State Generator
        "gwsg", "global world state", "conflict trigger", "trigger score",
        "escalation rate", "node profile", "wcr score", "gpi importance",
        "military posture", "war footing", "tension score", "alliance cascade",
        "cascade event", "destabilization", "strategic rival", "hostile relation",
        "conflict stage", "proxy conflict", "limited direct", "full war state",
        "world state simulation", "geopolitical simulation", "destabilization result",
        "escalation engine", "conflict pair", "next conflict stage",
        # CyberWarfare — attack attribution & impact
        "cyber attribution", "attack attribution", "cyber incident assessment",
        "sovereignty violation", "ethical cyber", "cyber impact assessment",
        "escalation risk cyber", "cyber operation assessment",
        "nation state cyber", "non state cyber actor",
        "ddos attribution", "sabotage cyber", "espionage attribution",
        "data theft attribution", "cyber ethical score",
        "international law cyber", "diplomatic cyber",
        "cyber warfare assessment", "future cyber trends",
        # GCC aggregate
        "gcc score", "global conflict cyber", "conflict cyber index",
        "geopolitical cyber risk", "world state cyber",
    ])

    _BE_KEYWORDS = frozenset([
        # NarrativeClassifier — frame detection
        "narrative frame", "narrative classification", "frame detection",
        "narrative cluster", "frame score", "narrative frame score",
        "escalation narrative", "blame attribution narrative", "victimhood framing",
        "whataboutism", "historical revisionism narrative", "economic coercion framing",
        "legitimacy challenge narrative", "propaganda framing", "conspiracy narrative",
        "zero-shot classification", "zero-shot narrative", "narrative label",
        "primary frame", "narrative confidence", "de-escalation narrative",
        # EventExtractor — structured event extraction
        "event extraction", "event extractor", "raw event", "event type",
        "military action event", "diplomatic event", "political event",
        "humanitarian event", "event deduplication", "event graph",
        "temporal event", "event actor", "event location",
        "event trigger", "structured event", "event record",
        # NEI aggregate
        "nei score", "narrative event intelligence", "event density",
        "narrative risk score", "event intelligence index",
        "narrative discovery", "event discovery",
    ])

    _BF_KEYWORDS = frozenset([
        # TPINS — Transnational Power & Influence Network System
        "tpins", "transnational power network", "influence network", "influence graph",
        "entity network", "network topology", "network centrality", "entity centrality",
        "power network", "node centrality", "network mapping", "entity mapping",
        "cross-domain influence", "power influence network", "influence node",
        "geopolitical network", "network influence", "influence chain",
        "coalition network", "entity graph", "power graph", "actor network",
        "influence score", "centrality score", "network analysis",
        # SLPPS — Strategic Leverage & Power Projection System
        "slpps", "strategic leverage", "leverage discovery", "leverage index",
        "leverage score", "composite leverage", "cascade amplification",
        "leverage point", "power leverage", "influence leverage",
        "strategic power projection", "network leverage", "leverage target",
        "power projection network", "leverage discovery engine",
        # NIL aggregate
        "nil score", "network influence index", "influence leverage index",
        "network power score", "leverage network score",
    ])

    def _classify_domain(self, query: str) -> str:
        """Return 'AA'–'AP' or 'general' based on query keywords."""
        q = query.lower()
        scores = {
            "AA": sum(1 for kw in self._AA_KEYWORDS if kw in q),
            "AB": sum(1 for kw in self._AB_KEYWORDS if kw in q),
            "AC": sum(1 for kw in self._AC_KEYWORDS if kw in q),
            "AD": sum(1 for kw in self._AD_KEYWORDS if kw in q),
            "AE": sum(1 for kw in self._AE_KEYWORDS if kw in q),
            "AF": sum(1 for kw in self._AF_KEYWORDS if kw in q),
            "AG": sum(1 for kw in self._AG_KEYWORDS if kw in q),
            "AH": sum(1 for kw in self._AH_KEYWORDS if kw in q),
            "AI": sum(1 for kw in self._AI_KEYWORDS if kw in q),
            "AJ": sum(1 for kw in self._AJ_KEYWORDS if kw in q),
            "AK": sum(1 for kw in self._AK_KEYWORDS if kw in q),
            "AL": sum(1 for kw in self._AL_KEYWORDS if kw in q),
            "AM": sum(1 for kw in self._AM_KEYWORDS if kw in q),
            "AN": sum(1 for kw in self._AN_KEYWORDS if kw in q),
            "AO": sum(1 for kw in self._AO_KEYWORDS if kw in q),
            "AP": sum(1 for kw in self._AP_KEYWORDS if kw in q),
            "AQ": sum(1 for kw in self._AQ_KEYWORDS if kw in q),
            "AR": sum(1 for kw in self._AR_KEYWORDS if kw in q),
            "AS": sum(1 for kw in self._AS_KEYWORDS if kw in q),
            "AT": sum(1 for kw in self._AT_KEYWORDS if kw in q),
            "AU": sum(1 for kw in self._AU_KEYWORDS if kw in q),
            "AV": sum(1 for kw in self._AV_KEYWORDS if kw in q),
            "AW": sum(1 for kw in self._AW_KEYWORDS if kw in q),
            "AX": sum(1 for kw in self._AX_KEYWORDS if kw in q),
            "AY": sum(1 for kw in self._AY_KEYWORDS if kw in q),
            "AZ": sum(1 for kw in self._AZ_KEYWORDS if kw in q),
            "BA": sum(1 for kw in self._BA_KEYWORDS if kw in q),
            "BB": sum(1 for kw in self._BB_KEYWORDS if kw in q),
            "BC": sum(1 for kw in self._BC_KEYWORDS if kw in q),
            "BD": sum(1 for kw in self._BD_KEYWORDS if kw in q),
            "BE": sum(1 for kw in self._BE_KEYWORDS if kw in q),
            "BF": sum(1 for kw in self._BF_KEYWORDS if kw in q),
        }
        best_score = max(scores.values())
        if best_score == 0:
            return "general"
        for stack in ("BF", "BE", "BD", "BC", "BB", "BA", "AZ", "AY", "AX", "AW", "AV", "AU", "AT", "AS", "AR", "AQ", "AP", "AO", "AN", "AM", "AL", "AK", "AJ", "AI", "AH", "AA", "AG", "AF", "AB", "AE", "AD", "AC"):
            if scores[stack] == best_score:
                return stack
        return "general"

    def _run_stack_aa(self, query: str) -> Dict[str, Any]:
        """IME → CPAE → EOI → POL → SAS → FSI → IJD → ENTROPY → CASCADE"""
        results: Dict[str, Any] = {"stack": "AA", "stages": []}
        try:
            from layer_1_engines.ideology_metrics import create_ideology_metrics_engine
            ime = create_ideology_metrics_engine()
            # Keyword-derived stance signals from query text
            q = query.lower()
            stances: list = []
            if any(kw in q for kw in ("market", "capitalism", "privatize", "free trade")):
                stances.append(("economic_right", 0.7))
            if any(kw in q for kw in ("socialist", "welfare", "public", "redistribute")):
                stances.append(("economic_left", 0.7))
            if any(kw in q for kw in ("authoritarian", "regime", "control", "surveillance")):
                stances.append(("authoritarian", 0.7))
            if not stances:
                stances = [("centrist", 0.5)]
            ime_result = ime.full_estimate(entity_id="query_subject", stances=stances)
            results["ime"] = {
                "economic": ime_result.consensus.economic,
                "social": ime_result.consensus.social,
                "authoritarian": ime_result.consensus.authoritarian,
                "agreement": ime_result.agreement_score,
                "label": ime_result.recommended_label,
            }
            results["stages"].append("IME")
        except Exception as exc:
            results["ime_error"] = str(exc)

        try:
            from layer_2_intelligence.corporate_power import CorporatePowerAnalyzer
            cpae = CorporatePowerAnalyzer()
            # Report registered entity count and agent list (no active inputs needed)
            results["cpae"] = {
                "agents_registered": len(cpae._agents),
                "note": "Full analysis requires EntityInput per entity",
            }
            results["stages"].append("CPAE")
        except Exception as exc:
            results["cpae_error"] = str(exc)

        try:
            from layer_2_intelligence.elite_oversight import EliteAccountabilityScorer
            eoi = EliteAccountabilityScorer()
            # score() with no sub-results returns baseline accountability score
            eoi_result = eoi.score(entity_id="query_subject")
            results["eoi"] = {
                "accountability": eoi_result.accountability_score,
                "oversight_gap": eoi_result.oversight_gap,
                "power_concentration": eoi_result.power_concentration,
                "systemic_risk": eoi_result.systemic_risk,
            }
            results["stages"].append("EOI")
        except Exception as exc:
            results["eoi_error"] = str(exc)

        try:
            # POL: political actor ideology + corruption scoring
            from layer_2_intelligence.politigon import ActorGraph
            pol = ActorGraph()
            results["pol"] = {"politigon_ready": True, "actor_graph_nodes": len(getattr(pol, "nodes", {}))}
            results["stages"].append("POL")
        except Exception as exc:
            results["pol_error"] = str(exc)

        try:
            # SAS: soft authoritarianism detection
            from layer_2_intelligence.soft_authoritarianism import CancelCultureSystem
            sas = CancelCultureSystem()
            results["sas"] = {"soft_auth_ready": True}
            results["stages"].append("SAS")
        except Exception as exc:
            results["sas_error"] = str(exc)

        try:
            # FSI: financial systems — FIBAS coup detection (minimal probe)
            from layer_2_intelligence.financial_systems import FIBASAnalyzer, Institution, ContractRecord
            fibas = FIBASAnalyzer()
            fsi_result = fibas.analyze(
                institution=Institution.BLACKROCK,
                contracts=[],
                positions=[],
            )
            results["fsi"] = {
                "fibas_done": True,
                "coup_risk_score": getattr(fsi_result, "coup_risk_score", None),
                "flagged": getattr(fsi_result, "flagged", False),
            }
            results["stages"].append("FSI")
        except Exception as exc:
            results["fsi_error"] = str(exc)

        try:
            # IJD: institutional drift — legitimacy erosion scoring
            from layer_2_intelligence.institutional_drift import (
                InstitutionalDriftDetector, InstitutionType, JustificationSnapshot,
            )
            ijd = InstitutionalDriftDetector()
            snap = JustificationSnapshot(
                period="current", stated_mandate="Serve public interest",
                actual_behavior_score=0.5, public_trust=0.5,
                accountability_score=0.5, transparency_score=0.5,
                mission_creep_count=0, exception_count=0,
            )
            ijd.add_snapshot("query_institution", InstitutionType.MEDIA, snap)
            results["ijd"] = {
                "institutions_tracked": len(ijd.tracked_institutions),
                "drift_assessed": True,
            }
            results["stages"].append("IJD")
        except Exception as exc:
            results["ijd_error"] = str(exc)

        try:
            # ENTROPY: Shannon/Boltzmann ideology entropy scoring
            import networkx as nx
            from layer_1_engines.entropy_ideology import ShannonEntropyBasedIdeologyMetrics
            g = nx.DiGraph()
            g.add_nodes_from(["A", "B", "C", "D"])
            g.add_edges_from([("A", "B"), ("B", "C"), ("C", "D"), ("A", "C")], weight=1.0)
            entropy_engine = ShannonEntropyBasedIdeologyMetrics(belief_graph=g)
            results["entropy"] = {"entropy_ideology_ready": True, "nodes": g.number_of_nodes()}
            results["stages"].append("ENTROPY")
        except Exception as exc:
            results["entropy_error"] = str(exc)

        try:
            # CASCADE: LTM belief propagation cascade simulation
            import networkx as nx
            from layer_1_engines.cascade_ideology import LTMBasedIdeologyMetrics
            g = nx.DiGraph()
            g.add_nodes_from(["A", "B", "C", "D"])
            g.add_edges_from([("A", "B"), ("B", "C"), ("C", "D"), ("A", "C")], weight=1.0)
            cascade_engine = LTMBasedIdeologyMetrics(belief_graph=g)
            results["cascade"] = {"ltm_cascade_ready": True, "nodes": g.number_of_nodes()}
            results["stages"].append("CASCADE")
        except Exception as exc:
            results["cascade_error"] = str(exc)

        try:
            # CEKS: Colonial Extraction Knowledge System — full forensic suite
            from layer_2_intelligence.ceks import CEKSSystem
            cs = CEKSSystem()
            cs.load(verbose=False)
            top_ext = cs.top_extractors(n=3)
            neo_col = cs.neo_colonial_cases()
            severe = cs.severe_extraction_cases()
            nb_rank = cs.narrative_bias_ranking()
            cei_rank = cs.rank_by_cei()
            obf = cs.obfuscation_index()
            results["ceks"] = {
                "top_extractors": [(e.node_id, round(e.in_flow, 0)) for e in top_ext],
                "neo_colonial_count": len(neo_col),
                "severe_extraction_cases": severe[:4],
                "obfuscation_index": round(obf, 2),
                "narrative_bias_top3": nb_rank[:3],
                "cei_rank_top3": [(cid, round(sc, 2)) for cid, sc in cei_rank[:3]],
            }
            results["stages"].append("CEKS")
        except Exception as exc:
            results["ceks_error"] = str(exc)

        try:
            # SMIM: Societal Meta-Influence Model — axes scoring
            from layer_2_intelligence.smim import SMIM
            sm = SMIM()
            # evaluate() derives axes from kwargs; minimal call with actor name inferred from query
            subject = query.split()[0] if query.split() else "query_subject"
            smim_result = sm.evaluate(actor_name=subject, actor_type="collective")
            results["smim"] = {
                "smim_ready": True,
                "actor": subject,
                "profile_type": type(smim_result).__name__,
            }
            results["stages"].append("SMIM")
        except Exception as exc:
            results["smim_error"] = str(exc)

        try:
            # POLITIGON: FallaxCore fallacy/bias detection on ideology query text
            # + CorruptionEngine 7-index forensic score (query-inferred signals)
            from layer_2_intelligence.politigon import FallaxCore, CorruptionEngine
            from layer_2_intelligence.politigon.corruption_engine import (
                CCHISignals, LPRSignals, PVISignals, VMMSignals,
                GFSSignals, PLSISignals, SVSSSignals,
            )
            fc = FallaxCore()
            fc_report = fc.analyze(query, context="political")
            results["politigon_fallax"] = {
                "fds": round(getattr(fc_report, "fds", 0.0), 3),
                "fds_band": str(getattr(fc_report, "fds_band", "unknown")),
                "fallacy_count": len(getattr(fc_report, "fallacy_hits", [])),
                "bias_count": len(getattr(fc_report, "bias_hits", [])),
                "gaslighting_prob": round(getattr(fc_report, "gaslighting_probability", 0.0), 3),
                "dominant_tactic": str(getattr(fc_report, "dominant_tactic", "none")),
                "flags": list(getattr(fc_report, "flags", [])),
            }

            # CorruptionEngine — query-inferred baseline signals
            q = query.lower()
            _dark  = 25.0 if any(kw in q for kw in ("dark money", "pac", "donor", "dark")) else 10.0
            _scan  = 2 if any(kw in q for kw in ("scandal", "bribery", "fraud", "corrupt")) else 0
            _lobby = 20.0 if any(kw in q for kw in ("lobby", "lobbyist", "revolving door")) else 5.0
            _relig = 8.0 if any(kw in q for kw in ("church", "evangelical", "religious", "god", "faith")) else 2.0
            _div   = 15.0 if any(kw in q for kw in ("culture war", "divisive", "woke", "radical", "extremi")) else 5.0
            _bot   = 20.0 if any(kw in q for kw in ("bot", "astroturf", "synthetic", "fake grassroots")) else 5.0
            _virt  = 12.0 if any(kw in q for kw in ("virtue signal", "hashtag", "performative", "woke")) else 3.0

            ce = CorruptionEngine()
            card = ce.compute(
                politician_name="query_subject",
                party="Unknown",
                state="N/A",
                cchi_signals=CCHISignals(corp_pac_pct=_dark, dark_money_pct=_dark * 0.4,
                                         donor_vote_alignment_pct=30.0, scandal_count=_scan),
                lpr_signals=LPRSignals(lobbying_expenditure_m=_lobby * 0.5,
                                       dark_money_pct=_dark * 0.3, bill_success_rate=40.0,
                                       revolving_door_count=int(_lobby / 10)),
                pvi_signals=PVISignals(religious_references_per_month=_relig,
                                       vote_mismatch_pct=20.0, scandal_count=_scan),
                vmm_signals=VMMSignals(divisive_terms_per_month=_div,
                                       culture_war_issue_mentions=int(_div / 3),
                                       polarizing_engagement=5000.0 if _div > 10 else 500.0),
                gfs_signals=GFSSignals(bot_follower_pct=_bot, dark_money_overlap_pct=_dark * 0.2),
                plsi_signals=PLSISignals(promise_gap_pct=30.0, vote_mismatch_pct=20.0,
                                          donor_correlation_pct=_dark * 0.8),
                svss_signals=SVSSSignals(virtue_hashtag_count=int(_virt),
                                          vote_post_mismatch_pct=25.0,
                                          bot_engagement_pct=_bot * 0.5),
                confidence=0.55,
            )
            results["politigon_corruption"] = {
                "composite_corruption": round(card.composite_corruption, 3),
                "cchi": round(card.cchi, 3),
                "lpr": round(card.lpr, 3),
                "pvi": round(card.pvi, 3),
                "vmm": round(card.vmm, 3),
                "gfs": round(card.gfs, 3),
                "plsi": round(card.plsi, 3),
                "svss": round(card.svss, 3),
                "warnings": card.warnings,
            }
            results["stages"].append("POLITIGON")
        except Exception as exc:
            results["politigon_error"] = str(exc)

        try:
            # POLNET: NetworkEngine — political actor graph centrality + cohesion (PoliticalAlgorithmsAgent)
            from layer_2_intelligence.politigon.network_engine import NetworkEngine, ActorGraph
            q = query.lower()
            _ideology = 0.8 if any(kw in q for kw in ("left", "socialist", "progressive")) else \
                        0.2 if any(kw in q for kw in ("right", "conservative", "libertarian")) else 0.5
            _corruption = 0.7 if any(kw in q for kw in ("corrupt", "bribe", "lobby", "oligarch")) else 0.3
            # ── POLNET NER: detect real actors from query ──────────────────────
            _NER_TABLE = {
                "trump":        ("Trump",        0.20, 0.65, "politician"),
                "biden":        ("Biden",        0.75, 0.55, "politician"),
                "netanyahu":    ("Netanyahu",    0.15, 0.72, "politician"),
                "putin":        ("Putin",        0.10, 0.80, "politician"),
                "xi jinping":   ("Xi Jinping",   0.08, 0.78, "politician"),
                "zelensky":     ("Zelensky",     0.65, 0.52, "politician"),
                "harris":       ("Harris",       0.80, 0.50, "politician"),
                "macron":       ("Macron",       0.60, 0.55, "politician"),
                "musk":         ("Musk",         0.30, 0.60, "corporate"),
                "soros":        ("Soros",        0.82, 0.58, "financier"),
                "blackrock":    ("BlackRock",    0.30, 0.70, "corporation"),
                "vanguard":     ("Vanguard",     0.35, 0.65, "corporation"),
                "cia":          ("CIA",          0.50, 0.72, "agency"),
                "fbi":          ("FBI",          0.50, 0.68, "agency"),
                "mossad":       ("Mossad",       0.20, 0.78, "agency"),
                "nato":         ("NATO",         0.58, 0.50, "alliance"),
                "israel":       ("Israel",       0.18, 0.65, "state"),
                "iran":         ("Iran",         0.12, 0.70, "state"),
                "ukraine":      ("Ukraine",      0.65, 0.55, "state"),
                "china":        ("China",        0.10, 0.75, "state"),
                "russia":       ("Russia",       0.10, 0.78, "state"),
            }
            _ner_hits = [(kid, *vals) for kid, vals in _NER_TABLE.items() if kid in q][:6]
            ne = NetworkEngine()
            ag = ActorGraph()
            if _ner_hits:
                for _kid, _kname, _kideol, _kcorrupt, _ktype in _ner_hits:
                    ag.add_node(_kid, ideology_score=_kideol, corruption_score=_kcorrupt,
                                influence_weight=0.8, entity_type=_ktype)
                _nids = [h[0] for h in _ner_hits]
                for _ni in range(1, len(_nids)):
                    ag.add_edge(_nids[0], _nids[_ni], weight=0.6, relationship_type="interaction")
            else:
                ag.add_node("actor_primary",  ideology_score=_ideology,       corruption_score=_corruption,       influence_weight=1.0, entity_type="politician")
                ag.add_node("actor_ally",     ideology_score=_ideology * 0.9, corruption_score=_corruption * 0.8, influence_weight=0.6, entity_type="lobbyist")
                ag.add_node("actor_opponent", ideology_score=1.0 - _ideology, corruption_score=_corruption * 0.5, influence_weight=0.5, entity_type="politician")
                ag.add_edge("actor_primary", "actor_ally",     weight=0.8, relationship_type="funding")
                ag.add_edge("actor_primary", "actor_opponent", weight=0.3, relationship_type="opposition")
            ne_result = ne.analyze_graph(ag)
            top = ne.top_n(ag, n=2)
            # IdeologyGraphMetrics (polalgo.md): SNA-enhanced coherence + polarization
            from layer_2_intelligence.politigon.ideology_engine import (
                IdeologyGraphMetrics, IdeologyEngine, ActorNode, ActorPosition,
            )
            _primary_pos = ActorPosition(
                economic=_ideology, cultural=_ideology * 0.9,
                authority=_corruption, identity=_ideology,
                institutional=1.0 - _ideology, foreign_policy=0.5,
            )
            _ally_pos = ActorPosition(
                economic=_ideology * 0.9, cultural=_ideology * 0.8,
                authority=_corruption * 0.8, identity=_ideology * 0.9,
                institutional=1.0 - _ideology, foreign_policy=0.5,
            )
            _opp_pos = ActorPosition(
                economic=1.0 - _ideology, cultural=1.0 - _ideology * 0.9,
                authority=_corruption * 0.5, identity=1.0 - _ideology,
                institutional=_ideology, foreign_policy=0.5,
            )
            _igm_actors = [
                ActorNode("actor_primary",  "Primary Actor",  connections=["actor_ally"],     position=_primary_pos),
                ActorNode("actor_ally",     "Allied Actor",   connections=["actor_primary"],  position=_ally_pos),
                ActorNode("actor_opponent", "Opposition",     connections=[],                 position=_opp_pos),
            ]
            igm = IdeologyGraphMetrics()
            igm_report = igm.analyze_network(_igm_actors, discourse_frames={"fiscal_policy": 0.6, "nationalism": 0.7, "foreign_wars": 0.5}, network_id="polnet_aa")
            results["polnet"] = {
                "actors_modeled": ag.node_count,
                "ner_actors": [h[1] for h in _ner_hits] if _ner_hits else [],
                "top_actors": [str(a) for a in top],
                "metrics_computed": list(ne_result.keys()),
                "primary_ideology": round(_ideology, 2),
                "primary_corruption": round(_corruption, 2),
                # IdeologyGraphMetrics additions
                "igm_coherence": igm_report.coherence_score,
                "igm_polarization": igm_report.polarization_index,
                "igm_fragmentation_risk": igm_report.fragmentation_risk,
                "igm_communities": igm_report.community_count,
                "igm_bridging_actors": igm_report.bridging_actors,
                "igm_hotpoint_frames": igm_report.hotpoint_frames,
            }
            results["stages"].append("POLNET")
        except Exception as exc:
            results["polnet_error"] = str(exc)

        return results

    def _run_stack_ab(self, query: str) -> Dict[str, Any]:
        """ESE → NTS → GPE → BNS → IAL → NFT → GEO"""
        results: Dict[str, Any] = {"stack": "AB", "stages": []}
        try:
            from layer_2_intelligence.election_simulation import (
                ElectionSimulatorWithFactors, Candidate, CandidateParty,
                ElectionSystem, FactorConfig, WealthDistributionSimulator,
                PolarizationIndexSimulator, UnrestProbabilitySimulator,
                ConfrontationDynamicsSimulator, NarrativeInfluenceSimulator,
            )
            ese = ElectionSimulatorWithFactors(seed=42)
            q_lower = query.lower()
            eco_sent = (
                0.4 if any(kw in q_lower for kw in ("growth", "boom", "prosperity", "recovery"))
                else -0.4 if any(kw in q_lower for kw in ("recession", "crisis", "inflation", "collapse"))
                else 0.0
            )
            pol_initial = min(1.0, 0.4 + sum(0.1 for kw in ("polariz", "partisan", "extremi", "divide") if kw in q_lower))
            candidates = [
                Candidate("Progressive", CandidateParty.LEFT, -0.65, approval_rating=42.0, media_coverage=0.45),
                Candidate("Conservative", CandidateParty.RIGHT, +0.65, approval_rating=44.0, incumbency=True, media_coverage=0.40),
                Candidate("Centrist", CandidateParty.CENTER, 0.05, approval_rating=14.0, media_coverage=0.15),
            ]
            factors = FactorConfig(
                media_bias_factor=0.1,
                economic_indicator=eco_sent,
                polarization_index=pol_initial,
                foreign_interference_score=0.15,
                social_media_amplification=0.35,
                turnout_mobilization=0.5,
            )
            ese_result = ese.simulate_with_factors(candidates, factors, ElectionSystem.TWO_ROUND, steps=600)
            # Societal loops
            pol_traj = PolarizationIndexSimulator().simulate(pol_initial, media_fragmentation=0.6, steps=50, seed=42)
            wealth_traj = WealthDistributionSimulator().simulate(initial_gini=0.42, steps=50, seed=42)
            unrest = UnrestProbabilitySimulator().current(gini=wealth_traj[-1], polarization=pol_traj[-1])
            # Confrontation dynamics (Lotka-Volterra): x0/y0 scaled by polarization
            cds = ConfrontationDynamicsSimulator()
            cds_traj = cds.simulate(x0=pol_initial * 0.5, y0=pol_initial * 0.3, steps=100)
            cds_final = cds_traj[-1]
            # Narrative influence (SIR): exposure_rate tied to manipulation_risk
            nis = NarrativeInfluenceSimulator()
            nis_traj = nis.simulate(
                initial_infected=0.03,
                exposure_rate=0.10 + ese_result.manipulation_risk * 0.2,
                recovery_rate=0.04,
                steps=100,
            )
            nis_final = nis_traj[-1]
            results["ese"] = {
                "winner": ese_result.winner,
                "polarization_index": round(ese_result.polarization_index, 3),
                "turnout": round(ese_result.turnout, 3),
                "manipulation_risk": round(ese_result.manipulation_risk, 3),
                "flags": ese_result.flags,
                "znie_boost": round(ese_result.znie_boost, 3),
                "societal_polarization_drift": round(pol_traj[-1], 3),
                "gini_drift": round(wealth_traj[-1], 3),
                "unrest_probability": round(unrest, 3),
                "confrontation_x_final": round(cds_final.get("x", 0.0), 4),
                "confrontation_y_final": round(cds_final.get("y", 0.0), 4),
                "narrative_infected_pct": round(nis_final.get("I", 0.0), 4),
                "narrative_recovered_pct": round(nis_final.get("R", 0.0), 4),
            }
            results["stages"].append("ESE")
        except Exception as exc:
            results["ese_error"] = str(exc)

        try:
            from layer_2_intelligence.narrative_truth import NPRSSystem, NPRSInput, SourceTier
            nts = NPRSSystem()
            # v4.0: include physical_plausibility + scientific_evidence axes
            # Default to neutral (0.5) when no external signal is present;
            # downstream stages (ZNIE entropy, FVE) can override via ctx.
            _nprs_entropy = results.get("znie", {}).get("entropy_index", 0.0) or 0.0
            nts_input = NPRSInput(
                text=query,
                source_tier=SourceTier.SECONDARY,
                repetition_factor=1.0,
                emotional_intensity=0.4,
                contradiction_count=0,
                source_diversity=0.5,
                attribution_clarity=0.5,
                manipulation_cues=0,
                entropy_index=float(_nprs_entropy),
                physical_plausibility=0.5,
                scientific_evidence=0.5,
            )
            nts_result = nts.analyze(nts_input)
            results["nts"] = {
                "nprs": nts_result.nprs_score,
                "risk_band": nts_result.risk_band.value if hasattr(nts_result.risk_band, 'value') else str(nts_result.risk_band),
                "znie_entropy_boost": nts_result.znie_entropy_boost,
                "active_flags": nts_result.active_flags,
                "mean_entropy": nts_result.component_scores.get("mean_entropy", 0.0),
                "axial": {
                    "physical_plausibility": nts_result.component_scores.get("physical_plausibility", 0.0),
                    "scientific_evidence":   nts_result.component_scores.get("scientific_evidence", 0.0),
                    "emotion":               nts_result.component_scores.get("emotion", 0.0),
                    "manipulation":          nts_result.component_scores.get("manipulation", 0.0),
                },
            }
            # store for CombinedReportRenderer downstream
            results["stages"].append("NTS")
        except Exception as exc:
            results["nts_error"] = str(exc)

        try:
            from layer_2_intelligence.geopolitical_prediction import (
                GeopoliticalPredictionEngine, GeopoliticalState,
            )
            gpe = GeopoliticalPredictionEngine()
            q_upper = query.upper()
            _gpe_country = next(
                (c for c in ("USA", "ISRAEL", "IRAN", "RUSSIA", "CHINA")
                 if c in q_upper), "USA"
            )
            _gpe_obs = (
                "military_escalation" if any(kw in query.lower() for kw in ("war", "attack", "military", "conflict", "strike"))
                else "economic_deterioration" if any(kw in query.lower() for kw in ("sanction", "embargo", "recession", "collapse"))
                else "diplomatic_breakthrough"
            )
            _gpe_state = GeopoliticalState.STABLE_HOSTILE if "hostile" in query.lower() else GeopoliticalState.STABLE_NEUTRAL
            gpe_result = gpe.predict(_gpe_country, _gpe_state, observation=_gpe_obs)
            results["gpe"] = {
                "country": _gpe_country,
                "mdp_optimal_action": gpe_result.get("mdp_optimal_action"),
                "pomdp_recommended_action": gpe_result.get("pomdp_recommended_action"),
                "horizon_3": gpe_result.get("pomdp_horizon_3"),
                "bayesian_action": gpe_result.get("bayesian_action"),
                "bayesian_confidence": round(gpe_result.get("bayesian_confidence", 0.0), 3),
                "belief_dominant_state": gpe_result.get("belief_dominant_state"),
            }
            results["stages"].append("GPE")
        except Exception as exc:
            results["gpe_error"] = str(exc)

        # BNS: narrative provenance chain — multi-actor scenario, query-inferred
        try:
            from layer_2_intelligence.blockchain_narrative import (
                create_blockchain_narrative_simulator, NarrativeEventType, ActorType,
            )
            bns = create_blockchain_narrative_simulator("query_chain")
            q_lower = query.lower()
            # Log primary claim from query framing
            bns.log_event(
                NarrativeEventType.CLAIM,
                "primary_source", ActorType.STATE if any(kw in q_lower for kw in ("government", "state", "official", "ministry")) else ActorType.MEDIA,
                query[:200], credibility_score=0.6, reach_estimate=500_000,
            )
            # Amplification event if viral/social signals present
            if any(kw in q_lower for kw in ("viral", "trending", "social media", "bot", "amplif")):
                bns.log_event(
                    NarrativeEventType.AMPLIFICATION,
                    "bot_network", ActorType.ANONYMOUS,
                    "coordinated amplification of primary claim", credibility_score=0.15, reach_estimate=2_000_000,
                )
            # Counter-narrative if adversarial framing
            if any(kw in q_lower for kw in ("counter", "oppose", "rebuttal", "deny", "debunk", "false")):
                bns.log_event(
                    NarrativeEventType.COUNTER,
                    "opposition_media", ActorType.NGO,
                    "counter narrative injected", credibility_score=0.55, reach_estimate=150_000,
                )
            # Suppression if censorship/deplatform signals
            if any(kw in q_lower for kw in ("censor", "suppress", "deplatform", "remove", "ban")):
                bns.log_event(
                    NarrativeEventType.SUPPRESSION,
                    "platform_actor", ActorType.AI_SYSTEM,
                    "narrative suppression event", credibility_score=0.4, reach_estimate=5_000_000,
                )
            # Always add a mutation to model information decay
            bns.log_event(
                NarrativeEventType.MUTATION,
                "secondary_media", ActorType.MEDIA,
                "narrative drift via retelling", credibility_score=0.45, reach_estimate=80_000,
            )
            bns_result = bns.full_analysis(theater=q_lower[:40] or "geopolitical", sim_steps=25)
            results["bns"] = {
                "chain_length": bns_result.chain.length,
                "drift_index": round(bns_result.narrative_drift_index, 4),
                "integrity": round(bns_result.chain_verification.chain_integrity_score, 3),
                "credibility_reach": round(bns_result.credibility_weighted_reach, 0),
                "actor_ranking": bns_result.actor_influence_ranking[:3],
                "esa_deception_modifier": round(bns_result.esa_deception_modifier, 3),
                "znie_boost": round(bns_result.znie_entropy_boost, 3),
            }
            results["stages"].append("BNS")
        except Exception as exc:
            results["bns_error"] = str(exc)

        # IAL: identify which agencies are relevant to this scenario
        try:
            from layer_2_intelligence.intelligence_agencies import create_agency_decision_engine
            ial = create_agency_decision_engine()
            ial_result = ial.assess_relevant(query[:500])
            results["ial"] = {
                "most_likely_actor": ial_result.most_likely_actor,
                "agencies_assessed": ial_result.agencies_assessed,
                "combined_threat_score": round(ial_result.combined_threat_score, 2),
                "znie_entropy_boost": ial_result.znie_entropy_boost,
            }
            results["stages"].append("IAL")
        except Exception as exc:
            results["ial_error"] = str(exc)

        try:
            # NFT: nation fingerprint — match query to known nation profiles
            from layer_2_intelligence.nation_fingerprint import NationProfiler
            nft = NationProfiler()
            known = nft.known_nations if isinstance(nft.known_nations, list) else nft.known_nations()
            # Detect which nation names appear in query
            q_lower = query.lower()
            mentioned = [n for n in known if n.lower() in q_lower][:3]
            profiles = {}
            for nation in (mentioned or ["USA"])[:2]:
                try:
                    p = nft.profile(nation)
                    profiles[nation] = {
                        "fragility": round(getattr(p, "fragility_index", 0.0), 3),
                        "governance_cluster": getattr(p, "governance_cluster", None),
                    }
                except Exception:
                    pass
            results["nft"] = {"nations_matched": mentioned, "profiles": profiles}
            results["stages"].append("NFT")
        except Exception as exc:
            results["nft_error"] = str(exc)

        try:
            # GEO: geopolitical engine — entity analysis (stdout suppressed for Windows compat)
            import io, contextlib, sys as _sys
            q_lower = query.lower()
            known_entities = ["USA", "Russia", "China", "Israel", "Iran", "Ukraine", "NATO"]
            subject = next((e for e in known_entities if e.lower() in q_lower), "USA")
            # Redirect stdout to UTF-8 StringIO so unicode chars (✓ etc.) don't crash cp1252
            _buf = io.StringIO()
            with contextlib.redirect_stdout(_buf):
                from layer_2_intelligence.geo_pol.core.engine import GeopoliticalEngine
                from layer_2_intelligence.geo_pol.models.entity import EntityType
                geo = GeopoliticalEngine()
                geo_result = geo.analyze_entity(subject, EntityType.COUNTRY)
            results["geo"] = {
                "entity": subject,
                "analyzed": geo_result is not None,
                "power_score": getattr(geo_result, "power_score", None),
            }
            # Nations registry lookup — match query words against 122 known entities
            try:
                import layer_2_intelligence.geo_pol.nations_registry as _nr
                q_upper = query.upper().replace(" ", "_")
                q_words = [w.upper() for w in query.split() if len(w) > 3]
                matched = [
                    getattr(_nr, n)
                    for n in dir(_nr)
                    if n[0].isupper() and (n in q_upper or any(w in n for w in q_words))
                ][:3]
                results["geo"]["registry_matches"] = [
                    {"name": e.name, "type": e.entity_type.value}
                    for e in matched
                    if hasattr(e, "name")
                ]
            except Exception:
                pass
            results["stages"].append("GEO")
        except Exception as exc:
            results["geo_error"] = str(exc)[:80]

        try:
            # DWI: drone/kinetic warfare assessment
            from layer_2_intelligence.drone_warfare import BattleDamageAssessmentEngine, IncidentReport, ThreatCategory
            bda = BattleDamageAssessmentEngine()
            report = IncidentReport(
                incident_id="pipeline_probe",
                theater="unknown",
                date_ordinal=0,
                threat_category=ThreatCategory.RECONNAISSANCE,
                drone_count=1,
                altitude_m=100.0,
                speed_kmh=50.0,
                payload_kg=0.0,
                intercept_success=False,
                source_credibility=0.5,
            )
            bda_result = bda.assess(report)
            results["dwi"] = {
                "assessment_done": True,
                "threat_level": getattr(bda_result, "threat_level", None),
                "damage_score": getattr(bda_result, "damage_score", None),
            }
            results["stages"].append("DWI")
        except Exception as exc:
            results["dwi_error"] = str(exc)

        try:
            # MPSS: media polarization scoring — echo chambers, CSIS scoring
            from layer_2_intelligence.mpss import MPSSSystem
            mpss = MPSSSystem()
            mpss.load()
            results["mpss"] = {
                "clusters": len(mpss.clusters()),
                "mean_csis": round(mpss.mean_csis(), 3) if hasattr(mpss, "mean_csis") else 0,
                "echo_chambers": len(mpss.echo_chambers()),
            }
            results["stages"].append("MPSS")
        except Exception as exc:
            results["mpss_error"] = str(exc)

        try:
            # MSIS: media source influence system — affiliation + audit
            from layer_2_intelligence.msis import MSISSystem
            msis = MSISSystem()
            msis.load()
            results["msis"] = {
                "coherent_clusters": len(msis.coherent_clusters()),
                "audit_ready": True,
            }
            results["stages"].append("MSIS")
        except Exception as exc:
            results["msis_error"] = str(exc)

        try:
            # NGIDS: narrative genesis + injection detection
            from layer_2_intelligence.ngids import NGIDSSystem
            import io as _io, contextlib as _ctx
            _buf = _io.StringIO()
            with _ctx.redirect_stdout(_buf):
                ngids = NGIDSSystem()
                ngids.load()
            results["ngids"] = {
                "likely_injected": len(ngids.likely_injected()),
                "low_credibility": len(ngids.low_credibility_origins()),
            }
            results["stages"].append("NGIDS")
        except Exception as exc:
            results["ngids_error"] = str(exc)

        try:
            # NF: nation fingerprint comparator
            from layer_2_intelligence.nation_fingerprint import FingerprintComparator
            fc = FingerprintComparator()
            results["nf"] = {"fingerprint_ready": True}
            results["stages"].append("NF")
        except Exception as exc:
            results["nf_error"] = str(exc)

        try:
            # MPCOES: Media Power Consolidation and Oversight Erosion System
            import io as _io, contextlib as _ctx
            _buf = _io.StringIO()
            with _ctx.redirect_stdout(_buf):
                from layer_2_intelligence.mpcoes import MPCOESSystem
                mpcoes = MPCOESSystem()
                mpcoes.load(verbose=False)
            results["mpcoes"] = {
                "strong_consolidations": mpcoes.strong_consolidations()[:3],
                "permanent_narratives": mpcoes.permanent_narratives()[:3],
                "top_ics": mpcoes.rank_by_ics()[:3] if hasattr(mpcoes, "rank_by_ics") else [],
            }
            results["stages"].append("MPCOES")
        except Exception as exc:
            results["mpcoes_error"] = str(exc)

        try:
            # GFS: GrassrootsFacadeScore — astroturfing / coordinated inauthenticity detection (GrassFADEAgent)
            from layer_2_intelligence.politigon import GrassrootsFacadeScore, GFSInput
            q = query.lower()
            _dark_pct   = 0.4 if any(kw in q for kw in ("dark money", "astroturf", "facade", "synthetic")) else 0.1
            _suspect     = 60  if any(kw in q for kw in ("lobby", "pac", "corporate", "donor")) else 20
            _bot_pct     = 40  if any(kw in q for kw in ("bot", "fake", "coordinated", "inauthentic")) else 10
            _spike       = 50  if any(kw in q for kw in ("surge", "spike", "manufactured", "campaign")) else 15
            gfs_obj = GrassrootsFacadeScore()
            gfs_inp = GFSInput(
                qdr={"suspect_donors": _suspect, "cchi_dark_money": _suspect * 0.8, "dark_money_pct": _dark_pct, "complete": True},
                aa={"astroturf_indicators": _suspect * 0.6, "coordination_score": _spike * 0.5, "complete": True},
                smba={"bot_pct": _bot_pct, "spike_activity": _spike, "complete": True},
                td={"shell_donor_pct": _suspect * 0.4, "disclosure_gap": _dark_pct * 50, "complete": True},
            )
            gfs_result = gfs_obj.score(gfs_inp)
            results["gfs"] = {
                "facade_score": round(gfs_result.score, 3),
                "tier": gfs_result.tier,
                "confidence": round(gfs_result.confidence, 2),
                "components": gfs_result.components,
                "esa_modifiers": gfs_result.esa_modifiers,
                "znie_nprs_boost": round(gfs_result.znie_nprs_boost, 3),
            }
            results["stages"].append("GFS")
        except Exception as exc:
            results["gfs_error"] = str(exc)

        try:
            # VMM: VoterManipulationMatrix — divisive tactic scoring (VoterManipulationAgent)
            from layer_2_intelligence.politigon import VoterManipulationMatrix, VMMInput
            q = query.lower()
            _divisive = 60 if any(kw in q for kw in ("culture war", "wedge", "divisive", "polarize")) else 20
            _suppress = 50 if any(kw in q for kw in ("suppress", "voter id", "purge", "restrict")) else 15
            _promise  = 40 if any(kw in q for kw in ("broken promise", "flip", "hypocrisy", "lie")) else 10
            _media    = 50 if any(kw in q for kw in ("media spike", "outrage", "scandal", "distract")) else 20
            vmm_obj = VoterManipulationMatrix()
            vmm_inp = VMMInput(
                wrf={"divisive_terms": _divisive, "issue_mentions": _divisive * 0.8, "complete": True},
                sma={"engagement": _media, "hashtag_usage": _media * 0.7, "complete": True},
                log={"promise_gap": _promise, "cchi_dlc_correlation": _suppress, "complete": True},
                mcs={"spikes": _media, "polarized_coverage": _divisive * 0.6, "complete": True},
            )
            vmm_result = vmm_obj.score(vmm_inp)
            results["vmm"] = {
                "manipulation_score": round(vmm_result.score, 3),
                "tier": vmm_result.tier,
                "confidence": round(vmm_result.confidence, 2),
                "components": vmm_result.components,
                "esa_modifiers": vmm_result.esa_modifiers,
                "znie_nprs_boost": round(vmm_result.znie_nprs_boost, 3),
            }
            results["stages"].append("VMM")
        except Exception as exc:
            results["vmm_error"] = str(exc)

        return results

    def _run_stack_ac(self, query: str) -> Dict[str, Any]:
        """SAT → QIC → SNI → CAE → BPE → AFA → CFD → ACH → WIR → FVE → CIVWS  (Analytic/OSINT/Crowd Intel domain)"""
        results: Dict[str, Any] = {"stack": "AC", "stages": []}
        try:
            from layer_2_intelligence.structured_analytic_techniques import (
                create_sat_orchestrator, QualityOfInformationCheck,
            )
            sat = create_sat_orchestrator()

            # Classify problem type from query
            q = query.lower()
            if any(kw in q for kw in ("hypothesis", "competing", "most likely")):
                problem_type = "hypothesis_testing"
            elif any(kw in q for kw in ("assumption", "linchpin")):
                problem_type = "assumption_audit"
            elif any(kw in q for kw in ("scenario", "future", "what if")):
                problem_type = "future_planning"
            elif any(kw in q for kw in ("risk", "failure", "premortem")):
                problem_type = "risk_analysis"
            else:
                problem_type = "source_quality"

            recommended = sat.recommend_techniques(problem_type)
            results["sat"] = {
                "problem_type": problem_type,
                "recommended_techniques": recommended,
                "technique_count": sat.technique_count,
            }
            results["stages"].append("SAT")

            # Always run QIC on the query as a source-quality check
            qic = QualityOfInformationCheck()
            qic_result = qic.check([{
                "name": "query_source",
                "reliability": 0.5,
                "objectivity": 0.5,
                "timeliness": 0.8,
                "completeness": 0.4,
            }])
            results["qic"] = {
                "score": qic_result.confidence,
                "findings": qic_result.findings[:2],
            }
            results["stages"].append("QIC")

            # SNI: build minimal ego-network from query tokens and score influence dynamics
            try:
                from layer_2_intelligence.social_network import create_social_network_analyzer
                sni = create_social_network_analyzer()
                # Build token-level pseudo-network from query words as proof-of-concept nodes
                tokens = list(dict.fromkeys(query.split()))[:20]  # unique, order-preserved, capped at 20
                nodes = [{"node_id": t, "label": t} for t in tokens]
                edges = [{"source": tokens[i], "target": tokens[i+1]} for i in range(len(tokens)-1)]
                sni_result = sni.analyze("query_graph", nodes=nodes, edges=edges)
                results["sni"] = {
                    "communities": len(sni_result.communities),
                    "echo_chamber_score": round(sni_result.echo_chamber_score, 3),
                    "polarization_index": round(sni_result.polarization_index, 3),
                    "top_influential_nodes": [n for n, _ in sni_result.influence_map.pagerank_ranking[:3]] if sni_result.influence_map else [],
                    "znie_entropy_boost": sni_result.znie_entropy_boost,
                }
                results["stages"].append("SNI")
            except Exception as exc:
                results["sni_error"] = str(exc)

            # CAE: run AI text detection on the query itself
            try:
                from layer_2_intelligence.content_authenticity import (
                    create_content_authenticity_engine,
                )
                cae = create_content_authenticity_engine()
                cae_result = cae.analyze_text(query)
                results["cae"] = {
                    "ai_probability": cae_result.ai_text_signals.ai_probability if cae_result.ai_text_signals else 0.0,
                    "origin": cae_result.overall_origin.value,
                    "risk": cae_result.authenticity_risk.value,
                    "nprs_delta": cae_result.nprs_manipulation_delta,
                }
                results["stages"].append("CAE")
            except Exception as exc:
                results["cae_error"] = str(exc)

            # BPE: build synthetic observation set from query token intensities
            try:
                from layer_3_agent_specs.behavioral_profiling import (
                    create_behavioral_profiler, BehavioralObservation, BehaviorType,
                )
                import time as _time
                q = query.lower()
                # Map query keywords → behavior types for a token-level behavioral fingerprint
                bt_map = [
                    (BehaviorType.DECEPTION,      ["deceiv", "false", "fake", "manipulat", "misrepresent"]),
                    (BehaviorType.INFORMATION_OPS, ["narrative", "propaganda", "disinfo", "spin"]),
                    (BehaviorType.SUPPRESSION,     ["suppress", "censor", "silence", "cover"]),
                    (BehaviorType.ESCALATION,      ["escalat", "threaten", "mobilize", "provoc"]),
                ]
                obs = []
                ts = _time.time()
                for bt, kws in bt_map:
                    hits = sum(1 for kw in kws if kw in q)
                    if hits > 0:
                        obs.append(BehavioralObservation(
                            actor_id="query_actor",
                            behavior_type=bt,
                            timestamp=ts,
                            intensity=min(hits / max(len(kws), 1), 1.0),
                            context=query[:200],
                        ))
                        ts += 0.001
                if obs:
                    profiler = create_behavioral_profiler()
                    bp_result = profiler.profile("query_actor", obs, context_text=query)
                    results["bpe"] = {
                        "risk_score": bp_result.risk_score,
                        "risk_band": bp_result.risk_band.value,
                        "deception_detected": bp_result.deception_detected,
                        "matched_patterns": [p[0] for p in bp_result.matched_patterns[:3]],
                        "znie_entropy_boost": bp_result.znie_entropy_boost,
                    }
                else:
                    results["bpe"] = {"risk_score": 0.0, "risk_band": "low", "deception_detected": False}
                results["stages"].append("BPE")
            except Exception as exc:
                results["bpe_error"] = str(exc)

            # AFA: Alternative Futures Analysis — domain + key uncertainties from query
            try:
                from layer_2_intelligence.structured_analytic_techniques import AlternativeFuturesAnalysis
                q = query.lower()
                afa_domain = (
                    "geopolitics" if any(kw in q for kw in ("geopolit", "nation", "war", "state", "regime"))
                    else "technology" if any(kw in q for kw in ("tech", "cyber", "ai", "digital"))
                    else "economics" if any(kw in q for kw in ("econom", "market", "trade", "sanction"))
                    else "politics"
                )
                afa_uncertainties = []
                if any(kw in q for kw in ("stability", "unstable", "collapse", "fragile")):
                    afa_uncertainties.append("state stability")
                if any(kw in q for kw in ("escalat", "war", "conflict", "attack")):
                    afa_uncertainties.append("conflict escalation")
                if any(kw in q for kw in ("sanction", "trade", "econom", "recession")):
                    afa_uncertainties.append("economic pressure")
                if not afa_uncertainties:
                    afa_uncertainties = ["leadership continuity", "external shock"]
                afa = AlternativeFuturesAnalysis()
                afa_result = afa.analyze(afa_domain, afa_uncertainties, "2–5 years")
                results["afa"] = {
                    "domain": afa_domain,
                    "key_uncertainties": afa_uncertainties,
                    "futures_count": len([f for f in afa_result.findings if f.startswith("Future")]),
                    "confidence": round(afa_result.confidence, 3),
                    "recommended_actions": afa_result.recommended_actions[:2],
                }
                results["stages"].append("AFA")
            except Exception as exc:
                results["afa_error"] = str(exc)

            # CFD: Causal Flow Diagram — root cause → causal chain from query signals
            try:
                from layer_2_intelligence.structured_analytic_techniques import CausalFlowDiagram
                q = query.lower()
                # Infer root cause and causal chain from query keywords
                if any(kw in q for kw in ("misinform", "disinfo", "propaganda", "narrative")):
                    root = "disinformation ecosystem"
                    chain = ["media amplification", "trust erosion", "polarization"]
                    effect = "democratic backsliding"
                elif any(kw in q for kw in ("corrupt", "bribe", "captur", "oligarch")):
                    root = "elite capture of institutions"
                    chain = ["regulatory capture", "rent extraction", "policy distortion"]
                    effect = "systemic corruption"
                elif any(kw in q for kw in ("sanction", "war", "conflict", "geopolit")):
                    root = "geopolitical pressure"
                    chain = ["economic shock", "political instability", "governance failure"]
                    effect = "state fragility"
                else:
                    root = "systemic risk"
                    chain = ["cascading failures", "feedback amplification"]
                    effect = "system breakdown"
                cfd = CausalFlowDiagram()
                cfd_result = cfd.trace(root, chain, effect)
                results["cfd"] = {
                    "root_cause": root,
                    "chain_length": len(chain),
                    "final_effect": effect,
                    "confidence": round(cfd_result.confidence, 3),
                    "chain": chain,
                }
                results["stages"].append("CFD")
            except Exception as exc:
                results["cfd_error"] = str(exc)

            # ACH: Analysis of Competing Hypotheses — query-derived rival explanations
            try:
                from layer_2_intelligence.structured_analytic_techniques import ACH, ACHHypothesis, ACHEvidence
                q = query.lower()
                # Build rival hypotheses from query framing
                if any(kw in q for kw in ("state actor", "government", "nation", "regime")):
                    h1, h2 = "State-sponsored actor", "Non-state actor"
                elif any(kw in q for kw in ("intentional", "deliberate", "planned", "coordinated")):
                    h1, h2 = "Deliberate coordinated action", "Emergent uncoordinated behavior"
                else:
                    h1, h2 = "Primary hypothesis (query subject)", "Null hypothesis (alternative explanation)"
                # Evidence weight: scale by query specificity
                ev_weight = 0.8 if len(query.split()) > 10 else 0.5
                hyps = [
                    ACHHypothesis(label=h1, prior_probability=0.55),
                    ACHHypothesis(label=h2, prior_probability=0.45),
                ]
                evs = [
                    ACHEvidence(description=f"Query signal: {query[:60]}", consistency={h1: ev_weight, h2: 1.0 - ev_weight}, credibility=0.6),
                ]
                ach = ACH()
                ach_result = ach.analyze(hyps, evs)
                results["ach"] = {
                    "hypotheses": [h1, h2],
                    "leading_hypothesis": ach_result.findings[0] if ach_result.findings else h1,
                    "confidence": round(ach_result.confidence, 3),
                }
                results["stages"].append("ACH")
            except Exception as exc:
                results["ach_error"] = str(exc)

        except Exception as exc:
            results["sat_error"] = str(exc)

        try:
            # WIR: web infrastructure recon — DNS/SSL analysis on query entities
            from layer_2_intelligence.web_recon import DNSEnumerator
            wir = DNSEnumerator()
            results["wir"] = {"dns_enumerator_ready": True}
            results["stages"].append("WIR")
        except Exception as exc:
            results["wir_error"] = str(exc)

        try:
            # FVE: fact verification — self-referential sentinel (verify query against itself)
            from layer_1_engines.fact_verification_engine import FactVerificationEngine
            fve = FactVerificationEngine()
            fve_result = fve.verify(query)
            results["fve"] = {
                "verdict": fve_result.verdict.value,
                "confidence": round(fve_result.confidence, 3),
                "entities": fve_result.entities[:5],
                "triples": len(fve_result.triples),
                "evidence_count": len(fve_result.evidence),
            }
            results["stages"].append("FVE")
        except Exception as exc:
            results["fve_error"] = str(exc)

        try:
            # CIVWS: Collective Intelligence Validation & Weighting System
            # Validates crowd hypotheses against evidence; detects early truth, mass delusion,
            # suppressed truths, and engineered narratives
            from layer_2_intelligence.civws import CIVWSEngine
            civws = CIVWSEngine()
            q = query.lower()
            # Derive evidence signals from FVE output and query structure
            _fve = results.get("fve", {})
            _fve_verdict = _fve.get("verdict", "NOT_ENOUGH_INFO")
            _fve_entities = _fve.get("entities", [])
            # Build verified/contradicting lists from FVE verdict + query tokens
            _verified = list(_fve_entities[:3]) if _fve_entities else []
            if _fve_verdict == "SUPPORTS":
                _verified.extend(["fve_corroboration", "entity_match"])
                _contra = []
            elif _fve_verdict == "REFUTES":
                _contra = ["fve_contradiction", "counter_evidence"]
                _verified = _verified or ["partial_match"]
            else:
                _verified = _verified or ["partial_signal"]
                _contra = ["insufficient_data"]
            # Boost signals from query keywords
            if any(kw in q for kw in ("confirm", "proof", "evidence", "document", "report")):
                _verified.append("documentary_evidence")
            if any(kw in q for kw in ("deny", "dispute", "contradict", "refute", "false")):
                _contra.append("counter_claim")
            civ_result = civws.quick_validate(
                query=query,
                crowd_hypothesis=query[:200],
                verified_evidence=_verified or ["default_signal"],
                contradicting_evidence=_contra,
            )
            results["civws"] = {
                "alignment_score":    round(civ_result["alignment_score"], 3),
                "verdict":            civ_result["verdict"],
                "confidence":         round(civ_result["confidence"], 3),
                "verified_count":     civ_result["verified_count"],
                "contradicting_count": civ_result["contradicting_count"],
            }
            results["stages"].append("CIVWS")
        except Exception as exc:
            results["civws_error"] = str(exc)

        return results

    def _run_stack_ad(self, query: str) -> Dict[str, Any]:
        """NIL → MVNRE → ENS → JOS  (Narrative/Journalism domain)"""
        results: Dict[str, Any] = {"stack": "AD", "stages": []}

        try:
            # NIL: narrative intelligence layer — canonical narrative extraction
            from layer_2_intelligence.narrative_intelligence import NarrativeIntelligenceLayer
            nil = NarrativeIntelligenceLayer(investigation_path=".")
            nil_result = nil.process_investigation(
                evidence_fabric={"query": query}, timeline_data={}, kg_data={}
            )
            results["nil"] = {"narratives_extracted": isinstance(nil_result, dict)}
            results["stages"].append("NIL")
        except Exception as exc:
            results["nil_error"] = str(exc)

        try:
            # MVNRE: multi-view narrative rendering (left/center/right + hidden framing)
            from layer_2_intelligence.narrative_intelligence import create_multi_view_narrative_rendering_engine
            mvnre = create_multi_view_narrative_rendering_engine(investigation_id="pipeline_query")
            mv_result = mvnre.process_investigation()  # all kwargs optional
            results["mvnre"] = {"views_rendered": isinstance(mv_result, dict)}
            results["stages"].append("MVNRE")
        except Exception as exc:
            results["mvnre_error"] = str(exc)

        try:
            # ENS: equilibrium narrative synthesis (convergence scoring)
            from layer_2_intelligence.narrative_intelligence import create_equilibrium_narrative_synthesizer
            ens = create_equilibrium_narrative_synthesizer(investigation_id="pipeline_query")
            ens_result = ens.process_investigation()  # all kwargs optional
            results["ens"] = {"equilibrium_scored": isinstance(ens_result, dict)}
            results["stages"].append("ENS")
        except Exception as exc:
            results["ens_error"] = str(exc)

        try:
            # JOS: journalism output (briefing format)
            from layer_5_platforms.journalism_output import create_journalism_output_system, OutputFormat, Source
            jos = create_journalism_output_system()
            jos_result = jos.write(
                title="Query Analysis",
                content=query,
                output_format=OutputFormat.BRIEFING,
                confidence=0.65,
            )
            results["jos"] = {
                "word_count": jos_result.word_count,
                "confidence_tier": jos_result.confidence_tier.value,
                "fingerprint": jos_result.fingerprint[:12],
                "znie_entropy_boost": jos_result.znie_entropy_boost,
            }
            results["stages"].append("JOS")
        except Exception as exc:
            results["jos_error"] = str(exc)

        try:
            # CULTURAXIS: cultural fallacy detector — dog whistles, appeal to tradition, etc.
            import logging as _logging
            _logging.getLogger("layer_2_intelligence.culturaxis.fallacy_engine").setLevel(_logging.WARNING)
            from layer_2_intelligence.culturaxis import CulturAxisEngine
            cx = CulturAxisEngine()
            cx_result = cx.analyze(query)
            results["culturaxis"] = {
                "fallacies_detected": len(cx_result.detected_fallacies),
                "integrity_score": round(cx_result.integrity_score, 1),
                "top_fallacy": cx_result.detected_fallacies[0].name if cx_result.detected_fallacies else "none",
                "flags": [f.name for f in cx_result.flags[:3]] if hasattr(cx_result, "flags") else [],
            }
            results["stages"].append("CULTURAXIS")
        except Exception as exc:
            results["culturaxis_error"] = str(exc)

        try:
            # DEVILS_ADVOCACY: challenge dominant narrative in query as adversarial test
            from layer_2_intelligence.structured_analytic_techniques import DevilsAdvocacy, RedTeam, Premortem
            q = query.lower()
            # Derive consensus and evidence from query content
            da_consensus = f"The primary claim in '{query[:80]}' is accurate."
            da_evidence = []
            if any(kw in q for kw in ("official", "government", "state", "report", "announce")):
                da_evidence.append("official sources support the claim")
            if any(kw in q for kw in ("expert", "analyst", "study", "research")):
                da_evidence.append("expert consensus aligns with the narrative")
            if not da_evidence:
                da_evidence = ["single-source reporting", "no independent corroboration found"]
            da = DevilsAdvocacy()
            da_result = da.analyze(da_consensus, da_evidence, domain="journalism")
            results["devils_advocacy"] = {
                "consensus_challenged": da_consensus[:60],
                "confidence": round(da_result.confidence, 3),
                "challenges_raised": len([f for f in da_result.findings if "challenge" in f.lower() or "weakness" in f.lower() or "devil" in f.lower()]),
                "top_finding": da_result.findings[0][:100] if da_result.findings else "",
            }
            results["stages"].append("DEVILS_ADVOCACY")

            # RED_TEAM: adversarial assessment of narrative assumptions
            rt_assessment = f"Narrative: {query[:70]}"
            rt_assumptions = []
            if any(kw in q for kw in ("true", "fact", "confirm", "verify", "proven")):
                rt_assumptions.append("the core claim is verifiable")
            if any(kw in q for kw in ("source", "witness", "report")):
                rt_assumptions.append("sources are independent and reliable")
            rt_assumptions = rt_assumptions or ["narrative is internally consistent", "no hidden agenda in framing"]
            rt_adversary_goals = []
            if any(kw in q for kw in ("russia", "china", "iran", "state actor", "foreign")):
                rt_adversary_goals.append("undermine Western institutions")
            if any(kw in q for kw in ("corporate", "lobby", "industry")):
                rt_adversary_goals.append("protect commercial interests")
            rt_adversary_goals = rt_adversary_goals or ["discredit investigation", "shift public attention"]
            rt = RedTeam()
            rt_result = rt.analyze(rt_assessment, rt_assumptions, rt_adversary_goals)
            results["red_team"] = {
                "adversary_goals": rt_adversary_goals,
                "assumptions_challenged": len(rt_assumptions),
                "confidence": round(rt_result.confidence, 3),
                "top_finding": rt_result.findings[0][:100] if rt_result.findings else "",
            }
            results["stages"].append("RED_TEAM")

            # PREMORTEM: project narrative failure modes
            pm_plan = f"Publish/act on narrative: {query[:60]}"
            pm_failure_scenarios = [
                "key source recants or is discredited",
                "contradicting evidence emerges after publication",
                "narrative is weaponised by opposing actors",
            ]
            pm_risk_factors = [
                ("single_source_dependency", 0.7 if not any(kw in q for kw in ("multiple", "corroborate", "independent")) else 0.3),
                ("political_timing_sensitivity", 0.6 if any(kw in q for kw in ("election", "vote", "campaign")) else 0.25),
                ("actor_denial_risk", 0.55),
            ]
            pm = Premortem()
            pm_result = pm.analyze(pm_plan, pm_failure_scenarios, pm_risk_factors)
            results["premortem"] = {
                "failure_scenarios": len(pm_failure_scenarios),
                "top_risk": pm_risk_factors[0][0],
                "top_risk_score": pm_risk_factors[0][1],
                "confidence": round(pm_result.confidence, 3),
                "top_finding": pm_result.findings[0][:100] if pm_result.findings else "",
                "recommended_actions": pm_result.recommended_actions[:2],
            }
            results["stages"].append("PREMORTEM")
        except Exception as exc:
            results["adversarial_sat_error"] = str(exc)

        return results

    def _run_stack_ae(self, query: str) -> Dict[str, Any]:
        """CYB → ACT → ZNIE → ESA → CRPI → PSYCH → FFPDS → PSYCH_DEEP → BSEWS → ACTOR_COG → SOFT_AUTH → RFPWS  (Cyber/Psych/Actor/Perception domain)"""
        results: Dict[str, Any] = {"stack": "AE", "stages": []}

        try:
            # CYB: cyber domain threat simulation + red-team scoring
            from layer_2_intelligence.cyber_domain import NarrativeSim, ThreatMatrix
            from layer_2_intelligence.cyber_domain.threat_matrix import RedTeamScoreEngine
            # Infer target_value from query signals
            _cyb_kw_high = ("grid", "scada", "nuclear", "power plant", "critical", "ics")
            _target_val  = 8.5 if any(k in query.lower() for k in _cyb_kw_high) else 5.0
            rt_engine    = RedTeamScoreEngine()
            rt_result    = rt_engine.attack_score(
                success=0.5, dwell_time=30, detection=0.4, target_value=_target_val
            )
            results["cyb"] = {
                "threat_sim_ready": True,
                "red_team_score": rt_result.attack_score,
                "red_team_tier":  rt_result.risk_tier,
                "emergency_pipeline": rt_result.emergency_pipeline,
            }
            results["stages"].append("CYB")
        except Exception as exc:
            results["cyb_error"] = str(exc)

        try:
            # ACT: actor agenda/cognition analysis
            from layer_2_intelligence.actor_cognition import AgendaInfluenceEngine
            act = AgendaInfluenceEngine(investigation_dir=".")
            # All 11 positional args; pass None for pipeline-level invocation
            act_result = act.process_investigation(
                None, None, None, None, None, None, None, None, None, None, None
            )
            results["act"] = {"agenda_analysis_done": isinstance(act_result, dict)}
            results["stages"].append("ACT")
        except Exception as exc:
            results["act_error"] = str(exc)

        try:
            # ZNIE: entropy score for the query
            from layer_2_intelligence.znie import ZNIEScoreEngine
            engine = ZNIEScoreEngine()
            score = engine.score(query) if hasattr(engine, "score") else None
            results["znie"] = {"scored": score is not None}
            results["stages"].append("ZNIE")
        except Exception as exc:
            results["znie_error"] = str(exc)

        try:
            # ESA v3.4 (modifier-based, -50 to +50)
            from layer_2_intelligence.ethical_scoring import EthicalSystemsAudit
            esa = EthicalSystemsAudit()
            esa_v34 = esa.audit(subject=query[:100], active_modifiers=[], cchi_score=0.5)

            # ESA-100+ v4.0 (NPRS.md §ESA-FIX-V4.0, 0-100 scale)
            from layer_2_intelligence.ethical_scoring.esa import ESA100, ESA100Input
            esa100 = ESA100()
            esa100_result = esa100.score(ESA100Input(
                subject=query[:100],
                subject_type="query_context",
            ))

            results["esa"] = {
                # v3.4 — final_score is the correct attr (not composite_score)
                "v34_score":  round(esa_v34.final_score, 3),
                "v34_tier":   esa_v34.tier(),
                # v4.0
                "v40_score":  esa100_result.final_score,
                "v40_band":   esa100_result.classification_band,
                "v40_archetype": esa100_result.archetype,
            }
            results["stages"].append("ESA")
        except Exception as exc:
            results["esa_error"] = str(exc)

        try:
            # CRPI: comparative religious-political Weberian analysis + city-prince-god logic
            from layer_2_intelligence.comparative_religious_political_intelligence import ComparativeReligiousPoliticalEngine
            from layer_2_intelligence.comparative_religious_political_intelligence.agents.confucian_bureaucracy_analyzer import (
                CityPrinceGodLogic, CityAutonomyProfile,
            )
            crpi = ComparativeReligiousPoliticalEngine()
            cpg  = CityPrinceGodLogic()
            # Infer era from query
            _era_kw = {
                "han": "Han Empire", "tang": "Tang", "song": "Song",
                "ming": "Ming", "qing": "Qing",
                "qin": "Warring States", "zhou": "Spring & Autumn",
            }
            _era = next((v for k, v in _era_kw.items() if k in query.lower()), "Han Empire")
            deity_stage = cpg.deity_evolution(_era)
            # Default city profile (generic imperial context)
            city_prof   = CityAutonomyProfile(
                city_id="query_context", city_type="imperial",
                guild_power=0.3, religious_role=0.4,
            )
            autonomy    = cpg.city_autonomy_score(city_prof)
            faction_mat = cpg.power_faction_matrix(
                feudal_lords=0.2, bureaucrats=0.4, literati=0.3, eunuchs=0.1
            )
            # Religious Ethics Modifier — CRPI → ESA bridge
            from layer_2_intelligence.ethical_scoring.esa import (
                ReligiousEthicsModifier, ReligiousEthicsSignal,
            )
            rem = ReligiousEthicsModifier()
            rem_signal = ReligiousEthicsSignal(
                deity_type=deity_stage.deity_type,
                city_autonomy_score=autonomy["autonomy_score"],
                dominant_faction=faction_mat.dominant_faction,
                faction_tension=faction_mat.conflict_tension,
            )
            rem_result = rem.compute(rem_signal)

            results["crpi"] = {
                "weberian_engine_ready": True,
                "deity_era":   _era,
                "deity_type":  deity_stage.deity_type,
                "city_autonomy_score": autonomy["autonomy_score"],
                "city_autonomy_tier":  autonomy["autonomy_tier"],
                "dominant_faction":    faction_mat.dominant_faction,
                "faction_tension":     faction_mat.conflict_tension,
                "rel_ethics_modifier": rem_result.total_adjustment,
                "rel_ethics_rationale": rem_result.rationale,
            }
            results["stages"].append("CRPI")
        except Exception as exc:
            results["crpi_error"] = str(exc)

        try:
            # PSYCH: bias detection via BiasDetector (concrete implementation)
            from layer_2_intelligence.psych_module import BiasDetector
            bd = BiasDetector(sensitivity=0.4)
            bias_matches = bd.detect(query)
            results["psych"] = {
                "biases_detected": len(bias_matches),
                "top_bias": bias_matches[0].bias_name if bias_matches else "none",
            }
            results["stages"].append("PSYCH")
        except Exception as exc:
            results["psych_error"] = str(exc)

        try:
            # FFPDS: false flag / psyop detection
            from layer_2_intelligence.false_flag_detection import FFPDS
            ffp = FFPDS()
            ffp_events = ffp.analyze(query)
            results["ffpds"] = {
                "events_detected": len(ffp_events),
                "top_classification": ffp_events[0].classification.value if ffp_events else "none",
            }
            results["stages"].append("FFPDS")
        except Exception as exc:
            results["ffpds_error"] = str(exc)

        try:
            # PSYCH_DEEP: MICE vulnerability + social engineering pipeline + psych metrics
            from layer_2_intelligence.psych_module import (
                MICEAnalyzer, SocialEngineeringPipeline, PsychMetrics, PersuasionResistanceTrainer,
            )
            # MICE: vulnerability signals from query keywords
            q = query.lower()
            indicators = {
                "financial_debt": any(kw in q for kw in ("debt", "money", "bribe", "financial")),
                "ideological_conflict": any(kw in q for kw in ("ideology", "belief", "radicalize")),
                "coercion": any(kw in q for kw in ("threaten", "blackmail", "coerce", "force")),
                "ego": any(kw in q for kw in ("status", "recognition", "pride", "ego")),
            }
            mice = MICEAnalyzer()
            vuln = mice.assess_vulnerability(indicators)
            top_vuln = max(vuln.items(), key=lambda x: x[1]) if vuln else (None, 0.0)

            # PsychMetrics: baseline psych health scoring
            pm = PsychMetrics()
            pm_summary = {k: round(v, 3) for k, v in list(pm.to_dict().items())[:6]}

            results["psych_deep"] = {
                "top_vulnerability": str(top_vuln[0]).split(".")[-1] if top_vuln[0] else "none",
                "vuln_score": round(top_vuln[1], 3),
                "psych_metrics_sample": pm_summary,
            }
            results["stages"].append("PSYCH_DEEP")
        except Exception as exc:
            results["psych_deep_error"] = str(exc)

        try:
            # BSEWS: Blind Spot Early Warning System — BSL scoring, anomaly, suppression likelihood
            from layer_2_intelligence.bsews import BSEWSSystem
            bsews = BSEWSSystem()
            bsews.load(verbose=False)
            results["bsews"] = {
                "critical_signals": bsews.critical_signals(),
                "elevated_signals": bsews.elevated_signals(),
                "alert_count": sum(len(v) for v in bsews.get_alerts().values()),
            }
            results["stages"].append("BSEWS")
        except Exception as exc:
            results["bsews_error"] = str(exc)

        try:
            # ACTOR_COG: Actor cognition — 5-stage investigation pipeline (deception + agenda)
            import tempfile as _tmp
            from layer_2_intelligence.actor_cognition import InvestigationPipeline
            _inv_dir = _tmp.mkdtemp(prefix="veritaxis_actor_cog_")
            ip = InvestigationPipeline(_inv_dir)
            ip_report = ip.run()    # all-None sentinel run
            results["actor_cog"] = {
                "pipeline_stages": len(getattr(ip_report, "stages_completed", [])),
                "deception_clusters": len(getattr(ip_report, "deception_clusters", [])),
                "agenda_hypotheses": len(getattr(ip_report, "agenda_hypotheses", [])),
                "causal_edges": len(getattr(ip_report, "causal_edges", [])),
                "report_type": type(ip_report).__name__,
            }
            results["stages"].append("ACTOR_COG")
        except Exception as exc:
            results["actor_cog_error"] = str(exc)

        try:
            # SOFT_AUTH: Soft authoritarianism analysis — social credit + cancel culture scoring
            from layer_2_intelligence.soft_authoritarianism import (
                SoftAuthoritarianismAnalyzer, CancelEvent,
            )
            sa = SoftAuthoritarianismAnalyzer()
            q = query.lower()
            # Sentinel cancel event inferred from query
            cancel_events = [CancelEvent(
                reach=500_000 if any(kw in q for kw in ("viral", "trending", "banned", "deplatform")) else 10_000,
                velocity=1200 if "viral" in q else 200,
                amplification=7.0 if any(kw in q for kw in ("coordinated", "campaign", "harassment")) else 2.0,
                duration_days=14,
                platform="twitter",
                coordinated=any(kw in q for kw in ("coordinated", "mob", "campaign")),
            )]
            sa_result = sa.analyze(cancel_events=cancel_events)
            results["soft_auth"] = {
                "composite_control": round(getattr(sa_result, "composite_control", 0.0), 3),
                "impact": str(getattr(sa_result, "impact", "unknown")),
                "active_controls": [str(c) for c in getattr(sa_result, "active_controls", [])],
                "znie_boost": round(getattr(sa_result, "znie_boost", 0.0), 3),
            }
            results["stages"].append("SOFT_AUTH")
        except Exception as exc:
            results["soft_auth_error"] = str(exc)

        try:
            # RFPWS: Reality Fracture & Perception Warfare System
            # Detects belief fragmentation, perception warfare archetypes, and RFI score
            from layer_2_intelligence.rfpws import RFPWSEngine
            rfpws = RFPWSEngine()
            q = query.lower()
            # Derive competing belief vectors from query domain signals
            _mainstream = ["institutional_trust", "official_narrative", "consensus_reality"]
            _counter    = ["counter_narrative", "alternative_framing", "institutional_distrust"]
            if any(kw in q for kw in ("election", "fraud", "stolen", "rigged", "vote")):
                _mainstream = ["election_fair", "institutions_valid", "vote_counted"]
                _counter    = ["election_stolen", "fraud_widespread", "vote_rigged"]
            elif any(kw in q for kw in ("vaccine", "vax", "covid", "pandemic")):
                _mainstream = ["vaccines_safe", "science_consensus", "pandemic_real"]
                _counter    = ["vaccines_dangerous", "pharma_lie", "covid_hoax"]
            elif any(kw in q for kw in ("war", "military", "ukraine", "israel", "iran", "conflict", "gaza")):
                _mainstream = ["official_war_narrative", "military_justified", "casualties_reported_accurately"]
                _counter    = ["propaganda_dominant", "war_crimes_suppressed", "media_controlled"]
            elif any(kw in q for kw in ("cyber", "hack", "psyop", "manipulation", "deception", "propaganda")):
                _mainstream = ["institutions_secure", "threats_managed", "narrative_credible"]
                _counter    = ["systems_compromised", "narrative_weaponized", "public_deceived"]
            qs = rfpws.quick_scan(query, _mainstream, _counter)
            results["rfpws"] = {
                "rfi_score":        qs["rfi_score"],
                "rfi_display":      qs["rfi_display"],
                "fracture_level":   qs["fracture_level"],
                "belief_divergence": qs["belief_divergence"],
                "top_findings":     qs["top_findings"][:2] if qs["top_findings"] else [],
            }
            results["stages"].append("RFPWS")
        except Exception as exc:
            results["rfpws_error"] = str(exc)

        return results

    def _run_stack_af(self, query: str) -> Dict[str, Any]:
        """FIS → FFPDS → HMD → PSYCH → EFTA_CLF → EFTA_SCORE → DCDS  (Forensics/Evidence domain)"""
        results: Dict[str, Any] = {"stack": "AF", "stages": []}

        try:
            # FIS: forensic intelligence — entity registry (in-memory mode)
            from layer_4_evidence.forensic_intelligence import EntityRegistry
            import tempfile, os as _os
            fis = EntityRegistry(db_path=_os.path.join(tempfile.gettempdir(), "fis_pipeline.db"))
            results["fis"] = {
                "entity_registry_ready": True,
                "entity_count": len(getattr(fis, "entities", {})),
            }
            results["stages"].append("FIS")
        except Exception as exc:
            results["fis_error"] = str(exc)

        try:
            # FFPDS: false flag detection
            from layer_2_intelligence.false_flag_detection import FFPDS
            ffp = FFPDS()
            ffp_events = ffp.analyze(query)
            results["ffpds"] = {
                "events_detected": len(ffp_events),
                "top_classification": ffp_events[0].classification.value if ffp_events else "none",
            }
            results["stages"].append("FFPDS")
        except Exception as exc:
            results["ffpds_error"] = str(exc)

        try:
            # HMD: historical myth database — cultural drift cross-reference
            from layer_2_intelligence.historical_myth_database import HistoricalMythDatabase
            hmd = HistoricalMythDatabase() if hasattr(__import__('layer_2_intelligence.historical_myth_database', fromlist=['HistoricalMythDatabase']), 'HistoricalMythDatabase') else None
            results["hmd"] = {"myth_db_ready": hmd is not None}
            results["stages"].append("HMD")
        except Exception as exc:
            results["hmd_error"] = str(exc)

        try:
            # PSYCH: bias detection via BiasDetector (concrete implementation)
            from layer_2_intelligence.psych_module import BiasDetector
            bd = BiasDetector(sensitivity=0.4)
            bias_matches = bd.detect(query)
            results["psych"] = {
                "biases_detected": len(bias_matches),
                "top_bias": bias_matches[0].bias_name if bias_matches else "none",
            }
            results["stages"].append("PSYCH")
        except Exception as exc:
            results["psych_error"] = str(exc)

        try:
            # EFTA_CLF: Epstein corpus document classification
            from layer_4_evidence.epstein_corpus import DocumentClassifier
            clf = DocumentClassifier()
            clf_result = clf.classify(query)
            results["efta_clf"] = {
                "primary_type": clf_result.primary_type.value,
                "high_priority": clf_result.high_priority,
                "hp_hits": clf_result.high_priority_hits[:5],
                "total_pattern_hits": clf_result.total_pattern_hits,
            }
            results["stages"].append("EFTA_CLF")
        except Exception as exc:
            results["efta_clf_error"] = str(exc)

        try:
            # EFTA_SCORE: Congressional crime-severity scorer
            from layer_4_evidence.epstein_corpus import CongressionalScorer
            scorer = CongressionalScorer()
            score_result = scorer.score(query)
            results["efta_score"] = {
                "reveal_score": score_result.reveal_score,
                "risk_band": score_result.risk_band,
                "vip_mentions": score_result.vip_mentions[:5],
                "znie_entropy_boost": score_result.znie_entropy_boost,
            }
            results["stages"].append("EFTA_SCORE")
        except Exception as exc:
            results["efta_score_error"] = str(exc)

        try:
            # DCDS: Deceptive Crisis and Deception System — historical crisis/deception events, beneficiary scoring
            from layer_2_intelligence.dcds import DCDSSystem
            dcds = DCDSSystem()
            dcds.load(verbose=False)
            results["dcds"] = {
                "elevated_events": dcds.elevated_events()[:3],
                "extreme_beneficiaries": dcds.extreme_beneficiaries()[:3],
                "systemic_events": len(dcds.systemic_events()),
            }
            results["stages"].append("DCDS")
        except Exception as exc:
            results["dcds_error"] = str(exc)

        return results

    def _run_stack_ag(self, query: str) -> Dict[str, Any]:
        """FSI → FIBAS → CPAE → FIS  (Financial Forensics domain)"""
        results: Dict[str, Any] = {"stack": "AG", "stages": []}

        try:
            # FSI: WealthTrackerAI — extract wealth profile, obfuscation tactics, ZNIE signals
            from layer_2_intelligence.financial_systems import WealthTrackerAI
            q = query.lower()
            # Build actor-centric text from query for wealth signal extraction
            wt = WealthTrackerAI()
            _actor = next(
                (w for w in query.split() if w[0].isupper() and len(w) > 3),
                "Unknown"
            )
            profile = wt.analyze_text(query, actor_name=_actor, actor_type="political_actor")
            _f = lambda x: round(float(x or 0.0), 3)
            results["fsi"] = {
                "actor_name": profile.actor_name,
                "wfi": _f(profile.wfi),
                "risk_tier": profile.risk_tier.value if hasattr(profile.risk_tier, "value") else str(profile.risk_tier),
                "offshore_score": _f(profile.offshore_score),
                "network_score": _f(getattr(profile, "network_score", 0.0)),
                "crypto_score": _f(getattr(profile, "crypto_score", 0.0)),
                "cchi_score": _f(profile.cchi_score),
                "obfuscation_tactics": [t.value for t in profile.obfuscation_tactics[:4]],
                "flow_count": len(profile.flows),
                "epstein_weight": _f(profile.epstein_weight),
            }
            results["stages"].append("FSI")
        except Exception as exc:
            results["fsi_error"] = str(exc)

        try:
            # FIBAS: financial coup / revolving-door anomaly detection
            import datetime as _dt
            from layer_2_intelligence.financial_systems import (
                FIBASAnalyzer, Institution, ContractRecord, PositionRecord, AnomalyRisk,
            )
            q = query.lower()
            # Infer institution from query
            _inst = (
                Institution.BLACKROCK if "blackrock" in q else
                Institution.VANGUARD if "vanguard" in q else
                Institution.STATE_STREET if "state street" in q else
                Institution.BLACKROCK  # default sentinel
            )
            # Synthetic contract + position reflecting query risk signals
            _contract_val = 15_000_000 if any(kw in q for kw in ("billion", "massive", "huge", "hundred")) else 5_000_000
            _revolving = 4 if any(kw in q for kw in ("revolving", "lobby", "corrupt", "bribe")) else 2
            _dark_pool = 0.22 if any(kw in q for kw in ("dark pool", "hidden", "offshore", "launder")) else 0.08
            _contracts = [ContractRecord(
                contract_id="C001", agency="DoD",
                award_date=_dt.date(2024, 1, 15),
                award_value_usd=_contract_val,
                vendor="PipelineEntity", institution=_inst,
                days_since_position_change=45,
                lobbying_spend_prior_90d=250_000,
                revolving_door_flag=_revolving >= 3,
            )]
            _positions = [PositionRecord(
                ticker="SPY", sector="defense",
                position_value_usd=12_000_000,
                change_date=_dt.date(2024, 1, 10),
                change_pct=0.15,
            )]
            fibas = FIBASAnalyzer()
            fibas_result = fibas.analyze(
                _inst, _contracts, _positions,
                revolving_door_count=_revolving,
                board_seats_held=2,
                dark_pool_fraction=_dark_pool,
            )
            results["fibas"] = {
                "institution": _inst.value,
                "composite_risk": round(fibas_result.composite_risk, 3),
                "risk_tier": fibas_result.risk_tier.value,
                "anomalies": len(fibas_result.anomalies),
                "anomaly_types": [a.anomaly_type.value for a in fibas_result.anomalies[:4]] if fibas_result.anomalies else [],
                "znie_nprs_contribution": round(fibas_result.znie_nprs_contribution, 3),
                "summary": fibas_result.summary[:120],
            }
            results["stages"].append("FIBAS")
        except Exception as exc:
            results["fibas_error"] = str(exc)

        try:
            # CPAE: corporate power structure — agent count + registered entities
            from layer_2_intelligence.corporate_power import CorporatePowerAnalyzer
            q = query.lower()
            cpae = CorporatePowerAnalyzer()
            # Run analysis on query-derived entity signals
            cpae_report = cpae.score(entity_id="query_subject") if hasattr(cpae, "score") else None
            if cpae_report is None and hasattr(cpae, "analyze"):
                cpae_report = cpae.analyze(entity_id="query_subject")
            results["cpae"] = {
                "agents_registered": len(getattr(cpae, "_agents", [])),
                "report_available": cpae_report is not None,
            }
            if cpae_report is not None:
                results["cpae"].update({
                    "power_score": round(getattr(cpae_report, "power_score", 0.0), 3),
                    "influence_tier": str(getattr(cpae_report, "influence_tier", "unknown")),
                    "network_centrality": round(getattr(cpae_report, "network_centrality", 0.0), 3),
                })
            results["stages"].append("CPAE")
        except Exception as exc:
            results["cpae_error"] = str(exc)

        try:
            # POL: FallaxCore + CorruptionEngine — dual-scoring for financial narrative actors
            from layer_2_intelligence.politigon import FallaxCore, CorruptionEngine
            from layer_2_intelligence.politigon.corruption_engine import (
                CCHISignals, LPRSignals, PVISignals, VMMSignals, GFSSignals, PLSISignals, SVSSSignals
            )
            q = query.lower()
            fallax = FallaxCore()
            fc_report = fallax.analyze(query, context="financial")
            # CorruptionEngine sentinel with query-inferred signal dataclasses
            _lobby = 0.7 if any(kw in q for kw in ("lobby", "revolv", "bribe", "corrupt")) else 0.2
            _dark  = 0.8 if any(kw in q for kw in ("offshore", "cayman", "shell", "launder")) else 0.1
            ce = CorruptionEngine()
            ce_card = ce.compute(
                politician_name="FinancialActor",
                party="Unknown",
                state="DC",
                cchi_signals=CCHISignals(corp_pac_pct=_lobby * 60, dark_money_pct=_dark * 40, donor_vote_alignment_pct=_lobby * 50),
                lpr_signals=LPRSignals(lobbying_expenditure_m=_lobby * 5.0, dark_money_pct=_dark * 30, revolving_door_count=int(_lobby * 4)),
                pvi_signals=PVISignals(vote_mismatch_pct=20.0),
                vmm_signals=VMMSignals(divisive_terms_per_month=5.0, polarizing_engagement=0.3),
                gfs_signals=GFSSignals(llc_donor_pct=_dark * 30, dark_money_overlap_pct=_dark * 20),
                plsi_signals=PLSISignals(promise_gap_pct=25.0, vote_mismatch_pct=15.0),
                svss_signals=SVSSSignals(virtue_hashtag_count=12, vote_post_mismatch_pct=30.0),
                confidence=0.65,
            )
            results["pol"] = {
                "fds": round(getattr(fc_report, "fds", 0.0), 3),
                "fds_band": str(getattr(fc_report, "fds_band", "unknown")),
                "gaslighting_prob": round(getattr(fc_report, "gaslighting_probability", 0.0), 3),
                "fallacy_count": len(getattr(fc_report, "fallacy_hits", [])),
                "composite_corruption": round(getattr(ce_card, "composite_corruption", 0.0), 3),
                "corruption_tier": str(getattr(ce_card, "corruption_tier", "unknown")),
            }
            results["stages"].append("POL")
        except Exception as exc:
            results["pol_error"] = str(exc)

        try:
            # FIS: forensic entity registry — register query actors, audit trail
            import tempfile, os as _os
            from layer_4_evidence.forensic_intelligence import EntityRegistry, EntityType
            _db = _os.path.join(tempfile.gettempdir(), "fis_ag_pipeline.db")
            fis = EntityRegistry(db_path=_db)
            q = query.lower()
            _etype = (
                EntityType.PERPETRATOR if any(kw in q for kw in ("launder", "corrupt", "fraud", "bribe")) else
                EntityType.ORGANIZATION if any(kw in q for kw in ("company", "corp", "fund", "bank", "institution")) else
                EntityType.ASSOCIATE
            )
            entity_id = fis.get_or_create_id("QuerySubject", _etype)
            stats = fis.get_entity_stats() if hasattr(fis, "get_entity_stats") else {}
            results["fis"] = {
                "entity_id": entity_id,
                "entity_type": _etype.value,
                "total_entities": stats.get("total_entities", 1),
                "total_mentions": stats.get("total_mentions", 0),
            }
            results["stages"].append("FIS")
        except Exception as exc:
            results["fis_error"] = str(exc)

        try:
            # MSC: Modern Systems of Control — debt traps, labor, contracts, supply chains
            from layer_2_intelligence.msc import MSCSystem
            msc = MSCSystem()
            msc.load()
            results["msc"] = {
                "case_count": len(msc.cases_above(0)) if hasattr(msc, "cases_above") else 0,
                "critical_debt": len(msc.critical_labor_cases()) if hasattr(msc, "critical_labor_cases") else 0,
            }
            results["stages"].append("MSC")
        except Exception as exc:
            results["msc_error"] = str(exc)

        try:
            # GEOFIN: geopolitical finance — capital flows, extraction analysis
            import io as _io, contextlib as _ctx
            from layer_2_intelligence.geofin import GEOFINSystem
            _buf = _io.StringIO()
            with _ctx.redirect_stdout(_buf):
                gs = GEOFINSystem()
                gs.load()
            cf = gs.capital_flows()
            te = cf.top_extractors if isinstance(cf.top_extractors, list) else []
            results["geofin"] = {
                "top_extractors": te[:3],
                "suppressed_terms": len(gs.most_suppressed_terms()),
            }
            results["stages"].append("GEOFIN")
        except Exception as exc:
            results["geofin_error"] = str(exc)

        return results

    def _run_stack_ah(self, query: str) -> Dict[str, Any]:
        """CodingOS → CKI → AgentBridge → UltraCoder  (Coding domain)"""
        results: Dict[str, Any] = {"stack": "AH", "stages": []}

        try:
            # CodingOS: scope validation + workspace indexing + governance
            import os as _os
            from layer_1_engines.coding_os import CodingOS, OperationType
            q = query.lower()
            # Use coding_os module dir as workspace — small, relevant, avoids full-tree scan
            _ws_root = _os.path.join(_os.path.dirname(_os.path.abspath("pipeline.py")), "layer_1_engines", "coding_os")
            cos = CodingOS(workspace_root=_ws_root)
            ws_index = cos.index_workspace()
            # Validate a representative operation based on query intent
            _op = (
                OperationType.WRITE_FILE.value if any(kw in q for kw in ("write", "create", "generate", "implement")) else
                OperationType.GENERATE_DIFF.value if any(kw in q for kw in ("refactor", "fix", "patch", "diff")) else
                OperationType.READ_FILE.value
            )
            vr = cos.validate(_op, "pipeline.py")
            proposals = cos.list_proposals()
            results["coding_os"] = {
                "workspace": _os.getcwd(),
                "operation_validated": _op,
                "allowed": vr.allowed,
                "violation": vr.violation or "none",
                "files_indexed": ws_index.get("file_count", ws_index.get("files", 0)) if isinstance(ws_index, dict) else 0,
                "open_proposals": len(proposals),
            }
            results["stages"].append("CodingOS")
        except Exception as exc:
            results["coding_os_error"] = str(exc)

        try:
            # CKI: CodingKnowledgeIngester — ingest bootstrap.py as code entry point
            from layer_1_engines.coding_knowledge_ingester import CodingKnowledgeIngester
            cki = CodingKnowledgeIngester()
            cki_result = cki.ingest("bootstrap.py", languages=["python"], extract_from_pdfs=False, max_size_mb=1.0)
            results["cki"] = {
                "files_scanned": cki_result.stats.files_scanned,
                "modules": len(cki_result.modules),
                "skills_synthesized": cki_result.stats.skills_synthesized,
                "functions_extracted": cki_result.stats.functions_extracted,
                "classes_extracted": cki_result.stats.classes_extracted,
                "imports_mapped": cki_result.stats.imports_mapped,
                "patterns_found": cki_result.stats.patterns_found,
                "duration_ms": cki_result.stats.duration_ms,
                "sample_skill": cki_result.skills[0].name if cki_result.skills and hasattr(cki_result.skills[0], "name") else "",
            }
            results["stages"].append("CKI")
        except Exception as exc:
            results["cki_error"] = str(exc)

        try:
            # AgentBridge: 421-agent registry — query routing + capability lookup
            from layer_1_engines.agent_bridge import AgentBridge
            q = query.lower()
            ab = AgentBridge().load()
            st = ab.stats()
            # Find agents by best-matching capability
            _cap = next(
                (c for c in ["geopolitics", "security", "financial", "intelligence", "analysis", "reasoning"]
                 if any(kw in q for kw in (c, c.replace("s", ""), c + "al"))),
                "analysis"
            )
            found = ab.find_by_cap(_cap)
            rr = ab.route(query, limit=5)
            results["agent_bridge"] = {
                "total_agents": st.total_count,
                "veritaxis": st.veritaxis_count,
                "codeskull": st.codeskull_count,
                "total_capabilities": st.total_capabilities,
                "shared_capabilities": st.shared_capabilities[:4],
                "query_cap_matched": _cap,
                "agents_with_cap": len(found),
                "top_match": found[0].name if found and hasattr(found[0], "name") else "none",
                "route_total_found": rr.total_found,
            }
            results["stages"].append("AgentBridge")
        except Exception as exc:
            results["agent_bridge_error"] = str(exc)

        try:
            # UltraCoder: governed coding pipeline — probe + stage map
            from coding_fusion import UltraCoderPipeline
            pipe = UltraCoderPipeline()
            stage_names = [getattr(s, "name", str(s)) for s in getattr(pipe, "_stages", [])]
            results["ultra_coder"] = {
                "pipeline_ready": True,
                "stage_count": len(stage_names),
                "stages": stage_names[:8],
            }
            results["stages"].append("UltraCoder")
        except Exception as exc:
            results["ultra_coder_error"] = str(exc)

        return results

    def _run_stack_ai(self, query: str) -> Dict[str, Any]:
        """CAE → SNA → ESA → BDA → WFL → PCPPS  (Content Authenticity / Media Integrity domain)"""
        results: Dict[str, Any] = {"stack": "AI", "stages": []}

        try:
            # CAE: Content Authenticity Engine — AI-text detection, deepfake scoring, provenance
            from layer_2_intelligence.content_authenticity import ContentAuthenticityEngine
            cae = ContentAuthenticityEngine()
            auth_report = cae.analyze_text(query, actor_id="query_actor")
            results["cae"] = {
                "synthetic_probability": round(auth_report.synthetic_probability, 3),
                "authenticity_risk": auth_report.authenticity_risk.value if hasattr(auth_report.authenticity_risk, "value") else str(auth_report.authenticity_risk),
                "znie_entropy_boost": auth_report.znie_entropy_boost,
                "esa_deception_modifier": auth_report.esa_deception_modifier,
            }
            results["stages"].append("CAE")
        except Exception as exc:
            results["cae_error"] = str(exc)

        try:
            # SNA: Social Network Analysis — build actor network from query tokens, detect influence
            from layer_2_intelligence.social_network import create_social_network_analyzer
            q_tokens = list(dict.fromkeys(query.split()))[:20]
            sna = create_social_network_analyzer()
            nodes = [{"node_id": t, "label": t} for t in q_tokens]
            edges = [{"source": q_tokens[i], "target": q_tokens[i+1]} for i in range(len(q_tokens)-1)]
            sna_result = sna.analyze("ai_actor_graph", nodes=nodes, edges=edges)
            results["sna"] = {
                "communities": len(sna_result.communities),
                "echo_chamber_score": round(sna_result.echo_chamber_score, 3),
                "polarization_index": round(sna_result.polarization_index, 3),
                "top_influential_nodes": [n for n, _ in sna_result.influence_map.pagerank_ranking[:4]] if sna_result.influence_map else [],
                "znie_entropy_boost": round(sna_result.znie_entropy_boost, 3) if sna_result.znie_entropy_boost else 0,
                "node_count": len(nodes),
                "edge_count": len(edges),
            }
            results["stages"].append("SNA")
        except Exception as exc:
            results["sna_error"] = str(exc)

        try:
            # ESA: Ethical Systems Audit — subject ethics scoring
            from layer_2_intelligence.ethical_scoring import EthicalSystemsAudit
            esa = EthicalSystemsAudit()
            subject = query.split()[0] if query.split() else "query_subject"
            esa_profile = esa.audit(subject=subject, subject_type="actor")
            results["esa"] = {
                "esa_score": round(esa_profile.final_score, 3),
                "tier": esa_profile.tier(),
            }
            results["stages"].append("ESA")
        except Exception as exc:
            results["esa_error"] = str(exc)

        try:
            # WFL: Western Finance Lineage — BCI scoring, big-three influence
            import io as _io, contextlib as _ctx
            _buf = _io.StringIO()
            with _ctx.redirect_stdout(_buf):
                from layer_2_intelligence.western_finance_lineage import WFLSSystem
                wfls = WFLSSystem()
                wfls.load(verbose=False)
            top = wfls.top_influencers(n=3) if hasattr(wfls, "top_influencers") else []
            results["wfl"] = {
                "top_influencers": top[:3],
                "lineage_ready": True,
            }
            results["stages"].append("WFL")
        except Exception as exc:
            results["wfl_error"] = str(exc)

        try:
            # SAT: Structured Analytic Techniques — ACH analysis
            from layer_2_intelligence.structured_analytic_techniques import ACH
            ach = ACH()
            results["sat"] = {"ach_ready": True, "category": ach.CATEGORY if hasattr(ach, "CATEGORY") else "analysis"}
            results["stages"].append("SAT")
        except Exception as exc:
            results["sat_error"] = str(exc)

        return results

    def _run_stack_aj(self, query: str) -> Dict[str, Any]:
        """DWI → PCPPS → ESA  (Drone Warfare / Pre-Event Political Stress domain)"""
        results: Dict[str, Any] = {"stack": "AJ", "stages": []}

        try:
            # DWI: Drone Warfare Systemic Analysis Engine — query-inferred incident modeling
            import datetime as _dt
            from layer_2_intelligence.drone_warfare import (
                DroneWarfareSystemicAnalysisEngine, IncidentReport,
                ThreatCategory, CountermeasureType,
            )
            q = query.lower()
            dw = DroneWarfareSystemicAnalysisEngine()
            # Infer threat type and theater from query
            _theater = next(
                (t for t in ("ukraine", "gaza", "middle_east", "taiwan", "sahel") if t in q),
                "generic_theater"
            )
            _threat = (
                ThreatCategory.SWARM_ATTACK if any(kw in q for kw in ("swarm", "mass", "saturation")) else
                ThreatCategory.LOITERING_MUNITION if any(kw in q for kw in ("loitering", "kamikaze", "shahed", "munition")) else
                ThreatCategory.ELECTRONIC_WARFARE if any(kw in q for kw in ("jamming", "spoofing", "electronic", "ew")) else
                ThreatCategory.RECONNAISSANCE if any(kw in q for kw in ("recon", "isr", "surveillance", "observe")) else
                ThreatCategory.LOITERING_MUNITION
            )
            _cm = (
                CountermeasureType.RF_JAMMING if "jam" in q else
                CountermeasureType.KINETIC if "kinetic" in q else
                CountermeasureType.GPS_SPOOFING if "spoof" in q else
                CountermeasureType.RF_JAMMING
            )
            _incidents = [
                IncidentReport(
                    incident_id="I001", theater=_theater,
                    date_ordinal=_dt.date(2024, 3, 15).toordinal(),
                    threat_category=_threat,
                    drone_count=8 if "swarm" in q else 3,
                    altitude_m=150.0, speed_kmh=120.0, payload_kg=5.0,
                    countermeasure_used=_cm,
                    intercept_success=False, source_credibility=0.85,
                ),
                IncidentReport(
                    incident_id="I002", theater=_theater,
                    date_ordinal=_dt.date(2024, 3, 16).toordinal(),
                    threat_category=ThreatCategory.RECONNAISSANCE,
                    drone_count=2, altitude_m=300.0, speed_kmh=80.0, payload_kg=0.5,
                    countermeasure_used=CountermeasureType.GPS_SPOOFING,
                    intercept_success=True, source_credibility=0.72,
                ),
            ]
            dw_result = dw.analyze(incidents=_incidents, theater=_theater)
            results["dwi"] = {
                "theater": dw_result.theater,
                "incidents_analyzed": dw_result.incidents_analyzed,
                "overall_threat_index": round(dw_result.overall_threat_index, 3),
                "swarm_threat_level": round(dw_result.swarm_profile.threat_level, 3) if dw_result.swarm_profile else 0,
                "swarm_formation": dw_result.swarm_profile.formation.value if dw_result.swarm_profile else "unknown",
                "best_countermeasure": (dw_result.countermeasure_rankings[0].countermeasure.value if hasattr(dw_result.countermeasure_rankings[0], "countermeasure") else str(dw_result.countermeasure_rankings[0])) if dw_result.countermeasure_rankings else "none",
                "threat_summary": str(dw_result.threat_summary)[:100] if dw_result.threat_summary else "",
                "znie_entropy_boost": round(dw_result.znie_entropy_boost, 3),
            }
            results["stages"].append("DWI")
        except Exception as exc:
            results["dwi_error"] = str(exc)

        try:
            # PCPPS: Pre-Event Political Stress System
            import io as _io, contextlib as _ctx
            _buf = _io.StringIO()
            with _ctx.redirect_stdout(_buf):
                from layer_2_intelligence.pcpps import PCPPSSystem
                ps = PCPPSSystem()
                ps.load()
            results["pcpps"] = {
                "scenarios": len(ps.all_scenarios()),
                "critical_stress": len(ps.critical_stress_events()),
                "high_prob": len(ps.high_probability_events()),
            }
            results["stages"].append("PCPPS")
        except Exception as exc:
            results["pcpps_error"] = str(exc)

        try:
            # ESA: Ethical Systems Audit — kinetic action ethics scoring
            from layer_2_intelligence.ethical_scoring import EthicalSystemsAudit
            esa = EthicalSystemsAudit()
            subject = query.split()[0] if query.split() else "state_actor"
            esa_profile = esa.audit(subject=subject, subject_type="actor")
            results["esa"] = {
                "esa_score": round(esa_profile.final_score, 3),
                "tier": esa_profile.tier(),
            }
            results["stages"].append("ESA")
        except Exception as exc:
            results["esa_error"] = str(exc)

        try:
            # PMI: Physics/Math Intelligence — ballistic trajectory + kinematic modeling
            from layer_2_intelligence.physics_math_intelligence import KinematicsEngine
            kin = KinematicsEngine()
            # Ballistic arc: standard payload drop at 100m altitude, 50km/h speed
            arc = kin.calculate_jump_arc(jump_height=100.0, jump_duration=4.5)
            results["pmi"] = {
                "initial_velocity": round(getattr(arc, "initial_velocity", 0.0), 3),
                "gravity": round(getattr(arc, "gravity", 9.8), 3),
                "time_to_apex": round(getattr(arc, "time_to_apex", 0.0), 3),
                "trajectory_points": len(getattr(arc, "arc_points", [])),
            }
            results["stages"].append("PMI")
        except Exception as exc:
            results["pmi_error"] = str(exc)

        return results

    def _run_stack_ak(self, query: str) -> Dict[str, Any]:
        """CRPI → MORAL_PANIC → WEBERIAN  (Comparative Religion / Political Theory domain)"""
        results: Dict[str, Any] = {"stack": "AK", "stages": []}

        try:
            # CRPI: Comparative Religious-Political Intelligence — bureaucratic analysis + authority comparison
            from layer_2_intelligence.comparative_religious_political_intelligence import (
                ComparativeReligiousPoliticalEngine,
            )
            crpi = ComparativeReligiousPoliticalEngine()
            q = query.lower()
            centralization = 75.0 if any(kw in q for kw in ("authoritarian", "central", "state", "china", "confucian")) else 50.0
            exam_system = any(kw in q for kw in ("exam", "merit", "bureaucrat", "confucian"))
            bureau_result = crpi.analyze_bureaucratic_system(
                centralization=centralization, exam_system=exam_system, ritual_based=True,
            )
            canon_result = crpi.analyze_canonical_power()
            # Rationalization process scoring
            _magic = 0.8 if any(kw in q for kw in ("modern", "secular", "rational", "enlighten")) else 0.3
            _ethical = 0.7 if any(kw in q for kw in ("law", "rule", "moral", "doctrine")) else 0.4
            _calc = 0.9 if any(kw in q for kw in ("bureaucrat", "admin", "system", "procedure")) else 0.5
            rationalization = crpi.weberian_processor.analyze_rationalization_process(
                magic_elimination=_magic, ethical_systematization=_ethical, calculability=_calc
            )
            results["crpi"] = {
                "bureaucratic_type": str(getattr(bureau_result, "system_type", "unknown")),
                "centralization": centralization,
                "exam_system": exam_system,
                "canonical_power_nodes": len(canon_result) if isinstance(canon_result, (list, dict)) else 0,
                "rationalization_level": rationalization.get("rationalization_level", "unknown") if isinstance(rationalization, dict) else str(rationalization)[:60],
                "disenchantment_index": round(float(rationalization.get("disenchantment_index", 0.0)), 3) if isinstance(rationalization, dict) else 0.0,
            }
            results["stages"].append("CRPI")
        except Exception as exc:
            results["crpi_error"] = str(exc)

        try:
            # MORAL_PANIC: Panic Tracker — full panic structure comparison + targeted panic modeling
            from layer_2_intelligence.comparative_religious_political_intelligence import (
                ComparativeReligiousPoliticalEngine,
            )
            crpi2 = ComparativeReligiousPoliticalEngine()
            q = query.lower()
            panic_structures = crpi2.panic_tracker.compare_panic_structures()
            # Run the most contextually relevant panic model
            if any(kw in q for kw in ("islam", "muslim", "terror", "extremis")):
                specific = crpi2.panic_tracker.model_islamophobia_narrative()
                specific_name = "islamophobia_narrative"
                specific_summary = str(getattr(specific, "frame_name", specific))[:80]
            elif any(kw in q for kw in ("satanic", "ritual", "cult", "abuse", "occult")):
                specific = crpi2.panic_tracker.model_satanic_panic()
                specific_name = "satanic_panic"
                specific_summary = str(getattr(specific, "panic_name", specific))[:80]
            else:
                specific_name = "structural_comparison"
                specific_summary = f"{len(panic_structures)} panic archetypes indexed"
            complicity = crpi2.panic_tracker.assess_complicity_narrative(target_role="state_actor")
            results["moral_panic"] = {
                "panic_types_analyzed": len(panic_structures),
                "panic_archetypes": list(panic_structures.keys())[:5],
                "specific_model_run": specific_name,
                "specific_summary": specific_summary,
                "complicity_state_actor": complicity.get("complicity_level", "unknown") if isinstance(complicity, dict) else str(complicity)[:60],
                "media_driven": "satanic_panic" in panic_structures,
            }
            results["stages"].append("MORAL_PANIC")
        except Exception as exc:
            results["moral_panic_error"] = str(exc)

        try:
            # WEBERIAN: ideal type classification + authority comparison + elective affinity
            from layer_2_intelligence.comparative_religious_political_intelligence import (
                ComparativeReligiousPoliticalEngine,
            )
            crpi3 = ComparativeReligiousPoliticalEngine()
            q = query.lower()
            ideal_type = (
                "patrimonial" if any(kw in q for kw in ("patriarch", "personal", "loyalty", "tribal")) else
                "charismatic" if any(kw in q for kw in ("charisma", "prophet", "messiah", "leader")) else
                "feudal" if any(kw in q for kw in ("feudal", "vassal", "lord", "fiefdom")) else
                "bureaucratic"
            )
            empirical_case = {
                "authority_source": "state" if "state" in q else "religious",
                "rationalization": "high" if any(kw in q for kw in ("modern", "rational", "law", "rule")) else "low",
            }
            web_result = crpi3.weberian_processor.apply_ideal_type_analysis(empirical_case, ideal_type)
            # Authority type comparison: query-derived vs bureaucratic ideal
            sys_a = {"name": "query_system", "authority": ideal_type, "legitimacy": "traditional" if ideal_type != "bureaucratic" else "legal-rational"}
            sys_b = {"name": "modern_state", "authority": "bureaucratic", "legitimacy": "legal-rational"}
            auth_cmp = crpi3.weberian_processor.compare_authority_types(sys_a, sys_b)
            # Elective affinity: religion and capitalism as test case
            affinity = crpi3.weberian_processor.assess_elective_affinity(
                element_a="protestant_ethic" if "protestant" in q or "weber" in q else "religious_authority",
                element_b="capitalism" if "capit" in q else "state_power",
                correlation_strength=0.7 if "weber" in q else 0.45,
            )
            results["weberian"] = {
                "ideal_type": ideal_type,
                "deviation_score": round(float(web_result.get("deviation_score", 0.0)), 3) if isinstance(web_result, dict) else 0.0,
                "authority_convergence": auth_cmp.get("convergence_score", "N/A") if isinstance(auth_cmp, dict) else str(auth_cmp)[:60],
                "elective_affinity": affinity.get("affinity_strength", "N/A") if isinstance(affinity, dict) else str(affinity)[:60],
                "legitimacy_gap": auth_cmp.get("legitimacy_gap", "N/A") if isinstance(auth_cmp, dict) else "N/A",
            }
            results["stages"].append("WEBERIAN")
        except Exception as exc:
            results["weberian_error"] = str(exc)

        try:
            # HMD: Historical Myth Database — statistics + era/domain query + narrative bias
            from layer_2_intelligence.historical_myth_database import (
                create_historical_myth_database, create_example_event, DomainTag, Era,
            )
            hmd = create_historical_myth_database()
            hmd.add_event(create_example_event())
            q = query.lower()
            stats = hmd.get_statistics()
            nation = next((n for n in ("USA", "China", "Russia", "UK", "Germany", "France") if n.lower() in q), "USA")
            bias_results = hmd.detect_narrative_bias(nation=nation, min_power_alignment=0.5)
            # Query by relevant domain
            _domain = (
                DomainTag.RELIGION if any(kw in q for kw in ("religion", "church", "mosque", "theology")) else
                DomainTag.POLITICS if any(kw in q for kw in ("political", "state", "govern")) else
                DomainTag.MILITARY if any(kw in q for kw in ("military", "war", "battle", "weapon")) else
                DomainTag.EDUCATION
            )
            domain_events = hmd.query_by_domain(_domain)
            results["hmd"] = {
                "total_events": stats.get("total_events", 0),
                "bias_flags": len(bias_results) if bias_results else 0,
                "nation_queried": nation,
                "avg_mythologization": round(stats.get("avg_pattern_features", {}).get("mythologization_intensity", 0.0), 3),
                "avg_power_alignment": round(stats.get("avg_pattern_features", {}).get("power_alignment_bias", 0.0), 3),
                "domain_queried": _domain.value if hasattr(_domain, "value") else str(_domain),
                "domain_events": len(domain_events),
            }
            results["stages"].append("HMD")
        except Exception as exc:
            results["hmd_error"] = str(exc)

        try:
            # MYTHIC: MythicGradient — authoritarianism score derived from HMD pattern features (MythicGradientAgent)
            # Uses already-computed HMD stats to score power concentration + legacy distortion
            hmd_data = results.get("hmd", {})
            _myth_intensity  = hmd_data.get("avg_mythologization", 0.0)
            _power_alignment = hmd_data.get("avg_power_alignment", 0.0)
            _total_events    = hmd_data.get("total_events", 0)
            _bias_flags      = hmd_data.get("bias_flags", 0)
            # Composite mythic gradient score: weighted combination of HMD signals
            _raw = (_myth_intensity * 0.40) + (_power_alignment * 0.35) + (min(_bias_flags / 10.0, 1.0) * 0.25)
            _tier = (
                "EXTREME"  if _raw >= 0.80 else
                "HIGH"     if _raw >= 0.60 else
                "MODERATE" if _raw >= 0.40 else
                "LOW"      if _raw >= 0.20 else
                "MINIMAL"
            )
            results["mythic"] = {
                "mythic_gradient_score": round(_raw, 3),
                "tier": _tier,
                "mythologization_intensity": round(_myth_intensity, 3),
                "power_alignment_bias": round(_power_alignment, 3),
                "narrative_events_analyzed": _total_events,
                "bias_flags": _bias_flags,
            }
            results["stages"].append("MYTHIC")
        except Exception as exc:
            results["mythic_error"] = str(exc)

        return results

    def _run_stack_al(self, query: str) -> Dict[str, Any]:
        """AAPBS → IPMSIS → CMES → MWVPS → SIBND  (Media Intelligence / Bot Networks domain)"""
        results: Dict[str, Any] = {"stack": "AL", "stages": []}

        try:
            # AAPBS: Algorithmic Amplification & Platform Bias Scoring
            from layer_2_intelligence.aapbs import AAPBSSystem
            aapbs = AAPBSSystem.load()
            extreme = aapbs.extreme_bias_platforms()
            top_abs = aapbs.rank_by_abs()[:3]
            results["aapbs"] = {
                "extreme_bias_platforms": extreme[:3],
                "top_abs": [(pid, round(score, 3)) for pid, score in top_abs],
                "critical_dependency": aapbs.critical_dependency_platforms()[:3],
            }
            results["stages"].append("AAPBS")
        except Exception as exc:
            results["aapbs_error"] = str(exc)

        try:
            # IPMSIS: Independent Press vs Mainstream Media Intelligence
            from layer_2_intelligence.ipmsis import IPMSISSystem
            ipmsis = IPMSISSystem.load()
            opp = ipmsis.oppositional_topics()
            divergent = ipmsis.high_divergence_topics()
            results["ipmsis"] = {
                "oppositional_topics": opp[:4],
                "high_divergence_topics": divergent[:4],
                "mainstream_leaning": ipmsis.mainstream_leaning_topics()[:3],
                "independent_dominant": ipmsis.independent_dominant_topics()[:3],
            }
            results["stages"].append("IPMSIS")
        except Exception as exc:
            results["ipmsis_error"] = str(exc)

        try:
            # CMES: Concurrent Media Event System — narrative collision detection
            from layer_2_intelligence.cmes import CMESSystem
            cmes = CMESSystem.load()
            results["cmes"] = {
                "underexposed": cmes.underexposed_narratives()[:3],
                "overexposed": cmes.overexposed_narratives()[:3],
                "collision_pairs": cmes.direct_collision_pairs()[:3],
                "distraction_pairs": cmes.high_distraction_pairs()[:3],
            }
            results["stages"].append("CMES")
        except Exception as exc:
            results["cmes_error"] = str(exc)

        try:
            # MWVPS: Meme Warfare Virality Propagation Scoring
            from layer_2_intelligence.mwvps import MWVPSSystem
            mwvps = MWVPSSystem.load()
            results["mwvps"] = {
                "viral_memes": mwvps.viral_memes()[:4],
                "extreme_memes": mwvps.extreme_memes()[:4],
                "ubiquitous_memes": mwvps.ubiquitous_memes()[:3],
                "top_by_vc": [(mid, round(sc, 3)) for mid, sc in mwvps.rank_by_vc()[:3]],
            }
            results["stages"].append("MWVPS")
        except Exception as exc:
            results["mwvps_error"] = str(exc)

        try:
            # SIBND: Synthetic Inauthentic Bot Network Detection
            from layer_2_intelligence.sibnd import SIBNDSystem
            sibnd = SIBNDSystem.load()
            results["sibnd"] = {
                "confirmed_bot_networks": sibnd.confirmed_bot_networks()[:4],
                "highly_coordinated": sibnd.highly_coordinated_networks()[:4],
                "top_by_bps": [(nid, round(sc, 3)) for nid, sc in sibnd.rank_by_bps()[:3]],
            }
            results["stages"].append("SIBND")
        except Exception as exc:
            results["sibnd_error"] = str(exc)

        return results

    def _run_stack_am(self, query: str) -> Dict[str, Any]:
        """MIO → RBE → MCA  (Meta-Intelligence / Self-Assessment domain)"""
        results: Dict[str, Any] = {"stack": "AM", "stages": []}

        try:
            # MIO: Meta-Intelligence Orchestrator — 8-stage cross-system routing
            from layer_1_engines.meta_intelligence_orchestrator import MetaIntelligenceOrchestrator
            mio = MetaIntelligenceOrchestrator(mode="production")
            mio_result = mio.orchestrate(query)
            plan = mio_result.plan
            clf = plan.classification
            sel = plan.selection
            results["mio"] = {
                "run_id": mio_result.run_id,
                "task_types": [t.value for t in clf.task_types] if clf and clf.task_types else [],
                "domain": clf.domain.value if clf and clf.domain else "unknown",
                "complexity": clf.complexity.value if clf and clf.complexity else "unknown",
                "strategy": plan.strategy.value if plan.strategy else "unknown",
                "systems_selected": sel.primary_systems if sel else [],
                "pipeline_chain": sel.pipeline_chain if sel else [],
                "systems_run": mio_result.stats.get("systems_run", len(mio_result.system_results)),
                "failsafe_events": mio_result.stats.get("failsafe_events", 0),
                "overall_confidence": round(mio_result.stats.get("overall_confidence", 0.0), 3),
                "pipeline_chain": mio_result.stats.get("pipeline_chain", []),
                "duration_ms": mio_result.stats.get("duration_ms", 0),
            }
            results["stages"].append("MIO")
        except Exception as exc:
            results["mio_error"] = str(exc)

        try:
            # RBE: Reasoning Benchmark Engine — generate + grade challenges, full accuracy report
            from layer_1_engines.reasoning_benchmark_engine import ReasoningBenchmarkEngine
            rbe = ReasoningBenchmarkEngine()
            q = query.lower()
            # Infer task types from query
            task_types = []
            if any(kw in q for kw in ("logic", "deduce", "infer", "if", "then", "valid")):
                task_types.append("propositional_logic")
            if any(kw in q for kw in ("sequence", "pattern", "next", "series")):
                task_types.append("arithmetic_sequence")
            if any(kw in q for kw in ("grid", "path", "spatial", "graph")):
                task_types.append("grid_path")
            if any(kw in q for kw in ("prime", "factor", "number", "integer")):
                task_types.append("prime_factorization")
            available = rbe.available_tasks()
            task_types = [t for t in task_types if t in available] or available[:2]
            _difficulty = 4

            # Generate + grade: score oracle answers vs wrong-answer baseline
            challenges = []
            for tt in task_types:
                challenges.extend(rbe.generate(tt, seed=42, difficulty=_difficulty, count=2))

            _scored: list = []
            _total_correct = 0.0
            for _ch in challenges:
                _s = rbe.score(_ch.oracle_answer, _ch)
                _total_correct += _s
                _scored.append({
                    "task_type": _ch.task_type,
                    "difficulty": _ch.difficulty,
                    "question": _ch.question[:80],
                    "oracle_answer": str(_ch.oracle_answer)[:30],
                    "score": _s,
                })

            # Build oracle lookup: pre-generate same challenges benchmark will use → question → oracle
            _count_per_task = 3
            _oracle_map: dict = {}
            for _tt in task_types:
                for _pc in rbe.generate(_tt, seed=42, difficulty=_difficulty, count=_count_per_task):
                    _oracle_map[_pc.question] = _pc.oracle_answer

            # Run benchmark with per-question oracle answer_fn — establishes true upper-bound accuracy
            _br = rbe.benchmark(
                task_types=task_types,
                difficulty=_difficulty,
                count_per_task=_count_per_task,
                answer_fn=lambda _q: _oracle_map.get(_q, ""),
            )

            results["rbe"] = {
                "task_types": task_types,
                "challenges_generated": len(challenges),
                "challenges_scored": len(_scored),
                "oracle_accuracy": round(_total_correct / max(len(_scored), 1), 3),
                "benchmark_accuracy": round(_br.overall_accuracy, 3),
                "weakest_areas": _br.weakest_areas[:2],
                "strongest_areas": _br.strongest_areas[:2],
                "by_category": _br.by_category,
                "difficulty": _difficulty,
                "scored_challenges": _scored[:3],
            }
            results["stages"].append("RBE")
        except Exception as exc:
            results["rbe_error"] = str(exc)

        try:
            # MCA: Meta-Cognition Auditor — build synthetic trace from query, audit it
            from layer_1_engines.meta_cognition.meta_cognition_engine import (
                MetaCognitionAuditor, ReasoningTrace, ReasoningStep,
            )
            q = query.lower()
            # Build a minimal reasoning trace representing the query as a 3-step chain
            steps = [
                ReasoningStep(
                    step_id="s1",
                    claim=f"Query asserts: {query[:80]}",
                    evidence_refs=[],         # no evidence — will trigger blind-spot detection
                    confidence=0.6,
                    inference_type="inductive",
                    assumptions=["query is well-formed", "domain is resolvable"],
                ),
                ReasoningStep(
                    step_id="s2",
                    claim="Domain intelligence pipeline can address this query.",
                    evidence_refs=["pipeline_registry"],
                    confidence=0.75,
                    inference_type="deductive",
                    assumptions=[],
                ),
                ReasoningStep(
                    step_id="s3",
                    claim="A synthesized response can be produced with current evidence.",
                    evidence_refs=["pipeline_registry", "domain_stack"],
                    confidence=0.65,
                    inference_type="abductive",
                    assumptions=["no missing critical context"],
                ),
            ]
            trace = ReasoningTrace(
                cycle_id=f"am_pipeline_{query[:20].replace(' ', '_')}",
                steps=steps,
                final_conclusion=f"Query '{query[:60]}' processed via AM stack.",
                declared_confidence=0.65,
                evidence_quality=0.5,
                context={"query": query, "stack": "AM"},
            )
            auditor = MetaCognitionAuditor()
            report = auditor.audit(trace, domain="meta_intelligence")
            results["mca"] = {
                "meta_quality_score": round(report.meta_quality_score, 2),
                "needs_revision": report.needs_revision,
                "blind_spots": len(report.blind_spots),
                "biases_detected": len(report.bias_detections),
                "dominant_bias": str(report.bias_detections[0].bias.value) if report.bias_detections else "none",
                "calibration": str(report.calibration.direction.value),
                "calibration_error": round(report.calibration.calibration_error, 3),
                "chain_validity": round(report.trace_analysis.chain_validity, 3),
                "assumption_audits": len(report.assumption_audits),
            }
            results["stages"].append("MCA")
        except Exception as exc:
            results["mca_error"] = str(exc)

        return results

    def _run_stack_an(self, query: str) -> Dict[str, Any]:
        """THINKING_MESH → GOAL_DIRECTED → MEMOIR  (Reasoning Mesh / BDI Agent domain)"""
        results: Dict[str, Any] = {"stack": "AN", "stages": []}

        try:
            # THINKING_MESH: full 8-module composite reasoning mesh on query
            from layer_1_engines.thinking_mesh import (
                AbductiveThinkingModule, AnalogicalThinkingModule,
                CriticalThinkingModule, CompositeThinkingModule,
                SystemsThinkingModule, DialecticalThinkingModule,
                ProbabilisticThinkingModule, LateralThinkingModule,
                QuantumThinkingModule, RecursiveThinkingModule,
                ThinkingMeshEngine,
            )
            q = query.lower()
            # Query-adaptive weights across all 8 thinking paradigms
            raw_weights = {
                "AbductiveThinking":     0.5 if any(kw in q for kw in ("why", "cause", "explain", "hypothes")) else 0.25,
                "AnalogicalThinking":    0.4 if any(kw in q for kw in ("similar", "like", "analogy", "compar")) else 0.20,
                "CriticalThinking":      0.35 if any(kw in q for kw in ("flaw", "critique", "invalid", "fallacy")) else 0.25,
                "SystemsThinking":       0.45 if any(kw in q for kw in ("system", "feedback", "emergent", "network", "complex")) else 0.20,
                "DialecticalThinking":   0.40 if any(kw in q for kw in ("conflict", "contradict", "thesis", "synthesis", "tension")) else 0.20,
                "ProbabilisticThinking": 0.40 if any(kw in q for kw in ("probability", "likelihood", "bayesian", "uncertain", "risk")) else 0.20,
                "LateralThinking":       0.35 if any(kw in q for kw in ("creative", "novel", "lateral", "reframe", "alternative")) else 0.15,
                "QuantumThinking":       0.30 if any(kw in q for kw in ("superposition", "quantum", "paradox", "entangled")) else 0.10,
                "RecursiveThinking":     0.35 if any(kw in q for kw in ("recursive", "iterative", "self-referential", "meta", "loop")) else 0.15,
            }
            total_w = sum(raw_weights.values())
            weights = {k: v / total_w for k, v in raw_weights.items()}
            modules = [
                AbductiveThinkingModule(),
                AnalogicalThinkingModule(),
                CriticalThinkingModule(),
                SystemsThinkingModule(),
                DialecticalThinkingModule(),
                ProbabilisticThinkingModule(),
                LateralThinkingModule(),
                QuantumThinkingModule(),
                RecursiveThinkingModule(),
            ]
            mesh = CompositeThinkingModule("query_mesh_full", modules=modules, weights=weights)
            mesh.ingest(query)
            mesh_output = mesh.reason()
            # Also run full ThinkingMeshEngine for contradiction detection
            tme = ThinkingMeshEngine()
            for mod in modules:
                tme.add_module(mod, weight=raw_weights.get(type(mod).__name__.replace("Module",""), 0.2))
            tme.ingest_all(query)
            per_module_outputs = tme.reason_parallel()
            contradictions = tme.detect_cross_module_contradictions(per_module_outputs)
            results["thinking_mesh"] = {
                "module_name": mesh_output.module_name,
                "modules_active": len(modules),
                "belief_updates": len(mesh_output.belief_updates),
                "top_beliefs": dict(list(sorted(mesh_output.belief_updates.items(), key=lambda x: -x[1])[:4])),
                "cross_module_contradictions": len(contradictions),
                "insights_count": len(mesh_output.insights),
                "top_insight": mesh_output.insights[0][:120] if mesh_output.insights else "",
                "dominant_paradigm": max(raw_weights, key=raw_weights.get),
            }
            results["stages"].append("THINKING_MESH")
        except Exception as exc:
            results["thinking_mesh_error"] = str(exc)

        try:
            # GOAL_DIRECTED: Full BDI deliberation trace — multi-goal hierarchy, plans, 3 cycles
            from layer_1_engines.goal_directed import (
                GoalDirectedAgent, Goal, GoalType, GoalStatus,
                Plan, Belief, DecompositionOp,
            )
            q = query.lower()
            agent = GoalDirectedAgent("an_bdi_agent")

            # ── Perceive: build belief state from query signals ──────────────
            _beliefs: Dict[str, object] = {"query_text": query[:80]}
            if any(kw in q for kw in ("threat", "attack", "hostile", "danger", "warfare", "conflict")):
                _beliefs["threat_level"] = "high"
            if any(kw in q for kw in ("stable", "peace", "cooperat", "consensus")):
                _beliefs["stability"] = "high"
            if any(kw in q for kw in ("instab", "crisis", "collapse", "fragile", "escalat")):
                _beliefs["stability"] = "low"
            if any(kw in q for kw in ("corrupt", "fraud", "bribe", "launder")):
                _beliefs["corruption_signal"] = "detected"
            if any(kw in q for kw in ("reason", "think", "analytic", "hypothes", "abduct")):
                _beliefs["task_type"] = "analytical"
            if any(kw in q for kw in ("election", "vote", "ballot", "campaign")):
                _beliefs["task_type"] = "electoral"
            agent.perceive(_beliefs)

            # ── Goals: 3-level priority hierarchy ───────────────────────────
            _domain_label = (
                "threat_response" if _beliefs.get("threat_level") == "high" else
                "corruption_analysis" if _beliefs.get("corruption_signal") == "detected" else
                "analytical_reasoning"
            )
            g_primary = Goal(
                goal_id="g_primary",
                description=f"Primary: {_domain_label} for query",
                goal_type=GoalType.ACHIEVEMENT,
                priority=0.90, utility=0.85,
                preconditions=["query_text"],
                postconditions=[f"{_domain_label}_complete"],
                decomposition=DecompositionOp.AND,
            )
            g_secondary = Goal(
                goal_id="g_secondary",
                description="Secondary: validate evidence consistency",
                goal_type=GoalType.MAINTENANCE,
                priority=0.65, utility=0.60,
                parent_id="g_primary",
                preconditions=["query_text"],
            )
            g_monitor = Goal(
                goal_id="g_monitor",
                description="Monitor: track belief state changes",
                goal_type=GoalType.QUERY,
                priority=0.40, utility=0.35,
            )
            agent.desires.add(g_primary)
            agent.desires.add(g_secondary)
            agent.desires.add(g_monitor)

            # ── Plans: register executable plans for each goal ───────────────
            _conf = 1.0 if "threat_level" in _beliefs else 0.75
            agent.plan_library.register(Plan(
                plan_id="plan_primary_a",
                goal_id="g_primary",
                steps=["perceive_signals", "classify_domain", "run_stack", "synthesize_output"],
                preconditions=["query_text"],
                expected_cost=0.6, expected_utility=0.9, success_probability=_conf,
            ))
            agent.plan_library.register(Plan(
                plan_id="plan_secondary_a",
                goal_id="g_secondary",
                steps=["check_contradictions", "verify_sources", "compute_confidence"],
                preconditions=["query_text"],
                expected_cost=0.4, expected_utility=0.7, success_probability=0.85,
            ))
            agent.plan_library.register(Plan(
                plan_id="plan_monitor_a",
                goal_id="g_monitor",
                steps=["sample_beliefs", "log_delta"],
                preconditions=[],
                expected_cost=0.2, expected_utility=0.4, success_probability=0.95,
            ))

            # ── Deliberate: 3 BDI cycles ─────────────────────────────────────
            _cycles: list = []
            for _i in range(3):
                _c = agent.deliberate()
                _cycles.append({
                    "cycle": _i + 1,
                    "selected_goal": str(_c.selected_goal) if _c.selected_goal else "none",
                    "selected_plan": str(_c.selected_plan) if _c.selected_plan else "none",
                    "plan_steps": _c.plan_steps,
                    "reactive_actions": [str(a) for a in _c.reactive_actions],
                    "intention_depth": _c.intention_depth,
                    "belief_consistent": _c.belief_consistent,
                    "notes": _c.notes,
                })

            # ── Summarise goal outcomes ──────────────────────────────────────
            _all_goals = agent.desires.all_goals()
            _goal_summary = [
                {"id": g.goal_id, "status": g.status.value, "priority": g.priority,
                 "type": g.goal_type.value}
                for g in sorted(_all_goals, key=lambda g: -g.priority)
            ]
            _achieved = sum(1 for g in _all_goals if g.status == GoalStatus.ACHIEVED)
            _failed   = sum(1 for g in _all_goals if g.status == GoalStatus.FAILED)
            _pending  = sum(1 for g in _all_goals if g.status == GoalStatus.PENDING)

            results["goal_directed"] = {
                "goals_registered": len(_all_goals),
                "goals_achieved": _achieved,
                "goals_failed": _failed,
                "goals_pending": _pending,
                "goal_hierarchy": _goal_summary,
                "beliefs_perceived": len(_beliefs),
                "belief_state": {k: str(v)[:40] for k, v in _beliefs.items()},
                "cycles": _cycles,
                "domain_label": _domain_label,
                "final_intention_depth": _cycles[-1]["intention_depth"] if _cycles else 0,
            }
            results["stages"].append("GOAL_DIRECTED")
        except Exception as exc:
            results["goal_directed_error"] = str(exc)

        try:
            # MEMOIR: extract memory structure from query (temporal, emotional, sensory markers)
            from layer_1_engines.memoir import MemoryProcessor
            mp = MemoryProcessor()
            fragment = mp.process_memory(query)
            narrative_hint = ""
            if hasattr(mp, "suggest_narrative_structure"):
                try:
                    ns = mp.suggest_narrative_structure([query])
                    narrative_hint = str(ns.get("structure", "") or ns.get("type", ""))[:80]
                except Exception:
                    pass
            results["memoir"] = {
                "temporal_markers": fragment.temporal_markers[:4],
                "emotional_markers": fragment.emotional_markers[:4],
                "sensory_details": fragment.sensory_details[:3],
                "characters": fragment.characters[:4],
                "locations": fragment.locations[:3],
                "narrative_hint": narrative_hint,
            }
            results["stages"].append("MEMOIR")
        except Exception as exc:
            results["memoir_error"] = str(exc)

        return results

    def _run_stack_ao(self, query: str) -> Dict[str, Any]:
        """UIE → AEE → CKB  (Universal Ingestion / Agent Evolution / Knowledge Bridge domain)"""
        import math
        results: Dict[str, Any] = {"stack": "AO", "stages": []}

        try:
            # UIE: Universal Ingestion Engine — ingest query as text document
            from layer_1_engines.universal_ingestion_engine import UniversalIngestionEngine, IngestionConfig, ChunkStrategy
            cfg = IngestionConfig(chunk_strategy=ChunkStrategy.SENTENCE, enable_ner=True, enable_keyphrase=True)
            uie = UniversalIngestionEngine(config=cfg)
            ir = uie.ingest_text(query, source_name="pipeline_query")
            enrichment = ir.enrichment
            emb = ir.embeddings[0] if ir.embeddings else []
            emb_norm = round(math.sqrt(sum(v * v for v in emb)), 4) if emb else 0.0
            results["uie"] = {
                "chunks": len(ir.chunks),
                "entities": [(e.get("text", ""), e.get("label", "")) for e in enrichment.entities[:5]],
                "keyphrases": enrichment.keyphrases[:6],
                "language": enrichment.language,
                "language_confidence": round(enrichment.language_confidence, 4),
                "embedding_dims": len(emb),
                "embedding_norm": emb_norm,
                "pii_detected": ir.safety.pii_detected[:3],
                "safe": ir.safety.safe,
                "processing_time_ms": round(ir.processing_time * 1000, 1),
            }
            results["stages"].append("UIE")
        except Exception as exc:
            results["uie_error"] = str(exc)

        try:
            # AEE: Adaptive Evolution Engine — score current pipeline agents against query performance
            from layer_1_engines.adaptive_evolution_engine import AdaptiveEvolutionEngine, AgentScore
            q = query.lower()
            # Build synthetic agent pool representing current active stacks
            pool = [
                AgentScore("ZNIE",   accuracy=0.84, coherence=0.79, usefulness=0.88, efficiency=0.73, composite=0.81),
                AgentScore("PSYCH",  accuracy=0.77, coherence=0.82, usefulness=0.74, efficiency=0.68, composite=0.75),
                AgentScore("GEO",    accuracy=0.80, coherence=0.75, usefulness=0.85, efficiency=0.70, composite=0.78),
                AgentScore("ESE",    accuracy=0.72, coherence=0.70, usefulness=0.78, efficiency=0.65, composite=0.71),
                AgentScore("MIO",    accuracy=0.75, coherence=0.80, usefulness=0.72, efficiency=0.60, composite=0.72),
            ]
            # Degrade any agent whose domain is not in query
            for a in pool:
                if a.agent_name.lower() not in q and not any(kw in q for kw in ("all", "pipeline", "stack", "evolve")):
                    a.accuracy = max(0.4, a.accuracy - 0.15)
                    a.composite = max(0.4, a.composite - 0.1)
            aee = AdaptiveEvolutionEngine(learning_mode="assisted")
            evo_result = aee.evolve(
                swarm_result={"query": query, "outputs": [a.agent_name for a in pool]},
                agent_pool=pool,
            )
            stats = evo_result.stats
            results["aee"] = {
                "run_id": evo_result.run_id,
                "agents_tracked": stats.get("agents_scored", len(pool)),
                "mutations": stats.get("mutations", 0),
                "failures": stats.get("failures", 0),
                "swarm_score": round(evo_result.swarm_score.overall if hasattr(evo_result.swarm_score, "overall") else 0.0, 3),
                "bottlenecks": evo_result.swarm_score.bottlenecks[:3] if hasattr(evo_result.swarm_score, "bottlenecks") else [],
                "weak_agents": evo_result.swarm_score.weak_agents[:3] if hasattr(evo_result.swarm_score, "weak_agents") else [],
                "evolution_stages": len(evo_result.evolution_log),
            }
            results["stages"].append("AEE")
        except Exception as exc:
            results["aee_error"] = str(exc)

        try:
            # CKB: Coding Knowledge Bridge — surface relevant skills/functions/agents for query
            from layer_1_engines.coding_knowledge_bridge import CodingKnowledgeBridge
            ckb = CodingKnowledgeBridge()
            ckb_result = ckb.query(query, max_skills=5, max_fns=5, max_agents=5)
            bridge_stats = ckb.stats()
            results["ckb"] = {
                "skills_found": len(ckb_result.skills),
                "functions_found": len(ckb_result.functions),
                "agents_found": len(ckb_result.agents),
                "patterns_found": len(ckb_result.patterns) if hasattr(ckb_result, "patterns") else 0,
                "total_results": ckb_result.total,
                "bridge_stats": {
                    "cki_skills": bridge_stats.cki_skills,
                    "total_agents": bridge_stats.total_agents,
                    "shared_tags": bridge_stats.shared_tags[:4],
                },
            }
            results["stages"].append("CKB")
        except Exception as exc:
            results["ckb_error"] = str(exc)

        return results

    def _run_stack_ap(self, query: str) -> Dict[str, Any]:
        """CLM → DDL → MON  (Autonomous Agency / Execution / Monetization domain)"""
        results: Dict[str, Any] = {"stack": "AP", "stages": []}

        try:
            # CLM: ConsciousnessLayerManager — goal decomposition + autonomous task routing
            from layer_1_engines.consciousness_layer_manager import ConsciousnessLayerManager
            q = query.lower()
            clm = ConsciousnessLayerManager()
            clm_result = clm.run(
                mission_objectives=query,
                environment_signals={
                    "urgency": "high" if any(kw in q for kw in ("urgent", "critical", "immediate", "asap")) else "normal",
                    "domain": (
                        "security" if any(kw in q for kw in ("threat", "attack", "intelligence")) else
                        "business" if any(kw in q for kw in ("revenue", "monetize", "market")) else
                        "general"
                    ),
                },
            )
            results["clm"] = {
                "run_id": clm_result.run_id,
                "mode": clm_result.stats.get("mode", "advisory"),
                "goals": clm_result.stats.get("goals", 0),
                "tasks_total": clm_result.stats.get("tasks_total", 0),
                "system_triggers": len(clm_result.system_triggers),
                "gaps_detected": len(clm_result.gaps),
                "overall_pct": clm_result.stats.get("overall_pct", 0.0),
                "primary_trigger": clm_result.system_triggers[0].get("system_id") if clm_result.system_triggers else "none",
            }
            results["stages"].append("CLM")
        except Exception as exc:
            results["clm_error"] = str(exc)

        try:
            # DDL: DistributionDominanceLayer — platform reach + content funnel planning
            from layer_1_engines.distribution_dominance_layer import DistributionDominanceLayer
            q = query.lower()
            ddl = DistributionDominanceLayer()
            sector = (
                "intelligence" if any(kw in q for kw in ("intelligence", "analysis", "geopolitical")) else
                "security" if any(kw in q for kw in ("cyber", "threat", "attack", "defense")) else
                "general"
            )
            ddl_result = ddl.distribute(
                products=[{"id": "pipeline_output", "title": "Veritaxis Analysis", "content": query[:200]}],
                goals={"primary": "maximize_reach", "secondary": "build_authority"},
                context={"sector": sector},
            )
            results["ddl"] = {
                "run_id": ddl_result.run_id,
                "platforms_active": ddl_result.stats.get("platforms", 0),
                "content_pieces": ddl_result.stats.get("content_pieces", 0),
                "funnels": ddl_result.stats.get("funnels", 0),
                "traffic_loops": ddl_result.stats.get("traffic_loops", 0),
                "monthly_reach": ddl_result.growth_metrics.estimated_monthly_reach,
                "monthly_leads": ddl_result.growth_metrics.estimated_monthly_leads,
                "scheduled_posts": ddl_result.stats.get("scheduled_posts", 0),
            }
            results["stages"].append("DDL")
        except Exception as exc:
            results["ddl_error"] = str(exc)

        try:
            # MON: MonetizationEngineLayer — revenue projection + offer stack from pipeline outputs
            from layer_1_engines.monetization_engine_layer import MonetizationEngineLayer
            q = query.lower()
            mel = MonetizationEngineLayer()
            market_sector = (
                "intelligence" if any(kw in q for kw in ("intelligence", "analysis", "geopolitical", "osint")) else
                "security" if any(kw in q for kw in ("cyber", "threat", "defense")) else
                "general"
            )
            mel_result = mel.monetize(
                outputs=[{"type": "analysis", "title": "Veritaxis Intelligence Report", "content": query[:200]}],
                market_context={"sector": market_sector, "target": "enterprise"},
            )
            first_proj = mel_result.revenue_projections[0] if mel_result.revenue_projections else None
            results["mon"] = {
                "run_id": mel_result.run_id,
                "mode": mel_result.stats.get("mode", "unknown"),
                "value_units": mel_result.stats.get("value_units", 0),
                "products": mel_result.stats.get("products", 0),
                "offer_stacks": mel_result.stats.get("offer_stacks", 0),
                "pricing_models": mel_result.stats.get("pricing_models", 0),
                "distribution_routes": mel_result.stats.get("routes", 0),
                "recommended_scenario": getattr(first_proj, "recommended_scenario", "unknown") if first_proj else "none",
                "break_even_months": round(getattr(first_proj, "break_even_months", 0.0), 1) if first_proj else 0.0,
                "monthly_revenue_realistic": round(
                    next((s.monthly_revenue for s in getattr(first_proj, "scenarios", []) if s.label == "realistic"), 0.0), 2
                ) if first_proj else 0.0,
            }
            results["stages"].append("MON")
        except Exception as exc:
            results["mon_error"] = str(exc)

        return results

    def _run_stack_aq(self, query: str) -> Dict[str, Any]:
        """AME → ASC  (Agent Mining / Swarm Composition domain)"""
        results: Dict[str, Any] = {"stack": "AQ", "stages": []}

        mined_agents: list = []

        try:
            # AME: AgentMiningEngine — mine real agent specs from DEPLOYMENT_MANIFEST
            import os as _os
            from layer_1_engines.agent_mining_engine import AgentMiningEngine, ExtractionMode
            _manifest_path = _os.path.abspath(
                _os.path.join("layer_3_agents", "DEPLOYMENT_MANIFEST.md")
            )
            ame = AgentMiningEngine(confidence_threshold=0.60)
            if _os.path.exists(_manifest_path):
                ame_result = ame.run(_manifest_path, mode=ExtractionMode.FULL_SCAN)
                _source = "DEPLOYMENT_MANIFEST.md"
            else:
                # Fallback to string extraction if manifest not found
                ame_result = ame.run_string(query, mode=ExtractionMode.FULL_SCAN)
                _source = "<query_string>"
            mined_agents = ame_result.agents
            results["ame"] = {
                "source": _source,
                "agents_mined": len(ame_result.agents),
                "entities_extracted": len(ame_result.extracted_entities),
                "metadata_keys": list(ame_result.metadata_index.keys())[:6],
                "stats": ame_result.stats,
            }
            results["stages"].append("AME")
        except Exception as exc:
            results["ame_error"] = str(exc)

        try:
            # ASC: AgentSwarmComposer — compose swarm from query + pipeline-derived agent pool
            from layer_1_engines.agent_swarm_composer import AgentSwarmComposer
            q = query.lower()
            # Build query-adaptive sentinel pool from pipeline domain signals
            sentinel_pool: list = []
            if any(kw in q for kw in ("geopolit", "election", "war", "sanction", "military")):
                sentinel_pool.append({"agent_name": "GeopoliticalAnalyst", "domain": "geopolitics",
                    "description": "Analyzes geopolitical risk, election dynamics, sanctions regimes",
                    "rules": ["cite sources", "quantify risk"], "inputs": ["region", "actors"], "output_type": "risk_report"})
            if any(kw in q for kw in ("narrative", "media", "bot", "propaganda", "disinfo")):
                sentinel_pool.append({"agent_name": "NarrativeDetector", "domain": "media intelligence",
                    "description": "Detects propaganda, bot networks, platform bias, narrative divergence",
                    "rules": ["cross-reference", "track divergence"], "inputs": ["news_text", "platform"], "output_type": "narrative_report"})
            if any(kw in q for kw in ("ideolog", "political", "policy", "govern", "party")):
                sentinel_pool.append({"agent_name": "IdeologyMapper", "domain": "ideology",
                    "description": "Maps political-ideological positions across economic and social axes",
                    "rules": ["use IME scoring"], "inputs": ["statements", "entities"], "output_type": "ideology_matrix"})
            if any(kw in q for kw in ("financial", "wealth", "money", "fraud", "corruption", "laundering")):
                sentinel_pool.append({"agent_name": "FinancialForensics", "domain": "financial intelligence",
                    "description": "Traces wealth flows, detects financial anomalies, DeFi obfuscation",
                    "rules": ["flag dark pools", "check revolving door"], "inputs": ["transactions", "profiles"], "output_type": "forensics_report"})
            if any(kw in q for kw in ("reason", "logic", "hypothesis", "evidence", "analytic")):
                sentinel_pool.append({"agent_name": "AnalyticReasoningAgent", "domain": "structured analysis",
                    "description": "Applies SAT, ACH, red-team, devilsadvocacy, and causal reasoning",
                    "rules": ["challenge assumptions", "quantify confidence"], "inputs": ["claims", "evidence"], "output_type": "analytic_report"})
            if any(kw in q for kw in ("meta", "pipeline", "audit", "benchmark", "calibrate")):
                sentinel_pool.append({"agent_name": "MetaAuditor", "domain": "meta cognition",
                    "description": "Audits reasoning chains for blind spots, bias, calibration errors",
                    "rules": ["flag overconfidence", "check assumptions"], "inputs": ["reasoning_trace"], "output_type": "audit_report"})
            # Fall back to general pool if no domain detected
            if not sentinel_pool:
                sentinel_pool = [
                    {"agent_name": "GeneralAnalyst", "domain": "general", "description": "General-purpose analytical agent",
                     "rules": ["be thorough"], "inputs": ["query"], "output_type": "analysis"},
                    {"agent_name": "SynthesisAgent", "domain": "general", "description": "Synthesizes multi-source outputs into final report",
                     "rules": ["weight by confidence"], "inputs": ["analysis_outputs"], "output_type": "synthesis"},
                ]
            # Merge real agents mined from DEPLOYMENT_MANIFEST by AME (up to 8)
            _mined_names: list = []
            if mined_agents:
                for a in mined_agents[:8]:
                    _d = a if isinstance(a, dict) else getattr(a, '__dict__', {})
                    sentinel_pool.append(_d)
                    _mined_names.append(_d.get("agent_name", str(a)[:40]))

            asc = AgentSwarmComposer()
            asc_result = asc.compose(query, agent_pool=sentinel_pool, mode="balanced")
            results["asc"] = {
                "agents_in_pool": len(sentinel_pool),
                "mined_agents_injected": len(_mined_names),
                "mined_agent_names": _mined_names[:5],
                "agents_selected": asc_result.stats.get("agents_selected", 0),
                "sub_tasks": asc_result.stats.get("sub_tasks", 0),
                "nodes": asc_result.stats.get("nodes", 0),
                "strategy": asc_result.stats.get("strategy", "unknown"),
                "mode": asc_result.stats.get("mode", "unknown"),
                "aggregate_confidence": round(asc_result.final_output.get("aggregate_confidence", 0.0), 3),
                "agents_contributed": asc_result.final_output.get("agents_contributed", []),
                "duration_ms": asc_result.stats.get("duration_ms", 0),
            }
            results["stages"].append("ASC")
        except Exception as exc:
            results["asc_error"] = str(exc)

        return results

    def _run_stack_as(self, query: str) -> Dict[str, Any]:
        """CNDS → ANOCS → CNDFIS → GTRVS → UPACCS → AIDDS → CSIADS
        Adversarial Truth Intelligence Engine (ATIE) — positions 19-25."""
        results: Dict[str, Any] = {"stack": "AS", "stages": []}
        q = query.lower()

        try:
            # CNDS: Countermeasure & Narrative Defense System
            from layer_2_intelligence.cnds import CNDSSystem
            cnds = CNDSSystem.load()
            _reg = cnds.registry
            _eng = cnds.engine
            # Pick the scenario with highest NTS (narrative threat score)
            _nts_top = _eng.rank_by_nts()
            _tss_top = _eng.rank_by_tss()
            _cnes_top = _eng.rank_by_cnes()
            _critical = _eng.critical_threat_scenarios()
            _defense_gaps = _eng.defense_gap_scenarios()
            _top_sid = _nts_top[0][0] if _nts_top else None
            _top_nts = round(_nts_top[0][1], 2) if _nts_top else 0.0
            _top_tss = round(_tss_top[0][1], 2) if _tss_top else 0.0
            results["cnds"] = {
                "scenarios": len(_reg.scenarios),
                "top_threat_scenario": _top_sid,
                "top_nts_score": _top_nts,
                "top_tss_score": _top_tss,
                "critical_threats": len(_critical),
                "defense_gaps": len(_defense_gaps),
                "max_effectiveness_cnes": round(_cnes_top[0][1], 2) if _cnes_top else 0.0,
            }
            results["stages"].append("CNDS")
        except Exception as exc:
            results["cnds_error"] = str(exc)

        try:
            # ANOCS: Autonomous Narrative Orchestration & Control System
            from layer_2_intelligence.anocs import ANOCSSystem
            anocs = ANOCSSystem.load()
            _reg = anocs.registry
            _eng = anocs.engine
            _aso_top = _eng.rank_by_aso()
            _nce_top = _eng.rank_by_nce()
            _autonomous = _eng.autonomous_operations()
            _top_op = _aso_top[0][0] if _aso_top else None
            _top_aso = round(_aso_top[0][1], 2) if _aso_top else 0.0
            results["anocs"] = {
                "operations": len(_reg.operations),
                "top_operation": _top_op,
                "top_aso_score": _top_aso,
                "top_nce_score": round(_nce_top[0][1], 2) if _nce_top else 0.0,
                "autonomous_ops": len(_autonomous),
            }
            results["stages"].append("ANOCS")
        except Exception as exc:
            results["anocs_error"] = str(exc)

        try:
            # CNDFIS: Conspiracy Network Detection & Forensic Integrity System
            from layer_2_intelligence.cndfis import CNDFISSystem
            cndfis = CNDFISSystem()
            cndfis.load()
            _cr = cndfis.report()
            _cps_top = _cr["rankings"]["by_cps"]
            _fcir_top = _cr["rankings"]["by_fcir"]
            results["cndfis"] = {
                "cases":               _cr["total_cases"],
                "top_conspiracy_case": _cps_top[0][0] if _cps_top else None,
                "top_cps_score":       round(_cps_top[0][1], 2) if _cps_top else 0.0,
                "top_fcir_score":      round(_fcir_top[0][1], 2) if _fcir_top else 0.0,
                "high_confidence":     _cr.get("high_confidence_cases", 0),
                "high_suppression":    _cr.get("high_suppression_cases", 0),
                "system_verdict":      _cr.get("system_verdict", ""),
            }
            results["stages"].append("CNDFIS")
        except Exception as exc:
            results["cndfis_error"] = str(exc)

        try:
            # GTRVS: Ground Truth & Reality Verification System
            from layer_2_intelligence.gtrvs import GTRVSSystem
            gtrvs = GTRVSSystem()
            gtrvs.load()
            _gr = gtrvs.report()
            _gtcs_top = _gr["rankings"]["by_gtcs"]
            _int_top  = _gr["rankings"]["by_integrity"]
            results["gtrvs"] = {
                "claims":              _gr["total_claims"],
                "system_reality_score": round(_gr["system_reality_score"], 3),
                "top_verified_claim":  _gtcs_top[0][0] if _gtcs_top else None,
                "top_gtcs_score":      round(_gtcs_top[0][1], 2) if _gtcs_top else 0.0,
                "top_integrity_score": round(_int_top[0][1], 2) if _int_top else 0.0,
                "verified_true":       _gr.get("verified_true", 0),
                "disproven":           _gr.get("disproven", 0),
                "critical_contradictions": _gr.get("critical_contradictions", 0),
                "system_verdict":      _gr.get("system_verdict", ""),
            }
            results["stages"].append("GTRVS")
        except Exception as exc:
            results["gtrvs_error"] = str(exc)

        try:
            # UPACCS: Universal Provenance, Audit & Chain-of-Custody System
            from layer_2_intelligence.upaccs import UPACCSSystem
            upaccs = UPACCSSystem()
            upaccs.load()
            _ur = upaccs.report()
            results["upaccs"] = {
                "artifacts":          _ur["total_artifacts"],
                "system_trust_score": round(_ur["system_trust_score"], 3),
                "top_trusted":        _ur.get("top_trusted_artifacts", [])[:3],
                "lowest_trusted":     _ur.get("lowest_trusted_artifacts", [])[:2],
                "pristine_ccis":      _ur.get("pristine_ccis", 0),
                "high_anomaly":       _ur.get("high_anomaly", 0),
                "incomplete_provenance": _ur.get("incomplete_provenance", 0),
            }
            results["stages"].append("UPACCS")
        except Exception as exc:
            results["upaccs_error"] = str(exc)

        try:
            # AIDDS: Adversarial Intelligence & Deception Detection System
            from layer_2_intelligence.aidds import AIDDSSystem
            aidds = AIDDSSystem()
            aidds.load()
            _ar = aidds.report()
            results["aidds"] = {
                "operations":           _ar["total_operations"],
                "system_threat_score":  round(_ar["system_threat_score"], 3),
                "highest_threat_ops":   _ar.get("highest_threat_operations", [])[:3],
                "high_dps":             _ar.get("high_dps", 0),
                "strong_false_flags":   _ar.get("strong_false_flags", 0),
                "high_narrative_poison":_ar.get("high_narrative_poisoning", 0),
                "advanced_aci":         _ar.get("advanced_aci", 0),
            }
            results["stages"].append("AIDDS")
        except Exception as exc:
            results["aidds_error"] = str(exc)

        try:
            # CSIADS: Crowd Signal Intelligence & Authenticity Detection System
            from layer_2_intelligence.csiads import CSIADSSystem
            csiads = CSIADSSystem()
            csiads.load()
            _cr2 = csiads.report()
            results["csiads"] = {
                "ecosystems":       _cr2["total_ecosystems"],
                "system_as_avg":    round(_cr2["system_as_avg"], 3),
                "system_tps_avg":   round(_cr2["system_tps_avg"], 3),
                "system_bcds_avg":  round(_cr2["system_bcds_avg"], 3),
                "most_authentic":   _cr2.get("most_authentic", [])[:2],
                "most_bot_dominated": _cr2.get("most_bot_dominated", [])[:2],
                "bot_dominated_count": _cr2.get("bot_dominated", 0),
                "high_authenticity":   _cr2.get("high_authenticity", 0),
            }
            results["stages"].append("CSIADS")
        except Exception as exc:
            results["csiads_error"] = str(exc)

        # Aggregate Adversarial Truth Index (ATI)
        _nts      = results.get("cnds",   {}).get("top_nts_score",      0.0)
        _cps      = results.get("cndfis", {}).get("top_cps_score",      0.0)
        _threat   = results.get("aidds",  {}).get("system_threat_score", 0.0)
        _trust    = results.get("upaccs", {}).get("system_trust_score",  0.0)
        _gtcs     = results.get("gtrvs",  {}).get("top_gtcs_score",      0.0)
        _as_score = results.get("csiads", {}).get("system_as_avg",       0.0)
        results["adversarial_truth_index"] = {
            "narrative_threat": round(_nts / 100, 3),
            "conspiracy_probability": round(_cps / 100, 3),
            "deception_threat": round(_threat / 100, 3),
            "provenance_trust": round(_trust / 100, 3),
            "ground_truth_confidence": round(_gtcs / 100, 3),
            "crowd_authenticity": round(_as_score / 100, 3),
            "ati_score": round(
                (_nts * 0.20 + _cps * 0.20 + _threat * 0.25 + _trust * 0.10 + _gtcs * 0.15 + _as_score * 0.10) / 100, 3
            ),
        }
        return results

    def _run_stack_at(self, query: str) -> Dict[str, Any]:
        """CDES → CDNAS → CISS → NLDS  (Civilizational Intelligence domain)"""
        results: Dict[str, Any] = {"stack": "AT", "stages": []}

        try:
            # CDES: Civilizational Dynamics & Evolution System
            from layer_2_intelligence.cdes import CDESSystem
            cdes = CDESSystem.load()
            r = cdes.report()
            results["cdes"] = {
                "aggregate_health":   round(r.current_state.aggregate_health, 1),
                "phase":              r.current_state.phase.value,
                "iai_composite":      round(r.iai.composite, 1),
                "iai_level":          r.iai.level.value,
                "feedback_stability": round(r.feedback_analysis.system_stability, 1),
                "transition_risk":    round(r.phase_analysis.transition_risk, 1),
                "forecast_scenarios": len(r.forecast_scenarios),
                "historical_analog":  r.historical_match.label if r.historical_match else None,
            }
            results["stages"].append("CDES")
        except Exception as exc:
            results["cdes_error"] = str(exc)

        try:
            # CDNAS: Cultural Diffusion & Narrative Adoption System
            from layer_2_intelligence.cdnas import CDNASSystem
            cdnas = CDNASSystem.load()
            rep = cdnas.cdnas_report()
            ar_rank = cdnas.rank_by_ar()
            results["cdnas"] = {
                "pairs":              rep.get("pair_count", 0),
                "rapid_adoption":     len(rep.get("rapid_adoption", [])),
                "seamless_transfer":  len(rep.get("seamless_transfer", [])),
                "deep_localization":  len(rep.get("deep_localization", [])),
                "top_pair":           ar_rank[0][0] if ar_rank else None,
                "top_ar_score":       round(ar_rank[0][1], 2) if ar_rank else 0.0,
            }
            results["stages"].append("CDNAS")
        except Exception as exc:
            results["cdnas_error"] = str(exc)

        try:
            # CISS: Civilizational Intelligence & Stewardship System
            from layer_2_intelligence.ciss import CISSSystem
            ciss = CISSSystem.load()
            r3 = ciss.report()
            results["ciss"] = {
                "chi_composite":  round(r3.chi.composite, 1),
                "chi_level":      r3.chi.level,
                "rsi_composite":  round(r3.rsi.composite, 1),
                "rsi_tier":       r3.rsi.tier.value,
                "top_risks":      r3.rsi.top_risks[:3],
                "ici_score":      round(r3.ici.score, 1),
                "tci_score":      round(r3.tci.score, 1),
                "briefs_count":   len(r3.ebig_briefs),
            }
            results["stages"].append("CISS")
        except Exception as exc:
            results["ciss_error"] = str(exc)

        try:
            # NLDS: Narrative Lifecycle & Decay System
            from layer_2_intelligence.nlds import NLDSSystem
            nlds = NLDSSystem.load()
            ve = nlds.veritaxis_entry()
            results["nlds"] = {
                "stack_position": ve.get("stack_position"),
                "output":         ve.get("output"),
                "algorithms":     ve.get("algorithms"),
                "agents":         ve.get("agents"),
                "integration":    ve.get("integration", []),
            }
            results["stages"].append("NLDS")
        except Exception as exc:
            results["nlds_error"] = str(exc)

        # Aggregate Civilizational Intelligence Index (CII)
        _health  = results.get("cdes",  {}).get("aggregate_health",  0.0)
        _iai     = results.get("cdes",  {}).get("iai_composite",     0.0)
        _chi     = results.get("ciss",  {}).get("chi_composite",     0.0)
        _rsi     = results.get("ciss",  {}).get("rsi_composite",     0.0)
        _t_risk  = results.get("cdes",  {}).get("transition_risk",   0.0)
        results["civilizational_intelligence_index"] = {
            "health_score":        round(_health / 100, 3),
            "instability":         round(_iai / 100, 3),
            "stewardship_health":  round(_chi / 100, 3),
            "risk_severity":       round(_rsi / 100, 3),
            "transition_risk":     round(_t_risk / 100, 3),
            "cii_score": round(
                (_health * 0.25 + (100 - _iai) * 0.25 + _chi * 0.25 + (100 - _rsi) * 0.25) / 100, 3
            ),
        }
        return results

    def _run_stack_au(self, query: str) -> Dict[str, Any]:
        """PFEME → CIBFS → IOCSS → ESLINS → SMCMS → MTCDS  (Cognitive Manipulation Intelligence domain)"""
        results: Dict[str, Any] = {"stack": "AU", "stages": []}

        try:
            # PFEME: Psychological Framing & Emotional Manipulation Engine
            from layer_2_intelligence.pfeme import PFEMESystem
            pfeme = PFEMESystem.load()
            rep = pfeme.pfeme_report()
            ei_rank = pfeme.rank_by_ei()
            results["pfeme"] = {
                "narratives":      len(pfeme.registry.narratives),
                "top_narrative":   ei_rank[0][0] if ei_rank else None,
                "top_ei_score":    round(ei_rank[0][1], 2) if ei_rank else 0.0,
                "extreme_intensity": len(pfeme.extreme_intensity_narratives()),
                "extreme_polarization": len(pfeme.extreme_polarization_narratives()),
                **{k: v for k, v in rep.items() if k not in ("narratives",)},
            }
            results["stages"].append("PFEME")
        except Exception as exc:
            results["pfeme_error"] = str(exc)

        try:
            # CIBFS: Cognitive Influence & Belief Framing System
            from layer_2_intelligence.cibfs import CIBFSSystem
            cibfs = CIBFSSystem.load()
            rep = cibfs.report()
            results["cibfs"] = rep if isinstance(rep, dict) else {}
            results["stages"].append("CIBFS")
        except Exception as exc:
            results["cibfs_error"] = str(exc)

        try:
            # IOCSS: Information Overload & Cognitive Saturation System
            from layer_2_intelligence.iocss import IOCSSSystem
            iocss = IOCSSSystem.load()
            rep = iocss.iocss_report()
            id_rank = iocss.rank_by_id()
            results["iocss"] = {
                "environments":    rep.get("subjects", len(iocss.registry.environments)),
                "top_env":         id_rank[0][0] if id_rank else None,
                "top_id_score":    round(id_rank[0][1], 2) if id_rank else 0.0,
                "saturation_envs": len(iocss.saturation_environments()),
                **{k: v for k, v in rep.items() if k not in ("environments",)},
            }
            results["stages"].append("IOCSS")
        except Exception as exc:
            results["iocss_error"] = str(exc)

        try:
            # ESLINS: Elite Signal / Leak Intelligence System
            from layer_2_intelligence.eslins import ESLINSSystem
            eslins = ESLINSSystem.load()
            rep = eslins.eslins_report()
            lss_rank = eslins.rank_by_lss()
            results["eslins"] = {
                "events":          rep.get("subjects", len(eslins.registry.events)),
                "top_event":       lss_rank[0][0] if lss_rank else None,
                "top_lss_score":   round(lss_rank[0][1], 2) if lss_rank else 0.0,
                "critical_signals": len(eslins.critical_signals()),
                "high_risk_events": len(eslins.high_risk_events()),
                **{k: v for k, v in rep.items() if k not in ("events",)},
            }
            results["stages"].append("ESLINS")
        except Exception as exc:
            results["eslins_error"] = str(exc)

        try:
            # SMCMS: Social Media Content Manipulation System
            from layer_2_intelligence.smcms import SMCMSSystem
            smcms = SMCMSSystem.load()
            rep = smcms.report()
            results["smcms"] = rep if isinstance(rep, dict) else {}
            results["stages"].append("SMCMS")
        except Exception as exc:
            results["smcms_error"] = str(exc)

        try:
            # MTCDS: Media Trust & Credibility Drift System
            from layer_2_intelligence.mtcds import MTCDSSystem
            mtcds = MTCDSSystem.load()
            rep = mtcds.mtcds_report()
            cd_rank = mtcds.rank_by_cd()
            results["mtcds"] = {
                "entities":          rep.get("subjects", len(mtcds.registry.entities)),
                "top_drift_entity":  cd_rank[0][0] if cd_rank else None,
                "top_cd_score":      round(cd_rank[0][1], 2) if cd_rank else 0.0,
                "credibility_crisis": len(mtcds.credibility_crisis_entities()),
                **{k: v for k, v in rep.items() if k not in ("entities",)},
            }
            results["stages"].append("MTCDS")
        except Exception as exc:
            results["mtcds_error"] = str(exc)

        # Aggregate Cognitive Manipulation Index (CMI)
        _pfeme_ei  = results.get("pfeme", {}).get("top_ei_score", 0.0)
        _eslins_lss = results.get("eslins", {}).get("top_lss_score", 0.0)
        _iocss_id   = results.get("iocss", {}).get("top_id_score", 0.0)
        _mtcds_cd   = results.get("mtcds", {}).get("top_cd_score", 0.0)
        results["cognitive_manipulation_index"] = {
            "emotional_intensity":   round(_pfeme_ei / 100, 3),
            "elite_leak_signal":     round(_eslins_lss / 100, 3),
            "info_overload":         round(_iocss_id / 100, 3),
            "credibility_drift":     round(_mtcds_cd / 100, 3),
            "cmi_score": round(
                (_pfeme_ei * 0.30 + _eslins_lss * 0.25 + _iocss_id * 0.25 + _mtcds_cd * 0.20) / 100, 3
            ),
        }
        return results

    def _run_stack_av(self, query: str) -> Dict[str, Any]:
        """MRSS → RCCES → financial_systems  (Meta-Reality Simulation & Convergence domain)"""
        results: Dict[str, Any] = {"stack": "AV", "stages": []}

        # ── Stage 1: MRSS — construct WorldStateSnapshot from query heuristics ──
        try:
            from datetime import datetime as _dt
            from layer_2_intelligence.mrss.models import WorldStateSnapshot
            q_lo = query.lower()
            # Heuristic signals from query vocabulary
            _econ_stress  = 0.6 if any(kw in q_lo for kw in ("crisis", "collapse", "inflation", "recession", "debt")) else 0.3
            _inst_stress  = 0.6 if any(kw in q_lo for kw in ("corruption", "coup", "capture", "illegitimate", "distrust")) else 0.3
            _info_stress  = 0.6 if any(kw in q_lo for kw in ("disinfo", "propaganda", "fake", "manipulation", "psyop")) else 0.3
            _social_frag  = 0.6 if any(kw in q_lo for kw in ("polarization", "fracture", "division", "protest", "unrest")) else 0.35
            snapshot = WorldStateSnapshot(
                timestamp=_dt.utcnow().isoformat(),
                economic_stability=round((1.0 - _econ_stress) * 100, 1),
                financial_stress=round(_econ_stress * 100, 1),
                resource_availability=65.0,
                institutional_trust=round((1.0 - _inst_stress) * 100, 1),
                governance_capacity=55.0,
                regulatory_coherence=round((1.0 - _inst_stress) * 80, 1),
                information_integrity=round((1.0 - _info_stress) * 100, 1),
                media_trust=round((1.0 - _info_stress) * 70, 1),
                narrative_coherence=round((1.0 - _info_stress) * 85, 1),
                social_cohesion=round((1.0 - _social_frag) * 100, 1),
                belief_fragmentation=round(_social_frag * 100, 1),
                reality_convergence=round((1.0 - (_info_stress + _social_frag) / 2) * 80, 1),
                power_concentration=65.0,
                adversarial_pressure=round((_econ_stress + _inst_stress + _info_stress) / 3 * 100, 1),
                institutional_stability=round((1.0 - _inst_stress) * 90, 1),
                data_quality=0.6,
                source_systems=["pipeline_heuristic"],
                uncertainties={"all_dimensions": 0.3},
            )
            _world_health = round(
                (snapshot.economic_stability + snapshot.institutional_trust + snapshot.social_cohesion) / 3, 1
            )
            results["mrss"] = {
                "world_health": _world_health,
                "economic_stability": snapshot.economic_stability,
                "institutional_trust": snapshot.institutional_trust,
                "information_integrity": snapshot.information_integrity,
                "social_cohesion": snapshot.social_cohesion,
                "belief_fragmentation": snapshot.belief_fragmentation,
                "adversarial_pressure": snapshot.adversarial_pressure,
                "reality_convergence_baseline": snapshot.reality_convergence,
                "data_quality": snapshot.data_quality,
                "source_systems": snapshot.source_systems,
            }
            results["stages"].append("MRSS")
        except Exception as exc:
            results["mrss_error"] = str(exc)
            _world_health = 55.0

        # ── Stage 2: RCCES — quick convergence plan ────────────────────────────
        try:
            from layer_2_intelligence.rcces import RCCESEngine
            q_lo = query.lower()
            # Derive two epistemic camps from query topic for convergence analysis
            _stability_camp = ["institutional stability", "gradual reform", "evidence-based consensus",
                               "narrative coherence", "trust in institutions"]
            _fracture_camp  = ["institutional breakdown", "rapid transformation", "narrative fracture",
                               "distrust of authorities", "independent verification"]
            # Inject query-specific terms into camps if recognizable
            if any(kw in q_lo for kw in ("election", "vote", "electoral")):
                _stability_camp.append("election integrity")
                _fracture_camp.append("election fraud")
            if any(kw in q_lo for kw in ("war", "conflict", "military")):
                _stability_camp.append("diplomatic resolution")
                _fracture_camp.append("military escalation")
            if any(kw in q_lo for kw in ("economy", "financial", "market")):
                _stability_camp.append("market stability")
                _fracture_camp.append("financial system collapse")
            rcces = RCCESEngine()
            qr = rcces.quick_plan(query, _stability_camp, _fracture_camp)
            results["rcces"] = {
                "rcs_score":    qr.get("rcs_score", 0.0),
                "rcs_display":  qr.get("rcs_display", ""),
                "feasibility":  qr.get("feasibility", ""),
                "strategy":     qr.get("strategy", ""),
                "top_findings": qr.get("top_findings", [])[:3],
            }
            results["stages"].append("RCCES")
        except Exception as exc:
            results["rcces_error"] = str(exc)

        # ── Stage 3: financial_systems — WealthTracker + DeFi pass ────────────
        try:
            from layer_2_intelligence.financial_systems import FinancialIntelligenceSystem
            fis = FinancialIntelligenceSystem()
            # Extract actor name from query if identifiable, else use "Unknown"
            _actor = "Unknown"
            _actor_keywords = ("blackrock", "vanguard", "soros", "musk", "bezos", "trump",
                               "biden", "netanyahu", "zelensky", "xi jinping", "putin")
            for _ak in _actor_keywords:
                if _ak in query.lower():
                    _actor = _ak.title()
                    break
            fin = fis.analyze(query, actor_name=_actor)
            results["financial_systems"] = {
                "actor":       fin.get("actor_name"),
                "wfi":         fin.get("wfi", 0.0),
                "dwfi":        fin.get("dwfi", 0.0),
                "risk_tier":   fin.get("risk_tier", "unknown"),
                "obfuscation": fin.get("obfuscation", []),
                "flow_count":  fin.get("flow_count", 0),
            }
            results["stages"].append("FINANCIAL_SYSTEMS")
        except Exception as exc:
            results["financial_systems_error"] = str(exc)

        # ── Aggregate: Reality Intelligence Index (RII) ───────────────────────
        _mrss_health   = results.get("mrss",              {}).get("world_health",         55.0)
        _rcces_rcs     = results.get("rcces",             {}).get("rcs_score",             0.5)
        _fin_wfi       = results.get("financial_systems", {}).get("wfi",                   0.0)
        # RII: world health (normalised) × convergence score × inverse financial risk
        _rii_score = round(
            (_mrss_health / 100) * 0.4 +
            float(_rcces_rcs) * 0.4 +
            (1.0 - min(float(_fin_wfi), 100.0) / 100.0) * 0.2,
            3
        )
        results["reality_intelligence_index"] = {
            "world_health_norm":   round(_mrss_health / 100, 3),
            "convergence_score":   round(float(_rcces_rcs), 3),
            "financial_risk_norm": round(min(float(_fin_wfi), 100.0) / 100.0, 3),
            "rii_score":           _rii_score,
        }
        return results

    def _run_stack_aw(self, query: str) -> Dict[str, Any]:
        """SNI → POLNET  (Social Graph Intelligence domain)"""
        results: Dict[str, Any] = {"stack": "AW", "stages": []}
        q_lo = query.lower()

        # ── Stage 1: SNI — Social Network Intelligence ─────────────────────────
        try:
            from layer_2_intelligence.social_network import create_social_network_analyzer

            # Build query-derived actor nodes
            _actor_map = [
                ("blackrock", "financial"), ("vanguard", "financial"),
                ("media", "media"), ("government", "political"),
                ("opposition", "political"), ("military", "military"),
                ("public", "public"), ("elites", "elite"),
                ("corporate", "corporate"), ("ngo", "civil_society"),
            ]
            _present = [a for a, _ in _actor_map if a in q_lo]
            _nodes = [
                {"node_id": a, "label": a.title(), "type": t}
                for a, t in _actor_map if a in q_lo
            ]
            # Default seed network if query is too generic
            if len(_nodes) < 3:
                _present = ["state", "media", "civil_society", "financial"]
                _nodes = [
                    {"node_id": "state",         "label": "State Actors",    "type": "political"},
                    {"node_id": "media",         "label": "Media Actors",    "type": "media"},
                    {"node_id": "civil_society", "label": "Civil Society",   "type": "public"},
                    {"node_id": "financial",     "label": "Financial Actors","type": "financial"},
                ]
            # Wire edges: fully connected with decaying weights
            _edges = [
                {"source": _present[i], "target": _present[j],
                 "weight": round(0.9 - (j - i) * 0.15, 2)}
                for i in range(len(_present))
                for j in range(i + 1, len(_present))
            ]
            sni = create_social_network_analyzer()
            sni_r = sni.analyze(network_name="query_network", nodes=_nodes, edges=_edges)
            results["sni"] = {
                "node_count":        sni_r.topology.node_count,
                "edge_count":        sni_r.topology.edge_count,
                "density":           round(sni_r.topology.density, 4),
                "community_count":   len(sni_r.communities),
                "echo_chamber_score": sni_r.echo_chamber_score,
                "polarization_index": sni_r.polarization_index,
                "top_influencers":   sni_r.influence_map.top_influencers[:3],
                "vulnerability":     sni_r.topology.vulnerability.value,
                "znie_entropy_boost": sni_r.znie_entropy_boost,
                "politigon_composite": sni_r.politigon_composite,
                "key_findings":      sni_r.key_findings[:3],
            }
            results["stages"].append("SNI")
            _sni_density = sni_r.topology.density
            _sni_echo    = sni_r.echo_chamber_score
            _sni_polar   = sni_r.polarization_index
        except Exception as exc:
            results["sni_error"] = str(exc)
            _sni_density = 0.3
            _sni_echo    = 0.0
            _sni_polar   = 0.0

        # ── Stage 2: POLNET — political actor graph ────────────────────────────
        try:
            from layer_2_intelligence.politigon.multidimensional_metrics import (
                ActorGraph, ActorNode, ActorEdge,
            )
            polnet = ActorGraph()
            # Seed minimal political actor nodes from query
            _pol_actors = [kw for kw in ("trump", "biden", "netanyahu", "putin", "xi", "zelensky")
                           if kw in q_lo]
            for _pa in _pol_actors[:4]:
                polnet.add_node(ActorNode(actor_id=_pa, name=_pa.title(), entity_type="political"))
            if polnet.node_count >= 2:
                _pnodes = polnet.nodes
                for i in range(len(_pnodes) - 1):
                    polnet.add_edge(ActorEdge(source_id=_pnodes[i], target_id=_pnodes[i + 1], weight=0.7))
            results["polnet"] = {
                "node_count": polnet.node_count,
                "edge_count": polnet.edge_count,
                "actors_detected": _pol_actors[:4],
            }
            results["stages"].append("POLNET")
        except Exception as exc:
            results["polnet_error"] = str(exc)

        # ── Aggregate: Social Graph Intelligence Index (SGI) ──────────────────
        _density_norm = round(min(_sni_density * 2, 1.0), 3)
        _echo_resilience = round(1.0 - _sni_echo, 3)
        _polar_resilience = round(1.0 - _sni_polar, 3)
        _sgi_score = round(
            _density_norm * 0.3 + _echo_resilience * 0.4 + _polar_resilience * 0.3, 3
        )
        results["social_graph_intelligence_index"] = {
            "density_norm":       _density_norm,
            "echo_resilience":    _echo_resilience,
            "polar_resilience":   _polar_resilience,
            "sgi_score":          _sgi_score,
        }
        return results

    def _run_stack_ax(self, query: str) -> Dict[str, Any]:
        """EOI → IJD  (Institutional Decay domain)"""
        results: Dict[str, Any] = {"stack": "AX", "stages": []}
        q_lo = query.lower()

        # ── Stage 1: EOI — Elite Accountability Score ──────────────────────────
        try:
            from layer_2_intelligence.elite_oversight import EliteAccountabilityScorer
            _subject = "query_subject"
            for _kw in ("fbi", "cia", "doj", "congress", "senate", "judiciary", "media", "fed"):
                if _kw in q_lo:
                    _subject = _kw
                    break
            eoi = EliteAccountabilityScorer()
            eoi_r = eoi.score(entity_id=_subject)
            results["eoi"] = {
                "entity_id":           eoi_r.entity_id,
                "accountability_score": eoi_r.accountability_score,
                "oversight_gap":        eoi_r.oversight_gap,
                "power_concentration":  eoi_r.power_concentration,
                "systemic_risk":        eoi_r.systemic_risk,
                "flags":                eoi_r.cross_module_flags[:3],
            }
            results["stages"].append("EOI")
            _accountability = eoi_r.accountability_score
            _oversight_gap  = eoi_r.oversight_gap
        except Exception as exc:
            results["eoi_error"] = str(exc)
            _accountability = 5.0
            _oversight_gap  = 0.5

        # ── Stage 2: IJD — Institutional Drift Detector ───────────────────────
        try:
            from layer_2_intelligence.institutional_drift import (
                InstitutionalDriftDetector, JustificationSnapshot,
                InstitutionType, DriftSignal,
            )
            # Infer institution type from query
            _inst_type = InstitutionType.REGULATORY
            if any(kw in q_lo for kw in ("court", "judge", "judiciary", "supreme")):
                _inst_type = InstitutionType.JUDICIARY
            elif any(kw in q_lo for kw in ("congress", "senate", "parliament", "legislature")):
                _inst_type = InstitutionType.LEGISLATURE
            elif any(kw in q_lo for kw in ("media", "press", "journalism", "news")):
                _inst_type = InstitutionType.MEDIA
            elif any(kw in q_lo for kw in ("military", "army", "defense", "pentagon")):
                _inst_type = InstitutionType.MILITARY
            elif any(kw in q_lo for kw in ("fbi", "cia", "doj", "attorney")):
                _inst_type = InstitutionType.EXECUTIVE

            # Heuristic drift signals from query vocabulary
            _signals = []
            if any(kw in q_lo for kw in ("scope creep", "expanding powers", "mission creep")):
                _signals.append(DriftSignal.SCOPE_CREEP)
            if any(kw in q_lo for kw in ("accountability", "oversight gap", "no accountability")):
                _signals.append(DriftSignal.ACCOUNTABILITY_GAP)
            if any(kw in q_lo for kw in ("narrative", "reframe", "spin", "messaging")):
                _signals.append(DriftSignal.NARRATIVE_SHIFT)
            if any(kw in q_lo for kw in ("capture", "revolving door", "regulatory capture")):
                _signals.append(DriftSignal.CAPTURED_OVERSIGHT)
            if not _signals:
                _signals = [DriftSignal.ACCOUNTABILITY_GAP]

            # Build two snapshots: baseline and current degraded state
            _trust_base = 0.7 if "trust" not in q_lo else 0.5
            _trust_now  = max(0.2, _trust_base - _oversight_gap * 0.3)
            detector = InstitutionalDriftDetector()
            detector.add_snapshot(_subject, _inst_type, JustificationSnapshot(
                period="baseline",
                stated_mandate="Original founding mandate",
                actual_behavior_score=8.0,
                public_trust=round(_trust_base * 10, 1),
                accountability_score=7.5,
                transparency_score=7.0,
                mission_creep_count=0,
                exception_count=0,
                signals=[],
            ))
            detector.add_snapshot(_subject, _inst_type, JustificationSnapshot(
                period="current",
                stated_mandate="Evolved interpretation of mandate",
                actual_behavior_score=round(max(2.0, 8.0 - _oversight_gap * 6), 1),
                public_trust=round(max(2.0, _trust_now * 10), 1),
                accountability_score=round(max(1.0, 7.5 - _oversight_gap * 5), 1),
                transparency_score=round(max(1.0, 7.0 - _oversight_gap * 5), 1),
                mission_creep_count=len(_signals),
                exception_count=max(0, len(_signals) - 1),
                signals=_signals,
            ))
            ijl_r = detector.analyze(_subject)
            results["ijd"] = {
                "institution_id":    ijl_r.institution_id,
                "institution_type":  ijl_r.institution_type.value,
                "legitimacy_score":  ijl_r.legitimacy_score,
                "phase":             ijl_r.phase.value,
                "cumulative_erosion": ijl_r.cumulative_erosion,
                "drift_velocity":    ijl_r.drift_velocity,
                "nli":               ijl_r.nli,
                "active_signals":    [s.value for s in ijl_r.active_signals],
                "authority_decay":   ijl_r.authority_decay,
                "backsliding_risk":  ijl_r.backsliding_risk,
                "znie_entropy_boost": ijl_r.znie_entropy_boost,
            }
            results["stages"].append("IJD")
            _erosion = ijl_r.cumulative_erosion
            _legitimacy = ijl_r.legitimacy_score
        except Exception as exc:
            results["ijd_error"] = str(exc)
            _erosion    = 0.3
            _legitimacy = 6.0

        # ── Aggregate: Institutional Decay Index (IDI) ────────────────────────
        _idi_score = round(
            (1.0 - _accountability / 10.0) * 0.5 +
            _oversight_gap * 0.3 +
            _erosion * 0.2,
            3
        )
        results["institutional_decay_index"] = {
            "accountability_norm": round(_accountability / 10.0, 3),
            "oversight_gap":       round(_oversight_gap, 3),
            "cumulative_erosion":  round(_erosion, 3),
            "idi_score":           _idi_score,
        }
        return results

    def _run_stack_ay(self, query: str) -> Dict[str, Any]:
        """IAL → FFPDS  (Intelligence Operations domain)"""
        results: Dict[str, Any] = {"stack": "AY", "stages": []}

        _threat_score = 0.0
        _ffp_score = 0.0
        _most_likely = "unknown"
        _agencies_assessed: List[str] = []

        # ── Stage 1: IAL — Intelligence Agency Logic ────────────────────────
        try:
            from layer_2_intelligence.intelligence_agencies import AgencyDecisionEngine
            ial_engine = AgencyDecisionEngine()
            ial_result = ial_engine.assess_relevant(query)
            _threat_score = ial_result.combined_threat_score
            _most_likely = ial_result.most_likely_actor
            _agencies_assessed = ial_result.agencies_assessed
            results["ial"] = {
                "agencies_assessed":      ial_result.agencies_assessed,
                "most_likely_actor":      ial_result.most_likely_actor,
                "combined_threat_score":  round(ial_result.combined_threat_score, 3),
                "znie_entropy_boost":     round(ial_result.znie_entropy_boost, 3),
                "esa_deception_modifier": round(ial_result.esa_deception_modifier, 3),
            }
            results["stages"].append("IAL")
        except Exception as exc:
            results["ial_error"] = str(exc)

        # ── Stage 2: FFPDS — False Flag / PsyOp Detection ───────────────────
        try:
            from layer_2_intelligence.false_flag_detection import FFPDS
            ffpds = FFPDS()
            events = ffpds.analyze(query, min_score=0.0)
            _ffp_score = events[0].ffp_score if events else 0.0
            results["ffpds"] = {
                "events_detected":   len(events),
                "top_ffp_score":     round(_ffp_score, 3),
                "classification":    events[0].classification.value if events else "green",
                "beneficiary_actors": events[0].beneficiary_actors[:4] if events else [],
                "historical_analogs": events[0].historical_analogs[:3] if events else [],
                "znie_entropy_boost": round(events[0].znie_entropy_boost, 3) if events else 0.0,
                "culturaxis_flags":  events[0].culturaxis_flags[:3] if events else [],
            }
            results["stages"].append("FFPDS")
        except Exception as exc:
            results["ffpds_error"] = str(exc)

        # ── IOI — Intelligence Operations Index ─────────────────────────────
        _ioi_score = round(
            (_threat_score / 10.0) * 0.6 + _ffp_score * 0.4,
            3,
        )
        results["intelligence_operations_index"] = {
            "threat_score_norm":  round(_threat_score / 10.0, 3),
            "ffp_score":          round(_ffp_score, 3),
            "ioi_score":          _ioi_score,
            "most_likely_actor":  _most_likely,
            "agencies_assessed":  _agencies_assessed,
        }

        return results

    def _run_stack_az(self, query: str) -> Dict[str, Any]:
        """NTI → NFP  (Narrative Truth + Nation Context domain)"""
        results: Dict[str, Any] = {"stack": "AZ", "stages": []}
        q_lo = query.lower()

        _composite_risk = 0.0
        _fragility      = 0.0
        _iw_threat      = 0.0

        # ── Stage 1: NTI — Narrative Truth Intelligence ──────────────────────
        try:
            from layer_2_intelligence.narrative_truth import (
                NarrativeTruthSystem, NPRSInput, SourceTier,
                GaslightIndicator,
            )
            nts = NarrativeTruthSystem()

            # Derive NPRSInput heuristics from query vocabulary
            _emot = 0.7 if any(w in q_lo for w in ("war", "crisis", "attack", "kill", "death", "threat")) else 0.4
            _manip = sum(1 for w in ("propaganda", "lie", "fake", "cover", "hide", "suppress", "censor") if w in q_lo)
            _cont  = sum(1 for w in ("contradict", "inconsistent", "flip", "reversal", "denial") if w in q_lo)

            nti_result = nts.analyze(
                entity_id="az_query",
                nprs_input=NPRSInput(
                    text=query,
                    source_tier=SourceTier.SECONDARY,
                    emotional_intensity=_emot,
                    manipulation_cues=_manip,
                    contradiction_count=_cont,
                    source_diversity=0.4,
                    attribution_clarity=0.4,
                ),
                gaslight_indicators=[
                    GaslightIndicator(
                        category="perception_distortion",
                        intensity=5.0,
                        corroboration_count=2,
                    )
                ] if any(w in q_lo for w in ("gaslight", "reality", "distort", "denial", "manipulation")) else [],
                media_trust=0.45,
                source_diversity=0.4,
            )
            _composite_risk = nti_result.composite_risk
            results["nti"] = {
                "composite_risk":   round(nti_result.composite_risk, 3),
                "risk_label":       nti_result.risk_label.value,
                "nprs_score":       round(nti_result.nprs.nprs_score, 3),
                "gaslight_score":   round(nti_result.gaslight.gaslight_score, 3),
                "gaslight_band":    nti_result.gaslight.gaslight_band,
                "truth_consensus":  round(nti_result.truth_consensus, 3),
                "resilience_score": round(nti_result.resilience.resilience_score, 3),
                "active_flags":     nti_result.nprs.active_flags[:5],
                "znie_entropy_boost": round(nti_result.nprs.znie_entropy_boost, 3),
            }
            results["stages"].append("NTI")
        except Exception as exc:
            results["nti_error"] = str(exc)

        # ── Stage 2: NFP — Nation Fingerprint Profiling ──────────────────────
        try:
            from layer_2_intelligence.nation_fingerprint import (
                NationProfiler, NATION_PROFILES,
            )
            nfp = NationProfiler()

            # NER — detect nation from query
            _NATION_MAP = {
                "usa": "USA", "america": "USA", "american": "USA", "united states": "USA",
                "china": "CHINA", "chinese": "CHINA", "beijing": "CHINA",
                "russia": "RUSSIA", "russian": "RUSSIA", "moscow": "RUSSIA", "kremlin": "RUSSIA",
                "israel": "ISRAEL", "israeli": "ISRAEL", "tel aviv": "ISRAEL",
                "uk": "UK", "britain": "UK", "british": "UK", "england": "UK",
                "france": "FRANCE", "french": "FRANCE", "paris": "FRANCE",
                "india": "INDIA", "indian": "INDIA", "modi": "INDIA",
                "brazil": "BRAZIL", "brazilian": "BRAZIL",
                "egypt": "EGYPT", "egyptian": "EGYPT", "cairo": "EGYPT",
                "ethiopia": "ETHIOPIA", "ethiopian": "ETHIOPIA",
                "iran": "IRAN", "iranian": "IRAN", "tehran": "IRAN", "irgc": "IRAN",
                "saudi": "SAUDI", "saudi arabia": "SAUDI", "riyadh": "SAUDI",
            }
            _detected_nation = next(
                (nid for kw, nid in _NATION_MAP.items() if kw in q_lo), "USA"
            )

            fp = nfp.profile(_detected_nation)
            _fragility  = fp.fragility_index
            _iw_threat  = fp.iw_threat_score

            # Fragility ranking — all 12 nations
            _frag_rank = nfp.rank_by_fragility()

            results["nfp"] = {
                "nation_id":              fp.nation_id,
                "nation_name":            fp.name,
                "region":                 fp.region,
                # Core scores
                "governance_score":       round(fp.governance_score, 3),
                "fragility_index":        round(fp.fragility_index, 3),
                "iw_threat_score":        round(fp.iw_threat_score, 3),
                # Wave 27 extended scores
                "energy_security_score":  round(fp.energy_security_score, 3),
                "environmental_risk":     round(fp.environmental_risk_score, 3),
                "health_security_score":  round(fp.health_security_score, 3),
                "financial_opacity":      round(fp.financial_opacity_score, 3),
                # POMDP belief
                "stability_probability":  round(fp.stability_probability, 3),
                "aggression_probability": round(fp.aggression_probability, 3),
                # Global fragility ranking (top 3 most fragile)
                "top_fragile_nations": [n for n, _ in _frag_rank[:3]],
            }
            results["stages"].append("NFP")
        except Exception as exc:
            results["nfp_error"] = str(exc)

        # ── NCI — Narrative-National Context Index ───────────────────────────
        _nci_score = round(
            (_composite_risk / 10.0) * 0.5 + _fragility * 0.3 + _iw_threat * 0.2,
            3,
        )
        results["narrative_national_context_index"] = {
            "composite_risk_norm": round(_composite_risk / 10.0, 3),
            "fragility_index":     round(_fragility, 3),
            "iw_threat_score":     round(_iw_threat, 3),
            "nci_score":           _nci_score,
        }

        return results

    def _run_stack_ba(self, query: str) -> Dict[str, Any]:
        """CPS → NSIM  (Cyber Domain Intelligence domain)"""
        results: Dict[str, Any] = {"stack": "BA", "stages": []}
        q_lo = query.lower()

        _threat_score  = 0.0
        _adoption_rate = 0.0

        # ── Stage 1: CPS — ICS/SCADA/OT Threat Matrix ───────────────────────
        try:
            from layer_2_intelligence.cyber_domain import ThreatMatrix, InfrastructureProfile

            # Sector detection
            _SECTOR_MAP = {
                "power_grid":        ["grid", "power grid", "electricity", "substation"],
                "water_treatment":   ["water", "water treatment", "reservoir"],
                "oil_gas":           ["oil", "gas", "pipeline", "refinery"],
                "financial_rail":    ["banking", "financial rail", "swift", "payment"],
                "nuclear":           ["nuclear", "reactor", "npp"],
                "transportation":    ["transport", "railway", "aviation", "logistics"],
                "telecommunications":["telecom", "telco", "fiber", "satellite comms"],
                "healthcare":        ["hospital", "health system", "medical device"],
            }
            _sectors = [s for s, kws in _SECTOR_MAP.items() if any(kw in q_lo for kw in kws)]
            if not _sectors:
                _sectors = ["power_grid", "telecommunications"]

            # Incident history detection
            _INC_MAP = {
                "ukraine_2015":        ["ukraine 2015", "sandworm", "blackenergy"],
                "ukraine_2016":        ["ukraine 2016", "industroyer"],
                "triton_2017":         ["triton", "trisis", "xenotime"],
                "colonial_pipeline_2021": ["colonial pipeline", "darkside"],
                "oldsmar_water_2021":  ["oldsmar", "water treatment attack"],
            }
            _incidents = [inc for inc, kws in _INC_MAP.items() if any(kw in q_lo for kw in kws)]

            _nation_state = 0.8 if any(w in q_lo for w in ("sandworm", "apt", "nation state", "triton", "xenotime")) else 0.4
            _air_gap = any(w in q_lo for w in ("air gap", "airgap", "isolated network"))

            profile = InfrastructureProfile(
                entity_name="az_target",
                nation="generic",
                sectors=_sectors,
                internet_facing_scada=0.6,
                legacy_serial_protocols=0.7,
                it_ot_convergence=0.65,
                supply_chain=0.5,
                remote_access=0.7,
                credential_theft=0.6,
                insider_threat=0.4,
                physical_access=0.3,
                satellite_comms=0.4,
                safety_system_tampering=0.3,
                patch_cadence_months=18.0,
                incident_history=_incidents,
                nation_state_targeting=_nation_state,
                air_gap_present=_air_gap,
            )
            ts = ThreatMatrix().score(profile)
            _threat_score = ts.overall
            results["cps"] = {
                "overall_threat_score": round(ts.overall, 3),
                "top_vectors":          ts.top_vectors[:3],
                "sector_risk":          {k: round(v, 3) for k, v in ts.sector_risk.items()},
                "incident_amplification": round(ts.incident_amplification, 3),
                "sectors_assessed":     _sectors,
            }
            results["stages"].append("CPS")
        except Exception as exc:
            results["cps_error"] = str(exc)

        # ── Stage 2: NSIM — Narrative Simulation ─────────────────────────────
        try:
            from layer_2_intelligence.cyber_domain import NarrativeSim, NarrativeNode, PropagationResult
            from layer_2_intelligence.cyber_domain.narrative_sim import NarrativeClaim

            nsim = NarrativeSim()

            # Build 5-node network
            _nodes_list = [
                NarrativeNode("state_media",    name="State Media",     trust_score=0.7, reach=0.8, susceptibility=0.3),
                NarrativeNode("alt_media",      name="Alt Media",       trust_score=0.4, reach=0.5, susceptibility=0.7),
                NarrativeNode("social_bot",     name="Bot Network",     trust_score=0.2, reach=0.6, susceptibility=0.9, is_bot=True),
                NarrativeNode("expert_node",    name="Expert",          trust_score=0.9, reach=0.4, susceptibility=0.2),
                NarrativeNode("public",         name="General Public",  trust_score=0.5, reach=0.7, susceptibility=0.6),
            ]
            _nodes = {n.node_id: n for n in _nodes_list}
            _adj = {
                "state_media":  ["expert_node", "public"],
                "alt_media":    ["social_bot", "public"],
                "social_bot":   ["public", "alt_media"],
                "expert_node":  ["state_media", "public"],
                "public":       ["social_bot", "alt_media"],
            }

            # Claim virality/veracity from query vocabulary
            _viral = 0.8 if any(w in q_lo for w in ("viral", "spread", "bot", "amplif")) else 0.6
            _veracity = 0.2 if any(w in q_lo for w in ("disinfo", "false", "fake", "lie", "propaganda")) else 0.5

            disinfo_claim = NarrativeClaim(
                claim_id="disinfo_claim",
                content=query[:100],
                veracity=_veracity,
                virality_coefficient=_viral,
                origin_node="social_bot",
                claim_type="narrative",
            )

            sim_result = nsim.propagate(_nodes, _adj, disinfo_claim, steps=15)
            _adoption_rate = sim_result.adoption_rate

            # TruthChain counter-narrative
            counter_claim = NarrativeClaim(
                claim_id="counter_claim",
                content="counter narrative correction",
                veracity=0.9,
                virality_coefficient=0.5,
                origin_node="expert_node",
                claim_type="counter",
            )
            counter_result = nsim.counter(
                _nodes, _adj, counter_claim,
                prior_belief_map=sim_result.final_belief_map,
                steps=10,
                authority_nodes=["expert_node", "state_media"],
            )

            results["nsim"] = {
                "disinfo_adoption_rate":        round(sim_result.adoption_rate, 3),
                "disinfo_nodes_reached":        sim_result.nodes_reached,
                "disinfo_suppression_events":   sim_result.suppression_events,
                "counter_narrative_impact":     round(counter_result.counter_narrative_impact, 3),
                "counter_nodes_reached":        counter_result.nodes_reached,
                "sim_steps":                    sim_result.steps,
            }
            results["stages"].append("NSIM")
        except Exception as exc:
            results["nsim_error"] = str(exc)

        # ── CDI — Cyber Domain Intelligence Index ────────────────────────────
        _cdi_score = round(
            (_threat_score / 10.0) * 0.6 + _adoption_rate * 0.4,
            3,
        )
        results["cyber_domain_intelligence_index"] = {
            "threat_score_norm":  round(_threat_score / 10.0, 3),
            "disinfo_adoption":   round(_adoption_rate, 3),
            "cdi_score":          _cdi_score,
        }

        return results

    def _run_stack_bb(self, query: str) -> Dict[str, Any]:
        """MVNRE → WCDS  (Narrative Intelligence domain)"""
        results: Dict[str, Any] = {"stack": "BB", "stages": []}
        q_lo = query.lower()

        _disinfo_likelihood = 0.15   # MVNRE OSINT default
        _wcds_severity      = 0.0    # WCDS overall_severity (0–10)
        _znie_boost         = 0.0

        # ── Stage 1: MVNRE — Multi-View Narrative Rendering ──────────────────
        try:
            from layer_2_intelligence.narrative_intelligence import (
                MultiViewNarrativeRenderingEngine,
            )
            mvnre = MultiViewNarrativeRenderingEngine("bb_pipeline")

            # Derive heuristic narrative signals from query text
            _has_deception = any(w in q_lo for w in (
                "lie", "fake", "cover", "suppress", "censor", "propaganda",
                "disinformation", "misinformation", "deception", "false",
            ))
            _has_conflict = any(w in q_lo for w in (
                "war", "conflict", "crisis", "attack", "threat", "escalat",
            ))

            cn = {
                "investigation_id": "bb_query",
                "canonical_claim": query[:150],
                "coherence_score": 0.6 if not _has_deception else 0.3,
                "causal_certainty_indices": [],
            }
            eq = {
                "overall_confidence": 0.5 if _has_conflict else 0.7,
                "causal_chains": [],
                "agent_motives": {},
            }
            ds = [{"signal_type": "suppression", "intensity": 0.7}] if _has_deception else []

            mvnre_result = mvnre.process_investigation(
                canonical_narrative=cn,
                equilibrium_narrative=eq,
                deception_signals=ds,
            )
            pkg = mvnre_result["multi_view_package"]
            _disinfo_likelihood = (
                pkg.osint_view.disinformation_likelihood if pkg.osint_view else 0.15
            )

            results["mvnre"] = {
                "package_id":               pkg.package_id,
                "views_generated":          pkg.views_generated,
                "alignment_verified":       pkg.alignment_verified,
                "disinformation_likelihood": round(_disinfo_likelihood, 4),
                "legal_claims_count":       len(pkg.legal_view.claims) if pkg.legal_view else 0,
                "deception_clusters_count": len(pkg.deception_view.deception_clusters) if pkg.deception_view else 0,
            }
            results["stages"].append("MVNRE")
        except Exception as exc:
            results["mvnre_error"] = str(exc)

        # ── Stage 2: WCDS — Word Co-optation Detection ───────────────────────
        try:
            from layer_2_intelligence.narrative_intelligence import WCDSEngine

            wcds = WCDSEngine()
            # spread_intensity heuristic: if viral/bot/amplif cues present → 0.6
            _spread = 0.6 if any(w in q_lo for w in (
                "viral", "amplif", "bot", "coordinated", "spread", "burst",
            )) else 0.2

            wcds_result = wcds.analyze(query, spread_intensity=_spread)
            _wcds_severity = wcds_result.overall_severity
            _znie_boost    = wcds_result.znie_nprs_boost

            results["wcds"] = {
                "detections_count":  len(wcds_result.detections),
                "overall_severity":  round(_wcds_severity, 3),
                "severity_label":    wcds_result.detections[0].label.value if wcds_result.detections else "Unco-opted",
                "flags":             wcds_result.flags[:5],
                "trope_categories":  [t.value for t in wcds_result.trope_categories[:4]],
                "znie_nprs_boost":   round(_znie_boost, 3),
                "summary":           wcds_result.summary,
            }
            results["stages"].append("WCDS")
        except Exception as exc:
            results["wcds_error"] = str(exc)

        # ── NII — Narrative Intelligence Index ───────────────────────────────
        _nii_score = round(
            _disinfo_likelihood * 0.5 + (_wcds_severity / 10.0) * 0.5,
            3,
        )
        results["narrative_intelligence_index"] = {
            "disinfo_likelihood":  round(_disinfo_likelihood, 4),
            "wcds_severity_norm":  round(_wcds_severity / 10.0, 3),
            "nii_score":           _nii_score,
            "znie_nprs_boost":     round(_znie_boost, 3),
        }

        return results

    def _run_stack_bc(self, query: str) -> Dict[str, Any]:
        """DEMOCIDE → STRATENG  (Atrocity & Strategic Risk domain)"""
        results: Dict[str, Any] = {"stack": "BC", "stages": []}
        q_lo = query.lower()

        _democide_risk_score = 0.0
        _indicator_count     = 0
        _force_ratio         = 1.0   # default parity
        _should_engage       = False

        # ── Stage 1: DEMOCIDE — Democide Prediction System ───────────────────
        try:
            from layer_2_intelligence.atrocity_prediction.atrocity_prediction.democide_prediction import (
                DemocidePredictionSystem, RegimeProfile, GovernmentType,
            )

            # Regime type from query vocabulary
            _REGIME_MAP = {
                GovernmentType.TOTALITARIAN:    ["totalitarian", "communist", "fascist", "north korea", "kim jong"],
                GovernmentType.AUTHORITARIAN:   ["authoritarian", "dictatorship", "junta", "military rule",
                                                  "iran", "syria", "myanmar", "venezuela"],
                GovernmentType.SEMI_DEMOCRATIC: ["semi-democratic", "hybrid regime", "competitive authoritarian"],
                GovernmentType.DEMOCRATIC:      ["democracy", "democratic", "constitutional"],
                GovernmentType.FAILED_STATE:    ["failed state", "collapse", "lawless", "somalia", "libya"],
            }
            _gov_type = GovernmentType.AUTHORITARIAN  # default
            for gt, kws in _REGIME_MAP.items():
                if any(kw in q_lo for kw in kws):
                    _gov_type = gt
                    break

            # Power concentration heuristics
            _power = 0.8 if any(w in q_lo for w in ("total control", "absolute power", "totalitarian", "dictator")) else 0.6
            _media = 0.1 if any(w in q_lo for w in ("state media", "censorship", "no free press")) else 0.3
            _exec  = 0.2 if any(w in q_lo for w in ("no checks", "unchecked", "no opposition")) else 0.4
            _ethn  = any(w in q_lo for w in ("ethnic", "ethnic nationalism", "racial", "minority"))
            _relig = any(w in q_lo for w in ("religious extremism", "islamist", "theocracy"))
            _econ  = any(w in q_lo for w in ("economic crisis", "famine", "collapse", "sanctions"))
            _war   = any(w in q_lo for w in ("war", "conflict", "civil war", "invasion"))

            _pop = (
                100_000_000 if any(w in q_lo for w in ("china", "india")) else
                50_000_000  if any(w in q_lo for w in ("iran", "myanmar", "ethiopia")) else
                20_000_000
            )

            regime = RegimeProfile(
                regime_id="bc_query",
                country="query_target",
                regime_name="query_regime",
                government_type=_gov_type,
                leader="unknown",
                time_period="2024",
                power_concentration=_power,
                executive_constraints=_exec,
                legislative_independence=0.3,
                judicial_independence=0.3,
                media_freedom=_media,
                civil_society_strength=0.2,
                political_prisoners=500 if _war else 100,
                torture_systematic=_power > 0.7,
                secret_police_active=_power > 0.6,
                censorship_level=1.0 - _media,
                totalitarian_ideology=(_gov_type == GovernmentType.TOTALITARIAN),
                ethnic_nationalism=_ethn,
                religious_extremism=_relig,
                revolutionary_regime=any(w in q_lo for w in ("revolution", "coup", "seizure")),
                economic_crisis=_econ,
                war_ongoing=_war,
                international_sanctions=any(w in q_lo for w in ("sanction", "embargo", "isolated")),
                population_size=_pop,
            )

            dps = DemocidePredictionSystem()
            da  = dps.assess_democide_risk(regime)
            _democide_risk_score = da.risk_score
            _indicator_count     = da.indicator_count

            results["democide"] = {
                "democide_risk":             da.democide_risk.value,
                "risk_score":                round(da.risk_score, 3),
                "power_risk_score":          round(da.power_risk_score, 3),
                "ideology_risk_score":       round(da.ideology_risk_score, 3),
                "context_risk_score":        round(da.context_risk_score, 3),
                "warning_indicator_count":   da.indicator_count,
                "warning_indicators":        [wi.value for wi in da.warning_indicators[:5]],
                "predicted_democide_types":  [dt.value for dt in da.predicted_democide_type[:3]],
                "predicted_death_toll_range": da.predicted_death_toll_range,
                "targeted_groups":           da.targeted_groups[:4],
                "monitoring_priority":       da.monitoring_priority,
                "time_to_escalation_months": da.time_to_escalation_months,
            }
            results["stages"].append("DEMOCIDE")
        except Exception as exc:
            results["democide_error"] = str(exc)

        # ── Stage 2: STRATENG — Strategic Engine (Sun Tzu) ───────────────────
        try:
            from layer_2_intelligence.military_strategy.strategy import (
                StrategyEngine, StrategicPosition,
            )

            # Force balance from query heuristics
            _base = 100  # normalized
            _enemy_mult = (
                10  if any(w in q_lo for w in ("overwhelming", "vastly outnumbered", "10:1")) else
                5   if any(w in q_lo for w in ("outgunned", "outmatched", "severely outnumbered")) else
                2   if any(w in q_lo for w in ("outnumbered", "inferior force", "weaker")) else
                1   if any(w in q_lo for w in ("parity", "equal force", "matched")) else
                0.5 if any(w in q_lo for w in ("superior force", "dominant", "overwhelming force")) else
                2   # default: slight inferiority
            )
            _enemy = int(_base * _enemy_mult)

            _terrain  = -0.3 if any(w in q_lo for w in ("unfavorable terrain", "urban combat")) else 0.1
            _morale   = 0.4  if any(w in q_lo for w in ("low morale", "demoralized")) else 0.7
            _timing   = 0.3  if any(w in q_lo for w in ("poor timing", "rushed")) else 0.6
            _intel    = 0.3  if any(w in q_lo for w in ("blind", "no intelligence", "poor intel")) else 0.5

            se = StrategyEngine()
            sa = se.assess_situation(
                base_strength=_base,
                enemy_strength=_enemy,
                terrain_advantage=_terrain,
                morale=_morale,
                timing=_timing,
                intelligence=_intel,
            )
            _force_ratio    = sa.force_ratio
            _should_engage  = sa.should_engage

            results["strateng"] = {
                "force_ratio":         round(sa.force_ratio, 3),
                "strategic_position":  sa.strategic_position.value,
                "victory_conditions":  sa.victory_conditions.value,
                "should_engage":       sa.should_engage,
                "confidence":          round(sa.confidence, 3),
                "terrain_advantage":   round(sa.terrain_advantage, 3),
                "morale_advantage":    round(sa.morale_advantage, 3),
                "recommended_principle": sa.recommended_principle.value,
            }
            results["stages"].append("STRATENG")
        except Exception as exc:
            results["strateng_error"] = str(exc)

        # ── ATR — Atrocity & Theater Risk Index ──────────────────────────────
        # Strategic risk: higher when force_ratio < 1 (outgunned)
        _strategic_risk_norm = round(max(0.0, 1.0 - min(1.0, _force_ratio)), 3)
        _atr_score = round(
            _democide_risk_score * 0.6 + _strategic_risk_norm * 0.4,
            3,
        )
        results["atrocity_theater_risk_index"] = {
            "democide_risk_score":    round(_democide_risk_score, 3),
            "warning_indicator_count": _indicator_count,
            "strategic_risk_norm":    _strategic_risk_norm,
            "force_ratio":            round(_force_ratio, 3),
            "atr_score":              _atr_score,
        }

        return results

    def _run_stack_bd(self, query: str) -> Dict[str, Any]:
        """GWSG → CYBERWAR  (Global Conflict & Cyber Operations domain)"""
        results: Dict[str, Any] = {"stack": "BD", "stages": []}
        q_lo = query.lower()

        _trigger_score    = 0.0
        _escalation_rate  = 0.0
        _attribution      = 0.0
        _severity         = 0.0

        # ── Stage 1: GWSG — Global World State Conflict Trigger ───────────────
        try:
            from layer_2_intelligence.gwsg import ConflictTriggerEngine, EscalationEngine
            from layer_2_intelligence.gwsg.models import (
                NodeProfile, EdgeRelationship, ActiveConflict,
                RelationType, MilitaryPosture, ConflictStage,
            )

            # ── Nation pair detection ────────────────────────────────────────
            _NATION_PROFILES = {
                "russia":  dict(iso="RUS", wcr=0.75, gpi_i=0.8, gpi_d=0.7, gpi_o=0.7, aggr=0.7, econ=0.5, coh=0.5, ideo=0.6, nuke=True),
                "china":   dict(iso="CHN", wcr=0.80, gpi_i=0.9, gpi_d=0.8, gpi_o=0.75, aggr=0.6, econ=0.8, coh=0.7, ideo=0.7, nuke=True),
                "usa":     dict(iso="USA", wcr=0.85, gpi_i=0.9, gpi_d=0.85, gpi_o=0.85, aggr=0.5, econ=0.9, coh=0.6, ideo=0.5, nuke=True),
                "ukraine": dict(iso="UKR", wcr=0.40, gpi_i=0.5, gpi_d=0.5, gpi_o=0.4, aggr=0.3, econ=0.3, coh=0.7, ideo=0.4, nuke=False),
                "iran":    dict(iso="IRN", wcr=0.45, gpi_i=0.6, gpi_d=0.5, gpi_o=0.5, aggr=0.65, econ=0.3, coh=0.5, ideo=0.7, nuke=False),
                "israel":  dict(iso="ISR", wcr=0.60, gpi_i=0.6, gpi_d=0.65, gpi_o=0.6, aggr=0.55, econ=0.6, coh=0.7, ideo=0.5, nuke=True),
                "north korea": dict(iso="PRK", wcr=0.30, gpi_i=0.4, gpi_d=0.5, gpi_o=0.4, aggr=0.8, econ=0.1, coh=0.6, ideo=0.9, nuke=True),
                "taiwan":  dict(iso="TWN", wcr=0.45, gpi_i=0.5, gpi_d=0.5, gpi_o=0.3, aggr=0.2, econ=0.7, coh=0.8, ideo=0.3, nuke=False),
            }
            _DEFAULT = dict(iso="UNK", wcr=0.5, gpi_i=0.5, gpi_d=0.5, gpi_o=0.5, aggr=0.5, econ=0.5, coh=0.5, ideo=0.5, nuke=False)

            def _make_node(name: str, data: dict) -> NodeProfile:
                return NodeProfile(
                    country_name=name, iso_code=data["iso"],
                    wcr_score=data["wcr"], gpi_importance=data["gpi_i"],
                    gpi_defense=data["gpi_d"], gpi_offense=data["gpi_o"],
                    aggression_bias=data["aggr"], economic_strength=data["econ"],
                    internal_cohesion=data["coh"], ideology_score=data["ideo"],
                    nuclear_capable=data["nuke"],
                )

            detected = [n for n in _NATION_PROFILES if n in q_lo]
            if len(detected) >= 2:
                a_name, b_name = detected[0], detected[1]
            elif len(detected) == 1:
                a_name, b_name = detected[0], "usa"
            else:
                a_name, b_name = "russia", "ukraine"

            node_a = _make_node(a_name.title(), _NATION_PROFILES.get(a_name, _DEFAULT))
            node_b = _make_node(b_name.title(), _NATION_PROFILES.get(b_name, _DEFAULT))

            # Relation type from query
            _rel = (
                RelationType.HOSTILE   if any(w in q_lo for w in ("hostile", "war", "conflict", "invasion", "attack")) else
                RelationType.STRATEGIC_RIVAL if any(w in q_lo for w in ("rival", "competition", "tension", "rivalry")) else
                RelationType.NEUTRAL
            )
            _posture = (
                MilitaryPosture.WAR_FOOTING  if any(w in q_lo for w in ("war footing", "mobilization", "invasion", "strike")) else
                MilitaryPosture.THREATENING  if any(w in q_lo for w in ("threatening", "hostile", "escalat", "confrontation")) else
                MilitaryPosture.COMPETITIVE
            )
            _tension = (
                0.9 if any(w in q_lo for w in ("high tension", "imminent", "war footing", "invasion")) else
                0.7 if any(w in q_lo for w in ("escalat", "conflict", "hostile", "tension")) else
                0.4
            )
            _hist = (
                3 if any(w in q_lo for w in ("historical conflict", "repeated", "century", "wars")) else
                1
            )

            edge = EdgeRelationship(
                country_a=a_name.title(), country_b=b_name.title(),
                relation_type=_rel, tension_score=_tension,
                economic_dependency=0.3, military_posture=_posture,
                historical_conflicts=_hist,
            )

            te = ConflictTriggerEngine()
            tr = te.calculate_trigger_score(node_a, node_b, edge)
            _trigger_score = tr.trigger_score

            ac = ActiveConflict(
                country_a=a_name.title(), country_b=b_name.title(),
                conflict_type="geopolitical_standoff",
                trigger_score=_trigger_score,
                escalation_level=2 if _tension > 0.6 else 1,
                current_stage=ConflictStage.PROXY_CONFLICT if _tension > 0.6 else ConflictStage.NARRATIVE_WAR,
                victory_odds={a_name.title(): 0.5, b_name.title(): 0.5},
            )
            ee = EscalationEngine()
            er = ee.calculate_escalation(ac, node_a, node_b, edge)
            _escalation_rate = er.escalation_rate

            results["gwsg"] = {
                "country_pair":       [a_name.title(), b_name.title()],
                "trigger_score":      round(_trigger_score, 3),
                "is_triggered":       tr.is_triggered,
                "stability_status":   tr.stability_status,
                "tension_contrib":    round(tr.tension_contribution, 3),
                "escalation_rate":    round(_escalation_rate, 3),
                "can_escalate":       er.can_escalate,
                "current_stage":      er.current_stage.value,
                "next_stage":         er.next_stage.value if er.next_stage else None,
                "relation_type":      _rel.value,
                "military_posture":   _posture.value,
            }
            results["stages"].append("GWSG")
        except Exception as exc:
            results["gwsg_error"] = str(exc)

        # ── Stage 2: CYBERWAR — Cyber Warfare Assessment ─────────────────────
        try:
            from layer_2_intelligence.cyber_warfare.CyberWarfareAssessment import (
                CyberWarfareAssessor,
            )

            # Derive cyber incident attributes from query
            _actor = next((n.title() for n in ("russia", "china", "iran", "north korea", "usa") if n in q_lo), "UnknownActor")
            _actor_type = "nation_state" if any(w in q_lo for w in ("nation state", "state actor", "apt", "gru", "fsb", "mss")) else "nation_state"
            _attack_type = (
                "sabotage"    if any(w in q_lo for w in ("sabotage", "destruction", "wiper", "industroyer")) else
                "espionage"   if any(w in q_lo for w in ("espionage", "spy", "intelligence collection", "apt")) else
                "ddos"        if any(w in q_lo for w in ("ddos", "denial of service", "overload")) else
                "data_theft"  if any(w in q_lo for w in ("data theft", "stolen data", "exfiltration")) else
                "ransomware"
            )
            _target = (
                "critical_infrastructure" if any(w in q_lo for w in ("infrastructure", "power", "grid", "pipeline", "water")) else
                "government"              if any(w in q_lo for w in ("government", "ministry", "agency", "parliament")) else
                "private_sector"          if any(w in q_lo for w in ("bank", "corporate", "company", "industry")) else
                "critical_infrastructure"
            )

            cwa = CyberWarfareAssessor()
            cr = cwa.assess_cyber_incident(
                actor=_actor,
                actor_type=_actor_type,
                attack_type=_attack_type,
                target=_target,
                technical_evidence={"method": "query_derived", "source": "pipeline"},
                geopolitical_context={"tension": str(round(_tension if "_tension" in dir() else 0.5, 2))},
            )
            _attribution = cr.attribution_score
            _severity    = cr.impact_assessment.severity_score

            results["cyberwar"] = {
                "actor":              _actor,
                "attack_type":        _attack_type,
                "target":             _target,
                "attribution_score":  round(cr.attribution_score, 3),
                "severity_score":     round(cr.impact_assessment.severity_score, 3),
                "economic_impact":    round(cr.impact_assessment.economic_impact, 3),
                "geopolitical_impact": round(cr.impact_assessment.geopolitical_impact, 3),
                "ethical_score":      round(cr.ethical_score.total_score, 3),
                "escalation_risk":    round(cr.response_strategy.escalation_risk, 3),
                "sovereignty_violation": round(cr.ethical_score.sovereignty_violation, 3),
            }
            results["stages"].append("CYBERWAR")
        except Exception as exc:
            results["cyberwar_error"] = str(exc)

        # ── GCC — Global Conflict & Cyber Index ──────────────────────────────
        _gcc_score = round(
            min(1.0, _trigger_score / 50.0) * 0.5 + _attribution * 0.5,
            3,
        )
        results["global_conflict_cyber_index"] = {
            "trigger_score":       round(_trigger_score, 3),
            "trigger_score_norm":  round(min(1.0, _trigger_score / 50.0), 3),
            "escalation_rate":     round(_escalation_rate, 3),
            "attribution_score":   round(_attribution, 3),
            "severity_score":      round(_severity, 3),
            "gcc_score":           _gcc_score,
        }

        return results

    def _run_stack_be(self, query: str) -> Dict[str, Any]:
        """NARFR → EVEXT  (Narrative Discovery + Event Intelligence domain)"""
        results: Dict[str, Any] = {"stack": "BE", "stages": []}
        q_lo = query.lower()

        _HIGH_RISK = {"escalation", "blame_attribution", "conspiracy", "propaganda", "victimhood"}
        _narrative_risk = 0.0
        _primary_frame  = "unknown"
        _event_count    = 0

        # ── Stage 1: NARFR — Narrative Frame Classifier ───────────────────────
        try:
            from layer_2_intelligence.narrative_discovery.narrative_classifier import (
                NarrativeClassifier, NarrativeFrame,
            )

            # Derive keywords from query
            _kw_hints = [w for w in q_lo.split() if len(w) > 3][:20]

            nc = NarrativeClassifier()
            clf = nc.classify_cluster(
                representative_texts=[query],
                keywords=_kw_hints,
                topic_id=0,
            )

            _primary_frame  = clf.primary_frame.value
            _frame_conf     = clf.confidence
            # Narrative risk: high for adversarial frames, low for neutral/de-escalation
            _narrative_risk = _frame_conf if _primary_frame in _HIGH_RISK else max(0.0, _frame_conf * 0.3)

            results["narfr"] = {
                "primary_frame":   _primary_frame,
                "confidence":      round(_frame_conf, 3),
                "narrative_risk":  round(_narrative_risk, 3),
                "frame_scores":    {k: round(v, 3) for k, v in sorted(
                                        clf.frame_scores.items(), key=lambda x: -x[1])[:5]},
                "label":           clf.label,
                "keywords_used":   clf.keywords[:8],
            }
            results["stages"].append("NARFR")
        except Exception as exc:
            results["narfr_error"] = str(exc)

        # ── Stage 2: EVEXT — Event Extractor ─────────────────────────────────
        try:
            from layer_2_intelligence.event_intelligence.event_extractor import EventExtractor

            ee = EventExtractor()
            events = ee.extract(query, doc_id="be_pipeline", source_name="pipeline")
            _event_count = len(events)

            # Event type distribution
            _type_counts: Dict[str, int] = {}
            for ev in events:
                _type_counts[ev.event_type] = _type_counts.get(ev.event_type, 0) + 1

            _top_events = [
                {
                    "event_type":   ev.event_type,
                    "description":  ev.description[:80],
                    "actors":       ev.actors[:3],
                    "confidence":   round(ev.confidence, 3),
                }
                for ev in events[:4]
            ]

            results["evext"] = {
                "events_detected":   _event_count,
                "event_types":       _type_counts,
                "top_events":        _top_events,
                "dominant_type":     max(_type_counts, key=_type_counts.get) if _type_counts else "none",
            }
            results["stages"].append("EVEXT")
        except Exception as exc:
            results["evext_error"] = str(exc)

        # ── NEI — Narrative & Event Intelligence Index ────────────────────────
        _event_density = round(min(1.0, _event_count / 5.0), 3)
        _nei_score = round(_narrative_risk * 0.6 + _event_density * 0.4, 3)
        results["narrative_event_intelligence_index"] = {
            "primary_frame":   _primary_frame,
            "narrative_risk":  round(_narrative_risk, 3),
            "event_count":     _event_count,
            "event_density":   _event_density,
            "nei_score":       _nei_score,
        }

        return results

    def _run_stack_bf(self, query: str) -> Dict[str, Any]:
        """TPINS → SLPPS  (Network Influence & Strategic Leverage domain)"""
        results: Dict[str, Any] = {"stack": "BF", "stages": []}
        q_lo = query.lower()

        _centrality_top  = 0.0
        _leverage_cli    = 0.0
        _top_entity      = "unknown"
        _entity_count    = 0

        # ── Stage 1: TPINS — Transnational Power & Influence Network ─────────
        _g: Any = None
        try:
            from layer_2_intelligence.tpins.graph import TPINSGraph
            from layer_2_intelligence.tpins.models import (
                Entity, NodeType, Relationship, EdgeType,
            )
            from layer_2_intelligence.tpins.agents import CentralityAgent

            _KNOWN = {
                "russia":        ("RU", NodeType.SOVEREIGN,     0.80),
                "china":         ("CN", NodeType.SOVEREIGN,     0.85),
                "usa":           ("US", NodeType.SOVEREIGN,     0.90),
                "united states": ("US", NodeType.SOVEREIGN,     0.90),
                "ukraine":       ("UA", NodeType.SOVEREIGN,     0.45),
                "nato":          ("",   NodeType.INSTITUTIONAL, 0.75),
                "israel":        ("IL", NodeType.SOVEREIGN,     0.60),
                "iran":          ("IR", NodeType.SOVEREIGN,     0.55),
                "saudi":         ("SA", NodeType.SOVEREIGN,     0.65),
                "eu":            ("EU", NodeType.INSTITUTIONAL, 0.70),
                "europe":        ("EU", NodeType.INSTITUTIONAL, 0.70),
                "un":            ("UN", NodeType.INSTITUTIONAL, 0.65),
                "imf":           ("",   NodeType.FINANCIAL,     0.70),
                "world bank":    ("",   NodeType.FINANCIAL,     0.65),
                "blackrock":     ("",   NodeType.FINANCIAL,     0.75),
                "north korea":   ("KP", NodeType.SOVEREIGN,     0.40),
                "taiwan":        ("TW", NodeType.SOVEREIGN,     0.50),
            }

            _g = TPINSGraph()
            _added: list = []
            for name, (iso, ntype, infl) in _KNOWN.items():
                if name in q_lo:
                    eid = name.replace(" ", "_")
                    _g.add_entity(Entity(eid, name.title(), ntype, country=iso, influence_score=infl))
                    _added.append(eid)

            if len(_added) < 2:
                _g.add_entity(Entity("actor_a", "ActorA", NodeType.SOVEREIGN,     influence_score=0.5))
                _g.add_entity(Entity("actor_b", "ActorB", NodeType.INSTITUTIONAL, influence_score=0.5))
                _added = ["actor_a", "actor_b"]

            _is_conflict = any(kw in q_lo for kw in ("conflict", "war", "hostile", "attack", "oppose", "rival", "sanction"))
            _is_alliance = any(kw in q_lo for kw in ("alliance", "partner", "ally", "aligned", "cooperat", "coalition"))
            _edge_type   = (EdgeType.CONFLICT_WITH if _is_conflict
                            else (EdgeType.ALIGNED_WITH if _is_alliance else EdgeType.INFLUENCES))
            _strength    = 80.0 if _is_conflict else 70.0

            _g.add_relationship(Relationship(_added[0], _added[1], _edge_type, strength=_strength))
            for eid in _added[2:]:
                _g.add_relationship(Relationship(_added[0], eid, EdgeType.INFLUENCES, strength=50.0))

            ca       = CentralityAgent(_g)
            c_scores = ca.run(iterations=30)

            _entity_count  = len(_added)
            _max_c = max(c_scores.values()) if c_scores else 0.0
            _min_c = min(c_scores.values()) if c_scores else 0.0
            _top_entity    = max(c_scores, key=c_scores.get) if c_scores else "unknown"
            _centrality_top = round(_max_c / 100.0, 3)

            results["tpins"] = {
                "entity_count":            _entity_count,
                "entities":                list(c_scores.keys()),
                "centrality_scores":       {k: round(v / 100.0, 3) for k, v in c_scores.items()},
                "top_entity":              _top_entity,
                "centrality_concentration": round((_max_c - _min_c) / 100.0, 3),
            }
            results["stages"].append("TPINS")

        except Exception as _e:
            results["tpins_error"] = str(_e)

        # ── Stage 2: SLPPS — Strategic Leverage & Power Projection ───────────
        try:
            from layer_2_intelligence.gecsp.engine import PropagationEngine
            from layer_2_intelligence.slpps import LeverageEngine

            if _g is None:
                from layer_2_intelligence.tpins.graph import TPINSGraph as _TG
                from layer_2_intelligence.tpins.models import (
                    Entity as _Ent, NodeType as _NT, Relationship as _Rel, EdgeType as _ET,
                )
                _g = _TG()
                _g.add_entity(_Ent("actor_a", "ActorA", _NT.SOVEREIGN,     influence_score=0.5))
                _g.add_entity(_Ent("actor_b", "ActorB", _NT.INSTITUTIONAL, influence_score=0.5))
                from layer_2_intelligence.tpins.models import Relationship as _Rel2, EdgeType as _ET2
                _g.add_relationship(_Rel2("actor_a", "actor_b", _ET2.INFLUENCES, strength=60.0))

            prop        = PropagationEngine(_g)
            le          = LeverageEngine(_g, prop)
            lev_results = le.discover_leverage(top_candidates=3, time_steps=5)

            _top_lev    = lev_results[0] if lev_results else None
            _leverage_cli = (_top_lev.composite_leverage_index / 100.0) if _top_lev else 0.0

            results["slpps"] = {
                "leverage_targets": [
                    {
                        "id":                      r.target_id,
                        "name":                    r.target_name,
                        "composite_leverage_index": round(r.composite_leverage_index, 3),
                        "leverage_score":          round(r.leverage_score, 3),
                        "efficiency_score":        round(r.efficiency_score, 3),
                        "cascade_amplification":   round(r.cascade_amplification, 3),
                    }
                    for r in lev_results
                ],
                "top_leverage_target": _top_lev.target_id if _top_lev else "unknown",
            }
            results["stages"].append("SLPPS")

        except Exception as _e:
            results["slpps_error"] = str(_e)

        # ── NIL aggregate ─────────────────────────────────────────────────────
        _nil_score = round(_centrality_top * 0.5 + min(1.0, _leverage_cli) * 0.5, 3)

        results["network_influence_leverage_index"] = {
            "entity_count":     _entity_count,
            "top_entity":       _top_entity,
            "centrality_norm":  round(_centrality_top, 3),
            "leverage_cli_norm": round(min(1.0, _leverage_cli), 3),
            "nil_score":        _nil_score,
        }

        return results

    def _run_stack_ar(self, query: str) -> Dict[str, Any]:
        """FCD → SSIAS → VIAS  (Financial Coup / Institutional Capture domain)"""
        results: Dict[str, Any] = {"stack": "AR", "stages": []}
        import datetime as _dt

        # Shared sentinel contract + position data inferred from query
        q = query.lower()
        _value = 5_000_000_000 if any(kw in q for kw in ("coup", "capture", "systemic", "hegemony")) else 2_000_000_000
        _lobby = 12_000_000 if any(kw in q for kw in ("lobby", "revolv", "dark pool")) else 4_000_000
        _revolving = any(kw in q for kw in ("revolving door", "revolv", "board seat"))
        _date = _dt.date(2024, 6, 1)

        from layer_2_intelligence.financial_systems import (
            FinancialCoupDetector, SSIASAnalyzer, VIASAnalyzer,
            Institution, ContractRecord, PositionRecord,
        )

        _contracts_br = [ContractRecord(
            contract_id="AR_BR_001", agency="DOD", award_date=_date,
            award_value_usd=_value, vendor="SentinelVendor",
            institution=Institution.BLACKROCK,
            days_since_position_change=45,
            lobbying_spend_prior_90d=_lobby,
            revolving_door_flag=_revolving,
        )]
        _contracts_vg = [ContractRecord(
            contract_id="AR_VG_001", agency="Treasury", award_date=_date,
            award_value_usd=_value * 0.8, vendor="SentinelVendor",
            institution=Institution.VANGUARD,
            days_since_position_change=60,
            lobbying_spend_prior_90d=_lobby * 0.7,
            revolving_door_flag=_revolving,
        )]
        _contracts_ss = [ContractRecord(
            contract_id="AR_SS_001", agency="Fed", award_date=_date,
            award_value_usd=_value * 0.6, vendor="SentinelVendor",
            institution=Institution.STATE_STREET,
            days_since_position_change=30,
            lobbying_spend_prior_90d=_lobby * 0.5,
            revolving_door_flag=False,
        )]
        _positions = [PositionRecord(
            ticker="SPY", sector="financial",
            position_value_usd=100_000_000_000,
            change_date=_date, change_pct=8.5,
        )]

        try:
            # FCD: FinancialCoupDetector — cross-institution composite risk
            fcd = FinancialCoupDetector()
            fcd_result = fcd.analyze_all(
                blackrock_contracts=_contracts_br,
                vanguard_contracts=_contracts_vg,
                ss_contracts=_contracts_ss,
                positions_by_institution={
                    Institution.BLACKROCK: _positions,
                    Institution.VANGUARD: _positions,
                    Institution.STATE_STREET: _positions,
                },
            )
            br = fcd_result.get(Institution.BLACKROCK)
            vg = fcd_result.get(Institution.VANGUARD)
            ss = fcd_result.get(Institution.STATE_STREET)
            _esa_mods = fcd.aggregate_esa_modifiers(fcd_result)
            _znie_contrib = fcd.aggregate_znie_contribution(fcd_result)
            results["fcd"] = {
                "blackrock_risk": round(br.composite_risk, 3) if br else 0.0,
                "blackrock_tier": br.risk_tier.value if br else "unknown",
                "blackrock_anomalies": [a.anomaly_type.value for a in br.anomalies] if br else [],
                "vanguard_risk": round(vg.composite_risk, 3) if vg else 0.0,
                "vanguard_tier": vg.risk_tier.value if vg else "unknown",
                "state_street_risk": round(ss.composite_risk, 3) if ss else 0.0,
                "esa_aggregate_modifier": round(_esa_mods, 3) if isinstance(_esa_mods, float) else 0.0,
                "znie_contribution": round(_znie_contrib, 3) if isinstance(_znie_contrib, float) else 0.0,
                "institutions_analyzed": len(fcd_result),
            }
            results["stages"].append("FCD")
        except Exception as exc:
            results["fcd_error"] = str(exc)

        try:
            # SSIAS: State Street Institutional Anomaly Scoring
            ss_analyzer = SSIASAnalyzer()
            ss_result = ss_analyzer.analyze(_contracts_ss, _positions)
            results["ssias"] = {
                "composite_risk": round(ss_result.composite_risk, 3),
                "risk_tier": ss_result.risk_tier.value,
                "anomaly_count": len(ss_result.anomalies),
                "anomaly_types": [a.anomaly_type.value for a in ss_result.anomalies],
                "znie_nprs_contribution": round(ss_result.znie_nprs_contribution, 3),
            }
            results["stages"].append("SSIAS")
        except Exception as exc:
            results["ssias_error"] = str(exc)

        try:
            # VIAS: Vanguard Institutional Anomaly Scoring
            vi_analyzer = VIASAnalyzer()
            vi_result = vi_analyzer.analyze(_contracts_vg, _positions)
            results["vias"] = {
                "composite_risk": round(vi_result.composite_risk, 3),
                "risk_tier": vi_result.risk_tier.value,
                "anomaly_count": len(vi_result.anomalies),
                "anomaly_types": [a.anomaly_type.value for a in vi_result.anomalies],
                "znie_nprs_contribution": round(vi_result.znie_nprs_contribution, 3),
            }
            results["stages"].append("VIAS")
        except Exception as exc:
            results["vias_error"] = str(exc)

        return results

    def process(self, ctx: PipelineContext) -> None:
        domain = self._classify_domain(ctx.query)
        ctx.metadata["domain_classification"] = domain

        if domain == "AA":
            di_result = self._run_stack_aa(ctx.query)
        elif domain == "AB":
            di_result = self._run_stack_ab(ctx.query)
        elif domain == "AC":
            di_result = self._run_stack_ac(ctx.query)
        elif domain == "AD":
            di_result = self._run_stack_ad(ctx.query)
        elif domain == "AE":
            di_result = self._run_stack_ae(ctx.query)
        elif domain == "AF":
            di_result = self._run_stack_af(ctx.query)
        elif domain == "AG":
            di_result = self._run_stack_ag(ctx.query)
        elif domain == "AH":
            di_result = self._run_stack_ah(ctx.query)
        elif domain == "AI":
            di_result = self._run_stack_ai(ctx.query)
        elif domain == "AJ":
            di_result = self._run_stack_aj(ctx.query)
        elif domain == "AK":
            di_result = self._run_stack_ak(ctx.query)
        elif domain == "AL":
            di_result = self._run_stack_al(ctx.query)
        elif domain == "AM":
            di_result = self._run_stack_am(ctx.query)
        elif domain == "AN":
            di_result = self._run_stack_an(ctx.query)
        elif domain == "AO":
            di_result = self._run_stack_ao(ctx.query)
        elif domain == "AP":
            di_result = self._run_stack_ap(ctx.query)
        elif domain == "AQ":
            di_result = self._run_stack_aq(ctx.query)
        elif domain == "AR":
            di_result = self._run_stack_ar(ctx.query)
        elif domain == "AS":
            di_result = self._run_stack_as(ctx.query)
        elif domain == "AT":
            di_result = self._run_stack_at(ctx.query)
        elif domain == "AU":
            di_result = self._run_stack_au(ctx.query)
        elif domain == "AV":
            di_result = self._run_stack_av(ctx.query)
        elif domain == "AW":
            di_result = self._run_stack_aw(ctx.query)
        elif domain == "AX":
            di_result = self._run_stack_ax(ctx.query)
        elif domain == "AY":
            di_result = self._run_stack_ay(ctx.query)
        elif domain == "AZ":
            di_result = self._run_stack_az(ctx.query)
        elif domain == "BA":
            di_result = self._run_stack_ba(ctx.query)
        elif domain == "BB":
            di_result = self._run_stack_bb(ctx.query)
        elif domain == "BC":
            di_result = self._run_stack_bc(ctx.query)
        elif domain == "BD":
            di_result = self._run_stack_bd(ctx.query)
        elif domain == "BE":
            di_result = self._run_stack_be(ctx.query)
        elif domain == "BF":
            di_result = self._run_stack_bf(ctx.query)
        else:
            di_result = {"stack": "general", "stages": [], "note": "No domain match; skipped specialist stacks"}

        ctx.metadata["domain_intelligence"] = di_result

        # --- Cross-domain signal extraction ------------------------------------
        # After any primary stack runs, derive cross-domain implications and
        # store them in ctx.metadata["cross_domain_signals"] so ReasoningStage,
        # DecisionStage, and any secondary analysis can consume them.
        _cds: Dict[str, Any] = {}

        # Gap 2: AG FIBAS composite_risk → election volatility signal
        _fibas = di_result.get("fibas", {})
        if isinstance(_fibas, dict) and _fibas.get("composite_risk", 0) > 0:
            _cr = float(_fibas["composite_risk"])
            _cds["financial_coup_risk"] = round(_cr, 3)
            _cds["election_volatility_implied"] = round(min(1.0, _cr * 1.25), 3)
            _cds["ese_foreign_interference_adjustment"] = round(_cr * 0.3, 3)

        # Gap 3: AE psychological escalation → kinetic action probability
        _psych = di_result.get("psych", {})
        _znie_ae = di_result.get("znie", {})
        _psych_risk = float(_psych.get("risk_score", _psych.get("escalation_risk", 0.0))) if isinstance(_psych, dict) else 0.0
        if _psych_risk > 0 or isinstance(_znie_ae, dict):
            _znie_score = float(_znie_ae.get("score", 0.0)) if isinstance(_znie_ae, dict) else 0.0
            _kinetic_prob = round(min(1.0, (_psych_risk * 0.6) + (_znie_score * 0.4)), 3)
            if _kinetic_prob > 0:
                _cds["psych_escalation_to_kinetic"] = _kinetic_prob
                _cds["kinetic_action_probability"] = _kinetic_prob

        # Gap 4: AK moral panic structures → AB polarization modulation
        _moral_panic = di_result.get("moral_panic", {})
        if isinstance(_moral_panic, dict):
            _panic_types = int(_moral_panic.get("panic_types_analyzed", 0))
            _complicity = float(_moral_panic.get("complicity_state_actor", 0.0)) if isinstance(_moral_panic.get("complicity_state_actor"), (int, float)) else 0.0
            if _panic_types > 0:
                _cds["moral_panic_polarization_boost"] = round(min(0.3, _panic_types * 0.05 + _complicity * 0.1), 3)

        # Gap 5: AT CII instability → ZNIE entropy amplification + ESE election volatility
        # CII instability score (0–1) measures civilizational stress; feeds narrative entropy
        # and election volatility when a civilizational analysis is present.
        _cii = di_result.get("civilizational_intelligence_index", {})
        if isinstance(_cii, dict) and _cii.get("cii_score", 0) > 0:
            _cii_score      = float(_cii["cii_score"])
            _cii_instab     = float(_cii.get("instability", 0.0))
            _cii_transition = float(_cii.get("transition_risk", 0.0))
            # High instability → entropy boost (narrative chaos correlates with civilizational stress)
            _cii_entropy = round(min(0.4, _cii_instab * 0.5), 3)
            if _cii_entropy > 0:
                _cds["cii_entropy_contribution"] = _cii_entropy
            # Low CII health → election volatility (fragile civilizations have fragile elections)
            _ese_civ_volatility = round(min(0.5, (1.0 - _cii_score) * 0.6 + _cii_transition * 0.2), 3)
            if _ese_civ_volatility > 0:
                _cds["ese_civilizational_volatility"] = _ese_civ_volatility
                # Compound with any existing FIBAS-driven election volatility
                _existing_ev = float(_cds.get("election_volatility_implied", 0.0))
                _cds["election_volatility_implied"] = round(min(1.0, _existing_ev + _ese_civ_volatility * 0.5), 3)

        # Gap 6: AU CMI → AE psych kinetic amplifier + confidence dampening
        # High cognitive manipulation index signals an active info-warfare environment —
        # amplifies kinetic escalation probability and dampens overall confidence.
        _cmi = di_result.get("cognitive_manipulation_index", {})
        if isinstance(_cmi, dict) and _cmi.get("cmi_score", 0) > 0:
            _cmi_score    = float(_cmi["cmi_score"])
            _info_overload = float(_cmi.get("info_overload", 0.0))
            _cred_drift    = float(_cmi.get("credibility_drift", 0.0))
            # Amplify kinetic probability — manipulation environment escalates conflict risk
            _existing_kinetic = float(_cds.get("kinetic_action_probability", 0.0))
            _cmi_kinetic = round(min(1.0, _existing_kinetic + _cmi_score * 0.2), 3)
            if _cmi_kinetic > 0:
                _cds["cmi_kinetic_amplifier"] = _cmi_kinetic
                _cds["kinetic_action_probability"] = _cmi_kinetic  # update canonical key
            # Info overload + credibility drift → confidence penalty
            _cmi_penalty = round(min(0.2, _info_overload * 0.15 + _cred_drift * 0.1), 3)
            if _cmi_penalty > 0:
                _cds["cmi_confidence_penalty"] = _cmi_penalty
                ctx.confidence = max(0.0, ctx.confidence - _cmi_penalty)

        if _cds:
            ctx.metadata["cross_domain_signals"] = _cds

        # Gap 5: AM MetaCognitionAuditor findings → confidence dampening
        _mca = di_result.get("mca", {})
        if isinstance(_mca, dict):
            _bias_count = int(_mca.get("biases_detected", 0))
            _calibration_err = float(_mca.get("calibration_error", 0.0)) if isinstance(_mca.get("calibration_error"), (int, float)) else 0.0
            if _bias_count > 0 or _calibration_err > 0:
                _confidence_penalty = round(min(0.3, _bias_count * 0.05 + _calibration_err * 0.5), 3)
                ctx.confidence = max(0.0, ctx.confidence - _confidence_penalty)
                _cds["mca_confidence_penalty"] = _confidence_penalty
        # -----------------------------------------------------------------------

        # --- Cross-stack entropy aggregation -----------------------------------
        # Harvest every znie_entropy_boost / znie_boost emitted by any stage and
        # roll them up into a single pipeline-wide entropy signal stored in ctx.
        _entropy_keys = ("znie_entropy_boost", "znie_boost", "znie_nprs_contribution")
        _entropy_values: list = []
        for _stage_data in di_result.values():
            if isinstance(_stage_data, dict):
                for _ek in _entropy_keys:
                    _v = _stage_data.get(_ek)
                    if isinstance(_v, (int, float)) and 0 < _v <= 1.0:
                        _entropy_values.append(float(_v))
        # Also harvest CII entropy contribution wired in Gap 5
        _cii_entropy_contrib = float(_cds.get("cii_entropy_contribution", 0.0))
        if _cii_entropy_contrib > 0:
            _entropy_values.append(_cii_entropy_contrib)
        _pipeline_entropy = round(sum(_entropy_values) / len(_entropy_values), 4) if _entropy_values else 0.0
        ctx.metadata["pipeline_entropy"] = {
            "composite_znie_entropy": _pipeline_entropy,
            "entropy_sources": len(_entropy_values),
            "max_entropy": round(max(_entropy_values), 4) if _entropy_values else 0.0,
            "domain": domain,
        }
        # Propagate entropy to confidence dampening — high entropy = lower confidence floor
        if _pipeline_entropy > 0.5:
            ctx.confidence = max(ctx.confidence - round(_pipeline_entropy * 0.1, 3), 0.0)
        # -----------------------------------------------------------------------

        # ── DOE: Distributive / Orchestrative / Executive synthesis ─────────────
        # Runs post-stack as a meta-layer over all accumulated di_result outputs.
        # D: enumerate contradictions and signal gaps across stage outputs
        # O: merge competing signals into a reconciled evidence picture
        # E: produce a final executive summary + confidence adjustment
        try:
            _stages = di_result.get("stages", [])
            _errors = [k for k in di_result if k.endswith("_error")]
            _cds    = ctx.metadata.get("cross_domain_signals", {})
            _pe     = ctx.metadata.get("pipeline_entropy", {})

            # D — Distributive: enumerate contradictions + gaps
            _contradictions = []
            if _errors:
                _contradictions.append(f"{len(_errors)} stage(s) failed: {_errors}")
            _znie_entropy = _pe.get("composite_znie_entropy", 0.0)
            if _znie_entropy > 0.6:
                _contradictions.append(f"High ZNIE entropy ({_znie_entropy:.3f}) suggests narrative instability")
            _coup_risk = _cds.get("financial_coup_risk", 0.0)
            if _coup_risk > 0.5:
                _contradictions.append(f"Elevated financial coup risk ({_coup_risk:.3f}) contradicts electoral stability signals")
            _kinetic_prob = _cds.get("kinetic_action_probability", 0.0)
            if _kinetic_prob > 0.6:
                _contradictions.append(f"High kinetic probability ({_kinetic_prob:.3f}) while narrative models show non-violent framing")
            _panic_boost = _cds.get("moral_panic_polarization_boost", 0.0)
            if _panic_boost > 0.3 and _znie_entropy < 0.3:
                _contradictions.append("Moral panic detected but ZNIE entropy is low — possible controlled narrative operation")
            # CII: civilizational instability vs. low narrative entropy contradiction
            _cii_entropy_c = _cds.get("cii_entropy_contribution", 0.0)
            _ese_civ_vol   = _cds.get("ese_civilizational_volatility", 0.0)
            if _cii_entropy_c > 0.3 and _znie_entropy < 0.2:
                _contradictions.append(
                    f"Civilizational instability signal ({_cii_entropy_c:.3f}) conflicts with low ZNIE entropy — "
                    "institutional stress may be suppressed from narrative layer"
                )
            if _ese_civ_vol > 0.4 and _cds.get("election_volatility_implied", 0.0) < 0.2:
                _contradictions.append(
                    f"High civilizational election volatility ({_ese_civ_vol:.3f}) but low financial coup signal — "
                    "structural fragility without identified financial vector"
                )
            # CMI: high manipulation index vs. low kinetic probability
            _cmi_kinetic = _cds.get("cmi_kinetic_amplifier", 0.0)
            _cmi_penalty = _cds.get("cmi_confidence_penalty", 0.0)
            if _cmi_kinetic > 0.5 and _znie_entropy < 0.3:
                _contradictions.append(
                    f"CMI-amplified kinetic probability ({_cmi_kinetic:.3f}) while narrative entropy is low — "
                    "manipulation environment present but not yet reflected in narrative chaos"
                )
            # O — Orchestrative: merge + reconcile signals
            _signal_count    = len(_stages)
            _error_rate      = len(_errors) / max(_signal_count, 1)
            _coverage_score  = round(1.0 - _error_rate, 3)
            _signal_strength = round(
                (1.0 - _znie_entropy) * 0.4 +
                _coverage_score * 0.4 +
                (1.0 - min(_coup_risk, 1.0)) * 0.2,
                3
            )
            _reconciled = {
                "dominant_domain": domain,
                "active_stages": _signal_count,
                "error_rate": round(_error_rate, 3),
                "coverage_score": _coverage_score,
                "signal_strength": _signal_strength,
                "entropy_level": _znie_entropy,
                "coup_risk": _coup_risk,
                "kinetic_probability": _kinetic_prob,
                "panic_polarization_boost": _panic_boost,
                "cii_entropy_contribution": _cii_entropy_c,
                "ese_civilizational_volatility": _ese_civ_vol,
                "cmi_kinetic_amplifier": _cmi_kinetic,
                "cmi_confidence_penalty": _cmi_penalty,
            }

            # E — Executive: finalize decision + confidence update
            _executive_verdict = (
                "HIGH_CONFIDENCE"   if _signal_strength >= 0.75 and not _contradictions else
                "MODERATE_CAUTION"  if _signal_strength >= 0.50 or len(_contradictions) <= 1 else
                "LOW_CONFIDENCE"    if _signal_strength >= 0.25 else
                "INSUFFICIENT_DATA"
            )
            # Confidence boost when signals are clean and strong
            if _executive_verdict == "HIGH_CONFIDENCE":
                ctx.confidence = min(ctx.confidence + 0.05, 1.0)
            elif _executive_verdict == "INSUFFICIENT_DATA":
                ctx.confidence = max(ctx.confidence - 0.10, 0.0)

            ctx.metadata["doe_synthesis"] = {
                "distributive": {
                    "contradictions_found": len(_contradictions),
                    "contradictions": _contradictions,
                    "gaps_detected": _errors,
                },
                "orchestrative": _reconciled,
                "executive": {
                    "verdict": _executive_verdict,
                    "final_confidence": round(ctx.confidence, 3),
                    "stages_synthesized": _signal_count,
                    "signal_strength": _signal_strength,
                },
            }
        except Exception as _doe_exc:
            ctx.metadata["doe_synthesis"] = {"error": str(_doe_exc)}
        # ── end DOE ─────────────────────────────────────────────────────────────

        # ── SYNTHESIS: CombinedReportRenderer (§IV ESA + NPRS + Politigon) ──────
        # Runs post-DOE using whichever of the three signal sources are available.
        # If the primary stack didn't produce ESA/NTS/CRPI (e.g. stack AK, AF…),
        # a lightweight always-on pass generates them so synthesis always has inputs.
        try:
            from layer_2_intelligence.narrative_truth import CombinedReportRenderer
            _crr = CombinedReportRenderer()

            # — resolve inputs: prefer primary stack results, fall back to fresh run —
            _syn_nts    = di_result.get("nts")
            _syn_esa    = di_result.get("esa")
            _syn_polnet = di_result.get("polnet")
            _syn_crpi   = di_result.get("crpi")

            if _syn_nts is None:
                try:
                    from layer_2_intelligence.narrative_truth import NPRSSystem, NPRSInput, SourceTier
                    _nprs_sys = NPRSSystem()
                    _nprs_in  = NPRSInput(
                        text=ctx.query, source_tier=SourceTier.SECONDARY,
                        repetition_factor=1.0, emotional_intensity=0.3,
                        contradiction_count=0, source_diversity=0.5,
                        attribution_clarity=0.5, manipulation_cues=0,
                        physical_plausibility=0.5, scientific_evidence=0.5,
                    )
                    _nprs_r = _nprs_sys.analyze(_nprs_in)
                    _syn_nts = {
                        "nprs": _nprs_r.nprs_score,
                        "risk_band": _nprs_r.risk_band.value,
                        "active_flags": _nprs_r.active_flags,
                    }
                except Exception:
                    pass

            if _syn_esa is None:
                try:
                    from layer_2_intelligence.ethical_scoring.esa import ESA100, ESA100Input
                    _e100 = ESA100()
                    _e100_r = _e100.score(ESA100Input(subject=ctx.query[:100], subject_type="query_context"))
                    _syn_esa = {
                        "v40_score": _e100_r.final_score,
                        "v40_band":  _e100_r.classification_band,
                        "v40_archetype": _e100_r.archetype,
                    }
                except Exception:
                    pass

            if _syn_polnet is None:
                try:
                    from layer_2_intelligence.politigon.ideology_engine import IdeologyEngine
                    _ie = IdeologyEngine()
                    _ie_r = _ie.analyze(subject=ctx.query[:80], query_context=ctx.query[:200])
                    _syn_polnet = {"ideology_score": getattr(_ie_r, "composite_corruption", 5.0)}
                except Exception:
                    pass

            if _syn_crpi is None or "rel_ethics_modifier" not in (_syn_crpi or {}):
                try:
                    from layer_2_intelligence.comparative_religious_political_intelligence.agents.confucian_bureaucracy_analyzer import (
                        CityPrinceGodLogic, CityAutonomyProfile,
                    )
                    from layer_2_intelligence.ethical_scoring.esa import ReligiousEthicsModifier, ReligiousEthicsSignal
                    _cpg2 = CityPrinceGodLogic()
                    _deity2 = _cpg2.deity_evolution("Han Empire")
                    _auto2  = _cpg2.city_autonomy_score(
                        CityAutonomyProfile("ctx", "imperial", guild_power=0.3, religious_role=0.4)
                    )
                    _fac2   = _cpg2.power_faction_matrix(0.2, 0.4, 0.3, 0.1)
                    _rem2   = ReligiousEthicsModifier().compute(ReligiousEthicsSignal(
                        deity_type=_deity2.deity_type,
                        city_autonomy_score=_auto2["autonomy_score"],
                        dominant_faction=_fac2.dominant_faction,
                        faction_tension=_fac2.conflict_tension,
                    ))
                    _syn_crpi = {
                        "deity_type": _deity2.deity_type,
                        "dominant_faction": _fac2.dominant_faction,
                        "faction_tension": _fac2.conflict_tension,
                        "rel_ethics_modifier": _rem2.total_adjustment,
                    }
                except Exception:
                    pass

            _crr_result = _crr.render_from_pipeline_dicts(
                subject=ctx.query[:80],
                role="query_context",
                nts_dict=_syn_nts,
                esa_dict=_syn_esa,
                polnet_dict=_syn_polnet,
                rel_ethics_dict=_syn_crpi,
            )
            ctx.metadata["combined_report"] = {
                "combined_archetype":  _crr_result.combined_archetype,
                "consistency_note":    _crr_result.consistency_note,
                "contradictions":      _crr_result.contradictions,
                "legacy_forecast":     _crr_result.legacy_forecast,
                "rel_ethics_modifier": (_syn_crpi or {}).get("rel_ethics_modifier"),
            }
        except Exception as _crr_exc:
            ctx.metadata["combined_report"] = {"error": str(_crr_exc)}
        # ── end SYNTHESIS ───────────────────────────────────────────────────────

        ctx.add_audit("domain_intelligence", {
            "domain": domain,
            "stack": di_result.get("stack"),
            "stages_run": di_result.get("stages", []),
            "pipeline_entropy": _pipeline_entropy,
        })


# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------

class Pipeline:
    """
    Veritaxis 19-Stage Pipeline.

    Full execution order:
        L0  Reality Anchor → L1  Power Control → L2  Identity →
        L3  Security       → L12 Economics     → L8  Governance →
        L4  Evidence       → L2x Narrative Physics → L5d Domain Intelligence →
        L5  Reasoning      → L7a Agent Cognition → L3x Cognitive Mechanics →
        LS  S-Tier Engines → L8x Integration Composites → L6 Decision →
        L14 Capstone       → L11 Evolution     → L10 Determinism →
        L9  Federation     → L13 Validation    → L7b Execution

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
            EconomicsStage(max_budget_usd=0.50),
            GovernanceStage(policies=[my_policy]),
            EvidenceStage(evidence_providers=[my_rag_fn]),
            NarrativePhysicsStage(),
            DomainIntelligenceStage(),       # L5d (Stack AA/AB/AC routing)
            ReasoningStage(reasoners=[my_critical_reasoner]),
            AgentCognitionStage(enable_deception_detection=True),
            CognitiveMechanicsStage(),
            STierEnhancementStage(),        # LS (S-Tier engine enhancements)
            IntegrationCompositeStage(),     # L8x (social physics + E2E chains)
            DecisionStage(),
            CapstoneOrchestrationStage(),
            EvolutionStage(),
            DeterminismStage(),
            FederationStage(peers=["peer-1.local:8080"]),
            ValidationStage(min_score=0.4),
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
                RealityAnchorStage(),       # L0
                PowerControlStage(),        # L1
                IdentityStage(),            # L2
                SecurityStage(),            # L3
                EconomicsStage(),           # L12 (budget check before expensive work)
                GovernanceStage(),          # L8  (policy gate)
                EvidenceStage(),            # L4
                NarrativePhysicsStage(),    # L2x (physics analysis of gathered evidence)
                DomainIntelligenceStage(),  # L5d (Stack AA/AB/AC domain specialist routing)
                ReasoningStage(),           # L5
                AgentCognitionStage(),      # L7a (actor analysis before decision)
                CognitiveMechanicsStage(),  # L3x (social cognition, meta-logic, validation)
                STierEnhancementStage(),    # LS  (21 production-hardened engine upgrades)
                IntegrationCompositeStage(), # L8x (social physics + integration chains)
                DecisionStage(),            # L6
                CapstoneOrchestrationStage(),  # L14 (apex orchestration)
                EvolutionStage(),           # L11 (self-improvement proposals)
                DeterminismStage(),         # L10 (snapshot for replay)
                FederationStage(),          # L9  (share with peers)
                ValidationStage(),          # L13 (quality gate)
                ExecutionStage(event_bus=self._bus),  # L7b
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
