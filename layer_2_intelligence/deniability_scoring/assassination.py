"""
Assassination Plausible Deniability Detection
==============================================

Detects plausible deniability patterns in political/ideological assassinations.

Narrative Patterns:
- Lone Wolf: Single actor, isolates motive to personal grievances
- Rogue Agent: Unauthorized subordinate acting independently  
- Accident/Misfire: Claims of collateral death or unintended outcome
- False Flag: Action staged to make another party look responsible

Detection Rules (R1-R4):
- R1: Attribution gaps (missing/redacted chain-of-evidence links)
- R2: Timing preemption (narrative before forensic evidence)
- R3: Tradecraft mismatch (lone-actor claim vs coordinated ops)
- R4: Benefit alignment (who profits strategically/politically)

DSS Components:
- evidence_gap_score: 0-40
- narrative_anomaly_score: 0-20
- tradecraft_inconsistency_score: 0-20
- benefit_alignment_score: 0-20
Total DSS: 0-100
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Any, Set
from uuid import uuid4


class NarrativePattern(Enum):
    """Common assassination deniability narratives"""
    LONE_WOLF = "lone_wolf"
    ROGUE_AGENT = "rogue_agent"
    ACCIDENT = "accident_misfire"
    FALSE_FLAG = "false_flag"
    MENTAL_INSTABILITY = "mental_health_instability"
    CRIMINAL_MOTIVE = "criminal_motive"
    MISTAKEN_IDENTITY = "mistaken_identity"


class ForensicIndicatorType(Enum):
    """Types of forensic evidence"""
    COMMUNICATIONS = "communications_metadata"
    DEVICE_ARTIFACTS = "device_forensics"
    FINANCIAL_TRACES = "financial_transactions"
    MOVEMENT_TIMELINE = "movement_timeline"
    PHYSICAL_FORENSICS = "physical_forensics"
    NARRATIVE_ASSETS = "narrative_statements"
    EVIDENCE_CHAIN = "chain_of_custody"


@dataclass
class LoneWolfPattern:
    """
    Lone Wolf narrative detection
    
    Description: Single actor explanation; isolates motive to personal
    grievances; reduces systemic attribution.
    
    Forensic Indicators:
    - Single-device comms with suspicious gaps
    - Rapid narrative sealing (official story locked quickly)
    - Lack of tradecraft showing coordination
    - Preparatory materials inconsistent with solitary actor
    """
    
    # Indicators
    single_device_comms: bool = False
    communication_gaps: List[Dict[str, Any]] = field(default_factory=list)
    narrative_sealed_hours: Optional[float] = None
    coordination_evidence: List[str] = field(default_factory=list)
    preparatory_materials: List[str] = field(default_factory=list)
    
    # Inconsistencies (red flags)
    multi_device_evidence: bool = False
    synchronized_booking_evidence: bool = False
    logistical_support_traces: bool = False
    
    def calculate_suspicion(self) -> float:
        """
        Calculate suspicion score for lone wolf claim
        
        Higher score = claim less credible (more evidence of coordination)
        """
        suspicion = 0.0
        
        # Rapid narrative sealing (< 24h)
        if self.narrative_sealed_hours and self.narrative_sealed_hours < 24:
            suspicion += 15
        
        # Coordination evidence
        if self.multi_device_evidence:
            suspicion += 20
        if self.synchronized_booking_evidence:
            suspicion += 15
        if self.logistical_support_traces:
            suspicion += 20
        if len(self.coordination_evidence) > 2:
            suspicion += 10
        
        # Communication gaps during critical periods
        if len(self.communication_gaps) > 3:
            suspicion += 10
        
        # Preparatory materials beyond single-person capability
        if len(self.preparatory_materials) > 5:
            suspicion += 10
        
        return min(100.0, suspicion)


@dataclass
class RogueAgentPattern:
    """
    Rogue Agent narrative detection
    
    Description: Actor framed as unauthorized subordinate acting independently.
    
    Forensic Indicators:
    - Chain-of-command anomalies
    - Removed orders in metadata  
    - Travel/expense records with redactions
    - Sudden personnel reassignments
    """
    
    # Chain-of-command indicators
    chain_of_command_gaps: List[str] = field(default_factory=list)
    removed_metadata_evidence: List[str] = field(default_factory=list)
    travel_expense_redactions: int = 0
    personnel_reassignments: List[Dict[str, Any]] = field(default_factory=list)
    
    # Authorization evidence
    verbal_only_orders: bool = False
    missing_written_authorization: bool = False
    backdated_authorizations: List[str] = field(default_factory=list)
    
    # Timeline correlation
    reassignment_timing_suspicious: bool = False
    
    def calculate_suspicion(self) -> float:
        """Calculate suspicion for rogue agent claim"""
        suspicion = 0.0
        
        # Chain-of-command gaps
        suspicion += min(len(self.chain_of_command_gaps) * 8, 30)
        
        # Metadata removal
        suspicion += min(len(self.removed_metadata_evidence) * 10, 25)
        
        # Redactions
        if self.travel_expense_redactions > 5:
            suspicion += 15
        
        # Verbal-only orders (classic deniability)
        if self.verbal_only_orders:
            suspicion += 20
        
        # Missing written authorization
        if self.missing_written_authorization:
            suspicion += 15
        
        # Backdated authorizations
        if self.backdated_authorizations:
            suspicion += 20
        
        # Suspicious timing of personnel moves
        if self.reassignment_timing_suspicious:
            suspicion += 10
        
        return min(100.0, suspicion)


@dataclass
class AccidentPattern:
    """
    Accident/Misfire narrative detection
    
    Description: Claims of collateral death or unintended outcome.
    
    Forensic Indicators:
    - Ballistics mismatch
    - Damage pattern inconsistent with claimed accident
    - Lack of safety protocol records
    """
    
    # Forensic mismatches
    ballistics_mismatch: bool = False
    damage_pattern_inconsistent: bool = False
    trajectory_analysis_conflicts: bool = False
    
    # Safety protocols
    safety_protocols_missing: bool = False
    safety_equipment_absent: bool = False
    procedural_violations: List[str] = field(default_factory=list)
    
    # Investigation anomalies
    rushed_accident_conclusion: bool = False
    independent_review_blocked: bool = False
    
    def calculate_suspicion(self) -> float:
        """Calculate suspicion for accident claim"""
        suspicion = 0.0
        
        # Forensic mismatches (strong indicators)
        if self.ballistics_mismatch:
            suspicion += 30
        if self.damage_pattern_inconsistent:
            suspicion += 25
        if self.trajectory_analysis_conflicts:
            suspicion += 20
        
        # Safety protocol gaps
        if self.safety_protocols_missing:
            suspicion += 15
        if self.safety_equipment_absent:
            suspicion += 10
        
        # Procedural violations
        suspicion += min(len(self.procedural_violations) * 5, 15)
        
        # Investigation anomalies
        if self.rushed_accident_conclusion:
            suspicion += 10
        if self.independent_review_blocked:
            suspicion += 20
        
        return min(100.0, suspicion)


@dataclass
class FalseFlagPattern:
    """
    False Flag narrative detection
    
    Description: Action staged to make another party look responsible.
    
    Forensic Indicators:
    - Planted identifiers (too convenient)
    - Staged digital artifacts
    - Anomalies in evidence chain
    - Improbable timing aligned to political benefits
    """
    
    # Planted evidence indicators
    planted_identifiers: List[str] = field(default_factory=list)
    staged_digital_artifacts: List[str] = field(default_factory=list)
    evidence_chain_anomalies: List[str] = field(default_factory=list)
    
    # Timing analysis
    politically_convenient_timing: bool = False
    benefit_to_accuser: List[str] = field(default_factory=list)
    rushed_attribution: bool = False
    
    # Evidence quality
    evidence_too_perfect: bool = False  # Professional ops rarely leave perfect trails
    amateur_mistakes_in_professional_op: bool = False
    inconsistent_skill_level: bool = False
    
    def calculate_suspicion(self) -> float:
        """Calculate suspicion for false flag staging"""
        suspicion = 0.0
        
        # Planted evidence
        suspicion += min(len(self.planted_identifiers) * 12, 30)
        suspicion += min(len(self.staged_digital_artifacts) * 10, 25)
        
        # Chain-of-custody issues
        suspicion += min(len(self.evidence_chain_anomalies) * 8, 20)
        
        # Timing analysis
        if self.politically_convenient_timing:
            suspicion += 15
        if self.rushed_attribution:
            suspicion += 10
        
        # Evidence quality mismatches
        if self.evidence_too_perfect:
            suspicion += 20
        if self.amateur_mistakes_in_professional_op:
            suspicion += 15
        if self.inconsistent_skill_level:
            suspicion += 10
        
        return min(100.0, suspicion)


@dataclass
class DetectionRule:
    """Base class for detection rules"""
    rule_id: str
    rule_name: str
    description: str
    triggered: bool = False
    confidence: float = 0.0
    evidence: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "rule_name": self.rule_name,
            "triggered": self.triggered,
            "confidence": self.confidence,
            "evidence": self.evidence
        }


@dataclass
class R1_AttributionGap(DetectionRule):
    """
    R1: Attribution Gap Detection
    
    Logic: IF expected link(s) in chain-of-custody OR comms path are
    missing or redacted AND alternative plausible links exist THEN
    increase 'deniability_suspicion'
    """
    
    rule_id: str = "R1"
    rule_name: str = "Attribution Gap"
    description: str = "Detects missing or redacted chain-of-evidence links"
    
    # Gap tracking
    expected_links: List[str] = field(default_factory=list)
    missing_links: List[str] = field(default_factory=list)
    redacted_links: List[str] = field(default_factory=list)
    alternative_links: List[str] = field(default_factory=list)
    
    def evaluate(self) -> float:
        """
        Evaluate attribution gap score (0-40)
        
        Returns contribution to evidence_gap_score component of DSS
        """
        gap_count = len(self.missing_links) + len(self.redacted_links)
        has_alternatives = len(self.alternative_links) > 0
        
        if gap_count == 0:
            self.triggered = False
            return 0.0
        
        # Base score from gap count
        score = min(gap_count * 8, 30)
        
        # Bonus if alternative links exist (suggests intentional obscuration)
        if has_alternatives:
            score += 10
            self.evidence.append(f"Alternative attribution paths exist ({len(self.alternative_links)} found)")
        
        self.triggered = True
        self.confidence = min(gap_count / len(self.expected_links), 1.0) if self.expected_links else 0.5
        
        return min(score, 40.0)


@dataclass
class R2_TimingPreemption(DetectionRule):
    """
    R2: Timing Preemption Detection
    
    Logic: IF official narrative/public statement timestamp < earliest
    forensics/timestamp_of_physical_evidence THEN flag 'narrative_preemption'
    (possible staging or narrative construction)
    """
    
    rule_id: str = "R2"
    rule_name: str = "Timing Preemption"
    description: str = "Detects narrative released before forensic evidence available"
    
    # Timestamps
    official_narrative_timestamp: Optional[datetime] = None
    earliest_forensic_timestamp: Optional[datetime] = None
    physical_evidence_timestamps: List[datetime] = field(default_factory=list)
    
    def evaluate(self) -> float:
        """
        Evaluate timing preemption score (0-20)
        
        Returns contribution to narrative_anomaly_score
        """
        if not self.official_narrative_timestamp or not self.earliest_forensic_timestamp:
            return 0.0
        
        time_delta = self.official_narrative_timestamp - self.earliest_forensic_timestamp
        
        if time_delta.total_seconds() < 0:
            # Narrative came BEFORE forensic evidence
            hours_early = abs(time_delta.total_seconds()) / 3600
            
            self.triggered = True
            self.evidence.append(
                f"Narrative released {hours_early:.1f} hours before forensic evidence available"
            )
            
            # Score based on how early (more suspicious if many hours early)
            if hours_early > 24:
                score = 20.0
                self.confidence = 0.95
            elif hours_early > 12:
                score = 15.0
                self.confidence = 0.85
            elif hours_early > 6:
                score = 10.0
                self.confidence = 0.75
            else:
                score = 5.0
                self.confidence = 0.60
            
            return score
        
        return 0.0


@dataclass
class R3_TradecraftMismatch(DetectionRule):
    """
    R3: Tradecraft Mismatch Detection
    
    Logic: IF claimed lone-actor pattern AND evidence shows multiple
    logistical touchpoints (multiple devices, bookings, synchronized comms)
    THEN increase attribution_to_coordinated_operation
    """
    
    rule_id: str = "R3"
    rule_name: str = "Tradecraft Mismatch"
    description: str = "Detects operational footprint inconsistent with claimed narrative"
    
    # Claimed narrative
    claimed_narrative: NarrativePattern = NarrativePattern.LONE_WOLF
    
    # Actual operational indicators
    device_count: int = 1
    booking_locations: List[str] = field(default_factory=list)
    synchronized_communications: bool = False
    logistical_support_evidence: List[str] = field(default_factory=list)
    professional_tradecraft_indicators: List[str] = field(default_factory=list)
    
    def evaluate(self) -> float:
        """
        Evaluate tradecraft mismatch score (0-20)
        
        Returns contribution to tradecraft_inconsistency_score
        """
        if self.claimed_narrative != NarrativePattern.LONE_WOLF:
            return 0.0  # Only applies to lone-actor claims
        
        mismatch_score = 0.0
        
        # Multiple devices
        if self.device_count > 1:
            mismatch_score += min(self.device_count * 3, 8)
            self.evidence.append(f"Multiple devices ({self.device_count}) used")
        
        # Multiple booking locations
        if len(self.booking_locations) > 2:
            mismatch_score += 5
            self.evidence.append(f"Multiple bookings across {len(self.booking_locations)} locations")
        
        # Synchronized communications
        if self.synchronized_communications:
            mismatch_score += 7
            self.evidence.append("Evidence of synchronized communications")
        
        # Logistical support
        if self.logistical_support_evidence:
            mismatch_score += min(len(self.logistical_support_evidence) * 2, 6)
            self.evidence.append(f"Logistical support indicators: {len(self.logistical_support_evidence)}")
        
        # Professional tradecraft
        if self.professional_tradecraft_indicators:
            mismatch_score += min(len(self.professional_tradecraft_indicators) * 3, 10)
            self.evidence.append(f"Professional tradecraft: {len(self.professional_tradecraft_indicators)} indicators")
        
        if mismatch_score > 0:
            self.triggered = True
            self.confidence = min(mismatch_score / 20, 1.0)
        
        return min(mismatch_score, 20.0)


@dataclass
class R4_BenefitAlignment(DetectionRule):
    """
    R4: Benefit Alignment Detection
    
    Logic: IF actor A (person/organization/state) obtains measurable
    strategic/political/financial benefit within timeframe t AFTER
    assassination AND there are unexplained links THEN increase
    'motivation_prioritization' score
    """
    
    rule_id: str = "R4"
    rule_name: str = "Benefit Alignment"
    description: str = "Detects cui bono (who benefits) patterns"
    
    # Beneficiary analysis
    potential_beneficiaries: List[str] = field(default_factory=list)
    benefits_obtained: List[Dict[str, Any]] = field(default_factory=list)
    timeframe_days: int = 90  # Default window
    
    # Link analysis
    unexplained_links: List[str] = field(default_factory=list)
    financial_connections: List[str] = field(default_factory=list)
    political_connections: List[str] = field(default_factory=list)
    
    def evaluate(self) -> float:
        """
        Evaluate benefit alignment score (0-20)
        
        Returns contribution to benefit_alignment_score
        """
        if not self.benefits_obtained:
            return 0.0
        
        score = 0.0
        
        # Benefits count
        benefit_count = len(self.benefits_obtained)
        score += min(benefit_count * 3, 10)
        
        # Unexplained links
        if self.unexplained_links:
            score += min(len(self.unexplained_links) * 4, 12)
            self.evidence.append(f"Unexplained links to beneficiaries: {len(self.unexplained_links)}")
        
        # Connection types
        if self.financial_connections:
            score += 5
            self.evidence.append(f"Financial connections: {len(self.financial_connections)}")
        
        if self.political_connections:
            score += 5
            self.evidence.append(f"Political connections: {len(self.political_connections)}")
        
        # Timing analysis
        rapid_benefits = [
            b for b in self.benefits_obtained 
            if b.get("days_after_event", 999) < 30
        ]
        if rapid_benefits:
            score += 8
            self.evidence.append(f"Rapid benefits within 30 days: {len(rapid_benefits)}")
        
        if score > 0:
            self.triggered = True
            self.confidence = min(len(self.unexplained_links) / 5, 1.0) if self.unexplained_links else 0.5
        
        return min(score, 20.0)


class DSS_Calculator:
    """
    Deniability Suspicion Score Calculator for Assassination Domain
    
    Aggregates R1-R4 rule outputs into composite DSS (0-100)
    """
    
    def __init__(self):
        self.rules: Dict[str, DetectionRule] = {}
    
    def add_rule(self, rule: DetectionRule):
        """Register detection rule"""
        self.rules[rule.rule_id] = rule
    
    def calculate_dss(self) -> Dict[str, Any]:
        """
        Calculate DSS from registered rules
        
        Returns comprehensive DSS breakdown
        """
        # Evaluate all rules
        r1_score = self.rules.get("R1").evaluate() if "R1" in self.rules else 0.0
        r2_score = self.rules.get("R2").evaluate() if "R2" in self.rules else 0.0
        r3_score = self.rules.get("R3").evaluate() if "R3" in self.rules else 0.0
        r4_score = self.rules.get("R4").evaluate() if "R4" in self.rules else 0.0
        
        # Map to DSS components
        evidence_gap_score = r1_score  # 0-40
        narrative_anomaly_score = r2_score  # 0-20
        tradecraft_inconsistency_score = r3_score  # 0-20
        benefit_alignment_score = r4_score  # 0-20
        
        # Total DSS
        dss_total = (
            evidence_gap_score + 
            narrative_anomaly_score + 
            tradecraft_inconsistency_score + 
            benefit_alignment_score
        )
        
        # Categorize
        if dss_total >= 75:
            category = "highly_suspicious"
        elif dss_total >= 50:
            category = "suspicious"
        elif dss_total >= 25:
            category = "caution"
        else:
            category = "low"
        
        return {
            "dss_total": round(dss_total, 2),
            "category": category,
            "components": {
                "evidence_gap": round(evidence_gap_score, 2),
                "narrative_anomaly": round(narrative_anomaly_score, 2),
                "tradecraft_inconsistency": round(tradecraft_inconsistency_score, 2),
                "benefit_alignment": round(benefit_alignment_score, 2)
            },
            "rules_triggered": [
                rule.to_dict() 
                for rule in self.rules.values() 
                if rule.triggered
            ]
        }


class AssassinationPD:
    """
    Comprehensive Assassination Plausible Deniability Analyzer
    
    Integrates narrative pattern detection with rule-based DSS calculation
    """
    
    def __init__(self):
        self.patterns: Dict[NarrativePattern, Any] = {}
        self.calculator = DSS_Calculator()
    
    def analyze_lone_wolf(self, pattern: LoneWolfPattern) -> float:
        """Analyze lone wolf claim"""
        self.patterns[NarrativePattern.LONE_WOLF] = pattern
        return pattern.calculate_suspicion()
    
    def analyze_rogue_agent(self, pattern: RogueAgentPattern) -> float:
        """Analyze rogue agent claim"""
        self.patterns[NarrativePattern.ROGUE_AGENT] = pattern
        return pattern.calculate_suspicion()
    
    def analyze_accident(self, pattern: AccidentPattern) -> float:
        """Analyze accident claim"""
        self.patterns[NarrativePattern.ACCIDENT] = pattern
        return pattern.calculate_suspicion()
    
    def analyze_false_flag(self, pattern: FalseFlagPattern) -> float:
        """Analyze false flag staging"""
        self.patterns[NarrativePattern.FALSE_FLAG] = pattern
        return pattern.calculate_suspicion()
    
    def calculate_comprehensive_dss(self) -> Dict[str, Any]:
        """Calculate complete DSS with all patterns and rules"""
        dss_result = self.calculator.calculate_dss()
        
        # Add pattern suspicions
        pattern_suspicions = {
            pattern_type.value: pattern.calculate_suspicion()
            for pattern_type, pattern in self.patterns.items()
        }
        
        dss_result["narrative_patterns"] = pattern_suspicions
        dss_result["dominant_pattern"] = max(
            pattern_suspicions.items(), 
            key=lambda x: x[1]
        )[0] if pattern_suspicions else None
        
        return dss_result
