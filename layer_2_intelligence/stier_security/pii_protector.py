# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - PII Protector
# ═══════════════════════════════════════════════════════════════════════════════
# Detects and redacts personally identifiable information.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, ClassVar, Dict, List, Optional, Set

from ..core import (
    BaseModule,
    ExecutionContext,
    Result,
    Ok,
)


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class PIIType(Enum):
    """Types of PII."""
    EMAIL = auto()
    PHONE = auto()
    SSN = auto()
    CREDIT_CARD = auto()
    IP_ADDRESS = auto()
    NAME = auto()
    ADDRESS = auto()
    DATE_OF_BIRTH = auto()
    PASSPORT = auto()
    DRIVER_LICENSE = auto()
    BANK_ACCOUNT = auto()
    API_KEY = auto()
    PASSWORD = auto()


@dataclass
class PIIEntity:
    """A detected PII entity."""
    type: PIIType
    value: str
    start: int
    end: int
    confidence: float = 1.0
    redacted_value: Optional[str] = None


@dataclass
class RedactionConfig:
    """Configuration for PII redaction."""
    types_to_redact: Set[PIIType] = field(default_factory=lambda: set(PIIType))
    redaction_char: str = "*"
    preserve_format: bool = True
    min_confidence: float = 0.5
    replacement_map: Dict[PIIType, str] = field(default_factory=lambda: {
        PIIType.EMAIL: "[EMAIL]",
        PIIType.PHONE: "[PHONE]",
        PIIType.SSN: "[SSN]",
        PIIType.CREDIT_CARD: "[CC]",
        PIIType.IP_ADDRESS: "[IP]",
        PIIType.NAME: "[NAME]",
        PIIType.ADDRESS: "[ADDRESS]",
        PIIType.API_KEY: "[API_KEY]",
        PIIType.PASSWORD: "[PASSWORD]",
    })


@dataclass
class PIIResult:
    """Result from PII detection."""
    entities: List[PIIEntity]
    redacted_text: str
    original_text: str
    has_pii: bool


# ═══════════════════════════════════════════════════════════════════════════════
# PII PATTERNS
# ═══════════════════════════════════════════════════════════════════════════════

PII_PATTERNS: Dict[PIIType, str] = {
    PIIType.EMAIL: r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
    
    PIIType.PHONE: r'''(?x)
        (?:\+1[-.\s]?)?
        (?:\([0-9]{3}\)|[0-9]{3})
        [-.\s]?
        [0-9]{3}
        [-.\s]?
        [0-9]{4}
    ''',
    
    PIIType.SSN: r'\b\d{3}[-\s]?\d{2}[-\s]?\d{4}\b',
    
    PIIType.CREDIT_CARD: r'''(?x)
        \b(?:
            4[0-9]{12}(?:[0-9]{3})?|           # Visa
            5[1-5][0-9]{14}|                    # MasterCard
            3[47][0-9]{13}|                     # Amex
            6(?:011|5[0-9]{2})[0-9]{12}        # Discover
        )\b
    ''',
    
    PIIType.IP_ADDRESS: r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
    
    PIIType.API_KEY: r'''(?x)
        \b(?:
            sk[-_][a-zA-Z0-9]{32,}|             # OpenAI style
            ghp_[a-zA-Z0-9]{36}|                 # GitHub PAT
            xox[baprs]-[a-zA-Z0-9-]{10,}|       # Slack
            AIza[a-zA-Z0-9_-]{35}|              # Google API
            [a-zA-Z0-9]{32,64}                   # Generic long key
        )\b
    ''',
    
    PIIType.PASSWORD: r'''(?x)
        (?:password|passwd|pwd|secret|token)
        \s*[:=]\s*
        ["']?
        ([^\s"']{8,})
        ["']?
    ''',
}


# ═══════════════════════════════════════════════════════════════════════════════
# PII PROTECTOR
# ═══════════════════════════════════════════════════════════════════════════════

class PIIProtector(BaseModule[str, PIIResult]):
    """
    Detects and redacts personally identifiable information.
    
    Features:
    - Multiple PII types
    - Configurable redaction
    - Format preservation
    - Confidence scoring
    
    Example:
        protector = PIIProtector()
        
        async with protector.lifecycle() as p:
            result = await p.protect("Email me at john@example.com")
            print(result.redacted_text)  # "Email me at [EMAIL]"
    """
    
    MODULE_NAME: ClassVar[str] = "PIIProtector"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"security", "pii_protection"}
    
    def __init__(
        self,
        config: Optional[RedactionConfig] = None,
        **kwargs,
    ):
        """
        Initialize the PII protector.
        
        Args:
            config: Redaction configuration
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._config = config or RedactionConfig()
        self._compiled_patterns: Dict[PIIType, re.Pattern] = {}
    
    async def _on_initialize(self) -> None:
        """Compile patterns."""
        for pii_type, pattern in PII_PATTERNS.items():
            self._compiled_patterns[pii_type] = re.compile(
                pattern,
                re.IGNORECASE | re.VERBOSE
            )
    
    async def detect(
        self,
        text: str,
    ) -> List[PIIEntity]:
        """
        Detect PII in text.
        
        Args:
            text: Text to analyze
            
        Returns:
            List of detected PII entities
        """
        entities = []
        
        for pii_type, compiled in self._compiled_patterns.items():
            for match in compiled.finditer(text):
                value = match.group()
                
                # Calculate confidence based on pattern strength
                confidence = self._calculate_confidence(pii_type, value)
                
                if confidence >= self._config.min_confidence:
                    entities.append(PIIEntity(
                        type=pii_type,
                        value=value,
                        start=match.start(),
                        end=match.end(),
                        confidence=confidence,
                    ))
        
        # Sort by position
        entities.sort(key=lambda e: e.start)
        
        return entities
    
    async def protect(
        self,
        text: str,
    ) -> PIIResult:
        """
        Detect and redact PII in text.
        
        Args:
            text: Text to protect
            
        Returns:
            Protection result with redacted text
        """
        entities = await self.detect(text)
        
        # Redact from end to preserve positions
        redacted = text
        for entity in reversed(entities):
            if entity.type in self._config.types_to_redact:
                replacement = self._get_replacement(entity)
                entity.redacted_value = replacement
                redacted = redacted[:entity.start] + replacement + redacted[entity.end:]
        
        result = PIIResult(
            entities=entities,
            redacted_text=redacted,
            original_text=text,
            has_pii=len(entities) > 0,
        )
        
        if result.has_pii:
            await self._emit_event("pii_detected", {
                "entity_count": len(entities),
                "types": list(set(e.type.name for e in entities)),
            })
        
        return result
    
    def _calculate_confidence(
        self,
        pii_type: PIIType,
        value: str,
    ) -> float:
        """Calculate confidence score for a match."""
        # Base confidence
        confidence = 0.8
        
        # Adjust based on type-specific validation
        if pii_type == PIIType.EMAIL:
            if '.' in value.split('@')[-1]:
                confidence = 0.95
                
        elif pii_type == PIIType.PHONE:
            digits = sum(c.isdigit() for c in value)
            if digits >= 10:
                confidence = 0.9
                
        elif pii_type == PIIType.CREDIT_CARD:
            # Luhn check would go here
            if len(value.replace(' ', '').replace('-', '')) in [15, 16]:
                confidence = 0.85
                
        elif pii_type == PIIType.SSN:
            parts = re.split(r'[-\s]', value)
            if len(parts) == 3 and all(p.isdigit() for p in parts):
                confidence = 0.9
                
        elif pii_type == PIIType.API_KEY:
            if len(value) >= 32:
                confidence = 0.75  # Lower - could be false positive
        
        return confidence
    
    def _get_replacement(self, entity: PIIEntity) -> str:
        """Get replacement text for entity."""
        if entity.type in self._config.replacement_map:
            return self._config.replacement_map[entity.type]
        
        if self._config.preserve_format:
            # Preserve some format while masking
            value = entity.value
            if '@' in value:  # Email
                parts = value.split('@')
                masked = parts[0][0] + self._config.redaction_char * (len(parts[0]) - 2) + parts[0][-1]
                return f"{masked}@{parts[1]}"
            else:
                # Mask middle portion
                length = len(value)
                if length <= 4:
                    return self._config.redaction_char * length
                return value[0] + self._config.redaction_char * (length - 2) + value[-1]
        
        return self._config.redaction_char * len(entity.value)
    
    async def _execute(
        self,
        input: str,
        context: ExecutionContext,
    ) -> Result[PIIResult, Exception]:
        """Execute via BaseModule interface."""
        result = await self.protect(input)
        return Ok(result)
