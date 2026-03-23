"""
Insider Threat Detection & Analysis
====================================

Detection and analysis of insider threats, including malicious insiders,
negligent employees, and socially engineered insider attacks.

Based on: Erbschloe Chapter 7 (Socially Engineered Attacks by Insiders)

Insider Threat Types:
1. Malicious Insider: Intentional harm (theft, sabotage, espionage)
2. Negligent Insider: Unintentional risk (poor security practices)
3. Compromised Insider: Socially engineered/coerced employee
4. Third-Party Insider: Contractor/vendor with access

Key Indicators:
- Unauthorized access attempts
- Data exfiltration patterns
- Policy violations
- Behavioral anomalies
- After-hours access
- Privileged abuse
- Resignation indicators

National Insider Threat Task Force (NITTF) Guidelines:
- Establish insider threat programs
- User activity monitoring
- Access controls and least privilege
- Separation of duties
- Background checks and continuous evaluation
- Incident response procedures
"""

from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Optional, List, Dict, Set
import re


class InsiderType(Enum):
    """Types of insider threats."""
    MALICIOUS = "malicious"  # Intentional harm
    NEGLIGENT = "negligent"  # Careless behavior
    COMPROMISED = "compromised"  # Socially engineered
    THIRD_PARTY = "third_party"  # Contractor/vendor


class ThreatMotivation(Enum):
    """Motivations for insider attacks."""
    FINANCIAL_GAIN = "financial_gain"
    REVENGE = "revenge"  # Disgruntled employee
    ESPIONAGE = "espionage"  # Nation-state or competitor
    IDEOLOGY = "ideology"  # Political/religious beliefs
    COERCION = "coercion"  # Blackmail/threats
    EGO = "ego"  # Proving abilities
    NEGLIGENCE = "negligence"  # Unintentional


class AccessType(Enum):
    """Types of system/data access."""
    FILE_ACCESS = "file_access"
    DATABASE_QUERY = "database_query"
    EMAIL_ACCESS = "email_access"
    NETWORK_SHARE = "network_share"
    CLOUD_STORAGE = "cloud_storage"
    SOURCE_CODE = "source_code"
    ADMIN_PANEL = "admin_panel"
    PHYSICAL_ACCESS = "physical_access"


class DataClassification(Enum):
    """Data sensitivity levels."""
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    SECRET = "secret"
    TOP_SECRET = "top_secret"


@dataclass
class BehavioralIndicators:
    """Behavioral red flags for insider threats."""
    
    # Work patterns
    unusual_work_hours: bool = False
    remote_access_increase: bool = False
    after_hours_access: bool = False
    
    # Behavioral changes
    disgruntled_behavior: bool = False
    resignation_indicator: bool = False  # Job searching, resignation notice
    financial_stress: bool = False
    policy_violations: bool = False
    
    # Social engineering susceptibility
    reported_phishing_attempts: bool = False
    suspicious_contacts: bool = False
    foreign_travel: bool = False
    
    # Performance issues
    performance_decline: bool = False
    conflicts_with_management: bool = False
    disciplinary_actions: int = 0
    
    def get_behavioral_score(self) -> int:
        """Calculate behavioral risk score."""
        score = 0
        
        if self.unusual_work_hours:
            score += 10
        if self.remote_access_increase:
            score += 10
        if self.after_hours_access:
            score += 15
        if self.disgruntled_behavior:
            score += 20
        if self.resignation_indicator:
            score += 25
        if self.financial_stress:
            score += 15
        if self.policy_violations:
            score += 20
        if self.suspicious_contacts:
            score += 20
        if self.foreign_travel:
            score += 10
        
        score += self.disciplinary_actions * 10
        
        return min(score, 100)


@dataclass
class TechnicalIndicators:
    """Technical indicators of insider threat activity."""
    
    # Access patterns
    unauthorized_access_attempts: int = 0
    failed_login_attempts: int = 0
    privileged_account_abuse: bool = False
    lateral_movement: bool = False  # Moving between systems
    
    # Data handling
    large_data_downloads: bool = False
    data_exfiltration_detected: bool = False
    usb_device_usage: bool = False
    cloud_uploads: bool = False
    email_forwarding: bool = False
    
    # System activity
    log_deletion_attempts: bool = False
    security_tool_disabling: bool = False
    encryption_tool_installation: bool = False
    anonymous_proxy_usage: bool = False
    
    # Network activity
    unusual_network_traffic: bool = False
    connection_to_competitors: bool = False
    tor_vpn_usage: bool = False
    
    bytes_exfiltrated: int = 0
    files_accessed: int = 0
    
    def get_technical_score(self) -> int:
        """Calculate technical risk score."""
        score = 0
        
        # Critical indicators
        if self.data_exfiltration_detected:
            score += 40
        if self.privileged_account_abuse:
            score += 30
        if self.log_deletion_attempts:
            score += 25
        if self.security_tool_disabling:
            score += 25
        
        # Significant indicators
        if self.large_data_downloads:
            score += 20
        if self.unauthorized_access_attempts > 5:
            score += 20
        if self.lateral_movement:
            score += 15
        if self.usb_device_usage:
            score += 15
        if self.cloud_uploads:
            score += 15
        if self.email_forwarding:
            score += 20
        
        # Moderate indicators
        if self.encryption_tool_installation:
            score += 10
        if self.anonymous_proxy_usage:
            score += 15
        if self.connection_to_competitors:
            score += 25
        
        return min(score, 100)


@dataclass
class AccessEvent:
    """Individual access event record."""
    timestamp: datetime
    user_id: str
    access_type: AccessType
    resource: str  # File path, database, system name
    classification: DataClassification
    action: str  # "read", "write", "delete", "copy"
    
    # Context
    source_ip: str = ""
    device_id: str = ""
    location: str = ""
    business_justification: str = ""
    
    # Flags
    after_hours: bool = False
    unusual_location: bool = False
    unauthorized: bool = False
    
    size_bytes: int = 0


@dataclass
class InsiderProfile:
    """Employee/contractor profile for threat assessment."""
    user_id: str
    full_name: str
    department: str
    role: str
    hire_date: datetime
    
    # Access rights
    clearance_level: DataClassification = DataClassification.INTERNAL
    privileged_access: bool = False
    admin_rights: bool = False
    
    # Employment status
    is_contractor: bool = False
    resignation_date: Optional[datetime] = None
    termination_planned: bool = False
    
    # Background
    background_check_date: Optional[datetime] = None
    security_training_date: Optional[datetime] = None
    
    # Risk factors
    behavioral_indicators: BehavioralIndicators = field(default_factory=BehavioralIndicators)
    technical_indicators: TechnicalIndicators = field(default_factory=TechnicalIndicators)
    
    # Activity tracking
    access_events: List[AccessEvent] = field(default_factory=list)
    policy_violations: List[str] = field(default_factory=list)
    
    # Assessment
    overall_risk_score: int = 0
    threat_level: str = "unknown"
    insider_type: Optional[InsiderType] = None
    likely_motivation: Optional[ThreatMotivation] = None


@dataclass
class InsiderIncident:
    """Documented insider threat incident."""
    incident_id: str
    user_id: str
    detected_datetime: datetime
    insider_type: InsiderType
    motivation: ThreatMotivation
    
    # Incident details
    description: str
    affected_systems: List[str] = field(default_factory=list)
    compromised_data: List[str] = field(default_factory=list)
    
    # Impact
    data_stolen_gb: float = 0.0
    systems_compromised: int = 0
    financial_impact: float = 0.0
    
    # Response
    detected_by: str = ""  # "DLP", "SIEM", "Manager", "Audit"
    containment_actions: List[str] = field(default_factory=list)
    law_enforcement_notified: bool = False
    
    # Resolution
    resolved: bool = False
    resolution_date: Optional[datetime] = None
    lessons_learned: str = ""


class InsiderThreatAnalyzer:
    """
    Insider threat detection and analysis engine.
    
    Implements National Insider Threat Task Force (NITTF) guidelines
    for detecting malicious, negligent, and compromised insiders.
    
    Key capabilities:
    - Behavioral analysis (work patterns, resignation indicators)
    - Technical analysis (data exfiltration, unauthorized access)
    - Risk scoring and threat classification
    - Incident detection and response
    """
    
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.profiles: Dict[str, InsiderProfile] = {}
        self.incidents: List[InsiderIncident] = []
        
        # Thresholds
        self.high_risk_threshold = 70
        self.medium_risk_threshold = 40
        
    def create_profile(
        self,
        user_id: str,
        full_name: str,
        department: str,
        role: str,
        hire_date: datetime,
        clearance_level: DataClassification = DataClassification.INTERNAL,
        is_contractor: bool = False
    ) -> InsiderProfile:
        """Create employee/contractor profile for monitoring."""
        profile = InsiderProfile(
            user_id=user_id,
            full_name=full_name,
            department=department,
            role=role,
            hire_date=hire_date,
            clearance_level=clearance_level,
            is_contractor=is_contractor
        )
        
        self.profiles[user_id] = profile
        return profile
    
    def record_access_event(
        self,
        user_id: str,
        timestamp: datetime,
        access_type: AccessType,
        resource: str,
        classification: DataClassification,
        action: str,
        source_ip: str = "",
        size_bytes: int = 0
    ) -> AccessEvent:
        """Record user access event for analysis."""
        if user_id not in self.profiles:
            raise ValueError(f"Unknown user: {user_id}")
        
        # Check if after hours (before 7 AM or after 7 PM)
        after_hours = timestamp.hour < 7 or timestamp.hour >= 19
        
        # Check if unauthorized (accessing above clearance)
        profile = self.profiles[user_id]
        unauthorized = classification.value > profile.clearance_level.value
        
        event = AccessEvent(
            timestamp=timestamp,
            user_id=user_id,
            access_type=access_type,
            resource=resource,
            classification=classification,
            action=action,
            source_ip=source_ip,
            after_hours=after_hours,
            unauthorized=unauthorized,
            size_bytes=size_bytes
        )
        
        profile.access_events.append(event)
        
        # Update technical indicators
        if unauthorized:
            profile.technical_indicators.unauthorized_access_attempts += 1
        
        if after_hours:
            profile.behavioral_indicators.after_hours_access = True
        
        if size_bytes > 100_000_000:  # > 100 MB
            profile.technical_indicators.large_data_downloads = True
        
        if access_type == AccessType.CLOUD_STORAGE and action == "upload":
            profile.technical_indicators.cloud_uploads = True
        
        return event
    
    def analyze_insider_threat(
        self,
        user_id: str,
        analysis_window_days: int = 30
    ) -> InsiderProfile:
        """
        Comprehensive insider threat analysis.
        
        Analyzes behavioral and technical indicators to assess
        insider threat risk level.
        """
        if user_id not in self.profiles:
            raise ValueError(f"Unknown user: {user_id}")
        
        profile = self.profiles[user_id]
        
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"INSIDER THREAT ANALYSIS")
            print(f"{'='*80}")
            print(f"\nUser: {profile.full_name} ({user_id})")
            print(f"Department: {profile.department}")
            print(f"Role: {profile.role}")
            print(f"Clearance: {profile.clearance_level.value.upper()}")
            print(f"Type: {'Contractor' if profile.is_contractor else 'Employee'}")
        
        # Calculate scores
        behavioral_score = profile.behavioral_indicators.get_behavioral_score()
        technical_score = profile.technical_indicators.get_technical_score()
        
        # Weighted overall score (60% technical, 40% behavioral)
        overall_score = int(technical_score * 0.6 + behavioral_score * 0.4)
        profile.overall_risk_score = overall_score
        
        # Determine threat level
        if overall_score >= self.high_risk_threshold:
            profile.threat_level = "critical"
        elif overall_score >= self.medium_risk_threshold:
            profile.threat_level = "high"
        elif overall_score >= 20:
            profile.threat_level = "medium"
        else:
            profile.threat_level = "low"
        
        # Classify insider type
        if profile.technical_indicators.data_exfiltration_detected:
            profile.insider_type = InsiderType.MALICIOUS
        elif profile.behavioral_indicators.suspicious_contacts:
            profile.insider_type = InsiderType.COMPROMISED
        elif profile.behavioral_indicators.policy_violations:
            profile.insider_type = InsiderType.NEGLIGENT
        elif profile.is_contractor:
            profile.insider_type = InsiderType.THIRD_PARTY
        
        # Determine likely motivation
        if profile.behavioral_indicators.disgruntled_behavior:
            profile.likely_motivation = ThreatMotivation.REVENGE
        elif profile.behavioral_indicators.financial_stress:
            profile.likely_motivation = ThreatMotivation.FINANCIAL_GAIN
        elif profile.technical_indicators.connection_to_competitors:
            profile.likely_motivation = ThreatMotivation.ESPIONAGE
        elif profile.behavioral_indicators.suspicious_contacts:
            profile.likely_motivation = ThreatMotivation.COERCION
        
        # Analyze access patterns
        recent_cutoff = datetime.now() - timedelta(days=analysis_window_days)
        recent_events = [e for e in profile.access_events if e.timestamp >= recent_cutoff]
        
        unauthorized_count = sum(1 for e in recent_events if e.unauthorized)
        after_hours_count = sum(1 for e in recent_events if e.after_hours)
        total_bytes = sum(e.size_bytes for e in recent_events)
        
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"RISK ASSESSMENT")
            print(f"{'='*80}")
            print(f"\nBehavioral Risk Score: {behavioral_score}/100")
            print(f"Technical Risk Score: {technical_score}/100")
            print(f"Overall Risk Score: {overall_score}/100")
            print(f"Threat Level: {profile.threat_level.upper()}")
            
            if profile.insider_type:
                print(f"Insider Type: {profile.insider_type.value.upper().replace('_', ' ')}")
            if profile.likely_motivation:
                print(f"Likely Motivation: {profile.likely_motivation.value.upper().replace('_', ' ')}")
            
            print(f"\n{'='*80}")
            print(f"ACTIVITY SUMMARY (Last {analysis_window_days} days)")
            print(f"{'='*80}")
            print(f"\nTotal Access Events: {len(recent_events)}")
            print(f"Unauthorized Attempts: {unauthorized_count}")
            print(f"After-Hours Access: {after_hours_count}")
            print(f"Total Data Accessed: {total_bytes / 1_000_000:.1f} MB")
            
            # Key indicators
            if profile.technical_indicators.data_exfiltration_detected:
                print(f"\n⚠️  CRITICAL: Data exfiltration detected")
            if profile.technical_indicators.privileged_account_abuse:
                print(f"\n⚠️  CRITICAL: Privileged account abuse")
            if profile.behavioral_indicators.resignation_indicator:
                print(f"\n⚠️  HIGH RISK: Resignation indicator present")
            if profile.behavioral_indicators.disgruntled_behavior:
                print(f"\n⚠️  HIGH RISK: Disgruntled employee behavior")
            
            if profile.threat_level in ["critical", "high"]:
                print(f"\n{'='*80}")
                print(f"RECOMMENDED ACTIONS")
                print(f"{'='*80}")
                print(f"\n1. Immediate supervisor notification")
                print(f"2. Enhanced monitoring (DLP, SIEM alerts)")
                print(f"3. Review access privileges (apply least privilege)")
                print(f"4. Security team investigation")
                if profile.threat_level == "critical":
                    print(f"5. Consider access suspension pending investigation")
                    print(f"6. Law enforcement consultation if criminal activity")
                    print(f"7. Preserve evidence (logs, forensic images)")
        
        return profile
    
    def generate_insider_report(self) -> Dict:
        """Generate summary report of all monitored insiders."""
        total_users = len(self.profiles)
        
        threat_levels = {
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0
        }
        
        for profile in self.profiles.values():
            if profile.threat_level in threat_levels:
                threat_levels[profile.threat_level] += 1
        
        return {
            "total_users_monitored": total_users,
            "threat_distribution": threat_levels,
            "critical_threats": [
                p.user_id for p in self.profiles.values()
                if p.threat_level == "critical"
            ],
            "high_threats": [
                p.user_id for p in self.profiles.values()
                if p.threat_level == "high"
            ],
            "total_incidents": len(self.incidents)
        }


def demo_insider_threat_detection():
    """Demonstrate insider threat detection."""
    print("=" * 80)
    print("INSIDER THREAT DETECTION DEMONSTRATION")
    print("=" * 80)
    print("\nBased on: Erbschloe Chapter 7 (Insider Attacks)")
    print("NITTF: National Insider Threat Task Force Guidelines\n")
    
    analyzer = InsiderThreatAnalyzer(verbose=True)
    
    # Example 1: Malicious Insider - Data Exfiltration
    print("\n" + "=" * 80)
    print("SCENARIO 1: Malicious Insider - Data Theft Before Resignation")
    print("=" * 80)
    
    # Create profile
    profile1 = analyzer.create_profile(
        user_id="EMP-2047",
        full_name="Robert Martinez",
        department="Engineering",
        role="Senior Software Engineer",
        hire_date=datetime(2019, 3, 15),
        clearance_level=DataClassification.CONFIDENTIAL
    )
    
    # Set behavioral indicators
    profile1.behavioral_indicators.resignation_indicator = True
    profile1.behavioral_indicators.disgruntled_behavior = True
    profile1.behavioral_indicators.after_hours_access = True
    profile1.behavioral_indicators.conflicts_with_management = True
    
    # Set technical indicators
    profile1.technical_indicators.data_exfiltration_detected = True
    profile1.technical_indicators.large_data_downloads = True
    profile1.technical_indicators.usb_device_usage = True
    profile1.technical_indicators.cloud_uploads = True
    profile1.technical_indicators.bytes_exfiltrated = 2_500_000_000  # 2.5 GB
    
    # Record suspicious access events
    base_time = datetime.now() - timedelta(days=5)
    
    analyzer.record_access_event(
        user_id="EMP-2047",
        timestamp=base_time.replace(hour=22, minute=30),  # 10:30 PM
        access_type=AccessType.SOURCE_CODE,
        resource="/repos/proprietary/core-algorithms",
        classification=DataClassification.SECRET,
        action="download",
        source_ip="192.168.1.105",
        size_bytes=500_000_000  # 500 MB
    )
    
    analyzer.record_access_event(
        user_id="EMP-2047",
        timestamp=base_time.replace(hour=23, minute=15),
        access_type=AccessType.CLOUD_STORAGE,
        resource="personal-dropbox",
        classification=DataClassification.SECRET,
        action="upload",
        source_ip="192.168.1.105",
        size_bytes=500_000_000
    )
    
    # Analyze threat
    result1 = analyzer.analyze_insider_threat("EMP-2047", analysis_window_days=7)
    
    # Example 2: Negligent Insider
    print("\n\n" + "=" * 80)
    print("SCENARIO 2: Negligent Insider - Poor Security Practices")
    print("=" * 80)
    
    profile2 = analyzer.create_profile(
        user_id="EMP-3891",
        full_name="Sarah Chen",
        department="Marketing",
        role="Marketing Manager",
        hire_date=datetime(2021, 8, 1),
        clearance_level=DataClassification.INTERNAL
    )
    
    # Set indicators
    profile2.behavioral_indicators.policy_violations = True
    profile2.behavioral_indicators.reported_phishing_attempts = True
    profile2.technical_indicators.usb_device_usage = True
    profile2.technical_indicators.email_forwarding = True
    
    result2 = analyzer.analyze_insider_threat("EMP-3891", analysis_window_days=30)
    
    # Generate summary report
    print("\n\n" + "=" * 80)
    print("INSIDER THREAT PROGRAM SUMMARY")
    print("=" * 80)
    
    report = analyzer.generate_insider_report()
    print(f"\nTotal Users Monitored: {report['total_users_monitored']}")
    print(f"\nThreat Distribution:")
    print(f"  Critical: {report['threat_distribution']['critical']}")
    print(f"  High: {report['threat_distribution']['high']}")
    print(f"  Medium: {report['threat_distribution']['medium']}")
    print(f"  Low: {report['threat_distribution']['low']}")
    
    if report['critical_threats']:
        print(f"\n⚠️  CRITICAL THREATS REQUIRE IMMEDIATE ACTION:")
        for user_id in report['critical_threats']:
            print(f"     - {user_id}")


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("INSIDER THREAT DETECTION MODULE")
    print("Social Engineering Framework - Erbschloe Methodology")
    print("=" * 80)
    print("\n⚠️  FOR ORGANIZATIONAL SECURITY PROGRAMS")
    print("⚠️  NITTF Guidelines Implementation\n")
    
    demo_insider_threat_detection()
    
    print("\n" + "=" * 80)
    print("INSIDER THREAT DETECTION DEMONSTRATION COMPLETE")
    print("=" * 80)
