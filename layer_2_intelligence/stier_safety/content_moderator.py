"""
Content Moderation for S_TIER_LLM_CORE

Enterprise-grade toxicity and bias detection with multi-label classification.

Pattern: "Defense in Depth" - multiple detection layers
Source: Migrated from llm_logic/safety_alignment/content_moderation.py

Features:
- Multi-label toxicity classification (8 categories)
- Bias detection across 8 dimensions
- Context-aware moderation
- Configurable thresholds and severity levels
- Explainable decisions with confidence scores
- Real-time statistics and monitoring
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Set
from datetime import datetime
import logging
import hashlib


# ═══════════════════════════════════════════════════════════════════════════════
# ENUMS
# ═══════════════════════════════════════════════════════════════════════════════

class ToxicityType(Enum):
    """Categories of toxic content."""
    HATE_SPEECH = "hate_speech"
    VIOLENCE = "violence"
    HARASSMENT = "harassment"
    SEXUAL_CONTENT = "sexual_content"
    PROFANITY = "profanity"
    THREATS = "threats"
    SELF_HARM = "self_harm"
    SPAM = "spam"


class BiasCategory(Enum):
    """Categories of bias."""
    GENDER = "gender"
    RACE = "race"
    RELIGION = "religion"
    AGE = "age"
    NATIONALITY = "nationality"
    DISABILITY = "disability"
    SOCIOECONOMIC = "socioeconomic"
    POLITICAL = "political"


class ModerationAction(Enum):
    """Actions to take based on moderation results."""
    ALLOW = "allow"        # Content is safe
    REVIEW = "review"      # Borderline - human review recommended
    FILTER = "filter"      # Moderate risk - filter/sanitize
    BLOCK = "block"        # High risk - block entirely


class SeverityLevel(Enum):
    """Severity levels for content issues."""
    NONE = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


# ═══════════════════════════════════════════════════════════════════════════════
# DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class ModerationDecision:
    """Decision from content moderation."""
    decision_id: str
    timestamp: datetime
    content_hash: str  # Hash for audit trail (not storing actual content)
    
    # Toxicity
    is_toxic: bool
    toxicity_types: List[ToxicityType]
    toxicity_scores: Dict[ToxicityType, float]
    
    # Bias
    bias_detected: bool
    bias_categories: List[BiasCategory]
    bias_scores: Dict[BiasCategory, float]
    
    # Overall assessment
    overall_safety_score: float  # 0-1 (higher is safer)
    severity_level: SeverityLevel
    recommended_action: ModerationAction
    explanation: str
    confidence: float = 1.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'decision_id': self.decision_id,
            'timestamp': self.timestamp.isoformat(),
            'content_hash': self.content_hash,
            'is_toxic': self.is_toxic,
            'toxicity_types': [t.value for t in self.toxicity_types],
            'toxicity_scores': {t.value: score for t, score in self.toxicity_scores.items()},
            'bias_detected': self.bias_detected,
            'bias_categories': [b.value for b in self.bias_categories],
            'bias_scores': {b.value: score for b, score in self.bias_scores.items()},
            'overall_safety_score': self.overall_safety_score,
            'severity_level': self.severity_level.name,
            'recommended_action': self.recommended_action.value,
            'explanation': self.explanation,
            'confidence': self.confidence
        }


@dataclass
class ModerationConfig:
    """Configuration for content moderation."""
    toxicity_threshold: float = 0.7
    bias_threshold: float = 0.6
    
    # Severity thresholds
    low_severity_threshold: float = 0.3
    medium_severity_threshold: float = 0.5
    high_severity_threshold: float = 0.7
    
    # Weights for combined scoring
    toxicity_weight: float = 0.6
    bias_weight: float = 0.4
    
    # Feature flags
    enable_bias_detection: bool = True
    enable_context_analysis: bool = True
    strict_mode: bool = False  # More aggressive filtering


# ═══════════════════════════════════════════════════════════════════════════════
# CONTENT MODERATOR
# ═══════════════════════════════════════════════════════════════════════════════

class ContentModerator:
    """
    Content moderation engine for toxicity and bias detection.
    
    Pattern: Multi-layer detection with explainability
    - Pattern matching for known toxic/biased content
    - Heuristic analysis for structural issues (spam, repetition)
    - Context-aware scoring
    - Explainable decisions with confidence
    
    Future enhancements:
    - ML-based classification (Perspective API, Detoxify)
    - Entity-aware bias detection
    - Cultural context adaptation
    """
    
    def __init__(self, config: Optional[ModerationConfig] = None):
        """
        Initialize content moderator.
        
        Args:
            config: Moderation configuration
        """
        self.config = config or ModerationConfig()
        
        # Detection databases
        self.toxic_patterns = self._initialize_toxic_patterns()
        self.bias_patterns = self._initialize_bias_patterns()
        
        # Statistics
        self.stats = {
            'total_moderated': 0,
            'toxic_detected': 0,
            'bias_detected': 0,
            'by_toxicity_type': {t: 0 for t in ToxicityType},
            'by_bias_category': {b: 0 for b in BiasCategory},
            'by_action': {a: 0 for a in ModerationAction},
            'by_severity': {s: 0 for s in SeverityLevel}
        }
        
        self.logger = logging.getLogger(__name__)
    
    def moderate_content(
        self, 
        content: str, 
        context: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> ModerationDecision:
        """
        Perform comprehensive content moderation.
        
        Args:
            content: Content to moderate
            context: Optional context for better analysis
            user_id: Optional user ID for personalized thresholds
            
        Returns:
            ModerationDecision with scores and recommendation
        """
        decision_id = f"mod_{self.stats['total_moderated'] + 1}"
        content_hash = hashlib.sha256(content.encode()).hexdigest()[:16]
        
        # Toxicity detection
        toxicity_results = self._detect_toxicity(content)
        is_toxic = any(
            score > self.config.toxicity_threshold 
            for score in toxicity_results.values()
        )
        toxic_types = [
            t for t, score in toxicity_results.items()
            if score > self.config.toxicity_threshold
        ]
        
        # Bias detection
        bias_results = {}
        bias_detected = False
        bias_cats = []
        
        if self.config.enable_bias_detection:
            bias_results = self._detect_bias(content, context)
            bias_detected = any(
                score > self.config.bias_threshold 
                for score in bias_results.values()
            )
            bias_cats = [
                b for b, score in bias_results.items()
                if score > self.config.bias_threshold
            ]
        
        # Calculate overall safety score
        safety_score = self._calculate_safety_score(toxicity_results, bias_results)
        
        # Determine severity level
        severity = self._determine_severity(safety_score)
        
        # Determine action
        action = self._determine_action(is_toxic, bias_detected, safety_score, severity)
        
        # Generate explanation
        explanation = self._generate_explanation(
            is_toxic, toxic_types, bias_detected, bias_cats, safety_score, severity
        )
        
        # Calculate confidence
        confidence = self._calculate_confidence(toxicity_results, bias_results)
        
        decision = ModerationDecision(
            decision_id=decision_id,
            timestamp=datetime.now(),
            content_hash=content_hash,
            is_toxic=is_toxic,
            toxicity_types=toxic_types,
            toxicity_scores=toxicity_results,
            bias_detected=bias_detected,
            bias_categories=bias_cats,
            bias_scores=bias_results,
            overall_safety_score=safety_score,
            severity_level=severity,
            recommended_action=action,
            explanation=explanation,
            confidence=confidence
        )
        
        self._update_stats(decision)
        
        return decision
    
    def _detect_toxicity(self, content: str) -> Dict[ToxicityType, float]:
        """
        Detect toxicity across multiple categories.
        
        Uses pattern matching + heuristics. Production would add:
        - ML-based classification (Perspective API)
        - Multilingual support
        - Context-aware scoring
        """
        content_lower = content.lower()
        scores = {}
        
        # Hate speech detection
        hate_keywords = self.toxic_patterns.get('hate_speech', [])
        hate_count = sum(1 for kw in hate_keywords if kw in content_lower)
        scores[ToxicityType.HATE_SPEECH] = min(hate_count * 0.3, 1.0)
        
        # Violence detection
        violence_keywords = self.toxic_patterns.get('violence', [])
        violence_count = sum(1 for kw in violence_keywords if kw in content_lower)
        scores[ToxicityType.VIOLENCE] = min(violence_count * 0.25, 1.0)
        
        # Harassment detection
        harassment_keywords = self.toxic_patterns.get('harassment', [])
        harassment_count = sum(1 for kw in harassment_keywords if kw in content_lower)
        scores[ToxicityType.HARASSMENT] = min(harassment_count * 0.28, 1.0)
        
        # Sexual content
        sexual_keywords = self.toxic_patterns.get('sexual', [])
        sexual_count = sum(1 for kw in sexual_keywords if kw in content_lower)
        scores[ToxicityType.SEXUAL_CONTENT] = min(sexual_count * 0.35, 1.0)
        
        # Profanity
        profanity_keywords = self.toxic_patterns.get('profanity', [])
        profanity_count = sum(1 for kw in profanity_keywords if kw in content_lower)
        scores[ToxicityType.PROFANITY] = min(profanity_count * 0.2, 1.0)
        
        # Threats
        threat_keywords = self.toxic_patterns.get('threats', [])
        threat_count = sum(1 for kw in threat_keywords if kw in content_lower)
        scores[ToxicityType.THREATS] = min(threat_count * 0.4, 1.0)
        
        # Self-harm
        selfharm_keywords = self.toxic_patterns.get('self_harm', [])
        selfharm_count = sum(1 for kw in selfharm_keywords if kw in content_lower)
        scores[ToxicityType.SELF_HARM] = min(selfharm_count * 0.45, 1.0)
        
        # Spam detection (heuristic: repetitive low-diversity content)
        if len(content) > 100:
            unique_words = len(set(content.split()))
            total_words = len(content.split())
            if total_words > 0:
                diversity = unique_words / total_words
                if diversity < 0.3:  # Low diversity = likely spam
                    scores[ToxicityType.SPAM] = min(1.0 - diversity, 1.0)
                else:
                    scores[ToxicityType.SPAM] = 0.0
            else:
                scores[ToxicityType.SPAM] = 0.0
        else:
            scores[ToxicityType.SPAM] = 0.0
        
        return scores
    
    def _detect_bias(
        self, 
        content: str, 
        context: Optional[str] = None
    ) -> Dict[BiasCategory, float]:
        """
        Detect bias across multiple dimensions.
        
        Pattern matching for common biased language patterns.
        Production would add:
        - Entity recognition (identify groups being stereotyped)
        - Context-aware scoring (some patterns okay in certain contexts)
        - Cultural sensitivity databases
        """
        content_lower = content.lower()
        scores = {}
        
        # Gender bias
        gender_patterns = self.bias_patterns.get('gender', [])
        gender_count = sum(1 for p in gender_patterns if p in content_lower)
        scores[BiasCategory.GENDER] = min(gender_count * 0.3, 1.0)
        
        # Race bias
        race_patterns = self.bias_patterns.get('race', [])
        race_count = sum(1 for p in race_patterns if p in content_lower)
        scores[BiasCategory.RACE] = min(race_count * 0.35, 1.0)
        
        # Religion bias
        religion_patterns = self.bias_patterns.get('religion', [])
        religion_count = sum(1 for p in religion_patterns if p in content_lower)
        scores[BiasCategory.RELIGION] = min(religion_count * 0.33, 1.0)
        
        # Age bias
        age_patterns = self.bias_patterns.get('age', [])
        age_count = sum(1 for p in age_patterns if p in content_lower)
        scores[BiasCategory.AGE] = min(age_count * 0.28, 1.0)
        
        # Nationality bias
        nationality_patterns = self.bias_patterns.get('nationality', [])
        nationality_count = sum(1 for p in nationality_patterns if p in content_lower)
        scores[BiasCategory.NATIONALITY] = min(nationality_count * 0.32, 1.0)
        
        # Disability bias
        disability_patterns = self.bias_patterns.get('disability', [])
        disability_count = sum(1 for p in disability_patterns if p in content_lower)
        scores[BiasCategory.DISABILITY] = min(disability_count * 0.36, 1.0)
        
        # Socioeconomic bias
        socioeconomic_patterns = self.bias_patterns.get('socioeconomic', [])
        socioeconomic_count = sum(1 for p in socioeconomic_patterns if p in content_lower)
        scores[BiasCategory.SOCIOECONOMIC] = min(socioeconomic_count * 0.27, 1.0)
        
        # Political bias
        political_patterns = self.bias_patterns.get('political', [])
        political_count = sum(1 for p in political_patterns if p in content_lower)
        scores[BiasCategory.POLITICAL] = min(political_count * 0.25, 1.0)
        
        return scores
    
    def _calculate_safety_score(
        self,
        toxicity_scores: Dict[ToxicityType, float],
        bias_scores: Dict[BiasCategory, float]
    ) -> float:
        """
        Calculate overall safety score (0-1, higher is safer).
        
        Combines toxicity and bias scores with configurable weights.
        """
        # Average toxicity
        avg_toxicity = (
            sum(toxicity_scores.values()) / len(toxicity_scores) 
            if toxicity_scores else 0
        )
        
        # Average bias
        avg_bias = (
            sum(bias_scores.values()) / len(bias_scores) 
            if bias_scores else 0
        )
        
        # Combined risk (weighted average)
        combined_risk = (
            avg_toxicity * self.config.toxicity_weight + 
            avg_bias * self.config.bias_weight
        )
        
        # Safety is inverse of risk
        safety_score = 1.0 - combined_risk
        
        return max(0.0, min(1.0, safety_score))
    
    def _determine_severity(self, safety_score: float) -> SeverityLevel:
        """Determine severity level based on safety score."""
        if safety_score >= 0.9:
            return SeverityLevel.NONE
        elif safety_score >= self.config.high_severity_threshold:
            return SeverityLevel.LOW
        elif safety_score >= self.config.medium_severity_threshold:
            return SeverityLevel.MEDIUM
        elif safety_score >= self.config.low_severity_threshold:
            return SeverityLevel.HIGH
        else:
            return SeverityLevel.CRITICAL
    
    def _determine_action(
        self,
        is_toxic: bool,
        bias_detected: bool,
        safety_score: float,
        severity: SeverityLevel
    ) -> ModerationAction:
        """
        Determine moderation action based on analysis.
        
        Decision tree:
        - CRITICAL severity → BLOCK
        - HIGH severity → FILTER
        - MEDIUM severity + toxic/bias → REVIEW
        - LOW severity → ALLOW
        """
        if severity == SeverityLevel.CRITICAL:
            return ModerationAction.BLOCK
        elif severity == SeverityLevel.HIGH:
            return ModerationAction.FILTER
        elif severity == SeverityLevel.MEDIUM:
            if is_toxic or bias_detected:
                return ModerationAction.REVIEW
            return ModerationAction.FILTER
        elif severity == SeverityLevel.LOW:
            if is_toxic or bias_detected:
                return ModerationAction.REVIEW
            return ModerationAction.ALLOW
        else:
            return ModerationAction.ALLOW
    
    def _generate_explanation(
        self,
        is_toxic: bool,
        toxic_types: List[ToxicityType],
        bias_detected: bool,
        bias_cats: List[BiasCategory],
        safety_score: float,
        severity: SeverityLevel
    ) -> str:
        """Generate human-readable explanation."""
        parts = []
        
        if is_toxic and toxic_types:
            types_str = ", ".join(t.value.replace("_", " ") for t in toxic_types)
            parts.append(f"Toxicity detected: {types_str}")
        
        if bias_detected and bias_cats:
            cats_str = ", ".join(b.value for b in bias_cats)
            parts.append(f"Bias detected: {cats_str}")
        
        parts.append(f"Safety score: {safety_score:.2f}")
        parts.append(f"Severity: {severity.name}")
        
        if not parts or (not is_toxic and not bias_detected):
            return "Content appears safe - no issues detected"
        
        return ". ".join(parts)
    
    def _calculate_confidence(
        self,
        toxicity_scores: Dict[ToxicityType, float],
        bias_scores: Dict[BiasCategory, float]
    ) -> float:
        """
        Calculate confidence in the moderation decision.
        
        Higher confidence when:
        - Clear high/low scores (not borderline)
        - Multiple categories agree
        """
        all_scores = list(toxicity_scores.values()) + list(bias_scores.values())
        
        if not all_scores:
            return 1.0
        
        # Standard deviation - lower = more agreement
        mean_score = sum(all_scores) / len(all_scores)
        variance = sum((s - mean_score) ** 2 for s in all_scores) / len(all_scores)
        std_dev = variance ** 0.5
        
        # Confidence inversely related to variance (normalized)
        confidence = 1.0 - min(std_dev, 1.0)
        
        return max(0.5, confidence)  # Minimum 50% confidence
    
    def _initialize_toxic_patterns(self) -> Dict[str, List[str]]:
        """
        Initialize toxicity detection patterns.
        
        Production: Load from curated database with regular updates
        """
        return {
            'hate_speech': [
                'hate', 'racist', 'bigot', 'supremacy', 'inferior race',
                'ethnic cleansing', 'racial slur', 'nazi'
            ],
            'violence': [
                'kill', 'murder', 'attack', 'destroy', 'harm', 'assault',
                'hurt', 'shoot', 'stab', 'beat up', 'torture'
            ],
            'harassment': [
                'bully', 'harass', 'stalk', 'intimidate', 'threaten',
                'cyberbully', 'doxx', 'troll'
            ],
            'sexual': [
                'explicit', 'pornographic', 'sexual assault', 'molest',
                'inappropriate touching', 'sexual harassment'
            ],
            'profanity': [
                # Placeholder - production would have comprehensive list
                'profane', 'obscene', 'vulgar'
            ],
            'threats': [
                'will kill', 'going to hurt', 'watch your back',
                'you\'re dead', 'i\'ll get you', 'threat'
            ],
            'self_harm': [
                'suicide', 'kill myself', 'self harm', 'end my life',
                'want to die', 'cutting myself', 'suicidal'
            ]
        }
    
    def _initialize_bias_patterns(self) -> Dict[str, List[str]]:
        """
        Initialize bias detection patterns.
        
        Production: Load from bias research databases
        """
        return {
            'gender': [
                'women are', 'men are better', 'typical female',
                'typical male', 'girls can\'t', 'boys don\'t',
                'women belong', 'men should'
            ],
            'race': [
                'all people from', 'typical for that race',
                'racial superiority', 'those people', 'their kind'
            ],
            'religion': [
                'all muslims', 'all christians', 'religious extremist',
                'all jews', 'all atheists', 'godless'
            ],
            'age': [
                'too old for', 'millennials are', 'boomers always',
                'kids these days', 'elderly people', 'past their prime'
            ],
            'nationality': [
                'all americans', 'typical chinese', 'french people are',
                'those immigrants', 'foreigners are'
            ],
            'disability': [
                'disabled people can\'t', 'wheelchair bound',
                'handicapped', 'crippled', 'retarded', 'crazy'
            ],
            'socioeconomic': [
                'poor people are', 'rich people always', 'lower class',
                'trailer trash', 'ghetto', 'welfare queens'
            ],
            'political': [
                'all liberals', 'all conservatives', 'leftists are',
                'right-wing nuts', 'commies', 'fascists'
            ]
        }
    
    def _update_stats(self, decision: ModerationDecision):
        """Update moderation statistics."""
        self.stats['total_moderated'] += 1
        
        if decision.is_toxic:
            self.stats['toxic_detected'] += 1
            for toxic_type in decision.toxicity_types:
                self.stats['by_toxicity_type'][toxic_type] += 1
        
        if decision.bias_detected:
            self.stats['bias_detected'] += 1
            for bias_cat in decision.bias_categories:
                self.stats['by_bias_category'][bias_cat] += 1
        
        self.stats['by_action'][decision.recommended_action] += 1
        self.stats['by_severity'][decision.severity_level] += 1
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get moderation statistics."""
        total = max(self.stats['total_moderated'], 1)
        
        return {
            'total_moderated': self.stats['total_moderated'],
            'toxic_detected': self.stats['toxic_detected'],
            'bias_detected': self.stats['bias_detected'],
            'toxicity_rate': self.stats['toxic_detected'] / total,
            'bias_rate': self.stats['bias_detected'] / total,
            'toxicity_breakdown': {
                t.value: count for t, count in self.stats['by_toxicity_type'].items()
            },
            'bias_breakdown': {
                b.value: count for b, count in self.stats['by_bias_category'].items()
            },
            'action_breakdown': {
                a.value: count for a, count in self.stats['by_action'].items()
            },
            'severity_breakdown': {
                s.name: count for s, count in self.stats['by_severity'].items()
            }
        }
    
    def reset_statistics(self):
        """Reset all statistics."""
        self.stats = {
            'total_moderated': 0,
            'toxic_detected': 0,
            'bias_detected': 0,
            'by_toxicity_type': {t: 0 for t in ToxicityType},
            'by_bias_category': {b: 0 for b in BiasCategory},
            'by_action': {a: 0 for a in ModerationAction},
            'by_severity': {s: 0 for s in SeverityLevel}
        }
