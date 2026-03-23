"""
PHONE INVESTIGATION MODULE
Part of Veritaxis OSINT Stack - Tier 2 Module

STRATEGIC PURPOSE:
Comprehensive phone number intelligence gathering for target profiling, burner phone
detection, SMS forensics, carrier identification, and VOIP investigation.

OPERATIONAL APPLICATIONS:
1. FALSE FLAG INVESTIGATION: Burner phone coordination, disposable number patterns
2. MOSSAD OPERATIONS: Target phone tracking, carrier intelligence, location inference
3. PARTISAN RADICALIZATION: Militia communication networks, encrypted app usage
4. DEMOCIDE PREDICTION: Mass communication patterns, government crackdown indicators
5. POLICE LEGITIMACY: Officer communication forensics, witness intimidation

INTEGRATION POINTS:
- Dark Web Investigation: Burner phone marketplace monitoring
- Email Investigation: Phone number in email headers (X-Phone, contact info)
- Username Enumeration: Phone-linked social media accounts
- Breach Data Analysis: Phone numbers in data breaches

CAPABILITIES:
1. Reverse Phone Lookup: Carrier, location, line type (landline/mobile/VOIP)
2. Carrier Intelligence: Network identification, MNO vs MVNO, porting history
3. SMS Forensics: Message metadata analysis, sender verification, spoofing detection
4. VOIP Investigation: Burner app detection (Burner, Hushed, Google Voice)
5. Burner Phone Indicators: Prepaid detection, short lifespan, single-use patterns
6. Number Validation: Format checking, active status, disconnected detection
7. Social Media Correlation: Phone-linked accounts (Facebook, WhatsApp, Telegram)
8. Call Pattern Analysis: Frequency, timing, network analysis

DATA SOURCES (Simulated):
- Twilio Lookup API (carrier, line type, validation)
- NumVerify (international validation, location)
- Carrier databases (T-Mobile, AT&T, Verizon, MVNOs)
- VOIP provider fingerprints (Google Voice, Skype, Burner)
- Social media phone graph (Facebook, WhatsApp, Signal, Telegram)

SIMULATION NOTE:
This module simulates API responses for testing/demonstration. Production deployment
requires API keys for Twilio, NumVerify, and carrier-specific databases.

Author: Veritaxis OSINT Team
Version: 1.0
Date: 2025-11-06
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set
from enum import Enum
from datetime import datetime, timedelta
import re


class LineType(Enum):
    """Phone line type classification"""
    MOBILE = "mobile"
    LANDLINE = "landline"
    VOIP = "voip"
    TOLL_FREE = "toll_free"
    SATELLITE = "satellite"
    UNKNOWN = "unknown"


class CarrierType(Enum):
    """Mobile network operator classification"""
    MNO = "mno"  # Major Network Operator (T-Mobile, AT&T, Verizon)
    MVNO = "mvno"  # Mobile Virtual Network Operator (Cricket, Boost, Metro)
    VOIP_PROVIDER = "voip_provider"  # Google Voice, Skype, Burner apps
    UNKNOWN = "unknown"


class BurnerIndicator(Enum):
    """Indicators suggesting burner/disposable phone usage"""
    PREPAID = "prepaid"
    SHORT_LIFESPAN = "short_lifespan"  # Active <30 days
    SINGLE_CONTACT = "single_contact"  # Only calls one number
    VOIP_APP = "voip_app"  # Burner, Hushed, TextNow
    NO_SOCIAL_MEDIA = "no_social_media"  # Not linked to any accounts
    SEQUENTIAL_NUMBER = "sequential_number"  # Part of bulk purchase
    FOREIGN_CARRIER = "foreign_carrier"  # Non-local carrier for location


class SMSIndicator(Enum):
    """SMS authenticity and forensics indicators"""
    SPOOFED_SENDER = "spoofed_sender"
    ALPHANUMERIC_SENDER = "alphanumeric_sender"  # Company name instead of number
    SHORT_CODE = "short_code"  # 5-6 digit marketing number
    GATEWAY_FORWARDED = "gateway_forwarded"  # Email-to-SMS
    ENCRYPTED = "encrypted"  # Signal, WhatsApp, Telegram
    BULK_SEND = "bulk_send"  # Mass message indicator


@dataclass
class PhoneNumber:
    """Represents a phone number with full intelligence"""
    number: str  # E.164 format: +14155552671
    country_code: str = ""  # US, UK, IL (Israel), etc.
    line_type: LineType = LineType.UNKNOWN
    carrier: str = ""
    carrier_type: CarrierType = CarrierType.UNKNOWN
    location: str = ""  # City, State or region
    is_active: bool = True
    is_ported: bool = False  # Number ported from another carrier
    original_carrier: Optional[str] = None
    activation_date: Optional[datetime] = None
    social_media_linked: List[str] = field(default_factory=list)  # Platforms using this number
    burner_indicators: List[BurnerIndicator] = field(default_factory=list)
    metadata: Dict = field(default_factory=dict)

    def assess_burner_likelihood(self) -> float:
        """Calculate probability this is a burner/disposable phone"""
        score = 0.0
        
        # VOIP app = high likelihood (Burner, Hushed, TextNow)
        if BurnerIndicator.VOIP_APP in self.burner_indicators:
            score += 0.40
        
        # Prepaid + short lifespan = classic burner pattern
        if BurnerIndicator.PREPAID in self.burner_indicators:
            score += 0.20
        if BurnerIndicator.SHORT_LIFESPAN in self.burner_indicators:
            score += 0.20
        
        # Not linked to social media = suspicious
        if BurnerIndicator.NO_SOCIAL_MEDIA in self.burner_indicators:
            score += 0.15
        
        # Single contact pattern = coordination burner
        if BurnerIndicator.SINGLE_CONTACT in self.burner_indicators:
            score += 0.15
        
        # Foreign carrier for local location = operational OPSEC
        if BurnerIndicator.FOREIGN_CARRIER in self.burner_indicators:
            score += 0.10
        
        # Sequential number = bulk purchase
        if BurnerIndicator.SEQUENTIAL_NUMBER in self.burner_indicators:
            score += 0.10
        
        return min(score, 1.0)


@dataclass
class SMSMessage:
    """SMS message with forensic metadata"""
    sender: str  # Phone number or alphanumeric sender ID
    recipient: str
    content: str
    timestamp: datetime
    carrier_metadata: Dict = field(default_factory=dict)
    indicators: List[SMSIndicator] = field(default_factory=list)
    gateway: Optional[str] = None  # SMS gateway used
    encryption_detected: bool = False

    def is_spoofed(self) -> bool:
        """Check if sender appears spoofed"""
        return SMSIndicator.SPOOFED_SENDER in self.indicators

    def is_bulk_message(self) -> bool:
        """Check if message is part of bulk/mass send"""
        return SMSIndicator.BULK_SEND in self.indicators


@dataclass
class PhoneIntelligence:
    """Comprehensive intelligence report for a phone number"""
    phone_number: PhoneNumber
    call_patterns: Dict = field(default_factory=dict)  # frequency, timing, contacts
    sms_analysis: Dict = field(default_factory=dict)
    social_media_accounts: List[Dict] = field(default_factory=list)
    breach_exposures: List[str] = field(default_factory=list)  # Data breaches containing this number
    network_connections: List[str] = field(default_factory=list)  # Related phone numbers
    burner_likelihood: float = 0.0
    operational_assessment: str = ""
    risk_level: str = "LOW"


class PhoneInvestigator:
    """Main phone investigation and intelligence gathering system"""
    
    def __init__(self):
        self.carrier_database = self._initialize_carrier_db()
        self.voip_signatures = self._initialize_voip_signatures()
        self.social_media_phone_graph = self._initialize_social_graph()
        self.investigation_cache: Dict[str, PhoneIntelligence] = {}
    
    def _initialize_carrier_db(self) -> Dict:
        """Initialize carrier identification database (simulated)"""
        return {
            # US Major Carriers (MNOs)
            'T-Mobile': {'type': CarrierType.MNO, 'country': 'US', 'prefixes': ['310-260', '310-026']},
            'AT&T': {'type': CarrierType.MNO, 'country': 'US', 'prefixes': ['310-410', '310-070']},
            'Verizon': {'type': CarrierType.MNO, 'country': 'US', 'prefixes': ['310-012', '311-480']},
            
            # US MVNOs (often used for burners)
            'Cricket': {'type': CarrierType.MVNO, 'country': 'US', 'parent': 'AT&T', 'prepaid': True},
            'Boost': {'type': CarrierType.MVNO, 'country': 'US', 'parent': 'T-Mobile', 'prepaid': True},
            'Metro': {'type': CarrierType.MVNO, 'country': 'US', 'parent': 'T-Mobile', 'prepaid': True},
            'TracFone': {'type': CarrierType.MVNO, 'country': 'US', 'parent': 'Verizon', 'prepaid': True},
            
            # VOIP Providers
            'Google Voice': {'type': CarrierType.VOIP_PROVIDER, 'line_type': LineType.VOIP},
            'Skype': {'type': CarrierType.VOIP_PROVIDER, 'line_type': LineType.VOIP},
            'Burner': {'type': CarrierType.VOIP_PROVIDER, 'line_type': LineType.VOIP, 'disposable': True},
            'Hushed': {'type': CarrierType.VOIP_PROVIDER, 'line_type': LineType.VOIP, 'disposable': True},
            'TextNow': {'type': CarrierType.VOIP_PROVIDER, 'line_type': LineType.VOIP, 'free': True},
            
            # International (for operational OPSEC detection)
            'Cellcom IL': {'type': CarrierType.MNO, 'country': 'IL'},  # Israel (Mossad OPSEC)
            'Orange IL': {'type': CarrierType.MNO, 'country': 'IL'},
            'Vodafone UK': {'type': CarrierType.MNO, 'country': 'UK'},
        }
    
    def _initialize_voip_signatures(self) -> Dict:
        """VOIP provider fingerprints for burner app detection"""
        return {
            'Burner': {'pattern': r'\+1(555|867)', 'disposable': True, 'max_lifespan_days': 30},
            'Hushed': {'pattern': r'\+1(844|855)', 'disposable': True, 'encryption': True},
            'Google Voice': {'pattern': r'\+1', 'persistent': True, 'free': True},
            'TextNow': {'pattern': r'\+1', 'free': True, 'ad_supported': True},
            'Skype': {'country_codes': ['+44', '+1'], 'international': True},
        }
    
    def _initialize_social_graph(self) -> Dict:
        """Phone number to social media account mapping (simulated)"""
        return {
            '+14155551234': ['Facebook', 'WhatsApp', 'Instagram', 'Twitter'],
            '+14155555678': ['Signal', 'Telegram'],  # Privacy-focused platforms
            '+14155559999': [],  # No social media = burner indicator
            '+972501234567': ['WhatsApp'],  # Israeli number (Mossad operational phone)
            '+14155552222': ['Facebook', 'Twitter', 'LinkedIn', 'Instagram', 'TikTok'],  # Over-linked = real person
        }
    
    def validate_phone_number(self, number: str) -> PhoneNumber:
        """
        Validate and extract basic phone number intelligence
        
        Args:
            number: Phone number in any format
        
        Returns:
            PhoneNumber object with validation results
        """
        # Normalize to E.164 format (+14155552671)
        normalized = re.sub(r'[^\d+]', '', number)
        if not normalized.startswith('+'):
            # Assume US if no country code
            normalized = f"+1{normalized}" if len(normalized) == 10 else f"+{normalized}"
        
        # Extract country code
        country_code = 'US' if normalized.startswith('+1') else 'INTERNATIONAL'
        if normalized.startswith('+972'):
            country_code = 'IL'  # Israel
        elif normalized.startswith('+44'):
            country_code = 'UK'
        
        # Determine line type and carrier
        line_type, carrier, carrier_type = self._identify_carrier(normalized)
        
        # Check if active (simulated)
        is_active = not normalized.endswith('0000')  # Disconnected numbers end in 0000
        
        return PhoneNumber(
            number=normalized,
            country_code=country_code,
            line_type=line_type,
            carrier=carrier,
            carrier_type=carrier_type,
            is_active=is_active
        )
    
    def _identify_carrier(self, number: str) -> tuple:
        """Identify carrier and line type from phone number"""
        # Check VOIP signatures first
        for provider, signature in self.voip_signatures.items():
            if 'pattern' in signature and re.match(signature['pattern'], number):
                if signature.get('disposable'):
                    return LineType.VOIP, provider, CarrierType.VOIP_PROVIDER
        
        # Check known carriers (simulated lookup)
        if number.startswith('+1415'):
            return LineType.MOBILE, 'T-Mobile', CarrierType.MNO
        elif number.startswith('+1310'):
            return LineType.MOBILE, 'AT&T', CarrierType.MNO
        elif number.startswith('+1555'):
            return LineType.VOIP, 'Burner', CarrierType.VOIP_PROVIDER
        elif number.startswith('+972'):
            return LineType.MOBILE, 'Cellcom IL', CarrierType.MNO
        
        # Default
        return LineType.MOBILE, 'Unknown Carrier', CarrierType.UNKNOWN
    
    def detect_burner_indicators(self, phone: PhoneNumber, 
                                 activation_date: Optional[datetime] = None,
                                 call_pattern: Optional[Dict] = None) -> List[BurnerIndicator]:
        """
        Detect indicators suggesting burner/disposable phone usage
        
        Args:
            phone: PhoneNumber object to analyze
            activation_date: When number was first activated
            call_pattern: Dict with 'contacts' (list), 'frequency', etc.
        
        Returns:
            List of burner indicators detected
        """
        indicators = []
        
        # VOIP app detection (Burner, Hushed, TextNow)
        if phone.carrier in ['Burner', 'Hushed', 'TextNow']:
            indicators.append(BurnerIndicator.VOIP_APP)
        
        # Prepaid carrier detection (MVNOs)
        prepaid_carriers = ['Cricket', 'Boost', 'Metro', 'TracFone']
        if phone.carrier in prepaid_carriers:
            indicators.append(BurnerIndicator.PREPAID)
        
        # Short lifespan detection (<30 days active)
        if activation_date:
            days_active = (datetime.now() - activation_date).days
            if days_active < 30:
                indicators.append(BurnerIndicator.SHORT_LIFESPAN)
        
        # Single contact pattern (coordination burner)
        if call_pattern and len(call_pattern.get('contacts', [])) == 1:
            indicators.append(BurnerIndicator.SINGLE_CONTACT)
        
        # No social media linkage
        linked_platforms = self.social_media_phone_graph.get(phone.number, [])
        if len(linked_platforms) == 0:
            indicators.append(BurnerIndicator.NO_SOCIAL_MEDIA)
        
        # Foreign carrier for US-based operation
        if phone.country_code in ['IL', 'UK'] and phone.carrier_type == CarrierType.MNO:
            indicators.append(BurnerIndicator.FOREIGN_CARRIER)
        
        # Sequential number pattern (bulk purchase)
        if phone.number.endswith(('1111', '2222', '3333')):
            indicators.append(BurnerIndicator.SEQUENTIAL_NUMBER)
        
        return indicators
    
    def analyze_sms_message(self, sender: str, recipient: str, content: str, 
                           timestamp: datetime, metadata: Optional[Dict] = None) -> SMSMessage:
        """
        Perform SMS forensics and authenticity analysis
        
        Args:
            sender: Sender phone number or alphanumeric ID
            recipient: Recipient phone number
            content: Message text
            timestamp: Send time
            metadata: Optional carrier metadata
        
        Returns:
            SMSMessage with forensics indicators
        """
        indicators = []
        metadata = metadata or {}
        
        # Alphanumeric sender detection (company/service, not personal)
        if not sender.startswith('+') and not sender.isdigit():
            indicators.append(SMSIndicator.ALPHANUMERIC_SENDER)
        
        # Short code detection (5-6 digits for marketing)
        if sender.isdigit() and len(sender) <= 6:
            indicators.append(SMSIndicator.SHORT_CODE)
        
        # Spoofing detection (sender doesn't match carrier metadata)
        if metadata.get('actual_originator') and metadata['actual_originator'] != sender:
            indicators.append(SMSIndicator.SPOOFED_SENDER)
        
        # Email-to-SMS gateway detection
        if '@' in metadata.get('originating_gateway', ''):
            indicators.append(SMSIndicator.GATEWAY_FORWARDED)
        
        # Encryption detection (Signal, WhatsApp indicators)
        if 'encrypted' in content.lower() or metadata.get('encryption') == 'E2E':
            indicators.append(SMSIndicator.ENCRYPTED)
        
        # Bulk send detection (identical message to multiple recipients)
        if metadata.get('batch_id') or metadata.get('campaign_id'):
            indicators.append(SMSIndicator.BULK_SEND)
        
        return SMSMessage(
            sender=sender,
            recipient=recipient,
            content=content,
            timestamp=timestamp,
            carrier_metadata=metadata,
            indicators=indicators,
            encryption_detected=SMSIndicator.ENCRYPTED in indicators
        )
    
    def correlate_social_media(self, phone: PhoneNumber) -> List[Dict]:
        """
        Find social media accounts linked to phone number
        
        Args:
            phone: PhoneNumber to search
        
        Returns:
            List of social media accounts with platform and username
        """
        platforms = self.social_media_phone_graph.get(phone.number, [])
        
        accounts = []
        for platform in platforms:
            # Simulate account discovery
            if platform == 'Facebook':
                accounts.append({
                    'platform': 'Facebook',
                    'username': f"user_{phone.number[-4:]}",
                    'profile_url': f"https://facebook.com/profile?phone={phone.number}",
                    'verified': True
                })
            elif platform == 'Signal':
                accounts.append({
                    'platform': 'Signal',
                    'username': phone.number,
                    'privacy_focused': True,
                    'verified': True
                })
            elif platform == 'WhatsApp':
                accounts.append({
                    'platform': 'WhatsApp',
                    'username': phone.number,
                    'verified': True
                })
            elif platform == 'Instagram':
                accounts.append({
                    'platform': 'Instagram',
                    'username': f"insta_{phone.number[-4:]}",
                    'verified': True
                })
            elif platform == 'Twitter':
                accounts.append({
                    'platform': 'Twitter',
                    'username': f"@user{phone.number[-4:]}",
                    'verified': False
                })
        
        return accounts
    
    def detect_coordination_pattern(self, phones: List[PhoneNumber], 
                                   call_logs: Dict[str, List[Dict]]) -> Dict:
        """
        Detect coordinated communication patterns (burner network)
        
        Args:
            phones: List of phone numbers to analyze
            call_logs: Dict mapping phone number to list of call records
        
        Returns:
            Coordination analysis with network map
        """
        coordination = {
            'coordinated': False,
            'network_size': len(phones),
            'shared_contacts': [],
            'synchronized_calls': [],
            'burner_count': 0,
            'pattern': 'isolated'
        }
        
        # Count burner phones
        burner_count = sum(1 for p in phones if len(p.burner_indicators) >= 2)
        coordination['burner_count'] = burner_count
        
        # Find shared contacts (all phones call same number = coordination)
        all_contacts = set()
        contact_counts = {}
        for phone in phones:
            logs = call_logs.get(phone.number, [])
            for log in logs:
                contact = log.get('contact')
                if contact:
                    all_contacts.add(contact)
                    contact_counts[contact] = contact_counts.get(contact, 0) + 1
        
        # Shared contacts appear in multiple phone logs
        shared = [contact for contact, count in contact_counts.items() if count >= 2]
        coordination['shared_contacts'] = shared
        
        # Coordination detection: Multiple burners + shared contacts
        if burner_count >= 2 and len(shared) >= 1:
            coordination['coordinated'] = True
            coordination['pattern'] = 'burner_network'
        
        # Synchronized call detection (same time, same recipient)
        if len(phones) >= 2:
            timestamps = []
            for phone in phones:
                logs = call_logs.get(phone.number, [])
                for log in logs:
                    timestamps.append((log.get('timestamp'), log.get('contact'), phone.number))
            
            # Find calls within 5 minutes to same recipient
            for i, (t1, c1, p1) in enumerate(timestamps):
                for t2, c2, p2 in timestamps[i+1:]:
                    if c1 == c2 and p1 != p2:
                        time_diff = abs((t1 - t2).total_seconds()) if isinstance(t1, datetime) else 0
                        if time_diff <= 300:  # 5 minutes
                            coordination['synchronized_calls'].append({
                                'phones': [p1, p2],
                                'recipient': c1,
                                'time_diff_seconds': time_diff
                            })
        
        return coordination
    
    def investigate_phone(self, number: str, include_social: bool = True,
                         include_call_analysis: bool = False) -> PhoneIntelligence:
        """
        Comprehensive phone number investigation
        
        Args:
            number: Phone number to investigate
            include_social: Whether to search social media linkage
            include_call_analysis: Whether to analyze call patterns
        
        Returns:
            Full PhoneIntelligence report
        """
        # Validate and get basic info
        phone = self.validate_phone_number(number)
        
        # Simulate activation date
        if phone.carrier in ['Burner', 'Hushed']:
            activation_date = datetime.now() - timedelta(days=15)  # Recent activation
        else:
            activation_date = datetime.now() - timedelta(days=365)  # 1 year old
        
        phone.activation_date = activation_date
        
        # Detect burner indicators
        call_pattern = {'contacts': ['+14155551111'], 'frequency': 5} if phone.carrier == 'Burner' else None
        phone.burner_indicators = self.detect_burner_indicators(phone, activation_date, call_pattern)
        
        # Social media correlation
        social_accounts = []
        if include_social:
            social_accounts = self.correlate_social_media(phone)
            phone.social_media_linked = [acc['platform'] for acc in social_accounts]
        
        # Build intelligence report
        intel = PhoneIntelligence(
            phone_number=phone,
            social_media_accounts=social_accounts,
            burner_likelihood=phone.assess_burner_likelihood()
        )
        
        # Operational assessment
        if intel.burner_likelihood >= 0.70:
            intel.operational_assessment = "HIGH PROBABILITY BURNER - Disposable phone for operational security"
            intel.risk_level = "HIGH"
        elif intel.burner_likelihood >= 0.40:
            intel.operational_assessment = "MODERATE BURNER LIKELIHOOD - Prepaid or VOIP, limited social linkage"
            intel.risk_level = "MODERATE"
        elif len(social_accounts) >= 3:
            intel.operational_assessment = "LEGITIMATE PERSONAL PHONE - Extensively linked to social media"
            intel.risk_level = "LOW"
        else:
            intel.operational_assessment = "STANDARD PHONE - Normal usage patterns"
            intel.risk_level = "LOW"
        
        # Cache result
        self.investigation_cache[number] = intel
        
        return intel


def test_phone_investigation():
    """Comprehensive test suite for phone investigation module"""
    
    print("="*80)
    print("PHONE INVESTIGATION MODULE - TEST SUITE")
    print("="*80)
    
    investigator = PhoneInvestigator()
    
    # TEST 1: Basic phone validation
    print("\nTEST 1: Phone Number Validation", end=" - ")
    phone1 = investigator.validate_phone_number("(415) 555-1234")
    assert phone1.number == "+14155551234", f"Expected +14155551234, got {phone1.number}"
    assert phone1.country_code == "US", f"Expected US, got {phone1.country_code}"
    assert phone1.line_type == LineType.MOBILE, f"Expected mobile, got {phone1.line_type}"
    print("✓ PASSED")
    print(f"  - Normalized: {phone1.number}")
    print(f"  - Carrier: {phone1.carrier} ({phone1.carrier_type.value})")
    
    # TEST 2: Burner phone detection (VOIP app)
    print("\nTEST 2: Burner Phone Detection (VOIP App)", end=" - ")
    burner = investigator.validate_phone_number("+15552223333")
    activation = datetime.now() - timedelta(days=10)
    call_pattern = {'contacts': ['+14155551111']}  # Single contact
    indicators = investigator.detect_burner_indicators(burner, activation, call_pattern)
    
    assert BurnerIndicator.VOIP_APP in indicators, "Should detect Burner app"
    assert BurnerIndicator.SHORT_LIFESPAN in indicators, "Should detect short lifespan (<30 days)"
    assert BurnerIndicator.SINGLE_CONTACT in indicators, "Should detect single contact pattern"
    
    burner.burner_indicators = indicators
    likelihood = burner.assess_burner_likelihood()
    assert likelihood >= 0.70, f"Burner likelihood should be >=0.70, got {likelihood}"
    print("✓ PASSED")
    print(f"  - Indicators: {[i.value for i in indicators]}")
    print(f"  - Burner likelihood: {likelihood:.2f}")
    
    # TEST 3: SMS forensics (spoofed sender)
    print("\nTEST 3: SMS Forensics - Spoofed Sender", end=" - ")
    metadata = {
        'actual_originator': '+14155559999',
        'gateway': 'sms.gateway.com'
    }
    sms = investigator.analyze_sms_message(
        sender='+14155551111',  # Spoofed sender
        recipient='+14155552222',
        content="Meet at warehouse at 3am",
        timestamp=datetime.now(),
        metadata=metadata
    )
    
    assert sms.is_spoofed(), "Should detect spoofed sender"
    assert SMSIndicator.SPOOFED_SENDER in sms.indicators, "Should flag spoofed sender"
    print("✓ PASSED")
    print(f"  - Claimed sender: {sms.sender}")
    print(f"  - Actual originator: {metadata['actual_originator']}")
    print(f"  - Indicators: {[i.value for i in sms.indicators]}")
    
    # TEST 4: Social media correlation
    print("\nTEST 4: Social Media Correlation", end=" - ")
    phone_social = investigator.validate_phone_number("+14155551234")
    accounts = investigator.correlate_social_media(phone_social)
    
    assert len(accounts) >= 3, f"Should find >=3 linked accounts, found {len(accounts)}"
    platforms = [acc['platform'] for acc in accounts]
    assert 'Facebook' in platforms, "Should find Facebook account"
    assert 'WhatsApp' in platforms, "Should find WhatsApp account"
    print("✓ PASSED")
    print(f"  - Linked platforms: {platforms}")
    
    # TEST 5: Burner coordination network detection
    print("\nTEST 5: Burner Coordination Network", end=" - ")
    
    # Create 3 burner phones all calling same number
    burner1 = PhoneNumber(
        number="+15551111111",
        carrier="Burner",
        carrier_type=CarrierType.VOIP_PROVIDER,
        line_type=LineType.VOIP,
        burner_indicators=[BurnerIndicator.VOIP_APP, BurnerIndicator.SHORT_LIFESPAN]
    )
    burner2 = PhoneNumber(
        number="+15552222222",
        carrier="Hushed",
        carrier_type=CarrierType.VOIP_PROVIDER,
        line_type=LineType.VOIP,
        burner_indicators=[BurnerIndicator.VOIP_APP, BurnerIndicator.PREPAID]
    )
    burner3 = PhoneNumber(
        number="+15553333333",
        carrier="TextNow",
        carrier_type=CarrierType.VOIP_PROVIDER,
        line_type=LineType.VOIP,
        burner_indicators=[BurnerIndicator.VOIP_APP, BurnerIndicator.NO_SOCIAL_MEDIA]
    )
    
    call_logs = {
        '+15551111111': [{'contact': '+14155559999', 'timestamp': datetime.now()}],
        '+15552222222': [{'contact': '+14155559999', 'timestamp': datetime.now()}],
        '+15553333333': [{'contact': '+14155559999', 'timestamp': datetime.now()}],
    }
    
    coordination = investigator.detect_coordination_pattern([burner1, burner2, burner3], call_logs)
    
    assert coordination['coordinated'] == True, "Should detect coordinated burner network"
    assert coordination['burner_count'] >= 2, f"Should count >=2 burners, got {coordination['burner_count']}"
    assert len(coordination['shared_contacts']) >= 1, "Should detect shared contact"
    assert coordination['pattern'] == 'burner_network', f"Pattern should be burner_network, got {coordination['pattern']}"
    print("✓ PASSED")
    print(f"  - Burner count: {coordination['burner_count']}")
    print(f"  - Shared contacts: {coordination['shared_contacts']}")
    print(f"  - Pattern: {coordination['pattern']}")
    
    # TEST 6: Comprehensive phone investigation
    print("\nTEST 6: Comprehensive Investigation (Legitimate Phone)", end=" - ")
    intel = investigator.investigate_phone("+14155551234", include_social=True)
    
    assert intel.phone_number.is_active == True, "Phone should be active"
    assert len(intel.social_media_accounts) >= 3, "Should find multiple social accounts"
    assert intel.burner_likelihood < 0.40, f"Legitimate phone should have low burner likelihood, got {intel.burner_likelihood}"
    assert intel.risk_level == "LOW", f"Risk should be LOW, got {intel.risk_level}"
    print("✓ PASSED")
    print(f"  - Social accounts: {len(intel.social_media_accounts)}")
    print(f"  - Burner likelihood: {intel.burner_likelihood:.2f}")
    print(f"  - Assessment: {intel.operational_assessment}")
    
    # TEST 7: Foreign carrier detection (Mossad OPSEC)
    print("\nTEST 7: Foreign Carrier Detection (Operational OPSEC)", end=" - ")
    israeli_phone = investigator.validate_phone_number("+972501234567")
    indicators_il = investigator.detect_burner_indicators(israeli_phone)
    
    assert israeli_phone.country_code == "IL", f"Should detect Israel country code, got {israeli_phone.country_code}"
    assert BurnerIndicator.FOREIGN_CARRIER in indicators_il, "Should flag foreign carrier as OPSEC indicator"
    print("✓ PASSED")
    print(f"  - Country: {israeli_phone.country_code}")
    print(f"  - Carrier: {israeli_phone.carrier}")
    print(f"  - OPSEC indicators: {[i.value for i in indicators_il]}")
    
    # TEST 8: Prepaid burner (MVNO)
    print("\nTEST 8: Prepaid Burner Detection (MVNO)", end=" - ")
    prepaid = PhoneNumber(
        number="+13105551234",
        carrier="Cricket",
        carrier_type=CarrierType.MVNO,
        line_type=LineType.MOBILE,
        activation_date=datetime.now() - timedelta(days=5)
    )
    
    indicators_prepaid = investigator.detect_burner_indicators(
        prepaid,
        activation_date=prepaid.activation_date,
        call_pattern={'contacts': ['+14155559999']}
    )
    
    assert BurnerIndicator.PREPAID in indicators_prepaid, "Should detect prepaid carrier"
    assert BurnerIndicator.SHORT_LIFESPAN in indicators_prepaid, "Should detect short lifespan"
    
    prepaid.burner_indicators = indicators_prepaid
    likelihood_prepaid = prepaid.assess_burner_likelihood()
    assert likelihood_prepaid >= 0.40, f"Prepaid burner likelihood should be >=0.40, got {likelihood_prepaid}"
    print("✓ PASSED")
    print(f"  - Carrier: {prepaid.carrier} (MVNO)")
    print(f"  - Activation: {prepaid.activation_date.strftime('%Y-%m-%d')}")
    print(f"  - Burner likelihood: {likelihood_prepaid:.2f}")
    
    print("\n" + "="*80)
    print("ALL TESTS PASSED ✓")
    print("="*80)


if __name__ == '__main__':
    test_phone_investigation()
