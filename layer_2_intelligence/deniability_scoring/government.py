"""
Government Agency Plausible Deniability Detection
==================================================

Detects plausible deniability in state agency operations, covert actions,
and intelligence operations.

Government PD Archetypes:
- Inter-Agency Fog: Disperse responsibility across multiple agencies
- Compartmentalized Authorization: Verbal-only or classified orders
- Proxy Arm's Length Operation: Militias or contractors as proxies
- Oversight Deflection: Claim Congressional/judicial oversight bypassed critical details
- After-Action Sanitization: Retroactive metadata removal or classification

Detection Rules (R10-R14):
- R10: Classification density (over-classification patterns)
- R11: Budgetary shadow (black budget anomalies)
- R12: Inter-agency discrepancy (conflicting official accounts)
- R13: Proxy overlap (contractor/militia links to agencies)
- R14: Oversight stall (investigations blocked or redacted)

GDSS Components (Government Deniability Suspicion Score):
- secrecy_anomaly_score: 0-25
- budget_opacity_score: 0-20
- interagency_conflict_score: 0-20
- proxy_linkage_score: 0-20
- oversight_obstruction_score: 0-15
Total GDSS: 0-100
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from enum import Enum


class ClassificationLevel(Enum):
    """Security classification levels"""
    UNCLASSIFIED = "unclassified"
    CONFIDENTIAL = "confidential"
    SECRET = "secret"
    TOP_SECRET = "top_secret"
    SCI = "sci"  # Sensitive Compartmented Information


@dataclass
class InterAgencyFog:
    """
    Inter-Agency Fog pattern
    
    Description: Disperse responsibility across multiple agencies with
    conflicting jurisdictions.
    
    Indicators:
    - Multiple agencies with overlapping authority
    - Conflicting official statements
    - Jurisdiction ambiguity
    """
    
    # Agency involvement
    agencies_involved: List[str] = field(default_factory=list)
    jurisdictional_overlap: bool = False
    
    # Statement analysis
    conflicting_statements: List[Dict[str, Any]] = field(default_factory=list)
    statement_discrepancies: List[str] = field(default_factory=list)
    
    # Coordination issues
    coordination_gaps: List[str] = field(default_factory=list)
    inter_agency_disputes: List[str] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """Calculate suspicion for inter-agency fog"""
        suspicion = 0.0
        
        # Multiple agencies (>3 suggests diffusion)
        if len(self.agencies_involved) > 3:
            suspicion += 25
        elif len(self.agencies_involved) > 1:
            suspicion += 15
        
        # Jurisdictional overlap
        if self.jurisdictional_overlap:
            suspicion += 20
        
        # Conflicting statements
        suspicion += min(len(self.conflicting_statements) * 8, 25)
        
        # Coordination gaps
        suspicion += min(len(self.coordination_gaps) * 5, 15)
        
        # Inter-agency disputes (suggests cover-up coordination failure)
        suspicion += min(len(self.inter_agency_disputes) * 7, 20)
        
        return min(100.0, suspicion)


@dataclass
class CompartmentalizedAuthorization:
    """
    Compartmentalized Authorization pattern
    
    Description: Verbal-only orders, missing written authorizations,
    or excessive classification to hide decision chains.
    
    Indicators:
    - Verbal-only directives
    - Missing written authorization
    - Over-classification of routine documents
    """
    
    # Authorization evidence
    verbal_only_orders: bool = False
    missing_written_authorization: bool = False
    backdated_authorizations: List[str] = field(default_factory=list)
    
    # Classification patterns
    over_classification_incidents: List[str] = field(default_factory=list)
    classification_level: Optional[ClassificationLevel] = None
    justification_questionable: bool = False
    
    # Chain of command
    chain_of_command_gaps: List[str] = field(default_factory=list)
    decision_maker_unclear: bool = False
    
    def calculate_suspicion(self) -> float:
        """Calculate suspicion for compartmentalized authorization"""
        suspicion = 0.0
        
        # Verbal-only orders (classic deniability)
        if self.verbal_only_orders:
            suspicion += 30
        
        # Missing written auth
        if self.missing_written_authorization:
            suspicion += 25
        
        # Backdated authorizations
        suspicion += min(len(self.backdated_authorizations) * 10, 25)
        
        # Over-classification
        suspicion += min(len(self.over_classification_incidents) * 6, 20)
        
        # Chain of command gaps
        suspicion += min(len(self.chain_of_command_gaps) * 7, 20)
        
        # Unclear decision maker
        if self.decision_maker_unclear:
            suspicion += 15
        
        return min(100.0, suspicion)


@dataclass
class ProxyArmsLengthOperation:
    """
    Proxy Arm's Length Operation pattern
    
    Description: Use militias, contractors, or foreign proxies to
    execute operations with plausible deniability.
    
    Indicators:
    - Contractor/militia involvement
    - Financial links to agencies
    - Equipment/training traceable to government
    """
    
    # Proxy entities
    proxy_entities: List[str] = field(default_factory=list)
    contractor_involvement: bool = False
    militia_links: List[str] = field(default_factory=list)
    
    # Financial tracking
    financial_links: List[Dict[str, Any]] = field(default_factory=list)
    funding_sources_opaque: bool = False
    
    # Equipment/training
    government_equipment_traces: List[str] = field(default_factory=list)
    training_links: List[str] = field(default_factory=list)
    
    # Coordination evidence
    communication_intercepts: List[str] = field(default_factory=list)
    synchronized_operations: bool = False
    
    def calculate_suspicion(self) -> float:
        """Calculate suspicion for proxy operations"""
        suspicion = 0.0
        
        # Proxy involvement
        if self.contractor_involvement:
            suspicion += 20
        suspicion += min(len(self.militia_links) * 10, 25)
        
        # Financial links
        suspicion += min(len(self.financial_links) * 8, 20)
        if self.funding_sources_opaque:
            suspicion += 15
        
        # Equipment traces (government equipment in proxy hands)
        suspicion += min(len(self.government_equipment_traces) * 7, 20)
        
        # Training links
        suspicion += min(len(self.training_links) * 5, 15)
        
        # Synchronized operations (coordination proof)
        if self.synchronized_operations:
            suspicion += 25
        
        return min(100.0, suspicion)


@dataclass
class OversightDeflection:
    """
    Oversight Deflection pattern
    
    Description: Claim Congressional/judicial oversight, but investigations
    are blocked, redacted, or given limited scope.
    
    Indicators:
    - Investigation blocked or stalled
    - Heavy redactions in oversight reports
    - Limited scope of inquiry
    """
    
    # Investigation status
    investigation_blocked: bool = False
    investigation_stalled: bool = False
    limited_scope: bool = False
    
    # Redaction analysis
    redaction_percentage: float = 0.0
    critical_sections_redacted: List[str] = field(default_factory=list)
    
    # Oversight cooperation
    testimony_refused: bool = False
    document_requests_denied: List[str] = field(default_factory=list)
    executive_privilege_claims: List[str] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """Calculate suspicion for oversight deflection"""
        suspicion = 0.0
        
        # Investigation blocked/stalled
        if self.investigation_blocked:
            suspicion += 30
        elif self.investigation_stalled:
            suspicion += 20
        
        # Limited scope
        if self.limited_scope:
            suspicion += 15
        
        # Heavy redactions (>30% suggests hiding)
        if self.redaction_percentage > 50:
            suspicion += 25
        elif self.redaction_percentage > 30:
            suspicion += 15
        
        # Critical sections redacted
        suspicion += min(len(self.critical_sections_redacted) * 5, 15)
        
        # Testimony refused
        if self.testimony_refused:
            suspicion += 20
        
        # Document denials
        suspicion += min(len(self.document_requests_denied) * 4, 15)
        
        # Executive privilege claims
        suspicion += min(len(self.executive_privilege_claims) * 5, 15)
        
        return min(100.0, suspicion)


@dataclass
class AfterActionSanitization:
    """
    After-Action Sanitization pattern
    
    Description: Retroactive metadata removal, reclassification,
    or record destruction.
    
    Indicators:
    - Metadata removal from documents
    - Retroactive classification increases
    - Record destruction post-inquiry
    """
    
    # Metadata analysis
    metadata_removed: bool = False
    removed_metadata_fields: List[str] = field(default_factory=list)
    
    # Classification changes
    retroactive_classification: bool = False
    classification_level_increased: bool = False
    
    # Record destruction
    records_destroyed: bool = False
    destruction_timing_suspicious: bool = False
    destruction_post_inquiry: bool = False
    
    # Document alterations
    document_versions: List[str] = field(default_factory=list)
    alterations_detected: List[str] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """Calculate suspicion for after-action sanitization"""
        suspicion = 0.0
        
        # Metadata removal
        if self.metadata_removed:
            suspicion += 25
        suspicion += min(len(self.removed_metadata_fields) * 5, 15)
        
        # Retroactive classification
        if self.retroactive_classification:
            suspicion += 20
        if self.classification_level_increased:
            suspicion += 15
        
        # Record destruction
        if self.records_destroyed:
            suspicion += 30
            if self.destruction_post_inquiry:
                suspicion += 20  # Bonus for timing
        
        # Document alterations
        suspicion += min(len(self.alterations_detected) * 8, 20)
        
        return min(100.0, suspicion)


@dataclass
class R10_ClassificationDensity:
    """
    R10: Classification Density Detection
    
    Logic: IF documents classified at unusually high levels relative to
    comparable operations OR classification increased retroactively
    THEN increase 'secrecy_anomaly_score'
    """
    
    rule_id: str = "R10"
    triggered: bool = False
    
    # Classification analysis
    over_classification_count: int = 0
    retroactive_classification_count: int = 0
    justification_weak: bool = False
    
    def evaluate(self) -> float:
        """Evaluate classification density score (0-25)"""
        score = 0.0
        
        if self.over_classification_count > 0:
            score += min(self.over_classification_count * 5, 15)
            self.triggered = True
        
        if self.retroactive_classification_count > 0:
            score += min(self.retroactive_classification_count * 7, 15)
            self.triggered = True
        
        if self.justification_weak:
            score += 10
            self.triggered = True
        
        return min(score, 25.0)


@dataclass
class R11_BudgetaryShadow:
    """
    R11: Budgetary Shadow Detection
    
    Logic: IF black budget line items correlate with operation timing OR
    funding sources opaque THEN increase 'budget_opacity_score'
    """
    
    rule_id: str = "R11"
    triggered: bool = False
    
    # Budget analysis
    black_budget_items: List[str] = field(default_factory=list)
    funding_sources_opaque: bool = False
    temporal_correlation: bool = False
    
    def evaluate(self) -> float:
        """Evaluate budgetary shadow score (0-20)"""
        score = 0.0
        
        if self.black_budget_items:
            score += min(len(self.black_budget_items) * 6, 12)
            self.triggered = True
        
        if self.funding_sources_opaque:
            score += 10
            self.triggered = True
        
        if self.temporal_correlation:
            score += 8
            self.triggered = True
        
        return min(score, 20.0)


@dataclass
class R12_InterAgencyDiscrepancy:
    """
    R12: Inter-Agency Discrepancy Detection
    
    Logic: IF official statements from >2 agencies contradict on key facts
    THEN increase 'interagency_conflict_score'
    """
    
    rule_id: str = "R12"
    triggered: bool = False
    
    # Discrepancy tracking
    conflicting_agencies: List[str] = field(default_factory=list)
    key_fact_discrepancies: List[str] = field(default_factory=list)
    
    def evaluate(self) -> float:
        """Evaluate inter-agency discrepancy score (0-20)"""
        score = 0.0
        
        if len(self.conflicting_agencies) > 2:
            score += 10
            self.triggered = True
        
        score += min(len(self.key_fact_discrepancies) * 5, 15)
        if self.key_fact_discrepancies:
            self.triggered = True
        
        return min(score, 20.0)


@dataclass
class R13_ProxyOverlap:
    """
    R13: Proxy Overlap Detection
    
    Logic: IF contractor/militia personnel have documented agency links
    (training, equipment, funding) THEN increase 'proxy_linkage_score'
    """
    
    rule_id: str = "R13"
    triggered: bool = False
    
    # Proxy analysis
    documented_links: List[Dict[str, Any]] = field(default_factory=list)
    equipment_traces: List[str] = field(default_factory=list)
    training_evidence: List[str] = field(default_factory=list)
    
    def evaluate(self) -> float:
        """Evaluate proxy overlap score (0-20)"""
        score = 0.0
        
        if self.documented_links:
            score += min(len(self.documented_links) * 6, 12)
            self.triggered = True
        
        if self.equipment_traces:
            score += min(len(self.equipment_traces) * 4, 10)
            self.triggered = True
        
        if self.training_evidence:
            score += 8
            self.triggered = True
        
        return min(score, 20.0)


@dataclass
class R14_OversightStall:
    """
    R14: Oversight Stall Detection
    
    Logic: IF Congressional/judicial requests blocked OR >30% of oversight
    report redacted THEN increase 'oversight_obstruction_score'
    """
    
    rule_id: str = "R14"
    triggered: bool = False
    
    # Obstruction tracking
    requests_blocked: int = 0
    redaction_percentage: float = 0.0
    investigation_stalled: bool = False
    
    def evaluate(self) -> float:
        """Evaluate oversight stall score (0-15)"""
        score = 0.0
        
        if self.requests_blocked > 0:
            score += min(self.requests_blocked * 4, 10)
            self.triggered = True
        
        if self.redaction_percentage > 30:
            score += 8
            self.triggered = True
        
        if self.investigation_stalled:
            score += 7
            self.triggered = True
        
        return min(score, 15.0)


class GDSS_Calculator:
    """
    Government Deniability Suspicion Score Calculator
    
    Aggregates R10-R14 rule outputs into composite GDSS (0-100)
    """
    
    def __init__(self):
        self.rules: Dict[str, Any] = {}
    
    def add_rule(self, rule):
        """Register detection rule"""
        self.rules[rule.rule_id] = rule
    
    def calculate_gdss(self) -> Dict[str, Any]:
        """Calculate GDSS from registered rules"""
        # Evaluate all rules
        r10_score = self.rules.get("R10").evaluate() if "R10" in self.rules else 0.0
        r11_score = self.rules.get("R11").evaluate() if "R11" in self.rules else 0.0
        r12_score = self.rules.get("R12").evaluate() if "R12" in self.rules else 0.0
        r13_score = self.rules.get("R13").evaluate() if "R13" in self.rules else 0.0
        r14_score = self.rules.get("R14").evaluate() if "R14" in self.rules else 0.0
        
        # Map to GDSS components
        secrecy_anomaly = r10_score  # 0-25
        budget_opacity = r11_score  # 0-20
        interagency_conflict = r12_score  # 0-20
        proxy_linkage = r13_score  # 0-20
        oversight_obstruction = r14_score  # 0-15
        
        # Total GDSS
        gdss_total = (
            secrecy_anomaly + 
            budget_opacity + 
            interagency_conflict + 
            proxy_linkage + 
            oversight_obstruction
        )
        
        # Categorize
        if gdss_total >= 80:
            category = "critical"
        elif gdss_total >= 60:
            category = "high"
        elif gdss_total >= 30:
            category = "moderate"
        else:
            category = "low"
        
        return {
            "gdss_total": round(gdss_total, 2),
            "category": category,
            "components": {
                "secrecy_anomaly": round(secrecy_anomaly, 2),
                "budget_opacity": round(budget_opacity, 2),
                "interagency_conflict": round(interagency_conflict, 2),
                "proxy_linkage": round(proxy_linkage, 2),
                "oversight_obstruction": round(oversight_obstruction, 2)
            },
            "rules_triggered": [
                rule.rule_id 
                for rule in self.rules.values() 
                if rule.triggered
            ]
        }


class GovernmentPD:
    """
    Comprehensive Government Agency Plausible Deniability Analyzer
    
    Integrates government archetypes with GDSS calculation
    """
    
    def __init__(self):
        self.patterns: Dict[str, Any] = {}
        self.calculator = GDSS_Calculator()
    
    def analyze_interagency_fog(self, pattern: InterAgencyFog) -> float:
        """Analyze inter-agency fog pattern"""
        self.patterns["interagency_fog"] = pattern
        return pattern.calculate_suspicion()
    
    def analyze_compartmentalized_auth(self, pattern: CompartmentalizedAuthorization) -> float:
        """Analyze compartmentalized authorization"""
        self.patterns["compartmentalized_auth"] = pattern
        return pattern.calculate_suspicion()
    
    def analyze_proxy_operation(self, pattern: ProxyArmsLengthOperation) -> float:
        """Analyze proxy operation"""
        self.patterns["proxy_operation"] = pattern
        return pattern.calculate_suspicion()
    
    def analyze_oversight_deflection(self, pattern: OversightDeflection) -> float:
        """Analyze oversight deflection"""
        self.patterns["oversight_deflection"] = pattern
        return pattern.calculate_suspicion()
    
    def analyze_sanitization(self, pattern: AfterActionSanitization) -> float:
        """Analyze after-action sanitization"""
        self.patterns["sanitization"] = pattern
        return pattern.calculate_suspicion()
    
    def calculate_comprehensive_gdss(self) -> Dict[str, Any]:
        """Calculate complete GDSS with all patterns and rules"""
        gdss_result = self.calculator.calculate_gdss()
        
        # Add pattern suspicions
        pattern_suspicions = {
            pattern_name: pattern.calculate_suspicion()
            for pattern_name, pattern in self.patterns.items()
        }
        
        gdss_result["government_patterns"] = pattern_suspicions
        gdss_result["dominant_pattern"] = max(
            pattern_suspicions.items(), 
            key=lambda x: x[1]
        )[0] if pattern_suspicions else None
        
        return gdss_result
