"""
MPSS Models (MPSS-001, MPSS-002, MPSS-006, MPSS-010)
Media Platform Spectrum System — core data structures.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


# ── MPSS-001: Narrative Spectrum Axes ─────────────────────────────────────────

class NPVAxis(Enum):
    """Six narrative dimensions.  Negative pole → positive pole."""
    ECONOMIC            = "economic"             # State ↔ Market
    GOVERNANCE          = "governance"           # Centralized ↔ Decentralized
    CULTURAL            = "cultural"             # Traditional ↔ Progressive
    GLOBAL_AXIS         = "global"               # National ↔ Globalist
    INSTITUTIONAL_TRUST = "institutional_trust"  # Skeptical ↔ Establishment
    NARRATIVE_STYLE     = "narrative_style"      # Analytical ↔ Emotional


# ── MPSS-002: Media Tiering ─────────────────────────────────────────────────

class MediaTier(Enum):
    TIER_1 = "tier_1"   # Legacy Institutional (TV networks, major newspapers)
    TIER_2 = "tier_2"   # Digital-Native Media (online publications)
    TIER_3 = "tier_3"   # Independent Journalism (Substack, blogs)
    TIER_4 = "tier_4"   # Influencer / YouTube Personalities
    TIER_5 = "tier_5"   # Aggregators / Meme Accounts


class ClusterLabel(Enum):
    ESTABLISHMENT       = "establishment"
    CENTER_LEFT         = "center_left"
    CENTER_RIGHT        = "center_right"
    POPULIST_LEFT       = "populist_left"
    POPULIST_RIGHT      = "populist_right"
    ANTI_ESTABLISHMENT  = "anti_establishment"
    FRINGE              = "fringe"
    INDEPENDENT         = "independent"


# ── MPSS-001: Narrative Position Vector (NPV) ─────────────────────────────────

@dataclass
class NarrativePositionVector:
    """6D vector (-100 to +100 per axis) representing baseline narrative stance."""
    economic:            float   # -100 (State)       to +100 (Market)
    governance:          float   # -100 (Centralised) to +100 (Decentralised)
    cultural:            float   # -100 (Traditional) to +100 (Progressive)
    global_axis:         float   # -100 (National)    to +100 (Globalist)
    institutional_trust: float   # -100 (Sceptical)   to +100 (Establishment)
    narrative_style:     float   # -100 (Analytical)  to +100 (Emotional)
    confidence:          float   = 1.0

    def as_list(self) -> List[float]:
        return [
            self.economic, self.governance, self.cultural,
            self.global_axis, self.institutional_trust, self.narrative_style,
        ]

    def magnitude(self) -> float:
        return round(math.sqrt(sum(v ** 2 for v in self.as_list())), 2)

    def distance_to(self, other: "NarrativePositionVector") -> float:
        return round(
            math.sqrt(sum((a - b) ** 2 for a, b in zip(self.as_list(), other.as_list()))),
            2,
        )

    @classmethod
    def from_list(cls, values: List[float], confidence: float = 1.0) -> "NarrativePositionVector":
        if len(values) != 6:
            raise ValueError(f"NPV requires exactly 6 values, got {len(values)}")
        return cls(*values, confidence=confidence)

    def blend(self, other: "NarrativePositionVector", alpha: float) -> "NarrativePositionVector":
        """EMA update: NPV_t = self*(1-alpha) + other*alpha."""
        blended = [
            min(100.0, max(-100.0, a * (1.0 - alpha) + b * alpha))
            for a, b in zip(self.as_list(), other.as_list())
        ]
        new_conf = round(min(self.confidence, other.confidence) * 0.95 + 0.05, 3)
        return NarrativePositionVector.from_list(blended, confidence=new_conf)


# ── MPSS-002: Media Outlet ─────────────────────────────────────────────────────

@dataclass
class MediaOutlet:
    """Baseline outlet record with tier classification and NPV."""
    outlet_id:          str
    name:               str
    tier:               MediaTier
    npv:                NarrativePositionVector
    editorial_control:  str     # "strong" / "moderate" / "weak"
    funding_model:      str     # "advertising" / "subscription" / "donations" / "mixed"
    audience_size_m:    float   # millions
    content_speed:      str     # "breaking" / "daily" / "weekly" / "variable"
    notes:              str     = ""
    flags:              List[str] = field(default_factory=list)


# ── MPSS-004: Drift Record ─────────────────────────────────────────────────────

@dataclass
class DriftRecord:
    """Result of one NDE drift computation for an outlet."""
    outlet_id:       str
    alpha:           float
    old_npv:         NarrativePositionVector
    new_npv:         NarrativePositionVector
    delta_magnitude: float
    drifted:         bool
    flags:           List[str] = field(default_factory=list)
    notes:           str       = ""


# ── MPSS-005: Cluster Record ───────────────────────────────────────────────────

@dataclass
class ClusterRecord:
    """Narrative ecosystem cluster."""
    cluster_id:  str
    label:       ClusterLabel
    centroid:    NarrativePositionVector
    member_ids:  List[str]
    cohesion:    float   # 0–100 (higher = tighter)
    notes:       str     = ""


# ── MPSS-006: Cross-Spectrum Interaction Score ─────────────────────────────────

@dataclass
class CSISScore:
    """CSIS = CrossCitations + Debates + SharedTopics - PolarizationDistance."""
    pair_id:               str    # "outlet_a::outlet_b"
    outlet_a:              str
    outlet_b:              str
    cross_citations:       float  # 0–100
    debates:               float  # 0–100
    shared_topics:         float  # 0–100
    polarization_distance: float  # NPV distance normalised 0–100
    raw_csis:              float
    flags:                 List[str] = field(default_factory=list)
    notes:                 str       = ""

    @property
    def csis(self) -> float:
        return round(self.raw_csis, 2)


# ── MPSS-010: Calibration Record ──────────────────────────────────────────────

@dataclass
class CalibrationRecord:
    """Bias-control and neutrality-audit metadata per outlet."""
    outlet_id:        str
    multi_source:     bool            # NPV derived from ≥3 independent sources
    temporal_check:   bool            # recalibrated within last 90 days
    outlier_flag:     bool            # outside expected ideological band for tier
    override:         Optional[str]   = None   # human-provided correction note
    confidence_score: float           = 1.0


# ── MPSS Registry ─────────────────────────────────────────────────────────────

@dataclass
class MPSSRegistry:
    outlets:       Dict[str, MediaOutlet]       = field(default_factory=dict)
    drift_records: Dict[str, DriftRecord]       = field(default_factory=dict)
    clusters:      Dict[str, ClusterRecord]     = field(default_factory=dict)
    csis_scores:   Dict[str, CSISScore]         = field(default_factory=dict)
    calibrations:  Dict[str, CalibrationRecord] = field(default_factory=dict)

    def summary(self) -> dict:
        return {
            "outlets":       len(self.outlets),
            "clusters":      len(self.clusters),
            "csis_pairs":    len(self.csis_scores),
            "drift_records": len(self.drift_records),
            "calibrations":  len(self.calibrations),
        }

    def get_outlets_by_tier(self, tier: MediaTier) -> List[MediaOutlet]:
        return [o for o in self.outlets.values() if o.tier == tier]

    def get_cluster_for_outlet(self, outlet_id: str) -> Optional[ClusterRecord]:
        for c in self.clusters.values():
            if outlet_id in c.member_ids:
                return c
        return None
