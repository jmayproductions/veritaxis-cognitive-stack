"""
PII Detection and Redaction Module
===================================

Detects and redacts Personally Identifiable Information (PII) from text before
sending to LLM APIs. Uses regex patterns and optional ML-based Named Entity Recognition
for comprehensive PII protection.

Features:
- Regex-based detection for SSN, credit cards, emails, phone numbers
- ML-based Named Entity Recognition for names, organizations, locations
- Configurable redaction strategies (mask, hash, remove, placeholder)
- Audit trail of detected PII
- Reversible redaction for response re-identification

Author: Veritaxis
Date: 2025
"""

import re
import hashlib
import json
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Tuple, Callable
from enum import Enum
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PIIType(Enum):
    """Types of PII that can be detected."""
    SSN = "ssn"
    CREDIT_CARD = "credit_card"
    EMAIL = "email"
    PHONE = "phone"
    IP_ADDRESS = "ip_address"
    URL = "url"
    NAME = "name"
    ORGANIZATION = "organization"
    LOCATION = "location"
    DATE_OF_BIRTH = "date_of_birth"
    PASSPORT = "passport"
    DRIVER_LICENSE = "driver_license"
    MEDICAL_ID = "medical_id"
    BANK_ACCOUNT = "bank_account"
    CUSTOM = "custom"


class RedactionStrategy(Enum):
    """Strategies for handling detected PII."""
    MASK = "mask"  # Replace with asterisks (e.g., "***-**-1234")
    HASH = "hash"  # Replace with hash of value
    REMOVE = "remove"  # Remove entirely
    PLACEHOLDER = "placeholder"  # Replace with [TYPE_REDACTED]
    PARTIAL = "partial"  # Show last 4 digits only


@dataclass
class PIIMatch:
    """Represents a detected PII instance."""
    pii_type: PIIType
    value: str
    start: int
    end: int
    confidence: float = 1.0
    context: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "type": self.pii_type.value,
            "value": self.value,
            "start": self.start,
            "end": self.end,
            "confidence": self.confidence,
            "context": self.context
        }


@dataclass
class RedactionResult:
    """Result of PII redaction."""
    original_text: str
    redacted_text: str
    pii_detected: List[PIIMatch]
    redaction_map: Dict[str, str] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "original_length": len(self.original_text),
            "redacted_length": len(self.redacted_text),
            "pii_count": len(self.pii_detected),
            "pii_types": list(set(match.pii_type.value for match in self.pii_detected)),
            "pii_detected": [match.to_dict() for match in self.pii_detected],
            "redaction_map": self.redaction_map,
            "metadata": self.metadata
        }


# Alias for backward compatibility
PIIDetectionResult = RedactionResult


class PIIDetector:
    """
    Detects PII in text using regex patterns and optional ML-based NER.
    """
    
    # Regex patterns for common PII types
    PATTERNS = {
        PIIType.SSN: [
            r'\b\d{3}-\d{2}-\d{4}\b',  # Format: 123-45-6789
            r'\b\d{3}\s\d{2}\s\d{4}\b',  # Format: 123 45 6789
            r'\b\d{9}\b'  # Format: 123456789
        ],
        PIIType.CREDIT_CARD: [
            r'\b(?:\d{4}[-\s]?){3}\d{4}\b',  # Format: 1234-5678-9012-3456
            r'\b\d{13,16}\b'  # Format: 1234567890123456
        ],
        PIIType.EMAIL: [
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        ],
        PIIType.PHONE: [
            r'\b\d{3}-\d{3}-\d{4}\b',  # Format: 123-456-7890
            r'\b\(\d{3}\)\s*\d{3}-\d{4}\b',  # Format: (123) 456-7890
            r'\b\d{3}\.\d{3}\.\d{4}\b',  # Format: 123.456.7890
            r'\b\+\d{1,3}\s?\d{3}\s?\d{3}\s?\d{4}\b'  # International
        ],
        PIIType.IP_ADDRESS: [
            r'\b(?:\d{1,3}\.){3}\d{1,3}\b'  # IPv4
        ],
        PIIType.URL: [
            r'https?://(?:www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b(?:[-a-zA-Z0-9()@:%_\+.~#?&/=]*)'
        ],
        PIIType.DATE_OF_BIRTH: [
            r'\b(?:0[1-9]|1[0-2])/(?:0[1-9]|[12]\d|3[01])/(?:19|20)\d{2}\b',  # MM/DD/YYYY
            r'\b(?:19|20)\d{2}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])\b'  # YYYY-MM-DD
        ],
        PIIType.PASSPORT: [
            r'\b[A-Z]{1,2}\d{6,9}\b'  # US passport format
        ],
        PIIType.BANK_ACCOUNT: [
            r'\b\d{8,17}\b'  # Bank account numbers
        ]
    }
    
    def __init__(self, 
                 enable_ml: bool = False,
                 custom_patterns: Optional[Dict[PIIType, List[str]]] = None):
        """
        Initialize PII detector.
        
        Args:
            enable_ml: Enable ML-based NER (requires additional libraries)
            custom_patterns: Additional custom regex patterns
        """
        self.enable_ml = enable_ml
        self.patterns = self.PATTERNS.copy()
        
        if custom_patterns:
            self.patterns.update(custom_patterns)
        
        # Compile all patterns for performance
        self.compiled_patterns = {
            pii_type: [re.compile(pattern, re.IGNORECASE) 
                      for pattern in patterns]
            for pii_type, patterns in self.patterns.items()
        }
        
        # ML model (placeholder - would use spaCy or similar)
        self.ner_model = None
        if enable_ml:
            self._load_ner_model()
    
    def _load_ner_model(self):
        """Load ML-based NER model (placeholder)."""
        # In production, would load spaCy model:
        # import spacy
        # self.ner_model = spacy.load("en_core_web_sm")
        logger.info("ML-based NER enabled (placeholder - would load spaCy model)")
    
    def detect(self, text: str, 
               pii_types: Optional[List[PIIType]] = None) -> List[PIIMatch]:
        """
        Detect PII in text.
        
        Args:
            text: Text to analyze
            pii_types: Specific PII types to detect (None = all)
            
        Returns:
            List of detected PII matches
        """
        matches = []
        
        # Determine which types to check
        types_to_check = pii_types or list(self.compiled_patterns.keys())
        
        # Regex-based detection
        for pii_type in types_to_check:
            if pii_type not in self.compiled_patterns:
                continue
                
            for pattern in self.compiled_patterns[pii_type]:
                for match in pattern.finditer(text):
                    # Validate match (e.g., Luhn algorithm for credit cards)
                    if self._validate_match(pii_type, match.group()):
                        matches.append(PIIMatch(
                            pii_type=pii_type,
                            value=match.group(),
                            start=match.start(),
                            end=match.end(),
                            confidence=1.0,
                            context=self._extract_context(text, match.start(), match.end())
                        ))
        
        # ML-based detection (if enabled)
        if self.enable_ml and self.ner_model:
            ml_matches = self._detect_with_ml(text)
            matches.extend(ml_matches)
        
        # Remove duplicates and overlaps
        matches = self._deduplicate_matches(matches)
        
        return matches
    
    def _validate_match(self, pii_type: PIIType, value: str) -> bool:
        """
        Validate detected PII (e.g., Luhn algorithm for credit cards).
        
        Args:
            pii_type: Type of PII
            value: Detected value
            
        Returns:
            True if valid
        """
        if pii_type == PIIType.CREDIT_CARD:
            return self._validate_credit_card(value)
        elif pii_type == PIIType.SSN:
            return self._validate_ssn(value)
        elif pii_type == PIIType.EMAIL:
            return '@' in value and '.' in value.split('@')[1]
        
        return True
    
    def _validate_credit_card(self, number: str) -> bool:
        """Validate credit card using Luhn algorithm."""
        # Remove non-digits
        digits = re.sub(r'\D', '', number)
        
        if len(digits) < 13 or len(digits) > 16:
            return False
        
        # Luhn algorithm
        checksum = 0
        reverse_digits = digits[::-1]
        
        for i, digit in enumerate(reverse_digits):
            n = int(digit)
            if i % 2 == 1:
                n *= 2
                if n > 9:
                    n -= 9
            checksum += n
        
        return checksum % 10 == 0
    
    def _validate_ssn(self, ssn: str) -> bool:
        """Validate SSN format."""
        # Remove non-digits
        digits = re.sub(r'\D', '', ssn)
        
        if len(digits) != 9:
            return False
        
        # Invalid SSN patterns
        if digits == '000000000':
            return False
        if digits[:3] == '000' or digits[:3] == '666':
            return False
        if digits[:3].startswith('9'):
            return False
        
        return True
    
    def _extract_context(self, text: str, start: int, end: int, 
                        window: int = 30) -> str:
        """Extract context around detected PII."""
        context_start = max(0, start - window)
        context_end = min(len(text), end + window)
        context = text[context_start:context_end]
        
        # Replace the actual PII value with [REDACTED]
        pii_start = start - context_start
        pii_end = end - context_start
        context = context[:pii_start] + "[REDACTED]" + context[pii_end:]
        
        return context.strip()
    
    def _detect_with_ml(self, text: str) -> List[PIIMatch]:
        """Detect PII using ML-based NER (placeholder)."""
        # In production, would use spaCy:
        # doc = self.ner_model(text)
        # matches = []
        # for ent in doc.ents:
        #     if ent.label_ == "PERSON":
        #         matches.append(PIIMatch(
        #             pii_type=PIIType.NAME,
        #             value=ent.text,
        #             start=ent.start_char,
        #             end=ent.end_char,
        #             confidence=0.8
        #         ))
        return []
    
    def _deduplicate_matches(self, matches: List[PIIMatch]) -> List[PIIMatch]:
        """Remove duplicate and overlapping matches."""
        if not matches:
            return []
        
        # Sort by start position
        sorted_matches = sorted(matches, key=lambda m: (m.start, -m.confidence))
        
        deduplicated = []
        for match in sorted_matches:
            # Check if overlaps with any existing match
            overlaps = False
            for existing in deduplicated:
                if (match.start < existing.end and match.end > existing.start):
                    overlaps = True
                    break
            
            if not overlaps:
                deduplicated.append(match)
        
        return deduplicated


class PIIRedactor:
    """
    Redacts detected PII from text using various strategies.
    """
    
    def __init__(self, detector: Optional[PIIDetector] = None):
        """
        Initialize PII redactor.
        
        Args:
            detector: PIIDetector instance (creates new if None)
        """
        self.detector = detector or PIIDetector()
        self.redaction_counter = 0
    
    def redact(self, 
               text: str,
               strategy: RedactionStrategy = RedactionStrategy.PLACEHOLDER,
               pii_types: Optional[List[PIIType]] = None,
               preserve_structure: bool = True) -> RedactionResult:
        """
        Redact PII from text.
        
        Args:
            text: Text to redact
            strategy: Redaction strategy to use
            pii_types: Specific PII types to redact (None = all)
            preserve_structure: Maintain text structure (length, format)
            
        Returns:
            RedactionResult with redacted text and metadata
        """
        # Detect PII
        matches = self.detector.detect(text, pii_types)
        
        if not matches:
            return RedactionResult(
                original_text=text,
                redacted_text=text,
                pii_detected=[],
                metadata={"strategy": strategy.value}
            )
        
        # Sort matches by position (reverse order for easier replacement)
        sorted_matches = sorted(matches, key=lambda m: m.start, reverse=True)
        
        # Redact each match
        redacted_text = text
        redaction_map = {}
        
        for match in sorted_matches:
            redacted_value = self._redact_value(
                match.value, 
                match.pii_type,
                strategy,
                preserve_structure
            )
            
            # Replace in text
            redacted_text = (
                redacted_text[:match.start] + 
                redacted_value + 
                redacted_text[match.end:]
            )
            
            # Store mapping for potential reversal
            redaction_map[redacted_value] = match.value
        
        return RedactionResult(
            original_text=text,
            redacted_text=redacted_text,
            pii_detected=matches,
            redaction_map=redaction_map,
            metadata={
                "strategy": strategy.value,
                "preserve_structure": preserve_structure,
                "pii_count": len(matches),
                "pii_types": list(set(m.pii_type.value for m in matches))
            }
        )
    
    def _redact_value(self,
                     value: str,
                     pii_type: PIIType,
                     strategy: RedactionStrategy,
                     preserve_structure: bool) -> str:
        """
        Redact a single PII value.
        
        Args:
            value: Value to redact
            pii_type: Type of PII
            strategy: Redaction strategy
            preserve_structure: Maintain structure
            
        Returns:
            Redacted value
        """
        if strategy == RedactionStrategy.PLACEHOLDER:
            return f"[{pii_type.value.upper()}_REDACTED]"
        
        elif strategy == RedactionStrategy.MASK:
            if preserve_structure:
                # Keep format but mask digits/letters
                masked = ""
                for char in value:
                    if char.isdigit():
                        masked += "*"
                    elif char.isalpha():
                        masked += "X"
                    else:
                        masked += char
                return masked
            else:
                return "*" * len(value)
        
        elif strategy == RedactionStrategy.HASH:
            # Create deterministic hash
            hash_obj = hashlib.sha256(value.encode())
            return f"[HASH_{hash_obj.hexdigest()[:8]}]"
        
        elif strategy == RedactionStrategy.REMOVE:
            return ""
        
        elif strategy == RedactionStrategy.PARTIAL:
            # Show last 4 characters only
            if len(value) <= 4:
                return "*" * len(value)
            
            visible_chars = 4
            masked_length = len(value) - visible_chars
            
            if preserve_structure:
                # Keep separators
                masked = ""
                chars_to_mask = masked_length
                for char in value:
                    if chars_to_mask > 0:
                        if char.isdigit() or char.isalpha():
                            masked += "*"
                            chars_to_mask -= 1
                        else:
                            masked += char
                    else:
                        masked += char
                return masked
            else:
                return "*" * masked_length + value[-visible_chars:]
        
        return value
    
    def restore(self, 
                redacted_text: str,
                redaction_result: RedactionResult) -> str:
        """
        Restore original PII from redacted text (if reversible).
        
        Args:
            redacted_text: Redacted text
            redaction_result: Original redaction result with mapping
            
        Returns:
            Text with PII restored
        """
        restored_text = redacted_text
        
        # Reverse the redaction map
        for redacted, original in redaction_result.redaction_map.items():
            restored_text = restored_text.replace(redacted, original)
        
        return restored_text


class PIIAuditor:
    """
    Tracks and audits PII detection/redaction operations.
    """
    
    def __init__(self):
        """Initialize PII auditor."""
        self.audit_log: List[Dict[str, Any]] = []
    
    def log_detection(self,
                     text_id: str,
                     redaction_result: RedactionResult,
                     user_id: Optional[str] = None,
                     metadata: Optional[Dict[str, Any]] = None):
        """
        Log a PII detection/redaction operation.
        
        Args:
            text_id: Identifier for the text
            redaction_result: Result of redaction
            user_id: User who initiated the operation
            metadata: Additional metadata
        """
        from datetime import datetime
        
        audit_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "text_id": text_id,
            "user_id": user_id,
            "pii_count": len(redaction_result.pii_detected),
            "pii_types": list(set(m.pii_type.value for m in redaction_result.pii_detected)),
            "redaction_strategy": redaction_result.metadata.get("strategy"),
            "metadata": metadata or {}
        }
        
        self.audit_log.append(audit_entry)
        logger.info(f"PII Detection: {audit_entry['pii_count']} instances found in text {text_id}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get PII detection statistics."""
        if not self.audit_log:
            return {
                "total_operations": 0,
                "total_pii_detected": 0,
                "pii_by_type": {},
                "operations_by_user": {}
            }
        
        total_pii = sum(entry["pii_count"] for entry in self.audit_log)
        
        # Count by PII type
        pii_by_type = {}
        for entry in self.audit_log:
            for pii_type in entry["pii_types"]:
                pii_by_type[pii_type] = pii_by_type.get(pii_type, 0) + 1
        
        # Count by user
        operations_by_user = {}
        for entry in self.audit_log:
            user = entry.get("user_id", "unknown")
            operations_by_user[user] = operations_by_user.get(user, 0) + 1
        
        return {
            "total_operations": len(self.audit_log),
            "total_pii_detected": total_pii,
            "pii_by_type": pii_by_type,
            "operations_by_user": operations_by_user,
            "avg_pii_per_operation": total_pii / len(self.audit_log) if self.audit_log else 0
        }
    
    def export_audit_log(self, filepath: str):
        """Export audit log to JSON file."""
        with open(filepath, 'w') as f:
            json.dump(self.audit_log, f, indent=2)
        logger.info(f"Audit log exported to {filepath}")


# Convenience functions
def detect_pii(text: str, 
               pii_types: Optional[List[PIIType]] = None) -> List[PIIMatch]:
    """
    Convenience function to detect PII in text.
    
    Args:
        text: Text to analyze
        pii_types: Specific PII types to detect
        
    Returns:
        List of detected PII matches
    """
    detector = PIIDetector()
    return detector.detect(text, pii_types)


def redact_pii(text: str,
               strategy: RedactionStrategy = RedactionStrategy.PLACEHOLDER,
               pii_types: Optional[List[PIIType]] = None) -> RedactionResult:
    """
    Convenience function to redact PII from text.
    
    Args:
        text: Text to redact
        strategy: Redaction strategy
        pii_types: Specific PII types to redact
        
    Returns:
        RedactionResult with redacted text and metadata
    """
    redactor = PIIRedactor()
    return redactor.redact(text, strategy, pii_types)


# Example usage and testing
if __name__ == "__main__":
    print("=" * 80)
    print("PII DETECTION AND REDACTION MODULE")
    print("=" * 80)
    
    # Test data with various PII types
    test_text = """
    Hello, my name is John Doe and my email is john.doe@example.com.
    You can reach me at 555-123-4567 or (555) 987-6543.
    My SSN is 123-45-6789 and my credit card is 4532-1234-5678-9010.
    I live at 192.168.1.1 and my website is https://www.example.com.
    My date of birth is 01/15/1990 and passport number is AB1234567.
    Bank account: 123456789012
    """
    
    print("\n1. ORIGINAL TEXT:")
    print("-" * 80)
    print(test_text)
    
    # Test detection
    print("\n2. PII DETECTION:")
    print("-" * 80)
    detector = PIIDetector()
    matches = detector.detect(test_text)
    
    print(f"\nDetected {len(matches)} PII instances:")
    for i, match in enumerate(matches, 1):
        print(f"\n  {i}. {match.pii_type.value.upper()}")
        print(f"     Value: {match.value}")
        print(f"     Position: {match.start}-{match.end}")
        print(f"     Confidence: {match.confidence}")
        print(f"     Context: ...{match.context}...")
    
    # Test redaction with different strategies
    print("\n3. REDACTION STRATEGIES:")
    print("-" * 80)
    
    redactor = PIIRedactor(detector)
    
    # Strategy 1: Placeholder
    result_placeholder = redactor.redact(test_text, RedactionStrategy.PLACEHOLDER)
    print("\nA. PLACEHOLDER Strategy:")
    print(result_placeholder.redacted_text)
    
    # Strategy 2: Mask
    result_mask = redactor.redact(test_text, RedactionStrategy.MASK)
    print("\nB. MASK Strategy (preserve structure):")
    print(result_mask.redacted_text)
    
    # Strategy 3: Partial
    result_partial = redactor.redact(test_text, RedactionStrategy.PARTIAL)
    print("\nC. PARTIAL Strategy (last 4 chars visible):")
    print(result_partial.redacted_text)
    
    # Strategy 4: Hash
    result_hash = redactor.redact(test_text, RedactionStrategy.HASH)
    print("\nD. HASH Strategy:")
    print(result_hash.redacted_text)
    
    # Test selective redaction
    print("\n4. SELECTIVE REDACTION (emails and phones only):")
    print("-" * 80)
    result_selective = redactor.redact(
        test_text, 
        strategy=RedactionStrategy.PLACEHOLDER,
        pii_types=[PIIType.EMAIL, PIIType.PHONE]
    )
    print(result_selective.redacted_text)
    
    # Test auditing
    print("\n5. PII AUDIT LOG:")
    print("-" * 80)
    auditor = PIIAuditor()
    
    auditor.log_detection("text_001", result_placeholder, user_id="user123")
    auditor.log_detection("text_002", result_selective, user_id="user456")
    auditor.log_detection("text_003", result_mask, user_id="user123")
    
    stats = auditor.get_statistics()
    print(f"\nTotal operations: {stats['total_operations']}")
    print(f"Total PII detected: {stats['total_pii_detected']}")
    print(f"Average PII per operation: {stats['avg_pii_per_operation']:.2f}")
    print(f"\nPII by type:")
    for pii_type, count in sorted(stats['pii_by_type'].items()):
        print(f"  - {pii_type}: {count}")
    print(f"\nOperations by user:")
    for user, count in stats['operations_by_user'].items():
        print(f"  - {user}: {count}")
    
    # Test metadata
    print("\n6. REDACTION METADATA:")
    print("-" * 80)
    metadata = result_placeholder.to_dict()
    print(f"\nOriginal length: {metadata['original_length']} chars")
    print(f"Redacted length: {metadata['redacted_length']} chars")
    print(f"PII count: {metadata['pii_count']}")
    print(f"PII types found: {', '.join(metadata['pii_types'])}")
    
    # Test restoration (for reversible strategies)
    print("\n7. PII RESTORATION:")
    print("-" * 80)
    print("\nOriginal redacted text (placeholder):")
    print(result_placeholder.redacted_text[:200] + "...")
    
    restored = redactor.restore(result_placeholder.redacted_text, result_placeholder)
    print("\nRestored text:")
    print(restored[:200] + "...")
    print(f"\nRestoration match: {restored == test_text}")
    
    # Convenience function test
    print("\n8. CONVENIENCE FUNCTIONS:")
    print("-" * 80)
    
    quick_test = "Contact me at alice@example.com or 555-0123"
    quick_result = redact_pii(quick_test)
    print(f"\nOriginal: {quick_test}")
    print(f"Redacted: {quick_result.redacted_text}")
    
    print("\n" + "=" * 80)
    print("PII DETECTION MODULE TEST COMPLETE")
    print("=" * 80)
