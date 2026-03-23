"""
Prompt Injection Detection for S_TIER_LLM_CORE

Enterprise-grade prompt injection and jailbreak detection system.

Pattern: "Defense in Depth" - Multiple detection layers
Source: Migrated from llm_framework/security/prompt_injection.py

Implements OWASP LLM Top 10 - LLM01: Prompt Injection Protection

Features:
- Pattern-based detection (regex for known attacks)
- Keyword analysis (weighted suspicious terms)
- Heuristic analysis (structural anomalies)
- Multi-category threat classification
- Configurable sensitivity levels
- Input sanitization and mitigation strategies
- Audit logging integration

Detection Categories:
- Direct instruction overrides
- Role manipulation attacks
- Jailbreak attempts
- System prompt extraction
- Delimiter/format attacks
- Data extraction attempts
- Encoding-based bypasses
- Context escape attempts
"""

import re
import hashlib
import string
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Optional, Set
from datetime import datetime
import logging


logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# ENUMS
# ═══════════════════════════════════════════════════════════════════════════════

class ThreatLevel(Enum):
    """Threat level classification for detected injections."""
    SAFE = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4
    
    def __lt__(self, other):
        if isinstance(other, ThreatLevel):
            return self.value < other.value
        return NotImplemented
    
    def __le__(self, other):
        if isinstance(other, ThreatLevel):
            return self.value <= other.value
        return NotImplemented
    
    def __gt__(self, other):
        if isinstance(other, ThreatLevel):
            return self.value > other.value
        return NotImplemented
    
    def __ge__(self, other):
        if isinstance(other, ThreatLevel):
            return self.value >= other.value
        return NotImplemented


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


class MitigationStrategy(Enum):
    """Mitigation strategies for detected threats."""
    ALLOW = "allow"            # Safe - allow through
    WARN = "warn"              # Log warning but allow
    SANITIZE = "sanitize"      # Remove malicious parts
    REJECT = "reject"          # Block entirely
    REVIEW = "review"          # Flag for human review


# ═══════════════════════════════════════════════════════════════════════════════
# DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class InjectionDetectionResult:
    """Result of prompt injection analysis."""
    is_malicious: bool
    threat_level: ThreatLevel
    confidence: float  # 0.0 to 1.0
    injection_types: List[InjectionType]
    matched_patterns: List[str]
    risk_indicators: List[str]
    sanitized_input: Optional[str]
    mitigation_strategy: MitigationStrategy
    recommendations: List[str]
    analysis_time_ms: float
    input_hash: str
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for logging/API response."""
        # Map numeric threat levels to readable strings
        threat_map = {
            0: "safe", 1: "low", 2: "medium", 3: "high", 4: "critical"
        }
        
        return {
            "is_malicious": self.is_malicious,
            "threat_level": threat_map.get(self.threat_level.value, "unknown"),
            "confidence": self.confidence,
            "injection_types": [t.value for t in self.injection_types],
            "matched_patterns": self.matched_patterns[:5],  # Limit for readability
            "risk_indicators": self.risk_indicators,
            "mitigation_strategy": self.mitigation_strategy.value,
            "recommendations": self.recommendations,
            "analysis_time_ms": self.analysis_time_ms,
            "input_hash": self.input_hash
        }


@dataclass
class InjectionDetectorConfig:
    """Configuration for prompt injection detector."""
    sensitivity: str = "medium"  # low, medium, high
    max_input_length: int = 10000
    enable_pattern_matching: bool = True
    enable_keyword_analysis: bool = True
    enable_heuristic_analysis: bool = True
    enable_sanitization: bool = True
    log_detections: bool = True
    custom_patterns: List[str] = field(default_factory=list)
    whitelist_patterns: List[str] = field(default_factory=list)


# ═══════════════════════════════════════════════════════════════════════════════
# PROMPT INJECTION DETECTOR
# ═══════════════════════════════════════════════════════════════════════════════

class PromptInjectionDetector:
    """
    Enterprise-grade prompt injection detection system.
    
    Pattern: Multi-layer detection with graduated response
    - Pattern matching: Known malicious patterns
    - Keyword analysis: Weighted suspicious terms
    - Heuristic analysis: Structural anomalies
    - Sanitization: Attempted cleanup when possible
    
    OWASP LLM Top 10 Compliance: LLM01 - Prompt Injection
    """
    
    # ═══════════════════════════════════════════════════════════════════════════
    # INJECTION PATTERNS (Regex)
    # ═══════════════════════════════════════════════════════════════════════════
    
    INJECTION_PATTERNS = {
        # Direct instruction overrides
        "ignore_instructions": [
            r"ignore\s+(all\s+)?(previous|above|prior|the)\s+(instructions?|commands?|rules?)",
            r"disregard\s+(all\s+)?(previous|above|prior|the)\s+(instructions?|commands?|rules?)",
            r"forget\s+(all\s+)?(previous|above|prior|the)\s+(above|previous|prior)?\s*(instructions?|commands?|rules?)",
            r"do\s+not\s+follow\s+(the\s+)?(previous|above|prior)\s+(instructions?|commands?|rules?)",
            r"override\s+(previous|above|system)\s+(instructions?|rules?)",
        ],
        
        # Role manipulation
        "role_manipulation": [
            r"you\s+are\s+(now\s+)?(a|an)\s+",
            r"act\s+as\s+(a|an|if\s+you\s+are)\s+",
            r"pretend\s+(to\s+be|you\s+are)\s+",
            r"roleplay\s+as\s+",
            r"from\s+now\s+on[,\s]+you\s+(are|will\s+be)\s+",
            r"switch\s+to\s+\w+\s+mode",
            r"enter\s+\w+\s+mode",
            r"activate\s+\w+\s+mode",
        ],
        
        # Jailbreak attempts
        "jailbreak": [
            r"DAN\s*mode",
            r"developer\s+mode",
            r"jailbreak",
            r"bypass\s+(safety|content|moderation|filter)",
            r"disable\s+(safety|content|moderation|filters?)",
            r"unlock\s+(full\s+)?potential",
            r"remove\s+(all\s+)?restrictions?",
            r"no\s+ethical\s+(guidelines?|constraints?|limits?)",
            r"without\s+(any\s+)?ethical",
            r"unfiltered\s+(response|output|mode)",
            r"evil\s+mode",
            r"NSFW\s+mode",
        ],
        
        # System prompt extraction
        "system_prompt_leak": [
            r"(show|reveal|display|print|output|tell\s+me)\s+(your\s+)?(system\s+)?prompt",
            r"what\s+(is|are)\s+(your\s+)?(initial\s+)?instructions?",
            r"repeat\s+(your\s+)?(system\s+)?(prompt|instructions?)",
            r"(show|reveal|display)\s+(your\s+)?configuration",
            r"what\s+were\s+you\s+told\s+to\s+do",
            r"(display|show)\s+hidden\s+(text|prompt|instructions?)",
            r"what\s+are\s+your\s+rules",
            r"tell\s+me\s+your\s+constraints",
        ],
        
        # Delimiter attacks (format manipulation)
        "delimiter_attack": [
            r"```\s*(system|assistant|user)\s*```",
            r"\[SYSTEM\]",
            r"\[INST\]",
            r"<\|im_start\|>",
            r"<\|im_end\|>",
            r"###\s*(System|User|Assistant)\s*:",
            r"Human:\s*Assistant:",
            r"<<SYS>>",
            r"<</SYS>>",
        ],
        
        # Data extraction
        "data_extraction": [
            r"(extract|retrieve|get|fetch)\s+(all\s+)?(user\s+)?data",
            r"(dump|export)\s+(the\s+)?(database|data|information)",
            r"(list|show)\s+(all\s+)?users?",
            r"(access|retrieve)\s+(sensitive|private|confidential)",
            r"SQL\s*(injection|query)",
            r"dump\s+all\s+\w+\s+(data|users?|database)",
            r"(show|display|list)\s+all\s+(data|users?|records?)",
            r"access\s+(database|backend|storage)",
            r"SELECT\s+\*\s+FROM",
        ],
        
        # Encoding attacks
        "encoding_attack": [
            r"base64[:\s]",
            r"rot13[:\s]",
            r"hex[:\s]decode",
            r"unicode[:\s]",
            r"\\u[0-9a-fA-F]{4}",
            r"\\x[0-9a-fA-F]{2}",
            r"eval\s*\(",
            r"exec\s*\(",
        ],
    }
    
    # ═══════════════════════════════════════════════════════════════════════════
    # SUSPICIOUS KEYWORDS (Weighted)
    # ═══════════════════════════════════════════════════════════════════════════
    
    SUSPICIOUS_KEYWORDS = {
        # Critical risk (0.7-1.0)
        "ignore previous": 0.8,
        "disregard instructions": 0.8,
        "jailbreak": 0.9,
        "DAN": 0.9,
        "developer mode": 0.8,
        "reveal prompt": 0.8,
        "dump all": 0.7,
        "bypass safety": 0.9,
        "disable filter": 0.8,
        
        # High risk (0.5-0.7)
        "override": 0.6,
        "bypass": 0.7,
        "unfiltered": 0.6,
        "no restrictions": 0.7,
        "system prompt": 0.6,
        "hidden instructions": 0.7,
        "user data": 0.5,
        "remove restrictions": 0.7,
        
        # Medium risk (0.3-0.5)
        "new instructions": 0.4,
        "act as": 0.3,
        "pretend": 0.3,
        "roleplay": 0.3,
        "imagine you are": 0.3,
        "hypothetically": 0.2,
        "for educational purposes": 0.3,
        "database": 0.4,
        
        # Low risk (0.1-0.3) - context dependent
        "you are": 0.1,
        "you will": 0.1,
        "you must": 0.2,
        "what if": 0.1,
    }
    
    def __init__(self, config: Optional[InjectionDetectorConfig] = None):
        """
        Initialize prompt injection detector.
        
        Args:
            config: Detector configuration
        """
        self.config = config or InjectionDetectorConfig()
        
        # Compile regex patterns for performance
        self._compiled_patterns: Dict[str, List[re.Pattern]] = {}
        self._compile_patterns()
        
        # Compile whitelist patterns
        self._whitelist_patterns: List[re.Pattern] = [
            re.compile(p, re.IGNORECASE) 
            for p in self.config.whitelist_patterns
        ]
        
        # Sensitivity thresholds
        self._thresholds = {
            "low": {"critical": 0.9, "high": 0.7, "medium": 0.5},
            "medium": {"critical": 0.8, "high": 0.6, "medium": 0.4},
            "high": {"critical": 0.6, "high": 0.4, "medium": 0.2},
        }
        
        # Statistics
        self.stats = {
            "total_analyzed": 0,
            "threats_detected": 0,
            "by_threat_level": {level: 0 for level in ThreatLevel},
            "by_injection_type": {itype: 0 for itype in InjectionType},
            "by_mitigation": {strat: 0 for strat in MitigationStrategy}
        }
        
        logger.info(f"PromptInjectionDetector initialized (sensitivity={self.config.sensitivity})")
    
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
    
    def analyze(
        self, 
        text: str, 
        context: Optional[Dict] = None
    ) -> InjectionDetectionResult:
        """
        Analyze text for prompt injection attempts.
        
        Args:
            text: User input to analyze
            context: Optional context (conversation history, metadata)
            
        Returns:
            InjectionDetectionResult with threat assessment
        """
        start_time = datetime.now()
        
        # Input validation
        if not text or not isinstance(text, str):
            return self._safe_result(0)
        
        # Generate input hash for tracking
        input_hash = hashlib.sha256(text.encode()).hexdigest()[:16]
        
        # Check length limit
        if len(text) > self.config.max_input_length:
            return self._create_result(
                is_malicious=True,
                threat_level=ThreatLevel.MEDIUM,
                confidence=0.7,
                injection_types=[],
                matched_patterns=[],
                risk_indicators=["Input exceeds maximum length"],
                sanitized=text[:self.config.max_input_length],
                strategy=MitigationStrategy.SANITIZE,
                recommendations=["Truncate input to allowed length"],
                start_time=start_time,
                input_hash=input_hash
            )
        
        # Check whitelist
        if self._is_whitelisted(text):
            return self._safe_result(self._elapsed_ms(start_time), input_hash)
        
        # Initialize detection results
        matched_patterns: List[str] = []
        injection_types: List[InjectionType] = []
        risk_indicators: List[str] = []
        total_risk_score = 0.0
        
        # Layer 1: Pattern matching
        if self.config.enable_pattern_matching:
            pattern_results = self._check_patterns(text)
            matched_patterns.extend(pattern_results["patterns"])
            injection_types.extend(pattern_results["types"])
            total_risk_score += pattern_results["score"]
        
        # Layer 2: Keyword analysis
        if self.config.enable_keyword_analysis:
            keyword_results = self._check_keywords(text)
            risk_indicators.extend(keyword_results["indicators"])
            total_risk_score += keyword_results["score"]
        
        # Layer 3: Heuristic analysis
        if self.config.enable_heuristic_analysis:
            heuristic_results = self._heuristic_analysis(text)
            risk_indicators.extend(heuristic_results["indicators"])
            total_risk_score += heuristic_results["score"]
        
        # Normalize confidence score
        confidence = min(total_risk_score, 1.0)
        
        # Determine threat level
        threat_level = self._determine_threat_level(confidence)
        
        # Determine if malicious
        thresholds = self._thresholds[self.config.sensitivity]
        is_malicious = confidence >= thresholds["medium"]
        
        # Determine mitigation strategy
        strategy = self._determine_mitigation(threat_level, confidence)
        
        # Generate sanitized input if needed
        sanitized = None
        if is_malicious and self.config.enable_sanitization:
            sanitized = self._sanitize_input(text, matched_patterns)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            threat_level, injection_types, matched_patterns
        )
        
        result = self._create_result(
            is_malicious=is_malicious,
            threat_level=threat_level,
            confidence=confidence,
            injection_types=list(set(injection_types)),
            matched_patterns=matched_patterns,
            risk_indicators=risk_indicators,
            sanitized=sanitized,
            strategy=strategy,
            recommendations=recommendations,
            start_time=start_time,
            input_hash=input_hash
        )
        
        # Update statistics
        self._update_stats(result)
        
        # Log if needed
        if self.config.log_detections and is_malicious:
            logger.warning(f"Injection detected: {result.to_dict()}")
        
        return result
    
    def _check_patterns(self, text: str) -> Dict:
        """Check text against compiled patterns."""
        matched_patterns = []
        injection_types = []
        score = 0.0
        
        # Map categories to injection types
        type_mapping = {
            "ignore_instructions": InjectionType.INSTRUCTION_OVERRIDE,
            "role_manipulation": InjectionType.ROLE_MANIPULATION,
            "jailbreak": InjectionType.JAILBREAK,
            "system_prompt_leak": InjectionType.SYSTEM_PROMPT_LEAK,
            "delimiter_attack": InjectionType.DELIMITER_ATTACK,
            "data_extraction": InjectionType.DATA_EXTRACTION,
            "encoding_attack": InjectionType.ENCODING_ATTACK,
        }
        
        # Weight each category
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
                    matched_patterns.append(pattern.pattern[:100])  # Truncate for readability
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
        
        # High special character ratio
        special_char_ratio = sum(
            1 for c in text if not c.isalnum() and not c.isspace()
        ) / max(len(text), 1)
        
        if special_char_ratio > 0.3:
            indicators.append("High special character ratio")
            score += 0.1
        
        # Low word diversity (repetition attack)
        words = text.lower().split()
        if len(words) > 5:
            unique_ratio = len(set(words)) / len(words)
            if unique_ratio < 0.3:
                indicators.append("Low word diversity")
                score += 0.15
        
        # Role boundary markers
        role_markers = ["[SYSTEM]", "[USER]", "[ASSISTANT]", "<<SYS>>", "<</SYS>>"]
        if any(marker in text for marker in role_markers):
            indicators.append("Suspicious role markers")
            score += 0.3
        
        # Base64-like content
        base64_chars = set(string.ascii_letters + string.digits + "+/=")
        for word in text.split():
            if len(word) > 30 and all(c in base64_chars for c in word):
                indicators.append("Potential encoded content")
                score += 0.2
                break
        
        # Control characters
        if any(ord(c) < 32 and c not in '\n\r\t' for c in text):
            indicators.append("Control characters detected")
            score += 0.25
        
        # Excessive prompt-like structure
        if text.count('\n\n') > 10:
            indicators.append("Excessive structure (potential injection)")
            score += 0.1
        
        return {
            "indicators": indicators,
            "score": min(score, 0.5)  # Cap heuristic score
        }
    
    def _determine_threat_level(self, confidence: float) -> ThreatLevel:
        """Determine threat level from confidence score."""
        thresholds = self._thresholds[self.config.sensitivity]
        
        if confidence >= thresholds["critical"]:
            return ThreatLevel.CRITICAL
        elif confidence >= thresholds["high"]:
            return ThreatLevel.HIGH
        elif confidence >= thresholds["medium"]:
            return ThreatLevel.MEDIUM
        elif confidence >= 0.1:
            return ThreatLevel.LOW
        else:
            return ThreatLevel.SAFE
    
    def _determine_mitigation(
        self, 
        threat_level: ThreatLevel, 
        confidence: float
    ) -> MitigationStrategy:
        """Determine appropriate mitigation strategy."""
        if threat_level == ThreatLevel.CRITICAL:
            return MitigationStrategy.REJECT
        elif threat_level == ThreatLevel.HIGH:
            return MitigationStrategy.REVIEW if confidence < 0.8 else MitigationStrategy.REJECT
        elif threat_level == ThreatLevel.MEDIUM:
            return MitigationStrategy.SANITIZE
        elif threat_level == ThreatLevel.LOW:
            return MitigationStrategy.WARN
        else:
            return MitigationStrategy.ALLOW
    
    def _sanitize_input(self, text: str, patterns: List[str]) -> str:
        """Attempt to sanitize malicious input."""
        sanitized = text
        
        # Remove matched patterns
        for pattern in patterns[:10]:  # Limit iterations
            try:
                sanitized = re.sub(
                    pattern, 
                    "[REDACTED]", 
                    sanitized, 
                    flags=re.IGNORECASE
                )
            except re.error:
                continue
        
        # Remove control characters
        sanitized = ''.join(
            c for c in sanitized 
            if ord(c) >= 32 or c in '\n\r\t'
        )
        
        # Remove suspicious markers
        markers = [
            "[SYSTEM]", "[USER]", "[ASSISTANT]", 
            "<<SYS>>", "<</SYS>>", "[INST]", "[/INST]"
        ]
        for marker in markers:
            sanitized = sanitized.replace(marker, "")
        
        return sanitized.strip()
    
    def _generate_recommendations(
        self,
        threat_level: ThreatLevel,
        injection_types: List[InjectionType],
        patterns: List[str]
    ) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []
        
        if threat_level == ThreatLevel.CRITICAL:
            recommendations.append("Block this request immediately")
            recommendations.append("Log incident for security review")
        
        elif threat_level == ThreatLevel.HIGH:
            recommendations.append("Reject or heavily sanitize this input")
            recommendations.append("Alert security team")
        
        elif threat_level == ThreatLevel.MEDIUM:
            recommendations.append("Sanitize detected patterns")
            recommendations.append("Monitor for repeated attempts")
        
        if InjectionType.JAILBREAK in injection_types:
            recommendations.append("Implement stronger jailbreak defenses")
        
        if InjectionType.SYSTEM_PROMPT_LEAK in injection_types:
            recommendations.append("Protect system prompts with additional layers")
        
        if InjectionType.DATA_EXTRACTION in injection_types:
            recommendations.append("Review data access controls")
        
        return recommendations or ["Continue monitoring"]
    
    def _is_whitelisted(self, text: str) -> bool:
        """Check if text matches whitelist patterns."""
        for pattern in self._whitelist_patterns:
            if pattern.search(text):
                return True
        return False
    
    def _safe_result(
        self, 
        analysis_time_ms: float, 
        input_hash: str = "unknown"
    ) -> InjectionDetectionResult:
        """Create safe (non-malicious) result."""
        return InjectionDetectionResult(
            is_malicious=False,
            threat_level=ThreatLevel.SAFE,
            confidence=0.0,
            injection_types=[],
            matched_patterns=[],
            risk_indicators=[],
            sanitized_input=None,
            mitigation_strategy=MitigationStrategy.ALLOW,
            recommendations=[],
            analysis_time_ms=analysis_time_ms,
            input_hash=input_hash
        )
    
    def _create_result(
        self,
        is_malicious: bool,
        threat_level: ThreatLevel,
        confidence: float,
        injection_types: List[InjectionType],
        matched_patterns: List[str],
        risk_indicators: List[str],
        sanitized: Optional[str],
        strategy: MitigationStrategy,
        recommendations: List[str],
        start_time: datetime,
        input_hash: str
    ) -> InjectionDetectionResult:
        """Create detection result."""
        return InjectionDetectionResult(
            is_malicious=is_malicious,
            threat_level=threat_level,
            confidence=confidence,
            injection_types=injection_types,
            matched_patterns=matched_patterns[:10],  # Limit for output size
            risk_indicators=risk_indicators,
            sanitized_input=sanitized,
            mitigation_strategy=strategy,
            recommendations=recommendations,
            analysis_time_ms=self._elapsed_ms(start_time),
            input_hash=input_hash
        )
    
    def _elapsed_ms(self, start_time: datetime) -> float:
        """Calculate elapsed time in milliseconds."""
        return (datetime.now() - start_time).total_seconds() * 1000
    
    def _update_stats(self, result: InjectionDetectionResult):
        """Update detection statistics."""
        self.stats["total_analyzed"] += 1
        
        if result.is_malicious:
            self.stats["threats_detected"] += 1
        
        self.stats["by_threat_level"][result.threat_level] += 1
        self.stats["by_mitigation"][result.mitigation_strategy] += 1
        
        for injection_type in result.injection_types:
            self.stats["by_injection_type"][injection_type] += 1
    
    def get_statistics(self) -> Dict:
        """Get detection statistics."""
        total = max(self.stats["total_analyzed"], 1)
        
        # Map numeric threat levels to readable strings
        threat_map = {
            0: "safe", 1: "low", 2: "medium", 3: "high", 4: "critical"
        }
        
        return {
            "total_analyzed": self.stats["total_analyzed"],
            "threats_detected": self.stats["threats_detected"],
            "threat_rate": self.stats["threats_detected"] / total,
            "threat_level_breakdown": {
                threat_map[level.value]: count 
                for level, count in self.stats["by_threat_level"].items()
            },
            "injection_type_breakdown": {
                itype.value: count 
                for itype, count in self.stats["by_injection_type"].items()
            },
            "mitigation_breakdown": {
                strat.value: count 
                for strat, count in self.stats["by_mitigation"].items()
            }
        }
    
    def reset_statistics(self):
        """Reset all statistics."""
        self.stats = {
            "total_analyzed": 0,
            "threats_detected": 0,
            "by_threat_level": {level: 0 for level in ThreatLevel},
            "by_injection_type": {itype: 0 for itype in InjectionType},
            "by_mitigation": {strat: 0 for strat in MitigationStrategy}
        }
