"""ANOCS models — 4 algorithm enums, dataclasses, and registry.

Stack Position 20 — Autonomous Narrative Orchestration & Control System.
The final autonomous intelligence layer: closed-loop self-optimizing cognitive engine.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict


# ── Operation & campaign types ────────────────────────────────────────────────

class OperationMode(Enum):
    PASSIVE_MONITOR    = "Passive Monitor"
    ACTIVE_DEFENSE     = "Active Defense"
    STRATEGIC_OFFENSE  = "Strategic Offense"
    AUTONOMOUS_CONTROL = "Autonomous Control"
    CRISIS_RESPONSE    = "Crisis Response"


class CampaignType(Enum):
    INFLUENCE_OPERATION = "Influence Operation"
    COUNTER_NARRATIVE   = "Counter Narrative"
    STRATEGIC_REFRAME   = "Strategic Reframe"
    BELIEF_CORRECTION   = "Belief Correction"
    RESILIENCE_BUILDING = "Resilience Building"
    SIMULATION_EXERCISE = "Simulation Exercise"


# ── Level enums (0-25 / 26-74 / 75-89 / 90-100) ──────────────────────────────

class ASOLevel(Enum):
    """Autonomous Strategy Optimization level."""
    BASELINE   = "Baseline"
    OPTIMIZING = "Optimizing"
    ADVANCED   = "Advanced"
    AUTONOMOUS = "Autonomous"


class NCELevel(Enum):
    """Narrative Control Effectiveness level."""
    INEFFECTIVE      = "Ineffective"
    MODERATE_CONTROL = "Moderate Control"
    HIGH_CONTROL     = "High Control"
    MAXIMUM_CONTROL  = "Maximum Control"


class ARLLevel(Enum):
    """Adaptive Response Latency level — lower score = faster = better."""
    ULTRA_FAST       = "Ultra Fast"
    RESPONSIVE       = "Responsive"
    MODERATE_LATENCY = "Moderate Latency"
    HIGH_LATENCY     = "High Latency"


class SLRLevel(Enum):
    """System Learning Rate level."""
    STATIC           = "Static"
    LEARNING         = "Learning"
    ACCELERATED      = "Accelerated"
    SELF_OPTIMIZING  = "Self Optimizing"


class SSELevel(Enum):
    """Simulation & Scenario Engine composite level."""
    SIMULATION_ONLY = "Simulation Only"
    PARTIAL_CONTROL = "Partial Control"
    FULL_CONTROL    = "Full Control"
    TOTAL_DOMINANCE = "Total Dominance"


# ── Level helpers ─────────────────────────────────────────────────────────────

def _aso_level(v: float) -> ASOLevel:
    if v <= 25: return ASOLevel.BASELINE
    if v < 75:  return ASOLevel.OPTIMIZING
    if v < 90:  return ASOLevel.ADVANCED
    return ASOLevel.AUTONOMOUS


def _nce_level(v: float) -> NCELevel:
    if v <= 25: return NCELevel.INEFFECTIVE
    if v < 75:  return NCELevel.MODERATE_CONTROL
    if v < 90:  return NCELevel.HIGH_CONTROL
    return NCELevel.MAXIMUM_CONTROL


def _arl_level(v: float) -> ARLLevel:
    """Lower ARL = faster response = better."""
    if v <= 25: return ARLLevel.ULTRA_FAST
    if v < 75:  return ARLLevel.RESPONSIVE
    if v < 90:  return ARLLevel.MODERATE_LATENCY
    return ARLLevel.HIGH_LATENCY


def _slr_level(v: float) -> SLRLevel:
    if v <= 25: return SLRLevel.STATIC
    if v < 75:  return SLRLevel.LEARNING
    if v < 90:  return SLRLevel.ACCELERATED
    return SLRLevel.SELF_OPTIMIZING


def _sse_level(v: float) -> SSELevel:
    if v <= 25: return SSELevel.SIMULATION_ONLY
    if v < 75:  return SSELevel.PARTIAL_CONTROL
    if v < 90:  return SSELevel.FULL_CONTROL
    return SSELevel.TOTAL_DOMINANCE


# ── Operation record ──────────────────────────────────────────────────────────

@dataclass
class OperationRecord:
    operation_id:   str
    name:           str
    operation_mode: OperationMode
    campaign_type:  CampaignType
    archetype:      str
    description:    str


# ── Algorithm records ─────────────────────────────────────────────────────────

@dataclass
class ASORecord:
    """Autonomous Strategy Optimization — strategic self-optimization capability."""
    strategy_alignment:    float  # coherence between goals and tactics
    resource_optimization: float  # efficiency of resource allocation
    decision_accuracy:     float  # correctness of autonomous decisions
    predictive_modeling:   float  # foresight accuracy for narrative trajectories
    aso:       float = field(init=False)
    aso_level: ASOLevel = field(init=False)

    def __post_init__(self):
        self.aso = (
            self.strategy_alignment +
            self.resource_optimization +
            self.decision_accuracy +
            self.predictive_modeling
        ) / 4.0
        self.aso_level = _aso_level(self.aso)


@dataclass
class NCERecord:
    """Narrative Control Effectiveness — dominance over the information space."""
    narrative_coverage:     float  # breadth of narrative reach
    belief_formation:       float  # influence on belief formation
    resonance_accuracy:     float  # accuracy of emotional resonance targeting
    sentiment_manipulation: float  # degree of sentiment guidance
    nce:       float = field(init=False)
    nce_level: NCELevel = field(init=False)

    def __post_init__(self):
        self.nce = (
            self.narrative_coverage +
            self.belief_formation +
            self.resonance_accuracy +
            self.sentiment_manipulation
        ) / 4.0
        self.nce_level = _nce_level(self.nce)


@dataclass
class ARLRecord:
    """Adaptive Response Latency — speed of detect-process-deploy-feedback loop.

    Lower values indicate faster response. ULTRA_FAST (≤25) is optimal.
    """
    detection_latency:  float  # time to detect narrative shift (normalized 0-100)
    processing_latency: float  # time to process and generate countermeasure
    deployment_latency: float  # time to deploy response across channels
    feedback_latency:   float  # time to receive and incorporate feedback
    arl:       float = field(init=False)
    arl_level: ARLLevel = field(init=False)

    def __post_init__(self):
        self.arl = (
            self.detection_latency +
            self.processing_latency +
            self.deployment_latency +
            self.feedback_latency
        ) / 4.0
        self.arl_level = _arl_level(self.arl)


@dataclass
class SLRRecord:
    """System Learning Rate — autonomous self-improvement and adaptation."""
    adaptation_index:        float  # speed of environmental adaptation
    pattern_knowledge:       float  # depth of learned narrative patterns
    behavioral_modeling:     float  # accuracy of adversary behavioral models
    autonomous_optimization: float  # degree of self-directed optimization
    slr:       float = field(init=False)
    slr_level: SLRLevel = field(init=False)

    def __post_init__(self):
        self.slr = (
            self.adaptation_index +
            self.pattern_knowledge +
            self.behavioral_modeling +
            self.autonomous_optimization
        ) / 4.0
        self.slr_level = _slr_level(self.slr)


@dataclass
class SSERecord:
    """Simulation & Scenario Engine — composite autonomous control capability.

    Formula: aso*0.35 + nce*0.30 + (100 - arl)*0.20 + slr*0.15
    The ARL is inverted so higher SSE always means stronger performance.
    """
    aso: float
    nce: float
    arl: float
    slr: float
    sse:       float = field(init=False)
    sse_level: SSELevel = field(init=False)

    def __post_init__(self):
        self.sse = (
            self.aso * 0.35 +
            self.nce * 0.30 +
            (100.0 - self.arl) * 0.20 +
            self.slr * 0.15
        )
        self.sse_level = _sse_level(self.sse)


# ── Registry ──────────────────────────────────────────────────────────────────

@dataclass
class ANOCSRegistry:
    """Central registry for all ANOCS operation profiles."""
    operations:  Dict[str, OperationRecord] = field(default_factory=dict)
    aso_records: Dict[str, ASORecord]       = field(default_factory=dict)
    nce_records: Dict[str, NCERecord]       = field(default_factory=dict)
    arl_records: Dict[str, ARLRecord]       = field(default_factory=dict)
    slr_records: Dict[str, SLRRecord]       = field(default_factory=dict)
    sse_records: Dict[str, SSERecord]       = field(default_factory=dict)

    def add(
        self,
        operation: OperationRecord,
        aso: ASORecord,
        nce: NCERecord,
        arl: ARLRecord,
        slr: SLRRecord,
    ) -> None:
        oid = operation.operation_id
        self.operations[oid]  = operation
        self.aso_records[oid] = aso
        self.nce_records[oid] = nce
        self.arl_records[oid] = arl
        self.slr_records[oid] = slr
        self.sse_records[oid] = SSERecord(
            aso=aso.aso, nce=nce.nce, arl=arl.arl, slr=slr.slr
        )
