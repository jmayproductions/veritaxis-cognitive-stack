"""
MSC Models — Modern Soft Colonialism & Capital-Driven Control Systems.
Type system covering MSC-001 through MSC-008.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


# ── Enumerations ─────────────────────────────────────────────────────────────

class ControlAxis(Enum):
    ECONOMIC       = "economic"       # Debt, wages, capital access
    LEGAL          = "legal"          # Contracts, regulations
    INSTITUTIONAL  = "institutional"  # Finance, prisons, labor markets
    CULTURAL       = "cultural"       # Media, entertainment, education
    TECHNOLOGICAL  = "technological"  # Platform control, data ownership


class DebtMechanism(Enum):
    SOVEREIGN_DEBT       = "sovereign_debt"
    CONSUMER_DEBT        = "consumer_debt"
    CONDITIONAL_LENDING  = "conditional_lending"
    CREDIT_ASYMMETRY     = "credit_asymmetry"
    REFINANCING_CYCLE    = "refinancing_cycle"


class LaborConstraintType(Enum):
    INCARCERATION       = "incarceration"
    POST_RELEASE_BARRIER = "post_release_barrier"
    WAGE_SUPPRESSION    = "wage_suppression"
    PRISON_LABOR        = "prison_labor"


class ContractMechanism(Enum):
    EXCLUSIVE_CONTRACT  = "exclusive_contract"
    RECOUPMENT_CLAUSE   = "recoupment_clause"
    IP_OWNERSHIP        = "ip_ownership"
    NON_COMPETE         = "non_compete"
    OPTION_CLAUSE       = "option_clause"
    REVENUE_SPLIT       = "revenue_split"


class PlatformMechanism(Enum):
    ALGORITHMIC_DISTRIBUTION = "algorithmic_distribution"
    REVENUE_SHARE_POLICY     = "revenue_share_policy"
    DATA_LOCK_IN             = "data_lock_in"
    DEPLATFORMING            = "deplatforming"


class SupplyChainMechanism(Enum):
    OFFSHORING          = "offshoring"
    SUPPLIER_TIERING    = "supplier_tiering"
    PRICE_PRESSURE      = "price_pressure"
    COMPLIANCE_REGIME   = "compliance_regime"


class NarrativeMechanism(Enum):
    CONTENT_FRAMING     = "content_framing"
    OWNERSHIP_CONCENTRATION = "ownership_concentration"
    ADVERTISER_INFLUENCE = "advertiser_influence"
    CULTURAL_EXPORT     = "cultural_export"


class SCISSeverity(Enum):
    LOW        = "low"        # 0–20
    MODERATE   = "moderate"   # 21–50
    HIGH       = "high"       # 51–80
    ENTRENCHED = "entrenched" # 81–100


class Sector(Enum):
    FINANCE        = "finance"
    LABOR_MARKET   = "labor_market"
    CREATIVE       = "creative"
    TECHNOLOGY     = "technology"
    SUPPLY_CHAIN   = "supply_chain"
    MEDIA          = "media"


# ── Entity dataclasses ────────────────────────────────────────────────────────

@dataclass
class MSCEntity:
    """An actor in a soft-colonial system."""
    entity_id:   str
    name:        str
    sector:      Sector
    control_axes: List[ControlAxis] = field(default_factory=list)
    region:      str  = "global"
    notes:       str  = ""


@dataclass
class DebtSystem:
    """MSC-002: Debt & Financial Dependency."""
    system_id:              str
    debtor_id:              str            # country or group
    creditor_ids:           List[str]
    mechanism:              DebtMechanism
    debt_service_ratio:     float          # debt payments / income  0–100
    refinance_frequency:    float          # rollovers per year
    conditionality_index:   float          # 0–100
    total_debt_usd_b:       float
    year:                   int
    notes:                  str = ""


@dataclass
class LaborSystem:
    """MSC-003: Labor & Incarceration Economics."""
    system_id:                      str
    jurisdiction:                   str
    constraint_type:                LaborConstraintType
    incarceration_rate_per_100k:    float
    labor_participation_post_pct:   float   # employment rate post-release
    wage_delta_pct:                 float   # gap vs comparable free labor
    program_utilization_pct:        float   # share in work programs
    year:                           int
    notes:                          str = ""


@dataclass
class ContractSystem:
    """MSC-004: Contractual Control (Creative & Sports)."""
    system_id:            str
    sector:               Sector
    entity_id:            str             # label, league, agency
    mechanism:            ContractMechanism
    artist_share_pct:     float           # net creator earnings / gross
    recoupment_multiple:  float           # advance / royalty flowback
    rights_retention_pct: float           # % IP owned by creator
    contract_duration_yr: float
    notes:                str = ""


@dataclass
class PlatformSystem:
    """MSC-005: Platform Capitalism & Data Control."""
    system_id:               str
    platform_id:             str
    mechanism:               PlatformMechanism
    platform_revenue_share:  float   # creator earnings / gross  0–100
    reach_volatility:        float   # std dev impressions  0–100
    data_portability_score:  float   # 0–100 (higher = more portable)
    concentration_index:     float   # 0–100
    year:                    int
    notes:                   str = ""


@dataclass
class SupplyChainSystem:
    """MSC-006: Corporate Supply Chains & Global Labor Arbitrage."""
    system_id:             str
    buyer_id:              str
    supplier_region:       str
    mechanism:             SupplyChainMechanism
    supplier_margin_pct:   float    # supplier profit margin
    wage_index:            float    # local wage / living wage  0–100
    switching_cost_score:  float    # 0–100 (higher = harder to switch)
    buyer_concentration:   float    # top buyers' share  0–100
    year:                  int
    notes:                 str = ""


@dataclass
class NarrativeSystem:
    """MSC-007: Narrative & Cultural Influence."""
    system_id:               str
    entity_id:               str
    mechanism:               NarrativeMechanism
    ownership_concentration: float   # HHI-style 0–100
    ad_dependency_pct:       float   # ad revenue / total
    frame_alignment_score:   float   # 0–100 alignment with sponsors
    reach_usd_b:             float   # estimated annual revenue
    year:                    int
    notes:                   str = ""


# ── Scoring dataclasses ───────────────────────────────────────────────────────

@dataclass
class SCISScore:
    """MSC-008: Soft Colonial Influence Score.
    SCIS = (debt + labor + contract + platform + narrative + supply_chain) / 6
    """
    subject_id:        str
    sector:            Sector
    debt_dependency:   float   # 0–100
    labor_constraint:  float   # 0–100
    contract_control:  float   # 0–100
    platform_dependency: float # 0–100
    narrative_alignment: float # 0–100
    supply_chain_pressure: float # 0–100
    raw_scis:          float   # Final 0–100
    severity:          SCISSeverity
    confidence:        float   # 0–1 data confidence
    year:              int     = 2024
    notes:             str     = ""

    @property
    def scis(self) -> float:
        return round(self.raw_scis, 2)


# ── Registry ─────────────────────────────────────────────────────────────────

@dataclass
class MSCRegistry:
    entities:         Dict[str, MSCEntity]        = field(default_factory=dict)
    debt_systems:     Dict[str, DebtSystem]       = field(default_factory=dict)
    labor_systems:    Dict[str, LaborSystem]      = field(default_factory=dict)
    contract_systems: Dict[str, ContractSystem]   = field(default_factory=dict)
    platform_systems: Dict[str, PlatformSystem]   = field(default_factory=dict)
    supply_chains:    Dict[str, SupplyChainSystem] = field(default_factory=dict)
    narrative_systems: Dict[str, NarrativeSystem] = field(default_factory=dict)
    scis_scores:      Dict[str, SCISScore]        = field(default_factory=dict)

    def summary(self) -> Dict:
        return {
            "entities":    len(self.entities),
            "debt":        len(self.debt_systems),
            "labor":       len(self.labor_systems),
            "contracts":   len(self.contract_systems),
            "platforms":   len(self.platform_systems),
            "supply_chains": len(self.supply_chains),
            "narratives":  len(self.narrative_systems),
            "scis_scores": len(self.scis_scores),
        }

    def get_systems_by_sector(self, sector: Sector) -> List[str]:
        return [sid for sid, s in self.scis_scores.items() if s.sector == sector]

    def get_entities_by_axis(self, axis: ControlAxis) -> List[MSCEntity]:
        return [e for e in self.entities.values() if axis in e.control_axes]
