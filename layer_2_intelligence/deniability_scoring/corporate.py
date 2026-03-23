"""
Corporate Plausible Deniability Detection
=========================================

Detects plausible deniability in corporate misconduct, cover-ups, and
unethical operations (pollution, price fixing, political funding, labor violations).

Corporate PD Archetypes:
- Contractor Firewall: Blame outsourced entities while benefiting
- Board-Level Ignorance Shield: Executives claim non-awareness via delegation
- Spin Cycle / ESG Deflection: Use CSR initiatives to drown out scandals
- Third-Party Audit Buffer: Commission limited-scope audits to clear company
- Legal Compartmentalization: Diffuse responsibility through layered LLCs

Detection Rules (R5-R9):
- R5: Shell opacity (offshore ownership, hidden beneficial owners)
- R6: Temporal deflection (ESG campaigns launched post-scandal)
- R7: Audit conflict (auditor conflicts of interest, limited scope)
- R8: Siloed information (executives claim ignorance despite access)
- R9: Benefit alignment corporate (outcome benefits parent/board)

CDSS Components (Corporate Deniability Suspicion Score):
- structural_opacity_score: 0-30
- narrative_deflection_score: 0-20
- audit_conflict_score: 0-20
- knowledge_gap_index: 0-15
- benefit_alignment_score: 0-15
Total CDSS: 0-100
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from uuid import uuid4


@dataclass
class ContractorFirewall:
    """
    Contractor Firewall pattern
    
    Description: Blame outsourced entities for misconduct while
    benefiting from the outcome.
    
    Indicators:
    - Contract termination post-scandal
    - Offshore outsourcing with opaque ownership
    - Synchronized PR distancing
    """
    
    # Contractor relationships
    contractor_entities: List[str] = field(default_factory=list)
    offshore_contractors: List[str] = field(default_factory=list)
    opaque_ownership: bool = False
    
    # Post-scandal behavior
    contract_terminated_post_scandal: bool = False
    termination_timing_days: Optional[int] = None
    pr_distancing_statements: List[str] = field(default_factory=list)
    
    # Benefit analysis
    parent_company_benefits: List[str] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """Calculate suspicion score for contractor firewall"""
        suspicion = 0.0
        
        # Opaque ownership
        if self.opaque_ownership:
            suspicion += 20
        
        # Offshore contractors
        suspicion += min(len(self.offshore_contractors) * 8, 20)
        
        # Post-scandal termination (especially if rapid)
        if self.contract_terminated_post_scandal:
            if self.termination_timing_days and self.termination_timing_days < 7:
                suspicion += 25  # Rapid termination = firewall activation
            else:
                suspicion += 15
        
        # PR distancing
        suspicion += min(len(self.pr_distancing_statements) * 5, 15)
        
        # Parent benefits despite "independent" contractor
        if self.parent_company_benefits:
            suspicion += 20
        
        return min(100.0, suspicion)


@dataclass
class BoardIgnoranceShield:
    """
    Board-Level Ignorance Shield pattern
    
    Description: Executives claim non-awareness due to delegated responsibility.
    
    Indicators:
    - No digital record of directives
    - Verbal-only orders
    - Selective redaction of internal reports
    """
    
    # Communication patterns
    verbal_only_directives: bool = False
    missing_digital_records: bool = False
    redacted_internal_reports: List[str] = field(default_factory=list)
    
    # Delegation claims
    delegation_claimed: bool = False
    subordinate_blamed: Optional[str] = None
    
    # Access evidence
    executive_access_to_systems: bool = True
    meeting_attendance_records: List[str] = field(default_factory=list)
    board_minutes_gaps: List[str] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """Calculate suspicion for board ignorance claim"""
        suspicion = 0.0
        
        # Verbal-only directives (classic deniability)
        if self.verbal_only_directives:
            suspicion += 30
        
        # Missing digital records despite modern systems
        if self.missing_digital_records:
            suspicion += 25
        
        # Selective redactions
        suspicion += min(len(self.redacted_internal_reports) * 8, 20)
        
        # Board minutes gaps
        suspicion += min(len(self.board_minutes_gaps) * 5, 15)
        
        # Executive had access but claims ignorance
        if self.executive_access_to_systems and self.delegation_claimed:
            suspicion += 20
        
        return min(100.0, suspicion)


@dataclass
class ESG_Deflection:
    """
    Spin Cycle / ESG Deflection pattern
    
    Description: Use environmental/social initiatives to drown out
    concurrent scandals.
    
    Indicators:
    - Surge in ESG press releases post-allegation
    - Funding spikes to CSR branches
    - Temporal correlation with negative news coverage
    """
    
    # ESG activity timeline
    scandal_date: Optional[datetime] = None
    esg_press_releases: List[Dict[str, Any]] = field(default_factory=list)
    csr_funding_increases: List[Dict[str, Any]] = field(default_factory=list)
    
    # Timing analysis
    releases_within_10_days: int = 0
    funding_spike_percentage: float = 0.0
    
    def calculate_suspicion(self) -> float:
        """Calculate suspicion for ESG deflection"""
        suspicion = 0.0
        
        # Temporal correlation (releases within 10 days of scandal)
        if self.releases_within_10_days > 3:
            suspicion += 30
        elif self.releases_within_10_days > 1:
            suspicion += 15
        
        # Funding spikes
        if self.funding_spike_percentage > 50:
            suspicion += 25
        elif self.funding_spike_percentage > 20:
            suspicion += 15
        
        # Volume of ESG materials
        total_releases = len(self.esg_press_releases)
        if total_releases > 5:
            suspicion += 20
        elif total_releases > 2:
            suspicion += 10
        
        return min(100.0, suspicion)


@dataclass
class ThirdPartyAuditBuffer:
    """
    Third-Party Audit Buffer pattern
    
    Description: Commission audits designed to clear the company via limited scope.
    
    Indicators:
    - Auditor conflict of interest
    - Narrowly defined audit scope
    - Audit timing before data release
    """
    
    # Auditor analysis
    auditor_name: str = ""
    auditor_revenue_from_client_percent: float = 0.0
    auditor_conflict_of_interest: bool = False
    
    # Scope analysis
    audit_scope: List[str] = field(default_factory=list)
    scope_omits_red_flags: bool = False
    scope_narrowly_defined: bool = False
    
    # Timing
    audit_commissioned_before_leak: bool = False
    audit_release_timing_suspicious: bool = False
    
    def calculate_suspicion(self) -> float:
        """Calculate suspicion for audit buffer"""
        suspicion = 0.0
        
        # Auditor conflict (>10% revenue from client)
        if self.auditor_revenue_from_client_percent > 10:
            suspicion += 30
        elif self.auditor_conflict_of_interest:
            suspicion += 25
        
        # Narrow scope
        if self.scope_narrowly_defined:
            suspicion += 20
        if self.scope_omits_red_flags:
            suspicion += 25
        
        # Timing manipulation
        if self.audit_commissioned_before_leak:
            suspicion += 15
        if self.audit_release_timing_suspicious:
            suspicion += 10
        
        return min(100.0, suspicion)


@dataclass
class LegalCompartmentalization:
    """
    Legal Compartmentalization pattern
    
    Description: Diffuse responsibility through layered LLCs or
    inter-company contracts.
    
    Indicators:
    - Multi-jurisdictional filings
    - Similar directors across subsidiaries
    - Ownership trail ending offshore
    """
    
    # Structure analysis
    subsidiary_layers: int = 0
    jurisdictions: List[str] = field(default_factory=list)
    offshore_entities: List[str] = field(default_factory=list)
    
    # Ownership analysis
    ownership_trail_terminates_offshore: bool = False
    ultimate_beneficial_owner_hidden: bool = False
    cross_director_overlap: List[str] = field(default_factory=list)
    
    # Liability shields
    liability_transfer_clauses: List[str] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """Calculate suspicion for legal compartmentalization"""
        suspicion = 0.0
        
        # Layers of subsidiaries (>2 opaque layers)
        if self.subsidiary_layers > 2:
            suspicion += 25
        
        # Multi-jurisdictional complexity
        suspicion += min(len(self.jurisdictions) * 5, 20)
        
        # Offshore termination
        if self.ownership_trail_terminates_offshore:
            suspicion += 30
        if self.ultimate_beneficial_owner_hidden:
            suspicion += 25
        
        # Cross-director patterns (same people across "independent" entities)
        suspicion += min(len(self.cross_director_overlap) * 5, 15)
        
        return min(100.0, suspicion)


@dataclass
class R5_ShellOpacity:
    """
    R5: Shell Opacity Detection
    
    Logic: IF ownership trail terminates offshore OR ultimate beneficial
    owner hidden behind >2 opaque layers THEN increase 'structural_deniability_score'
    """
    
    rule_id: str = "R5"
    triggered: bool = False
    
    # Ownership analysis
    opaque_layers: int = 0
    offshore_termination: bool = False
    beneficial_owner_hidden: bool = False
    
    def evaluate(self) -> float:
        """Evaluate shell opacity score (0-30)"""
        score = 0.0
        
        if self.opaque_layers > 2:
            score += min(self.opaque_layers * 8, 20)
            self.triggered = True
        
        if self.offshore_termination:
            score += 15
            self.triggered = True
        
        if self.beneficial_owner_hidden:
            score += 15
            self.triggered = True
        
        return min(score, 30.0)


@dataclass
class R6_TemporalDeflection:
    """
    R6: Temporal Deflection Detection
    
    Logic: IF ESG/PR campaign launched within 10 days of scandal disclosure
    THEN add to 'narrative_deflection_score'
    """
    
    rule_id: str = "R6"
    triggered: bool = False
    
    # Timeline
    scandal_date: Optional[datetime] = None
    campaign_dates: List[datetime] = field(default_factory=list)
    
    def evaluate(self) -> float:
        """Evaluate temporal deflection score (0-20)"""
        if not self.scandal_date or not self.campaign_dates:
            return 0.0
        
        # Count campaigns within 10 days
        within_window = [
            d for d in self.campaign_dates
            if abs((d - self.scandal_date).days) <= 10
        ]
        
        if within_window:
            self.triggered = True
            return min(len(within_window) * 7, 20.0)
        
        return 0.0


@dataclass
class R7_AuditConflict:
    """
    R7: Audit Conflict Detection
    
    Logic: IF audit firm receives >10% revenue from target company OR
    scope omits known red-flag domains THEN raise 'audit_conflict_flag'
    """
    
    rule_id: str = "R7"
    triggered: bool = False
    
    # Auditor analysis
    auditor_revenue_percent: float = 0.0
    scope_omissions: List[str] = field(default_factory=list)
    
    def evaluate(self) -> float:
        """Evaluate audit conflict score (0-20)"""
        score = 0.0
        
        if self.auditor_revenue_percent > 10:
            score += 15
            self.triggered = True
        
        if self.scope_omissions:
            score += min(len(self.scope_omissions) * 5, 10)
            self.triggered = True
        
        return min(score, 20.0)


@dataclass
class R8_SiloedInformation:
    """
    R8: Siloed Information Detection
    
    Logic: IF critical info confined to limited-access channels AND
    executives claim ignorance THEN increase 'knowledge_gap_index'
    """
    
    rule_id: str = "R8"
    triggered: bool = False
    
    # Access analysis
    limited_access_channels: List[str] = field(default_factory=list)
    executive_ignorance_claims: bool = False
    executive_access_evidence: bool = True
    
    def evaluate(self) -> float:
        """Evaluate siloed information score (0-15)"""
        score = 0.0
        
        if self.limited_access_channels and self.executive_ignorance_claims:
            score += 10
            self.triggered = True
            
            # Bonus if executive had access
            if self.executive_access_evidence:
                score += 5
        
        return min(score, 15.0)


@dataclass
class R9_BenefitAlignmentCorporate:
    """
    R9: Benefit Alignment (Corporate)
    
    Logic: IF outcome benefits parent or board members via stock, tax savings,
    or market share within timeframe T THEN increase 'benefit_alignment_score'
    """
    
    rule_id: str = "R9"
    triggered: bool = False
    
    # Benefit tracking
    stock_benefits: List[Dict[str, Any]] = field(default_factory=list)
    tax_savings: float = 0.0
    market_share_gains: float = 0.0
    
    def evaluate(self) -> float:
        """Evaluate corporate benefit alignment (0-15)"""
        score = 0.0
        
        if self.stock_benefits:
            score += min(len(self.stock_benefits) * 5, 8)
            self.triggered = True
        
        if self.tax_savings > 0:
            score += 5
            self.triggered = True
        
        if self.market_share_gains > 0:
            score += 5
            self.triggered = True
        
        return min(score, 15.0)


class CDSS_Calculator:
    """
    Corporate Deniability Suspicion Score Calculator
    
    Aggregates R5-R9 rule outputs into composite CDSS (0-100)
    """
    
    def __init__(self):
        self.rules: Dict[str, Any] = {}
    
    def add_rule(self, rule):
        """Register detection rule"""
        self.rules[rule.rule_id] = rule
    
    def calculate_cdss(self) -> Dict[str, Any]:
        """Calculate CDSS from registered rules"""
        # Evaluate all rules
        r5_score = self.rules.get("R5").evaluate() if "R5" in self.rules else 0.0
        r6_score = self.rules.get("R6").evaluate() if "R6" in self.rules else 0.0
        r7_score = self.rules.get("R7").evaluate() if "R7" in self.rules else 0.0
        r8_score = self.rules.get("R8").evaluate() if "R8" in self.rules else 0.0
        r9_score = self.rules.get("R9").evaluate() if "R9" in self.rules else 0.0
        
        # Map to CDSS components
        structural_opacity = r5_score  # 0-30
        narrative_deflection = r6_score  # 0-20
        audit_conflict = r7_score  # 0-20
        knowledge_gap = r8_score  # 0-15
        benefit_alignment = r9_score  # 0-15
        
        # Total CDSS
        cdss_total = (
            structural_opacity + 
            narrative_deflection + 
            audit_conflict + 
            knowledge_gap + 
            benefit_alignment
        )
        
        # Categorize
        if cdss_total >= 80:
            category = "critical"
        elif cdss_total >= 60:
            category = "high"
        elif cdss_total >= 30:
            category = "moderate"
        else:
            category = "low"
        
        return {
            "cdss_total": round(cdss_total, 2),
            "category": category,
            "components": {
                "structural_opacity": round(structural_opacity, 2),
                "narrative_deflection": round(narrative_deflection, 2),
                "audit_conflict": round(audit_conflict, 2),
                "knowledge_gap": round(knowledge_gap, 2),
                "benefit_alignment": round(benefit_alignment, 2)
            },
            "rules_triggered": [
                rule.rule_id 
                for rule in self.rules.values() 
                if rule.triggered
            ]
        }


class CorporatePD:
    """
    Comprehensive Corporate Plausible Deniability Analyzer
    
    Integrates corporate archetypes with CDSS calculation
    """
    
    def __init__(self):
        self.patterns: Dict[str, Any] = {}
        self.calculator = CDSS_Calculator()
    
    def analyze_contractor_firewall(self, pattern: ContractorFirewall) -> float:
        """Analyze contractor firewall pattern"""
        self.patterns["contractor_firewall"] = pattern
        return pattern.calculate_suspicion()
    
    def analyze_board_ignorance(self, pattern: BoardIgnoranceShield) -> float:
        """Analyze board ignorance shield"""
        self.patterns["board_ignorance"] = pattern
        return pattern.calculate_suspicion()
    
    def analyze_esg_deflection(self, pattern: ESG_Deflection) -> float:
        """Analyze ESG deflection"""
        self.patterns["esg_deflection"] = pattern
        return pattern.calculate_suspicion()
    
    def analyze_audit_buffer(self, pattern: ThirdPartyAuditBuffer) -> float:
        """Analyze audit buffer"""
        self.patterns["audit_buffer"] = pattern
        return pattern.calculate_suspicion()
    
    def analyze_legal_compartmentalization(self, pattern: LegalCompartmentalization) -> float:
        """Analyze legal compartmentalization"""
        self.patterns["legal_compartmentalization"] = pattern
        return pattern.calculate_suspicion()
    
    def calculate_comprehensive_cdss(self) -> Dict[str, Any]:
        """Calculate complete CDSS with all patterns and rules"""
        cdss_result = self.calculator.calculate_cdss()
        
        # Add pattern suspicions
        pattern_suspicions = {
            pattern_name: pattern.calculate_suspicion()
            for pattern_name, pattern in self.patterns.items()
        }
        
        cdss_result["corporate_patterns"] = pattern_suspicions
        cdss_result["dominant_pattern"] = max(
            pattern_suspicions.items(), 
            key=lambda x: x[1]
        )[0] if pattern_suspicions else None
        
        return cdss_result
