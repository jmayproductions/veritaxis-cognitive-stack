"""mpcoes/models.py — Meta Power Consolidation & Opportunity Exploitation System data models.

Tracks how short-term shocks convert into permanent structural power across
finance, policy, media, and institutions.

All scores range 0–100. System is probabilistic — no causation claims.
Shock-to-Power model: Shock → Capital Capture → Policy Lock → Permanent Advantage.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


# ── Enums ────────────────────────────────────────────────────────────────────

class ShockStage(str, Enum):
    """6-stage shock-to-power conversion pipeline (MPCOES-001)."""
    SHOCK_EVENT = "Shock Event"
    OPPORTUNITY_WINDOW = "Opportunity Window"
    RAPID_CAPITAL_DEPLOYMENT = "Rapid Capital Deployment"
    POLICY_REGULATORY_LOCK = "Policy/Regulatory Lock-in"
    INSTITUTIONALIZATION = "Institutionalization"
    NORMALIZATION = "Normalization"


class MetaPowerArchetype(str, Enum):
    """Recurring long-term power consolidation end-states (MPCOES-006)."""
    SECURITY_STATE_EXPANSION = "Security State Expansion"
    FINANCIALIZATION_EXPANSION = "Financialization Expansion"
    CORPORATE_CONSOLIDATION_WAVE = "Corporate Consolidation Wave"
    TECHNOLOGICAL_CONTROL_LAYER = "Technological Control Layer"
    REGULATORY_CAPTURE_LOOP = "Regulatory Capture Loop"
    NARRATIVE_NORMALIZATION = "Narrative Normalization"


class OWDClassification(str, Enum):
    """Opportunity Window Duration classification (MPCOES-003)."""
    FLASH = "Flash"    # ≤ 7 days
    SHORT = "Short"    # 8–90 days
    MEDIUM = "Medium"  # 91–365 days
    LONG = "Long"      # > 365 days


class PCILevel(str, Enum):
    """Power Consolidation Index level (MPCOES-002)."""
    LOW = "Low"           # 0–20
    MODERATE = "Moderate" # 21–50
    HIGH = "High"         # 51–80
    DOMINANT = "Dominant" # 81–100


class ICSLevel(str, Enum):
    """Institutional Capture Score level (MPCOES-004)."""
    LOW = "Low"
    MODERATE = "Moderate"
    HIGH = "High"
    DOMINANT = "Dominant"


class NLISLevel(str, Enum):
    """Narrative Lock-In Score level (MPCOES-005)."""
    MINIMAL = "Minimal"       # 0–20
    EMBEDDED = "Embedded"     # 21–50
    ENTRENCHED = "Entrenched" # 51–80
    PERMANENT = "Permanent"   # 81–100


class MPSLevel(str, Enum):
    """Meta Power Score interpretation (MPCOES-007)."""
    TEMPORARY = "Temporary Impact"            # 0–20
    MODERATE_SHIFT = "Moderate Shift"         # 21–50
    STRONG_CONSOLIDATION = "Strong Consolidation"  # 51–80
    SYSTEMIC_TRANSFORM = "Systemic Transformation" # 81–100


# ── Dataclasses ───────────────────────────────────────────────────────────────

@dataclass
class PowerEventRecord:
    """Root event record linking to DCDS source event."""
    event_id: str
    name: str
    source_event_id: str    # links to DCDS event_id
    year_of_shock: int
    year_of_analysis: int   # analytical reference year for power assessment
    region: str
    stage_reached: ShockStage
    domains_controlled: List[str]
    notes: str = ""


@dataclass
class PCIRecord:
    """Power Consolidation Index. Formula: (MSG + PC + CC + NE + ND) / 5."""
    event_id: str
    market_share_gain: float        # MSG
    policy_control: float           # PC
    capital_concentration: float    # CC
    network_expansion: float        # NE
    narrative_dominance: float      # ND
    raw_pci: float
    pci_level: PCILevel

    @property
    def pci_score(self) -> float:
        return round(self.raw_pci, 2)


@dataclass
class OWDRecord:
    """Opportunity Window Duration — how long the system remained exploitable."""
    event_id: str
    owd_days: int
    owd_classification: OWDClassification
    raw_owd_score: float    # 0–100 normalized exploitation potential
    owd_weight: float       # Flash=0.25, Short=0.50, Medium=0.75, Long=1.00
    owd_weighted: float     # contribution to MPS composite

    @property
    def owd_score(self) -> float:
        return round(self.owd_weighted, 2)


@dataclass
class ICSRecord:
    """Institutional Capture Score. Formula: (RS + LC + FS + PA) / 4."""
    event_id: str
    regulatory_shift: float     # RS
    leadership_change: float    # LC
    funding_shift: float        # FS
    policy_alignment: float     # PA
    raw_ics: float
    ics_level: ICSLevel

    @property
    def ics_score(self) -> float:
        return round(self.raw_ics, 2)


@dataclass
class NLISRecord:
    """Narrative Lock-In Score. Formula: (MR + PE + CA + OS) / 4."""
    event_id: str
    media_repetition: float         # MR
    policy_embedding: float         # PE
    cultural_adoption: float        # CA
    opposition_suppression: float   # OS
    raw_nlis: float
    nlis_level: NLISLevel

    @property
    def nlis_score(self) -> float:
        return round(self.raw_nlis, 2)


@dataclass
class MPSRecord:
    """Meta Power Score — final composite. Formula: (PCI + ICS + NLIS + OWD) / 4."""
    event_id: str
    pci_input: float
    ics_input: float
    nlis_input: float
    owd_input: float
    raw_mps: float
    mps_level: MPSLevel

    @property
    def mps_score(self) -> float:
        return round(self.raw_mps, 2)


@dataclass
class PowerShiftRecord:
    """Long-term power beneficiary — who ultimately captured the power shift."""
    event_id: str
    entity_id: str
    entity_name: str
    archetype: MetaPowerArchetype
    stage_reached: ShockStage
    year_of_analysis: int
    domains_controlled: List[str]
    corroboration_sources: List[str]
    consolidation_note: str
    audit_passed: bool = True


@dataclass
class MPCOESRegistry:
    """Central registry for all MPCOES data tables."""
    events: Dict[str, PowerEventRecord] = field(default_factory=dict)
    pci_records: Dict[str, PCIRecord] = field(default_factory=dict)
    owd_records: Dict[str, OWDRecord] = field(default_factory=dict)
    ics_records: Dict[str, ICSRecord] = field(default_factory=dict)
    nlis_records: Dict[str, NLISRecord] = field(default_factory=dict)
    mps_records: Dict[str, MPSRecord] = field(default_factory=dict)
    power_shift_records: Dict[str, PowerShiftRecord] = field(default_factory=dict)

    def get_systemic_events(self) -> List[str]:
        """Events that achieved Systemic Transformation (MPS > 80)."""
        return [
            eid for eid, r in self.mps_records.items()
            if r.mps_level == MPSLevel.SYSTEMIC_TRANSFORM
        ]

    def get_strong_events(self) -> List[str]:
        """Events that achieved Strong Consolidation (MPS 51–80)."""
        return [
            eid for eid, r in self.mps_records.items()
            if r.mps_level == MPSLevel.STRONG_CONSOLIDATION
        ]
