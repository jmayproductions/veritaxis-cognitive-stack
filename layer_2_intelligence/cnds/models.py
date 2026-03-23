"""CNDS models — 5 algorithm enums, dataclasses, and registry."""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


# ── Scenario type ─────────────────────────────────────────────────────────────

class ScenarioType(Enum):
    DISINFORMATION    = "Disinformation Campaign"
    CONSPIRACY        = "Conspiracy Theory"
    POLARIZATION      = "Political Polarization"
    HEALTH_MISINFO    = "Health Misinformation" 
    ECONOMIC_FUD      = "Economic Fear/Uncertainty"
    ELECTORAL_FRAUD   = "Election Fraud Claims"
    CLIMATE_DENIAL    = "Climate Change Denial"
    FOREIGN_INFLUENCE = "Foreign Influence Operation"


# ── Level enums (0-25 / 26-74 / 75-89 / 90-100) ──────────────────────────────

class NTSLevel(Enum):
    """Narrative Threat Score"""
    LOW_RISK      = "Low Risk"
    MODERATE_RISK = "Moderate Risk"
    HIGH_RISK     = "High Risk"
    CRITICAL_THREAT = "Critical Threat"


class CNESLevel(Enum):
    """Counter-Narrative Effectiveness Score"""
    LOW_EFFECTIVENESS      = "Low Effectiveness"
    MODERATE_EFFECTIVENESS = "Moderate Effectiveness"
    HIGH_EFFECTIVENESS     = "High Effectiveness"
    MAXIMUM_EFFECTIVENESS  = "Maximum Effectiveness"


class TSSLevel(Enum):
    """Truth Signal Strength"""
    WEAK_SIGNAL     = "Weak Signal"
    MODERATE_SIGNAL = "Moderate Signal"
    STRONG_SIGNAL   = "Strong Signal"
    VERIFIED_TRUTH  = "Verified Truth"


class BCPLevel(Enum):
    """Belief Correction Probability"""
    UNLIKELY_CORRECTION   = "Unlikely Correction"
    POSSIBLE_CORRECTION   = "Possible Correction"
    PROBABLE_CORRECTION   = "Probable Correction"
    CERTAIN_CORRECTION    = "Certain Correction"


class RSLevel(Enum):
    """Resilience Score"""
    VULNERABLE     = "Vulnerable"
    MODERATE_RESILIENCE = "Moderate Resilience"
    HIGH_RESILIENCE     = "High Resilience"
    MAXIMUM_RESILIENCE  = "Maximum Resilience"


# ── Level helpers ─────────────────────────────────────────────────────────────

def _nts_level(v: float) -> NTSLevel:
    if v <= 25: return NTSLevel.LOW_RISK
    if v < 75: return NTSLevel.MODERATE_RISK
    if v < 90: return NTSLevel.HIGH_RISK
    return NTSLevel.CRITICAL_THREAT


def _cnes_level(v: float) -> CNESLevel:
    if v <= 25: return CNESLevel.LOW_EFFECTIVENESS
    if v < 75: return CNESLevel.MODERATE_EFFECTIVENESS
    if v < 90: return CNESLevel.HIGH_EFFECTIVENESS
    return CNESLevel.MAXIMUM_EFFECTIVENESS


def _tss_level(v: float) -> TSSLevel:
    if v <= 25: return TSSLevel.WEAK_SIGNAL
    if v < 75: return TSSLevel.MODERATE_SIGNAL
    if v < 90: return TSSLevel.STRONG_SIGNAL
    return TSSLevel.VERIFIED_TRUTH


def _bcp_level(v: float) -> BCPLevel:
    if v <= 25: return BCPLevel.UNLIKELY_CORRECTION
    if v < 75: return BCPLevel.POSSIBLE_CORRECTION
    if v < 90: return BCPLevel.PROBABLE_CORRECTION
    return BCPLevel.CERTAIN_CORRECTION


def _rs_level(v: float) -> RSLevel:
    if v <= 25: return RSLevel.VULNERABLE
    if v < 75: return RSLevel.MODERATE_RESILIENCE
    if v < 90: return RSLevel.HIGH_RESILIENCE
    return RSLevel.MAXIMUM_RESILIENCE


# ── Scenario record ───────────────────────────────────────────────────────────

@dataclass
class ScenarioRecord:
    scenario_id:    str
    name:           str
    scenario_type:  ScenarioType
    archetype:      str
    description:    str


# ── Algorithm records ─────────────────────────────────────────────────────────

@dataclass
class NTSRecord:
    """Narrative Threat Score — measures potential harm of narrative."""
    cps:              float  # from CIBFS
    bis:              float  # from CIBFS
    eai:              float  # from CIBFS
    spread_velocity:  float  # rate of spread
    nvg:              float  # narrative virality/grip
    nts:              float = field(init=False)
    nts_level:        NTSLevel = field(init=False)
    
    def __post_init__(self):
        self.nts = round((self.cps + self.bis + self.eai + self.spread_velocity + self.nvg) / 5, 2)
        self.nts_level = _nts_level(self.nts)


@dataclass
class CNESRecord:
    """Counter-Narrative Effectiveness Score — measures response effectiveness."""
    reach:                float  # audience reach
    engagement:           float  # engagement metrics
    belief_shift:         float  # measured belief change
    narrative_disruption: float  # disruption of target narrative
    cnes:                 float = field(init=False)
    cnes_level:           CNESLevel = field(init=False)
    
    def __post_init__(self):
        self.cnes = round((self.reach + self.engagement + self.belief_shift + self.narrative_disruption) / 4, 2)
        self.cnes_level = _cnes_level(self.cnes)


@dataclass
class TSSRecord:
    """Truth Signal Strength — measures clarity of verified information."""
    evidence_quality:    float  # quality of evidence
    source_credibility:  float  # credibility of sources
    cross_verification:  float  # cross-verification score
    transparency:        float  # transparency score
    tss:                 float = field(init=False)
    tss_level:           TSSLevel = field(init=False)
    
    def __post_init__(self):
        # Weighted sum: evidence quality is most important
        self.tss = round((self.evidence_quality * 0.4 + self.source_credibility * 0.25 + 
                         self.cross_verification * 0.25 + self.transparency * 0.1), 2)
        self.tss_level = _tss_level(self.tss)


@dataclass
class BCPRecord:
    """Belief Correction Probability — likelihood of changing beliefs."""
    tss:                 float  # truth signal strength
    cdr:                 float  # cognitive dissonance resistance (from CIBFS)
    emotional_resonance: float  # emotional appeal of truth
    trust_alignment:     float  # trust in messenger/source
    bcp:                 float = field(init=False)
    bcp_level:           BCPLevel = field(init=False)
    
    def __post_init__(self):
        self.bcp = round((self.tss - self.cdr + self.emotional_resonance + self.trust_alignment) / 4, 2)
        self.bcp = max(0, min(100, self.bcp))  # clamp to 0-100 range
        self.bcp_level = _bcp_level(self.bcp)


@dataclass  
class RSRecord:
    """Resilience Score — system resistance to manipulation."""
    media_literacy:        float  # media literacy levels
    source_diversity:      float  # diversity of information sources
    cognitive_flexibility: float  # cognitive flexibility
    platform_transparency: float  # platform algorithm transparency
    rs:                    float = field(init=False)
    rs_level:              RSLevel = field(init=False)
    
    def __post_init__(self):
        self.rs = round((self.media_literacy + self.source_diversity + 
                        self.cognitive_flexibility + self.platform_transparency) / 4, 2)
        self.rs_level = _rs_level(self.rs)


# ── Registry ──────────────────────────────────────────────────────────────────

@dataclass
class CNDSRegistry:
    scenarios:    Dict[str, ScenarioRecord] = field(default_factory=dict)
    nts_records:  Dict[str, NTSRecord] = field(default_factory=dict)
    cnes_records: Dict[str, CNESRecord] = field(default_factory=dict)
    tss_records:  Dict[str, TSSRecord] = field(default_factory=dict)
    bcp_records:  Dict[str, BCPRecord] = field(default_factory=dict)
    rs_records:   Dict[str, RSRecord] = field(default_factory=dict)

    def add(self, scenario: ScenarioRecord, nts: NTSRecord, cnes: CNESRecord,
            tss: TSSRecord, bcp: BCPRecord, rs: RSRecord) -> None:
        sid = scenario.scenario_id
        self.scenarios[sid] = scenario
        self.nts_records[sid] = nts
        self.cnes_records[sid] = cnes
        self.tss_records[sid] = tss
        self.bcp_records[sid] = bcp
        self.rs_records[sid] = rs