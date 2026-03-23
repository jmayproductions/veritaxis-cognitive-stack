"""
NGIDS Models (NGIDS-001 through NGIDS-007)
Narrative Genesis & Injection Detection System — core data structures.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


# ── NGIDS-001: Origin Classification ──────────────────────────────────────────

class OriginType(Enum):
    INSTITUTIONAL = "institutional"   # Government, think tanks
    CORPORATE     = "corporate"       # PR, marketing campaigns
    JOURNALISTIC  = "journalistic"    # Investigative reporting
    GRASSROOTS    = "grassroots"      # Organic social emergence
    SYNTHETIC     = "synthetic"       # Coordinated campaigns, bots


class EntryPoint(Enum):
    PRESS_RELEASE    = "press_release"
    LEAKED_DOCUMENT  = "leaked_document"
    BREAKING_NEWS    = "breaking_news"
    INFLUENCER_POST  = "influencer_post"
    ANONYMOUS_ACCOUNT = "anonymous_account"


# ── NGIDS-004: Propagation Stages ─────────────────────────────────────────────

class PropagationStage(Enum):
    ORIGIN_NODE     = "origin_node"
    EARLY_AMPLIFIER = "early_amplifier"
    MID_TIER        = "mid_tier"
    MAINSTREAM      = "mainstream"
    FEEDBACK_LOOP   = "feedback_loop"


# ── NGIDS-005: NAC Classification ─────────────────────────────────────────────

class NACClass(Enum):
    SLOW_BURN         = "slow_burn"
    VIRAL_SPIKE       = "viral_spike"
    SUSTAINED_CAMPAIGN = "sustained_campaign"


# ── NGIDS-007: Injection Archetypes ───────────────────────────────────────────

class InjectionArchetype(Enum):
    TOP_DOWN       = "top_down"          # Institution → media → public
    BOTTOM_UP      = "bottom_up"         # Social → viral → media
    HYBRID_LOOP    = "hybrid_loop"       # Media ↔ social feedback
    STEALTH_SEEDING = "stealth_seeding"  # Small accounts → delayed amplification
    SHOCK_DROP     = "shock_drop"        # Sudden high-impact release


# ── NGIDS-001: Narrative Record ────────────────────────────────────────────────

@dataclass
class NarrativeRecord:
    """Core narrative entity — links to MSIS clusters."""
    narrative_id: str
    title:        str
    cluster_id:   str          # MSIS cluster reference
    origin_type:  OriginType
    entry_point:  EntryPoint
    notes:        str          = ""
    flags:        List[str]    = field(default_factory=list)


# ── NGIDS-002: First Signal Record (FSDE output) ──────────────────────────────

@dataclass
class FirstSignalRecord:
    """Earliest detected appearance of a narrative."""
    narrative_id:       str
    first_source:       str     # outlet_id or user/account identifier
    timestamp_iso:      str     # ISO 8601
    confidence:         float   # 0–1
    candidate_sources:  List[str] = field(default_factory=list)
    flags:              List[str] = field(default_factory=list)


# ── NGIDS-003: Narrative Injection Score ──────────────────────────────────────

@dataclass
class NISScore:
    """NIS = (TimingAnomaly + SourceCoordination + MessageUniformity + EarlyAmplificationSpike) / 4"""
    narrative_id:              str
    timing_anomaly:            float   # 0–100
    source_coordination:       float   # 0–100
    message_uniformity:        float   # 0–100
    early_amplification_spike: float   # 0–100
    raw_nis:                   float
    flags:                     List[str] = field(default_factory=list)
    notes:                     str       = ""

    @property
    def nis(self) -> float:
        return round(self.raw_nis, 2)


# ── NGIDS-004: Amplification Pathway Mapper ───────────────────────────────────

@dataclass
class PropagationEdge:
    """Directed edge in the narrative propagation graph."""
    source:           str
    target:           str
    from_stage:       PropagationStage
    to_stage:         PropagationStage
    time_delta_hours: float


@dataclass
class APMGraph:
    """Full propagation graph for one narrative."""
    narrative_id:              str
    origin_node:               str
    stages_observed:           List[PropagationStage]
    edges:                     List[PropagationEdge]
    time_to_mainstream_hours:  float
    amplifier_centrality:      float   # 0–100 (influence of early nodes)
    cross_tier_flow:           float   # 0–100 (rate of tier transitions)
    direction:                 str     # "top_down" / "bottom_up" / "hybrid"
    flags:                     List[str] = field(default_factory=list)


# ── NGIDS-005: Narrative Adoption Curve ───────────────────────────────────────

@dataclass
class NACCurve:
    """Logistic growth curve fit for narrative adoption."""
    narrative_id:     str
    k:                float     # growth rate
    t0:               float     # inflection point (hours from first signal)
    L:                float     # max reach (millions)
    predicted_reach_m: float    # reach at t = 2 * t0
    velocity_class:   NACClass
    flags:            List[str] = field(default_factory=list)


# ── NGIDS-006: Narrative Origin Credibility ───────────────────────────────────

@dataclass
class NOCrScore:
    """
    Credibility of the origin source.
    formula: (source_history + past_accuracy + transparency) / 3 * ((100 - affiliation_score) / 100)
    """
    narrative_id:      str
    source_id:         str
    source_history:    float   # 0–100 (higher = better track record)
    affiliation_score: float   # 0–100 (higher = more problematic ties)
    past_accuracy:     float   # 0–100
    transparency:      float   # 0–100
    credibility_score: float   # 0–100 (computed)
    flags:             List[str] = field(default_factory=list)
    notes:             str       = ""


# ── NGIDS-007: Archetype Record ───────────────────────────────────────────────

@dataclass
class ArchetypeRecord:
    """Injection archetype classification for a narrative."""
    narrative_id: str
    archetype:    InjectionArchetype
    confidence:   float
    evidence:     str
    flags:        List[str] = field(default_factory=list)


# ── NGIDS Registry ─────────────────────────────────────────────────────────────

@dataclass
class NGIDSRegistry:
    narratives:        Dict[str, NarrativeRecord]    = field(default_factory=dict)
    first_signals:     Dict[str, FirstSignalRecord]  = field(default_factory=dict)
    nis_scores:        Dict[str, NISScore]           = field(default_factory=dict)
    apm_graphs:        Dict[str, APMGraph]           = field(default_factory=dict)
    nac_curves:        Dict[str, NACCurve]           = field(default_factory=dict)
    nocr_scores:       Dict[str, NOCrScore]          = field(default_factory=dict)
    archetype_records: Dict[str, ArchetypeRecord]    = field(default_factory=dict)

    def summary(self) -> dict:
        return {
            "narratives":        len(self.narratives),
            "first_signals":     len(self.first_signals),
            "nis_scores":        len(self.nis_scores),
            "apm_graphs":        len(self.apm_graphs),
            "nac_curves":        len(self.nac_curves),
            "nocr_scores":       len(self.nocr_scores),
            "archetype_records": len(self.archetype_records),
        }

    def get_narratives_by_origin(self, origin_type: OriginType) -> List[NarrativeRecord]:
        return [n for n in self.narratives.values() if n.origin_type == origin_type]

    def get_top_down_narratives(self) -> List[str]:
        return [nid for nid, g in self.apm_graphs.items() if g.direction == "top_down"]

    def get_bottom_up_narratives(self) -> List[str]:
        return [nid for nid, g in self.apm_graphs.items() if g.direction == "bottom_up"]
