"""
OSINT Social Engineering Detection
==================================

Advanced detection and analysis of social engineering attacks for OSINT investigations.
Implements techniques from DeGarmo (2023) Chapter 14.
Enhanced with Mitnick "Art of Deception" attack pattern recognition.

Key capabilities:
- Phishing email analysis (headers, links, attachments)
- Email header forensics (SPF, DKIM, DMARC validation)
- Impersonation detection (brand, individual, authority)
- Pretexting pattern recognition
- Suspicious communication monitoring
- Real-time alert system for social engineering indicators
- Threat actor profiling
- Campaign tracking and correlation
- Mitnick attack pattern detection and analysis

Usage:
    from core.intelligence.osint.social_engineering_detector import SocialEngineeringDetector

    detector = SocialEngineeringDetector()
    analysis = await detector.analyze_email(email_content, headers)
    if analysis.is_suspicious:
        print(f"Threat level: {analysis.threat_level}")
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple
import hashlib
import re
from urllib.parse import urlparse

# Import Mitnick methodologies for enhanced detection
try:
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    from mitnick_se_methodologies import MitnickAttackVector, PsychologicalPrinciple
    MITNICK_DETECTION_AVAILABLE = True
except ImportError:
    MITNICK_DETECTION_AVAILABLE = False

try:
    from ..base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class AttackVector(Enum):
    PHISHING = "phishing"
    SPEAR_PHISHING = "spear_phishing"
    WHALING = "whaling"
    PRETEXTING = "pretexting"
    BAITING = "baiting"
    QUID_PRO_QUO = "quid_pro_quo"
    IMPERSONATION = "impersonation"
    TAILGATING = "tailgating"
    VISHING = "vishing"  # Voice phishing
    SMISHING = "smishing"  # SMS phishing
    # Mitnick-specific attack vectors
    TRUST_BUILDING_SEQUENCE = "trust_building_sequence"
    AUTHORITY_ESCALATION = "authority_escalation"
    TECHNICAL_INTIMIDATION = "technical_intimidation"
    REVERSE_ENGINEERING = "reverse_engineering"
    INFORMATION_VALIDATION = "information_validation"


class ThreatLevel(Enum):
    CRITICAL = "critical"  # Active attack, immediate action required
    HIGH = "high"  # Strong indicators, investigation needed
    MEDIUM = "medium"  # Suspicious patterns detected
    LOW = "low"  # Minor anomalies
    BENIGN = "benign"  # No threat detected


class IndicatorType(Enum):
    URGENCY_LANGUAGE = "urgency_language"
    AUTHORITY_IMPERSONATION = "authority_impersonation"
    SUSPICIOUS_URL = "suspicious_url"
    ATTACHMENT_THREAT = "attachment_threat"
    SENDER_MISMATCH = "sender_mismatch"
    SPF_FAIL = "spf_fail"
    DKIM_FAIL = "dkim_fail"
    GRAMMAR_ANOMALY = "grammar_anomaly"
    REQUEST_CREDENTIALS = "request_credentials"
    FINANCIAL_REQUEST = "financial_request"
    # Mitnick-specific indicators
    REPEATED_CONTACT_PATTERN = "repeated_contact_pattern"
    TECHNICAL_PRETEXT = "technical_pretext"
    INFORMATION_GATHERING = "information_gathering"
    TRUST_EXPLOITATION = "trust_exploitation"
    REVERSE_SOCIAL_ENGINEERING = "reverse_social_engineering"


@dataclass
class MitnickPatternIndicator:
    """Mitnick-specific attack pattern indicator"""
    pattern_type: str
    confidence: float  # 0.0-1.0
    technique_identified: str
    psychological_principle: str
    evidence_markers: List[str]
    countermeasure_advice: List[str]


@dataclass
class SuspiciousIndicator:
    indicator_type: IndicatorType
    description: str
    severity: float  # 0.0-1.0
    evidence: List[str] = field(default_factory=list)
    mitnick_pattern: Optional[MitnickPatternIndicator] = None


@dataclass
class EmailAnalysis:
    """Comprehensive email threat analysis."""
    email_id: str
    sender: str
    subject: str
    is_suspicious: bool
    threat_level: ThreatLevel
    attack_vectors: List[AttackVector]
    indicators: List[SuspiciousIndicator]
    overall_score: float  # 0.0-1.0 (1.0 = definitely malicious)
    recommendations: List[str]
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ThreatActor:
    """Profile of social engineering threat actor."""
    actor_id: str
    known_emails: Set[str]
    known_domains: Set[str]
    tactics: List[AttackVector]
    targets: List[str]
    first_seen: datetime
    last_seen: datetime
    campaign_count: int = 0
    success_rate: float = 0.0


@dataclass
class SocialEngineeringCampaign:
    """Coordinated social engineering campaign."""
    campaign_id: str
    threat_actor: Optional[ThreatActor]
    attack_vector: AttackVector
    target_profile: str
    emails_count: int
    start_date: datetime
    end_date: Optional[datetime]
    indicators: List[str]


class SocialEngineeringDetector(BaseModule):
    """Advanced social engineering detection for OSINT investigations."""

    # Urgency keywords (DeGarmo p.165)
    URGENCY_KEYWORDS = [
        "urgent", "immediate", "asap", "emergency", "expire", "suspended",
        "verify now", "act now", "limited time", "deadline", "final notice",
        "account will be closed", "unusual activity", "security alert",
    ]

    # Credential request patterns
    CREDENTIAL_PATTERNS = [
        r"(?:verify|confirm|update)\s+(?:your\s+)?(?:password|username|credentials)",
        r"(?:enter|provide|submit)\s+(?:your\s+)?(?:password|login|account)",
        r"click\s+(?:here|below|link)\s+to\s+(?:verify|confirm|login)",
        r"social\s+security\s+number",
        r"credit\s+card\s+(?:number|details)",
    ]

    # Financial request patterns
    FINANCIAL_PATTERNS = [
        r"(?:wire|transfer)\s+(?:funds|money)",
        r"(?:gift|prepaid)\s+card",
        r"invoice\s+(?:attached|enclosed)",
        r"payment\s+(?:required|overdue|pending)",
        r"refund\s+(?:available|pending)",
        r"tax\s+(?:refund|return)",
    ]

    # Suspicious TLDs
    SUSPICIOUS_TLDS = [
        ".tk", ".ml", ".ga", ".cf", ".gq",  # Free domains often used in phishing
        ".xyz", ".top", ".work", ".click",
    ]

    # Legitimate brand domains for impersonation detection
    PROTECTED_BRANDS = {
        "paypal": ["paypal.com"],
        "amazon": ["amazon.com"],
        "microsoft": ["microsoft.com", "outlook.com"],
        "google": ["google.com", "gmail.com"],
        "apple": ["apple.com", "icloud.com"],
        "bank": ["bankofamerica.com", "chase.com", "wellsfargo.com"],
    }

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.threat_actors: Dict[str, ThreatActor] = {}
        self.campaigns: Dict[str, SocialEngineeringCampaign] = {}
        self.analysis_history: List[EmailAnalysis] = []

    async def analyze_email(
        self,
        sender: str,
        subject: str,
        body: str,
        headers: Optional[Dict[str, str]] = None,
        attachments: Optional[List[str]] = None,
    ) -> EmailAnalysis:
        """Comprehensive email threat analysis."""
        email_id = self._generate_email_id(sender, subject, body)
        indicators: List[SuspiciousIndicator] = []
        
        # Analyze headers
        if headers:
            header_indicators = self._analyze_headers(headers)
            indicators.extend(header_indicators)
        
        # Analyze content
        content_indicators = self._analyze_content(subject, body)
        indicators.extend(content_indicators)
        
        # Analyze sender
        sender_indicators = self._analyze_sender(sender, headers)
        indicators.extend(sender_indicators)
        
        # Analyze URLs
        url_indicators = self._analyze_urls(body)
        indicators.extend(url_indicators)
        
        # Analyze attachments
        if attachments:
            attachment_indicators = self._analyze_attachments(attachments)
            indicators.extend(attachment_indicators)
        
        # Calculate overall score
        overall_score = self._calculate_threat_score(indicators)
        
        # Determine threat level
        threat_level = self._determine_threat_level(overall_score)
        
        # Identify attack vectors
        attack_vectors = self._identify_attack_vectors(indicators, sender, subject)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(indicators, threat_level)
        
        analysis = EmailAnalysis(
            email_id=email_id,
            sender=sender,
            subject=subject,
            is_suspicious=overall_score >= 0.4,
            threat_level=threat_level,
            attack_vectors=attack_vectors,
            indicators=indicators,
            overall_score=overall_score,
            recommendations=recommendations,
            metadata={
                "has_headers": headers is not None,
                "has_attachments": bool(attachments),
                "body_length": len(body),
            },
        )
        
        self.analysis_history.append(analysis)
        
        # Update threat actor profiles
        if analysis.is_suspicious:
            self._update_threat_actor(sender, attack_vectors)
        
        return analysis

    def _generate_email_id(self, sender: str, subject: str, body: str) -> str:
        """Generate unique email ID."""
        content = f"{sender}{subject}{body[:100]}"
        return hashlib.sha256(content.encode()).hexdigest()[:12]

    def _analyze_headers(self, headers: Dict[str, str]) -> List[SuspiciousIndicator]:
        """Analyze email headers for threats (DeGarmo p.167)."""
        indicators = []
        
        # Check SPF
        spf = headers.get("Received-SPF", "")
        if "fail" in spf.lower():
            indicators.append(SuspiciousIndicator(
                indicator_type=IndicatorType.SPF_FAIL,
                description="SPF validation failed",
                severity=0.8,
                evidence=[f"SPF: {spf}"],
            ))
        
        # Check DKIM
        dkim = headers.get("DKIM-Signature", "")
        if not dkim:
            indicators.append(SuspiciousIndicator(
                indicator_type=IndicatorType.DKIM_FAIL,
                description="No DKIM signature",
                severity=0.5,
                evidence=["Missing DKIM signature"],
            ))
        
        # Check Return-Path vs From mismatch
        return_path = headers.get("Return-Path", "")
        from_addr = headers.get("From", "")
        if return_path and from_addr:
            return_domain = self._extract_domain(return_path)
            from_domain = self._extract_domain(from_addr)
            if return_domain != from_domain:
                indicators.append(SuspiciousIndicator(
                    indicator_type=IndicatorType.SENDER_MISMATCH,
                    description="Return-Path domain differs from From domain",
                    severity=0.7,
                    evidence=[f"Return-Path: {return_domain}, From: {from_domain}"],
                ))
        
        # Check for suspicious Received chains
        received = headers.get("Received", "")
        if received:
            # Check for known bad IPs/countries (simplified)
            suspicious_countries = ["RU", "CN", "NG"]  # Example
            for country in suspicious_countries:
                if country in received:
                    indicators.append(SuspiciousIndicator(
                        indicator_type=IndicatorType.SENDER_MISMATCH,
                        description=f"Email routed through {country}",
                        severity=0.4,
                        evidence=[f"Received header contains {country}"],
                    ))
        
        return indicators

    def _analyze_content(self, subject: str, body: str) -> List[SuspiciousIndicator]:
        """Analyze email content for social engineering tactics."""
        indicators = []
        full_text = f"{subject} {body}".lower()
        
        # Check for urgency language
        urgency_count = sum(1 for keyword in self.URGENCY_KEYWORDS if keyword in full_text)
        if urgency_count >= 2:
            indicators.append(SuspiciousIndicator(
                indicator_type=IndicatorType.URGENCY_LANGUAGE,
                description="Multiple urgency indicators",
                severity=0.6,
                evidence=[f"Found {urgency_count} urgency keywords"],
            ))
        
        # Check for credential requests
        for pattern in self.CREDENTIAL_PATTERNS:
            if re.search(pattern, full_text, re.IGNORECASE):
                indicators.append(SuspiciousIndicator(
                    indicator_type=IndicatorType.REQUEST_CREDENTIALS,
                    description="Request for credentials detected",
                    severity=0.9,
                    evidence=[f"Pattern matched: {pattern}"],
                ))
        
        # Check for financial requests
        for pattern in self.FINANCIAL_PATTERNS:
            if re.search(pattern, full_text, re.IGNORECASE):
                indicators.append(SuspiciousIndicator(
                    indicator_type=IndicatorType.FINANCIAL_REQUEST,
                    description="Financial transaction request",
                    severity=0.85,
                    evidence=[f"Pattern matched: {pattern}"],
                ))
        
        # Grammar/spelling anomaly detection (simplified)
        if self._detect_grammar_anomalies(full_text):
            indicators.append(SuspiciousIndicator(
                indicator_type=IndicatorType.GRAMMAR_ANOMALY,
                description="Grammar or spelling anomalies detected",
                severity=0.4,
                evidence=["Multiple grammar issues"],
            ))
        
        return indicators

    def _analyze_sender(
        self,
        sender: str,
        headers: Optional[Dict[str, str]],
    ) -> List[SuspiciousIndicator]:
        """Analyze sender for impersonation."""
        indicators = []
        sender_lower = sender.lower()
        
        # Check for brand impersonation
        for brand, legitimate_domains in self.PROTECTED_BRANDS.items():
            if brand in sender_lower:
                sender_domain = self._extract_domain(sender)
                if sender_domain not in legitimate_domains:
                    indicators.append(SuspiciousIndicator(
                        indicator_type=IndicatorType.AUTHORITY_IMPERSONATION,
                        description=f"Possible {brand} impersonation",
                        severity=0.95,
                        evidence=[f"Sender claims to be {brand} but domain is {sender_domain}"],
                    ))
        
        # Check for suspicious display name tactics
        if headers:
            display_name = headers.get("From", "")
            # Check for Unicode homograph attacks
            if self._contains_unicode_homographs(display_name):
                indicators.append(SuspiciousIndicator(
                    indicator_type=IndicatorType.AUTHORITY_IMPERSONATION,
                    description="Possible homograph attack in display name",
                    severity=0.8,
                    evidence=["Unicode lookalike characters detected"],
                ))
        
        return indicators

    def _analyze_urls(self, body: str) -> List[SuspiciousIndicator]:
        """Analyze URLs in email body."""
        indicators = []
        
        # Extract URLs
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        urls = re.findall(url_pattern, body)
        
        for url in urls:
            parsed = urlparse(url)
            
            # Check for suspicious TLD
            domain = parsed.netloc
            for tld in self.SUSPICIOUS_TLDS:
                if domain.endswith(tld):
                    indicators.append(SuspiciousIndicator(
                        indicator_type=IndicatorType.SUSPICIOUS_URL,
                        description=f"Suspicious TLD: {tld}",
                        severity=0.7,
                        evidence=[url],
                    ))
            
            # Check for IP address URLs
            if re.match(r'^\d+\.\d+\.\d+\.\d+$', domain.split(':')[0]):
                indicators.append(SuspiciousIndicator(
                    indicator_type=IndicatorType.SUSPICIOUS_URL,
                    description="URL uses IP address instead of domain",
                    severity=0.8,
                    evidence=[url],
                ))
            
            # Check for URL shorteners (often used to hide destination)
            shorteners = ["bit.ly", "tinyurl.com", "goo.gl", "ow.ly"]
            if any(shortener in domain for shortener in shorteners):
                indicators.append(SuspiciousIndicator(
                    indicator_type=IndicatorType.SUSPICIOUS_URL,
                    description="URL shortener detected",
                    severity=0.5,
                    evidence=[url],
                ))
        
        return indicators

    def _analyze_attachments(self, attachments: List[str]) -> List[SuspiciousIndicator]:
        """Analyze email attachments for threats."""
        indicators = []
        
        dangerous_extensions = [
            ".exe", ".bat", ".cmd", ".scr", ".vbs", ".js",
            ".jar", ".msi", ".dll", ".com", ".pif",
        ]
        
        for attachment in attachments:
            attachment_lower = attachment.lower()
            
            # Check for dangerous extensions
            for ext in dangerous_extensions:
                if attachment_lower.endswith(ext):
                    indicators.append(SuspiciousIndicator(
                        indicator_type=IndicatorType.ATTACHMENT_THREAT,
                        description=f"Dangerous file type: {ext}",
                        severity=0.9,
                        evidence=[attachment],
                    ))
            
            # Check for double extensions
            if attachment_lower.count('.') > 1:
                indicators.append(SuspiciousIndicator(
                    indicator_type=IndicatorType.ATTACHMENT_THREAT,
                    description="Double extension detected",
                    severity=0.7,
                    evidence=[attachment],
                ))
        
        return indicators

    def _calculate_threat_score(self, indicators: List[SuspiciousIndicator]) -> float:
        """Calculate overall threat score from indicators."""
        if not indicators:
            return 0.0
        
        # Use weighted average with cap
        total_severity = sum(ind.severity for ind in indicators)
        avg_severity = total_severity / len(indicators)
        
        # Boost score if multiple high-severity indicators
        high_severity_count = sum(1 for ind in indicators if ind.severity >= 0.7)
        boost = min(high_severity_count * 0.1, 0.3)
        
        return min(avg_severity + boost, 1.0)

    def _determine_threat_level(self, score: float) -> ThreatLevel:
        """Determine threat level from score."""
        if score >= 0.85:
            return ThreatLevel.CRITICAL
        elif score >= 0.65:
            return ThreatLevel.HIGH
        elif score >= 0.4:
            return ThreatLevel.MEDIUM
        elif score >= 0.2:
            return ThreatLevel.LOW
        else:
            return ThreatLevel.BENIGN

    def _identify_attack_vectors(
        self,
        indicators: List[SuspiciousIndicator],
        sender: str,
        subject: str,
    ) -> List[AttackVector]:
        """Identify probable attack vectors."""
        vectors = []
        
        # Check for spear phishing (targeted)
        if any(ind.indicator_type == IndicatorType.AUTHORITY_IMPERSONATION for ind in indicators):
            if "ceo" in sender.lower() or "executive" in subject.lower():
                vectors.append(AttackVector.WHALING)
            else:
                vectors.append(AttackVector.SPEAR_PHISHING)
        
        # Generic phishing
        if any(ind.indicator_type == IndicatorType.REQUEST_CREDENTIALS for ind in indicators):
            if AttackVector.SPEAR_PHISHING not in vectors:
                vectors.append(AttackVector.PHISHING)
        
        # Pretexting
        if any(ind.indicator_type == IndicatorType.URGENCY_LANGUAGE for ind in indicators):
            vectors.append(AttackVector.PRETEXTING)
        
        # Baiting
        if any(ind.indicator_type == IndicatorType.ATTACHMENT_THREAT for ind in indicators):
            vectors.append(AttackVector.BAITING)
        
        return vectors

    def _generate_recommendations(
        self,
        indicators: List[SuspiciousIndicator],
        threat_level: ThreatLevel,
    ) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []
        
        if threat_level in [ThreatLevel.CRITICAL, ThreatLevel.HIGH]:
            recommendations.append("⚠️ DO NOT click any links or open attachments")
            recommendations.append("Report to security team immediately")
            recommendations.append("Block sender and add to spam filter")
        
        for indicator in indicators:
            if indicator.indicator_type == IndicatorType.SPF_FAIL:
                recommendations.append("Verify sender through alternative channel")
            elif indicator.indicator_type == IndicatorType.REQUEST_CREDENTIALS:
                recommendations.append("Never provide credentials via email")
            elif indicator.indicator_type == IndicatorType.SUSPICIOUS_URL:
                recommendations.append("Verify URLs by hovering before clicking")
            elif indicator.indicator_type == IndicatorType.ATTACHMENT_THREAT:
                recommendations.append("Scan attachments with antivirus before opening")
        
        return list(set(recommendations))  # Deduplicate

    def _extract_domain(self, email: str) -> str:
        """Extract domain from email address."""
        match = re.search(r'@([\w\.-]+)', email)
        return match.group(1) if match else ""

    def _detect_grammar_anomalies(self, text: str) -> bool:
        """Detect grammar/spelling anomalies (simplified)."""
        # Simplified - production should use language_tool_python or similar
        anomaly_count = 0
        
        # Check for excessive punctuation
        if text.count('!') > 3:
            anomaly_count += 1
        
        # Check for ALL CAPS
        words = text.split()
        if sum(1 for w in words if w.isupper() and len(w) > 3) > len(words) * 0.2:
            anomaly_count += 1
        
        return anomaly_count >= 2

    def _contains_unicode_homographs(self, text: str) -> bool:
        """Check for Unicode homograph attacks."""
        # Simplified - check for Cyrillic lookalikes
        cyrillic_lookalikes = ['а', 'е', 'о', 'р', 'с', 'х']  # Look like Latin a,e,o,p,c,x
        return any(char in text for char in cyrillic_lookalikes)

    def _update_threat_actor(self, sender: str, vectors: List[AttackVector]) -> None:
        """Update threat actor profile."""
        domain = self._extract_domain(sender)
        actor_id = hashlib.sha256(domain.encode()).hexdigest()[:12]
        
        if actor_id in self.threat_actors:
            actor = self.threat_actors[actor_id]
            actor.known_emails.add(sender)
            actor.last_seen = datetime.utcnow()
            actor.campaign_count += 1
        else:
            actor = ThreatActor(
                actor_id=actor_id,
                known_emails={sender},
                known_domains={domain},
                tactics=vectors,
                targets=[],
                first_seen=datetime.utcnow(),
                last_seen=datetime.utcnow(),
            )
            self.threat_actors[actor_id] = actor

    # ==========================================
    # MITNICK ATTACK PATTERN DETECTION
    # ==========================================
    
    def detect_mitnick_patterns(self, email_data: Dict[str, Any]) -> List[MitnickPatternIndicator]:
        """
        Detect Mitnick-specific attack patterns in email communications
        """
        if not MITNICK_DETECTION_AVAILABLE:
            return []
        
        patterns = []
        
        # Detect trust building sequences
        trust_pattern = self._detect_trust_building_pattern(email_data)
        if trust_pattern:
            patterns.append(trust_pattern)
        
        # Detect authority impersonation
        authority_pattern = self._detect_authority_impersonation_pattern(email_data)
        if authority_pattern:
            patterns.append(authority_pattern)
        
        # Detect technical pretexts
        technical_pattern = self._detect_technical_pretext_pattern(email_data)
        if technical_pattern:
            patterns.append(technical_pattern)
        
        # Detect information validation attacks
        validation_pattern = self._detect_information_validation_pattern(email_data)
        if validation_pattern:
            patterns.append(validation_pattern)
        
        # Detect reverse social engineering
        reverse_pattern = self._detect_reverse_social_engineering_pattern(email_data)
        if reverse_pattern:
            patterns.append(reverse_pattern)
        
        return patterns
    
    def _detect_trust_building_pattern(self, email_data: Dict[str, Any]) -> Optional[MitnickPatternIndicator]:
        """Detect Mitnick trust building through repeated contact pattern"""
        subject = email_data.get('subject', '').lower()
        body = email_data.get('body', '').lower()
        sender = email_data.get('sender', '').lower()
        
        trust_indicators = [
            "following up on our conversation",
            "as discussed earlier", 
            "thanks for your help with",
            "continuing our discussion",
            "per our previous email",
            "hope you're doing well",
            "it was great meeting you"
        ]
        
        evidence_markers = []
        confidence = 0.0
        
        # Check for trust building language
        for indicator in trust_indicators:
            if indicator in subject or indicator in body:
                evidence_markers.append(f"Trust building language: '{indicator}'")
                confidence += 0.15
        
        # Check for personal references
        personal_refs = [
            "hope your family", "how was your vacation", "congratulations on",
            "saw your presentation", "heard about your promotion"
        ]
        
        for ref in personal_refs:
            if ref in body:
                evidence_markers.append(f"Personal reference: '{ref}'")
                confidence += 0.2
        
        # Check for business relationship establishment
        business_refs = [
            "fellow manager", "same company", "our department", "your team",
            "corporate office", "head office", "regional manager"
        ]
        
        for ref in business_refs:
            if ref in body:
                evidence_markers.append(f"Business relationship claim: '{ref}'")
                confidence += 0.25
        
        if confidence > 0.3:
            return MitnickPatternIndicator(
                pattern_type="trust_building_repeated_contact",
                confidence=min(confidence, 1.0),
                technique_identified="Trust Building Through Repeated Contact",
                psychological_principle="trust_exploitation",
                evidence_markers=evidence_markers,
                countermeasure_advice=[
                    "Verify the sender's identity through independent channels",
                    "Question why multiple contacts are needed for simple requests",
                    "Be suspicious of unsolicited personal references",
                    "Verify business relationships through official directories"
                ]
            )
        
        return None
    
    def _detect_authority_impersonation_pattern(self, email_data: Dict[str, Any]) -> Optional[MitnickPatternIndicator]:
        """Detect Mitnick authority figure impersonation pattern"""
        subject = email_data.get('subject', '').lower()
        body = email_data.get('body', '').lower()
        sender = email_data.get('sender', '').lower()
        
        authority_titles = [
            "ceo", "president", "vice president", "director", "manager",
            "supervisor", "administrator", "auditor", "inspector",
            "compliance officer", "security officer", "it director"
        ]
        
        authority_language = [
            "by order of", "corporate mandate", "executive decision",
            "compliance requirement", "mandatory", "required by policy",
            "audit requirement", "security protocol", "immediate compliance"
        ]
        
        urgency_commands = [
            "immediate action required", "respond immediately",
            "deadline today", "urgent compliance", "security alert",
            "account suspension", "policy violation"
        ]
        
        evidence_markers = []
        confidence = 0.0
        
        # Check for authority titles
        for title in authority_titles:
            if title in sender or title in subject or title in body:
                evidence_markers.append(f"Authority title reference: '{title}'")
                confidence += 0.2
        
        # Check for authority language
        for lang in authority_language:
            if lang in body:
                evidence_markers.append(f"Authority language: '{lang}'")
                confidence += 0.15
        
        # Check for urgency commands
        for cmd in urgency_commands:
            if cmd in subject or cmd in body:
                evidence_markers.append(f"Urgency command: '{cmd}'")
                confidence += 0.25
        
        # Check for sender domain mismatch
        if confidence > 0.2:
            domain = self._extract_domain(sender)
            if not self._is_legitimate_corporate_domain(domain):
                evidence_markers.append(f"Suspicious sender domain: {domain}")
                confidence += 0.3
        
        if confidence > 0.4:
            return MitnickPatternIndicator(
                pattern_type="authority_impersonation",
                confidence=min(confidence, 1.0),
                technique_identified="Authority Figure Impersonation",
                psychological_principle="authority_deference",
                evidence_markers=evidence_markers,
                countermeasure_advice=[
                    "Verify authority claims through official channels",
                    "Question urgent requests that bypass normal procedures",
                    "Validate sender domain authenticity",
                    "Escalate unusual authority requests to supervisor"
                ]
            )
        
        return None
    
    def _detect_technical_pretext_pattern(self, email_data: Dict[str, Any]) -> Optional[MitnickPatternIndicator]:
        """Detect Mitnick technical problem pretext pattern"""
        subject = email_data.get('subject', '').lower()
        body = email_data.get('body', '').lower()
        
        technical_problems = [
            "system down", "server maintenance", "network issues",
            "connectivity problems", "database error", "system upgrade",
            "technical difficulties", "system outage", "server crash"
        ]
        
        technical_justifications = [
            "temporary workaround", "manual process", "alternative method",
            "bypass normal procedure", "emergency access", "backup system",
            "manual verification", "direct input required"
        ]
        
        credential_requests = [
            "verify your credentials", "confirm your password",
            "re-enter your login", "validate your account",
            "temporary access code", "backup authentication"
        ]
        
        evidence_markers = []
        confidence = 0.0
        
        # Check for technical problems
        for problem in technical_problems:
            if problem in subject or problem in body:
                evidence_markers.append(f"Technical problem claim: '{problem}'")
                confidence += 0.2
        
        # Check for technical justifications
        for justification in technical_justifications:
            if justification in body:
                evidence_markers.append(f"Technical justification: '{justification}'")
                confidence += 0.25
        
        # Check for credential requests with technical pretext
        for request in credential_requests:
            if request in body:
                evidence_markers.append(f"Credential request with technical pretext: '{request}'")
                confidence += 0.3
        
        if confidence > 0.4:
            return MitnickPatternIndicator(
                pattern_type="technical_problem_pretext",
                confidence=min(confidence, 1.0),
                technique_identified="Technical Problem Pretext",
                psychological_principle="technical_intimidation",
                evidence_markers=evidence_markers,
                countermeasure_advice=[
                    "Verify technical problems through IT department",
                    "Question why caller can't resolve through normal channels",
                    "Validate technical explanations with IT staff",
                    "Use official help desk procedures for technical issues"
                ]
            )
        
        return None
    
    def _detect_information_validation_pattern(self, email_data: Dict[str, Any]) -> Optional[MitnickPatternIndicator]:
        """Detect Mitnick information validation attack pattern"""
        subject = email_data.get('subject', '').lower()
        body = email_data.get('body', '').lower()
        
        validation_requests = [
            "confirm the following information", "verify these details",
            "validate the account information", "check these records",
            "confirm your details", "verify the following data"
        ]
        
        insider_knowledge = [
            "account number", "employee id", "cost center",
            "department code", "project number", "reference number",
            "case number", "ticket number", "transaction id"
        ]
        
        authority_validation = [
            "for audit purposes", "compliance verification",
            "security validation", "record verification",
            "system synchronization", "database update"
        ]
        
        evidence_markers = []
        confidence = 0.0
        
        # Check for validation requests
        for request in validation_requests:
            if request in body:
                evidence_markers.append(f"Information validation request: '{request}'")
                confidence += 0.2
        
        # Check for insider knowledge claims
        for knowledge in insider_knowledge:
            if knowledge in body:
                evidence_markers.append(f"Insider knowledge claim: '{knowledge}'")
                confidence += 0.25
        
        # Check for authority validation
        for auth in authority_validation:
            if auth in body:
                evidence_markers.append(f"Authority validation claim: '{auth}'")
                confidence += 0.15
        
        if confidence > 0.3:
            return MitnickPatternIndicator(
                pattern_type="information_validation_attack",
                confidence=min(confidence, 1.0),
                technique_identified="Information Validation Attack",
                psychological_principle="trust_through_knowledge",
                evidence_markers=evidence_markers,
                countermeasure_advice=[
                    "Question source of caller's existing knowledge",
                    "Verify need-to-know for requested information",
                    "Cross-check provided information for accuracy",
                    "Use independent verification procedures"
                ]
            )
        
        return None
    
    def _detect_reverse_social_engineering_pattern(self, email_data: Dict[str, Any]) -> Optional[MitnickPatternIndicator]:
        """Detect Mitnick reverse social engineering pattern"""
        subject = email_data.get('subject', '').lower()
        body = email_data.get('body', '').lower()
        
        help_offers = [
            "i can help you with", "let me assist you",
            "i'll help you resolve", "i can fix that for you",
            "technical support available", "assistance offered"
        ]
        
        problem_identification = [
            "noticed you're having trouble", "saw your support request",
            "received your error report", "system shows you have issues",
            "detected problems with your account"
        ]
        
        contact_initiation = [
            "please call me back", "contact me directly",
            "reach out to me", "call this number",
            "email me back", "respond to this message"
        ]
        
        evidence_markers = []
        confidence = 0.0
        
        # Check for help offers
        for offer in help_offers:
            if offer in body:
                evidence_markers.append(f"Unsolicited help offer: '{offer}'")
                confidence += 0.25
        
        # Check for problem identification
        for problem in problem_identification:
            if problem in body:
                evidence_markers.append(f"Problem identification claim: '{problem}'")
                confidence += 0.2
        
        # Check for contact initiation requests
        for contact in contact_initiation:
            if contact in body:
                evidence_markers.append(f"Contact initiation request: '{contact}'")
                confidence += 0.3
        
        if confidence > 0.4:
            return MitnickPatternIndicator(
                pattern_type="reverse_social_engineering",
                confidence=min(confidence, 1.0),
                technique_identified="Reverse Social Engineering",
                psychological_principle="reciprocity_and_helpfulness",
                evidence_markers=evidence_markers,
                countermeasure_advice=[
                    "Be suspicious of unsolicited help offers",
                    "Verify support contact information independently",
                    "Question why problems require external contact",
                    "Use official support channels only"
                ]
            )
        
        return None
    
    def _is_legitimate_corporate_domain(self, domain: str) -> bool:
        """Check if domain appears to be legitimate corporate domain"""
        # Simple heuristic - check for common legitimate corporate patterns
        legitimate_indicators = [
            '.com', '.org', '.edu', '.gov',  # Standard TLDs
            'microsoft', 'google', 'amazon', 'apple',  # Major corps
        ]
        
        suspicious_indicators = [
            '.tk', '.ml', '.ga', '.cf',  # Free domains
            '-', '_',  # Hyphens/underscores often suspicious
            'secure', 'verify', 'update'  # Common phishing terms
        ]
        
        score = 0
        for indicator in legitimate_indicators:
            if indicator in domain:
                score += 1
        
        for indicator in suspicious_indicators:
            if indicator in domain:
                score -= 2
        
        return score > 0
    
    def generate_mitnick_defense_report(self, patterns: List[MitnickPatternIndicator]) -> Dict[str, Any]:
        """Generate comprehensive defense report for detected Mitnick patterns"""
        if not patterns:
            return {"status": "no_patterns_detected"}
        
        # Categorize patterns by technique
        technique_analysis = {}
        for pattern in patterns:
            technique = pattern.technique_identified
            if technique not in technique_analysis:
                technique_analysis[technique] = {
                    "pattern_count": 0,
                    "avg_confidence": 0.0,
                    "evidence_markers": [],
                    "countermeasures": set()
                }
            
            technique_analysis[technique]["pattern_count"] += 1
            technique_analysis[technique]["avg_confidence"] += pattern.confidence
            technique_analysis[technique]["evidence_markers"].extend(pattern.evidence_markers)
            technique_analysis[technique]["countermeasures"].update(pattern.countermeasure_advice)
        
        # Calculate averages
        for technique_data in technique_analysis.values():
            technique_data["avg_confidence"] /= technique_data["pattern_count"]
            technique_data["countermeasures"] = list(technique_data["countermeasures"])
        
        # Generate overall assessment
        total_confidence = sum(p.confidence for p in patterns) / len(patterns)
        threat_level = "HIGH" if total_confidence > 0.7 else "MEDIUM" if total_confidence > 0.4 else "LOW"
        
        return {
            "overall_assessment": {
                "total_patterns": len(patterns),
                "average_confidence": total_confidence,
                "threat_level": threat_level,
                "primary_techniques": list(technique_analysis.keys())[:3]
            },
            "technique_analysis": technique_analysis,
            "recommended_actions": self._generate_mitnick_defense_actions(patterns),
            "training_recommendations": self._generate_training_recommendations(patterns)
        }
    
    def _generate_mitnick_defense_actions(self, patterns: List[MitnickPatternIndicator]) -> List[str]:
        """Generate specific defense actions based on detected patterns"""
        actions = []
        
        pattern_types = {p.pattern_type for p in patterns}
        
        if "trust_building_repeated_contact" in pattern_types:
            actions.extend([
                "Implement caller verification procedures for all requests",
                "Train staff to recognize trust building patterns",
                "Establish protocols for documenting repeated contacts"
            ])
        
        if "authority_impersonation" in pattern_types:
            actions.extend([
                "Implement multi-person authorization for authority requests",
                "Create official channels for executive communications",
                "Train staff on authority verification procedures"
            ])
        
        if "technical_problem_pretext" in pattern_types:
            actions.extend([
                "Establish IT verification procedures for technical issues",
                "Create official help desk protocols",
                "Train staff on technical pretext recognition"
            ])
        
        if "reverse_social_engineering" in pattern_types:
            actions.extend([
                "Warn staff about unsolicited help offers",
                "Establish approved support contact lists",
                "Implement callback verification procedures"
            ])
        
        return list(set(actions))  # Remove duplicates
    
    def _generate_training_recommendations(self, patterns: List[MitnickPatternIndicator]) -> List[str]:
        """Generate training recommendations based on detected patterns"""
        recommendations = [
            "Conduct Mitnick-style social engineering awareness training",
            "Implement regular phishing simulation exercises",
            "Train staff on psychological manipulation recognition",
            "Establish security incident reporting procedures"
        ]
        
        high_confidence_patterns = [p for p in patterns if p.confidence > 0.7]
        if high_confidence_patterns:
            recommendations.extend([
                "Conduct targeted training on high-confidence attack patterns",
                "Implement additional verification procedures for high-risk scenarios",
                "Consider advanced social engineering detection tools"
            ])
        
        return recommendations


# Example usage
if __name__ == "__main__":
    import asyncio

    async def demo():
        detector = SocialEngineeringDetector()

        print("=== SOCIAL ENGINEERING DETECTOR DEMO ===\n")
        
        # Simulate phishing email
        analysis = await detector.analyze_email(
            sender="security@paypa1.com",  # Note: 1 instead of l
            subject="URGENT: Verify Your Account Now!",
            body="""
            Dear valued customer,
            
            Your PayPal account has been suspended due to unusual activity.
            You must verify your account immediately to avoid permanent closure.
            
            Click here to verify: http://paypal-verify.tk/login
            
            This is your FINAL NOTICE. Act now!
            
            Best regards,
            PayPal Security Team
            """,
            headers={
                "From": "PayPal Security <security@paypa1.com>",
                "Received-SPF": "fail",
                "Return-Path": "bounce@phishing-domain.ru",
            },
            attachments=["invoice.pdf.exe"],
        )
        
        print(f"=== ANALYSIS RESULTS ===")
        print(f"Threat Level: {analysis.threat_level.value}")
        print(f"Overall Score: {analysis.overall_score:.2f}")
        print(f"Is Suspicious: {analysis.is_suspicious}")
        
        print(f"\n=== ATTACK VECTORS ===")
        for vector in analysis.attack_vectors:
            print(f"  • {vector.value}")
        
        print(f"\n=== SUSPICIOUS INDICATORS ({len(analysis.indicators)}) ===")
        for indicator in analysis.indicators:
            print(f"  [{indicator.severity:.2f}] {indicator.indicator_type.value}")
            print(f"    {indicator.description}")
            for evidence in indicator.evidence[:2]:
                print(f"      → {evidence}")
        
        print(f"\n=== RECOMMENDATIONS ===")
        for rec in analysis.recommendations:
            print(f"  • {rec}")

    asyncio.run(demo())
