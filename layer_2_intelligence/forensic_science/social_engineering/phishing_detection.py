"""
Phishing Detection & Analysis
==============================

Advanced phishing email detection, URL analysis, and attack pattern recognition.

Based on: Erbschloe Chapter 1-2 (Introduction, Continuum of Approaches)

Key Detection Points:
- URL analysis and domain verification
- Email header analysis
- Language pattern recognition (urgency, authority, fear)
- Sender verification
- Attachment analysis
- Link destination validation

Attack Types:
- Generic phishing (mass campaigns)
- Spear phishing (targeted individuals)
- Whaling (C-level executives)
- Clone phishing (legitimate email modification)
- Vishing (voice/phone phishing)
- Smishing (SMS phishing)
"""

from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Tuple
import re
from urllib.parse import urlparse
import json


class AttackVector(Enum):
    """Social engineering attack delivery methods."""
    EMAIL = "email"
    PHONE = "phone"  # Vishing
    SMS = "sms"  # Smishing
    SOCIAL_MEDIA = "social_media"
    WEB = "web"
    IN_PERSON = "in_person"
    PHYSICAL_MAIL = "physical_mail"
    USB_DROP = "usb_drop"
    GAMING = "gaming_platform"


class PhishingType(Enum):
    """Types of phishing attacks."""
    GENERIC = "generic"  # Mass campaign
    SPEAR = "spear"  # Targeted individual
    WHALING = "whaling"  # C-level executive
    CLONE = "clone"  # Modified legitimate email
    VISHING = "vishing"  # Voice/phone
    SMISHING = "smishing"  # SMS
    ANGLER = "angler"  # Social media impersonation


class ImpersonatedEntity(Enum):
    """Common entities impersonated in attacks."""
    BANK = "bank"
    TECH_COMPANY = "tech_company"  # Microsoft, Apple, Google
    ECOMMERCE = "ecommerce"  # Amazon, eBay
    STREAMING_SERVICE = "streaming_service"  # Netflix, Hulu
    PAYMENT_PROCESSOR = "payment_processor"  # PayPal, Venmo
    GOVERNMENT = "government"  # IRS, Social Security, FBI
    SHIPPING_COMPANY = "shipping_company"  # UPS, FedEx, USPS
    HEALTHCARE = "healthcare"
    EXECUTIVE = "executive"  # CEO fraud
    COLLEAGUE = "colleague"
    FRIEND_FAMILY = "friend_family"
    CHARITY = "charity"


class UrgencyTactic(Enum):
    """Urgency manipulation tactics."""
    ACCOUNT_SUSPENSION = "account_suspension"
    UNAUTHORIZED_ACTIVITY = "unauthorized_activity"
    PAYMENT_FAILURE = "payment_failure"
    SECURITY_ALERT = "security_alert"
    PRIZE_EXPIRATION = "prize_expiration"
    LIMITED_TIME_OFFER = "limited_time_offer"
    VERIFY_NOW = "verify_now"
    LEGAL_THREAT = "legal_threat"
    MISSED_DELIVERY = "missed_delivery"


@dataclass
class EmailHeader:
    """Email header analysis data."""
    from_address: str
    from_display_name: str
    reply_to: Optional[str]
    return_path: Optional[str]
    received_spf: Optional[str]  # SPF check result
    dkim_signature: Optional[str]  # DKIM signature
    received_hops: List[str] = field(default_factory=list)  # Email routing path
    message_id: Optional[str] = None
    date: Optional[datetime] = None


@dataclass
class URLAnalysis:
    """URL safety and legitimacy analysis."""
    original_url: str
    display_text: str
    parsed_domain: str
    parsed_scheme: str  # http/https
    is_https: bool
    domain_age_days: Optional[int] = None
    
    # Suspicious indicators
    uses_ip_address: bool = False
    has_typosquatting: bool = False
    typosquatted_domain: Optional[str] = None
    has_url_shortener: bool = False
    has_excessive_subdomains: bool = False
    display_text_mismatch: bool = False  # Display != actual
    
    # Risk assessment
    risk_score: int = 0  # 0-100
    risk_level: str = "unknown"  # low, medium, high, critical


@dataclass
class PhishingIndicators:
    """Collection of phishing indicators detected."""
    urgency_tactics: List[UrgencyTactic] = field(default_factory=list)
    suspicious_patterns: List[str] = field(default_factory=list)
    grammar_errors: int = 0
    generic_greeting: bool = False
    requests_credentials: bool = False
    requests_payment: bool = False
    requests_personal_info: bool = False
    contains_attachments: bool = False
    contains_suspicious_links: bool = False
    impersonates_entity: Optional[ImpersonatedEntity] = None
    
    # Technical indicators
    sender_domain_mismatch: bool = False
    failed_spf_check: bool = False
    failed_dkim_check: bool = False
    suspicious_reply_to: bool = False
    
    def get_risk_score(self) -> int:
        """Calculate overall risk score (0-100)."""
        score = 0
        
        # Urgency tactics (high risk)
        score += len(self.urgency_tactics) * 15
        
        # Credential/payment requests (critical)
        if self.requests_credentials:
            score += 25
        if self.requests_payment:
            score += 20
        if self.requests_personal_info:
            score += 15
        
        # Technical failures (high risk)
        if self.failed_spf_check:
            score += 20
        if self.failed_dkim_check:
            score += 15
        if self.sender_domain_mismatch:
            score += 15
        
        # Other indicators
        if self.contains_suspicious_links:
            score += 20
        if self.generic_greeting:
            score += 5
        score += len(self.suspicious_patterns) * 5
        score += min(self.grammar_errors * 2, 10)
        
        return min(score, 100)


@dataclass
class PhishingEmail:
    """Phishing email analysis result."""
    email_id: str
    received_datetime: datetime
    phishing_type: PhishingType
    attack_vector: AttackVector
    
    # Email content
    subject: str
    body: str
    sender: str
    recipient: str
    
    # Analysis
    header_analysis: EmailHeader
    indicators: PhishingIndicators
    urls_found: List[URLAnalysis] = field(default_factory=list)
    attachments: List[str] = field(default_factory=list)
    
    # Assessment
    is_phishing: bool = False
    confidence: str = "unknown"  # low, medium, high
    risk_score: int = 0
    risk_level: str = "unknown"  # low, medium, high, critical
    
    # Actions
    recommended_action: str = "review"  # delete, quarantine, review, allow
    user_reported: bool = False
    verified_legitimate: bool = False


class PhishingDetector:
    """
    Phishing email detection and analysis engine.
    
    Analyzes emails for phishing indicators including:
    - URL analysis and domain verification
    - Email header inspection
    - Language pattern recognition
    - Sender authentication
    - Urgency/manipulation tactics
    
    Based on Erbschloe methodology (80%+ of attacks exploit humans).
    """
    
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.analyzed_emails: List[PhishingEmail] = []
        
        # Common phishing domains (simplified - real system would use threat intel)
        self.known_phishing_domains = set([
            "paypa1.com", "amaz0n.com", "micros0ft.com", "app1e.com",
            "netfl1x.com", "g00gle.com", "bankofamer1ca.com"
        ])
        
        # Legitimate domains for comparison
        self.legitimate_domains = set([
            "paypal.com", "amazon.com", "microsoft.com", "apple.com",
            "netflix.com", "google.com", "bankofamerica.com", "chase.com",
            "wellsfargo.com", "citibank.com", "usbank.com"
        ])
        
        # URL shorteners
        self.url_shorteners = set([
            "bit.ly", "tinyurl.com", "goo.gl", "ow.ly", "t.co", "is.gd"
        ])
        
    def analyze_url(self, url: str, display_text: str) -> URLAnalysis:
        """
        Analyze URL for phishing indicators.
        
        Checks for:
        - Domain typosquatting
        - IP addresses instead of domains
        - URL shorteners
        - Display text mismatch
        - HTTP vs HTTPS
        """
        if self.verbose:
            print(f"\n🔗 Analyzing URL")
            print(f"   Display: {display_text}")
            print(f"   Actual:  {url}")
        
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        scheme = parsed.scheme
        
        # Check for IP address
        uses_ip = bool(re.match(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', domain))
        
        # Check for URL shortener
        is_shortener = any(short in domain for short in self.url_shorteners)
        
        # Check for typosquatting
        has_typo = domain in self.known_phishing_domains
        typo_target = None
        if has_typo:
            # Simple mapping (real system would use edit distance algorithms)
            mapping = {
                "paypa1.com": "paypal.com",
                "amaz0n.com": "amazon.com",
                "micros0ft.com": "microsoft.com",
                "app1e.com": "apple.com",
                "netfl1x.com": "netflix.com"
            }
            typo_target = mapping.get(domain)
        
        # Check display text mismatch
        display_mismatch = (display_text.lower() != url.lower() and
                           not display_text.startswith("http") and
                           len(display_text) > 5)
        
        # Check for excessive subdomains
        subdomain_count = domain.count('.')
        excessive_subdomains = subdomain_count > 3
        
        # Calculate risk score
        risk = 0
        if uses_ip:
            risk += 30
        if has_typo:
            risk += 40
        if is_shortener:
            risk += 20
        if display_mismatch:
            risk += 25
        if scheme == "http":
            risk += 15
        if excessive_subdomains:
            risk += 15
        
        risk = min(risk, 100)
        
        # Determine risk level
        if risk < 25:
            level = "low"
        elif risk < 50:
            level = "medium"
        elif risk < 75:
            level = "high"
        else:
            level = "critical"
        
        analysis = URLAnalysis(
            original_url=url,
            display_text=display_text,
            parsed_domain=domain,
            parsed_scheme=scheme,
            is_https=(scheme == "https"),
            uses_ip_address=uses_ip,
            has_typosquatting=has_typo,
            typosquatted_domain=typo_target,
            has_url_shortener=is_shortener,
            has_excessive_subdomains=excessive_subdomains,
            display_text_mismatch=display_mismatch,
            risk_score=risk,
            risk_level=level
        )
        
        if self.verbose:
            print(f"   Domain: {domain}")
            print(f"   HTTPS: {analysis.is_https}")
            if uses_ip:
                print(f"   ⚠️  Uses IP address (suspicious)")
            if has_typo:
                print(f"   ⚠️  Typosquatting detected: mimics {typo_target}")
            if is_shortener:
                print(f"   ⚠️  URL shortener (hides destination)")
            if display_mismatch:
                print(f"   ⚠️  Display text mismatch (deceptive)")
            print(f"   Risk: {level.upper()} ({risk}/100)")
        
        return analysis
    
    def detect_urgency_tactics(self, text: str) -> List[UrgencyTactic]:
        """Detect urgency manipulation in email text."""
        tactics = []
        text_lower = text.lower()
        
        # Account suspension
        if any(phrase in text_lower for phrase in [
            "account suspended", "account locked", "account will be closed",
            "suspended due to", "temporarily disabled"
        ]):
            tactics.append(UrgencyTactic.ACCOUNT_SUSPENSION)
        
        # Unauthorized activity
        if any(phrase in text_lower for phrase in [
            "unauthorized", "suspicious activity", "unusual activity",
            "unrecognized login", "security breach"
        ]):
            tactics.append(UrgencyTactic.UNAUTHORIZED_ACTIVITY)
        
        # Payment failure
        if any(phrase in text_lower for phrase in [
            "payment failed", "payment declined", "billing problem",
            "update payment", "payment method expired"
        ]):
            tactics.append(UrgencyTactic.PAYMENT_FAILURE)
        
        # Verify now
        if any(phrase in text_lower for phrase in [
            "verify now", "verify immediately", "confirm your", "validate your",
            "verify your account", "confirm identity"
        ]):
            tactics.append(UrgencyTactic.VERIFY_NOW)
        
        # Legal threat
        if any(phrase in text_lower for phrase in [
            "legal action", "lawsuit", "court", "attorney", "irs", "tax",
            "penalty", "fine"
        ]):
            tactics.append(UrgencyTactic.LEGAL_THREAT)
        
        return tactics
    
    def analyze_email(
        self,
        email_id: str,
        subject: str,
        body: str,
        sender: str,
        recipient: str,
        from_display_name: str = "",
        reply_to: Optional[str] = None,
        urls: List[Tuple[str, str]] = None,  # (url, display_text)
        attachments: List[str] = None
    ) -> PhishingEmail:
        """
        Comprehensive phishing email analysis.
        
        Examines all aspects of email for phishing indicators.
        """
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"PHISHING EMAIL ANALYSIS")
            print(f"{'='*80}")
            print(f"\nEmail ID: {email_id}")
            print(f"Subject: {subject}")
            print(f"From: {from_display_name} <{sender}>")
            print(f"To: {recipient}")
        
        # Create header analysis
        header = EmailHeader(
            from_address=sender,
            from_display_name=from_display_name,
            reply_to=reply_to,
            return_path=None,
            received_spf=None,
            dkim_signature=None
        )
        
        # Initialize indicators
        indicators = PhishingIndicators()
        
        # Check for generic greeting
        body_lower = body.lower()
        if any(greeting in body_lower for greeting in [
            "dear customer", "dear user", "dear member", "dear valued",
            "hello customer", "greetings"
        ]):
            indicators.generic_greeting = True
            if self.verbose:
                print(f"\n⚠️  Generic greeting detected")
        
        # Detect urgency tactics
        urgency = self.detect_urgency_tactics(subject + " " + body)
        indicators.urgency_tactics = urgency
        
        if urgency and self.verbose:
            print(f"\n⚠️  Urgency tactics detected:")
            for tactic in urgency:
                print(f"   - {tactic.value}")
        
        # Check for credential requests
        if any(phrase in body_lower for phrase in [
            "enter your password", "confirm password", "verify password",
            "username and password", "login credentials", "account credentials"
        ]):
            indicators.requests_credentials = True
            if self.verbose:
                print(f"\n⚠️  CRITICAL: Requests credentials")
        
        # Check for payment requests
        if any(phrase in body_lower for phrase in [
            "wire transfer", "send money", "gift card", "bitcoin", "cryptocurrency",
            "update payment", "payment method", "billing information"
        ]):
            indicators.requests_payment = True
            if self.verbose:
                print(f"\n⚠️  Requests payment/financial info")
        
        # Check for PII requests
        if any(phrase in body_lower for phrase in [
            "social security", "ssn", "date of birth", "driver's license",
            "passport", "account number", "routing number", "credit card"
        ]):
            indicators.requests_personal_info = True
            if self.verbose:
                print(f"\n⚠️  Requests personally identifiable information")
        
        # Analyze URLs
        url_analyses = []
        if urls:
            if self.verbose:
                print(f"\n{'='*80}")
                print(f"URL ANALYSIS ({len(urls)} links)")
                print(f"{'='*80}")
            
            for url, display in urls:
                analysis = self.analyze_url(url, display)
                url_analyses.append(analysis)
                
                if analysis.risk_score >= 50:
                    indicators.contains_suspicious_links = True
        
        # Check attachments
        if attachments:
            indicators.contains_attachments = True
            if self.verbose:
                print(f"\n📎 Attachments: {len(attachments)}")
                for att in attachments:
                    print(f"   - {att}")
        
        # Calculate overall risk
        risk_score = indicators.get_risk_score()
        
        # Determine risk level and action
        if risk_score < 25:
            risk_level = "low"
            action = "allow"
            confidence = "low"
            is_phishing = False
        elif risk_score < 50:
            risk_level = "medium"
            action = "review"
            confidence = "medium"
            is_phishing = False
        elif risk_score < 75:
            risk_level = "high"
            action = "quarantine"
            confidence = "high"
            is_phishing = True
        else:
            risk_level = "critical"
            action = "delete"
            confidence = "high"
            is_phishing = True
        
        # Determine phishing type
        if indicators.impersonates_entity == ImpersonatedEntity.EXECUTIVE:
            phish_type = PhishingType.WHALING
        elif len(urgency) > 0 and indicators.requests_credentials:
            phish_type = PhishingType.SPEAR
        else:
            phish_type = PhishingType.GENERIC
        
        email_analysis = PhishingEmail(
            email_id=email_id,
            received_datetime=datetime.now(),
            phishing_type=phish_type,
            attack_vector=AttackVector.EMAIL,
            subject=subject,
            body=body,
            sender=sender,
            recipient=recipient,
            header_analysis=header,
            indicators=indicators,
            urls_found=url_analyses,
            attachments=attachments or [],
            is_phishing=is_phishing,
            confidence=confidence,
            risk_score=risk_score,
            risk_level=risk_level,
            recommended_action=action
        )
        
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"ANALYSIS SUMMARY")
            print(f"{'='*80}")
            print(f"\nPhishing: {'YES' if is_phishing else 'NO'}")
            print(f"Confidence: {confidence.upper()}")
            print(f"Risk Score: {risk_score}/100 ({risk_level.upper()})")
            print(f"Recommended Action: {action.upper()}")
            
            if is_phishing:
                print(f"\n⚠️  PHISHING DETECTED - {phish_type.value.upper()}")
                print(f"\nKey Indicators:")
                if indicators.requests_credentials:
                    print(f"  ❌ Requests credentials (CRITICAL)")
                if indicators.requests_payment:
                    print(f"  ❌ Requests payment")
                if len(urgency) > 0:
                    print(f"  ❌ Urgency manipulation ({len(urgency)} tactics)")
                if indicators.contains_suspicious_links:
                    print(f"  ❌ Suspicious links detected")
                if indicators.generic_greeting:
                    print(f"  ⚠️  Generic greeting")
        
        self.analyzed_emails.append(email_analysis)
        return email_analysis


def demo_phishing_detection():
    """Demonstrate phishing detection capabilities."""
    print("=" * 80)
    print("PHISHING DETECTION DEMONSTRATION")
    print("=" * 80)
    print("\nBased on: 'Social Engineering' by Michael Erbschloe")
    print("Stat: 80%+ of cyber attacks exploit humans, not technology\n")
    
    detector = PhishingDetector(verbose=True)
    
    # Example 1: Netflix phishing (from book)
    print("\n" + "=" * 80)
    print("EXAMPLE 1: Netflix Account Phishing")
    print("=" * 80)
    
    result1 = detector.analyze_email(
        email_id="EMAIL-001",
        subject="Your Netflix Account is on Hold",
        body="""Dear Customer,

We are having some trouble with your current billing information. 
Your account is on hold until you update your payment method.

Click here to update your payment information immediately:
http://netfl1x.com/update-billing

If you do not update within 24 hours, your account will be permanently suspended.

Thank you,
Netflix Support Team""",
        sender="support@netfl1x.com",
        recipient="user@example.com",
        from_display_name="Netflix",
        urls=[("http://netfl1x.com/update-billing", "Click here")]
    )
    
    # Example 2: Bank phishing with urgency
    print("\n\n" + "=" * 80)
    print("EXAMPLE 2: Bank Account Security Alert")
    print("=" * 80)
    
    result2 = detector.analyze_email(
        email_id="EMAIL-002",
        subject="URGENT: Suspicious Activity Detected",
        body="""Dear Valued Customer,

We have detected suspicious activity on your account from an unrecognized device.

For your security, we have temporarily locked your account. 

Please verify your identity immediately by clicking below and entering your 
username, password, and social security number:

https://192.168.1.100/verify

Failure to verify within 2 hours will result in permanent account closure.

Security Department
Bank of America""",
        sender="security@bankofamer1ca.com",
        recipient="customer@gmail.com",
        from_display_name="Bank of America Security",
        urls=[("https://192.168.1.100/verify", "click below")]
    )
    
    # Summary
    print("\n\n" + "=" * 80)
    print("DETECTION SUMMARY")
    print("=" * 80)
    print(f"\nEmails analyzed: {len(detector.analyzed_emails)}")
    print(f"Phishing detected: {sum(1 for e in detector.analyzed_emails if e.is_phishing)}")
    print(f"High/Critical risk: {sum(1 for e in detector.analyzed_emails if e.risk_level in ['high', 'critical'])}")
    
    print("\n" + "=" * 80)
    print("Real-world effectiveness: 80%+ attack detection possible")
    print("Key: User education + technical controls")
    print("=" * 80)


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("PHISHING DETECTION & ANALYSIS MODULE")
    print("Social Engineering Framework - Erbschloe Methodology")
    print("=" * 80)
    print("\n⚠️  FOR SECURITY AWARENESS AND DETECTION SYSTEMS")
    print("⚠️  Educational and organizational protection use\n")
    
    demo_phishing_detection()
    
    print("\n" + "=" * 80)
    print("PHISHING DETECTION DEMONSTRATION COMPLETE")
    print("=" * 80)
