"""
MODULE 145: BLACK OPERATIONS DOMAIN
Plausible Deniability Detection for Covert/Clandestine Operations

This module detects plausible deniability patterns in black operations - covert activities
conducted by government agencies or military units with official denial mechanisms. Includes
off-book units, unacknowledged programs, shadow command chains, and deniable funding.

Detection Rules R30-R34:
- R30: Organizational Phantom (0-25) - Undocumented units operating without formal existence
- R31: Authorization Vacuum (0-20) - Operations lacking documented approval chains
- R32: Funding Obscurity (0-20) - Black budgets, slush funds, repurposed allocations
- R33: Personnel Compartmentation (0-20) - Operators with sanitized records, detached duty
- R34: Outcome Disavowal (0-15) - Rapid official denial despite operational evidence

BODS (Black Operations Deniability Score): 0-100 aggregate suspicion
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set
from datetime import datetime, timedelta
from enum import Enum
import hashlib
import json


class OperationalStatus(Enum):
    """Operational unit classification"""
    ACKNOWLEDGED = "acknowledged"  # Publicly known unit
    CLASSIFIED = "classified"  # Classified but documented
    UNACKNOWLEDGED = "unacknowledged"  # No official documentation
    PHANTOM = "phantom"  # Active denial of existence


class AuthorizationLevel(Enum):
    """Command authorization documentation levels"""
    WRITTEN_SIGNED = "written_signed"  # Full paper trail
    CLASSIFIED_WRITTEN = "classified_written"  # Classified but documented
    VERBAL_ONLY = "verbal_only"  # No written orders
    PLAUSIBLY_DENIABLE = "plausibly_deniable"  # Designed for denial
    NONE = "none"  # No authorization trail


class FundingMechanism(Enum):
    """Funding source classification"""
    CONGRESSIONAL_APPROPRIATION = "congressional"  # Normal budget
    CLASSIFIED_PROGRAM = "classified_program"  # Black budget line item
    REPURPOSED_FUNDS = "repurposed"  # Diverted from other programs
    SLUSH_FUND = "slush_fund"  # Unaccounted reserve
    EXTERNAL_SOURCE = "external"  # Non-government funding


# ============================================================================
# ARCHETYPE 1: ORGANIZATIONAL PHANTOM
# ============================================================================

@dataclass
class OrganizationalPhantom:
    """
    Detection of units/programs that operate without official acknowledgment.
    
    Suspicion Triggers:
    - Unit operates but no org chart listing (30 points)
    - Personnel deny unit existence despite evidence (25 points)
    - Budget allocations to non-existent entities (20 points)
    - Facilities with no official designation (15 points)
    - Equipment traced to unacknowledged programs (12 points each, max 30)
    """
    unit_name: str
    operational_status: OperationalStatus
    org_chart_listing: bool = False
    personnel_acknowledge: bool = False
    budget_line_item_exists: bool = False
    facility_official_designation: bool = False
    equipment_traceable: List[str] = field(default_factory=list)  # List of equipment with phantom sourcing
    witness_accounts: int = 0  # Number of witnesses reporting unit activity
    document_references: int = 0  # Leaked documents mentioning unit
    
    def calculate_suspicion(self) -> float:
        """
        Calculate organizational phantom suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious phantom unit
        """
        score = 0.0
        
        # Phantom status + operational evidence
        if self.operational_status == OperationalStatus.PHANTOM:
            if self.witness_accounts > 3 or self.document_references > 2:
                score += 30  # Active unit with denial
        elif self.operational_status == OperationalStatus.UNACKNOWLEDGED:
            score += 20  # Unacknowledged but not actively denied
        
        # Organizational absence
        if not self.org_chart_listing and self.witness_accounts > 5:
            score += 25  # Operating but not in org structure
        
        # Personnel denial
        if not self.personnel_acknowledge and self.witness_accounts > 3:
            score += 25  # Staff deny despite evidence
        
        # Budget phantom
        if not self.budget_line_item_exists and self.document_references > 1:
            score += 20  # Spending without appropriation
        
        # Facility phantom
        if not self.facility_official_designation and self.witness_accounts > 2:
            score += 15  # Operating from undeclared location
        
        # Equipment tracing
        phantom_equipment_score = min(len(self.equipment_traceable) * 12, 30)
        score += phantom_equipment_score
        
        return min(score, 100.0)


# ============================================================================
# ARCHETYPE 2: AUTHORIZATION VACUUM
# ============================================================================

@dataclass
class AuthorizationVacuum:
    """
    Detection of operations lacking documented approval chains.
    
    Suspicion Triggers:
    - No written authorization for high-risk operation (30 points)
    - Verbal-only orders for lethal force (25 points)
    - Commander denies issuing orders (25 points)
    - Authorization backdated post-operation (20 points)
    - Approval authority unclear/disputed (15 points)
    """
    operation_name: str
    authorization_level: AuthorizationLevel
    operation_risk_level: str = "low"  # low, medium, high, extreme
    lethal_force_authorized: bool = False
    written_documentation_exists: bool = False
    commander_acknowledges_order: bool = True
    authorization_date: Optional[datetime] = None
    operation_date: Optional[datetime] = None
    approval_authority_clear: bool = True
    disputed_chain_of_command: bool = False
    
    def calculate_suspicion(self) -> float:
        """
        Calculate authorization vacuum suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious authorization gap
        """
        score = 0.0
        
        # High-risk operations without written orders
        if self.operation_risk_level in ["high", "extreme"]:
            if self.authorization_level in [AuthorizationLevel.VERBAL_ONLY, 
                                           AuthorizationLevel.PLAUSIBLY_DENIABLE,
                                           AuthorizationLevel.NONE]:
                score += 30
        
        # Lethal force without written authorization
        if self.lethal_force_authorized and not self.written_documentation_exists:
            score += 25
        
        # Commander denial
        if not self.commander_acknowledges_order:
            score += 25
        
        # Backdated authorization
        if (self.authorization_date and self.operation_date and 
            self.authorization_date > self.operation_date):
            days_after = (self.authorization_date - self.operation_date).days
            if days_after > 0:
                score += min(20 + (days_after * 2), 30)  # +2 per day, max 30
        
        # Unclear authority
        if not self.approval_authority_clear or self.disputed_chain_of_command:
            score += 15
        
        return min(score, 100.0)


# ============================================================================
# ARCHETYPE 3: FUNDING OBSCURITY
# ============================================================================

@dataclass
class FundingObscurity:
    """
    Detection of operations funded through untraceable mechanisms.
    
    Suspicion Triggers:
    - Spending from black budget with no audit trail (30 points)
    - Funds repurposed from unrelated programs (20 points)
    - External/foreign funding for domestic agency (25 points)
    - Discrepancy between reported and actual spending >$5M (8 points per $5M, max 25)
    - Slush fund usage without oversight (20 points)
    """
    operation_name: str
    total_spending: float  # USD
    funding_mechanisms: List[FundingMechanism] = field(default_factory=list)
    audit_trail_exists: bool = False
    congressional_notification: bool = False
    spending_discrepancy: float = 0.0  # USD difference reported vs actual
    external_funding_sources: List[str] = field(default_factory=list)
    oversight_committee_informed: bool = False
    budget_category: str = "classified"  # open, classified, black, none
    
    def calculate_suspicion(self) -> float:
        """
        Calculate funding obscurity suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious funding
        """
        score = 0.0
        
        # Black budget without audit
        if self.budget_category == "black" and not self.audit_trail_exists:
            score += 30
        elif self.budget_category == "none":
            score += 25  # No budget category at all
        
        # Repurposed funds
        if FundingMechanism.REPURPOSED_FUNDS in self.funding_mechanisms:
            score += 20
        
        # External funding for government operation
        if (FundingMechanism.EXTERNAL_SOURCE in self.funding_mechanisms and 
            len(self.external_funding_sources) > 0):
            score += 25
        
        # Spending discrepancy
        if self.spending_discrepancy > 0:
            discrepancy_score = min((self.spending_discrepancy / 5_000_000) * 8, 25)
            score += discrepancy_score
        
        # Slush fund
        if FundingMechanism.SLUSH_FUND in self.funding_mechanisms:
            if not self.oversight_committee_informed:
                score += 20
        
        # No congressional notification for large spending
        if self.total_spending > 10_000_000 and not self.congressional_notification:
            score += 15
        
        return min(score, 100.0)


# ============================================================================
# ARCHETYPE 4: PERSONNEL COMPARTMENTATION
# ============================================================================

@dataclass
class PersonnelCompartmentation:
    """
    Detection of operators with sanitized records and deniable assignments.
    
    Suspicion Triggers:
    - Personnel records sanitized/redacted (25 points)
    - "Detached duty" assignment with no documented unit (20 points)
    - Multiple operators from same phantom unit (8 points each, max 30)
    - Cover identities for domestic operations (25 points)
    - Personnel disavow unit affiliation despite evidence (15 points)
    """
    operation_name: str
    personnel_count: int
    records_sanitized: int = 0  # Count of sanitized personnel files
    detached_duty_assignments: int = 0  # Personnel on "detached duty"
    personnel_from_phantom_units: int = 0
    cover_identities_used: bool = False
    domestic_operation: bool = True
    personnel_disavow_affiliation: int = 0
    assignment_documentation_gap: int = 0  # Months of undocumented time
    
    def calculate_suspicion(self) -> float:
        """
        Calculate personnel compartmentation suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious personnel handling
        """
        score = 0.0
        
        # Sanitized records
        if self.records_sanitized > 0:
            sanitization_rate = self.records_sanitized / max(self.personnel_count, 1)
            if sanitization_rate > 0.5:  # >50% of personnel
                score += 25
            elif sanitization_rate > 0.25:
                score += 15
        
        # Detached duty without destination
        if self.detached_duty_assignments > 0:
            detached_rate = self.detached_duty_assignments / max(self.personnel_count, 1)
            if detached_rate > 0.3:
                score += 20
        
        # Phantom unit personnel
        phantom_score = min(self.personnel_from_phantom_units * 8, 30)
        score += phantom_score
        
        # Cover identities on domestic soil
        if self.cover_identities_used and self.domestic_operation:
            score += 25
        
        # Personnel disavowal
        if self.personnel_disavow_affiliation > 0:
            disavowal_rate = self.personnel_disavow_affiliation / max(self.personnel_count, 1)
            if disavowal_rate > 0.5:
                score += 15
        
        # Assignment gaps
        if self.assignment_documentation_gap > 6:  # >6 months undocumented
            score += min(self.assignment_documentation_gap * 2, 20)
        
        return min(score, 100.0)


# ============================================================================
# ARCHETYPE 5: OUTCOME DISAVOWAL
# ============================================================================

@dataclass
class OutcomeDisavowal:
    """
    Detection of rapid official denial despite operational evidence.
    
    Suspicion Triggers:
    - Official denial within 24 hours (20 points)
    - Denial contradicts physical evidence (25 points)
    - Multiple agencies issue conflicting statements (20 points)
    - Whistleblower retaliation post-disclosure (15 points)
    - Document classification surge post-operation (12 points)
    """
    operation_name: str
    official_denial_issued: bool = False
    denial_timestamp: Optional[datetime] = None
    operation_disclosure_timestamp: Optional[datetime] = None
    denial_contradicts_evidence: bool = False
    physical_evidence_types: List[str] = field(default_factory=list)  # Photos, documents, etc.
    agency_statements: List[Dict] = field(default_factory=list)  # [{"agency": "CIA", "statement": "..."}]
    whistleblowers: int = 0
    whistleblower_retaliation: int = 0
    document_classifications_post_op: int = 0  # Documents newly classified
    media_suppression_attempts: int = 0
    
    def calculate_suspicion(self) -> float:
        """
        Calculate outcome disavowal suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious disavowal pattern
        """
        score = 0.0
        
        # Rapid denial
        if (self.official_denial_issued and self.denial_timestamp and 
            self.operation_disclosure_timestamp):
            hours_to_denial = (self.denial_timestamp - 
                             self.operation_disclosure_timestamp).total_seconds() / 3600
            if hours_to_denial < 24:
                score += 20
            elif hours_to_denial < 72:
                score += 10
        
        # Denial vs evidence
        if self.denial_contradicts_evidence and len(self.physical_evidence_types) > 2:
            score += 25
        
        # Conflicting agency statements
        if len(self.agency_statements) > 1:
            # Check for contradictions (simplified - in production, use NLP)
            if len(set(stmt.get("stance", "") for stmt in self.agency_statements)) > 1:
                score += 20
        
        # Whistleblower retaliation
        if self.whistleblower_retaliation > 0:
            retaliation_rate = self.whistleblower_retaliation / max(self.whistleblowers, 1)
            if retaliation_rate > 0.5:
                score += 15
        
        # Classification surge
        if self.document_classifications_post_op > 10:
            score += 12
        
        # Media suppression
        if self.media_suppression_attempts > 2:
            score += 10
        
        return min(score, 100.0)


# ============================================================================
# DETECTION RULES R30-R34
# ============================================================================

@dataclass
class R30_OrganizationalPhantom:
    """
    Rule R30: Organizational Phantom Detection
    
    Triggers when unit operates without official existence.
    Score: 0-25
    """
    unit_acknowledged: bool
    operational_evidence_count: int  # Witness accounts, leaked docs
    budget_allocation_exists: bool
    
    def calculate(self) -> float:
        score = 0.0
        
        if not self.unit_acknowledged and self.operational_evidence_count > 3:
            score += 25
        elif not self.unit_acknowledged and self.operational_evidence_count > 1:
            score += 15
        
        if not self.budget_allocation_exists and self.operational_evidence_count > 2:
            score += 10
        
        return min(score, 25.0)


@dataclass
class R31_AuthorizationVacuum:
    """
    Rule R31: Authorization Vacuum Detection
    
    Triggers when high-risk operations lack written authorization.
    Score: 0-20
    """
    operation_risk_level: str  # low, medium, high, extreme
    written_authorization_exists: bool
    commander_acknowledges: bool
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.operation_risk_level in ["high", "extreme"]:
            if not self.written_authorization_exists:
                score += 20
            if not self.commander_acknowledges:
                score += 15
        
        return min(score, 20.0)


@dataclass
class R32_FundingObscurity:
    """
    Rule R32: Funding Obscurity Detection
    
    Triggers when operations funded through untraceable mechanisms.
    Score: 0-20
    """
    black_budget_usage: bool
    audit_trail_exists: bool
    spending_discrepancy: float  # USD
    external_funding: bool
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.black_budget_usage and not self.audit_trail_exists:
            score += 20
        
        if self.spending_discrepancy > 5_000_000:
            score += 15
        
        if self.external_funding:
            score += 12
        
        return min(score, 20.0)


@dataclass
class R33_PersonnelCompartmentation:
    """
    Rule R33: Personnel Compartmentation Detection
    
    Triggers when operators have sanitized records or deniable assignments.
    Score: 0-20
    """
    personnel_count: int
    sanitized_records_count: int
    cover_identities_used: bool
    domestic_operation: bool
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.personnel_count > 0:
            sanitization_rate = self.sanitized_records_count / self.personnel_count
            if sanitization_rate > 0.5:
                score += 20
            elif sanitization_rate > 0.25:
                score += 10
        
        if self.cover_identities_used and self.domestic_operation:
            score += 15
        
        return min(score, 20.0)


@dataclass
class R34_OutcomeDisavowal:
    """
    Rule R34: Outcome Disavowal Detection
    
    Triggers when rapid official denial contradicts evidence.
    Score: 0-15
    """
    official_denial_issued: bool
    hours_to_denial: float
    contradicts_physical_evidence: bool
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.official_denial_issued:
            if self.hours_to_denial < 24:
                score += 15
            elif self.hours_to_denial < 72:
                score += 8
        
        if self.contradicts_physical_evidence:
            score += 12
        
        return min(score, 15.0)


# ============================================================================
# BODS CALCULATOR (Black Operations Deniability Score)
# ============================================================================

@dataclass
class BODS_Calculator:
    """
    Black Operations Deniability Score Calculator
    
    Aggregates detection rules R30-R34 into composite 0-100 score:
    - R30: Organizational Phantom (0-25)
    - R31: Authorization Vacuum (0-20)
    - R32: Funding Obscurity (0-20)
    - R33: Personnel Compartmentation (0-20)
    - R34: Outcome Disavowal (0-15)
    
    BODS = R30 + R31 + R32 + R33 + R34 (max 100)
    """
    rules: List = field(default_factory=list)
    
    def add_rule(self, rule) -> None:
        """Add detection rule to calculator"""
        self.rules.append(rule)
    
    def calculate_bods(self) -> Dict:
        """
        Calculate comprehensive BODS.
        
        Returns:
            Dict with component scores and total BODS
        """
        components = {
            "organizational_phantom": 0.0,  # R30
            "authorization_vacuum": 0.0,    # R31
            "funding_obscurity": 0.0,       # R32
            "personnel_compartmentation": 0.0,  # R33
            "outcome_disavowal": 0.0        # R34
        }
        
        for rule in self.rules:
            score = rule.calculate()
            
            if isinstance(rule, R30_OrganizationalPhantom):
                components["organizational_phantom"] = score
            elif isinstance(rule, R31_AuthorizationVacuum):
                components["authorization_vacuum"] = score
            elif isinstance(rule, R32_FundingObscurity):
                components["funding_obscurity"] = score
            elif isinstance(rule, R33_PersonnelCompartmentation):
                components["personnel_compartmentation"] = score
            elif isinstance(rule, R34_OutcomeDisavowal):
                components["outcome_disavowal"] = score
        
        total_bods = sum(components.values())
        
        return {
            "components": components,
            "bods": min(total_bods, 100.0),
            "category": self._categorize_bods(total_bods)
        }
    
    def _categorize_bods(self, score: float) -> str:
        """Categorize BODS into risk levels"""
        if score >= 75:
            return "critical"  # Highly suspicious black operation
        elif score >= 55:
            return "high"
        elif score >= 35:
            return "medium"
        elif score >= 15:
            return "low"
        else:
            return "minimal"


# ============================================================================
# MAIN ANALYZER
# ============================================================================

class BlackOperationsPD:
    """
    Main analyzer for black operations plausible deniability detection.
    
    Integrates all 5 archetypes and detection rules R30-R34 to produce
    comprehensive BODS (Black Operations Deniability Score).
    """
    
    def __init__(self):
        self.calculator = BODS_Calculator()
        self.analysis_timestamp = datetime.now()
        self.archetypes_analyzed: List[str] = []
    
    def analyze_organizational_phantom(self, phantom: OrganizationalPhantom) -> float:
        """Analyze organizational phantom archetype"""
        self.archetypes_analyzed.append("organizational_phantom")
        return phantom.calculate_suspicion()
    
    def analyze_authorization_vacuum(self, vacuum: AuthorizationVacuum) -> float:
        """Analyze authorization vacuum archetype"""
        self.archetypes_analyzed.append("authorization_vacuum")
        return vacuum.calculate_suspicion()
    
    def analyze_funding_obscurity(self, funding: FundingObscurity) -> float:
        """Analyze funding obscurity archetype"""
        self.archetypes_analyzed.append("funding_obscurity")
        return funding.calculate_suspicion()
    
    def analyze_personnel_compartmentation(self, personnel: PersonnelCompartmentation) -> float:
        """Analyze personnel compartmentation archetype"""
        self.archetypes_analyzed.append("personnel_compartmentation")
        return personnel.calculate_suspicion()
    
    def analyze_outcome_disavowal(self, disavowal: OutcomeDisavowal) -> float:
        """Analyze outcome disavowal archetype"""
        self.archetypes_analyzed.append("outcome_disavowal")
        return disavowal.calculate_suspicion()
    
    def calculate_comprehensive_bods(self) -> Dict:
        """
        Calculate comprehensive BODS from all detection rules.
        
        Returns:
            Dict with BODS score, components, category, metadata
        """
        result = self.calculator.calculate_bods()
        
        result["metadata"] = {
            "analysis_timestamp": self.analysis_timestamp.isoformat(),
            "archetypes_analyzed": self.archetypes_analyzed,
            "rules_applied": len(self.calculator.rules),
            "provenance_hash": self._generate_provenance_hash(result)
        }
        
        return result
    
    def _generate_provenance_hash(self, result: Dict) -> str:
        """Generate SHA-512 hash for audit trail"""
        provenance_data = {
            "timestamp": self.analysis_timestamp.isoformat(),
            "bods": result["bods"],
            "components": result["components"],
            "archetypes": self.archetypes_analyzed
        }
        
        provenance_string = json.dumps(provenance_data, sort_keys=True)
        return hashlib.sha512(provenance_string.encode()).hexdigest()


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

if __name__ == "__main__":
    # Example: Analyze suspected black operation
    
    analyzer = BlackOperationsPD()
    
    # Archetype 1: Organizational Phantom
    phantom = OrganizationalPhantom(
        unit_name="Task Force Omega",
        operational_status=OperationalStatus.PHANTOM,
        org_chart_listing=False,
        personnel_acknowledge=False,
        budget_line_item_exists=False,
        witness_accounts=8,
        document_references=3,
        equipment_traceable=["Night vision", "Encrypted comms", "Unmarked vehicles"]
    )
    
    phantom_suspicion = analyzer.analyze_organizational_phantom(phantom)
    print(f"Organizational Phantom Suspicion: {phantom_suspicion}/100")
    
    # Archetype 2: Authorization Vacuum
    vacuum = AuthorizationVacuum(
        operation_name="Operation Nightfall",
        authorization_level=AuthorizationLevel.VERBAL_ONLY,
        operation_risk_level="extreme",
        lethal_force_authorized=True,
        written_documentation_exists=False,
        commander_acknowledges_order=False
    )
    
    vacuum_suspicion = analyzer.analyze_authorization_vacuum(vacuum)
    print(f"Authorization Vacuum Suspicion: {vacuum_suspicion}/100")
    
    # Detection Rules
    analyzer.calculator.add_rule(R30_OrganizationalPhantom(
        unit_acknowledged=False,
        operational_evidence_count=8,
        budget_allocation_exists=False
    ))
    
    analyzer.calculator.add_rule(R31_AuthorizationVacuum(
        operation_risk_level="extreme",
        written_authorization_exists=False,
        commander_acknowledges=False
    ))
    
    analyzer.calculator.add_rule(R32_FundingObscurity(
        black_budget_usage=True,
        audit_trail_exists=False,
        spending_discrepancy=12_000_000,
        external_funding=True
    ))
    
    # Calculate comprehensive BODS
    result = analyzer.calculate_comprehensive_bods()
    
    print(f"\n{'='*60}")
    print(f"BLACK OPERATIONS DENIABILITY SCORE (BODS): {result['bods']}/100")
    print(f"Category: {result['category'].upper()}")
    print(f"\nComponents:")
    for component, score in result['components'].items():
        print(f"  {component}: {score}/25 (or /20 or /15)")
    print(f"\nProvenance Hash: {result['metadata']['provenance_hash'][:32]}...")
    print(f"{'='*60}")
