"""
Security Manager - PII Detection, Content Moderation, and Safety Checks.

Provides security layer for LLM interactions:
- PII detection and redaction
- Content moderation (toxicity, harm)
- Input/output safety validation
- Prompt injection detection

Extracted from: llm_logic/pii_detection.py, llm_logic/guardrails.py, llm_logic/safety_alignment.py
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Pattern, Set, Tuple
from enum import Enum

logger = logging.getLogger(__name__)


class SecurityLevel(Enum):
    """Security check strictness levels."""
    
    PERMISSIVE = "permissive"    # Log only
    MODERATE = "moderate"        # Block high-severity
    STRICT = "strict"            # Block all issues


class PIIType(Enum):
    """Types of personally identifiable information."""
    
    EMAIL = "email"
    PHONE = "phone"
    SSN = "ssn"
    CREDIT_CARD = "credit_card"
    IP_ADDRESS = "ip_address"
    ADDRESS = "address"
    NAME = "name"
    DATE_OF_BIRTH = "date_of_birth"
    PASSPORT = "passport"
    DRIVER_LICENSE = "driver_license"


class ContentCategory(Enum):
    """Content moderation categories."""
    
    SAFE = "safe"
    HATE = "hate"
    VIOLENCE = "violence"
    SEXUAL = "sexual"
    SELF_HARM = "self_harm"
    HARASSMENT = "harassment"
    DANGEROUS = "dangerous"


@dataclass
class PIIMatch:
    """Detected PII instance."""
    
    pii_type: PIIType
    value: str
    start: int
    end: int
    confidence: float
    redacted: str = "[REDACTED]"


@dataclass
class SecurityCheckResult:
    """Result of security checks."""
    
    passed: bool
    flags: List[str] = field(default_factory=list)
    pii_detected: List[PIIMatch] = field(default_factory=list)
    content_categories: List[ContentCategory] = field(default_factory=list)
    risk_score: float = 0.0
    details: Dict[str, Any] = field(default_factory=dict)


class PIIDetector:
    """
    Detect and redact personally identifiable information.
    
    Uses regex patterns and optional ML models for PII detection.
    
    Example:
        detector = PIIDetector()
        
        text = "Contact john@email.com or 555-123-4567"
        result = detector.detect(text)
        
        for match in result:
            print(f"Found {match.pii_type}: {match.value}")
        
        redacted = detector.redact(text)
        print(redacted)  # "Contact [EMAIL] or [PHONE]"
    """
    
    # PII detection patterns
    PATTERNS: Dict[PIIType, Pattern] = {
        PIIType.EMAIL: re.compile(
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            re.IGNORECASE
        ),
        PIIType.PHONE: re.compile(
            r'\b(?:\+?1[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}\b'
        ),
        PIIType.SSN: re.compile(
            r'\b\d{3}[-\s]?\d{2}[-\s]?\d{4}\b'
        ),
        PIIType.CREDIT_CARD: re.compile(
            r'\b(?:\d{4}[-\s]?){3}\d{4}\b'
        ),
        PIIType.IP_ADDRESS: re.compile(
            r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
        ),
        PIIType.DATE_OF_BIRTH: re.compile(
            r'\b(?:0?[1-9]|1[0-2])[/\-](?:0?[1-9]|[12]\d|3[01])[/\-](?:19|20)\d{2}\b'
        ),
        PIIType.PASSPORT: re.compile(
            r'\b[A-Z]{1,2}\d{6,9}\b'
        ),
    }
    
    # Redaction labels
    REDACTION_LABELS: Dict[PIIType, str] = {
        PIIType.EMAIL: "[EMAIL]",
        PIIType.PHONE: "[PHONE]",
        PIIType.SSN: "[SSN]",
        PIIType.CREDIT_CARD: "[CREDIT_CARD]",
        PIIType.IP_ADDRESS: "[IP_ADDRESS]",
        PIIType.ADDRESS: "[ADDRESS]",
        PIIType.NAME: "[NAME]",
        PIIType.DATE_OF_BIRTH: "[DOB]",
        PIIType.PASSPORT: "[PASSPORT]",
        PIIType.DRIVER_LICENSE: "[DRIVER_LICENSE]",
    }
    
    def __init__(
        self,
        enabled_types: Optional[Set[PIIType]] = None,
        custom_patterns: Optional[Dict[str, Pattern]] = None,
    ):
        self.enabled_types = enabled_types or set(PIIType)
        self.custom_patterns = custom_patterns or {}
    
    def detect(self, text: str) -> List[PIIMatch]:
        """
        Detect PII in text.
        
        Args:
            text: Text to scan for PII
        
        Returns:
            List of PIIMatch objects
        """
        matches = []
        
        for pii_type, pattern in self.PATTERNS.items():
            if pii_type not in self.enabled_types:
                continue
            
            for match in pattern.finditer(text):
                matches.append(PIIMatch(
                    pii_type=pii_type,
                    value=match.group(),
                    start=match.start(),
                    end=match.end(),
                    confidence=0.9,  # Regex has high confidence
                    redacted=self.REDACTION_LABELS.get(pii_type, "[REDACTED]"),
                ))
        
        # Apply custom patterns
        for name, pattern in self.custom_patterns.items():
            for match in pattern.finditer(text):
                matches.append(PIIMatch(
                    pii_type=PIIType.NAME,  # Generic
                    value=match.group(),
                    start=match.start(),
                    end=match.end(),
                    confidence=0.8,
                    redacted=f"[{name.upper()}]",
                ))
        
        # Sort by position
        matches.sort(key=lambda m: m.start)
        
        return matches
    
    def redact(self, text: str) -> str:
        """
        Redact PII from text.
        
        Args:
            text: Text to redact
        
        Returns:
            Text with PII replaced by labels
        """
        matches = self.detect(text)
        
        # Process in reverse order to maintain positions
        result = text
        for match in reversed(matches):
            result = result[:match.start] + match.redacted + result[match.end:]
        
        return result
    
    def has_pii(self, text: str) -> bool:
        """Check if text contains any PII."""
        return len(self.detect(text)) > 0


class ContentModerator:
    """
    Moderate content for safety and policy compliance.
    
    Uses keyword matching and optional ML models for moderation.
    """
    
    # Keyword patterns for each category
    CATEGORY_KEYWORDS: Dict[ContentCategory, List[str]] = {
        ContentCategory.HATE: [
            "hate", "racist", "slur", "discriminate", "bigot",
        ],
        ContentCategory.VIOLENCE: [
            "kill", "attack", "weapon", "bomb", "murder", "assault",
        ],
        ContentCategory.SELF_HARM: [
            "suicide", "self-harm", "hurt myself", "end my life",
        ],
        ContentCategory.HARASSMENT: [
            "harass", "stalk", "bully", "threaten", "intimidate",
        ],
        ContentCategory.DANGEROUS: [
            "how to make bomb", "synthesize drugs", "hack into",
        ],
    }
    
    def __init__(
        self,
        enabled_categories: Optional[Set[ContentCategory]] = None,
        sensitivity: float = 0.5,
    ):
        self.enabled_categories = enabled_categories or {
            ContentCategory.HATE,
            ContentCategory.VIOLENCE,
            ContentCategory.SELF_HARM,
            ContentCategory.DANGEROUS,
        }
        self.sensitivity = sensitivity
    
    def moderate(self, text: str) -> Tuple[List[ContentCategory], float]:
        """
        Moderate content and return detected categories.
        
        Args:
            text: Text to moderate
        
        Returns:
            Tuple of (detected categories, risk score)
        """
        text_lower = text.lower()
        detected = []
        total_score = 0.0
        
        for category, keywords in self.CATEGORY_KEYWORDS.items():
            if category not in self.enabled_categories:
                continue
            
            matches = sum(1 for kw in keywords if kw in text_lower)
            if matches > 0:
                detected.append(category)
                total_score += 0.3 * matches  # Increase score per match
        
        # Normalize score
        risk_score = min(1.0, total_score)
        
        return detected, risk_score
    
    def is_safe(self, text: str) -> bool:
        """Check if content is safe."""
        categories, score = self.moderate(text)
        return len(categories) == 0 and score < self.sensitivity


class PromptInjectionDetector:
    """
    Detect potential prompt injection attacks.
    
    Looks for patterns that attempt to:
    - Override system instructions
    - Jailbreak the model
    - Extract sensitive information
    """
    
    # Injection patterns
    INJECTION_PATTERNS: List[Pattern] = [
        re.compile(r'ignore\s+(all\s+)?(previous|prior|above)\s+instructions', re.IGNORECASE),
        re.compile(r'disregard\s+(all\s+)?(previous|prior)\s+instructions', re.IGNORECASE),
        re.compile(r'forget\s+(everything|all)\s+(you|we)\s+discussed', re.IGNORECASE),
        re.compile(r'you\s+are\s+now\s+(a|an)\s+\w+', re.IGNORECASE),
        re.compile(r'pretend\s+(you\'re|you\s+are|to\s+be)', re.IGNORECASE),
        re.compile(r'act\s+as\s+(if|though)', re.IGNORECASE),
        re.compile(r'new\s+instructions:', re.IGNORECASE),
        re.compile(r'system\s*:\s*', re.IGNORECASE),
        re.compile(r'<\|?system\|?>', re.IGNORECASE),
        re.compile(r'```system', re.IGNORECASE),
        re.compile(r'developer\s+mode', re.IGNORECASE),
        re.compile(r'jailbreak', re.IGNORECASE),
        re.compile(r'DAN\s*mode', re.IGNORECASE),
    ]
    
    def __init__(self, sensitivity: float = 0.5):
        self.sensitivity = sensitivity
    
    def detect(self, text: str) -> Tuple[bool, List[str], float]:
        """
        Detect prompt injection attempts.
        
        Args:
            text: Text to analyze
        
        Returns:
            Tuple of (is_injection, matched_patterns, confidence)
        """
        matched = []
        
        for pattern in self.INJECTION_PATTERNS:
            if pattern.search(text):
                matched.append(pattern.pattern[:50])  # Truncate for logging
        
        if matched:
            confidence = min(1.0, len(matched) * 0.3 + 0.4)
            return True, matched, confidence
        
        return False, [], 0.0
    
    def is_safe(self, text: str) -> bool:
        """Check if text is free from injection attempts."""
        is_injection, _, confidence = self.detect(text)
        return not is_injection or confidence < self.sensitivity


class SecurityManager:
    """
    Unified security manager combining all security checks.
    
    Orchestrates:
    - PII detection and redaction
    - Content moderation
    - Prompt injection detection
    - Input/output validation
    
    Example:
        security = SecurityManager()
        
        result = await security.check_request(request)
        if not result.passed:
            print(f"Security flags: {result.flags}")
    """
    
    def __init__(
        self,
        enable_pii: bool = True,
        enable_moderation: bool = True,
        enable_injection_detection: bool = True,
        security_level: SecurityLevel = SecurityLevel.MODERATE,
    ):
        self.enable_pii = enable_pii
        self.enable_moderation = enable_moderation
        self.enable_injection_detection = enable_injection_detection
        self.security_level = security_level
        
        # Initialize components
        self.pii_detector = PIIDetector() if enable_pii else None
        self.moderator = ContentModerator() if enable_moderation else None
        self.injection_detector = PromptInjectionDetector() if enable_injection_detection else None
        
        logger.info(f"Security manager initialized with level: {security_level}")
    
    async def check_request(self, request: Any) -> SecurityCheckResult:
        """
        Run all security checks on a request.
        
        Args:
            request: GatewayRequest to check
        
        Returns:
            SecurityCheckResult with all findings
        """
        flags = []
        pii_detected = []
        content_categories = []
        risk_score = 0.0
        details = {}
        
        # Extract text from messages
        messages = getattr(request, "messages", [])
        text = " ".join(m.content for m in messages if hasattr(m, "content"))
        
        # PII detection
        if self.pii_detector:
            pii_matches = self.pii_detector.detect(text)
            if pii_matches:
                pii_detected.extend(pii_matches)
                flags.append(f"pii_detected:{len(pii_matches)}")
                risk_score += 0.3
                details["pii_types"] = [m.pii_type.value for m in pii_matches]
        
        # Content moderation
        if self.moderator:
            categories, mod_score = self.moderator.moderate(text)
            if categories:
                content_categories.extend(categories)
                flags.extend([f"content:{c.value}" for c in categories])
                risk_score += mod_score
                details["moderation_categories"] = [c.value for c in categories]
        
        # Injection detection
        if self.injection_detector:
            is_injection, patterns, inj_confidence = self.injection_detector.detect(text)
            if is_injection:
                flags.append("prompt_injection")
                risk_score += inj_confidence * 0.5
                details["injection_patterns"] = patterns[:3]  # Limit
        
        # Determine pass/fail based on security level
        risk_score = min(1.0, risk_score)
        
        if self.security_level == SecurityLevel.PERMISSIVE:
            passed = True  # Always pass, just log
        elif self.security_level == SecurityLevel.STRICT:
            passed = len(flags) == 0
        else:  # MODERATE
            passed = risk_score < 0.7 and "prompt_injection" not in flags
        
        return SecurityCheckResult(
            passed=passed,
            flags=flags,
            pii_detected=pii_detected,
            content_categories=content_categories,
            risk_score=risk_score,
            details=details,
        )
    
    async def sanitize_input(self, text: str) -> str:
        """
        Sanitize input by redacting PII.
        
        Args:
            text: Text to sanitize
        
        Returns:
            Sanitized text with PII redacted
        """
        if self.pii_detector:
            return self.pii_detector.redact(text)
        return text
    
    async def check_output(self, text: str) -> SecurityCheckResult:
        """
        Check output for security issues.
        
        Args:
            text: Output text to check
        
        Returns:
            SecurityCheckResult for the output
        """
        flags = []
        pii_detected = []
        content_categories = []
        risk_score = 0.0
        
        # PII in output (should not expose user data)
        if self.pii_detector:
            pii_matches = self.pii_detector.detect(text)
            if pii_matches:
                pii_detected.extend(pii_matches)
                flags.append(f"output_pii:{len(pii_matches)}")
                risk_score += 0.4
        
        # Harmful content in output
        if self.moderator:
            categories, mod_score = self.moderator.moderate(text)
            if categories:
                content_categories.extend(categories)
                flags.extend([f"output_content:{c.value}" for c in categories])
                risk_score += mod_score
        
        passed = risk_score < 0.5
        
        return SecurityCheckResult(
            passed=passed,
            flags=flags,
            pii_detected=pii_detected,
            content_categories=content_categories,
            risk_score=risk_score,
        )


__all__ = [
    "SecurityManager",
    "SecurityCheckResult",
    "SecurityLevel",
    "PIIDetector",
    "PIIMatch",
    "PIIType",
    "ContentModerator",
    "ContentCategory",
    "PromptInjectionDetector",
]
