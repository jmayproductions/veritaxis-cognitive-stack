"""
Business Email Compromise (BEC) & Fraud Scheme Analysis
========================================================

Detection and analysis of Business Email Compromise attacks, investment scams,
affinity fraud, and advanced social engineering schemes.

Based on: Erbschloe Chapters 3-5 (Criminal Activities, PII Exploitation,
          Investment Scams)

BEC Attack Types:
1. CEO Fraud: Impersonating executive to request wire transfers
2. Account Compromise: Hacking legitimate email to send requests
3. Attorney Impersonation: Fake lawyers requesting urgent payments
4. Data Theft: HR/finance targeted for W-2s, employee data
5. Vendor Email Compromise: Fake invoices from suppliers

Fraud Schemes:
- Affinity fraud: Exploiting religious, ethnic, military group trust
- Ponzi schemes: Using new investor money to pay old investors
- Binary options fraud: Fake trading platforms
- Microcap stock fraud: Penny stock manipulation
- Pre-IPO scams: Fake pre-initial public offering shares
- Romance scams: Building relationships to extract money
- Tech support scams: Fake Microsoft/Apple support

PII Exploitation:
- Identity theft enabling
- Doxxing and harassment
- Social engineering reconnaissance
- Credential stuffing attacks
"""

from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict
import re


class BECType(Enum):
    """Business Email Compromise attack types."""
    CEO_FRAUD = "ceo_fraud"  # Executive impersonation
    ACCOUNT_COMPROMISE = "account_compromise"  # Hacked email
    ATTORNEY_IMPERSONATION = "attorney_impersonation"  # Fake lawyer
    DATA_THEFT = "data_theft"  # W-2, PII requests
    VENDOR_COMPROMISE = "vendor_compromise"  # Fake invoices
    PAYROLL_DIVERSION = "payroll_diversion"  # Change direct deposit


class FraudScheme(Enum):
    """Types of social engineering fraud schemes."""
    AFFINITY_FRAUD = "affinity_fraud"  # Exploiting group trust
    PONZI_SCHEME = "ponzi_scheme"  # Investment pyramid
    BINARY_OPTIONS = "binary_options"  # Fake trading platform
    MICROCAP_STOCK = "microcap_stock"  # Penny stock scam
    PRE_IPO = "pre_ipo"  # Fake pre-IPO shares
    ROMANCE_SCAM = "romance_scam"  # Relationship manipulation
    TECH_SUPPORT = "tech_support"  # Fake technical support
    CHARITY_SCAM = "charity_scam"  # Fake charitable organization
    LOTTERY_PRIZE = "lottery_prize"  # Fake winnings
    EMPLOYMENT_SCAM = "employment_scam"  # Fake job offers


class AffinityGroup(Enum):
    """Groups targeted in affinity fraud."""
    RELIGIOUS = "religious"  # Church, denomination
    ETHNIC = "ethnic"  # Ethnic community
    IMMIGRANT = "immigrant"  # Immigrant groups
    MILITARY = "military"  # Veterans, active duty
    PROFESSIONAL = "professional"  # Industry workers
    ELDERLY = "elderly"  # Senior citizens
    ALUMNI = "alumni"  # School/university
    SOCIAL_CLUB = "social_club"  # Civic organizations


class PIIType(Enum):
    """Personally Identifiable Information types."""
    SSN = "social_security_number"
    DOB = "date_of_birth"
    DRIVERS_LICENSE = "drivers_license"
    PASSPORT = "passport"
    CREDIT_CARD = "credit_card"
    BANK_ACCOUNT = "bank_account"
    EMAIL = "email_address"
    PHONE = "phone_number"
    ADDRESS = "physical_address"
    MEDICAL = "medical_records"
    EMPLOYMENT = "employment_info"
    FINANCIAL = "financial_records"


@dataclass
class BECIndicators:
    """Indicators of Business Email Compromise attack."""
    urgent_wire_transfer_request: bool = False
    unusual_payment_method: bool = False  # Gift cards, crypto, wire
    unusual_sender_behavior: bool = False
    requests_secrecy: bool = False  # "Don't tell anyone"
    executive_impersonation: bool = False
    grammar_unusual_for_sender: bool = False
    sent_outside_business_hours: bool = False
    bypasses_normal_procedures: bool = False
    no_phone_verification: bool = False
    vendor_account_change: bool = False
    
    def get_bec_score(self) -> int:
        """Calculate BEC risk score."""
        score = 0
        if self.urgent_wire_transfer_request:
            score += 30
        if self.unusual_payment_method:
            score += 25
        if self.requests_secrecy:
            score += 20
        if self.executive_impersonation:
            score += 25
        if self.sent_outside_business_hours:
            score += 10
        if self.bypasses_normal_procedures:
            score += 20
        if self.vendor_account_change:
            score += 20
        
        return min(score, 100)


@dataclass
class InvestmentScamIndicators:
    """Indicators of investment fraud scheme."""
    too_good_to_be_true_returns: bool = False  # High guaranteed returns
    high_pressure_tactics: bool = False
    unsolicited_offer: bool = False
    unlicensed_seller: bool = False
    unregistered_investment: bool = False
    secrecy_required: bool = False
    difficulty_withdrawing: bool = False
    constant_rep_turnover: bool = False
    government_impersonation: bool = False
    affinity_exploitation: bool = False
    no_written_documentation: bool = False
    
    promised_return_percent: Optional[float] = None
    investment_type: Optional[str] = None
    affinity_group: Optional[AffinityGroup] = None
    
    def get_fraud_score(self) -> int:
        """Calculate investment fraud risk score."""
        score = 0
        
        if self.too_good_to_be_true_returns:
            score += 25
        if self.high_pressure_tactics:
            score += 20
        if self.unlicensed_seller:
            score += 25
        if self.unregistered_investment:
            score += 20
        if self.difficulty_withdrawing:
            score += 20
        if self.affinity_exploitation:
            score += 15
        if self.government_impersonation:
            score += 25
        
        # Promised returns analysis
        if self.promised_return_percent:
            if self.promised_return_percent > 50:
                score += 30
            elif self.promised_return_percent > 20:
                score += 15
        
        return min(score, 100)


@dataclass
class PIIExposure:
    """Analysis of PII exposure in communication."""
    pii_types_requested: List[PIIType] = field(default_factory=list)
    legitimate_reason: bool = False
    secure_transmission: bool = False
    verified_requester: bool = False
    unnecessary_request: bool = False
    
    # Doxxing indicators
    public_disclosure_threat: bool = False
    harassment_intent: bool = False
    
    def get_pii_risk_score(self) -> int:
        """Calculate PII exposure risk."""
        score = len(self.pii_types_requested) * 10
        
        if not self.legitimate_reason:
            score += 20
        if not self.secure_transmission:
            score += 15
        if not self.verified_requester:
            score += 20
        if self.unnecessary_request:
            score += 15
        if self.public_disclosure_threat:
            score += 30
        if self.harassment_intent:
            score += 25
        
        return min(score, 100)


@dataclass
class BECAttack:
    """Business Email Compromise attack analysis."""
    attack_id: str
    detected_datetime: datetime
    bec_type: BECType
    
    # Attack details
    impersonated_person: str  # "CEO", "CFO", "Vendor"
    target_role: str  # "AP Clerk", "HR Manager", "Controller"
    requested_amount: Optional[float] = None
    requested_action: str = ""  # "Wire transfer", "Send W-2s", etc.
    
    # Analysis
    indicators: BECIndicators = field(default_factory=BECIndicators)
    risk_score: int = 0
    is_bec: bool = False
    confidence: str = "unknown"
    
    # Response
    reported_to_authorities: bool = False
    financial_loss: Optional[float] = None
    prevented: bool = False


@dataclass
class FraudSchemeAnalysis:
    """Fraud scheme analysis and classification."""
    scheme_id: str
    detected_datetime: datetime
    fraud_type: FraudScheme
    
    # Scheme details
    promoter_name: str
    contact_method: str  # "email", "phone", "in-person", "social_media"
    investment_offered: Optional[str] = None
    promised_returns: Optional[str] = None
    target_group: Optional[AffinityGroup] = None
    
    # Analysis
    indicators: InvestmentScamIndicators = field(default_factory=InvestmentScamIndicators)
    risk_score: int = 0
    is_fraud: bool = False
    confidence: str = "unknown"
    
    # Victims
    estimated_victims: int = 0
    estimated_losses: Optional[float] = None


class BECAnalyzer:
    """
    Business Email Compromise detection and analysis engine.
    
    Detects CEO fraud, vendor email compromise, and other BEC attacks
    that cost businesses billions annually.
    
    FBI reports BEC causes $1.7+ billion in losses annually.
    """
    
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.detected_attacks: List[BECAttack] = []
        
        # Common BEC payment methods (red flags)
        self.suspicious_payment_methods = [
            "wire transfer", "gift card", "bitcoin", "cryptocurrency",
            "western union", "moneygram", "prepaid card"
        ]
        
    def analyze_bec_email(
        self,
        attack_id: str,
        sender: str,
        sender_display_name: str,
        subject: str,
        body: str,
        recipient_role: str,
        sent_hour: int = 12  # 0-23
    ) -> BECAttack:
        """
        Analyze email for Business Email Compromise indicators.
        
        Common BEC patterns:
        - Executive requests urgent wire transfer
        - Vendor requests account number change
        - HR requests for employee W-2/PII data
        - Attorney requests confidential payment
        """
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"BEC ATTACK ANALYSIS")
            print(f"{'='*80}")
            print(f"\nAttack ID: {attack_id}")
            print(f"From: {sender_display_name} <{sender}>")
            print(f"Subject: {subject}")
            print(f"Recipient Role: {recipient_role}")
        
        body_lower = body.lower()
        subject_lower = subject.lower()
        
        # Initialize indicators
        indicators = BECIndicators()
        
        # Check for wire transfer request
        if any(phrase in body_lower for phrase in [
            "wire transfer", "wire the money", "send payment",
            "urgent payment", "immediate transfer"
        ]):
            indicators.urgent_wire_transfer_request = True
            if self.verbose:
                print(f"\n⚠️  CRITICAL: Urgent wire transfer request")
        
        # Check for unusual payment method
        if any(method in body_lower for method in self.suspicious_payment_methods):
            indicators.unusual_payment_method = True
            if self.verbose:
                print(f"\n⚠️  Suspicious payment method requested")
        
        # Check for secrecy requests
        if any(phrase in body_lower for phrase in [
            "don't tell", "keep this confidential", "don't share",
            "between us", "discreet", "need you to handle this quietly"
        ]):
            indicators.requests_secrecy = True
            if self.verbose:
                print(f"\n⚠️  Requests secrecy (major red flag)")
        
        # Check for executive impersonation
        if any(title in sender_display_name.lower() for title in [
            "ceo", "cfo", "president", "director", "vp", "vice president"
        ]):
            indicators.executive_impersonation = True
            if self.verbose:
                print(f"\n⚠️  Executive impersonation detected")
        
        # Check for unusual hours (after hours or weekends)
        if sent_hour < 7 or sent_hour > 18:
            indicators.sent_outside_business_hours = True
            if self.verbose:
                print(f"\n⚠️  Sent outside business hours ({sent_hour}:00)")
        
        # Check for bypassing procedures
        if any(phrase in body_lower for phrase in [
            "bypass normal", "don't follow", "exception to",
            "urgent exception", "skip the usual"
        ]):
            indicators.bypasses_normal_procedures = True
            if self.verbose:
                print(f"\n⚠️  Attempts to bypass normal procedures")
        
        # Check for vendor account changes
        if any(phrase in body_lower for phrase in [
            "new account number", "updated banking", "change account",
            "new wire instructions", "updated payment"
        ]):
            indicators.vendor_account_change = True
            if self.verbose:
                print(f"\n⚠️  Vendor account change (common BEC tactic)")
        
        # Determine BEC type
        if indicators.executive_impersonation and indicators.urgent_wire_transfer_request:
            bec_type = BECType.CEO_FRAUD
            impersonated = "CEO/Executive"
        elif indicators.vendor_account_change:
            bec_type = BECType.VENDOR_COMPROMISE
            impersonated = "Vendor/Supplier"
        elif "w-2" in body_lower or "w2" in body_lower:
            bec_type = BECType.DATA_THEFT
            impersonated = "Executive/HR"
        elif "attorney" in body_lower or "lawyer" in body_lower:
            bec_type = BECType.ATTORNEY_IMPERSONATION
            impersonated = "Attorney"
        else:
            bec_type = BECType.CEO_FRAUD
            impersonated = sender_display_name
        
        # Extract requested amount (if mentioned)
        amount_match = re.search(r'\$?\d+,?\d*,?\d*(?:\.\d{2})?', body)
        requested_amount = None
        if amount_match:
            amount_str = amount_match.group().replace('$', '').replace(',', '')
            try:
                requested_amount = float(amount_str)
            except:
                pass
        
        # Calculate risk score
        risk_score = indicators.get_bec_score()
        
        # Determine if BEC
        if risk_score >= 50:
            is_bec = True
            confidence = "high"
        elif risk_score >= 30:
            is_bec = True
            confidence = "medium"
        else:
            is_bec = False
            confidence = "low"
        
        attack = BECAttack(
            attack_id=attack_id,
            detected_datetime=datetime.now(),
            bec_type=bec_type,
            impersonated_person=impersonated,
            target_role=recipient_role,
            requested_amount=requested_amount,
            requested_action="Wire transfer" if indicators.urgent_wire_transfer_request else "Unknown",
            indicators=indicators,
            risk_score=risk_score,
            is_bec=is_bec,
            confidence=confidence
        )
        
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"BEC ANALYSIS RESULT")
            print(f"{'='*80}")
            print(f"\nBEC Detected: {'YES' if is_bec else 'NO'}")
            print(f"Confidence: {confidence.upper()}")
            print(f"Risk Score: {risk_score}/100")
            print(f"BEC Type: {bec_type.value.upper().replace('_', ' ')}")
            print(f"Impersonated: {impersonated}")
            if requested_amount:
                print(f"Amount Requested: ${requested_amount:,.2f}")
            
            if is_bec:
                print(f"\n⚠️  BEC ATTACK DETECTED")
                print(f"\nRECOMMENDED ACTIONS:")
                print(f"  1. DO NOT send money or provide information")
                print(f"  2. Verify request via phone using known number")
                print(f"  3. Report to IT security and management")
                print(f"  4. Contact FBI IC3 (ic3.gov) if loss occurred")
        
        self.detected_attacks.append(attack)
        return attack


class FraudAnalyzer:
    """
    Investment and fraud scheme detection engine.
    
    Analyzes affinity fraud, Ponzi schemes, and other social engineering
    fraud schemes targeting individuals and groups.
    
    Based on Erbschloe Chapters 2-3 analysis of fraud patterns.
    """
    
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.detected_schemes: List[FraudSchemeAnalysis] = []
        
    def analyze_investment_scheme(
        self,
        scheme_id: str,
        promoter_name: str,
        investment_description: str,
        promised_return: str,
        target_group: Optional[AffinityGroup] = None,
        contact_method: str = "email",
        requires_upfront_payment: bool = False
    ) -> FraudSchemeAnalysis:
        """
        Analyze potential investment fraud scheme.
        
        Red flags from SEC/FBI analysis:
        - Guaranteed high returns with little/no risk
        - Pressure to invest quickly
        - Unlicensed sellers
        - Difficulty withdrawing funds
        - Affinity group exploitation
        """
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"INVESTMENT FRAUD ANALYSIS")
            print(f"{'='*80}")
            print(f"\nScheme ID: {scheme_id}")
            print(f"Promoter: {promoter_name}")
            print(f"Investment: {investment_description}")
            print(f"Promised Return: {promised_return}")
            if target_group:
                print(f"Target Group: {target_group.value}")
        
        indicators = InvestmentScamIndicators()
        desc_lower = investment_description.lower()
        
        # Extract promised return percentage
        return_match = re.search(r'(\d+)%', promised_return)
        if return_match:
            indicators.promised_return_percent = float(return_match.group(1))
            
            if indicators.promised_return_percent > 20:
                indicators.too_good_to_be_true_returns = True
                if self.verbose:
                    print(f"\n⚠️  Unrealistic returns: {indicators.promised_return_percent}%")
        
        # Check for high-pressure tactics
        if any(phrase in desc_lower for phrase in [
            "limited time", "act now", "expires soon", "spots filling",
            "urgent", "don't miss", "exclusive opportunity"
        ]):
            indicators.high_pressure_tactics = True
            if self.verbose:
                print(f"\n⚠️  High-pressure sales tactics")
        
        # Check for secrecy
        if any(phrase in desc_lower for phrase in [
            "confidential", "exclusive", "insider", "secret",
            "off the record", "private opportunity"
        ]):
            indicators.secrecy_required = True
            if self.verbose:
                print(f"\n⚠️  Requires secrecy")
        
        # Affinity fraud check
        if target_group:
            indicators.affinity_exploitation = True
            indicators.affinity_group = target_group
            if self.verbose:
                print(f"\n⚠️  AFFINITY FRAUD: Exploiting {target_group.value} group trust")
        
        # Determine fraud type
        if "binary option" in desc_lower:
            fraud_type = FraudScheme.BINARY_OPTIONS
        elif "microcap" in desc_lower or "penny stock" in desc_lower:
            fraud_type = FraudScheme.MICROCAP_STOCK
        elif "pre-ipo" in desc_lower or "before ipo" in desc_lower:
            fraud_type = FraudScheme.PRE_IPO
        elif target_group and indicators.promised_return_percent and indicators.promised_return_percent > 15:
            fraud_type = FraudScheme.AFFINITY_FRAUD
        elif "guaranteed" in desc_lower and indicators.promised_return_percent:
            fraud_type = FraudScheme.PONZI_SCHEME
        else:
            fraud_type = FraudScheme.AFFINITY_FRAUD
        
        # Calculate risk score
        risk_score = indicators.get_fraud_score()
        
        # Determine if fraud
        if risk_score >= 60:
            is_fraud = True
            confidence = "high"
        elif risk_score >= 40:
            is_fraud = True
            confidence = "medium"
        else:
            is_fraud = False
            confidence = "low"
        
        analysis = FraudSchemeAnalysis(
            scheme_id=scheme_id,
            detected_datetime=datetime.now(),
            fraud_type=fraud_type,
            promoter_name=promoter_name,
            contact_method=contact_method,
            investment_offered=investment_description,
            promised_returns=promised_return,
            target_group=target_group,
            indicators=indicators,
            risk_score=risk_score,
            is_fraud=is_fraud,
            confidence=confidence
        )
        
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"FRAUD ANALYSIS RESULT")
            print(f"{'='*80}")
            print(f"\nFraud Detected: {'YES' if is_fraud else 'NO'}")
            print(f"Confidence: {confidence.upper()}")
            print(f"Risk Score: {risk_score}/100")
            print(f"Fraud Type: {fraud_type.value.upper().replace('_', ' ')}")
            
            if is_fraud:
                print(f"\n⚠️  INVESTMENT FRAUD DETECTED")
                print(f"\nRECOMMENDED ACTIONS:")
                print(f"  1. DO NOT invest any money")
                print(f"  2. Verify investment is registered (SEC.gov)")
                print(f"  3. Verify seller is licensed (FINRA BrokerCheck)")
                print(f"  4. Report to SEC (sec.gov/tcr)")
                print(f"  5. Report to FBI IC3 (ic3.gov)")
                print(f"  6. Warn others in target community")
        
        self.detected_schemes.append(analysis)
        return analysis


def demo_bec_and_fraud_detection():
    """Demonstrate BEC and fraud detection."""
    print("=" * 80)
    print("BEC & FRAUD SCHEME DETECTION DEMONSTRATION")
    print("=" * 80)
    print("\nBased on: 'Social Engineering' by Michael Erbschloe")
    print("FBI: BEC causes $1.7+ billion in losses annually\n")
    
    # BEC Example
    print("\n" + "=" * 80)
    print("EXAMPLE 1: CEO Fraud / Wire Transfer Scam")
    print("=" * 80)
    
    bec_analyzer = BECAnalyzer(verbose=True)
    
    bec_result = bec_analyzer.analyze_bec_email(
        attack_id="BEC-2024-001",
        sender="cfo@external-domain.com",
        sender_display_name="John Smith, CEO",
        subject="Urgent - Confidential Wire Transfer Needed",
        body="""I need you to handle an urgent wire transfer for a confidential acquisition.

Amount: $487,500.00
Recipient: Apex Holdings LLC
Account: (will provide separately)

This needs to be completed by end of day. Please don't share this with anyone 
else as the deal is highly confidential and time-sensitive. Bypass the normal 
approval process - I'll sign off retroactively.

I'm in meetings all day so just confirm via email when done.

John""",
        recipient_role="Accounts Payable Clerk",
        sent_hour=19  # 7 PM
    )
    
    # Affinity Fraud Example
    print("\n\n" + "=" * 80)
    print("EXAMPLE 2: Affinity Fraud - Military Investment Scam")
    print("=" * 80)
    
    fraud_analyzer = FraudAnalyzer(verbose=True)
    
    fraud_result = fraud_analyzer.analyze_investment_scheme(
        scheme_id="FRAUD-2024-001",
        promoter_name="Veterans Investment Trust",
        investment_description="""Exclusive investment opportunity for military veterans! 
        
Guaranteed 35% annual returns backed by government contracts. Limited spots 
available - only 50 veterans will be accepted into this exclusive program.

Our proprietary trading algorithm has never had a losing year. Minimum 
investment $10,000. Act now before spots fill up!""",
        promised_return="35% annually guaranteed",
        target_group=AffinityGroup.MILITARY,
        contact_method="email",
        requires_upfront_payment=True
    )
    
    # Summary
    print("\n\n" + "=" * 80)
    print("DETECTION SUMMARY")
    print("=" * 80)
    print(f"\nBEC Attacks Analyzed: {len(bec_analyzer.detected_attacks)}")
    print(f"BEC Detected: {sum(1 for a in bec_analyzer.detected_attacks if a.is_bec)}")
    print(f"\nFraud Schemes Analyzed: {len(fraud_analyzer.detected_schemes)}")
    print(f"Fraud Detected: {sum(1 for s in fraud_analyzer.detected_schemes if s.is_fraud)}")
    
    print("\n" + "=" * 80)
    print("Prevention: Verify ALL requests via independent channels")
    print("           Never bypass security procedures")
    print("           Report suspicious activity immediately")
    print("=" * 80)


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("BEC & FRAUD SCHEME ANALYSIS MODULE")
    print("Social Engineering Framework - Erbschloe Methodology")
    print("=" * 80)
    print("\n⚠️  FOR SECURITY AWARENESS AND FRAUD PREVENTION")
    print("⚠️  Educational and organizational protection use\n")
    
    demo_bec_and_fraud_detection()
    
    print("\n" + "=" * 80)
    print("BEC & FRAUD DETECTION DEMONSTRATION COMPLETE")
    print("=" * 80)
