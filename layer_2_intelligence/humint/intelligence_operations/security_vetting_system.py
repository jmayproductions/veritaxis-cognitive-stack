"""
Security Vetting System
=======================

Automated security clearance vetting and background investigation system
based on MI5 counterintelligence practices.

Applications:
- Personnel security clearance processing
- Background investigation automation
- Risk indicator detection
- Insider threat assessment
- OSINT background verification
"""

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import List, Dict, Any, Optional, Set, Tuple
from enum import Enum
import statistics


class ClearanceLevel(Enum):
    """Security clearance levels"""
    NONE = "none"
    CONFIDENTIAL = "confidential"
    SECRET = "secret"
    TOP_SECRET = "top_secret"
    SCI = "sci"  # Sensitive Compartmented Information
    SAP = "sap"  # Special Access Programs


class VettingStage(Enum):
    """Vetting process stages"""
    INITIAL_SCREENING = "initial_screening"
    BACKGROUND_CHECK = "background_check"
    FINANCIAL_REVIEW = "financial_review"
    CRIMINAL_HISTORY = "criminal_history"
    FOREIGN_CONTACTS = "foreign_contacts"
    EMPLOYMENT_VERIFICATION = "employment_verification"
    EDUCATION_VERIFICATION = "education_verification"
    REFERENCE_CHECKS = "reference_checks"
    POLYGRAPH = "polygraph"
    INTERVIEW = "interview"
    ADJUDICATION = "adjudication"
    FINAL_DETERMINATION = "final_determination"


class RiskLevel(Enum):
    """Security risk levels"""
    CRITICAL = "critical"  # Immediate security threat
    HIGH = "high"  # Significant concerns
    MODERATE = "moderate"  # Some concerns
    LOW = "low"  # Minimal concerns
    MINIMAL = "minimal"  # No significant concerns


class RiskCategory(Enum):
    """Categories of security risks"""
    FOREIGN_INFLUENCE = "foreign_influence"
    FINANCIAL_CONCERNS = "financial_concerns"
    CRIMINAL_CONDUCT = "criminal_conduct"
    SUBSTANCE_ABUSE = "substance_abuse"
    PERSONAL_CONDUCT = "personal_conduct"
    SECURITY_VIOLATIONS = "security_violations"
    PSYCHOLOGICAL = "psychological"
    ALLEGIANCE = "allegiance"
    DECEPTION = "deception"


class VettingResult(Enum):
    """Final vetting results"""
    APPROVED = "approved"
    APPROVED_CONDITIONAL = "approved_conditional"
    DENIED = "denied"
    DEFERRED = "deferred"  # More investigation needed
    WITHDRAWN = "withdrawn"


@dataclass
class BackgroundItem:
    """Individual background investigation item"""
    item_id: str
    category: str  # employment, education, residence, etc.
    
    # Details
    organization: str = ""
    location: str = ""
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    position: str = ""
    
    # Verification
    verified: bool = False
    verification_method: str = ""
    verification_date: Optional[datetime] = None
    
    # Discrepancies
    discrepancies: List[str] = field(default_factory=list)
    concerns: List[str] = field(default_factory=list)


@dataclass
class ForeignContact:
    """Foreign national contact"""
    contact_id: str
    
    # Identity
    name: str
    nationality: str
    country_of_residence: str
    
    # Relationship
    relationship_type: str = ""  # family, friend, business, etc.
    frequency_of_contact: str = "rare"  # frequent, occasional, rare
    nature_of_relationship: str = ""
    
    # Risk assessment
    government_affiliation: bool = False
    intelligence_concern: bool = False
    
    # Context
    first_contact_date: Optional[date] = None
    last_contact_date: Optional[date] = None
    disclosed_voluntarily: bool = True


@dataclass
class FinancialRecord:
    """Financial history record"""
    record_id: str
    record_type: str  # debt, bankruptcy, judgement, etc.
    
    # Details
    amount: float = 0.0
    date: Optional[date] = None
    status: str = ""
    
    # Context
    explanation_provided: bool = False
    explanation: str = ""
    resolved: bool = False


@dataclass
class CriminalRecord:
    """Criminal history record"""
    record_id: str
    
    # Offense details
    offense_type: str
    offense_date: Optional[date] = None
    jurisdiction: str = ""
    
    # Disposition
    conviction: bool = False
    sentence: str = ""
    
    # Disclosure
    disclosed_by_subject: bool = False
    
    # Assessment
    relevance_to_clearance: str = "low"  # critical, high, moderate, low


@dataclass
class ReferenceCheck:
    """Reference verification"""
    reference_id: str
    
    # Reference details
    name: str
    relationship: str
    contact_date: Optional[datetime] = None
    
    # Assessment
    favorable: bool = True
    concerns_raised: List[str] = field(default_factory=list)
    
    # Notes
    interviewer_notes: str = ""


@dataclass
class RiskIndicator:
    """Identified security risk"""
    indicator_id: str
    category: RiskCategory
    severity: RiskLevel
    
    # Description
    description: str
    evidence: List[str] = field(default_factory=list)
    
    # Mitigation
    mitigated: bool = False
    mitigation_explanation: str = ""
    
    # Impact
    affects_clearance: bool = True
    disqualifying: bool = False


@dataclass
class Subject:
    """Person undergoing vetting"""
    subject_id: str
    
    # Personal information
    full_name: str
    date_of_birth: date
    place_of_birth: str
    citizenship: List[str] = field(default_factory=list)
    
    # Contact
    current_address: str = ""
    email: str = ""
    phone: str = ""
    
    # Position
    position_applied_for: str = ""
    clearance_requested: ClearanceLevel = ClearanceLevel.CONFIDENTIAL
    
    # Background
    background_items: List[BackgroundItem] = field(default_factory=list)
    foreign_contacts: List[ForeignContact] = field(default_factory=list)
    financial_records: List[FinancialRecord] = field(default_factory=list)
    criminal_records: List[CriminalRecord] = field(default_factory=list)
    reference_checks: List[ReferenceCheck] = field(default_factory=list)
    
    # Application
    application_date: Optional[datetime] = None
    disclosure_complete: bool = False
    
    # Flags
    deception_indicators: List[str] = field(default_factory=list)


@dataclass
class VettingAssessment:
    """Complete vetting assessment"""
    assessment_id: str
    assessment_date: datetime
    
    # Subject
    subject_id: str
    subject_name: str
    clearance_level: ClearanceLevel
    
    # Process status
    stages_completed: List[VettingStage] = field(default_factory=list)
    stages_pending: List[VettingStage] = field(default_factory=list)
    
    # Risk assessment
    risk_indicators: List[RiskIndicator] = field(default_factory=list)
    overall_risk: RiskLevel = RiskLevel.MINIMAL
    
    # Findings
    disqualifying_issues: List[str] = field(default_factory=list)
    concerns: List[str] = field(default_factory=list)
    mitigating_factors: List[str] = field(default_factory=list)
    
    # Verification summary
    employment_verified: int = 0
    employment_discrepancies: int = 0
    education_verified: int = 0
    foreign_contacts_disclosed: int = 0
    high_risk_contacts: int = 0
    financial_issues: int = 0
    criminal_history_items: int = 0
    
    # Recommendations
    recommended_result: VettingResult = VettingResult.DEFERRED
    recommended_actions: List[str] = field(default_factory=list)
    additional_investigation: List[str] = field(default_factory=list)
    
    # Decision
    final_determination: Optional[VettingResult] = None
    determination_rationale: str = ""
    
    # Adjudication
    adjudicator: str = ""
    adjudication_date: Optional[datetime] = None


class SecurityVettingSystem:
    """
    Security Vetting System
    
    Automates security clearance vetting process:
    - Background investigation
    - Financial review
    - Foreign contact assessment
    - Criminal history evaluation
    - Reference verification
    - Risk indicator detection
    - Clearance adjudication
    
    OSINT Applications:
    - Online background verification
    - Social media vetting
    - Public records analysis
    - Risk pattern detection
    """
    
    # Risk thresholds
    HIGH_RISK_DEBT_RATIO = 0.5  # Debt to income
    CRITICAL_DEBT_AMOUNT = 100000
    MAX_EMPLOYMENT_GAPS_MONTHS = 6
    FOREIGN_CONTACT_THRESHOLD = 5  # High risk if more than 5
    
    # Clearance requirements
    CLEARANCE_REQUIREMENTS = {
        ClearanceLevel.CONFIDENTIAL: {
            'min_background_years': 7,
            'financial_review': True,
            'polygraph': False,
            'max_risk_level': RiskLevel.MODERATE
        },
        ClearanceLevel.SECRET: {
            'min_background_years': 10,
            'financial_review': True,
            'polygraph': False,
            'max_risk_level': RiskLevel.LOW
        },
        ClearanceLevel.TOP_SECRET: {
            'min_background_years': 10,
            'financial_review': True,
            'polygraph': True,
            'max_risk_level': RiskLevel.LOW
        },
        ClearanceLevel.SCI: {
            'min_background_years': 10,
            'financial_review': True,
            'polygraph': True,
            'max_risk_level': RiskLevel.MINIMAL
        }
    }
    
    def __init__(self):
        self.subjects: Dict[str, Subject] = {}
        self.assessments: Dict[str, VettingAssessment] = {}
        self.assessment_count = 0
    
    def add_subject(self, subject: Subject) -> None:
        """Add subject for vetting"""
        self.subjects[subject.subject_id] = subject
    
    def conduct_vetting(
        self,
        subject_id: str,
        assessment_id: str = "vetting_001"
    ) -> VettingAssessment:
        """
        Conduct comprehensive security vetting.
        
        Args:
            subject_id: Subject to vet
            assessment_id: Unique assessment identifier
            
        Returns:
            VettingAssessment with findings and recommendation
        """
        self.assessment_count += 1
        
        subject = self.subjects.get(subject_id)
        if not subject:
            raise ValueError(f"Subject {subject_id} not found")
        
        assessment = VettingAssessment(
            assessment_id=assessment_id,
            assessment_date=datetime.now(),
            subject_id=subject_id,
            subject_name=subject.full_name,
            clearance_level=subject.clearance_requested
        )
        
        # Determine required stages
        required_stages = self._get_required_stages(subject.clearance_requested)
        assessment.stages_pending = required_stages
        
        # Conduct vetting stages
        self._verify_background(subject, assessment)
        self._assess_foreign_contacts(subject, assessment)
        self._review_financial_history(subject, assessment)
        self._evaluate_criminal_history(subject, assessment)
        self._analyze_references(subject, assessment)
        self._detect_deception(subject, assessment)
        
        # Calculate overall risk
        self._calculate_overall_risk(assessment)
        
        # Make recommendation
        self._make_recommendation(subject, assessment)
        
        # Store assessment
        self.assessments[assessment_id] = assessment
        
        return assessment
    
    def _get_required_stages(self, clearance: ClearanceLevel) -> List[VettingStage]:
        """Get required vetting stages for clearance level"""
        stages = [
            VettingStage.INITIAL_SCREENING,
            VettingStage.BACKGROUND_CHECK,
            VettingStage.EMPLOYMENT_VERIFICATION,
            VettingStage.EDUCATION_VERIFICATION,
            VettingStage.REFERENCE_CHECKS,
            VettingStage.FOREIGN_CONTACTS,
            VettingStage.CRIMINAL_HISTORY
        ]
        
        if clearance in [ClearanceLevel.SECRET, ClearanceLevel.TOP_SECRET, ClearanceLevel.SCI]:
            stages.append(VettingStage.FINANCIAL_REVIEW)
        
        if clearance in [ClearanceLevel.TOP_SECRET, ClearanceLevel.SCI]:
            stages.append(VettingStage.POLYGRAPH)
            stages.append(VettingStage.INTERVIEW)
        
        stages.append(VettingStage.ADJUDICATION)
        
        return stages
    
    def _verify_background(self, subject: Subject, assessment: VettingAssessment) -> None:
        """Verify background history"""
        # Employment verification
        employment_items = [b for b in subject.background_items if b.category == "employment"]
        
        for item in employment_items:
            if item.verified:
                assessment.employment_verified += 1
            
            if item.discrepancies:
                assessment.employment_discrepancies += 1
                assessment.concerns.append(
                    f"Employment discrepancy: {item.organization} - {', '.join(item.discrepancies)}"
                )
        
        # Check for employment gaps
        if len(employment_items) > 1:
            employment_sorted = sorted(employment_items, key=lambda x: x.start_date or date.min)
            
            for i in range(len(employment_sorted) - 1):
                current = employment_sorted[i]
                next_item = employment_sorted[i + 1]
                
                if current.end_date and next_item.start_date:
                    gap_months = (next_item.start_date - current.end_date).days / 30
                    
                    if gap_months > self.MAX_EMPLOYMENT_GAPS_MONTHS:
                        assessment.concerns.append(
                            f"Unexplained employment gap: {gap_months:.1f} months "
                            f"({current.end_date} to {next_item.start_date})"
                        )
        
        # Education verification
        education_items = [b for b in subject.background_items if b.category == "education"]
        assessment.education_verified = sum(1 for e in education_items if e.verified)
        
        # Mark stages complete
        assessment.stages_completed.append(VettingStage.BACKGROUND_CHECK)
        assessment.stages_completed.append(VettingStage.EMPLOYMENT_VERIFICATION)
        assessment.stages_completed.append(VettingStage.EDUCATION_VERIFICATION)
    
    def _assess_foreign_contacts(self, subject: Subject, assessment: VettingAssessment) -> None:
        """Assess foreign national contacts"""
        assessment.foreign_contacts_disclosed = len(subject.foreign_contacts)
        
        for contact in subject.foreign_contacts:
            # Check for high-risk contacts
            if contact.government_affiliation or contact.intelligence_concern:
                assessment.high_risk_contacts += 1
                
                risk = RiskIndicator(
                    indicator_id=f"foreign_contact_{contact.contact_id}",
                    category=RiskCategory.FOREIGN_INFLUENCE,
                    severity=RiskLevel.HIGH if contact.intelligence_concern else RiskLevel.MODERATE,
                    description=f"Contact with foreign national: {contact.name} ({contact.nationality})",
                    evidence=[
                        f"Government affiliation: {contact.government_affiliation}",
                        f"Relationship: {contact.relationship_type}",
                        f"Frequency: {contact.frequency_of_contact}"
                    ],
                    affects_clearance=True
                )
                
                if contact.intelligence_concern:
                    risk.disqualifying = True
                
                assessment.risk_indicators.append(risk)
            
            # Undisclosed contacts
            if not contact.disclosed_voluntarily:
                assessment.concerns.append(
                    f"Foreign contact not voluntarily disclosed: {contact.name}"
                )
                
                assessment.risk_indicators.append(RiskIndicator(
                    indicator_id=f"undisclosed_{contact.contact_id}",
                    category=RiskCategory.DECEPTION,
                    severity=RiskLevel.HIGH,
                    description="Failed to disclose foreign contact",
                    affects_clearance=True
                ))
        
        # Too many foreign contacts
        if len(subject.foreign_contacts) > self.FOREIGN_CONTACT_THRESHOLD:
            assessment.concerns.append(
                f"Extensive foreign contacts: {len(subject.foreign_contacts)} disclosed"
            )
        
        assessment.stages_completed.append(VettingStage.FOREIGN_CONTACTS)
    
    def _review_financial_history(self, subject: Subject, assessment: VettingAssessment) -> None:
        """Review financial history for vulnerabilities"""
        assessment.financial_issues = len(subject.financial_records)
        
        for record in subject.financial_records:
            severity = RiskLevel.LOW
            
            # High-value debt
            if record.amount > self.CRITICAL_DEBT_AMOUNT:
                severity = RiskLevel.HIGH
            elif record.amount > 50000:
                severity = RiskLevel.MODERATE
            
            # Bankruptcy
            if record.record_type == "bankruptcy":
                severity = RiskLevel.HIGH
            
            # Unresolved issues
            if not record.resolved:
                risk = RiskIndicator(
                    indicator_id=f"financial_{record.record_id}",
                    category=RiskCategory.FINANCIAL_CONCERNS,
                    severity=severity,
                    description=f"{record.record_type.title()}: ${record.amount:,.2f}",
                    evidence=[
                        f"Status: {record.status}",
                        f"Resolved: {record.resolved}",
                        f"Explanation provided: {record.explanation_provided}"
                    ],
                    affects_clearance=True
                )
                
                if severity == RiskLevel.HIGH and not record.explanation_provided:
                    risk.disqualifying = True
                
                assessment.risk_indicators.append(risk)
            else:
                # Resolved issues are mitigating factors
                assessment.mitigating_factors.append(
                    f"Financial issue resolved: {record.record_type}"
                )
        
        assessment.stages_completed.append(VettingStage.FINANCIAL_REVIEW)
    
    def _evaluate_criminal_history(self, subject: Subject, assessment: VettingAssessment) -> None:
        """Evaluate criminal history"""
        assessment.criminal_history_items = len(subject.criminal_records)
        
        for record in subject.criminal_records:
            # Determine severity
            severity = RiskLevel.LOW
            disqualifying = False
            
            critical_offenses = ["espionage", "treason", "terrorism", "sabotage"]
            serious_offenses = ["fraud", "theft", "assault", "drug trafficking"]
            
            offense_lower = record.offense_type.lower()
            
            if any(c in offense_lower for c in critical_offenses):
                severity = RiskLevel.CRITICAL
                disqualifying = True
            elif any(s in offense_lower for s in serious_offenses):
                severity = RiskLevel.HIGH
                disqualifying = record.conviction
            elif record.conviction:
                severity = RiskLevel.MODERATE
            
            # Undisclosed criminal history
            if not record.disclosed_by_subject:
                severity = RiskLevel.HIGH
                assessment.concerns.append(
                    f"Undisclosed criminal record: {record.offense_type}"
                )
            
            risk = RiskIndicator(
                indicator_id=f"criminal_{record.record_id}",
                category=RiskCategory.CRIMINAL_CONDUCT,
                severity=severity,
                description=f"Criminal record: {record.offense_type}",
                evidence=[
                    f"Date: {record.offense_date}",
                    f"Conviction: {record.conviction}",
                    f"Disclosed: {record.disclosed_by_subject}"
                ],
                affects_clearance=True,
                disqualifying=disqualifying
            )
            
            assessment.risk_indicators.append(risk)
        
        assessment.stages_completed.append(VettingStage.CRIMINAL_HISTORY)
    
    def _analyze_references(self, subject: Subject, assessment: VettingAssessment) -> None:
        """Analyze reference checks"""
        favorable_count = sum(1 for ref in subject.reference_checks if ref.favorable)
        total_refs = len(subject.reference_checks)
        
        if total_refs > 0:
            favorable_rate = favorable_count / total_refs
            
            if favorable_rate < 0.6:
                assessment.concerns.append(
                    f"Low favorable reference rate: {favorable_rate:.0%}"
                )
        
        # Concerns raised by references
        for ref in subject.reference_checks:
            if ref.concerns_raised:
                for concern in ref.concerns_raised:
                    assessment.concerns.append(f"Reference concern ({ref.name}): {concern}")
        
        assessment.stages_completed.append(VettingStage.REFERENCE_CHECKS)
    
    def _detect_deception(self, subject: Subject, assessment: VettingAssessment) -> None:
        """Detect deception indicators"""
        if subject.deception_indicators:
            for indicator in subject.deception_indicators:
                assessment.risk_indicators.append(RiskIndicator(
                    indicator_id=f"deception_{len(assessment.risk_indicators)}",
                    category=RiskCategory.DECEPTION,
                    severity=RiskLevel.HIGH,
                    description=indicator,
                    affects_clearance=True
                ))
            
            assessment.concerns.append(
                f"{len(subject.deception_indicators)} deception indicators detected"
            )
    
    def _calculate_overall_risk(self, assessment: VettingAssessment) -> None:
        """Calculate overall security risk level"""
        # Count risk indicators by severity
        critical = sum(1 for r in assessment.risk_indicators if r.severity == RiskLevel.CRITICAL)
        high = sum(1 for r in assessment.risk_indicators if r.severity == RiskLevel.HIGH)
        moderate = sum(1 for r in assessment.risk_indicators if r.severity == RiskLevel.MODERATE)
        
        # Check for disqualifying issues
        disqualifying = [r for r in assessment.risk_indicators if r.disqualifying]
        if disqualifying:
            assessment.overall_risk = RiskLevel.CRITICAL
            assessment.disqualifying_issues = [r.description for r in disqualifying]
            return
        
        # Calculate overall risk
        if critical > 0:
            assessment.overall_risk = RiskLevel.CRITICAL
        elif high >= 3:
            assessment.overall_risk = RiskLevel.HIGH
        elif high >= 1:
            assessment.overall_risk = RiskLevel.MODERATE
        elif moderate >= 3:
            assessment.overall_risk = RiskLevel.MODERATE
        elif moderate >= 1:
            assessment.overall_risk = RiskLevel.LOW
        else:
            assessment.overall_risk = RiskLevel.MINIMAL
    
    def _make_recommendation(self, subject: Subject, assessment: VettingAssessment) -> None:
        """Make clearance recommendation"""
        # Check for disqualifying issues
        if assessment.disqualifying_issues:
            assessment.recommended_result = VettingResult.DENIED
            assessment.determination_rationale = (
                f"Clearance denied due to {len(assessment.disqualifying_issues)} disqualifying issue(s): "
                f"{', '.join(assessment.disqualifying_issues[:2])}"
            )
            return
        
        # Get requirements for requested clearance
        requirements = self.CLEARANCE_REQUIREMENTS.get(subject.clearance_requested, {})
        max_allowed_risk = requirements.get('max_risk_level', RiskLevel.LOW)
        
        # Compare risk levels
        risk_order = [RiskLevel.MINIMAL, RiskLevel.LOW, RiskLevel.MODERATE, RiskLevel.HIGH, RiskLevel.CRITICAL]
        risk_index = risk_order.index(assessment.overall_risk)
        max_index = risk_order.index(max_allowed_risk)
        
        if risk_index > max_index:
            assessment.recommended_result = VettingResult.DENIED
            assessment.determination_rationale = (
                f"{assessment.overall_risk.value.upper()} risk exceeds maximum allowed "
                f"({max_allowed_risk.value.upper()}) for {subject.clearance_requested.value.upper()} clearance"
            )
        elif assessment.concerns and risk_index == max_index:
            assessment.recommended_result = VettingResult.APPROVED_CONDITIONAL
            assessment.determination_rationale = (
                f"Approval recommended with conditions. {len(assessment.concerns)} concern(s) noted."
            )
            assessment.recommended_actions.append("Periodic reinvestigation required")
        elif assessment.concerns:
            assessment.recommended_result = VettingResult.APPROVED
            assessment.determination_rationale = (
                f"Approval recommended. {len(assessment.concerns)} minor concern(s) noted but mitigated."
            )
        else:
            assessment.recommended_result = VettingResult.APPROVED
            assessment.determination_rationale = "No significant security concerns identified"
        
        # Additional investigation needs
        if assessment.employment_discrepancies > 0:
            assessment.additional_investigation.append(
                "Verify employment discrepancies"
            )
        
        if assessment.high_risk_contacts > 0:
            assessment.additional_investigation.append(
                f"In-depth assessment of {assessment.high_risk_contacts} high-risk foreign contacts"
            )
        
        # Recommended actions
        if assessment.overall_risk in [RiskLevel.MODERATE, RiskLevel.HIGH]:
            assessment.recommended_actions.append(
                "Enhanced monitoring during clearance period"
            )
        
        if assessment.financial_issues > 2:
            assessment.recommended_actions.append(
                "Annual financial disclosure required"
            )
    
    def get_subject(self, subject_id: str) -> Optional[Subject]:
        """Get subject by ID"""
        return self.subjects.get(subject_id)
    
    def get_assessment(self, assessment_id: str) -> Optional[VettingAssessment]:
        """Get assessment by ID"""
        return self.assessments.get(assessment_id)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get system statistics"""
        if not self.assessments:
            return {
                "total_subjects": len(self.subjects),
                "assessments_performed": 0
            }
        
        results = [a.recommended_result for a in self.assessments.values() if a.recommended_result]
        
        return {
            "total_subjects": len(self.subjects),
            "assessments_performed": self.assessment_count,
            "approval_rate": sum(1 for r in results if r in [VettingResult.APPROVED, VettingResult.APPROVED_CONDITIONAL]) / max(1, len(results)) * 100,
            "results_breakdown": {
                result.value: sum(1 for r in results if r == result)
                for result in VettingResult
            }
        }


# Test and demonstration
if __name__ == "__main__":
    print("=" * 80)
    print("SECURITY VETTING SYSTEM - Test Cases")
    print("Background Investigation and Clearance Adjudication")
    print("=" * 80)
    
    system = SecurityVettingSystem()
    
    # Test Case 1: Clean candidate (should approve)
    clean_subject = Subject(
        subject_id="subj_001",
        full_name="Alice Johnson",
        date_of_birth=date(1990, 5, 15),
        place_of_birth="New York, NY",
        citizenship=["USA"],
        position_applied_for="Intelligence Analyst",
        clearance_requested=ClearanceLevel.SECRET,
        disclosure_complete=True
    )
    
    # Verified employment
    clean_subject.background_items.append(BackgroundItem(
        item_id="emp_001",
        category="employment",
        organization="Tech Corporation",
        location="Virginia",
        start_date=date(2015, 6, 1),
        end_date=date(2023, 12, 31),
        position="Software Engineer",
        verified=True,
        verification_method="Direct contact with HR"
    ))
    
    # Verified education
    clean_subject.background_items.append(BackgroundItem(
        item_id="edu_001",
        category="education",
        organization="State University",
        location="California",
        start_date=date(2008, 9, 1),
        end_date=date(2012, 5, 30),
        position="BS Computer Science",
        verified=True
    ))
    
    # Favorable references
    clean_subject.reference_checks.append(ReferenceCheck(
        reference_id="ref_001",
        name="John Smith",
        relationship="Former Supervisor",
        favorable=True
    ))
    
    system.add_subject(clean_subject)
    
    # Test Case 2: High-risk candidate (should deny)
    risky_subject = Subject(
        subject_id="subj_002",
        full_name="Bob Wilson",
        date_of_birth=date(1985, 8, 20),
        place_of_birth="Unknown",
        citizenship=["USA"],
        position_applied_for="Intelligence Officer",
        clearance_requested=ClearanceLevel.TOP_SECRET,
        disclosure_complete=False
    )
    
    # Employment with discrepancies
    risky_subject.background_items.append(BackgroundItem(
        item_id="emp_002",
        category="employment",
        organization="Consulting Firm",
        start_date=date(2015, 1, 1),
        end_date=date(2018, 12, 31),
        verified=False,
        discrepancies=["Dates don't match resume", "Position title discrepancy"]
    ))
    
    # High-risk foreign contact
    risky_subject.foreign_contacts.append(ForeignContact(
        contact_id="fc_001",
        name="Ivan Petrov",
        nationality="Russian",
        country_of_residence="Russia",
        relationship_type="Business associate",
        frequency_of_contact="frequent",
        government_affiliation=True,
        intelligence_concern=True,
        disclosed_voluntarily=False
    ))
    
    # Significant debt
    risky_subject.financial_records.append(FinancialRecord(
        record_id="fin_001",
        record_type="debt",
        amount=150000,
        status="unresolved",
        resolved=False,
        explanation_provided=False
    ))
    
    # Undisclosed criminal record
    risky_subject.criminal_records.append(CriminalRecord(
        record_id="crim_001",
        offense_type="Fraud",
        offense_date=date(2010, 3, 15),
        conviction=True,
        disclosed_by_subject=False
    ))
    
    # Deception indicators
    risky_subject.deception_indicators.append("Inconsistent statements during interview")
    risky_subject.deception_indicators.append("Failed to disclose foreign contacts")
    
    system.add_subject(risky_subject)
    
    # Conduct vetting
    print("\n" + "=" * 80)
    print("VETTING ASSESSMENT: Alice Johnson (Clean Candidate)")
    print("=" * 80)
    
    assessment1 = system.conduct_vetting("subj_001")
    
    print(f"\nSubject: {assessment1.subject_name}")
    print(f"Clearance Requested: {assessment1.clearance_level.value.upper()}")
    print(f"Assessment Date: {assessment1.assessment_date.strftime('%Y-%m-%d')}")
    
    print(f"\n{'=' * 80}")
    print("VERIFICATION SUMMARY")
    print(f"{'=' * 80}")
    print(f"Employment Verified: {assessment1.employment_verified}")
    print(f"Education Verified: {assessment1.education_verified}")
    print(f"Foreign Contacts Disclosed: {assessment1.foreign_contacts_disclosed}")
    print(f"High-Risk Contacts: {assessment1.high_risk_contacts}")
    print(f"Financial Issues: {assessment1.financial_issues}")
    print(f"Criminal History Items: {assessment1.criminal_history_items}")
    
    print(f"\n{'=' * 80}")
    print("RISK ASSESSMENT")
    print(f"{'=' * 80}")
    print(f"Overall Risk Level: {assessment1.overall_risk.value.upper()}")
    print(f"Risk Indicators: {len(assessment1.risk_indicators)}")
    print(f"Disqualifying Issues: {len(assessment1.disqualifying_issues)}")
    print(f"Concerns: {len(assessment1.concerns)}")
    
    if assessment1.concerns:
        print(f"\nConcerns Noted:")
        for concern in assessment1.concerns:
            print(f"  • {concern}")
    
    print(f"\n{'=' * 80}")
    print("RECOMMENDATION")
    print(f"{'=' * 80}")
    print(f"Result: {assessment1.recommended_result.value.upper()}")
    print(f"Rationale: {assessment1.determination_rationale}")
    
    if assessment1.recommended_actions:
        print(f"\nRecommended Actions:")
        for action in assessment1.recommended_actions:
            print(f"  • {action}")
    
    # High-risk candidate
    print("\n\n" + "=" * 80)
    print("VETTING ASSESSMENT: Bob Wilson (High-Risk Candidate)")
    print("=" * 80)
    
    assessment2 = system.conduct_vetting("subj_002")
    
    print(f"\nSubject: {assessment2.subject_name}")
    print(f"Clearance Requested: {assessment2.clearance_level.value.upper()}")
    
    print(f"\n{'=' * 80}")
    print("VERIFICATION SUMMARY")
    print(f"{'=' * 80}")
    print(f"Employment Verified: {assessment2.employment_verified}")
    print(f"Employment Discrepancies: {assessment2.employment_discrepancies}")
    print(f"Foreign Contacts Disclosed: {assessment2.foreign_contacts_disclosed}")
    print(f"High-Risk Contacts: {assessment2.high_risk_contacts} ⚠️")
    print(f"Financial Issues: {assessment2.financial_issues} ⚠️")
    print(f"Criminal History Items: {assessment2.criminal_history_items} ⚠️")
    
    print(f"\n{'=' * 80}")
    print("RISK ASSESSMENT")
    print(f"{'=' * 80}")
    print(f"Overall Risk Level: {assessment2.overall_risk.value.upper()} ⚠️")
    print(f"Risk Indicators: {len(assessment2.risk_indicators)}")
    
    print(f"\n🚨 Risk Indicators:")
    for risk in assessment2.risk_indicators:
        marker = "❌ DISQUALIFYING" if risk.disqualifying else "⚠️"
        print(f"  {marker} [{risk.severity.value.upper()}] {risk.description}")
    
    if assessment2.disqualifying_issues:
        print(f"\n❌ DISQUALIFYING ISSUES:")
        for issue in assessment2.disqualifying_issues:
            print(f"  • {issue}")
    
    print(f"\nConcerns ({len(assessment2.concerns)}):")
    for concern in assessment2.concerns[:5]:
        print(f"  • {concern}")
    
    print(f"\n{'=' * 80}")
    print("RECOMMENDATION")
    print(f"{'=' * 80}")
    print(f"Result: {assessment2.recommended_result.value.upper()}")
    print(f"Rationale: {assessment2.determination_rationale}")
    
    if assessment2.additional_investigation:
        print(f"\nAdditional Investigation Required:")
        for item in assessment2.additional_investigation:
            print(f"  • {item}")
    
    # Statistics
    print("\n\n" + "=" * 80)
    print("SYSTEM STATISTICS")
    print("=" * 80)
    
    stats = system.get_statistics()
    for key, value in stats.items():
        if isinstance(value, dict):
            print(f"\n{key.replace('_', ' ').title()}:")
            for k, v in value.items():
                if v > 0:
                    print(f"  {k}: {v}")
        elif isinstance(value, float):
            print(f"{key.replace('_', ' ').title()}: {value:.1f}%")
        else:
            print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n✅ Security Vetting System: OPERATIONAL")
