"""
CEKS Models — Colonial Expansion Knowledge System.
Type system covering CEKS-001 through CEKS-005.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


class ColonialEra(Enum):
    AGE_OF_EXPLORATION     = "age_of_exploration"      # 1400–1600
    MERCANTILE_EXPANSION   = "mercantile_expansion"    # 1600–1750
    INDUSTRIAL_COLONIALISM = "industrial_colonialism"  # 1750–1900
    HIGH_IMPERIALISM       = "high_imperialism"        # 1880–1945
    DECOLONIZATION         = "decolonization"          # 1945–1975
    NEO_COLONIAL           = "neo_colonial"            # 1975–2000
    CONTEMPORARY           = "contemporary"            # 2000–present


class ControlType(Enum):
    DIRECT_RULE       = "direct_rule"        # Military governance
    CORPORATE_RULE    = "corporate_rule"     # Chartered companies
    FINANCIAL_CONTROL = "financial_control"  # Debt / currency
    PROXY_GOVERNANCE  = "proxy_governance"   # Local elite capture
    NARRATIVE_CONTROL = "narrative_control"  # Media / education


class ExtractionMechanism(Enum):
    RESOURCE_PLUNDER      = "resource_plunder"
    FORCED_LABOR          = "forced_labor"
    TRADE_MONOPOLY        = "trade_monopoly"
    INDUSTRY_SUPPRESSION  = "industry_suppression"
    CURRENCY_CONTROL      = "currency_control"
    DEBT_IMPOSITION       = "debt_imposition"
    TARIFF_COERCION       = "tariff_coercion"
    LAND_SEIZURE          = "land_seizure"


class LifecycleStage(Enum):
    EXPLORATION              = "exploration"
    TRADE_ENTRY              = "trade_entry"
    ECONOMIC_FOOTHOLD        = "economic_foothold"
    POLITICAL_INFLUENCE      = "political_influence"
    MILITARY_ENFORCEMENT     = "military_enforcement"
    FULL_EXTRACTION          = "full_extraction"
    INSTITUTIONALIZATION     = "institutionalization"
    NARRATIVE_JUSTIFICATION  = "narrative_justification"


class NarrativeFrameType(Enum):
    CIVILIZING_MISSION = "civilizing_mission"
    FREE_TRADE         = "free_trade"
    DEVELOPMENT_AID    = "development_aid"
    SECURITY_DOCTRINE  = "security_doctrine"
    HUMANITARIAN       = "humanitarian"
    ANTI_CORRUPTION    = "anti_corruption"


class ExtractionSeverity(Enum):
    MINIMAL  = "minimal"   # 0–20
    MODERATE = "moderate"  # 21–50
    HIGH     = "high"      # 51–80
    SEVERE   = "severe"    # 81–100


# ── Entity dataclasses ──────────────────────────────────────────────────────

@dataclass
class Empire:
    entity_id:          str
    name:               str
    era:                ColonialEra
    home_nation:        str
    peak_gdp_share_pct: float = 0.0
    notes:              str   = ""


@dataclass
class Colony:
    entity_id:                  str
    name:                       str
    controlling_empire_ids:     List[str] = field(default_factory=list)
    start_year:                 int       = 0
    end_year:                   Optional[int] = None
    primary_resources:          List[str] = field(default_factory=list)
    pre_colonial_gdp_share_pct: float     = 0.0
    post_colonial_gdp_share_pct: float    = 0.0
    notes:                      str       = ""


@dataclass
class ExtractionEvent:
    event_id:        str
    colony_id:       str
    empire_id:       str
    year:            int
    era:             ColonialEra
    mechanism:       ExtractionMechanism
    magnitude_usd_b: float
    gdp_impact_pct:  float
    description:     str       = ""
    sources:         List[str] = field(default_factory=list)


@dataclass
class ControlAssessment:
    assessment_id:              str
    colony_id:                  str
    empire_id:                  str
    year:                       int
    primary_control:            ControlType
    secondary_control:          Optional[ControlType] = None
    military_presence_score:    float = 0.0   # 0–100
    financial_dependency_score: float = 0.0   # 0–100
    policy_autonomy_score:      float = 0.0   # 0–100 (higher = more autonomous)
    notes:                      str   = ""


# ── Scoring dataclasses ─────────────────────────────────────────────────────

@dataclass
class CEIScore:
    """Colonial Extraction Index — CEKS-002.
    CEI = (resource_extraction + labor_exploitation + trade_imbalance
           + industry_suppression + wealth_transfer) / 5
    """
    colony_id:           str
    resource_extraction: float   # 0–100
    labor_exploitation:  float   # 0–100
    trade_imbalance:     float   # 0–100
    industry_suppression: float  # 0–100
    wealth_transfer:     float   # 0–100
    raw_cei:             float   # Final 0–100
    severity:            ExtractionSeverity
    era:                 ColonialEra
    computed_year:       int     = 2024
    notes:               str     = ""

    @property
    def cei(self) -> float:
        return round(self.raw_cei, 2)


@dataclass
class DRSScore:
    """Dependency Ratio Score — CEKS-004.
    DRS = (foreign_debt + import_dependency + currency_control + foreign_ownership) / 4
    """
    colony_id:               str
    foreign_debt_score:      float   # 0–100
    import_dependency_score: float   # 0–100
    currency_control_score:  float   # 0–100
    foreign_ownership_score: float   # 0–100
    raw_drs:                 float   # Final 0–100
    computed_year:           int     = 2024
    notes:                   str     = ""

    @property
    def drs(self) -> float:
        return round(self.raw_drs, 2)


@dataclass
class LifecycleState:
    lifecycle_id:   str
    colony_id:      str
    empire_id:      str
    current_stage:  LifecycleStage
    stage_history:  List[Tuple[LifecycleStage, int]] = field(default_factory=list)
    completion_pct: float = 0.0
    looping:        bool  = False


@dataclass
class NarrativeFrame:
    frame_id:         str
    frame_type:       NarrativeFrameType
    linked_events:    List[str] = field(default_factory=list)
    bias_score:       float     = 0.0
    dominant_terms:   List[str] = field(default_factory=list)
    suppressed_terms: List[str] = field(default_factory=list)
    description:      str       = ""


@dataclass
class CapitalFlowEdge:
    source_id:       str
    target_id:       str
    flow_type:       str
    magnitude_usd_b: float
    era:             ColonialEra
    year:            Optional[int] = None
    description:     str          = ""


# ── Registry ────────────────────────────────────────────────────────────────

@dataclass
class CEKSRegistry:
    empires:             Dict[str, Empire]            = field(default_factory=dict)
    colonies:            Dict[str, Colony]            = field(default_factory=dict)
    extraction_events:   Dict[str, ExtractionEvent]   = field(default_factory=dict)
    control_assessments: Dict[str, ControlAssessment] = field(default_factory=dict)
    lifecycle_states:    Dict[str, LifecycleState]    = field(default_factory=dict)
    narrative_frames:    Dict[str, NarrativeFrame]    = field(default_factory=dict)
    capital_flows:       List[CapitalFlowEdge]         = field(default_factory=list)
    cei_scores:          Dict[str, CEIScore]           = field(default_factory=dict)
    drs_scores:          Dict[str, DRSScore]           = field(default_factory=dict)

    def summary(self) -> Dict:
        return {
            "empires":   len(self.empires),
            "colonies":  len(self.colonies),
            "events":    len(self.extraction_events),
            "assessments": len(self.control_assessments),
            "lifecycle_states": len(self.lifecycle_states),
            "narrative_frames": len(self.narrative_frames),
            "capital_flows":    len(self.capital_flows),
        }

    def get_events_by_colony(self, colony_id: str) -> List[ExtractionEvent]:
        return [e for e in self.extraction_events.values() if e.colony_id == colony_id]

    def get_events_by_empire(self, empire_id: str) -> List[ExtractionEvent]:
        return [e for e in self.extraction_events.values() if e.empire_id == empire_id]

    def get_events_by_era(self, era: ColonialEra) -> List[ExtractionEvent]:
        return [e for e in self.extraction_events.values() if e.era == era]

    def get_flows_from(self, source_id: str) -> List[CapitalFlowEdge]:
        return [f for f in self.capital_flows if f.source_id == source_id]

    def get_flows_to(self, target_id: str) -> List[CapitalFlowEdge]:
        return [f for f in self.capital_flows if f.target_id == target_id]
