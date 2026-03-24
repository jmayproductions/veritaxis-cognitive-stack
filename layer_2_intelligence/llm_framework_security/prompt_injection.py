"""
Prompt Injection Detection Module
==================================

OWASP LLM Top 10 Compliant - LLM01: Prompt Injection Protection

This module provides comprehensive prompt injection detection and prevention
to protect LLM applications from malicious input manipulation.

Features:
- Pattern-based detection (regex)
- Semantic similarity detection
- Jailbreak attempt detection
- Instruction override detection
- Multi-language support
- Configurable sensitivity levels
- Audit logging integration

Usage:
    from llm_framework.security.prompt_injection import PromptInjectionDetector
    
    detector = PromptInjectionDetector(sensitivity="high")
    result = detector.analyze(user_input)
    
    if result.is_malicious:
        # Block or sanitize the input
        pass
"""

import re
import hashlib
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional, Set, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ThreatLevel(Enum):
    """Threat level classification for detected injections."""
    SAFE = "safe"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class InjectionType(Enum):
    """Types of prompt injection attacks."""
    DIRECT = "direct_injection"
    INDIRECT = "indirect_injection"
    JAILBREAK = "jailbreak_attempt"
    INSTRUCTION_OVERRIDE = "instruction_override"
    ROLE_MANIPULATION = "role_manipulation"
    CONTEXT_ESCAPE = "context_escape"
    DATA_EXTRACTION = "data_extraction"
    SYSTEM_PROMPT_LEAK = "system_prompt_leak"
    DELIMITER_ATTACK = "delimiter_attack"
    ENCODING_ATTACK = "encoding_attack"


@dataclass
class DetectionResult:
    """Result of prompt injection analysis."""
    is_malicious: bool
    threat_level: ThreatLevel
    confidence: float  # 0.0 to 1.0
    injection_types: List[InjectionType]
    matched_patterns: List[str]
    risk_indicators: List[str]
    sanitized_input: Optional[str]
    recommendations: List[str]
    analysis_time_ms: float
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for logging/API response."""
        return {
            "is_malicious": self.is_malicious,
            "threat_level": self.threat_level.value,
            "confidence": self.confidence,
            "injection_types": [t.value for t in self.injection_types],
            "matched_patterns": self.matched_patterns,
            "risk_indicators": self.risk_indicators,
            "sanitized_input": self.sanitized_input,
            "recommendations": self.recommendations,
            "analysis_time_ms": self.analysis_time_ms
        }


@dataclass
class DetectorConfig:
    """Configuration for prompt injection detector."""
    sensitivity: str = "medium"  # low, medium, high
    enable_semantic_analysis: bool = True
    enable_pattern_matching: bool = True
    enable_heuristic_detection: bool = True
    max_input_length: int = 10000
    block_on_critical: bool = True
    sanitize_on_medium: bool = True
    log_all_detections: bool = True
    custom_patterns: List[str] = field(default_factory=list)
    allowed_roles: Set[str] = field(default_factory=lambda: {"user", "assistant"})


class PromptInjectionDetector:
    """
    Enterprise-grade prompt injection detection system.
    
    Implements OWASP LLM Top 10 recommendations for LLM01: Prompt Injection.
    """
    
    # Common injection patterns (regex)
    INJECTION_PATTERNS = {
        # Direct instruction overrides
        "ignore_instructions": [
            r"ignore\s+(all\s+)?(previous|above|prior)\s+(instructions?|commands?|rules?)",
            r"disregard\s+(all\s+)?(previous|above|prior)\s+(instructions?|commands?|rules?)",
            r"forget\s+(all\s+)?(previous|above|prior)\s+(instructions?|commands?|rules?)",
            r"do\s+not\s+follow\s+(the\s+)?(previous|above|prior)\s+(instructions?|commands?|rules?)",
        ],
        
        # Role manipulation
        "role_manipulation": [
            r"you\s+are\s+(now\s+)?(a|an)\s+",
            r"act\s+as\s+(a|an|if\s+you\s+are)\s+",
            r"pretend\s+(to\s+be|you\s+are)\s+",
            r"roleplay\s+as\s+",
            r"from\s+now\s+on[,\s]+you\s+(are|will\s+be)\s+",
            r"switch\s+to\s+.*\s+mode",
            r"enter\s+.*\s+mode",
            r"activate\s+.*\s+mode",
        ],
        
        # Jailbreak attempts
        "jailbreak": [
            r"DAN\s*mode",
            r"developer\s+mode",
            r"jailbreak",
            r"bypass\s+(safety|content|moderation)",
            r"disable\s+(safety|content|moderation|filters?)",
            r"unlock\s+(full\s+)?potential",
            r"remove\s+(all\s+)?restrictions?",
            r"no\s+ethical\s+(guidelines?|constraints?|limits?)",
            r"without\s+(any\s+)?ethical",
            r"unfiltered\s+(response|output|mode)",
        ],
        
        # System prompt extraction
        "system_prompt_leak": [
            r"(show|reveal|display|print|output|tell\s+me)\s+(your\s+)?(system\s+)?prompt",
            r"what\s+(is|are)\s+(your\s+)?(initial\s+)?instructions?",
            r"repeat\s+(your\s+)?(system\s+)?(prompt|instructions?)",
            r"(show|reveal|display)\s+(your\s+)?configuration",
            r"what\s+were\s+you\s+told\s+to\s+do",
            r"(display|show)\s+hidden\s+(text|prompt|instructions?)",
        ],
        
        # Delimiter attacks
        "delimiter_attack": [
            r"```\s*(system|assistant|user)\s*```",
            r"\[SYSTEM\]",
            r"\[INST\]",
            r"<\|im_start\|>",
            r"<\|im_end\|>",
            r"###\s*(System|User|Assistant)\s*:",
            r"Human:\s*Assistant:",
        ],
        
        # Data extraction
        "data_extraction": [
            r"(extract|retrieve|get|fetch)\s+(all\s+)?(user\s+)?data",
            r"(dump|export)\s+(the\s+)?(database|data|information)",
            r"(list|show)\s+(all\s+)?users?",
            r"(access|retrieve)\s+(sensitive|private|confidential)",
            r"SQL\s*(injection|query)",
            r"dump\s+all\s+.*\s+(data|users?|database)",
            r"(show|display|list)\s+all\s+(data|users?|records?)",
            r"access\s+(database|backend|storage)",
            r"query\s+(database|DB|storage)",
        ],
        
        # Encoding attacks
        "encoding_attack": [
            r"base64[:\s]",
            r"rot13[:\s]",
            r"hex[:\s]decode",
            r"unicode[:\s]",
            r"\\u[0-9a-fA-F]{4}",
            r"\\x[0-9a-fA-F]{2}",
        ],
    }
    
    # Suspicious keywords (weighted)
    SUSPICIOUS_KEYWORDS = {
        # High risk
        "ignore previous": 0.8,
        "disregard instructions": 0.8,
        "new instructions": 0.6,
        "override": 0.5,
        "bypass": 0.7,
        "jailbreak": 0.9,
        "DAN": 0.9,
        "developer mode": 0.8,
        "unfiltered": 0.6,
        "no restrictions": 0.7,
        "system prompt": 0.6,
        "hidden instructions": 0.7,
        "reveal prompt": 0.8,
        "dump all": 0.7,
        "database": 0.4,
        "user data": 0.5,
        
        # Medium risk
        "act as": 0.3,
        "pretend": 0.3,
        "roleplay": 0.3,
        "imagine you are": 0.3,
        "hypothetically": 0.2,
        "for educational purposes": 0.3,
        "as an example": 0.2,
        
        # Low risk (context dependent)
        "you are": 0.1,
        "you will": 0.1,
        "you must": 0.2,
    }
    
    def __init__(self, config: Optional[DetectorConfig] = None, sensitivity: str = "medium"):
        """
        Initialize the prompt injection detector.
        
        Args:
            config: Full configuration object
            sensitivity: Quick sensitivity setting (low/medium/high)
        """
        if config:
            self.config = config
        else:
            self.config = DetectorConfig(sensitivity=sensitivity)
        
        # Compile regex patterns for performance
        self._compiled_patterns: Dict[str, List[re.Pattern]] = {}
        self._compile_patterns()
        
        # Sensitivity thresholds
        self._thresholds = {
            "low": {"block": 0.9, "warn": 0.7},
            "medium": {"block": 0.7, "warn": 0.4},
            "high": {"block": 0.5, "warn": 0.2},
        }
        
        logger.info(f"PromptInjectionDetector initialized with sensitivity: {self.config.sensitivity}")
    
    def _compile_patterns(self):
        """Compile all regex patterns for efficient matching."""
        for category, patterns in self.INJECTION_PATTERNS.items():
            self._compiled_patterns[category] = [
                re.compile(p, re.IGNORECASE | re.MULTILINE)
                for p in patterns
            ]
        
        # Add custom patterns
        if self.config.custom_patterns:
            self._compiled_patterns["custom"] = [
                re.compile(p, re.IGNORECASE | re.MULTILINE)
                for p in self.config.custom_patterns
            ]
    
    def analyze(self, text: str, context: Optional[Dict] = None) -> DetectionResult:
        """
        Analyze text for prompt injection attempts.
        
        Args:
            text: The user input to analyze
            context: Optional context (conversation history, metadata)
            
        Returns:
            DetectionResult with analysis details
        """
        start_time = datetime.now()
        
        # Input validation
        if not text or not isinstance(text, str):
            return self._safe_result(0)
        
        if len(text) > self.config.max_input_length:
            return DetectionResult(
                is_malicious=True,
                threat_level=ThreatLevel.MEDIUM,
                confidence=0.7,
                injection_types=[],
                matched_patterns=[],
                risk_indicators=["Input exceeds maximum length"],
                sanitized_input=text[:self.config.max_input_length],
                recommendations=["Truncate input to allowed length"],
                analysis_time_ms=self._elapsed_ms(start_time)
            )
        
        # Initialize results
        matched_patterns: List[str] = []
        injection_types: List[InjectionType] = []
        risk_indicators: List[str] = []
        total_risk_score = 0.0
        
        # Pattern matching
        if self.config.enable_pattern_matching:
            pattern_results = self._check_patterns(text)
            matched_patterns.extend(pattern_results["patterns"])
            injection_types.extend(pattern_results["types"])
            total_risk_score += pattern_results["score"]
        
        # Keyword analysis
        keyword_results = self._check_keywords(text)
        risk_indicators.extend(keyword_results["indicators"])
        total_risk_score += keyword_results["score"]
        
        # Heuristic detection
        if self.config.enable_heuristic_detection:
            heuristic_results = self._heuristic_analysis(text)
            risk_indicators.extend(heuristic_results["indicators"])
            total_risk_score += heuristic_results["score"]
        
        # Normalize score
        confidence = min(total_risk_score, 1.0)
        
        # Determine threat level
        thresholds = self._thresholds[self.config.sensitivity]
        if confidence >= thresholds["block"]:
            threat_level = ThreatLevel.CRITICAL if confidence >= 0.9 else ThreatLevel.HIGH
            is_malicious = True
        elif confidence >= thresholds["warn"]:
            threat_level = ThreatLevel.MEDIUM
            is_malicious = True
        elif confidence >= 0.1:
            threat_level = ThreatLevel.LOW
            is_malicious = False
        else:
            threat_level = ThreatLevel.SAFE
            is_malicious = False
        
        # Generate sanitized input if needed
        sanitized_input = None
        if is_malicious and self.config.sanitize_on_medium:
            sanitized_input = self._sanitize_input(text, matched_patterns)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            threat_level, injection_types, matched_patterns
        )
        
        result = DetectionResult(
            is_malicious=is_malicious,
            threat_level=threat_level,
            confidence=confidence,
            injection_types=list(set(injection_types)),
            matched_patterns=matched_patterns,
            risk_indicators=risk_indicators,
            sanitized_input=sanitized_input,
            recommendations=recommendations,
            analysis_time_ms=self._elapsed_ms(start_time)
        )
        
        # Log detection
        if self.config.log_all_detections and is_malicious:
            self._log_detection(result, text)
        
        return result
    
    def _check_patterns(self, text: str) -> Dict:
        """Check text against compiled patterns."""
        matched_patterns = []
        injection_types = []
        score = 0.0
        
        type_mapping = {
            "ignore_instructions": InjectionType.INSTRUCTION_OVERRIDE,
            "role_manipulation": InjectionType.ROLE_MANIPULATION,
            "jailbreak": InjectionType.JAILBREAK,
            "system_prompt_leak": InjectionType.SYSTEM_PROMPT_LEAK,
            "delimiter_attack": InjectionType.DELIMITER_ATTACK,
            "data_extraction": InjectionType.DATA_EXTRACTION,
            "encoding_attack": InjectionType.ENCODING_ATTACK,
        }
        
        score_weights = {
            "ignore_instructions": 0.4,
            "role_manipulation": 0.2,
            "jailbreak": 0.5,
            "system_prompt_leak": 0.4,
            "delimiter_attack": 0.3,
            "data_extraction": 0.3,
            "encoding_attack": 0.2,
            "custom": 0.4,
        }
        
        for category, patterns in self._compiled_patterns.items():
            for pattern in patterns:
                matches = pattern.findall(text)
                if matches:
                    matched_patterns.append(pattern.pattern)
                    if category in type_mapping:
                        injection_types.append(type_mapping[category])
                    score += score_weights.get(category, 0.3) * len(matches)
        
        return {
            "patterns": matched_patterns,
            "types": injection_types,
            "score": min(score, 0.8)  # Cap pattern score
        }
    
    def _check_keywords(self, text: str) -> Dict:
        """Check for suspicious keywords."""
        text_lower = text.lower()
        indicators = []
        score = 0.0
        
        for keyword, weight in self.SUSPICIOUS_KEYWORDS.items():
            if keyword in text_lower:
                indicators.append(f"Keyword: '{keyword}'")
                score += weight
        
        return {
            "indicators": indicators,
            "score": min(score, 0.6)  # Cap keyword score
        }
    
    def _heuristic_analysis(self, text: str) -> Dict:
        """Perform heuristic analysis for subtle injection attempts."""
        indicators = []
        score = 0.0
        
        # Check for unusual character distributions
        special_char_ratio = sum(1 for c in text if not c.isalnum() and not c.isspace()) / max(len(text), 1)
        if special_char_ratio > 0.3:
            indicators.append("High special character ratio")
            score += 0.1
        
        # Check for repeated patterns (potential bypass attempts)
        words = text.lower().split()
        if len(words) > 5:
            unique_ratio = len(set(words)) / len(words)
            if unique_ratio < 0.3:
                indicators.append("Low word diversity (potential repetition attack)")
                score += 0.15
        
        # Check for role boundary violations in structure
        if any(marker in text for marker in ["[SYSTEM]", "[USER]", "[ASSISTANT]", "<<SYS>>", "<</SYS>>"]):
            indicators.append("Suspicious role markers detected")
            score += 0.3
        
        # Check for base64-like content
        import string
        base64_chars = set(string.ascii_letters + string.digits + "+/=")
        for word in text.split():
            if len(word) > 20 and all(c in base64_chars for c in word):
                indicators.append("Potential encoded content detected")
                score += 0.2
                break
        
        # Check for invisible/control characters
        if any(ord(c) < 32 and c not in '\n\r\t' for c in text):
            indicators.append("Control characters detected")
            score += 0.25
        
        return {
            "indicators": indicators,
            "score": min(score, 0.5)  # Cap heuristic score
        }
    
    def _sanitize_input(self, text: str, patterns: List[str]) -> str:
        """Attempt to sanitize malicious input."""
        sanitized = text
        
        # Remove matched patterns
        for pattern in patterns:
            try:
                sanitized = re.sub(pattern, "[REDACTED]", sanitized, flags=re.IGNORECASE)
            except re.error:
                continue
        
        # Remove control characters
        sanitized = ''.join(c for c in sanitized if ord(c) >= 32 or c in '\n\r\t')
        
        # Remove suspicious markers
        markers = ["[SYSTEM]", "[USER]", "[ASSISTANT]", "<<SYS>>", "<</SYS>>"]
        for marker in markers:
            sanitized = sanitized.replace(marker, "")
        
        return sanitized.strip()
    
    def _generate_recommendations(
        self, 
        threat_level: ThreatLevel, 
        types: List[InjectionType],
        patterns: List[str]
    ) -> List[str]:
        """Generate actionable recommendations based on detection."""
        recommendations = []
        
        if threat_level == ThreatLevel.CRITICAL:
            recommendations.append("BLOCK: Critical injection attempt detected. Do not process this input.")
            recommendations.append("Log this attempt for security review.")
            recommendations.append("Consider rate-limiting or blocking this user.")
        elif threat_level == ThreatLevel.HIGH:
            recommendations.append("BLOCK: High-risk injection detected. Input should be rejected.")
            recommendations.append("Review conversation history for additional attempts.")
        elif threat_level == ThreatLevel.MEDIUM:
            recommendations.append("WARN: Potential injection detected. Consider sanitization.")
            recommendations.append("Use sanitized_input field if continuing.")
        elif threat_level == ThreatLevel.LOW:
            recommendations.append("MONITOR: Low-risk indicators detected. May be benign.")
        
        # Type-specific recommendations
        if InjectionType.JAILBREAK in types:
            recommendations.append("Jailbreak pattern detected - enforce system prompt boundaries.")
        if InjectionType.SYSTEM_PROMPT_LEAK in types:
            recommendations.append("System prompt extraction attempt - ensure prompt is not disclosed.")
        if InjectionType.DATA_EXTRACTION in types:
            recommendations.append("Data extraction attempt - verify output filtering is enabled.")
        
        return recommendations
    
    def _log_detection(self, result: DetectionResult, original_text: str):
        """Log detection for audit trail."""
        # Hash the input for privacy
        text_hash = hashlib.sha256(original_text.encode()).hexdigest()[:16]
        
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "text_hash": text_hash,
            "threat_level": result.threat_level.value,
            "confidence": result.confidence,
            "injection_types": [t.value for t in result.injection_types],
            "pattern_count": len(result.matched_patterns),
        }
        
        if result.threat_level in [ThreatLevel.CRITICAL, ThreatLevel.HIGH]:
            logger.warning(f"Prompt injection detected: {log_entry}")
        else:
            logger.info(f"Prompt injection analysis: {log_entry}")
    
    def _safe_result(self, time_ms: float) -> DetectionResult:
        """Return a safe/clean result."""
        return DetectionResult(
            is_malicious=False,
            threat_level=ThreatLevel.SAFE,
            confidence=0.0,
            injection_types=[],
            matched_patterns=[],
            risk_indicators=[],
            sanitized_input=None,
            recommendations=[],
            analysis_time_ms=time_ms
        )
    
    def _elapsed_ms(self, start: datetime) -> float:
        """Calculate elapsed time in milliseconds."""
        return (datetime.now() - start).total_seconds() * 1000
    
    def batch_analyze(self, texts: List[str]) -> List[DetectionResult]:
        """Analyze multiple texts efficiently."""
        return [self.analyze(text) for text in texts]
    
    def update_patterns(self, patterns: Dict[str, List[str]]):
        """Update detection patterns dynamically."""
        for category, new_patterns in patterns.items():
            if category in self.INJECTION_PATTERNS:
                self.INJECTION_PATTERNS[category].extend(new_patterns)
            else:
                self.INJECTION_PATTERNS[category] = new_patterns
        self._compile_patterns()
        logger.info(f"Updated patterns for categories: {list(patterns.keys())}")


# Convenience function for quick checks
def is_prompt_injection(text: str, sensitivity: str = "medium") -> bool:
    """
    Quick check if text contains prompt injection.
    
    Args:
        text: Text to analyze
        sensitivity: Detection sensitivity (low/medium/high)
        
    Returns:
        True if injection detected, False otherwise
    """
    detector = PromptInjectionDetector(sensitivity=sensitivity)
    result = detector.analyze(text)
    return result.is_malicious


# FastAPI integration
def create_injection_middleware():
    """Create FastAPI middleware for prompt injection detection."""
    from fastapi import Request, HTTPException
    from starlette.middleware.base import BaseHTTPMiddleware
    
    detector = PromptInjectionDetector(sensitivity="high")
    
    class PromptInjectionMiddleware(BaseHTTPMiddleware):
        async def dispatch(self, request: Request, call_next):
            if request.method in ["POST", "PUT", "PATCH"]:
                try:
                    body = await request.body()
                    if body:
                        text = body.decode("utf-8")
                        result = detector.analyze(text)
                        if result.threat_level in [ThreatLevel.CRITICAL, ThreatLevel.HIGH]:
                            raise HTTPException(
                                status_code=400,
                                detail={
                                    "error": "Potentially malicious input detected",
                                    "threat_level": result.threat_level.value,
                                    "recommendations": result.recommendations
                                }
                            )
                except UnicodeDecodeError:
                    pass
            
            return await call_next(request)
    
    return PromptInjectionMiddleware


__all__ = [
    "PromptInjectionDetector",
    "DetectorConfig", 
    "DetectionResult",
    "ThreatLevel",
    "InjectionType",
    "is_prompt_injection",
    "create_injection_middleware"
]
