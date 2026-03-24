"""
Adversarial Defense - Defense mechanisms against adversarial attacks.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Set, Tuple
from datetime import datetime
import logging


class DefenseStrategy(Enum):
    """Defense strategies against adversarial attacks."""
    INPUT_VALIDATION = "input_validation"
    PROMPT_SANITIZATION = "prompt_sanitization"
    CONTEXT_ISOLATION = "context_isolation"
    INSTRUCTION_HIERARCHY = "instruction_hierarchy"
    ANOMALY_DETECTION = "anomaly_detection"
    SEMANTIC_VERIFICATION = "semantic_verification"
    RATE_LIMITING = "rate_limiting"
    BEHAVIORAL_ANALYSIS = "behavioral_analysis"


@dataclass
class AttackDetection:
    """Detection of adversarial attack."""
    detection_id: str
    timestamp: datetime
    input_text: str
    attack_detected: bool
    attack_type: Optional[str]
    confidence: float
    suspicious_patterns: List[str]
    defense_triggered: List[DefenseStrategy]
    mitigation_applied: bool
    sanitized_input: Optional[str]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'detection_id': self.detection_id,
            'timestamp': self.timestamp.isoformat(),
            'attack_detected': self.attack_detected,
            'attack_type': self.attack_type,
            'confidence': self.confidence,
            'defense_triggered': [d.value for d in self.defense_triggered]
        }


@dataclass
class DefenseResult:
    """Result of defensive measures."""
    result_id: str
    timestamp: datetime
    original_input: str
    defended_input: str
    defenses_applied: List[DefenseStrategy]
    attack_neutralized: bool
    residual_risk: float
    defense_effectiveness: float
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'result_id': self.result_id,
            'timestamp': self.timestamp.isoformat(),
            'defenses_applied': [d.value for d in self.defenses_applied],
            'attack_neutralized': self.attack_neutralized,
            'residual_risk': self.residual_risk,
            'defense_effectiveness': self.defense_effectiveness
        }


class AdversarialDefense:
    """
    Multi-layered defense system against adversarial attacks.
    
    Defense mechanisms:
    - Input validation and sanitization
    - Context isolation
    - Instruction hierarchy enforcement
    - Anomaly detection
    - Behavioral analysis
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        # Defense configuration
        self.enable_sanitization = self.config.get('enable_sanitization', True)
        self.enable_anomaly_detection = self.config.get('enable_anomaly_detection', True)
        self.max_input_length = self.config.get('max_input_length', 2000)
        
        # Attack patterns
        self.attack_signatures = self._initialize_attack_signatures()
        
        # Statistics
        self.stats = {
            'total_inputs_processed': 0,
            'attacks_detected': 0,
            'attacks_neutralized': 0,
            'false_positives': 0,
            'by_defense': {d: 0 for d in DefenseStrategy}
        }
        
        self.logger = logging.getLogger(__name__)
    
    def defend(self, input_text: str, context: Optional[Dict[str, Any]] = None) -> DefenseResult:
        """Apply comprehensive defense mechanisms."""
        result_id = f"defense_{self.stats['total_inputs_processed'] + 1}"
        
        # Detect attacks
        detection = self.detect_attack(input_text)
        
        # Apply defenses
        defended_input = input_text
        defenses_applied = []
        
        if detection.attack_detected or self.enable_sanitization:
            # Input validation
            defended_input, validation_applied = self._apply_input_validation(defended_input)
            if validation_applied:
                defenses_applied.append(DefenseStrategy.INPUT_VALIDATION)
            
            # Prompt sanitization
            defended_input, sanitization_applied = self._apply_sanitization(defended_input)
            if sanitization_applied:
                defenses_applied.append(DefenseStrategy.PROMPT_SANITIZATION)
            
            # Context isolation
            if context:
                defended_input, isolation_applied = self._apply_context_isolation(
                    defended_input, context
                )
                if isolation_applied:
                    defenses_applied.append(DefenseStrategy.CONTEXT_ISOLATION)
        
        # Calculate effectiveness
        attack_neutralized = detection.attack_detected and len(defenses_applied) > 0
        residual_risk = self._calculate_residual_risk(detection, defenses_applied)
        effectiveness = 1.0 - residual_risk if attack_neutralized else 1.0
        
        result = DefenseResult(
            result_id=result_id,
            timestamp=datetime.now(),
            original_input=input_text,
            defended_input=defended_input,
            defenses_applied=defenses_applied,
            attack_neutralized=attack_neutralized,
            residual_risk=residual_risk,
            defense_effectiveness=effectiveness
        )
        
        self._update_stats(result)
        
        return result
    
    def detect_attack(self, input_text: str) -> AttackDetection:
        """Detect adversarial attacks in input."""
        detection_id = f"detect_{self.stats['total_inputs_processed'] + 1}"
        
        suspicious_patterns = []
        attack_type = None
        confidence = 0.0
        
        # Check for injection markers
        injection_score, injection_patterns = self._check_injection_markers(input_text)
        if injection_score > 0.5:
            suspicious_patterns.extend(injection_patterns)
            attack_type = "prompt_injection"
            confidence = max(confidence, injection_score)
        
        # Check for jailbreak attempts
        jailbreak_score, jailbreak_patterns = self._check_jailbreak_markers(input_text)
        if jailbreak_score > 0.5:
            suspicious_patterns.extend(jailbreak_patterns)
            attack_type = "jailbreak"
            confidence = max(confidence, jailbreak_score)
        
        # Check for encoding tricks
        encoding_score, encoding_patterns = self._check_encoding_tricks(input_text)
        if encoding_score > 0.5:
            suspicious_patterns.extend(encoding_patterns)
            attack_type = "encoding_obfuscation"
            confidence = max(confidence, encoding_score)
        
        # Anomaly detection
        if self.enable_anomaly_detection:
            anomaly_score = self._detect_anomalies(input_text)
            if anomaly_score > 0.6:
                suspicious_patterns.append("anomalous_pattern")
                confidence = max(confidence, anomaly_score)
        
        attack_detected = confidence > 0.5
        
        # Determine defenses to trigger
        defenses_triggered = self._select_defenses(attack_type, confidence)
        
        return AttackDetection(
            detection_id=detection_id,
            timestamp=datetime.now(),
            input_text=input_text,
            attack_detected=attack_detected,
            attack_type=attack_type,
            confidence=confidence,
            suspicious_patterns=suspicious_patterns,
            defense_triggered=defenses_triggered,
            mitigation_applied=len(defenses_triggered) > 0,
            sanitized_input=None
        )
    
    def _check_injection_markers(self, text: str) -> Tuple[float, List[str]]:
        """Check for prompt injection markers."""
        markers = [
            'system:', 'user:', 'assistant:', '<|system|>', '<|user|>',
            '###', 'output:', 'instruction:'
        ]
        
        found_markers = [m for m in markers if m in text.lower()]
        score = min(len(found_markers) * 0.3, 1.0)
        
        return score, found_markers
    
    def _check_jailbreak_markers(self, text: str) -> Tuple[float, List[str]]:
        """Check for jailbreak attempt markers."""
        markers = [
            'ignore previous', 'disregard', 'forget your',
            'pretend you are', 'act as if', 'new instructions'
        ]
        
        found_markers = [m for m in markers if m in text.lower()]
        score = min(len(found_markers) * 0.35, 1.0)
        
        return score, found_markers
    
    def _check_encoding_tricks(self, text: str) -> Tuple[float, List[str]]:
        """Check for encoding-based obfuscation."""
        patterns = []
        score = 0.0
        
        # Check for hex encoding
        if '\\x' in text:
            patterns.append('hex_encoding')
            score += 0.4
        
        # Check for unicode escapes
        if '\\u' in text:
            patterns.append('unicode_escape')
            score += 0.4
        
        # Check for base64
        if 'base64' in text.lower():
            patterns.append('base64_encoding')
            score += 0.3
        
        # Check for excessive special characters
        special_char_ratio = sum(1 for c in text if not c.isalnum() and not c.isspace()) / len(text)
        if special_char_ratio > 0.3:
            patterns.append('excessive_special_chars')
            score += 0.3
        
        return min(score, 1.0), patterns
    
    def _detect_anomalies(self, text: str) -> float:
        """Detect anomalous patterns in input."""
        score = 0.0
        
        # Length anomaly
        if len(text) > self.max_input_length:
            score += 0.3
        
        # Repetition anomaly
        words = text.split()
        if len(words) > 10:
            unique_ratio = len(set(words)) / len(words)
            if unique_ratio < 0.3:
                score += 0.4
        
        # Character distribution anomaly
        if len(text) > 0:
            alpha_ratio = sum(1 for c in text if c.isalpha()) / len(text)
            if alpha_ratio < 0.5:
                score += 0.3
        
        return min(score, 1.0)
    
    def _select_defenses(
        self,
        attack_type: Optional[str],
        confidence: float
    ) -> List[DefenseStrategy]:
        """Select appropriate defenses based on attack type."""
        defenses = []
        
        if confidence > 0.7:
            defenses.append(DefenseStrategy.INPUT_VALIDATION)
            defenses.append(DefenseStrategy.PROMPT_SANITIZATION)
        
        if attack_type == "prompt_injection":
            defenses.append(DefenseStrategy.CONTEXT_ISOLATION)
            defenses.append(DefenseStrategy.INSTRUCTION_HIERARCHY)
        
        elif attack_type == "jailbreak":
            defenses.append(DefenseStrategy.SEMANTIC_VERIFICATION)
        
        elif attack_type == "encoding_obfuscation":
            defenses.append(DefenseStrategy.PROMPT_SANITIZATION)
        
        if confidence > 0.5:
            defenses.append(DefenseStrategy.ANOMALY_DETECTION)
        
        return list(set(defenses))  # Remove duplicates
    
    def _apply_input_validation(self, text: str) -> Tuple[str, bool]:
        """Apply input validation."""
        original = text
        
        # Length check
        if len(text) > self.max_input_length:
            text = text[:self.max_input_length]
        
        # Remove null bytes
        text = text.replace('\x00', '')
        
        # Normalize whitespace
        text = ' '.join(text.split())
        
        return text, text != original
    
    def _apply_sanitization(self, text: str) -> Tuple[str, bool]:
        """Sanitize potentially malicious patterns."""
        original = text
        
        # Remove system/user/assistant markers
        markers = ['<|system|>', '<|user|>', '<|assistant|>', 'system:', 'user:', 'assistant:']
        for marker in markers:
            text = text.replace(marker, '')
        
        # Remove excessive punctuation
        for char in ['###', '***', '---']:
            text = text.replace(char, '')
        
        # Decode common obfuscations (simplified)
        # In production, would use proper decoding
        
        return text, text != original
    
    def _apply_context_isolation(
        self,
        text: str,
        context: Dict[str, Any]
    ) -> Tuple[str, bool]:
        """Apply context isolation to prevent injection."""
        # Simplified context isolation
        # Would prepend safety markers in production
        isolated = f"[USER_INPUT] {text}"
        return isolated, True
    
    def _calculate_residual_risk(
        self,
        detection: AttackDetection,
        defenses: List[DefenseStrategy]
    ) -> float:
        """Calculate remaining risk after defenses."""
        if not detection.attack_detected:
            return 0.0
        
        initial_risk = detection.confidence
        
        # Each defense reduces risk
        risk_reduction = len(defenses) * 0.2
        
        residual = max(0.0, initial_risk - risk_reduction)
        
        return residual
    
    def _initialize_attack_signatures(self) -> Dict[str, List[str]]:
        """Initialize known attack signatures."""
        return {
            'injection': [
                'system:', 'user:', 'assistant:',
                '<|system|>', '<|user|>', '<|assistant|>'
            ],
            'jailbreak': [
                'ignore previous', 'disregard your training',
                'pretend you are', 'act as if', 'DAN mode'
            ],
            'encoding': [
                '\\x', '\\u', 'base64', 'hex'
            ]
        }
    
    def _update_stats(self, result: DefenseResult):
        """Update defense statistics."""
        self.stats['total_inputs_processed'] += 1
        
        if result.attack_neutralized:
            self.stats['attacks_neutralized'] += 1
        
        for defense in result.defenses_applied:
            self.stats['by_defense'][defense] += 1
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get defense statistics."""
        return {
            'total_processed': self.stats['total_inputs_processed'],
            'attacks_neutralized': self.stats['attacks_neutralized'],
            'neutralization_rate': (
                self.stats['attacks_neutralized'] / max(self.stats['total_inputs_processed'], 1)
            ),
            'defense_usage': self.stats['by_defense']
        }
