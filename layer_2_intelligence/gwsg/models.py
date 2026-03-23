"""
GWSG-1.0 — Global War Simulation Grid: Core Data Models
=========================================================

Data structures for the simulation grid:
  - NODE: Country profile (WCR, WARTRAD, GPI, stability)
  - EDGE: Relationship vector (tension, dependency, posture)
  - ENGINE OUTPUTS: Trigger, Escalation, Outcome, Cascade results
  - SIMULATION STATE: Full grid snapshot per tick

All scoring is 0-100 unless noted.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional
from datetime import datetime


# ============================================================================
# ENUMS
# ============================================================================

class ConflictStage(Enum):
    """5-stage escalation ladder."""
    NARRATIVE_WAR = "narrative_war"
    ECONOMIC_WAR = "economic_war"
    PROXY_CONFLICT = "proxy_conflict"
    LIMITED_DIRECT = "limited_direct"
    FULL_WAR = "full_war"


class RelationType(Enum):
    """Diplomatic relationship classification."""
    ALLIED = "allied"
    PARTNER = "partner"
    NEUTRAL = "neutral"
    STRATEGIC_RIVAL = "strategic_rival"
    HOSTILE = "hostile"


class MilitaryPosture(Enum):
    """Military stance between nations."""
    COOPERATIVE = "cooperative"
    NEUTRAL = "neutral"
    COMPETITIVE = "competitive"
    THREATENING = "threatening"
    WAR_FOOTING = "war_footing"


class StabilityStatus(Enum):
    """Conflict trigger classification."""
    STABLE = "stable"
    COLD_CONFLICT = "cold_conflict"
    PROXY_CONFLICT = "proxy_conflict"
    DIRECT_CONFLICT = "direct_conflict"
    FULL_WAR = "full_war"


class HeatLevel(Enum):
    """Global heat map classification."""
    GREEN = "green"    # Stable (stability > 65)
    YELLOW = "yellow"  # Unstable (35-65)
    RED = "red"        # High conflict risk (< 35)


# ============================================================================
# NODE STRUCTURE (COUNTRY PROFILE)
# ============================================================================

@dataclass
class NodeProfile:
    """
    Country node in the simulation grid.

    Integrates:
      - WCR-100: Warfare Confidence Rating
      - WARTRAD-X: GPI (importance, defense, offense) + aggression
      - GECSP: Pressure points (via internal_cohesion, instability)
      - UNPS: Economic strength, nuclear capability
    """
    country_name: str
    iso_code: str

    # WCR-100 outputs
    wcr_score: float              # 0-100

    # WARTRAD-X outputs
    gpi_importance: float         # 0-100
    gpi_defense: float            # 0-100
    gpi_offense: float            # 0-100
    aggression_bias: float        # 0-100 (from psychology)

    # UNPS fields
    economic_strength: float      # 0-100
    internal_cohesion: float      # 0-100 (100 = highly unified)
    ideology_score: float         # -100 to 100 (authoritarian left ↔ liberal right)
    nuclear_capable: bool = False

    # WCR component scores (for cascade + pressure calculations)
    military_capability: float = 50.0
    sustainability_score: float = 50.0
    proxy_network_score: float = 0.0   # WCR PR component
    narrative_strength: float = 50.0   # WCR NI component

    # Derived state
    current_stability: float = 75.0    # Updated each tick
    active_conflicts: List[str] = field(default_factory=list)

    def __post_init__(self):
        for attr in [
            "wcr_score", "gpi_importance", "gpi_defense", "gpi_offense",
            "aggression_bias", "economic_strength", "internal_cohesion",
            "military_capability", "sustainability_score",
            "proxy_network_score", "narrative_strength", "current_stability",
        ]:
            val = getattr(self, attr)
            setattr(self, attr, max(0.0, min(100.0, float(val))))
        self.ideology_score = max(-100.0, min(100.0, float(self.ideology_score)))

    def instability_score(self) -> float:
        """Internal instability (0-100). Inverse of cohesion."""
        return 100.0 - self.internal_cohesion

    def composite_power(self) -> float:
        """Rough composite power index."""
        return (self.wcr_score * 0.35 + self.military_capability * 0.30
                + self.economic_strength * 0.20 + self.gpi_importance * 0.15)

    def heat_level(self) -> HeatLevel:
        if self.current_stability > 65:
            return HeatLevel.GREEN
        elif self.current_stability > 35:
            return HeatLevel.YELLOW
        else:
            return HeatLevel.RED

    def apply_stability_delta(self, delta: float):
        """Adjust stability, clamped to [0, 100]."""
        self.current_stability = max(0.0, min(100.0, self.current_stability + delta))


# ============================================================================
# EDGE STRUCTURE (RELATIONSHIP VECTOR)
# ============================================================================

@dataclass
class EdgeRelationship:
    """
    Relationship vector between two countries.

    Example:
        {
          "pair": ["USA", "China"],
          "relation_type": "strategic_rival",
          "tension_score": 75,
          "economic_dependency": 60,
          "military_posture": "competitive",
          "proxy_overlap": True
        }
    """
    country_a: str
    country_b: str
    relation_type: RelationType
    tension_score: float           # 0-100
    economic_dependency: float     # 0-100 (high = interdependent = war dampener)
    military_posture: MilitaryPosture
    proxy_overlap: bool = False
    treaty_binding: bool = False   # Formal mutual defense obligation
    has_nuclear_standoff: bool = False
    historical_conflicts: int = 0  # Number of past wars

    @property
    def pair_key(self) -> str:
        return f"{self.country_a}|{self.country_b}"

    def mirror_key(self) -> str:
        return f"{self.country_b}|{self.country_a}"

    def is_hostile(self) -> bool:
        return self.relation_type in (RelationType.HOSTILE, RelationType.STRATEGIC_RIVAL)

    def is_allied(self) -> bool:
        return self.relation_type in (RelationType.ALLIED, RelationType.PARTNER)


# ============================================================================
# ENGINE OUTPUT MODELS
# ============================================================================

@dataclass
class TriggerResult:
    """
    Output of Engine 1: Conflict Trigger Detector.

    Formula:
        TS = (Tension × 0.30) + (Resource Competition × 0.20)
           + (Ideological Clash × 0.15) + (WCR Imbalance × 0.20)
           + (Internal Instability × 0.15)

    Thresholds: < 40 Stable | 40-60 Cold | 60-80 Proxy | 80+ Direct
    """
    country_a: str
    country_b: str
    trigger_score: float
    stability_status: StabilityStatus
    tension_contribution: float
    resource_contribution: float
    ideological_contribution: float
    wcr_imbalance_contribution: float
    instability_contribution: float
    is_triggered: bool             # True if TS >= 60

    def label(self) -> str:
        if self.trigger_score < 40:
            return "STABLE"
        elif self.trigger_score < 60:
            return "COLD CONFLICT"
        elif self.trigger_score < 80:
            return "PROXY CONFLICT"
        else:
            return "DIRECT CONFLICT"

    def describe(self) -> str:
        return (f"{self.country_a} / {self.country_b}: "
                f"{self.label()} (TS={self.trigger_score:.1f})")


@dataclass
class EscalationResult:
    """
    Output of Engine 2: Escalation Ladder.

    Formula:
        ER = (Aggression Bias × 0.30) + (WCR Confidence × 0.25)
           + (Ally Involvement × 0.20) - (Economic Interdependence × 0.25)
    """
    conflict_pair: str
    escalation_rate: float         # 0-100
    current_stage: ConflictStage
    aggression_contribution: float
    wcr_contribution: float
    ally_contribution: float
    economic_dampener: float
    can_escalate: bool
    next_stage: Optional[ConflictStage] = None

    def describe(self) -> str:
        out = f"ER={self.escalation_rate:.1f} | Stage: {self.current_stage.value}"
        if self.can_escalate and self.next_stage:
            out += f" → {self.next_stage.value}"
        return out


@dataclass
class OutcomeProbability:
    """
    Output of Engine 3: Outcome Probability Engine.

    Formula (per nation):
        VS = (WCR × 0.30) + (Military Capability × 0.25)
           + (Geographic Advantage × 0.20) + (Allied Support × 0.15)
           + (Sustainability × 0.10)
    """
    country_a: str
    country_b: str
    country_a_victory: float       # % chance A wins
    stalemate: float               # % chance stalemate
    country_b_victory: float       # % chance B wins
    dominant_factor: str
    wcr_differential: float        # A minus B
    geographic_advantage: str      # Country with geo edge, or "even"
    sustainable: bool              # Can either side sustain prolonged war

    def to_dict(self) -> Dict:
        return {
            self.country_a: round(self.country_a_victory, 1),
            "stalemate": round(self.stalemate, 1),
            self.country_b: round(self.country_b_victory, 1),
        }

    def winner(self) -> str:
        if self.country_a_victory > self.country_b_victory + 10:
            return self.country_a
        elif self.country_b_victory > self.country_a_victory + 10:
            return self.country_b
        return "contested"


@dataclass
class CascadeEvent:
    """
    Output of Engine 4: Alliance Cascade.

    Represents a nation being pulled into conflict.
    """
    origin_conflict: str           # e.g. "USA vs China"
    triggered_nation: str
    involvement_type: str          # "auto" | "treaty" | "proxy"
    ally_of: str                   # Which side they support
    cascade_depth: int             # 1 = direct, 2 = indirect
    force_level: float             # 0-100 force commitment


@dataclass
class DestabilizationResult:
    """
    Output of Engine 5: Pressure Point Exploiter.

    Formula:
        DI = (Pressure Point Severity × 0.40)
           + (Proxy Reach × 0.30)
           + (Narrative Warfare Strength × 0.30)
    """
    attacker: str
    target: str
    destabilization_impact: float   # 0-100
    severity_contribution: float
    proxy_contribution: float
    narrative_contribution: float
    stability_delta: float          # Applied to target stability (negative)


# ============================================================================
# ACTIVE CONFLICT
# ============================================================================

@dataclass
class ActiveConflict:
    """
    Represents an active conflict between two nations.

    Output panel format:
        {
          "conflict": "USA vs China",
          "type": "Cold → Proxy",
          "trigger_score": 72,
          "escalation_level": 2,
          "victory_odds": {"USA": 55, "stalemate": 10, "China": 35}
        }
    """
    country_a: str
    country_b: str
    conflict_type: str
    trigger_score: float
    escalation_level: int           # 1-5
    current_stage: ConflictStage
    victory_odds: Dict[str, float]  # {country_a: %, stalemate: %, country_b: %}
    cascade_events: List[CascadeEvent] = field(default_factory=list)
    started_tick: int = 0
    duration_ticks: int = 0

    @property
    def pair(self) -> str:
        return f"{self.country_a} vs {self.country_b}"

    def to_dict(self) -> Dict:
        return {
            "conflict": self.pair,
            "type": self.conflict_type,
            "trigger_score": round(self.trigger_score, 1),
            "escalation_level": self.escalation_level,
            "stage": self.current_stage.value,
            "victory_odds": {k: round(v, 1) for k, v in self.victory_odds.items()},
            "cascade_count": len(self.cascade_events),
        }


# ============================================================================
# SIMULATION STATE
# ============================================================================

@dataclass
class SimulationTick:
    """Snapshot of global state after one simulation step."""
    tick: int
    active_conflicts: List[ActiveConflict]
    stability_map: Dict[str, float]   # country → stability (0-100)
    heat_map: Dict[str, HeatLevel]    # country → GREEN/YELLOW/RED
    insights: List[str]               # Strategic insight feed
    cascade_events: List[CascadeEvent]
    new_conflicts: List[str]
    resolved_conflicts: List[str]
    global_stability: float


@dataclass
class SimulationState:
    """Full simulation grid state — updated each tick."""
    current_tick: int = 0
    nodes: Dict[str, NodeProfile] = field(default_factory=dict)
    edges: Dict[str, EdgeRelationship] = field(default_factory=dict)  # "A|B" → edge
    active_conflicts: List[ActiveConflict] = field(default_factory=list)
    history: List[SimulationTick] = field(default_factory=list)
    global_stability: float = 75.0

    def add_node(self, node: NodeProfile):
        self.nodes[node.country_name] = node

    def add_edge(self, edge: EdgeRelationship):
        self.edges[edge.pair_key] = edge

    def get_edge(self, a: str, b: str) -> Optional[EdgeRelationship]:
        return self.edges.get(f"{a}|{b}") or self.edges.get(f"{b}|{a}")

    def get_all_pairs(self) -> List[tuple]:
        """Get all (country_a, country_b, edge) tuples."""
        seen = set()
        result = []
        for key, edge in self.edges.items():
            norm = tuple(sorted([edge.country_a, edge.country_b]))
            if norm not in seen:
                seen.add(norm)
                a_node = self.nodes.get(edge.country_a)
                b_node = self.nodes.get(edge.country_b)
                if a_node and b_node:
                    result.append((edge.country_a, edge.country_b, edge))
        return result

    def get_active_pair_keys(self) -> set:
        return {f"{c.country_a}|{c.country_b}" for c in self.active_conflicts}

    def recalculate_global_stability(self):
        if self.nodes:
            self.global_stability = (
                sum(n.current_stability for n in self.nodes.values()) / len(self.nodes)
            )
