"""
Cover Identity Validator
========================

Validates cover identities (legends) for consistency, plausibility, and
operational security vulnerabilities.

Based on "Spycraft Manual" legend construction and validation techniques.

Applications:
- Social media profile validation
- Online identity verification
- Fake persona detection
- OSINT background checking
"""

from dataclasses import dataclass, field
from datetime import datetime, date
from typing import List, Dict, Any, Optional, Set, Tuple
from enum import Enum
import re
import statistics


class IdentityType(Enum):
    """Type of identity"""
    REAL = "real"
    COVER = "cover"  # Operational cover
    LEGEND = "legend"  # Deep cover with documentation
    ALIAS = "alias"  # Simple name change
    SYNTHETIC = "synthetic"  # AI-generated/fake
    UNKNOWN = "unknown"


class DocumentType(Enum):
    """Supporting document types"""
    PASSPORT = "passport"
    DRIVERS_LICENSE = "drivers_license"
    BIRTH_CERTIFICATE = "birth_certificate"
    SOCIAL_SECURITY = "social_security"
    EMPLOYMENT_RECORD = "employment_record"
    EDUCATION_RECORD = "education_record"
    CREDIT_HISTORY = "credit_history"
    PROPERTY_DEED = "property_deed"
    UTILITY_BILL = "utility_bill"
    SOCIAL_MEDIA = "social_media"
    PROFESSIONAL_LICENSE = "professional_license"


class InconsistencyType(Enum):
    """Types of identity inconsistencies"""
    TEMPORAL = "temporal"  # Timeline doesn't add up
    GEOGRAPHIC = "geographic"  # Location contradictions
    BIOGRAPHICAL = "biographical"  # Life story contradictions
    DOCUMENTARY = "documentary"  # Document issues
    LINGUISTIC = "linguistic"  # Language/dialect issues
    CULTURAL = "cultural"  # Cultural knowledge gaps
    TECHNICAL = "technical"  # Technical knowledge gaps
    FINANCIAL = "financial"  # Financial history issues
    SOCIAL = "social"  # Social connections issues
    DIGITAL = "digital"  # Digital footprint issues


class SeverityLevel(Enum):
    """Inconsistency severity"""
    CRITICAL = "critical"  # Identity likely fake
    HIGH = "high"  # Serious issues
    MEDIUM = "medium"  # Notable concerns
    LOW = "low"  # Minor discrepancies
    INFO = "info"  # Informational


@dataclass
class Document:
    """Identity supporting document"""
    doc_id: str
    doc_type: DocumentType
    
    # Details
    issuing_authority: str
    issue_date: date
    expiry_date: Optional[date] = None
    
    # Content
    document_number: str = ""
    full_name: str = ""
    date_of_birth: Optional[date] = None
    place_of_birth: str = ""
    
    # Validation
    verified: bool = False
    authentic: bool = True
    
    # Metadata
    notes: str = ""


@dataclass
class BiographicalElement:
    """Element of biographical history"""
    element_id: str
    element_type: str  # education, employment, residence, etc.
    
    # Timeline
    start_date: date
    end_date: Optional[date] = None
    
    # Details
    organization: str = ""
    location: str = ""
    position: str = ""
    description: str = ""
    
    # Verification
    verifiable: bool = False
    verified: bool = False
    
    # Supporting evidence
    supporting_docs: List[str] = field(default_factory=list)  # doc_ids
    references: List[str] = field(default_factory=list)


@dataclass
class DigitalFootprint:
    """Digital presence information"""
    platform: str
    profile_url: str
    
    # Account details
    username: str = ""
    account_created: Optional[datetime] = None
    last_activity: Optional[datetime] = None
    
    # Content
    post_count: int = 0
    follower_count: int = 0
    following_count: int = 0
    
    # Analysis
    activity_frequency: float = 0.0  # Posts per day
    engagement_authentic: bool = True
    aged_appropriately: bool = True
    
    # Flags
    suspicious_patterns: List[str] = field(default_factory=list)


@dataclass
class Inconsistency:
    """Detected identity inconsistency"""
    inconsistency_id: str
    inconsistency_type: InconsistencyType
    severity: SeverityLevel
    
    # Description
    description: str
    evidence: List[str] = field(default_factory=list)
    
    # Context
    affects_elements: List[str] = field(default_factory=list)  # Element IDs
    
    # Impact
    exposes_cover: bool = False
    operational_risk: float = 0.0  # 0-1


@dataclass
class Identity:
    """Complete identity profile"""
    identity_id: str
    
    # Basic information
    full_name: str
    date_of_birth: date
    place_of_birth: str
    nationality: str
    
    # Current status
    current_location: str = ""
    current_occupation: str = ""
    
    # Identity classification
    identity_type: IdentityType = IdentityType.UNKNOWN
    
    # Supporting materials
    documents: List[Document] = field(default_factory=list)
    biographical_elements: List[BiographicalElement] = field(default_factory=list)
    digital_footprints: List[DigitalFootprint] = field(default_factory=list)
    
    # Social
    known_associates: List[str] = field(default_factory=list)
    family_members: List[str] = field(default_factory=list)
    
    # Validation
    last_validated: Optional[datetime] = None
    validation_score: float = 0.0  # 0-1


@dataclass
class ValidationReport:
    """Identity validation assessment"""
    report_id: str
    validation_date: datetime
    
    # Subject
    identity_id: str
    identity_name: str
    
    # Findings
    inconsistencies: List[Inconsistency] = field(default_factory=list)
    
    # Timeline analysis
    timeline_gaps: List[Tuple[date, date, str]] = field(default_factory=list)
    timeline_overlaps: List[Tuple[str, str, str]] = field(default_factory=list)
    
    # Document analysis
    missing_documents: List[DocumentType] = field(default_factory=list)
    questionable_documents: List[str] = field(default_factory=list)
    
    # Digital analysis
    digital_footprint_score: float = 0.0  # 0-1 (0=no presence, 1=authentic)
    account_age_issues: int = 0
    
    # Geographic analysis
    impossible_travel: List[str] = field(default_factory=list)
    location_contradictions: int = 0
    
    # Assessment
    overall_authenticity: float = 0.0  # 0-1
    cover_likelihood: float = 0.0  # 0-1
    risk_level: SeverityLevel = SeverityLevel.INFO
    
    # Recommendations
    recommendations: List[str] = field(default_factory=list)
    investigation_priorities: List[str] = field(default_factory=list)
    
    # Verdict
    verdict: str = ""


class CoverIdentityValidator:
    """
    Cover Identity Validator
    
    Validates identity legends for:
    - Timeline consistency
    - Document authenticity
    - Geographic plausibility
    - Digital footprint analysis
    - Cultural/linguistic consistency
    - Financial history validation
    
    OSINT Applications:
    - Social media profile verification
    - Online dating scam detection
    - Corporate espionage detection
    - Fake expert identification
    """
    
    # Validation thresholds
    MIN_DOCUMENT_AGE_YEARS = 2  # Documents should exist for minimum time
    MAX_TIMELINE_GAP_YEARS = 2  # Gaps in biography
    DIGITAL_FOOTPRINT_MIN_AGE_MONTHS = 6  # Minimum account age
    MIN_AUTHENTIC_SCORE = 0.6  # Below this = suspicious
    
    # Impossible travel: km/hour threshold
    MAX_TRAVEL_SPEED_KMH = 900  # Commercial flight speed
    
    def __init__(self):
        self.identities: Dict[str, Identity] = {}
        self.validation_count = 0
    
    def add_identity(self, identity: Identity) -> None:
        """Add identity for validation"""
        self.identities[identity.identity_id] = identity
    
    def validate_identity(
        self,
        identity_id: str,
        report_id: str = "validation_001"
    ) -> ValidationReport:
        """
        Perform comprehensive identity validation.
        
        Args:
            identity_id: Identity to validate
            report_id: Unique report identifier
            
        Returns:
            ValidationReport with findings and assessment
        """
        self.validation_count += 1
        
        identity = self.identities.get(identity_id)
        if not identity:
            raise ValueError(f"Identity {identity_id} not found")
        
        report = ValidationReport(
            report_id=report_id,
            validation_date=datetime.now(),
            identity_id=identity_id,
            identity_name=identity.full_name
        )
        
        # Timeline validation
        self._validate_timeline(identity, report)
        
        # Document validation
        self._validate_documents(identity, report)
        
        # Digital footprint validation
        self._validate_digital_footprint(identity, report)
        
        # Geographic validation
        self._validate_geography(identity, report)
        
        # Biographical validation
        self._validate_biography(identity, report)
        
        # Calculate overall scores
        self._calculate_scores(identity, report)
        
        # Generate recommendations
        self._generate_recommendations(report)
        
        # Update identity
        identity.last_validated = datetime.now()
        identity.validation_score = report.overall_authenticity
        
        return report
    
    def _validate_timeline(self, identity: Identity, report: ValidationReport) -> None:
        """Validate biographical timeline"""
        elements = sorted(identity.biographical_elements, key=lambda e: e.start_date)
        
        # Check for gaps
        for i in range(len(elements) - 1):
            current = elements[i]
            next_elem = elements[i + 1]
            
            # Calculate gap
            end = current.end_date or date.today()
            gap_days = (next_elem.start_date - end).days
            
            if gap_days > 365 * self.MAX_TIMELINE_GAP_YEARS:
                gap_years = gap_days / 365
                report.timeline_gaps.append((
                    end,
                    next_elem.start_date,
                    f"{gap_years:.1f} year gap between {current.element_type} and {next_elem.element_type}"
                ))
                
                report.inconsistencies.append(Inconsistency(
                    inconsistency_id=f"timeline_gap_{i}",
                    inconsistency_type=InconsistencyType.TEMPORAL,
                    severity=SeverityLevel.HIGH if gap_years > 5 else SeverityLevel.MEDIUM,
                    description=f"Unexplained {gap_years:.1f} year gap in timeline",
                    evidence=[f"Gap between {end} and {next_elem.start_date}"],
                    affects_elements=[current.element_id, next_elem.element_id],
                    operational_risk=min(0.3, gap_years / 10)
                ))
        
        # Check for overlaps (e.g., two full-time jobs simultaneously)
        for i, elem1 in enumerate(elements):
            for elem2 in elements[i+1:]:
                if elem1.element_type == elem2.element_type == "employment":
                    # Check if periods overlap
                    end1 = elem1.end_date or date.today()
                    end2 = elem2.end_date or date.today()
                    
                    if elem1.start_date <= end2 and elem2.start_date <= end1:
                        report.timeline_overlaps.append((
                            elem1.element_id,
                            elem2.element_id,
                            f"Simultaneous employment at {elem1.organization} and {elem2.organization}"
                        ))
                        
                        report.inconsistencies.append(Inconsistency(
                            inconsistency_id=f"overlap_{elem1.element_id}_{elem2.element_id}",
                            inconsistency_type=InconsistencyType.TEMPORAL,
                            severity=SeverityLevel.MEDIUM,
                            description="Simultaneous full-time employment",
                            evidence=[f"{elem1.organization} and {elem2.organization}"],
                            affects_elements=[elem1.element_id, elem2.element_id],
                            operational_risk=0.2
                        ))
    
    def _validate_documents(self, identity: Identity, report: ValidationReport) -> None:
        """Validate identity documents"""
        # Check for expected documents
        expected_docs = [
            DocumentType.PASSPORT,
            DocumentType.DRIVERS_LICENSE,
            DocumentType.BIRTH_CERTIFICATE
        ]
        
        existing_types = set(doc.doc_type for doc in identity.documents)
        
        for expected in expected_docs:
            if expected not in existing_types:
                report.missing_documents.append(expected)
        
        # Validate document ages and consistency
        for doc in identity.documents:
            # Check document age
            doc_age_years = (date.today() - doc.issue_date).days / 365
            
            if doc_age_years < self.MIN_DOCUMENT_AGE_YEARS:
                report.questionable_documents.append(doc.doc_id)
                report.inconsistencies.append(Inconsistency(
                    inconsistency_id=f"doc_age_{doc.doc_id}",
                    inconsistency_type=InconsistencyType.DOCUMENTARY,
                    severity=SeverityLevel.HIGH,
                    description=f"Recently issued {doc.doc_type.value} ({doc_age_years:.1f} years old)",
                    evidence=[f"Issued {doc.issue_date}"],
                    operational_risk=0.4,
                    exposes_cover=True
                ))
            
            # Check name consistency
            if doc.full_name and doc.full_name != identity.full_name:
                report.inconsistencies.append(Inconsistency(
                    inconsistency_id=f"name_mismatch_{doc.doc_id}",
                    inconsistency_type=InconsistencyType.BIOGRAPHICAL,
                    severity=SeverityLevel.CRITICAL,
                    description=f"Name mismatch on {doc.doc_type.value}",
                    evidence=[f"Document: {doc.full_name}, Identity: {identity.full_name}"],
                    operational_risk=0.8,
                    exposes_cover=True
                ))
            
            # Check DOB consistency
            if doc.date_of_birth and doc.date_of_birth != identity.date_of_birth:
                report.inconsistencies.append(Inconsistency(
                    inconsistency_id=f"dob_mismatch_{doc.doc_id}",
                    inconsistency_type=InconsistencyType.BIOGRAPHICAL,
                    severity=SeverityLevel.CRITICAL,
                    description=f"Date of birth mismatch on {doc.doc_type.value}",
                    evidence=[f"Document: {doc.date_of_birth}, Identity: {identity.date_of_birth}"],
                    operational_risk=0.9,
                    exposes_cover=True
                ))
    
    def _validate_digital_footprint(self, identity: Identity, report: ValidationReport) -> None:
        """Validate digital presence"""
        if not identity.digital_footprints:
            # No digital footprint is suspicious for modern identities
            age = (date.today() - identity.date_of_birth).days / 365
            if age < 60:  # Under 60 years old should have digital presence
                report.inconsistencies.append(Inconsistency(
                    inconsistency_id="no_digital_footprint",
                    inconsistency_type=InconsistencyType.DIGITAL,
                    severity=SeverityLevel.HIGH,
                    description="No digital footprint for person under 60",
                    evidence=["Zero social media accounts found"],
                    operational_risk=0.5,
                    exposes_cover=True
                ))
            report.digital_footprint_score = 0.0
            return
        
        # Analyze each digital footprint
        authentic_count = 0
        total_count = len(identity.digital_footprints)
        
        for footprint in identity.digital_footprints:
            issues = []
            
            # Check account age
            if footprint.account_created:
                account_age_months = (datetime.now() - footprint.account_created).days / 30
                
                if account_age_months < self.DIGITAL_FOOTPRINT_MIN_AGE_MONTHS:
                    issues.append(f"Recently created ({account_age_months:.1f} months old)")
                    footprint.aged_appropriately = False
                    report.account_age_issues += 1
            
            # Check activity frequency
            if footprint.account_created and footprint.post_count > 0:
                days_active = (datetime.now() - footprint.account_created).days
                posts_per_day = footprint.post_count / max(1, days_active)
                
                # Suspicious patterns
                if posts_per_day > 10:
                    issues.append(f"Unusually high posting ({posts_per_day:.1f}/day)")
                elif posts_per_day < 0.01:
                    issues.append(f"Unusually low activity ({posts_per_day:.3f}/day)")
            
            # Check follower/following ratio
            if footprint.follower_count > 0 and footprint.following_count > 0:
                ratio = footprint.follower_count / footprint.following_count
                
                if ratio > 100 or ratio < 0.01:
                    issues.append(f"Unusual follower ratio ({ratio:.2f})")
            
            # New account with high followers = suspicious
            if footprint.account_created:
                account_age_days = (datetime.now() - footprint.account_created).days
                if account_age_days < 180 and footprint.follower_count > 1000:
                    issues.append("High followers on new account")
            
            footprint.suspicious_patterns = issues
            
            if not issues:
                authentic_count += 1
            else:
                report.inconsistencies.append(Inconsistency(
                    inconsistency_id=f"digital_{footprint.platform}",
                    inconsistency_type=InconsistencyType.DIGITAL,
                    severity=SeverityLevel.MEDIUM,
                    description=f"Suspicious {footprint.platform} account",
                    evidence=issues,
                    operational_risk=0.3
                ))
        
        report.digital_footprint_score = authentic_count / total_count if total_count > 0 else 0.0
    
    def _validate_geography(self, identity: Identity, report: ValidationReport) -> None:
        """Validate geographic consistency"""
        elements = sorted(identity.biographical_elements, key=lambda e: e.start_date)
        
        # Simple location tracking (would need geocoding in production)
        location_timeline = []
        for elem in elements:
            if elem.location:
                location_timeline.append((elem.start_date, elem.location))
        
        # Check for location contradictions
        # (Simplified - would need actual distance calculations)
        for doc in identity.documents:
            if doc.place_of_birth != identity.place_of_birth:
                report.inconsistencies.append(Inconsistency(
                    inconsistency_id=f"birthplace_{doc.doc_id}",
                    inconsistency_type=InconsistencyType.GEOGRAPHIC,
                    severity=SeverityLevel.CRITICAL,
                    description="Birthplace mismatch",
                    evidence=[f"Document: {doc.place_of_birth}, Identity: {identity.place_of_birth}"],
                    operational_risk=0.9,
                    exposes_cover=True
                ))
                report.location_contradictions += 1
    
    def _validate_biography(self, identity: Identity, report: ValidationReport) -> None:
        """Validate biographical elements"""
        # Check for unverified claims
        unverified_critical = []
        
        for elem in identity.biographical_elements:
            if elem.element_type in ["education", "employment"] and elem.verifiable and not elem.verified:
                unverified_critical.append(elem)
        
        if len(unverified_critical) > 3:
            report.inconsistencies.append(Inconsistency(
                inconsistency_id="unverified_claims",
                inconsistency_type=InconsistencyType.BIOGRAPHICAL,
                severity=SeverityLevel.MEDIUM,
                description=f"{len(unverified_critical)} unverified employment/education claims",
                evidence=[f"{e.element_type} at {e.organization}" for e in unverified_critical[:3]],
                operational_risk=0.3
            ))
        
        # Check age consistency
        age = (date.today() - identity.date_of_birth).days / 365
        
        # Education should start around age 5-6
        education_elements = [e for e in identity.biographical_elements if e.element_type == "education"]
        if education_elements:
            first_education = min(education_elements, key=lambda e: e.start_date)
            age_at_start = (first_education.start_date - identity.date_of_birth).days / 365
            
            if age_at_start < 3 or age_at_start > 10:
                report.inconsistencies.append(Inconsistency(
                    inconsistency_id="education_age",
                    inconsistency_type=InconsistencyType.BIOGRAPHICAL,
                    severity=SeverityLevel.MEDIUM,
                    description=f"Education started at unusual age ({age_at_start:.1f} years)",
                    evidence=[f"First education: {first_education.start_date}"],
                    operational_risk=0.2
                ))
    
    def _calculate_scores(self, identity: Identity, report: ValidationReport) -> None:
        """Calculate overall authenticity scores"""
        # Count critical issues
        critical = sum(1 for i in report.inconsistencies if i.severity == SeverityLevel.CRITICAL)
        high = sum(1 for i in report.inconsistencies if i.severity == SeverityLevel.HIGH)
        medium = sum(1 for i in report.inconsistencies if i.severity == SeverityLevel.MEDIUM)
        
        # Calculate authenticity (start at 1.0, deduct for issues)
        authenticity = 1.0
        authenticity -= critical * 0.3
        authenticity -= high * 0.15
        authenticity -= medium * 0.05
        authenticity = max(0.0, authenticity)
        
        report.overall_authenticity = authenticity
        
        # Calculate cover likelihood (inverse of authenticity + specific indicators)
        cover_indicators = 0
        
        # Document age issues
        if report.questionable_documents:
            cover_indicators += len(report.questionable_documents) * 0.2
        
        # Timeline gaps
        if report.timeline_gaps:
            cover_indicators += len(report.timeline_gaps) * 0.1
        
        # Digital footprint issues
        if report.digital_footprint_score < 0.5:
            cover_indicators += 0.3
        
        # Missing documents
        if report.missing_documents:
            cover_indicators += len(report.missing_documents) * 0.1
        
        report.cover_likelihood = min(1.0, (1.0 - authenticity) + cover_indicators)
        
        # Determine risk level
        if critical > 0 or authenticity < 0.3:
            report.risk_level = SeverityLevel.CRITICAL
        elif high > 2 or authenticity < 0.5:
            report.risk_level = SeverityLevel.HIGH
        elif medium > 3 or authenticity < 0.7:
            report.risk_level = SeverityLevel.MEDIUM
        else:
            report.risk_level = SeverityLevel.LOW
        
        # Generate verdict
        if report.cover_likelihood > 0.7:
            report.verdict = "LIKELY COVER IDENTITY"
        elif report.cover_likelihood > 0.5:
            report.verdict = "POSSIBLE COVER IDENTITY"
        elif authenticity > 0.8:
            report.verdict = "LIKELY AUTHENTIC"
        else:
            report.verdict = "INCONCLUSIVE - FURTHER INVESTIGATION REQUIRED"
    
    def _generate_recommendations(self, report: ValidationReport) -> None:
        """Generate validation recommendations"""
        # Critical issues
        critical_issues = [i for i in report.inconsistencies if i.severity == SeverityLevel.CRITICAL]
        if critical_issues:
            report.recommendations.append(
                f"URGENT: Investigate {len(critical_issues)} critical inconsistencies"
            )
            report.investigation_priorities.extend([
                i.description for i in critical_issues
            ])
        
        # Document issues
        if report.missing_documents:
            report.recommendations.append(
                f"Request missing documents: {', '.join(d.value for d in report.missing_documents)}"
            )
        
        if report.questionable_documents:
            report.recommendations.append(
                f"Verify authenticity of {len(report.questionable_documents)} recently-issued documents"
            )
        
        # Timeline issues
        if report.timeline_gaps:
            report.recommendations.append(
                f"Investigate {len(report.timeline_gaps)} unexplained gaps in biographical timeline"
            )
        
        # Digital footprint
        if report.digital_footprint_score < 0.5:
            report.recommendations.append(
                "Deep-dive social media analysis - digital footprint suspicious"
            )
        
        # Cover likelihood
        if report.cover_likelihood > 0.6:
            report.recommendations.append(
                "HIGH PROBABILITY COVER IDENTITY - recommend counterintelligence investigation"
            )
    
    def get_identity(self, identity_id: str) -> Optional[Identity]:
        """Get identity by ID"""
        return self.identities.get(identity_id)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get validator statistics"""
        return {
            "total_identities": len(self.identities),
            "validations_performed": self.validation_count,
            "identities_by_type": {
                itype.value: sum(1 for i in self.identities.values() if i.identity_type == itype)
                for itype in IdentityType
            }
        }


# Test and demonstration
if __name__ == "__main__":
    print("=" * 80)
    print("COVER IDENTITY VALIDATOR - Test Case")
    print("Legend Consistency Checking and Cover Detection")
    print("=" * 80)
    
    validator = CoverIdentityValidator()
    
    # Create suspicious cover identity
    suspect_identity = Identity(
        identity_id="suspect_001",
        full_name="John Anderson",
        date_of_birth=date(1985, 3, 15),
        place_of_birth="Chicago, IL",
        nationality="USA",
        current_location="Washington, DC",
        current_occupation="Consultant",
        identity_type=IdentityType.UNKNOWN
    )
    
    # Recently issued documents (red flag)
    suspect_identity.documents.append(Document(
        doc_id="passport_001",
        doc_type=DocumentType.PASSPORT,
        issuing_authority="US State Department",
        issue_date=date(2024, 1, 15),  # Very recent
        expiry_date=date(2034, 1, 15),
        document_number="123456789",
        full_name="John Anderson",
        date_of_birth=date(1985, 3, 15),
        place_of_birth="Chicago, IL"
    ))
    
    suspect_identity.documents.append(Document(
        doc_id="license_001",
        doc_type=DocumentType.DRIVERS_LICENSE,
        issuing_authority="DC DMV",
        issue_date=date(2024, 2, 1),  # Also recent
        expiry_date=date(2028, 2, 1),
        full_name="John Anderson"
    ))
    
    # Timeline with gaps
    suspect_identity.biographical_elements.append(BiographicalElement(
        element_id="edu_001",
        element_type="education",
        start_date=date(2003, 9, 1),
        end_date=date(2007, 5, 30),
        organization="State University",
        location="Illinois",
        position="BA Political Science",
        verifiable=True,
        verified=False
    ))
    
    # 5-year gap (suspicious)
    suspect_identity.biographical_elements.append(BiographicalElement(
        element_id="emp_001",
        element_type="employment",
        start_date=date(2012, 6, 1),  # Gap from 2007-2012
        end_date=date(2020, 12, 31),
        organization="ABC Consulting",
        location="New York",
        position="Senior Analyst",
        verifiable=True,
        verified=False
    ))
    
    suspect_identity.biographical_elements.append(BiographicalElement(
        element_id="emp_002",
        element_type="employment",
        start_date=date(2021, 1, 1),
        organization="Global Advisors LLC",
        location="Washington, DC",
        position="Principal Consultant",
        verifiable=True,
        verified=False
    ))
    
    # Suspicious digital footprint - all accounts very new
    suspect_identity.digital_footprints.append(DigitalFootprint(
        platform="LinkedIn",
        profile_url="linkedin.com/in/johnanderson",
        username="johnanderson",
        account_created=datetime(2024, 1, 1),  # Brand new
        post_count=15,
        follower_count=50,
        following_count=200
    ))
    
    suspect_identity.digital_footprints.append(DigitalFootprint(
        platform="Twitter",
        profile_url="twitter.com/janderson",
        username="janderson",
        account_created=datetime(2023, 12, 15),  # Also new
        post_count=8,
        follower_count=25,
        following_count=100
    ))
    
    validator.add_identity(suspect_identity)
    
    # Validate
    print("\n" + "=" * 80)
    print("IDENTITY VALIDATION REPORT")
    print("=" * 80)
    
    report = validator.validate_identity("suspect_001")
    
    print(f"\nSubject: {report.identity_name}")
    print(f"Identity ID: {report.identity_id}")
    print(f"Validation Date: {report.validation_date.strftime('%Y-%m-%d %H:%M:%S')}")
    
    print(f"\n{'=' * 80}")
    print("ASSESSMENT SCORES")
    print(f"{'=' * 80}")
    print(f"Overall Authenticity: {report.overall_authenticity:.0%}")
    print(f"Cover Likelihood: {report.cover_likelihood:.0%}")
    print(f"Risk Level: {report.risk_level.value.upper()}")
    print(f"\nVERDICT: {report.verdict}")
    
    print(f"\n{'=' * 80}")
    print("INCONSISTENCIES DETECTED")
    print(f"{'=' * 80}")
    print(f"Total: {len(report.inconsistencies)}")
    
    by_severity = {}
    for inc in report.inconsistencies:
        if inc.severity not in by_severity:
            by_severity[inc.severity] = []
        by_severity[inc.severity].append(inc)
    
    for severity in [SeverityLevel.CRITICAL, SeverityLevel.HIGH, SeverityLevel.MEDIUM, SeverityLevel.LOW]:
        if severity in by_severity:
            print(f"\n[{severity.value.upper()}] ({len(by_severity[severity])} issues)")
            for inc in by_severity[severity]:
                print(f"  • {inc.description}")
                print(f"    Type: {inc.inconsistency_type.value}")
                print(f"    Risk: {inc.operational_risk:.0%}")
                if inc.evidence:
                    print(f"    Evidence: {inc.evidence[0]}")
                if inc.exposes_cover:
                    print(f"    ⚠️  EXPOSES COVER")
    
    print(f"\n{'=' * 80}")
    print("TIMELINE ANALYSIS")
    print(f"{'=' * 80}")
    
    if report.timeline_gaps:
        print(f"Unexplained Gaps: {len(report.timeline_gaps)}")
        for start, end, desc in report.timeline_gaps:
            print(f"  • {start} to {end}: {desc}")
    else:
        print("No significant timeline gaps")
    
    if report.timeline_overlaps:
        print(f"\nOverlapping Activities: {len(report.timeline_overlaps)}")
        for elem1, elem2, desc in report.timeline_overlaps:
            print(f"  • {desc}")
    
    print(f"\n{'=' * 80}")
    print("DOCUMENT ANALYSIS")
    print(f"{'=' * 80}")
    
    if report.missing_documents:
        print(f"Missing Documents: {', '.join(d.value for d in report.missing_documents)}")
    
    if report.questionable_documents:
        print(f"Questionable Documents: {len(report.questionable_documents)}")
        for doc_id in report.questionable_documents:
            print(f"  • {doc_id}")
    
    print(f"\n{'=' * 80}")
    print("DIGITAL FOOTPRINT ANALYSIS")
    print(f"{'=' * 80}")
    print(f"Digital Footprint Score: {report.digital_footprint_score:.0%}")
    print(f"Account Age Issues: {report.account_age_issues}")
    
    for footprint in suspect_identity.digital_footprints:
        if footprint.suspicious_patterns:
            print(f"\n{footprint.platform}:")
            for pattern in footprint.suspicious_patterns:
                print(f"  ⚠️  {pattern}")
    
    print(f"\n{'=' * 80}")
    print("RECOMMENDATIONS")
    print(f"{'=' * 80}")
    
    for i, rec in enumerate(report.recommendations, 1):
        print(f"{i}. {rec}")
    
    if report.investigation_priorities:
        print(f"\nInvestigation Priorities:")
        for priority in report.investigation_priorities:
            print(f"  • {priority}")
    
    print("\n" + "=" * 80)
    print("VALIDATOR STATISTICS")
    print("=" * 80)
    
    stats = validator.get_statistics()
    for key, value in stats.items():
        if isinstance(value, dict):
            print(f"{key.replace('_', ' ').title()}:")
            for k, v in value.items():
                print(f"  {k}: {v}")
        else:
            print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n✅ Cover Identity Validator: OPERATIONAL")
