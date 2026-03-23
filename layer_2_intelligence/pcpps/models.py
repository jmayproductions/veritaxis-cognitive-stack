"""pcpps/models.py — Predictive Convergence & Pre-Event Positioning System data models.

The forward-looking layer: detects weak signals BEFORE events, identifies pre-positioning
behavior, and forecasts probable future shocks and beneficiaries.

Shock-to-Power pre-event model: Weak signals → Convergence → Event Trigger → Beneficiary Lock.
All scores range 0–100. System is probabilistic — no causation claims.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


# ── Enums ────────────────────────────────────────────────────────────────────

class SignalType(str, Enum):
    """6 weak signal categories monitored for pre-event detection (PCPPS-001)."""
    POLICY_SHIFTS = "Policy Shifts"
    UNUSUAL_CAPITAL_MOVEMENTS = "Unusual Capital Movements"
    NARRATIVE_SEEDING = "Narrative Seeding"
    SUPPLY_CHAIN_DISRUPTIONS = "Supply Chain Disruptions"
    MILITARY_STRATEGIC_MOVEMENT = "Military/Strategic Movement"
    REGULATORY_CHANGES = "Regulatory Changes"


class PreEventArchetype(str, Enum):
    """Recurring pre-event convergence patterns seen before wars, crashes, and political events (PCPPS-006)."""
    QUIET_CAPITAL_SHIFT = "Quiet Capital Shift"
    NARRATIVE_SOFT_LAUNCH = "Narrative Soft Launch"
    POLICY_PREPARATION_PHASE = "Policy Preparation Phase"
    MARKET_SIGNAL_DIVERGENCE = "Market Signal Divergence"
    STRATEGIC_WITHDRAWAL_ENTRY = "Strategic Withdrawal/Entry"


class PESSLevel(str, Enum):
    """Pre-Event Signal Score level."""
    LOW = "Low"           # 0–20
    MODERATE = "Moderate" # 21–50
    STRONG = "Strong"     # 51–80
    CRITICAL = "Critical" # 81–100


class SCILevel(str, Enum):
    """Signal Convergence Index level (PCPPS-002)."""
    NOISE = "Noise"                              # 0–20
    WEAK_CONVERGENCE = "Weak Convergence"        # 21–50
    STRONG_CONVERGENCE = "Strong Convergence"    # 51–80
    PRE_EVENT_ALIGNMENT = "Pre-Event Alignment"  # 81–100


class PPDSLevel(str, Enum):
    """Pre-Positioning Detection Score level (PCPPS-003)."""
    LOW = "Low"           # 0–20
    MODERATE = "Moderate" # 21–50
    HIGH = "High"         # 51–80
    CRITICAL = "Critical" # 81–100


class EPFLevel(str, Enum):
    """Event Probability Forecast level (PCPPS-004)."""
    LOW = "Low"                   # 0–20
    WATCH = "Watch"               # 21–50
    ELEVATED = "Elevated"         # 51–80
    HIGH = "High Probability"     # 81–100


class BFILevel(str, Enum):
    """Beneficiary Forecast Index level (PCPPS-005)."""
    LOW = "Low"           # 0–20
    MODERATE = "Moderate" # 21–50
    ELEVATED = "Elevated" # 51–80
    HIGH = "High"         # 81–100


class SSILevel(str, Enum):
    """System Stress Index level (PCPPS-007)."""
    LOW = "Low"           # 0–20
    MODERATE = "Moderate" # 21–50
    ELEVATED = "Elevated" # 51–80
    CRITICAL = "Critical" # 81–100


# ── Dataclasses ───────────────────────────────────────────────────────────────

@dataclass
class PreEventRecord:
    """Pre-event scenario record — the observation window BEFORE the source event."""
    event_id: str
    name: str
    source_event_id: str          # links to DCDS / MPCOES event_id
    observation_start_year: int
    observation_end_year: int     # year of the actual event
    region: str
    dominant_signal_types: List[SignalType]
    predicted_entity: str         # entity observed pre-positioning
    notes: str = ""


@dataclass
class PESSRecord:
    """Pre-Event Signal Score. Formula: (PS + UCM + NS + SCD + MSM + RC) / 6."""
    event_id: str
    policy_shifts: float
    unusual_capital_movements: float
    narrative_seeding: float
    supply_chain_disruptions: float
    military_movement: float
    regulatory_changes: float
    raw_pess: float
    pess_level: PESSLevel

    @property
    def pess_score(self) -> float:
        return round(self.raw_pess, 2)


@dataclass
class SCIRecord:
    """Signal Convergence Index. Formula: (PS + FS + NS + SS) / 4."""
    event_id: str
    policy_signals: float
    financial_signals: float
    narrative_signals: float
    strategic_signals: float
    raw_sci: float
    sci_level: SCILevel

    @property
    def sci_score(self) -> float:
        return round(self.raw_sci, 2)


@dataclass
class PPDSRecord:
    """Pre-Positioning Detection Score. Formula: (UT + CR + SA + NM) / 4."""
    event_id: str
    unusual_trades: float
    capital_reallocation: float
    strategic_announcements: float
    network_movements: float
    raw_ppds: float
    ppds_level: PPDSLevel

    @property
    def ppds_score(self) -> float:
        return round(self.raw_ppds, 2)


@dataclass
class EPFRecord:
    """Event Probability Forecast. Formula: (SCI + PPDS + ENS + HPM) / 4."""
    event_id: str
    sci_input: float               # raw SCI score
    ppds_input: float              # raw PPDS score
    early_narrative_shift: float   # ENS — pre-event narrative seeding score
    historical_pattern_match: float # HPM — similarity to known pre-event patterns
    raw_epf: float
    epf_level: EPFLevel

    @property
    def epf_score(self) -> float:
        return round(self.raw_epf, 2)


@dataclass
class BFIRecord:
    """Beneficiary Forecast Index. Formula: (PPDS + HBGI + NC + CE) / 4."""
    event_id: str
    ppds_input: float      # raw PPDS score
    historical_bgi: float  # historical BGI from corresponding DCDS event
    network_centrality: float
    capital_exposure: float
    raw_bfi: float
    bfi_level: BFILevel
    predicted_entity: str  # entity forecast to benefit

    @property
    def bfi_score(self) -> float:
        return round(self.raw_bfi, 2)


@dataclass
class SSIRecord:
    """System Stress Index. Formula: (ES + PT + SI + RP) / 4."""
    event_id: str
    economic_stress: float
    political_tension: float
    social_instability: float
    resource_pressure: float
    raw_ssi: float
    ssi_level: SSILevel

    @property
    def ssi_score(self) -> float:
        return round(self.raw_ssi, 2)


@dataclass
class PCPPSRegistry:
    """Central registry for all PCPPS data tables (7 tables)."""
    events: Dict[str, PreEventRecord] = field(default_factory=dict)
    pess_records: Dict[str, PESSRecord] = field(default_factory=dict)
    sci_records: Dict[str, SCIRecord] = field(default_factory=dict)
    ppds_records: Dict[str, PPDSRecord] = field(default_factory=dict)
    epf_records: Dict[str, EPFRecord] = field(default_factory=dict)
    bfi_records: Dict[str, BFIRecord] = field(default_factory=dict)
    ssi_records: Dict[str, SSIRecord] = field(default_factory=dict)

    def get_high_probability_events(self) -> List[str]:
        """Events where EPF level == HIGH (> 80)."""
        return [eid for eid, r in self.epf_records.items()
                if r.epf_level == EPFLevel.HIGH]

    def get_pre_event_alignment_events(self) -> List[str]:
        """Events where SCI level == PRE_EVENT_ALIGNMENT (> 80)."""
        return [eid for eid, r in self.sci_records.items()
                if r.sci_level == SCILevel.PRE_EVENT_ALIGNMENT]

    def get_critical_stress_events(self) -> List[str]:
        """Events where SSI level == CRITICAL (> 80)."""
        return [eid for eid, r in self.ssi_records.items()
                if r.ssi_level == SSILevel.CRITICAL]
