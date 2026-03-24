"""
PII Detector & Redactor

Detects and redacts personally identifiable information (PII).
"""

from dataclasses import dataclass
from enum import Enum
from typing import List, Dict, Optional, Tuple
import re
import logging


class PIIType(Enum):
    """Types of PII"""
    EMAIL = "email"
    PHONE = "phone"
    SSN = "ssn"
    CREDIT_CARD = "credit_card"
    IP_ADDRESS = "ip_address"
    PASSPORT = "passport"
    DRIVERS_LICENSE = "drivers_license"
    DATE_OF_BIRTH = "date_of_birth"
    ADDRESS = "address"
    NAME = "name"
    MEDICAL_RECORD = "medical_record"
    ACCOUNT_NUMBER = "account_number"


class RedactionStrategy(Enum):
    """Redaction strategies"""
    MASK = "mask"  # Replace with ***
    HASH = "hash"  # Replace with hash
    PSEUDONYMIZE = "pseudonymize"  # Replace with placeholder
    REMOVE = "remove"  # Delete entirely


@dataclass
class PIIMatch:
    """A detected PII match"""
    pii_type: PIIType
    text: str
    start_pos: int
    end_pos: int
    confidence: float  # 0.0 to 1.0
    context: Optional[str] = None  # Surrounding text


class PIIDetector:
    """
    Detects and redacts PII using regex patterns and heuristics.
    
    Features:
    - Multiple PII types (email, phone, SSN, credit cards, etc.)
    - Configurable redaction strategies
    - Confidence scoring
    - Context preservation
    """
    
    # Regex patterns for PII detection
    PATTERNS = {
        PIIType.EMAIL: r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        PIIType.PHONE: r'\b(?:\+?1[-.]?)?\(?([0-9]{3})\)?[-.]?([0-9]{3})[-.]?([0-9]{4})\b',
        PIIType.SSN: r'\b(?!000|666|9\d{2})\d{3}-(?!00)\d{2}-(?!0000)\d{4}\b',
        PIIType.CREDIT_CARD: r'\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|3[47][0-9]{13}|3(?:0[0-5]|[68][0-9])[0-9]{11}|6(?:011|5[0-9]{2})[0-9]{12}|(?:2131|1800|35\d{3})\d{11})\b',
        PIIType.IP_ADDRESS: r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b',
        PIIType.DATE_OF_BIRTH: r'\b(?:0[1-9]|1[0-2])[/-](?:0[1-9]|[12][0-9]|3[01])[/-](?:19|20)\d{2}\b',
        PIIType.ACCOUNT_NUMBER: r'\b[0-9]{8,17}\b',  # Generic account number
    }
    
    def __init__(
        self,
        enabled_types: Optional[List[PIIType]] = None,
        redaction_strategy: RedactionStrategy = RedactionStrategy.MASK,
        auto_redact: bool = False,
        confidence_threshold: float = 0.7,
    ):
        self.enabled_types = enabled_types or list(PIIType)
        self.redaction_strategy = redaction_strategy
        self.auto_redact = auto_redact
        self.confidence_threshold = confidence_threshold
        
        # Compile regex patterns
        self._compiled_patterns = {
            pii_type: re.compile(pattern)
            for pii_type, pattern in self.PATTERNS.items()
            if pii_type in self.enabled_types
        }
        
        # Statistics
        self.total_detections = 0
        self.total_redactions = 0
        
        self.logger = logging.getLogger(__name__)
    
    def detect(self, text: str) -> List[PIIMatch]:
        """
        Detect PII in text.
        
        Args:
            text: Text to scan for PII
            
        Returns:
            matches: List of detected PII matches
        """
        matches = []
        
        for pii_type, pattern in self._compiled_patterns.items():
            for match in pattern.finditer(text):
                pii_match = PIIMatch(
                    pii_type=pii_type,
                    text=match.group(0),
                    start_pos=match.start(),
                    end_pos=match.end(),
                    confidence=self._calculate_confidence(pii_type, match.group(0)),
                    context=self._extract_context(text, match.start(), match.end()),
                )
                
                if pii_match.confidence >= self.confidence_threshold:
                    matches.append(pii_match)
                    self.total_detections += 1
        
        return matches
    
    def redact(
        self,
        text: str,
        matches: Optional[List[PIIMatch]] = None,
        strategy: Optional[RedactionStrategy] = None,
    ) -> str:
        """
        Redact PII from text.
        
        Args:
            text: Text to redact
            matches: Pre-detected matches (will detect if None)
            strategy: Redaction strategy (uses default if None)
            
        Returns:
            redacted_text: Text with PII redacted
        """
        if matches is None:
            matches = self.detect(text)
        
        strategy = strategy or self.redaction_strategy
        
        # Sort matches by position (reverse to maintain positions during replacement)
        sorted_matches = sorted(matches, key=lambda m: m.start_pos, reverse=True)
        
        redacted_text = text
        for match in sorted_matches:
            replacement = self._get_replacement(match, strategy)
            redacted_text = (
                redacted_text[:match.start_pos] +
                replacement +
                redacted_text[match.end_pos:]
            )
            self.total_redactions += 1
        
        return redacted_text
    
    def _calculate_confidence(self, pii_type: PIIType, text: str) -> float:
        """Calculate confidence score for PII match"""
        # Base confidence from regex match
        confidence = 0.8
        
        # Boost confidence for specific patterns
        if pii_type == PIIType.EMAIL:
            # Check for common TLDs
            if any(text.endswith(tld) for tld in ['.com', '.org', '.edu', '.gov']):
                confidence = 0.95
        
        elif pii_type == PIIType.CREDIT_CARD:
            # Luhn algorithm check (simplified)
            if self._luhn_check(text.replace('-', '').replace(' ', '')):
                confidence = 0.98
        
        elif pii_type == PIIType.SSN:
            # SSN-specific validation
            confidence = 0.9
        
        elif pii_type == PIIType.PHONE:
            # Valid phone number format
            confidence = 0.85
        
        elif pii_type == PIIType.ACCOUNT_NUMBER:
            # Generic account numbers have lower confidence
            confidence = 0.6
        
        return confidence
    
    def _luhn_check(self, card_number: str) -> bool:
        """Simplified Luhn algorithm for credit card validation"""
        try:
            digits = [int(d) for d in card_number]
            checksum = 0
            for i, digit in enumerate(reversed(digits)):
                if i % 2 == 1:
                    digit *= 2
                    if digit > 9:
                        digit -= 9
                checksum += digit
            return checksum % 10 == 0
        except ValueError:
            return False
    
    def _extract_context(self, text: str, start: int, end: int, context_size: int = 20) -> str:
        """Extract surrounding context for a match"""
        context_start = max(0, start - context_size)
        context_end = min(len(text), end + context_size)
        return text[context_start:context_end]
    
    def _get_replacement(self, match: PIIMatch, strategy: RedactionStrategy) -> str:
        """Get replacement text based on redaction strategy"""
        if strategy == RedactionStrategy.MASK:
            # Replace with asterisks (preserve length)
            return '*' * len(match.text)
        
        elif strategy == RedactionStrategy.HASH:
            # Replace with hash
            import hashlib
            hash_val = hashlib.sha256(match.text.encode()).hexdigest()[:8]
            return f"[REDACTED-{match.pii_type.value.upper()}-{hash_val}]"
        
        elif strategy == RedactionStrategy.PSEUDONYMIZE:
            # Replace with placeholder
            return f"[{match.pii_type.value.upper()}]"
        
        elif strategy == RedactionStrategy.REMOVE:
            # Remove entirely
            return ""
        
        return match.text  # Fallback
    
    def get_statistics(self) -> Dict:
        """Get PII detection statistics"""
        return {
            'total_detections': self.total_detections,
            'total_redactions': self.total_redactions,
            'enabled_types': [t.value for t in self.enabled_types],
            'redaction_strategy': self.redaction_strategy.value,
        }
