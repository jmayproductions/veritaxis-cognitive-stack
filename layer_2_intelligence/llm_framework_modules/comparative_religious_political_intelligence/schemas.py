"""
Pydantic schemas for Comparative Religious-Political Intelligence System.

Based on Max Weber's 'The Religion of China: Confucianism and Taoism' 
and religious persecution/moral panic analysis.
"""

from typing import List, Optional, Dict, Any, Literal
from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from enum import Enum


# ============================================================================
# ENUMS & CONSTANTS
# ============================================================================

class SystemType(str, Enum):
    """Types of religious-political systems"""
    FEUDAL = "feudal"
    PREBENDAL = "prebendal"
    BUREAUCRATIC = "bureaucratic"
    PATRIMONIAL = "patrimonial"
    THEOCRATIC = "theocratic"
    SECTARIAN = "sectarian"


class ReligiousOrientation(str, Enum):
    """Ethical orientation types"""
    WORLD_AFFIRMING = "world_affirming"  # Confucianism
    WORLD_REJECTING = "world_rejecting"  # Puritanism
    WORLD_ESCAPING = "world_escaping"  # Taoism
    WORLD_TRANSFORMING = "world_transforming"  # T'ai P'ing


class RationalizationLevel(str, Enum):
    """Degree of magic elimination"""
    LOW = "low"  # Magic integrated
    MODERATE = "moderate"  # Magic tolerated
    HIGH = "high"  # Magic rejected
    COMPLETE = "complete"  # Total disenchantment


class TaxSystemType(str, Enum):
    """Taxation system models"""
    CORVEE_STATE = "corvee_state"
    TAX_STATE = "tax_state"
    MIXED_SYSTEM = "mixed_system"
    QUOTA_LEVY = "quota_levy"


class HeresyThreatLevel(str, Enum):
    """State tolerance levels"""
    ZERO = "zero"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    FULL = "full"


# ============================================================================
# BUREAUCRATIC SYSTEMS
# ============================================================================

class BureaucraticOffice(BaseModel):
    """Office qualification and structure"""
    title: str = Field(..., description="Official position title")
    qualification_path: Literal["hereditary", "exam", "purchase", "favor"] = Field(
        ..., description="How office is obtained"
    )
    income_source: Literal["salary", "prebend", "tax_surplus", "fees"] = Field(
        ..., description="Revenue mechanism"
    )
    term_duration_years: Optional[int] = Field(None, ge=1, le=50)
    rotation_required: bool = Field(False, description="Mandatory relocation")
    home_province_ban: bool = Field(False, description="Cannot serve in native region")
    
    
class PrebendSystem(BaseModel):
    """Prebendal bureaucracy structure"""
    fixed_quota: float = Field(..., gt=0, description="Required tax delivery amount")
    actual_collection: float = Field(..., gt=0, description="Real tax extracted")
    surplus_retained: float = Field(0, ge=0, description="Unofficial income")
    surtax_multiplier: float = Field(1.1, ge=1.0, le=3.0, description="Collection fees")
    exchange_arbitrage: bool = Field(False, description="Currency manipulation enabled")
    corruption_normalized: bool = Field(True)
    

class BureaucraticSystem(BaseModel):
    """Complete bureaucratic state model"""
    system_type: SystemType
    centralization_score: float = Field(..., ge=0, le=100)
    offices: List[BureaucraticOffice] = Field(default_factory=list)
    prebend_system: Optional[PrebendSystem] = None
    exam_based_merit: bool = Field(False)
    ritual_legitimacy: bool = Field(True)
    legal_formalism: bool = Field(False, description="Codified law vs patriarchal discretion")
    administrative_reach: float = Field(50, ge=0, le=100, description="% effective control")
    

# ============================================================================
# RELIGIOUS ETHICS & RATIONALIZATION
# ============================================================================

class ReligiousEthic(BaseModel):
    """Core religious-ethical system"""
    name: str = Field(..., description="e.g., 'Confucianism', 'Puritanism'")
    orientation: ReligiousOrientation
    rationalization_level: RationalizationLevel
    magic_retained: bool
    salvation_mode: str = Field(..., description="Path to spiritual fulfillment")
    sin_concept: str = Field(..., description="How moral failure is defined")
    vocation_concept: bool = Field(False, description="Divine calling to work")
    economic_logic: str = Field(..., description="Relationship to wealth/profit")
    social_ideal: str = Field(..., description="Perfect person archetype")
    

class ConfucianEthic(BaseModel):
    """Confucian logic system specifics"""
    ritual_mastery_required: bool = Field(True)
    classical_literacy_score: float = Field(..., ge=0, le=100)
    propriety_emphasis: float = Field(..., ge=0, le=100, description="Li importance")
    piety_structure: Literal["vertical", "horizontal", "both"] = Field("both")
    gentleman_ideal: bool = Field(True, description="Junzi as goal")
    natural_law_absent: bool = Field(True)
    professionalism_downgraded: bool = Field(True)
    harmony_over_change: bool = Field(True)
    

class PuritanEthic(BaseModel):
    """Puritan/Protestant logic system"""
    calling_doctrine: bool = Field(True)
    ascetic_discipline: bool = Field(True)
    grace_dependence: bool = Field(True)
    bible_centered: bool = Field(True)
    ecclesiastical_community: bool = Field(True, description="Strong church structure")
    capitalist_spirit: bool = Field(True, description="Rationalized economic calculation")
    inner_worldly_asceticism: bool = Field(True)
    radical_sin_concept: bool = Field(True)
    

class ComparativeReligiousAnalysis(BaseModel):
    """Weberian comparative framework"""
    confucian_ethic: ConfucianEthic
    puritan_ethic: PuritanEthic
    tension_score: float = Field(..., ge=0, le=10, description="Divergence magnitude")
    capitalism_compatibility: Dict[str, float] = Field(
        default_factory=lambda: {"confucian": 0.3, "puritan": 0.9}
    )
    rationalization_comparison: Dict[str, str] = Field(default_factory=dict)
    

# ============================================================================
# TAXATION & ECONOMIC SYSTEMS
# ============================================================================

class CorveeSystem(BaseModel):
    """Labor-based taxation"""
    laborers_per_project: int = Field(..., gt=0)
    project_type: Literal["canal", "dike", "wall", "grain_transport"] = Field(...)
    territory_size: float = Field(..., gt=0)
    pacification_level: float = Field(50, ge=0, le=100)
    infrastructure_legitimacy: bool = Field(True)
    

class TaxState(BaseModel):
    """Monetary/kind taxation"""
    land_tax_rate: float = Field(..., ge=0, le=1.0, description="% of yield")
    currency_stability: float = Field(50, ge=0, le=100)
    bureaucratic_trust: float = Field(50, ge=0, le=100)
    collection_efficiency: float = Field(60, ge=0, le=100)
    

class TaxationSystem(BaseModel):
    """Unified tax system model"""
    system_type: TaxSystemType
    corvee_system: Optional[CorveeSystem] = None
    tax_state: Optional[TaxState] = None
    transition_trigger: Optional[str] = Field(None, description="Condition for system change")
    river_control_importance: float = Field(80, ge=0, le=100)
    

# ============================================================================
# ORTHODOXY & HERESY CONTROL
# ============================================================================

class PhilosophicalSchool(BaseModel):
    """Competing ideology"""
    name: str = Field(..., description="e.g., 'Yang Chu', 'Mo Ti'")
    stance: str = Field(..., description="Core ideology")
    compatibility_with_state: float = Field(..., ge=0, le=100)
    status: Literal["orthodox", "heterodox", "assimilated", "suppressed"] = Field(...)
    

class OrthodoxyConsolidation(BaseModel):
    """How orthodoxy emerges and stabilizes"""
    dominant_school: str = Field("Confucianism")
    competing_schools: List[PhilosophicalSchool] = Field(default_factory=list)
    bureaucratic_anchoring: bool = Field(True)
    ritual_legitimation: bool = Field(True)
    examination_system: bool = Field(True)
    textual_canon: List[str] = Field(default_factory=list, description="Authoritative texts")
    crisis_response: str = Field(..., description="How orthodoxy reacts to threat")
    

class HeresyControl(BaseModel):
    """State heresy suppression model"""
    sect_name: str
    threat_level: HeresyThreatLevel
    charismatic_leader: bool = Field(False)
    organized_outside_state: bool = Field(False)
    promises_salvation: bool = Field(False)
    popular_traction: bool = Field(False)
    state_action: Literal["tolerated", "watched", "suppressed", "executed", "integrated"] = Field(...)
    suppression_rationale: str = Field(..., description="Why state acts")
    

class SectarianMovement(BaseModel):
    """Religious insurgency model"""
    name: str = Field(..., description="e.g., 'T'ai P'ing Rebellion'")
    period: str = Field(..., description="Time range")
    founder: str
    ideology_sources: List[str] = Field(default_factory=list, description="Doctrinal influences")
    anti_confucian: bool = Field(False)
    iconoclastic: bool = Field(False)
    ascetic_rules: List[str] = Field(default_factory=list)
    political_ambition: bool = Field(False)
    military_capacity: bool = Field(False)
    outcome: Literal["success", "suppressed", "partial_integration", "ongoing"] = Field(...)
    

# ============================================================================
# MORAL PANIC & PERSECUTION
# ============================================================================

class MoralPanicTrigger(BaseModel):
    """Initiation event"""
    event_type: Literal["abuse_allegation", "cultural_threat", "media_exposure", "policy_shock"] = Field(...)
    initial_claim: str = Field(..., description="First narrative")
    validation_actors: List[str] = Field(default_factory=list, description="Who amplifies")
    media_format: List[str] = Field(default_factory=list, description="Distribution channels")
    

class FolkDevilConstruction(BaseModel):
    """Scapegoat creation logic"""
    target_group: str = Field(..., description="e.g., 'FLDS', 'Muslims', 'Satanists'")
    racialization: bool = Field(False, description="Race-coded threat")
    sexual_suspicion: bool = Field(False, description="Hypersexual/violent framing")
    cultural_backwardness: bool = Field(False)
    rescue_narrative: bool = Field(False, description="Salvation logic for victims")
    policy_effects: List[str] = Field(default_factory=list, description="Legal/institutional changes")
    

class MoralPanicCascade(BaseModel):
    """Full panic escalation model"""
    panic_name: str = Field(..., description="e.g., 'Satanic Panic'")
    trigger: MoralPanicTrigger
    folk_devil: FolkDevilConstruction
    institutional_amplification: List[str] = Field(default_factory=list, description="Law/courts/media")
    social_spread: float = Field(..., ge=0, le=100, description="% penetration")
    policy_shockwave: List[str] = Field(default_factory=list, description="Laws/regulations changed")
    collapse_timeline: Optional[str] = Field(None, description="When debunked")
    structural_damage: List[str] = Field(default_factory=list, description="Lasting harms")
    

class NarrativeFrame(BaseModel):
    """Recurring propaganda pattern"""
    frame_name: str = Field(..., description="e.g., 'Islamophobia Captivity Narrative'")
    pattern_steps: List[str] = Field(default_factory=list, description="Narrative sequence")
    canonical_text: Optional[str] = Field(None, description="Representative example")
    repetition_venues: List[str] = Field(default_factory=list)
    geopolitical_justification: bool = Field(False)
    gendered_racism: bool = Field(False)
    

# ============================================================================
# CANONICAL AUTHORITY & TEXTUAL POWER
# ============================================================================

class CanonicalText(BaseModel):
    """Authoritative scripture"""
    title: str
    tradition: Literal["Confucian", "Taoist", "Buddhist", "Christian", "Islamic"] = Field(...)
    interpretive_flexibility: float = Field(..., ge=0, le=100)
    state_endorsed: bool = Field(False)
    exam_requirement: bool = Field(False)
    

class CanonicalAuthority(BaseModel):
    """Textual power logic"""
    canon: List[CanonicalText] = Field(default_factory=list)
    exegesis_as_power: bool = Field(True, description="Interpretation = authority")
    innovation_suppressed: bool = Field(True, description="New doctrine rejected")
    literati_monopoly: bool = Field(True, description="Educated class controls meaning")
    ritual_pedagogy: bool = Field(True, description="Transmission via ceremony")
    

# ============================================================================
# CITY & CIVIC STRUCTURE
# ============================================================================

class CityStructure(BaseModel):
    """Urban civic model"""
    city_type: Literal["autonomous_trade", "state_initiated", "merchant_guild", "bureaucratic_hub"] = Field(...)
    legal_personality: bool = Field(False, description="City as legal entity")
    charter_rights: bool = Field(False)
    guild_power: Literal["none", "economic", "legal_political"] = Field(...)
    patron_deity: Optional[str] = Field(None)
    militia_rights: bool = Field(False)
    river_dependency: bool = Field(False, description="Infrastructure-linked")
    

class CivicComparison(BaseModel):
    """East-West city comparison"""
    western_city: CityStructure
    chinese_city: CityStructure
    autonomy_differential: float = Field(..., ge=-100, le=100, description="Difference score")
    capitalism_emergence: Dict[str, bool] = Field(default_factory=dict)
    

# ============================================================================
# ANALYSIS OUTPUTS
# ============================================================================

class BureaucracyResilienceScore(BaseModel):
    """State stability metrics"""
    overall_score: float = Field(..., ge=0, le=100)
    river_control: float = Field(..., ge=0, le=100)
    tax_efficiency: float = Field(..., ge=0, le=100)
    guild_cooperation: float = Field(..., ge=0, le=100)
    ritual_legitimacy: float = Field(..., ge=0, le=100)
    breakdown_risk: float = Field(..., ge=0, le=100, description="Collapse probability")
    

class ReligiousPoliticalAnalysis(BaseModel):
    """Complete comparative analysis output"""
    analysis_id: str = Field(..., description="Unique identifier")
    timestamp: datetime = Field(default_factory=datetime.now)
    bureaucratic_system: Optional[BureaucraticSystem] = None
    religious_ethic: Optional[ReligiousEthic] = None
    taxation_system: Optional[TaxationSystem] = None
    orthodoxy_model: Optional[OrthodoxyConsolidation] = None
    heresy_controls: List[HeresyControl] = Field(default_factory=list)
    moral_panics: List[MoralPanicCascade] = Field(default_factory=list)
    comparative_framework: Optional[ComparativeReligiousAnalysis] = None
    resilience_score: Optional[BureaucracyResilienceScore] = None
    insights: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    

# ============================================================================
# KNOWLEDGE BASE ENTRY
# ============================================================================

class KnowledgeEntry(BaseModel):
    """RAG knowledge base item"""
    entry_id: str
    chapter: int = Field(..., ge=1, le=13, description="Chapter number from Weber")
    logic_type: Literal[
        "logic_system", "schema", "algorithm", "principle", 
        "comparison", "narrative", "historical_case"
    ] = Field(...)
    title: str
    content: str = Field(..., min_length=10)
    tags: List[str] = Field(default_factory=list)
    domain: Literal[
        "confucianism", "taoism", "bureaucracy", "taxation", 
        "heresy_control", "moral_panic", "comparative_religion"
    ] = Field(...)
    relevance_score: float = Field(1.0, ge=0, le=1.0)
