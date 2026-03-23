"""
PII Protection & Identity Theft Prevention
===========================================

Detection and prevention of Personally Identifiable Information (PII) 
exploitation, identity theft, doxxing, and credential-based attacks.

Based on: Erbschloe Chapter 5 (Social Engineering Attacks Leveraging PII)

PII Exploitation Patterns:
1. Identity Theft: Using stolen PII to impersonate victims
2. Doxxing: Public disclosure of PII for harassment/intimidation
3. Credential Stuffing: Using leaked credentials across services
4. Synthetic Identity Fraud: Combining real and fake PII
5. Account Takeover: Using PII to reset passwords/security questions
6. Social Engineering Reconnaissance: Gathering PII for targeted attacks

PII Types Protected:
- Social Security Numbers (SSN)
- Date of Birth (DOB)
- Driver's License / Passport
- Credit Card / Bank Account
- Email Address / Phone Number
- Physical Address
- Medical Records
- Employment Information
- Biometric Data
- Online Credentials

Prevention Strategies:
- PII exposure monitoring
- Dark web monitoring for leaked credentials
- Social media oversharing detection
- Data breach impact assessment
- Credit monitoring integration
- Identity verification strengthening
"""

from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Optional, List, Dict, Set
import re
import hashlib


class PIICategory(Enum):
    """Categories of Personally Identifiable Information."""
    IDENTITY = "identity"  # SSN, passport, driver's license
    FINANCIAL = "financial"  # Credit card, bank account, tax ID
    CONTACT = "contact"  # Email, phone, address
    BIOMETRIC = "biometric"  # Fingerprint, face, DNA
    MEDICAL = "medical"  # Health records, insurance
    EMPLOYMENT = "employment"  # Employer, salary, job history
    EDUCATION = "education"  # School records, transcripts
    CREDENTIALS = "credentials"  # Passwords, security questions
    ONLINE = "online"  # Social media, gaming accounts
    BEHAVIORAL = "behavioral"  # Purchase history, browsing


class ExposureChannel(Enum):
    """Channels where PII may be exposed."""
    DARK_WEB = "dark_web"  # Credential dumps, breaches
    PUBLIC_RECORDS = "public_records"  # Court, property, voting
    SOCIAL_MEDIA = "social_media"  # Facebook, LinkedIn, Twitter
    DATA_BREACH = "data_breach"  # Company breach, hack
    PHISHING = "phishing"  # Phishing attack capture
    INSIDER_LEAK = "insider_leak"  # Employee data theft
    PHYSICAL_THEFT = "physical_theft"  # Wallet, documents
    DUMPSTER_DIVING = "dumpster_diving"  # Trash picking
    SHOULDER_SURFING = "shoulder_surfing"  # Visual observation
    MALWARE = "malware"  # Keylogger, screen capture


class IdentityTheftType(Enum):
    """Types of identity theft attacks."""
    FINANCIAL = "financial"  # Credit cards, loans, tax fraud
    MEDICAL = "medical"  # Healthcare services, prescriptions
    CRIMINAL = "criminal"  # Using victim's identity for crimes
    SYNTHETIC = "synthetic"  # Real SSN + fake info
    CHILD = "child"  # Using child's SSN
    TAX = "tax"  # Fraudulent tax returns
    EMPLOYMENT = "employment"  # Job applications with stolen ID
    ACCOUNT_TAKEOVER = "account_takeover"  # Email, banking, social media


class DoxxingIntent(Enum):
    """Intent behind doxxing attacks."""
    HARASSMENT = "harassment"  # Online bullying, threats
    INTIMIDATION = "intimidation"  # Silencing critics
    EXTORTION = "extortion"  # Blackmail, ransom
    REVENGE = "revenge"  # Retribution, vendetta
    POLITICAL = "political"  # Activism, exposing opponents
    SWATTING = "swatting"  # False emergency reports
    STALKING = "stalking"  # Physical surveillance


@dataclass
class PIIElement:
    """Individual piece of PII with metadata."""
    pii_type: str  # "ssn", "email", "credit_card", etc.
    category: PIICategory
    value_hash: str  # Hashed value (never store plaintext)
    exposure_date: Optional[datetime] = None
    exposure_channel: Optional[ExposureChannel] = None
    
    # Protection status
    is_compromised: bool = False
    breach_source: Optional[str] = None  # "Equifax 2017", "LinkedIn 2021"
    dark_web_found: bool = False
    
    # Risk assessment
    sensitivity_score: int = 0  # 0-100
    exposure_risk: int = 0  # 0-100


@dataclass
class IdentityProfile:
    """Complete identity profile for protection monitoring."""
    profile_id: str
    full_name: str
    
    # PII elements
    pii_elements: List[PIIElement] = field(default_factory=list)
    
    # Known breaches
    data_breaches: List[str] = field(default_factory=list)
    breach_dates: List[datetime] = field(default_factory=list)
    
    # Monitoring
    dark_web_alerts: int = 0
    credential_stuffing_attempts: int = 0
    account_takeover_attempts: int = 0
    
    # Social media exposure
    social_media_oversharing: bool = False
    public_profile_count: int = 0
    exposed_personal_info: List[str] = field(default_factory=list)
    
    # Protection measures
    credit_freeze_active: bool = False
    multi_factor_enabled: bool = False
    password_manager_used: bool = False
    
    # Risk scoring
    overall_risk_score: int = 0
    identity_theft_risk: str = "unknown"


@dataclass
class IdentityTheftIncident:
    """Documented identity theft incident."""
    incident_id: str
    victim_profile_id: str
    detected_datetime: datetime
    theft_type: IdentityTheftType
    
    # Incident details
    stolen_pii: List[str] = field(default_factory=list)
    fraudulent_accounts: List[str] = field(default_factory=list)
    financial_loss: float = 0.0
    
    # Detection
    detected_by: str = ""  # "credit_monitoring", "bank_alert", "victim_report"
    detection_delay_days: int = 0  # Days between theft and detection
    
    # Response
    law_enforcement_notified: bool = False
    credit_freeze_applied: bool = False
    fraud_alerts_filed: bool = False
    identity_theft_report_filed: bool = False
    
    # Resolution
    resolved: bool = False
    resolution_date: Optional[datetime] = None


@dataclass
class DoxxingIncident:
    """Documented doxxing attack."""
    incident_id: str
    victim_profile_id: str
    detected_datetime: datetime
    doxxing_intent: DoxxingIntent
    
    # Exposed information
    exposed_pii: List[str] = field(default_factory=list)
    disclosure_platforms: List[str] = field(default_factory=list)  # "Twitter", "4chan", "Pastebin"
    
    # Threat assessment
    physical_threat: bool = False
    swatting_risk: bool = False
    harassment_severity: str = "unknown"  # "low", "medium", "high", "critical"
    
    # Response
    platforms_notified: bool = False
    law_enforcement_notified: bool = False
    protective_measures: List[str] = field(default_factory=list)


@dataclass
class CredentialExposure:
    """Credential compromise detection."""
    credential_id: str
    email: str
    password_hash: str  # Hash of password (for matching, not storage)
    
    # Breach information
    breach_name: str  # "Collection #1", "RockYou", "LinkedIn 2021"
    breach_date: datetime
    breach_size: int = 0  # Number of records in breach
    
    # Exposure details
    found_on_dark_web: bool = False
    found_in_paste: bool = False  # Pastebin, GitHub, etc.
    credential_stuffing_detected: bool = False
    
    # Related accounts
    associated_services: List[str] = field(default_factory=list)
    password_reuse_detected: bool = False
    
    # Risk
    risk_score: int = 0


class PIIProtectionAnalyzer:
    """
    PII Protection and Identity Theft Prevention Engine.
    
    Monitors PII exposure, detects identity theft patterns,
    and prevents doxxing and credential-based attacks.
    
    Capabilities:
    - PII exposure detection across multiple channels
    - Data breach impact assessment
    - Credential stuffing detection
    - Social media oversharing analysis
    - Identity theft pattern recognition
    - Doxxing threat assessment
    """
    
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.identity_profiles: Dict[str, IdentityProfile] = {}
        self.identity_theft_incidents: List[IdentityTheftIncident] = []
        self.doxxing_incidents: List[DoxxingIncident] = []
        self.credential_exposures: List[CredentialExposure] = []
        
        # Known major breaches for reference
        self.major_breaches = {
            "Equifax 2017": {"date": datetime(2017, 9, 7), "records": 147_000_000, "pii": ["SSN", "DOB", "Address", "Credit Card"]},
            "Marriott 2018": {"date": datetime(2018, 11, 30), "records": 500_000_000, "pii": ["Passport", "Email", "Phone", "Address"]},
            "LinkedIn 2021": {"date": datetime(2021, 6, 22), "records": 700_000_000, "pii": ["Email", "Phone", "Employment"]},
            "T-Mobile 2021": {"date": datetime(2021, 8, 16), "records": 54_000_000, "pii": ["SSN", "DOB", "Phone", "Address"]},
            "Facebook 2021": {"date": datetime(2021, 4, 3), "records": 533_000_000, "pii": ["Phone", "Email", "Location", "Name"]},
        }
        
    def create_identity_profile(
        self,
        profile_id: str,
        full_name: str
    ) -> IdentityProfile:
        """Create identity profile for protection monitoring."""
        profile = IdentityProfile(
            profile_id=profile_id,
            full_name=full_name
        )
        self.identity_profiles[profile_id] = profile
        return profile
    
    def add_pii_element(
        self,
        profile_id: str,
        pii_type: str,
        pii_value: str,
        category: PIICategory,
        sensitivity_score: int = 50
    ) -> PIIElement:
        """
        Add PII element to profile (hashed for security).
        
        Never stores actual PII values - only hashes for comparison.
        """
        if profile_id not in self.identity_profiles:
            raise ValueError(f"Unknown profile: {profile_id}")
        
        # Hash the PII value (SHA-256)
        value_hash = hashlib.sha256(pii_value.encode()).hexdigest()
        
        element = PIIElement(
            pii_type=pii_type,
            category=category,
            value_hash=value_hash,
            sensitivity_score=sensitivity_score
        )
        
        self.identity_profiles[profile_id].pii_elements.append(element)
        return element
    
    def check_data_breach_impact(
        self,
        profile_id: str,
        breach_name: str,
        user_email: str
    ) -> Dict:
        """
        Assess if user was affected by known data breach.
        
        In production, this would query Have I Been Pwned API
        or similar breach notification services.
        """
        if profile_id not in self.identity_profiles:
            raise ValueError(f"Unknown profile: {profile_id}")
        
        profile = self.identity_profiles[profile_id]
        
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"DATA BREACH IMPACT ASSESSMENT")
            print(f"{'='*80}")
            print(f"\nProfile: {profile.full_name} ({profile_id})")
            print(f"Breach: {breach_name}")
            print(f"Email Checked: {user_email}")
        
        # Check if this is a known major breach
        if breach_name in self.major_breaches:
            breach_info = self.major_breaches[breach_name]
            
            # Simulate breach check (in production, would query HIBP API)
            affected = True  # Assume affected for demo
            
            if affected:
                profile.data_breaches.append(breach_name)
                profile.breach_dates.append(breach_info["date"])
                
                # Mark PII elements as compromised
                for pii_element in profile.pii_elements:
                    if pii_element.pii_type in [p.lower() for p in breach_info["pii"]]:
                        pii_element.is_compromised = True
                        pii_element.breach_source = breach_name
                
                if self.verbose:
                    print(f"\n⚠️  BREACH IMPACT: AFFECTED")
                    print(f"   Breach Date: {breach_info['date'].strftime('%Y-%m-%d')}")
                    print(f"   Total Records: {breach_info['records']:,}")
                    print(f"   Compromised PII: {', '.join(breach_info['pii'])}")
                
                return {
                    "affected": True,
                    "breach_name": breach_name,
                    "breach_date": breach_info["date"],
                    "compromised_pii": breach_info["pii"],
                    "total_records": breach_info["records"]
                }
        
        if self.verbose:
            print(f"\n✓ No breach impact detected")
        
        return {"affected": False}
    
    def detect_credential_stuffing(
        self,
        profile_id: str,
        failed_login_attempts: int,
        unique_ip_addresses: int,
        time_window_minutes: int
    ) -> bool:
        """
        Detect credential stuffing attack patterns.
        
        Credential stuffing: Using leaked credentials to attempt
        login across multiple services.
        
        Indicators:
        - High volume of failed logins
        - Multiple unique IP addresses
        - Short time window
        - Following known data breach
        """
        if profile_id not in self.identity_profiles:
            raise ValueError(f"Unknown profile: {profile_id}")
        
        profile = self.identity_profiles[profile_id]
        
        # Detection heuristics
        stuffing_detected = False
        
        if failed_login_attempts >= 10 and unique_ip_addresses >= 5:
            stuffing_detected = True
        elif failed_login_attempts >= 20:
            stuffing_detected = True
        elif unique_ip_addresses >= 10 and time_window_minutes <= 60:
            stuffing_detected = True
        
        if stuffing_detected:
            profile.credential_stuffing_attempts += 1
            
            if self.verbose:
                print(f"\n{'='*80}")
                print(f"CREDENTIAL STUFFING DETECTED")
                print(f"{'='*80}")
                print(f"\nProfile: {profile.full_name}")
                print(f"Failed Logins: {failed_login_attempts}")
                print(f"Unique IPs: {unique_ip_addresses}")
                print(f"Time Window: {time_window_minutes} minutes")
                print(f"\n⚠️  LIKELY CREDENTIAL STUFFING ATTACK")
                print(f"\nRECOMMENDED ACTIONS:")
                print(f"  1. Force password reset immediately")
                print(f"  2. Enable multi-factor authentication")
                print(f"  3. Check for account takeover (unauthorized changes)")
                print(f"  4. Review recent account activity")
                print(f"  5. Notify user of breach and credential reuse risk")
        
        return stuffing_detected
    
    def analyze_social_media_oversharing(
        self,
        profile_id: str,
        public_posts: List[str],
        profile_visibility: str = "public"
    ) -> Dict:
        """
        Analyze social media posts for PII oversharing.
        
        Detects:
        - DOB disclosure (birthday posts)
        - Location sharing (check-ins, GPS)
        - Phone number sharing
        - Email address sharing
        - Family information (social engineering)
        - Vacation/travel (physical security)
        """
        if profile_id not in self.identity_profiles:
            raise ValueError(f"Unknown profile: {profile_id}")
        
        profile = self.identity_profiles[profile_id]
        
        exposed_info = []
        risk_score = 0
        
        # Check for PII patterns in posts
        for post in public_posts:
            post_lower = post.lower()
            
            # Phone number patterns
            if re.search(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', post):
                exposed_info.append("Phone Number")
                risk_score += 20
            
            # Email patterns
            if re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', post):
                exposed_info.append("Email Address")
                risk_score += 15
            
            # Address patterns
            if re.search(r'\b\d+\s+\w+\s+(street|st|avenue|ave|road|rd|lane|ln|drive|dr)\b', post_lower):
                exposed_info.append("Physical Address")
                risk_score += 25
            
            # DOB patterns
            if any(phrase in post_lower for phrase in ["my birthday", "born on", "celebrating my", "turned"]):
                exposed_info.append("Date of Birth")
                risk_score += 20
            
            # Location sharing
            if any(phrase in post_lower for phrase in ["checked in at", "currently at", "visiting", "vacation"]):
                exposed_info.append("Current Location")
                risk_score += 15
            
            # Financial info
            if any(phrase in post_lower for phrase in ["bank", "credit card", "account number", "routing number"]):
                exposed_info.append("Financial Information")
                risk_score += 30
        
        # Visibility penalty
        if profile_visibility == "public":
            risk_score = int(risk_score * 1.5)
        
        profile.exposed_personal_info = list(set(exposed_info))
        profile.social_media_oversharing = len(exposed_info) > 0
        
        if self.verbose and exposed_info:
            print(f"\n{'='*80}")
            print(f"SOCIAL MEDIA OVERSHARING DETECTED")
            print(f"{'='*80}")
            print(f"\nProfile: {profile.full_name}")
            print(f"Posts Analyzed: {len(public_posts)}")
            print(f"Profile Visibility: {profile_visibility.upper()}")
            print(f"\nExposed Information:")
            for info in set(exposed_info):
                print(f"  ⚠️  {info}")
            print(f"\nRisk Score: {min(risk_score, 100)}/100")
            print(f"\nRECOMMENDATIONS:")
            print(f"  1. Change social media profiles to 'Friends Only'")
            print(f"  2. Remove posts containing PII")
            print(f"  3. Disable location sharing")
            print(f"  4. Review tagged photos and posts")
            print(f"  5. Educate on social engineering risks")
        
        return {
            "oversharing_detected": len(exposed_info) > 0,
            "exposed_info": list(set(exposed_info)),
            "risk_score": min(risk_score, 100),
            "posts_analyzed": len(public_posts)
        }
    
    def assess_identity_theft_risk(
        self,
        profile_id: str
    ) -> IdentityProfile:
        """
        Comprehensive identity theft risk assessment.
        
        Factors:
        - Number of data breaches affected
        - PII compromise (especially SSN, DOB)
        - Dark web exposure
        - Credential stuffing attempts
        - Social media oversharing
        - Protection measures (credit freeze, MFA)
        """
        if profile_id not in self.identity_profiles:
            raise ValueError(f"Unknown profile: {profile_id}")
        
        profile = self.identity_profiles[profile_id]
        
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"IDENTITY THEFT RISK ASSESSMENT")
            print(f"{'='*80}")
            print(f"\nProfile: {profile.full_name} ({profile_id})")
        
        risk_score = 0
        
        # Data breach impact
        breach_count = len(profile.data_breaches)
        risk_score += breach_count * 15
        
        # PII compromise
        compromised_pii = sum(1 for pii in profile.pii_elements if pii.is_compromised)
        risk_score += compromised_pii * 10
        
        # Critical PII (SSN, Passport)
        critical_compromised = sum(1 for pii in profile.pii_elements 
                                   if pii.is_compromised and pii.category == PIICategory.IDENTITY)
        risk_score += critical_compromised * 20
        
        # Dark web alerts
        risk_score += profile.dark_web_alerts * 15
        
        # Credential stuffing
        risk_score += profile.credential_stuffing_attempts * 10
        
        # Account takeover attempts
        risk_score += profile.account_takeover_attempts * 20
        
        # Social media oversharing
        if profile.social_media_oversharing:
            risk_score += 15
        
        # Protection measures (reduce risk)
        if profile.credit_freeze_active:
            risk_score -= 20
        if profile.multi_factor_enabled:
            risk_score -= 15
        if profile.password_manager_used:
            risk_score -= 10
        
        # Ensure 0-100 range
        risk_score = max(0, min(risk_score, 100))
        profile.overall_risk_score = risk_score
        
        # Classify risk level
        if risk_score >= 70:
            profile.identity_theft_risk = "critical"
        elif risk_score >= 50:
            profile.identity_theft_risk = "high"
        elif risk_score >= 30:
            profile.identity_theft_risk = "medium"
        else:
            profile.identity_theft_risk = "low"
        
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"RISK ASSESSMENT RESULTS")
            print(f"{'='*80}")
            print(f"\nOverall Risk Score: {risk_score}/100")
            print(f"Risk Level: {profile.identity_theft_risk.upper()}")
            
            print(f"\nRisk Factors:")
            print(f"  Data Breaches: {breach_count}")
            print(f"  Compromised PII Elements: {compromised_pii}")
            print(f"  Dark Web Alerts: {profile.dark_web_alerts}")
            print(f"  Credential Stuffing Attempts: {profile.credential_stuffing_attempts}")
            print(f"  Account Takeover Attempts: {profile.account_takeover_attempts}")
            print(f"  Social Media Oversharing: {'Yes' if profile.social_media_oversharing else 'No'}")
            
            print(f"\nProtection Status:")
            print(f"  Credit Freeze: {'✓ Active' if profile.credit_freeze_active else '✗ Not Active'}")
            print(f"  Multi-Factor Auth: {'✓ Enabled' if profile.multi_factor_enabled else '✗ Disabled'}")
            print(f"  Password Manager: {'✓ Used' if profile.password_manager_used else '✗ Not Used'}")
            
            if profile.identity_theft_risk in ["critical", "high"]:
                print(f"\n{'='*80}")
                print(f"RECOMMENDED ACTIONS")
                print(f"{'='*80}")
                print(f"\nIMMEDIATE:")
                print(f"  1. ⚠️  Place credit freeze with all 3 bureaus (Equifax, Experian, TransUnion)")
                print(f"  2. ⚠️  Enable fraud alerts on credit reports")
                print(f"  3. ⚠️  Change passwords on all compromised accounts")
                print(f"  4. ⚠️  Enable multi-factor authentication everywhere")
                print(f"  5. ⚠️  Review credit reports for fraudulent accounts")
                
                print(f"\nONGOING:")
                print(f"  6. Enroll in credit monitoring service")
                print(f"  7. Use password manager with unique passwords")
                print(f"  8. Monitor financial accounts weekly")
                print(f"  9. Set up dark web monitoring alerts")
                print(f"  10. File identity theft report if theft detected (IdentityTheft.gov)")
        
        return profile


def demo_pii_protection():
    """Demonstrate PII protection and identity theft prevention."""
    print("=" * 80)
    print("PII PROTECTION & IDENTITY THEFT PREVENTION DEMONSTRATION")
    print("=" * 80)
    print("\nBased on: Erbschloe Chapter 5 (PII Exploitation)")
    print("Protects against: Identity theft, doxxing, credential attacks\n")
    
    analyzer = PIIProtectionAnalyzer(verbose=True)
    
    # Create identity profile
    print("\n" + "=" * 80)
    print("SCENARIO: Data Breach Impact Assessment")
    print("=" * 80)
    
    profile = analyzer.create_identity_profile(
        profile_id="USER-5829",
        full_name="Sarah Mitchell"
    )
    
    # Add PII elements
    analyzer.add_pii_element("USER-5829", "ssn", "123-45-6789", PIICategory.IDENTITY, sensitivity_score=100)
    analyzer.add_pii_element("USER-5829", "email", "sarah.mitchell@email.com", PIICategory.CONTACT, sensitivity_score=70)
    analyzer.add_pii_element("USER-5829", "dob", "1985-03-15", PIICategory.IDENTITY, sensitivity_score=90)
    analyzer.add_pii_element("USER-5829", "credit_card", "4532-****-****-1234", PIICategory.FINANCIAL, sensitivity_score=95)
    
    # Check data breach impact
    breach_result = analyzer.check_data_breach_impact(
        profile_id="USER-5829",
        breach_name="Equifax 2017",
        user_email="sarah.mitchell@email.com"
    )
    
    # Detect credential stuffing
    print("\n\n" + "=" * 80)
    print("SCENARIO: Credential Stuffing Attack Detection")
    print("=" * 80)
    
    stuffing_detected = analyzer.detect_credential_stuffing(
        profile_id="USER-5829",
        failed_login_attempts=47,
        unique_ip_addresses=12,
        time_window_minutes=30
    )
    
    # Social media oversharing
    print("\n\n" + "=" * 80)
    print("SCENARIO: Social Media Oversharing Analysis")
    print("=" * 80)
    
    public_posts = [
        "Happy birthday to me! Born on March 15, 1985 🎂",
        "Just moved to 123 Main Street, Springfield! Love the new place!",
        "Call me at 555-123-4567 if you want to hang out",
        "Heading to Hawaii for 2 weeks! So excited for vacation! ✈️",
        "My email is sarah.mitchell@email.com for business inquiries"
    ]
    
    oversharing_result = analyzer.analyze_social_media_oversharing(
        profile_id="USER-5829",
        public_posts=public_posts,
        profile_visibility="public"
    )
    
    # Set some protection measures
    profile.credit_freeze_active = False
    profile.multi_factor_enabled = False
    profile.password_manager_used = False
    profile.dark_web_alerts = 3
    
    # Comprehensive risk assessment
    print("\n\n" + "=" * 80)
    print("COMPREHENSIVE IDENTITY THEFT RISK ASSESSMENT")
    print("=" * 80)
    
    final_assessment = analyzer.assess_identity_theft_risk("USER-5829")
    
    print("\n" + "=" * 80)
    print("DEMONSTRATION COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("PII PROTECTION & IDENTITY THEFT PREVENTION MODULE")
    print("Social Engineering Framework - Erbschloe Methodology")
    print("=" * 80)
    print("\n⚠️  FOR IDENTITY PROTECTION AND PRIVACY SECURITY")
    print("⚠️  Prevents PII exploitation and identity theft\n")
    
    demo_pii_protection()
    
    print("\n" + "=" * 80)
    print("PII PROTECTION DEMONSTRATION COMPLETE")
    print("=" * 80)
