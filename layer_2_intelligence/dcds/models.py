"""dcds/models.py — Disaster Capitalism Detection System data models.

All scores range 0–100. System is probabilistic — no causation claims.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


# ── Enums ────────────────────────────────────────────────────────────────────

class EventType(str, Enum):
    WAR = "War"
    ASSASSINATION = "Assassination"
    TERROR_ATTACK = "Terror Attack"
    ECONOMIC_CRASH = "Economic Crash"
    NATURAL_DISASTER = "Natural Disaster"
    POLITICAL_REVOLUTION = "Political Revolution"


class BenefitChannel(str, Enum):
    ASSET_ACQUISITION = "Asset Acquisition"
    POLICY_CHANGE = "Policy Change"
    MARKET_CONSOLIDATION = "Market Consolidation"
    DEBT_EXPANSION = "Debt Expansion"
    NARRATIVE_CONTROL = "Narrative Control"
    INSTITUTIONAL_EXPANSION = "Institutional Expansion"


class DisasterCapitalismArchetype(str, Enum):
    WAR_PROFIT_CYCLE = "War Profit Cycle"
    SECURITY_EXPANSION_LOOP = "Security Expansion Loop"
    DEBT_EXPANSION_SHOCK = "Debt Expansion Shock"
    ASSET_FIRE_SALE = "Asset Fire Sale Acquisition"
    REGULATORY_RESET = "Regulatory Reset"
    NARRATIVE_CONSOLIDATION = "Narrative Consolidation"


class EISSLevel(str, Enum):
    LOW = "Low"           # 0-20
    MODERATE = "Moderate" # 21-50
    ELEVATED = "Elevated" # 51-80
    SYSTEMIC = "Systemic" # 81-100


class BGILevel(str, Enum):
    MINIMAL = "Minimal"          # 0-20
    MODERATE = "Moderate"        # 21-50
    SIGNIFICANT = "Significant"  # 51-80
    EXTREME = "Extreme"          # 81-100


class PEPSLevel(str, Enum):
    LOW = "Low"           # 0-20
    MODERATE = "Moderate" # 21-50
    HIGH = "High"         # 51-80
    CRITICAL = "Critical" # 81-100


class DCLLevel(str, Enum):
    LOW = "Low"           # 0-20
    MODERATE = "Moderate" # 21-50
    ELEVATED = "Elevated" # 51-80
    SYSTEMIC = "Systemic" # 81-100


# ── Dataclasses ───────────────────────────────────────────────────────────────

@dataclass
class EventRecord:
    event_id: str
    name: str
    event_type: EventType
    year: int
    region: str
    domains_affected: List[str]
    notes: str = ""


@dataclass
class EISSRecord:
    """Event Impact & Shock Score. Formula: (HI + EI + PI + SD) / 4."""
    event_id: str
    human_impact: float
    economic_impact: float
    political_impact: float
    system_disruption: float
    raw_eiss: float
    eiss_level: EISSLevel

    @property
    def eiss_score(self) -> float:
        return round(self.raw_eiss, 2)


@dataclass
class BGIRecord:
    """Beneficiary Gain Index. Formula: (AG + PA + MP + CF + NI) / 5."""
    event_id: str
    entity_id: str
    entity_name: str
    asset_gain: float
    policy_advantage: float
    market_position: float
    capital_flows: float
    narrative_influence: float
    raw_bgi: float
    bgi_level: BGILevel

    @property
    def bgi_score(self) -> float:
        return round(self.raw_bgi, 2)


@dataclass
class PEPSRecord:
    """Pre-Event Positioning Score. Formula: (AP + FE + IA + SA) / 4."""
    event_id: str
    entity_id: str
    asset_positioning: float
    financial_exposure: float
    information_advantage: float
    strategic_alignment: float
    raw_peps: float
    peps_level: PEPSLevel

    @property
    def peps_score(self) -> float:
        return round(self.raw_peps, 2)


@dataclass
class DCLRecord:
    """Disaster Capitalism Likelihood. Formula: (EISS + BGI + PEPS + BSL + SLM) / 5."""
    event_id: str
    entity_id: str
    eiss_input: float
    bgi_input: float
    peps_input: float
    bsl_input: float   # from BSEWS integration
    slm_input: float   # from BSEWS integration
    raw_dcl: float
    dcl_level: DCLLevel

    @property
    def dcl_score(self) -> float:
        return round(self.raw_dcl, 2)


@dataclass
class BeneficiaryRecord:
    event_id: str
    entity_id: str
    entity_name: str
    entity_type: str
    benefit_channels: List[BenefitChannel]
    historical_context: str
    corroboration_sources: List[str] = field(default_factory=list)


@dataclass
class ArchetypeRecord:
    event_id: str
    archetype: DisasterCapitalismArchetype
    confidence: float
    evidence_markers: List[str]
    cross_event_matches: List[str]


@dataclass
class PatternAuditRecord:
    event_id: str
    pattern_markers: List[str]
    repeatability_score: float
    corroboration_count: int
    audit_passed: bool
    notes: str = ""


# ── Registry ──────────────────────────────────────────────────────────────────

class DCDSRegistry:
    """Central registry holding all DCDS records across 8 tables."""

    def __init__(self) -> None:
        self.events: Dict[str, EventRecord] = {}
        self.eiss_records: Dict[str, EISSRecord] = {}
        self.bgi_records: Dict[str, BGIRecord] = {}
        self.peps_records: Dict[str, PEPSRecord] = {}
        self.dcl_records: Dict[str, DCLRecord] = {}
        self.beneficiary_records: Dict[str, BeneficiaryRecord] = {}
        self.archetype_records: Dict[str, ArchetypeRecord] = {}
        self.audit_records: Dict[str, PatternAuditRecord] = {}

    def summary(self) -> Dict:
        return {
            "events": len(self.events),
            "eiss_records": len(self.eiss_records),
            "bgi_records": len(self.bgi_records),
            "peps_records": len(self.peps_records),
            "dcl_records": len(self.dcl_records),
            "beneficiary_records": len(self.beneficiary_records),
            "archetype_records": len(self.archetype_records),
            "audit_records": len(self.audit_records),
        }

    def get_systemic_events(self) -> List[str]:
        return [
            eid for eid, r in self.dcl_records.items()
            if r.dcl_level == DCLLevel.SYSTEMIC
        ]

    def get_elevated_events(self) -> List[str]:
        return [
            eid for eid, r in self.dcl_records.items()
            if r.dcl_level in (DCLLevel.ELEVATED, DCLLevel.SYSTEMIC)
        ]
