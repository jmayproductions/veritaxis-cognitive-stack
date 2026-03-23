"""
GEOFIN Models — Geopolitical Expansion of Western Financial Systems.

Type system for: imperial entities, extraction events, playbook stages, scoring.
Covers GEOFIN-001 through GEOFIN-008.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


# ── Enumerations ───────────────────────────────────────────────────────────────

class ImperialEra(Enum):
    """Major historical periods of Western financial expansion."""
    CHARTERED_CORPORATIONS = "chartered_corporations"   # 1600–1800
    INDUSTRIAL_COLONIALISM = "industrial_colonialism"   # 1800–1900
    LATE_COLONIALISM       = "late_colonialism"         # 1900–1945
    BRETTON_WOODS          = "bretton_woods"            # 1945–1971
    NEOLIBERAL_ORDER       = "neoliberal_order"         # 1971–2000
    CONTEMPORARY           = "contemporary"             # 2000–present


class ExtractionMechanismType(Enum):
    """Types of economic extraction mechanisms used in imperial finance."""
    STATE_MONOPOLY           = "state_monopoly"
    PRIVATE_MILITARY         = "private_military"
    TRADE_COERCION           = "trade_coercion"
    TARIFF_MANIPULATION      = "tariff_manipulation"
    COMMODITY_EXTRACTION     = "commodity_extraction"
    OPIUM_TRADE              = "opium_trade"
    GUNBOAT_DIPLOMACY        = "gunboat_diplomacy"
    UNEQUAL_TREATY           = "unequal_treaty"
    FORCED_PORT_OPENING      = "forced_port_opening"
    DEINDUSTRIALIZATION      = "deindustrialization"
    SILVER_EXTRACTION        = "silver_extraction"
    DEBT_STRUCTURING         = "debt_structuring"
    STRUCTURAL_ADJUSTMENT    = "structural_adjustment"
    CURRENCY_CONTROL         = "currency_control"
    DEVELOPMENT_LOAN         = "development_loan"
    NARRATIVE_CONTROL        = "narrative_control"
    EDUCATIONAL_FRAMING      = "educational_framing"
    SELECTIVE_HISTORIOGRAPHY = "selective_historiography"


class NationRole(Enum):
    """Role of a nation in the imperial finance system."""
    EXTRACTING_POWER      = "extracting_power"
    EXTRACTION_TARGET     = "extraction_target"
    SEMI_COLONIAL         = "semi_colonial"
    TRANSITIONING         = "transitioning"
    RECLAIMED_SOVEREIGNTY = "reclaimed_sovereignty"
    HYBRID_ACTOR          = "hybrid_actor"    # e.g. modern China


class PlaybookStage(Enum):
    """Seven-stage Imperial Finance Playbook (GEOFIN-004)."""
    TRADE_ENTRY          = "trade_entry"
    IMBALANCE_CREATION   = "imbalance_creation"
    DEBT_LEVERAGE        = "debt_leverage"
    MILITARY_ENFORCEMENT = "military_enforcement"
    TREATY_IMPOSITION    = "treaty_imposition"
    RESOURCE_EXTRACTION  = "resource_extraction"
    MARKET_CAPTURE       = "market_capture"


class NarrativeFrameType(Enum):
    """How imperial events were narratively framed."""
    DEVELOPMENT        = "development"
    MODERNIZATION      = "modernization"
    CIVILIZING_MISSION = "civilizing_mission"
    FREE_TRADE         = "free_trade"
    HUMANITARIAN       = "humanitarian"
    SECURITY           = "security"
    COUNTER_NARRATIVE  = "counter_narrative"    # Extraction framing


class ExtractionSeverity(Enum):
    """Extraction severity classification based on HEI range."""
    LOW      = "low"       # 0–25
    MODERATE = "moderate"  # 26–50
    HIGH     = "high"      # 51–75
    CRITICAL = "critical"  # 76–100


# ── Dataclasses ────────────────────────────────────────────────────────────────

@dataclass
class ImperialEntity:
    """
    A state, corporation, or institution that participated in financial imperialism.
    E.g. British East India Company, IMF, World Bank.
    """
    entity_id:        str
    name:             str
    entity_type:      str                          # "corporation", "state", "institution"
    era:              ImperialEra
    role:             NationRole
    active_period:    Tuple[int, int]              # (start_year, end_year or 9999)
    mechanisms_used:  List[ExtractionMechanismType] = field(default_factory=list)
    target_regions:   List[str]                    = field(default_factory=list)
    peak_control_pct: float                        = 0.0   # % of world trade / territory
    state_backing:    bool                         = True
    description:      str                          = ""
    confidence:       float                        = 0.90


@dataclass
class TargetNation:
    """
    A nation subjected to Western financial pressure.
    Stores before/after economic data for extraction analysis.
    """
    nation_id:              str
    name:                   str
    role:                   NationRole
    subjugation_period:     Tuple[int, int]         # years under pressure
    gdp_share_before:       float                   # % of world GDP at start
    gdp_share_after:        float                   # % of world GDP at end
    primary_extractors:     List[str]               # entity_ids
    mechanisms_experienced: List[ExtractionMechanismType] = field(default_factory=list)
    industries_destroyed:   List[str]               = field(default_factory=list)
    silver_lost_tonnes:     float                   = 0.0
    debt_imposed_usd_m:     float                   = 0.0
    description:            str                     = ""
    confidence:             float                   = 0.85


@dataclass
class ExtractionEvent:
    """A specific documented extraction event or policy action."""
    event_id:       str
    title:          str
    era:            ImperialEra
    perpetrator_id: str
    target_id:      str
    mechanism:      ExtractionMechanismType
    period:         Tuple[int, int]
    gdp_impact_pct: float = 0.0     # Estimated GDP impact on target
    description:    str   = ""
    confidence:     float = 0.85


@dataclass
class PlaybookInstance:
    """
    A documented instance of the 7-stage Imperial Finance Playbook (GEOFIN-004).
    """
    instance_id:     str
    perpetrator_id:  str
    target_id:       str
    era:             ImperialEra
    stages_observed: List[PlaybookStage] = field(default_factory=list)
    completion_pct:  float               = 0.0   # How many of 7 stages were fully executed
    modern_analog:   str                 = ""    # E.g. "IMF structural adjustment"
    description:     str                 = ""


@dataclass
class NarrativeFrame:
    """How a historical extraction event was framed in Western discourse."""
    frame_id:         str
    event_id:         str
    frame_type:       NarrativeFrameType
    dominant_terms:   List[str]         # E.g. ["free trade", "civilizing"]
    suppressed_terms: List[str]         # E.g. ["extraction", "forced"]
    era_of_framing:   ImperialEra
    media_outlets:    List[str]         = field(default_factory=list)
    academic_sources: List[str]         = field(default_factory=list)
    bias_score:       float             = 0.0    # 0=neutral, 100=heavily biased
    description:      str               = ""


@dataclass
class OutcomeDivergence:
    """Comparative outcome analysis between two nations (GEOFIN-007)."""
    comparison_id:       str
    nation_a_id:         str
    nation_b_id:         str
    colonial_duration_a: int    # years
    colonial_duration_b: int    # years
    response_model_a:    str    # "integration", "state_capitalism", etc.
    response_model_b:    str
    current_gdp_rank_a:  int    # World rank
    current_gdp_rank_b:  int
    key_differentiator:  str    # What caused outcome divergence
    description:         str    = ""


@dataclass
class ExtractionScore:
    """
    Historical Extraction Index (HEI) for a target nation.

    HEI = (gdp_loss_pct * 0.4) + (duration_normalized * 0.3) + (mechanism_count_score * 0.3)
    Range: 0–100
    """
    nation_id:           str
    gdp_loss_component:  float   # 0–100
    duration_component:  float   # 0–100
    mechanism_component: float   # 0–100
    raw_hei:             float   # Final 0–100
    severity:            ExtractionSeverity
    computed_year:       int     = 2024
    notes:               str     = ""

    @property
    def hei(self) -> float:
        return round(self.raw_hei, 2)


@dataclass
class DependencyScore:
    """
    Dependency Ratio Score (DRS) for a nation's current financial dependence.

    DRS = (debt_to_gdp_score * 0.4) + (trade_concentration_score * 0.3) + (foreign_ownership_score * 0.3)
    Range: 0–100
    """
    nation_id:                 str
    debt_to_gdp_score:         float    # 0–100
    trade_concentration_score: float    # 0–100
    foreign_ownership_score:   float    # 0–100
    raw_drs:                   float    # Final 0–100
    primary_creditors:         List[str] = field(default_factory=list)
    computed_year:             int       = 2024
    notes:                     str       = ""

    @property
    def drs(self) -> float:
        return round(self.raw_drs, 2)


@dataclass
class CapitalFlowEdge:
    """A directed capital flow between two actors."""
    source_id:        str
    target_id:        str
    flow_type:        str          # "extraction", "debt", "loan_conditional", "trade", "aid"
    magnitude_usd_b:  float        # Billions USD
    era:              ImperialEra
    year:             Optional[int] = None
    weight:           float         = 1.0   # Influence weight 0–1
    description:      str           = ""


@dataclass
class GEOFINRegistry:
    """Master registry for all GEOFIN data."""
    imperial_entities:   Dict[str, ImperialEntity]    = field(default_factory=dict)
    target_nations:      Dict[str, TargetNation]      = field(default_factory=dict)
    extraction_events:   Dict[str, ExtractionEvent]   = field(default_factory=dict)
    playbook_instances:  Dict[str, PlaybookInstance]  = field(default_factory=dict)
    narrative_frames:    Dict[str, NarrativeFrame]    = field(default_factory=dict)
    outcome_divergences: Dict[str, OutcomeDivergence] = field(default_factory=dict)
    extraction_scores:   Dict[str, ExtractionScore]   = field(default_factory=dict)
    dependency_scores:   Dict[str, DependencyScore]   = field(default_factory=dict)
    capital_flows:       List[CapitalFlowEdge]        = field(default_factory=list)

    def summary(self) -> Dict[str, int]:
        return {
            "imperial_entities":   len(self.imperial_entities),
            "target_nations":      len(self.target_nations),
            "extraction_events":   len(self.extraction_events),
            "playbook_instances":  len(self.playbook_instances),
            "narrative_frames":    len(self.narrative_frames),
            "outcome_divergences": len(self.outcome_divergences),
            "capital_flows":       len(self.capital_flows),
        }

    def get_events_by_target(self, nation_id: str) -> List[ExtractionEvent]:
        return [e for e in self.extraction_events.values() if e.target_id == nation_id]

    def get_events_by_era(self, era: ImperialEra) -> List[ExtractionEvent]:
        return [e for e in self.extraction_events.values() if e.era == era]

    def get_flows_from(self, source_id: str) -> List[CapitalFlowEdge]:
        return [f for f in self.capital_flows if f.source_id == source_id]

    def get_flows_to(self, target_id: str) -> List[CapitalFlowEdge]:
        return [f for f in self.capital_flows if f.target_id == target_id]
