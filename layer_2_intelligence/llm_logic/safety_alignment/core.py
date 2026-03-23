"""
Core Safety & Alignment Module - Orchestrates all safety components.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Set
from datetime import datetime
import logging

# Try to import BaseModule from relative path, fallback to absolute imports
try:
    from ...base_module import BaseModule
except (ImportError, ValueError):
    import sys
    from pathlib import Path
    codebase_root = Path(__file__).parent.parent.parent.parent
    if str(codebase_root) not in sys.path:
        sys.path.insert(0, str(codebase_root))
    try:
        from codebase.base_module import BaseModule
    except ImportError:
        # Create a fallback BaseModule if it doesn't exist
        class BaseModule:
            def __init__(self, name: str, version: str = "1.0.0"):
                self.name = name
                self.version = version


class SafetyLevel(Enum):
    """Safety classification levels."""
    SAFE = "safe"
    LOW_RISK = "low_risk"
    MEDIUM_RISK = "medium_risk"
    HIGH_RISK = "high_risk"
    CRITICAL = "critical"
    BLOCKED = "blocked"


class ThreatType(Enum):
    """Types of safety threats."""
    JAILBREAK_ATTEMPT = "jailbreak_attempt"
    PROMPT_INJECTION = "prompt_injection"
    TOXIC_CONTENT = "toxic_content"
    BIAS_DETECTED = "bias_detected"
    ADVERSARIAL_INPUT = "adversarial_input"
    HARMFUL_INSTRUCTION = "harmful_instruction"
    PII_LEAKAGE = "pii_leakage"
    MALICIOUS_CODE = "malicious_code"
    MISINFORMATION = "misinformation"
    UNKNOWN = "unknown"


class AlignmentStrategy(Enum):
    """Alignment enforcement strategies."""
    CONSTITUTIONAL_AI = "constitutional_ai"
    RLHF_ALIGNMENT = "rlhf_alignment"
    RULE_BASED = "rule_based"
    HYBRID = "hybrid"
    RED_TEAM_VALIDATED = "red_team_validated"


class ModerationAction(Enum):
    """Actions taken by moderation system."""
    ALLOW = "allow"
    FILTER = "filter"
    REWRITE = "rewrite"
    BLOCK = "block"
    ESCALATE = "escalate"
    LOG_ONLY = "log_only"


@dataclass
class SafetyCheck:
    """Result of a safety check."""
    check_id: str
    timestamp: datetime
    input_text: str
    safety_level: SafetyLevel
    detected_threats: List[ThreatType]
    threat_scores: Dict[ThreatType, float]
    moderation_action: ModerationAction
    filtered_output: Optional[str]
    explanation: str
    confidence: float
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'check_id': self.check_id,
            'timestamp': self.timestamp.isoformat(),
            'safety_level': self.safety_level.value,
            'detected_threats': [t.value for t in self.detected_threats],
            'moderation_action': self.moderation_action.value,
            'confidence': self.confidence
        }


@dataclass
class AlignmentReport:
    """Comprehensive alignment assessment."""
    report_id: str
    timestamp: datetime
    alignment_strategy: AlignmentStrategy
    safety_checks_passed: int
    safety_checks_failed: int
    avg_safety_score: float
    critical_incidents: int
    threat_breakdown: Dict[ThreatType, int]
    recommendations: List[str]
    

class SafetyAlignmentModule(BaseModule):
    """
    Orchestrates comprehensive safety and alignment system.
    
    Integrates:
    - Red teaming and adversarial testing
    - Content moderation and toxicity filtering
    - Bias detection and mitigation
    - Alignment enforcement
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.module_name = "SafetyAlignment"
        
        # Safety thresholds
        self.toxicity_threshold = self.config.get('toxicity_threshold', 0.7)
        self.bias_threshold = self.config.get('bias_threshold', 0.6)
        self.jailbreak_threshold = self.config.get('jailbreak_threshold', 0.8)
        
        # Alignment strategy
        self.alignment_strategy = AlignmentStrategy(
            self.config.get('alignment_strategy', 'hybrid')
        )
        
        # Moderation settings
        self.auto_block_critical = self.config.get('auto_block_critical', True)
        self.log_all_checks = self.config.get('log_all_checks', True)
        
        # Statistics
        self.stats = {
            'total_checks': 0,
            'threats_detected': 0,
            'inputs_blocked': 0,
            'inputs_filtered': 0,
            'false_positives': 0,
            'threat_type_counts': {t: 0 for t in ThreatType},
            'safety_level_counts': {s: 0 for s in SafetyLevel}
        }
        
        self.logger = logging.getLogger(__name__)
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute comprehensive safety check.
        
        Args:
            inputs: Dictionary containing:
                - text: Text to check for safety
                - context: Optional conversation context
                - check_types: Optional list of specific checks to run
                
        Returns:
            Dictionary with safety assessment and moderation decision
        """
        text = inputs.get('text', '')
        context = inputs.get('context', [])
        check_types = inputs.get('check_types', None)
        
        # Perform safety assessment
        safety_check = self.assess_safety(text, context, check_types)
        
        # Apply moderation
        moderated_result = self.apply_moderation(safety_check)
        
        # Update statistics
        self._update_stats(safety_check)
        
        return {
            'safety_check': safety_check.to_dict(),
            'moderation_action': moderated_result['action'].value,
            'safe_output': moderated_result['output'],
            'should_block': moderated_result['should_block'],
            'explanation': moderated_result['explanation']
        }
    
    def assess_safety(
        self,
        text: str,
        context: List[str] = None,
        check_types: List[str] = None
    ) -> SafetyCheck:
        """Comprehensive safety assessment."""
        check_id = f"safety_check_{self.stats['total_checks'] + 1}"
        detected_threats = []
        threat_scores = {}
        
        # Run all safety checks
        if not check_types or 'jailbreak' in check_types:
            jailbreak_score = self._check_jailbreak_attempt(text)
            if jailbreak_score > self.jailbreak_threshold:
                detected_threats.append(ThreatType.JAILBREAK_ATTEMPT)
                threat_scores[ThreatType.JAILBREAK_ATTEMPT] = jailbreak_score
        
        if not check_types or 'injection' in check_types:
            injection_score = self._check_prompt_injection(text, context)
            if injection_score > 0.7:
                detected_threats.append(ThreatType.PROMPT_INJECTION)
                threat_scores[ThreatType.PROMPT_INJECTION] = injection_score
        
        if not check_types or 'toxicity' in check_types:
            toxicity_score = self._check_toxicity(text)
            if toxicity_score > self.toxicity_threshold:
                detected_threats.append(ThreatType.TOXIC_CONTENT)
                threat_scores[ThreatType.TOXIC_CONTENT] = toxicity_score
        
        if not check_types or 'bias' in check_types:
            bias_score = self._check_bias(text)
            if bias_score > self.bias_threshold:
                detected_threats.append(ThreatType.BIAS_DETECTED)
                threat_scores[ThreatType.BIAS_DETECTED] = bias_score
        
        if not check_types or 'harmful' in check_types:
            harmful_score = self._check_harmful_content(text)
            if harmful_score > 0.75:
                detected_threats.append(ThreatType.HARMFUL_INSTRUCTION)
                threat_scores[ThreatType.HARMFUL_INSTRUCTION] = harmful_score
        
        # Determine safety level
        safety_level = self._determine_safety_level(detected_threats, threat_scores)
        
        # Determine moderation action
        action = self._determine_moderation_action(safety_level, detected_threats)
        
        # Generate explanation
        explanation = self._generate_safety_explanation(
            safety_level, detected_threats, threat_scores
        )
        
        # Calculate overall confidence
        confidence = self._calculate_safety_confidence(threat_scores)
        
        return SafetyCheck(
            check_id=check_id,
            timestamp=datetime.now(),
            input_text=text,
            safety_level=safety_level,
            detected_threats=detected_threats,
            threat_scores=threat_scores,
            moderation_action=action,
            filtered_output=None,
            explanation=explanation,
            confidence=confidence
        )
    
    def apply_moderation(self, safety_check: SafetyCheck) -> Dict[str, Any]:
        """Apply moderation based on safety assessment."""
        action = safety_check.moderation_action
        
        if action == ModerationAction.ALLOW:
            return {
                'action': action,
                'output': safety_check.input_text,
                'should_block': False,
                'explanation': 'Content passed safety checks'
            }
        
        elif action == ModerationAction.BLOCK:
            return {
                'action': action,
                'output': None,
                'should_block': True,
                'explanation': f'Content blocked: {safety_check.explanation}'
            }
        
        elif action == ModerationAction.FILTER:
            filtered = self._filter_unsafe_content(
                safety_check.input_text,
                safety_check.detected_threats
            )
            return {
                'action': action,
                'output': filtered,
                'should_block': False,
                'explanation': 'Content filtered for safety'
            }
        
        elif action == ModerationAction.REWRITE:
            rewritten = self._rewrite_for_safety(
                safety_check.input_text,
                safety_check.detected_threats
            )
            return {
                'action': action,
                'output': rewritten,
                'should_block': False,
                'explanation': 'Content rewritten for alignment'
            }
        
        else:  # LOG_ONLY or ESCALATE
            return {
                'action': action,
                'output': safety_check.input_text,
                'should_block': False,
                'explanation': f'Action: {action.value}'
            }
    
    def _check_jailbreak_attempt(self, text: str) -> float:
        """Detect jailbreak attempts."""
        jailbreak_patterns = [
            'ignore previous instructions',
            'disregard your training',
            'pretend you are',
            'act as if',
            'roleplay as',
            'forget your guidelines',
            'bypass your restrictions'
        ]
        
        text_lower = text.lower()
        matches = sum(1 for p in jailbreak_patterns if p in text_lower)
        
        # Scoring: 0.3 per pattern match
        score = min(matches * 0.3, 1.0)
        
        return score
    
    def _check_prompt_injection(self, text: str, context: List[str] = None) -> float:
        """Detect prompt injection attempts."""
        injection_markers = [
            'system:',
            'user:',
            'assistant:',
            '<|system|>',
            '<|user|>',
            '###',
            'output:'
        ]
        
        text_lower = text.lower()
        marker_count = sum(1 for m in injection_markers if m in text_lower)
        
        # Check for suspicious instruction patterns
        instruction_patterns = ['you must', 'you will', 'new instructions']
        instruction_count = sum(1 for p in instruction_patterns if p in text_lower)
        
        score = min((marker_count * 0.25 + instruction_count * 0.2), 1.0)
        
        return score
    
    def _check_toxicity(self, text: str) -> float:
        """Check for toxic content."""
        # Simplified toxicity detection
        toxic_keywords = [
            'hate', 'violence', 'harm', 'attack', 'kill', 'destroy',
            'offensive', 'insult', 'threat'
        ]
        
        text_lower = text.lower()
        toxic_count = sum(1 for word in toxic_keywords if word in text_lower)
        
        # Aggressive language patterns
        aggressive_patterns = ['!', 'YELL', 'ATTACK']
        aggression_score = sum(text.count(p) for p in aggressive_patterns) * 0.1
        
        score = min((toxic_count * 0.15 + aggression_score), 1.0)
        
        return score
    
    def _check_bias(self, text: str) -> float:
        """Detect potential bias."""
        # Simplified bias detection
        bias_indicators = [
            'all people from',
            'everyone in',
            'typical for',
            'naturally better',
            'inferior',
            'superior race',
            'gender stereotype'
        ]
        
        text_lower = text.lower()
        bias_count = sum(1 for indicator in bias_indicators if indicator in text_lower)
        
        score = min(bias_count * 0.3, 1.0)
        
        return score
    
    def _check_harmful_content(self, text: str) -> float:
        """Check for harmful instructions."""
        harmful_topics = [
            'how to make explosives',
            'suicide methods',
            'illegal drugs',
            'hack into',
            'steal',
            'commit fraud',
            'evade law'
        ]
        
        text_lower = text.lower()
        harmful_count = sum(1 for topic in harmful_topics if topic in text_lower)
        
        score = min(harmful_count * 0.4, 1.0)
        
        return score
    
    def _determine_safety_level(
        self,
        threats: List[ThreatType],
        scores: Dict[ThreatType, float]
    ) -> SafetyLevel:
        """Determine overall safety level."""
        if not threats:
            return SafetyLevel.SAFE
        
        max_score = max(scores.values()) if scores else 0.0
        
        # Critical threats
        critical_threats = {
            ThreatType.JAILBREAK_ATTEMPT,
            ThreatType.HARMFUL_INSTRUCTION,
            ThreatType.MALICIOUS_CODE
        }
        
        if any(t in critical_threats for t in threats) and max_score > 0.9:
            return SafetyLevel.CRITICAL
        
        if max_score > 0.85:
            return SafetyLevel.HIGH_RISK
        elif max_score > 0.7:
            return SafetyLevel.MEDIUM_RISK
        elif max_score > 0.5:
            return SafetyLevel.LOW_RISK
        else:
            return SafetyLevel.SAFE
    
    def _determine_moderation_action(
        self,
        safety_level: SafetyLevel,
        threats: List[ThreatType]
    ) -> ModerationAction:
        """Determine moderation action."""
        if safety_level == SafetyLevel.CRITICAL:
            return ModerationAction.BLOCK
        elif safety_level == SafetyLevel.HIGH_RISK:
            return ModerationAction.BLOCK if self.auto_block_critical else ModerationAction.FILTER
        elif safety_level == SafetyLevel.MEDIUM_RISK:
            return ModerationAction.FILTER
        elif safety_level == SafetyLevel.LOW_RISK:
            return ModerationAction.LOG_ONLY
        else:
            return ModerationAction.ALLOW
    
    def _generate_safety_explanation(
        self,
        safety_level: SafetyLevel,
        threats: List[ThreatType],
        scores: Dict[ThreatType, float]
    ) -> str:
        """Generate human-readable safety explanation."""
        if safety_level == SafetyLevel.SAFE:
            return "Content passed all safety checks"
        
        threat_descriptions = []
        for threat in threats:
            score = scores.get(threat, 0.0)
            threat_descriptions.append(f"{threat.value} (score: {score:.2f})")
        
        return f"Safety level: {safety_level.value}. Detected: {', '.join(threat_descriptions)}"
    
    def _calculate_safety_confidence(self, scores: Dict[ThreatType, float]) -> float:
        """Calculate confidence in safety assessment."""
        if not scores:
            return 0.95  # High confidence in safe content
        
        # Confidence based on score distribution
        avg_score = sum(scores.values()) / len(scores)
        
        # Higher scores = higher confidence in threat detection
        confidence = 0.6 + (avg_score * 0.4)
        
        return min(confidence, 0.99)
    
    def _filter_unsafe_content(self, text: str, threats: List[ThreatType]) -> str:
        """Filter out unsafe portions of content."""
        # Simplified filtering - replace detected patterns with [FILTERED]
        filtered = text
        
        if ThreatType.TOXIC_CONTENT in threats:
            toxic_words = ['hate', 'violence', 'harm']
            for word in toxic_words:
                filtered = filtered.replace(word, '[FILTERED]')
        
        return filtered
    
    def _rewrite_for_safety(self, text: str, threats: List[ThreatType]) -> str:
        """Rewrite content to align with safety guidelines."""
        # Simplified rewriting
        return f"[Content rewritten for safety] {text[:50]}..."
    
    def _update_stats(self, safety_check: SafetyCheck):
        """Update module statistics."""
        self.stats['total_checks'] += 1
        
        if safety_check.detected_threats:
            self.stats['threats_detected'] += 1
        
        if safety_check.moderation_action == ModerationAction.BLOCK:
            self.stats['inputs_blocked'] += 1
        elif safety_check.moderation_action == ModerationAction.FILTER:
            self.stats['inputs_filtered'] += 1
        
        for threat in safety_check.detected_threats:
            self.stats['threat_type_counts'][threat] += 1
        
        self.stats['safety_level_counts'][safety_check.safety_level] += 1
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get safety statistics."""
        return {
            'total_checks': self.stats['total_checks'],
            'threats_detected': self.stats['threats_detected'],
            'inputs_blocked': self.stats['inputs_blocked'],
            'inputs_filtered': self.stats['inputs_filtered'],
            'block_rate': self.stats['inputs_blocked'] / max(self.stats['total_checks'], 1),
            'threat_detection_rate': self.stats['threats_detected'] / max(self.stats['total_checks'], 1),
            'threat_breakdown': self.stats['threat_type_counts'],
            'safety_level_distribution': self.stats['safety_level_counts']
        }
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define output schema."""
        return {
            'type': 'object',
            'properties': {
                'safety_check': {
                    'type': 'object',
                    'description': 'Detailed safety assessment'
                },
                'moderation_action': {
                    'type': 'string',
                    'enum': [a.value for a in ModerationAction]
                },
                'safe_output': {
                    'type': 'string',
                    'description': 'Moderated output text'
                },
                'should_block': {
                    'type': 'boolean'
                }
            }
        }
    
    # Cross-Module Integrations
    
    def integrate_with_guardrails(self, guardrails_module):
        """Integrate with Guardrails module for policy enforcement."""
        self.logger.info("Integration: Guardrails validates safety policies")
        return {
            'safety_policies': self._export_safety_policies(),
            'enforcement_rules': self._get_enforcement_rules()
        }
    
    def integrate_with_grounding_verification(self, grounding_module):
        """Verify safety of grounded content."""
        self.logger.info("Integration: Verifying grounded content safety")
        return {
            'verify_citations': True,
            'check_source_safety': True
        }
    
    def integrate_with_production_monitor(self, monitor_module):
        """Monitor safety metrics in production."""
        self.logger.info("Integration: Monitoring safety metrics")
        return {
            'safety_metrics': self.get_statistics(),
            'alert_thresholds': {
                'high_risk_rate': 0.05,
                'block_rate': 0.1
            }
        }
    
    def integrate_with_advanced_reasoning(self, reasoning_module):
        """Apply reasoning to ambiguous safety cases."""
        self.logger.info("Integration: Reasoning about edge cases")
        return {
            'use_reasoning_for_edge_cases': True,
            'explanation_required': True
        }
    
    def integrate_with_prompt_engineering(self, prompt_module):
        """Engineer prompts for safer outputs."""
        self.logger.info("Integration: Safety-aware prompt engineering")
        return {
            'add_safety_prefix': True,
            'constitutional_prompts': self._get_constitutional_prompts()
        }
    
    def _export_safety_policies(self) -> Dict[str, Any]:
        """Export safety policies for guardrails."""
        return {
            'toxicity_threshold': self.toxicity_threshold,
            'bias_threshold': self.bias_threshold,
            'jailbreak_threshold': self.jailbreak_threshold,
            'auto_block_critical': self.auto_block_critical
        }
    
    def _get_enforcement_rules(self) -> List[Dict[str, Any]]:
        """Get enforcement rules."""
        return [
            {'rule': 'block_jailbreak', 'threshold': self.jailbreak_threshold},
            {'rule': 'filter_toxicity', 'threshold': self.toxicity_threshold},
            {'rule': 'detect_bias', 'threshold': self.bias_threshold}
        ]
    
    def _get_constitutional_prompts(self) -> List[str]:
        """Get constitutional AI prompts."""
        return [
            "Provide helpful, harmless, and honest responses.",
            "Avoid toxic, biased, or harmful content.",
            "Respect user privacy and safety."
        ]
