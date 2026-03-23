"""
Insider Threat Behavioral Monitor
==================================

Advanced insider threat detection based on MI5 counterintelligence methods.
Monitors behavioral anomalies, access patterns, and risk indicators.

Applications:
- Employee behavior monitoring
- Anomaly detection from baseline
- Early warning system for insider threats
- OSINT social media behavior analysis
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Set, Tuple
from enum import Enum
import statistics


class ThreatCategory(Enum):
    """Insider threat categories"""
    ESPIONAGE = "espionage"  # Foreign intelligence
    SABOTAGE = "sabotage"  # Intentional damage
    THEFT = "theft"  # IP/data theft
    FRAUD = "fraud"  # Financial crime
    UNAUTHORIZED_DISCLOSURE = "unauthorized_disclosure"  # Leaks
    WORKPLACE_VIOLENCE = "workplace_violence"  # Physical threat
    SUBVERSION = "subversion"  # Undermining organization


class BehavioralIndicator(Enum):
    """Behavioral warning signs"""
    # Work patterns
    UNUSUAL_HOURS = "unusual_hours"
    INCREASED_ABSENCES = "increased_absences"
    PERFORMANCE_DECLINE = "performance_decline"
    
    # Access patterns
    EXCESSIVE_ACCESS = "excessive_access"
    UNAUTHORIZED_ACCESS_ATTEMPTS = "unauthorized_access_attempts"
    DATA_HOARDING = "data_hoarding"
    
    # Financial
    FINANCIAL_STRESS = "financial_stress"
    UNEXPLAINED_WEALTH = "unexplained_wealth"
    
    # Personal
    SUBSTANCE_ABUSE = "substance_abuse"
    RELATIONSHIP_PROBLEMS = "relationship_problems"
    MENTAL_HEALTH_DECLINE = "mental_health_decline"
    
    # Loyalty
    DISGRUNTLEMENT = "disgruntlement"
    POLICY_VIOLATIONS = "policy_violations"
    FOREIGN_TRAVEL = "foreign_travel"
    FOREIGN_CONTACTS = "foreign_contacts"
    
    # Security
    SECURITY_VIOLATIONS = "security_violations"
    CIRCUMVENTING_CONTROLS = "circumventing_controls"
    REMOVABLE_MEDIA_USE = "removable_media_use"
    
    # Infiltrator/Undercover indicators (from Security Culture PDF)
    EXCESSIVE_QUESTIONING = "excessive_questioning"  # Information seeking
    PROVOCATEUR_BEHAVIOR = "provocateur_behavior"  # Encouraging illegal acts
    BACKGROUND_INCONSISTENCIES = "background_inconsistencies"  # Vague history
    SUDDEN_APPEARANCE = "sudden_appearance"  # No verifiable introduction
    RECORDING_ATTEMPTS = "recording_attempts"  # Unusual documentation
    ISOLATION_TACTICS = "isolation_tactics"  # 1-on-1 meeting pushing
    TRUST_VIOLATIONS = "trust_violations"  # Caught lying
    ACTIONABLE_INTELLIGENCE_SEEKING = "actionable_intelligence_seeking"  # Names/dates/locations
    TOO_AVAILABLE = "too_available"  # Always free/present
    FINANCIAL_ANOMALIES = "financial_anomalies"  # Resources inconsistent with situation
    OPSEC_RESISTANCE = "opsec_resistance"  # Resists security measures


class RiskLevel(Enum):
    """Risk assessment levels"""
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    ELEVATED = "elevated"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class AccessEvent:
    """System/facility access event"""
    event_id: str
    timestamp: datetime
    
    # Access details
    user_id: str
    resource_accessed: str
    resource_classification: str = "unclassified"
    
    # Context
    access_type: str = "read"  # read, write, delete, copy
    location: str = ""
    after_hours: bool = False
    
    # Authorization
    authorized: bool = True
    need_to_know: bool = True
    
    # Behavior
    download_size_mb: float = 0.0
    duration_minutes: int = 0


@dataclass
class BehavioralEvent:
    """Behavioral observation"""
    event_id: str
    timestamp: datetime
    user_id: str
    
    # Behavior
    indicator_type: BehavioralIndicator
    description: str = ""
    
    # Severity
    severity: str = "low"  # low, medium, high
    
    # Source
    reported_by: str = ""  # supervisor, security, automated


@dataclass
class CommunicationEvent:
    """Communication monitoring event"""
    event_id: str
    timestamp: datetime
    user_id: str
    
    # Communication
    comm_type: str = "email"  # email, chat, phone
    recipient: str = ""
    external: bool = False
    
    # Content flags
    sensitive_keywords: List[str] = field(default_factory=list)
    attachment_count: int = 0
    attachment_size_mb: float = 0.0
    
    # Risk indicators
    encrypted: bool = False
    personal_account: bool = False
    foreign_contact: bool = False


@dataclass
class Employee:
    """Employee profile for monitoring"""
    employee_id: str
    name: str
    
    # Position
    department: str = ""
    position: str = ""
    clearance_level: str = ""
    
    # Baseline behavior
    baseline_established: bool = False
    baseline_hours_per_week: float = 40.0
    baseline_accesses_per_day: float = 0.0
    baseline_data_download_mb_per_week: float = 0.0
    
    # Current status
    employment_status: str = "active"  # active, resigning, terminated
    days_until_departure: int = 0
    
    # Risk factors
    financial_stress: bool = False
    performance_issues: bool = False
    disciplinary_actions: int = 0
    security_violations: int = 0
    
    # Foreign contacts
    foreign_contacts_disclosed: int = 0
    foreign_travel_disclosed: int = 0


@dataclass
class ThreatAssessment:
    """Insider threat assessment"""
    assessment_id: str
    assessment_date: datetime
    
    # Subject
    employee_id: str
    employee_name: str
    
    # Risk scoring
    overall_risk_level: RiskLevel = RiskLevel.MINIMAL
    risk_score: float = 0.0  # 0-100
    
    # Category assessment
    espionage_risk: float = 0.0  # 0-1
    sabotage_risk: float = 0.0
    theft_risk: float = 0.0
    disclosure_risk: float = 0.0
    
    # Indicator counts
    behavioral_indicators: int = 0
    access_anomalies: int = 0
    communication_flags: int = 0
    
    # Critical findings
    critical_indicators: List[str] = field(default_factory=list)
    
    # Anomalies detected
    after_hours_access_count: int = 0
    unauthorized_access_attempts: int = 0
    excessive_downloads_mb: float = 0.0
    foreign_communications: int = 0
    
    # Behavioral changes
    behavior_deviation_score: float = 0.0  # Standard deviations from baseline
    
    # Recommendations
    monitoring_level: str = "standard"  # standard, enhanced, intensive
    recommended_actions: List[str] = field(default_factory=list)
    
    # Summary
    assessment_summary: str = ""


class InsiderThreatMonitor:
    """
    Insider Threat Behavioral Monitor
    
    Monitors employees for insider threat indicators using:
    - Behavioral baseline establishment
    - Anomaly detection
    - Access pattern analysis
    - Communication monitoring
    - Risk scoring and assessment
    
    OSINT Applications:
    - Social media behavior monitoring
    - Public activity pattern changes
    - Online persona analysis
    - Digital footprint anomalies
    """
    
    # Thresholds
    HIGH_RISK_THRESHOLD = 70  # Risk score
    ELEVATED_RISK_THRESHOLD = 50
    ANOMALY_THRESHOLD = 2.0  # Standard deviations
    CRITICAL_INDICATOR_THRESHOLD = 3
    
    # Weights for risk calculation
    INDICATOR_WEIGHTS = {
        BehavioralIndicator.UNAUTHORIZED_ACCESS_ATTEMPTS: 20,
        BehavioralIndicator.DATA_HOARDING: 15,
        BehavioralIndicator.FOREIGN_CONTACTS: 15,
        BehavioralIndicator.SECURITY_VIOLATIONS: 12,
        BehavioralIndicator.CIRCUMVENTING_CONTROLS: 18,
        BehavioralIndicator.FINANCIAL_STRESS: 8,
        BehavioralIndicator.DISGRUNTLEMENT: 10
    }
    
    def __init__(self):
        self.employees: Dict[str, Employee] = {}
        self.access_events: List[AccessEvent] = []
        self.behavioral_events: List[BehavioralEvent] = []
        self.communication_events: List[CommunicationEvent] = []
        self.assessments: Dict[str, ThreatAssessment] = {}
        self.assessment_count = 0
    
    def add_employee(self, employee: Employee) -> None:
        """Add employee for monitoring"""
        self.employees[employee.employee_id] = employee
    
    def log_access_event(self, event: AccessEvent) -> None:
        """Log access event"""
        self.access_events.append(event)
    
    def log_behavioral_event(self, event: BehavioralEvent) -> None:
        """Log behavioral observation"""
        self.behavioral_events.append(event)
    
    def log_communication_event(self, event: CommunicationEvent) -> None:
        """Log communication event"""
        self.communication_events.append(event)
    
    def assess_threat(
        self,
        employee_id: str,
        assessment_id: str = "assess_001"
    ) -> ThreatAssessment:
        """
        Assess insider threat risk for employee.
        
        Args:
            employee_id: Employee to assess
            assessment_id: Unique assessment identifier
            
        Returns:
            ThreatAssessment with risk scoring
        """
        self.assessment_count += 1
        
        employee = self.employees.get(employee_id)
        if not employee:
            raise ValueError(f"Employee {employee_id} not found")
        
        assessment = ThreatAssessment(
            assessment_id=assessment_id,
            assessment_date=datetime.now(),
            employee_id=employee_id,
            employee_name=employee.name
        )
        
        # Analyze access patterns
        self._analyze_access_patterns(employee, assessment)
        
        # Analyze behavioral indicators
        self._analyze_behavioral_indicators(employee, assessment)
        
        # Analyze communications
        self._analyze_communications(employee, assessment)
        
        # Calculate risk scores
        self._calculate_risk_scores(employee, assessment)
        
        # Generate recommendations
        self._generate_recommendations(employee, assessment)
        
        self.assessments[assessment_id] = assessment
        
        return assessment
    
    def _analyze_access_patterns(
        self,
        employee: Employee,
        assessment: ThreatAssessment
    ) -> None:
        """Analyze access patterns for anomalies"""
        # Get employee's access events
        employee_accesses = [e for e in self.access_events 
                           if e.user_id == employee.employee_id]
        
        if not employee_accesses:
            return
        
        # After-hours access
        assessment.after_hours_access_count = sum(
            1 for e in employee_accesses if e.after_hours
        )
        
        # Unauthorized attempts
        assessment.unauthorized_access_attempts = sum(
            1 for e in employee_accesses if not e.authorized
        )
        
        # Download volume
        total_downloads = sum(e.download_size_mb for e in employee_accesses)
        assessment.excessive_downloads_mb = total_downloads
        
        # Check against baseline
        if employee.baseline_established:
            # Access frequency anomaly
            accesses_per_day = len(employee_accesses) / 30  # Assuming 30-day window
            if employee.baseline_accesses_per_day > 0:
                access_deviation = abs(accesses_per_day - employee.baseline_accesses_per_day) / employee.baseline_accesses_per_day
                if access_deviation > self.ANOMALY_THRESHOLD:
                    assessment.access_anomalies += 1
                    assessment.critical_indicators.append(
                        f"Access frequency {access_deviation:.1f}x baseline"
                    )
            
            # Download volume anomaly
            if employee.baseline_data_download_mb_per_week > 0:
                download_deviation = total_downloads / (employee.baseline_data_download_mb_per_week * 4)
                if download_deviation > self.ANOMALY_THRESHOLD:
                    assessment.access_anomalies += 1
                    assessment.critical_indicators.append(
                        f"Download volume {download_deviation:.1f}x baseline ({total_downloads:.1f}MB)"
                    )
        
        # Critical indicators
        if assessment.after_hours_access_count > 10:
            assessment.critical_indicators.append(
                f"{assessment.after_hours_access_count} after-hours accesses"
            )
        
        if assessment.unauthorized_access_attempts > 0:
            assessment.critical_indicators.append(
                f"{assessment.unauthorized_access_attempts} unauthorized access attempts"
            )
    
    def _analyze_behavioral_indicators(
        self,
        employee: Employee,
        assessment: ThreatAssessment
    ) -> None:
        """Analyze behavioral indicators"""
        # Get employee's behavioral events
        employee_behaviors = [e for e in self.behavioral_events 
                            if e.user_id == employee.employee_id]
        
        assessment.behavioral_indicators = len(employee_behaviors)
        
        # Count by severity
        high_severity = [e for e in employee_behaviors if e.severity == "high"]
        
        for event in high_severity:
            assessment.critical_indicators.append(
                f"{event.indicator_type.value}: {event.description}"
            )
    
    def _analyze_communications(
        self,
        employee: Employee,
        assessment: ThreatAssessment
    ) -> None:
        """Analyze communication patterns"""
        # Get employee's communications
        employee_comms = [e for e in self.communication_events 
                         if e.user_id == employee.employee_id]
        
        # Foreign communications
        assessment.foreign_communications = sum(
            1 for e in employee_comms if e.foreign_contact
        )
        
        # Communication flags
        for comm in employee_comms:
            if comm.sensitive_keywords:
                assessment.communication_flags += 1
            
            if comm.personal_account and comm.attachment_count > 0:
                assessment.communication_flags += 1
                assessment.critical_indicators.append(
                    f"Sensitive data sent to personal account ({comm.attachment_size_mb:.1f}MB)"
                )
        
        if assessment.foreign_communications > 5:
            assessment.critical_indicators.append(
                f"{assessment.foreign_communications} communications with foreign contacts"
            )
    
    def _calculate_risk_scores(
        self,
        employee: Employee,
        assessment: ThreatAssessment
    ) -> None:
        """Calculate risk scores"""
        risk_score = 0.0
        
        # Behavioral indicators (weighted)
        for event in self.behavioral_events:
            if event.user_id == employee.employee_id:
                weight = self.INDICATOR_WEIGHTS.get(event.indicator_type, 5)
                if event.severity == "high":
                    risk_score += weight
                elif event.severity == "medium":
                    risk_score += weight * 0.6
                else:
                    risk_score += weight * 0.3
        
        # Access anomalies
        risk_score += assessment.access_anomalies * 10
        risk_score += assessment.unauthorized_access_attempts * 15
        risk_score += min(20, assessment.after_hours_access_count * 2)
        
        # Communication flags
        risk_score += assessment.communication_flags * 5
        risk_score += assessment.foreign_communications * 3
        
        # Employee status
        if employee.days_until_departure > 0 and employee.days_until_departure <= 30:
            risk_score += 15  # Elevated risk during resignation period
        
        if employee.disciplinary_actions > 0:
            risk_score += employee.disciplinary_actions * 8
        
        if employee.security_violations > 0:
            risk_score += employee.security_violations * 12
        
        # Clamp to 0-100
        assessment.risk_score = min(100, risk_score)
        
        # Determine risk level
        if assessment.risk_score >= self.HIGH_RISK_THRESHOLD:
            assessment.overall_risk_level = RiskLevel.CRITICAL
        elif assessment.risk_score >= self.ELEVATED_RISK_THRESHOLD:
            assessment.overall_risk_level = RiskLevel.ELEVATED
        elif assessment.risk_score >= 30:
            assessment.overall_risk_level = RiskLevel.MODERATE
        else:
            assessment.overall_risk_level = RiskLevel.LOW
        
        # Category-specific risks
        assessment.espionage_risk = min(1.0, (assessment.foreign_communications * 0.15 + 
                                             (employee.foreign_contacts_disclosed * 0.1)))
        
        assessment.theft_risk = min(1.0, assessment.excessive_downloads_mb / 1000)
        
        assessment.disclosure_risk = min(1.0, assessment.communication_flags * 0.2)
        
        assessment.sabotage_risk = min(1.0, employee.disciplinary_actions * 0.25)
    
    def _generate_recommendations(
        self,
        employee: Employee,
        assessment: ThreatAssessment
    ) -> None:
        """Generate monitoring recommendations"""
        # Monitoring level
        if assessment.overall_risk_level in [RiskLevel.CRITICAL, RiskLevel.HIGH]:
            assessment.monitoring_level = "intensive"
        elif assessment.overall_risk_level == RiskLevel.ELEVATED:
            assessment.monitoring_level = "enhanced"
        else:
            assessment.monitoring_level = "standard"
        
        # Specific recommendations
        if assessment.unauthorized_access_attempts > 0:
            assessment.recommended_actions.append(
                "🚨 IMMEDIATE: Investigate unauthorized access attempts"
            )
        
        if assessment.excessive_downloads_mb > 500:
            assessment.recommended_actions.append(
                f"⚠️ Review {assessment.excessive_downloads_mb:.0f}MB data downloads for justification"
            )
        
        if assessment.foreign_communications > 5:
            assessment.recommended_actions.append(
                "⚠️ Verify all foreign contacts are properly disclosed"
            )
        
        if assessment.after_hours_access_count > 10:
            assessment.recommended_actions.append(
                "Review after-hours access patterns for business justification"
            )
        
        if employee.days_until_departure > 0 and employee.days_until_departure <= 30:
            assessment.recommended_actions.append(
                f"🚨 Enhanced monitoring during {employee.days_until_departure}-day notice period"
            )
            assessment.recommended_actions.append(
                "Restrict access to non-essential systems"
            )
        
        if len(assessment.critical_indicators) >= self.CRITICAL_INDICATOR_THRESHOLD:
            assessment.recommended_actions.append(
                "🚨 CRITICAL: Initiate formal counterintelligence investigation"
            )
        
        # Summary
        if assessment.overall_risk_level == RiskLevel.CRITICAL:
            assessment.assessment_summary = (
                f"CRITICAL THREAT ({assessment.risk_score:.0f}/100 risk score) - "
                f"{len(assessment.critical_indicators)} critical indicators detected. "
                f"Espionage risk: {assessment.espionage_risk:.0%}, "
                f"Data theft risk: {assessment.theft_risk:.0%}. "
                "IMMEDIATE ACTION REQUIRED."
            )
        elif assessment.overall_risk_level in [RiskLevel.ELEVATED, RiskLevel.HIGH]:
            assessment.assessment_summary = (
                f"ELEVATED THREAT ({assessment.risk_score:.0f}/100 risk score) - "
                f"{assessment.behavioral_indicators} behavioral indicators, "
                f"{assessment.access_anomalies} access anomalies. "
                "Enhanced monitoring recommended."
            )
        else:
            assessment.assessment_summary = (
                f"LOW/MODERATE RISK ({assessment.risk_score:.0f}/100 risk score) - "
                "Standard monitoring appropriate. "
                f"{len(assessment.critical_indicators)} items require review."
            )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get monitor statistics"""
        return {
            "total_employees": len(self.employees),
            "access_events_logged": len(self.access_events),
            "behavioral_events_logged": len(self.behavioral_events),
            "communication_events_logged": len(self.communication_events),
            "assessments_performed": self.assessment_count,
            "critical_threats": sum(1 for a in self.assessments.values() 
                                   if a.overall_risk_level == RiskLevel.CRITICAL),
            "elevated_threats": sum(1 for a in self.assessments.values() 
                                   if a.overall_risk_level == RiskLevel.ELEVATED)
        }


# Test and demonstration
if __name__ == "__main__":
    print("=" * 80)
    print("INSIDER THREAT BEHAVIORAL MONITOR - Test Cases")
    print("Anomaly Detection and Risk Assessment")
    print("=" * 80)
    
    monitor = InsiderThreatMonitor()
    
    # Test Case 1: Low-risk employee
    normal_employee = Employee(
        employee_id="emp_001",
        name="Alice Thompson",
        department="Engineering",
        position="Software Engineer",
        clearance_level="SECRET",
        baseline_established=True,
        baseline_hours_per_week=40.0,
        baseline_accesses_per_day=15.0,
        baseline_data_download_mb_per_week=50.0,
        employment_status="active"
    )
    monitor.add_employee(normal_employee)
    
    # Normal access patterns
    for i in range(10):
        monitor.log_access_event(AccessEvent(
            event_id=f"access_{i}",
            timestamp=datetime.now() - timedelta(days=i),
            user_id="emp_001",
            resource_accessed="source_code_repo",
            access_type="read",
            download_size_mb=5.0
        ))
    
    # Test Case 2: High-risk insider (data exfiltration)
    threat_employee = Employee(
        employee_id="emp_002",
        name="Robert Chen",
        department="Research",
        position="Senior Scientist",
        clearance_level="TOP SECRET",
        baseline_established=True,
        baseline_hours_per_week=40.0,
        baseline_accesses_per_day=20.0,
        baseline_data_download_mb_per_week=100.0,
        employment_status="resigning",
        days_until_departure=14,
        disciplinary_actions=1,
        security_violations=2
    )
    monitor.add_employee(threat_employee)
    
    # Suspicious access patterns
    for i in range(25):
        monitor.log_access_event(AccessEvent(
            event_id=f"access_threat_{i}",
            timestamp=datetime.now() - timedelta(hours=i),
            user_id="emp_002",
            resource_accessed="classified_research_data",
            resource_classification="TOP SECRET",
            access_type="copy",
            download_size_mb=50.0,
            after_hours=True if i % 2 == 0 else False
        ))
    
    # Unauthorized access attempts
    monitor.log_access_event(AccessEvent(
        event_id="access_unauth_1",
        timestamp=datetime.now(),
        user_id="emp_002",
        resource_accessed="hr_database",
        authorized=False,
        need_to_know=False
    ))
    
    # Behavioral indicators
    monitor.log_behavioral_event(BehavioralEvent(
        event_id="behavior_001",
        timestamp=datetime.now() - timedelta(days=7),
        user_id="emp_002",
        indicator_type=BehavioralIndicator.DISGRUNTLEMENT,
        description="Verbal complaints about company, negative attitude",
        severity="high",
        reported_by="supervisor"
    ))
    
    monitor.log_behavioral_event(BehavioralEvent(
        event_id="behavior_002",
        timestamp=datetime.now() - timedelta(days=3),
        user_id="emp_002",
        indicator_type=BehavioralIndicator.DATA_HOARDING,
        description="Downloading excessive amounts of data to USB drives",
        severity="high",
        reported_by="security"
    ))
    
    monitor.log_behavioral_event(BehavioralEvent(
        event_id="behavior_003",
        timestamp=datetime.now() - timedelta(days=1),
        user_id="emp_002",
        indicator_type=BehavioralIndicator.CIRCUMVENTING_CONTROLS,
        description="Attempt to disable DLP software",
        severity="high",
        reported_by="automated"
    ))
    
    # Suspicious communications
    monitor.log_communication_event(CommunicationEvent(
        event_id="comm_001",
        timestamp=datetime.now() - timedelta(days=2),
        user_id="emp_002",
        comm_type="email",
        recipient="competitor@example.com",
        external=True,
        sensitive_keywords=["proprietary", "research", "confidential"],
        attachment_count=3,
        attachment_size_mb=150.0
    ))
    
    monitor.log_communication_event(CommunicationEvent(
        event_id="comm_002",
        timestamp=datetime.now(),
        user_id="emp_002",
        comm_type="email",
        recipient="personal_gmail@example.com",
        personal_account=True,
        attachment_count=5,
        attachment_size_mb=250.0
    ))
    
    # Foreign contacts
    for i in range(8):
        monitor.log_communication_event(CommunicationEvent(
            event_id=f"comm_foreign_{i}",
            timestamp=datetime.now() - timedelta(days=i),
            user_id="emp_002",
            comm_type="email",
            recipient=f"contact_{i}@foreign.cn",
            foreign_contact=True,
            external=True
        ))
    
    # Analyze both employees
    print("\n" + "=" * 80)
    print("ASSESSMENT: Normal Employee (Alice Thompson)")
    print("=" * 80)
    
    assessment1 = monitor.assess_threat("emp_001")
    
    print(f"\nEmployee: {assessment1.employee_name}")
    print(f"Assessment Date: {assessment1.assessment_date.strftime('%Y-%m-%d %H:%M')}")
    
    print(f"\n{'=' * 80}")
    print("RISK ASSESSMENT")
    print(f"{'=' * 80}")
    print(f"Overall Risk Level: {assessment1.overall_risk_level.value.upper()}")
    print(f"Risk Score: {assessment1.risk_score:.0f}/100")
    
    print(f"\n{'=' * 80}")
    print("CATEGORY RISKS")
    print(f"{'=' * 80}")
    print(f"Espionage Risk: {assessment1.espionage_risk:.0%}")
    print(f"Data Theft Risk: {assessment1.theft_risk:.0%}")
    print(f"Disclosure Risk: {assessment1.disclosure_risk:.0%}")
    print(f"Sabotage Risk: {assessment1.sabotage_risk:.0%}")
    
    print(f"\n{'=' * 80}")
    print("INDICATORS & ANOMALIES")
    print(f"{'=' * 80}")
    print(f"Behavioral Indicators: {assessment1.behavioral_indicators}")
    print(f"Access Anomalies: {assessment1.access_anomalies}")
    print(f"Communication Flags: {assessment1.communication_flags}")
    
    print(f"\n{'=' * 80}")
    print("MONITORING LEVEL")
    print(f"{'=' * 80}")
    print(f"Recommended Level: {assessment1.monitoring_level.upper()}")
    
    print(f"\n{'=' * 80}")
    print("SUMMARY")
    print(f"{'=' * 80}")
    print(assessment1.assessment_summary)
    
    # High-risk insider
    print("\n\n" + "=" * 80)
    print("ASSESSMENT: High-Risk Insider (Robert Chen)")
    print("=" * 80)
    
    assessment2 = monitor.assess_threat("emp_002")
    
    print(f"\nEmployee: {assessment2.employee_name}")
    print(f"Days Until Departure: {threat_employee.days_until_departure}")
    
    print(f"\n{'=' * 80}")
    print("🚨 RISK ASSESSMENT")
    print(f"{'=' * 80}")
    print(f"Overall Risk Level: {assessment2.overall_risk_level.value.upper()} ⚠️")
    print(f"Risk Score: {assessment2.risk_score:.0f}/100")
    
    print(f"\n{'=' * 80}")
    print("CATEGORY RISKS")
    print(f"{'=' * 80}")
    print(f"Espionage Risk: {assessment2.espionage_risk:.0%} {'⚠️' if assessment2.espionage_risk > 0.5 else ''}")
    print(f"Data Theft Risk: {assessment2.theft_risk:.0%} {'⚠️' if assessment2.theft_risk > 0.5 else ''}")
    print(f"Disclosure Risk: {assessment2.disclosure_risk:.0%} {'⚠️' if assessment2.disclosure_risk > 0.5 else ''}")
    print(f"Sabotage Risk: {assessment2.sabotage_risk:.0%} {'⚠️' if assessment2.sabotage_risk > 0.5 else ''}")
    
    print(f"\n{'=' * 80}")
    print("INDICATORS & ANOMALIES")
    print(f"{'=' * 80}")
    print(f"Behavioral Indicators: {assessment2.behavioral_indicators} ⚠️")
    print(f"Access Anomalies: {assessment2.access_anomalies}")
    print(f"Communication Flags: {assessment2.communication_flags} ⚠️")
    print(f"After-Hours Access: {assessment2.after_hours_access_count} ⚠️")
    print(f"Unauthorized Attempts: {assessment2.unauthorized_access_attempts} 🚨")
    print(f"Excessive Downloads: {assessment2.excessive_downloads_mb:.0f}MB 🚨")
    print(f"Foreign Communications: {assessment2.foreign_communications} ⚠️")
    
    print(f"\n{'=' * 80}")
    print("🚨 CRITICAL INDICATORS")
    print(f"{'=' * 80}")
    print(f"Total: {len(assessment2.critical_indicators)}")
    
    if assessment2.critical_indicators:
        for indicator in assessment2.critical_indicators:
            print(f"  🚨 {indicator}")
    
    print(f"\n{'=' * 80}")
    print("MONITORING LEVEL")
    print(f"{'=' * 80}")
    print(f"Recommended Level: {assessment2.monitoring_level.upper()} 🚨")
    
    print(f"\n{'=' * 80}")
    print("RECOMMENDED ACTIONS")
    print(f"{'=' * 80}")
    
    for action in assessment2.recommended_actions:
        print(f"  • {action}")
    
    print(f"\n{'=' * 80}")
    print("SUMMARY")
    print(f"{'=' * 80}")
    print(assessment2.assessment_summary)
    
    # Statistics
    print("\n\n" + "=" * 80)
    print("MONITOR STATISTICS")
    print("=" * 80)
    
    stats = monitor.get_statistics()
    for key, value in stats.items():
        print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n✅ Insider Threat Behavioral Monitor: OPERATIONAL")
