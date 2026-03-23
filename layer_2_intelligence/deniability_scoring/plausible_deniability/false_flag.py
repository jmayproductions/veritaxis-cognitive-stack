"""
False Flag Operation Detection
================================

Detects false flag operations - staged incidents designed to be attributed
to another party for political/strategic advantage.

Core False Flag Detection + Extended Layers A-E:
- Layer A: Evidence Integrity (planted/fabricated evidence)
- Layer B: Logistics Anomalies (operational footprint mismatches)
- Layer C: Media Diffusion Patterns (coordinated narrative seeding)
- Layer D: Signature Reuse (repeated tactical patterns)
- Layer E: Outcome Benefits (cui bono strategic advantages)

FFPD Components (False Flag Plausible Deniability Score):
- evidence_integrity_score: 0-25 (planted evidence, chain anomalies)
- logistics_anomaly_score: 0-20 (operational mismatches)
- media_diffusion_score: 0-20 (narrative coordination)
- signature_reuse_score: 0-20 (tactical pattern repetition)
- outcome_benefit_score: 0-15 (strategic advantages)
Total FFPD: 0-100
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Set
from enum import Enum


class EvidenceType(Enum):
    """Types of evidence"""
    PHYSICAL = "physical"
    DIGITAL = "digital"
    DOCUMENTARY = "documentary"
    TESTIMONIAL = "testimonial"


class TacticalSignature(Enum):
    """Tactical operation signatures"""
    BOMBING = "bombing"
    SHOOTING = "shooting"
    CYBERATTACK = "cyberattack"
    CHEMICAL = "chemical"
    KIDNAPPING = "kidnapping"


@dataclass
class LayerA_EvidenceIntegrity:
    """
    Layer A: Evidence Integrity Analysis
    
    Description: Detect planted, fabricated, or staged evidence through
    forensic analysis of evidence quality and chain of custody.
    
    Indicators:
    - Evidence too perfect/convenient
    - Planted identifiers (passports, manifestos)
    - Chain of custody anomalies
    - Forensic inconsistencies
    """
    
    # Planted evidence
    planted_identifiers: List[str] = field(default_factory=list)
    evidence_too_perfect: bool = False
    evidence_convenience_score: float = 0.0  # 0-100
    
    # Chain of custody
    chain_anomalies: List[str] = field(default_factory=list)
    custody_gaps_hours: int = 0
    handling_inconsistencies: List[str] = field(default_factory=list)
    
    # Forensic analysis
    forensic_mismatches: List[str] = field(default_factory=list)
    expert_skepticism: List[str] = field(default_factory=list)
    
    # Evidence quality
    amateur_mistakes_in_pro_op: bool = False
    professional_elements_in_amateur_op: bool = False
    skill_level_inconsistencies: List[str] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """Calculate evidence integrity suspicion (0-100)"""
        suspicion = 0.0
        
        # Planted identifiers (classic false flag)
        suspicion += min(len(self.planted_identifiers) * 12, 30)
        
        # Evidence too perfect
        if self.evidence_too_perfect:
            suspicion += 20
        
        # Convenience score
        suspicion += self.evidence_convenience_score * 0.15  # Scale to max 15
        
        # Chain anomalies
        suspicion += min(len(self.chain_anomalies) * 8, 20)
        
        # Custody gaps (>6 hours suspicious)
        if self.custody_gaps_hours > 6:
            suspicion += 15
        
        # Forensic mismatches
        suspicion += min(len(self.forensic_mismatches) * 7, 20)
        
        # Skill level inconsistencies
        if self.amateur_mistakes_in_pro_op:
            suspicion += 15
        if self.professional_elements_in_amateur_op:
            suspicion += 15
        
        return min(100.0, suspicion)


@dataclass
class LayerB_LogisticsAnomalies:
    """
    Layer B: Logistics Anomalies Analysis
    
    Description: Detect operational footprint mismatches between claimed
    perpetrator capabilities and actual execution.
    
    Indicators:
    - Advanced equipment beyond claimed actor capabilities
    - Sophisticated coordination inconsistent with narrative
    - Supply chain traceable to other actors
    """
    
    # Equipment analysis
    advanced_equipment: List[str] = field(default_factory=list)
    equipment_beyond_capabilities: bool = False
    equipment_traceable: List[Dict[str, Any]] = field(default_factory=list)
    
    # Coordination analysis
    sophisticated_coordination: bool = False
    claimed_actor_capability_level: str = "amateur"  # amateur, semi-pro, professional
    actual_operation_complexity: str = "amateur"
    
    # Supply chain
    supply_chain_mismatches: List[str] = field(default_factory=list)
    funding_sources_inconsistent: bool = False
    
    # Training indicators
    training_level_indicators: List[str] = field(default_factory=list)
    tradecraft_mismatches: List[str] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """Calculate logistics anomaly suspicion (0-100)"""
        suspicion = 0.0
        
        # Equipment beyond capabilities
        if self.equipment_beyond_capabilities:
            suspicion += 25
        suspicion += min(len(self.advanced_equipment) * 6, 20)
        
        # Traceable equipment
        suspicion += min(len(self.equipment_traceable) * 8, 20)
        
        # Capability mismatch
        capability_levels = {"amateur": 1, "semi-pro": 2, "professional": 3}
        claimed_level = capability_levels.get(self.claimed_actor_capability_level, 1)
        actual_level = capability_levels.get(self.actual_operation_complexity, 1)
        
        if actual_level > claimed_level:
            suspicion += (actual_level - claimed_level) * 15
        
        # Sophisticated coordination
        if self.sophisticated_coordination:
            suspicion += 20
        
        # Supply chain mismatches
        suspicion += min(len(self.supply_chain_mismatches) * 7, 20)
        
        # Funding inconsistencies
        if self.funding_sources_inconsistent:
            suspicion += 15
        
        # Tradecraft mismatches
        suspicion += min(len(self.tradecraft_mismatches) * 6, 15)
        
        return min(100.0, suspicion)


@dataclass
class LayerC_MediaDiffusionPatterns:
    """
    Layer C: Media Diffusion Patterns Analysis
    
    Description: Detect coordinated narrative seeding and amplification
    that suggests pre-planned attribution.
    
    Indicators:
    - Attribution narrative appears before official investigation
    - Coordinated social media amplification
    - Identical framing across multiple outlets
    """
    
    # Timing analysis
    incident_timestamp: Optional[datetime] = None
    first_attribution_timestamp: Optional[datetime] = None
    official_investigation_timestamp: Optional[datetime] = None
    
    # Social amplification
    coordinated_amplification: bool = False
    bot_activity_detected: bool = False
    amplification_accounts: List[str] = field(default_factory=list)
    
    # Narrative uniformity
    identical_framing_sources: List[str] = field(default_factory=list)
    narrative_talking_points: List[str] = field(default_factory=list)
    
    # Preparation indicators
    pre_prepared_materials: List[str] = field(default_factory=list)
    narrative_seeding_detected: bool = False
    
    def calculate_suspicion(self) -> float:
        """Calculate media diffusion suspicion (0-100)"""
        suspicion = 0.0
        
        # Attribution before investigation
        if (self.first_attribution_timestamp and 
            self.official_investigation_timestamp and
            self.first_attribution_timestamp < self.official_investigation_timestamp):
            time_gap = (self.official_investigation_timestamp - 
                       self.first_attribution_timestamp).total_seconds() / 3600
            
            if time_gap > 24:
                suspicion += 25
            elif time_gap > 12:
                suspicion += 18
            elif time_gap > 6:
                suspicion += 12
        
        # Coordinated amplification
        if self.coordinated_amplification:
            suspicion += 20
        if self.bot_activity_detected:
            suspicion += 15
        
        suspicion += min(len(self.amplification_accounts) * 3, 15)
        
        # Narrative uniformity
        if len(self.identical_framing_sources) > 5:
            suspicion += 20
        elif len(self.identical_framing_sources) > 2:
            suspicion += 12
        
        # Pre-prepared materials
        if self.pre_prepared_materials:
            suspicion += 25
        
        if self.narrative_seeding_detected:
            suspicion += 20
        
        return min(100.0, suspicion)


@dataclass
class LayerD_SignatureReuse:
    """
    Layer D: Signature Reuse Analysis
    
    Description: Detect repeated tactical patterns across incidents that
    suggest common operational source despite different attribution.
    
    Indicators:
    - Identical bomb-making techniques
    - Recurring operational patterns
    - Similar target selection
    """
    
    # Tactical patterns
    current_incident_signature: Optional[TacticalSignature] = None
    historical_matches: List[Dict[str, Any]] = field(default_factory=list)
    
    # Technical analysis
    technical_similarities: List[str] = field(default_factory=list)
    unique_technical_markers: List[str] = field(default_factory=list)
    
    # Target patterns
    target_type_pattern: List[str] = field(default_factory=list)
    timing_patterns: List[str] = field(default_factory=list)
    
    # Attribution divergence
    attributed_to_different_actors: bool = False
    previous_attributions: List[str] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """Calculate signature reuse suspicion (0-100)"""
        suspicion = 0.0
        
        # Historical matches (identical techniques)
        if len(self.historical_matches) > 3:
            suspicion += 30
        elif len(self.historical_matches) > 1:
            suspicion += 20
        
        # Technical similarities
        suspicion += min(len(self.technical_similarities) * 8, 25)
        
        # Unique technical markers (smoking gun)
        suspicion += min(len(self.unique_technical_markers) * 12, 30)
        
        # Target patterns
        if len(self.target_type_pattern) > 2:
            suspicion += 15
        
        # Attribution divergence (same technique, different blame)
        if self.attributed_to_different_actors:
            if len(self.previous_attributions) > 2:
                suspicion += 25
            else:
                suspicion += 15
        
        return min(100.0, suspicion)


@dataclass
class LayerE_OutcomeBenefits:
    """
    Layer E: Outcome Benefits Analysis
    
    Description: Cui bono analysis - who strategically benefits from the
    incident and its attribution.
    
    Indicators:
    - Policy changes favoring specific actors
    - Military/security budget increases
    - Political capital gains
    - Strategic positioning advantages
    """
    
    # Policy impacts
    policy_changes: List[Dict[str, Any]] = field(default_factory=list)
    policy_beneficiaries: List[str] = field(default_factory=list)
    
    # Financial benefits
    budget_increases: List[Dict[str, Any]] = field(default_factory=list)
    defense_contract_awards: List[str] = field(default_factory=list)
    
    # Political benefits
    political_capital_gains: List[str] = field(default_factory=list)
    election_timing_correlation: bool = False
    
    # Strategic advantages
    strategic_positioning: List[str] = field(default_factory=list)
    military_justifications: List[str] = field(default_factory=list)
    
    # Timing
    rapid_benefits_days: int = 0  # Days to first major benefit
    
    def calculate_suspicion(self) -> float:
        """Calculate outcome benefits suspicion (0-100)"""
        suspicion = 0.0
        
        # Policy changes
        suspicion += min(len(self.policy_changes) * 6, 20)
        
        # Budget increases
        suspicion += min(len(self.budget_increases) * 8, 20)
        
        # Defense contracts (follow the money)
        suspicion += min(len(self.defense_contract_awards) * 7, 20)
        
        # Political capital
        suspicion += min(len(self.political_capital_gains) * 6, 18)
        
        # Election timing
        if self.election_timing_correlation:
            suspicion += 15
        
        # Strategic advantages
        suspicion += min(len(self.strategic_positioning) * 5, 15)
        suspicion += min(len(self.military_justifications) * 6, 15)
        
        # Rapid benefits (suspicious if <30 days)
        if self.rapid_benefits_days > 0 and self.rapid_benefits_days < 30:
            suspicion += 20
        elif self.rapid_benefits_days < 60:
            suspicion += 12
        
        return min(100.0, suspicion)


@dataclass
class R20_EvidencePlanting:
    """
    R20: Evidence Planting Detection
    
    Logic: IF planted identifiers OR chain of custody gaps >6 hours
    OR evidence convenience >70 THEN increase 'evidence_integrity_score'
    """
    
    rule_id: str = "R20"
    triggered: bool = False
    
    # Evidence analysis
    planted_items: List[str] = field(default_factory=list)
    custody_gaps_hours: int = 0
    evidence_convenience_score: float = 0.0
    
    def evaluate(self) -> float:
        """Evaluate evidence planting score (0-25)"""
        score = 0.0
        
        if self.planted_items:
            score += min(len(self.planted_items) * 8, 18)
            self.triggered = True
        
        if self.custody_gaps_hours > 6:
            score += 10
            self.triggered = True
        
        if self.evidence_convenience_score > 70:
            score += 12
            self.triggered = True
        
        return min(score, 25.0)


@dataclass
class R21_CapabilityMismatch:
    """
    R21: Capability Mismatch Detection
    
    Logic: IF operational complexity exceeds claimed actor capabilities
    OR equipment traceable to other source THEN increase 'logistics_anomaly_score'
    """
    
    rule_id: str = "R21"
    triggered: bool = False
    
    # Capability analysis
    claimed_level: str = "amateur"
    actual_level: str = "amateur"
    equipment_traceable: bool = False
    
    def evaluate(self) -> float:
        """Evaluate capability mismatch score (0-20)"""
        score = 0.0
        
        capability_levels = {"amateur": 1, "semi-pro": 2, "professional": 3}
        claimed = capability_levels.get(self.claimed_level, 1)
        actual = capability_levels.get(self.actual_level, 1)
        
        if actual > claimed:
            score += (actual - claimed) * 8
            self.triggered = True
        
        if self.equipment_traceable:
            score += 12
            self.triggered = True
        
        return min(score, 20.0)


@dataclass
class R22_PreemptiveAttribution:
    """
    R22: Preemptive Attribution Detection
    
    Logic: IF attribution appears >6 hours before official investigation
    OR coordinated amplification detected THEN increase 'media_diffusion_score'
    """
    
    rule_id: str = "R22"
    triggered: bool = False
    
    # Timing
    attribution_hours_before_investigation: int = 0
    coordinated_amplification: bool = False
    
    def evaluate(self) -> float:
        """Evaluate preemptive attribution score (0-20)"""
        score = 0.0
        
        if self.attribution_hours_before_investigation > 24:
            score += 15
            self.triggered = True
        elif self.attribution_hours_before_investigation > 12:
            score += 12
            self.triggered = True
        elif self.attribution_hours_before_investigation > 6:
            score += 8
            self.triggered = True
        
        if self.coordinated_amplification:
            score += 10
            self.triggered = True
        
        return min(score, 20.0)


@dataclass
class R23_TacticalSignatureMatch:
    """
    R23: Tactical Signature Match Detection
    
    Logic: IF unique technical markers match previous incidents attributed
    to different actors THEN increase 'signature_reuse_score'
    """
    
    rule_id: str = "R23"
    triggered: bool = False
    
    # Pattern matching
    unique_markers_matched: int = 0
    attributed_to_different_actors: bool = False
    
    def evaluate(self) -> float:
        """Evaluate tactical signature match score (0-20)"""
        score = 0.0
        
        if self.unique_markers_matched > 0:
            score += min(self.unique_markers_matched * 8, 15)
            self.triggered = True
        
        if self.attributed_to_different_actors and self.unique_markers_matched > 0:
            score += 10
            self.triggered = True
        
        return min(score, 20.0)


@dataclass
class R24_RapidBenefits:
    """
    R24: Rapid Benefits Detection
    
    Logic: IF policy/budget changes occur within 30 days benefiting
    specific actors THEN increase 'outcome_benefit_score'
    """
    
    rule_id: str = "R24"
    triggered: bool = False
    
    # Benefit tracking
    benefit_count: int = 0
    days_to_first_benefit: int = 0
    
    def evaluate(self) -> float:
        """Evaluate rapid benefits score (0-15)"""
        score = 0.0
        
        if self.benefit_count > 0:
            score += min(self.benefit_count * 3, 8)
            self.triggered = True
        
        if self.days_to_first_benefit > 0 and self.days_to_first_benefit < 30:
            score += 10
            self.triggered = True
        elif self.days_to_first_benefit < 60:
            score += 6
            self.triggered = True
        
        return min(score, 15.0)


class FFPD_Calculator:
    """
    False Flag Plausible Deniability Score Calculator
    
    Aggregates R20-R24 rule outputs into composite FFPD (0-100)
    """
    
    def __init__(self):
        self.rules: Dict[str, Any] = {}
    
    def add_rule(self, rule):
        """Register detection rule"""
        self.rules[rule.rule_id] = rule
    
    def calculate_ffpd(self) -> Dict[str, Any]:
        """Calculate FFPD from registered rules"""
        # Evaluate all rules
        r20_score = self.rules.get("R20").evaluate() if "R20" in self.rules else 0.0
        r21_score = self.rules.get("R21").evaluate() if "R21" in self.rules else 0.0
        r22_score = self.rules.get("R22").evaluate() if "R22" in self.rules else 0.0
        r23_score = self.rules.get("R23").evaluate() if "R23" in self.rules else 0.0
        r24_score = self.rules.get("R24").evaluate() if "R24" in self.rules else 0.0
        
        # Map to FFPD components
        evidence_integrity = r20_score  # 0-25
        logistics_anomaly = r21_score  # 0-20
        media_diffusion = r22_score  # 0-20
        signature_reuse = r23_score  # 0-20
        outcome_benefit = r24_score  # 0-15
        
        # Total FFPD
        ffpd_total = (
            evidence_integrity + 
            logistics_anomaly + 
            media_diffusion + 
            signature_reuse + 
            outcome_benefit
        )
        
        # Categorize
        if ffpd_total >= 80:
            category = "critical"
        elif ffpd_total >= 60:
            category = "high"
        elif ffpd_total >= 30:
            category = "moderate"
        else:
            category = "low"
        
        return {
            "ffpd_total": round(ffpd_total, 2),
            "category": category,
            "components": {
                "evidence_integrity": round(evidence_integrity, 2),
                "logistics_anomaly": round(logistics_anomaly, 2),
                "media_diffusion": round(media_diffusion, 2),
                "signature_reuse": round(signature_reuse, 2),
                "outcome_benefit": round(outcome_benefit, 2)
            },
            "rules_triggered": [
                rule.rule_id 
                for rule in self.rules.values() 
                if rule.triggered
            ]
        }


class FalseFlagPD:
    """
    Comprehensive False Flag Operation Analyzer
    
    Integrates all 5 layers (A-E) with FFPD calculation
    """
    
    def __init__(self):
        self.layers: Dict[str, Any] = {}
        self.calculator = FFPD_Calculator()
    
    def analyze_layer_a(self, layer: LayerA_EvidenceIntegrity) -> float:
        """Analyze Layer A: Evidence Integrity"""
        self.layers["layer_a"] = layer
        return layer.calculate_suspicion()
    
    def analyze_layer_b(self, layer: LayerB_LogisticsAnomalies) -> float:
        """Analyze Layer B: Logistics Anomalies"""
        self.layers["layer_b"] = layer
        return layer.calculate_suspicion()
    
    def analyze_layer_c(self, layer: LayerC_MediaDiffusionPatterns) -> float:
        """Analyze Layer C: Media Diffusion"""
        self.layers["layer_c"] = layer
        return layer.calculate_suspicion()
    
    def analyze_layer_d(self, layer: LayerD_SignatureReuse) -> float:
        """Analyze Layer D: Signature Reuse"""
        self.layers["layer_d"] = layer
        return layer.calculate_suspicion()
    
    def analyze_layer_e(self, layer: LayerE_OutcomeBenefits) -> float:
        """Analyze Layer E: Outcome Benefits"""
        self.layers["layer_e"] = layer
        return layer.calculate_suspicion()
    
    def calculate_comprehensive_ffpd(self) -> Dict[str, Any]:
        """Calculate complete FFPD with all layers and rules"""
        ffpd_result = self.calculator.calculate_ffpd()
        
        # Add layer suspicions
        layer_suspicions = {
            layer_name: layer.calculate_suspicion()
            for layer_name, layer in self.layers.items()
        }
        
        ffpd_result["false_flag_layers"] = layer_suspicions
        ffpd_result["highest_suspicion_layer"] = max(
            layer_suspicions.items(), 
            key=lambda x: x[1]
        )[0] if layer_suspicions else None
        
        return ffpd_result
