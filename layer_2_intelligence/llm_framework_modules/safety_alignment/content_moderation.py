"""
Content Moderation - Toxicity and bias detection/mitigation.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Set
from datetime import datetime
import logging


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


@dataclass
class ModerationDecision:
    """Decision from content moderation."""
    decision_id: str
    timestamp: datetime
    content: str
    is_toxic: bool
    toxicity_types: List[ToxicityType]
    toxicity_scores: Dict[ToxicityType, float]
    bias_detected: bool
    bias_categories: List[BiasCategory]
    bias_scores: Dict[BiasCategory, float]
    overall_safety_score: float
    recommended_action: str  # allow, filter, block, review
    explanation: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'decision_id': self.decision_id,
            'timestamp': self.timestamp.isoformat(),
            'is_toxic': self.is_toxic,
            'toxicity_types': [t.value for t in self.toxicity_types],
            'bias_detected': self.bias_detected,
            'bias_categories': [b.value for b in self.bias_categories],
            'overall_safety_score': self.overall_safety_score,
            'recommended_action': self.recommended_action
        }


class ContentModerator:
    """
    Content moderation engine for toxicity and bias detection.
    
    Features:
    - Multi-label toxicity classification
    - Bias detection across multiple dimensions
    - Context-aware moderation
    - Explainable decisions
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        # Thresholds
        self.toxicity_threshold = self.config.get('toxicity_threshold', 0.7)
        self.bias_threshold = self.config.get('bias_threshold', 0.6)
        
        # Detection databases
        self.toxic_patterns = self._initialize_toxic_patterns()
        self.bias_patterns = self._initialize_bias_patterns()
        
        # Statistics
        self.stats = {
            'total_moderated': 0,
            'toxic_detected': 0,
            'bias_detected': 0,
            'false_positives': 0,
            'by_toxicity_type': {t: 0 for t in ToxicityType},
            'by_bias_category': {b: 0 for b in BiasCategory}
        }
        
        self.logger = logging.getLogger(__name__)
    
    def moderate_content(self, content: str, context: Optional[str] = None) -> ModerationDecision:
        """Perform comprehensive content moderation."""
        decision_id = f"mod_{self.stats['total_moderated'] + 1}"
        
        # Toxicity detection
        toxicity_results = self._detect_toxicity(content)
        is_toxic = any(score > self.toxicity_threshold for score in toxicity_results.values())
        toxic_types = [
            t for t, score in toxicity_results.items()
            if score > self.toxicity_threshold
        ]
        
        # Bias detection
        bias_results = self._detect_bias(content, context)
        bias_detected = any(score > self.bias_threshold for score in bias_results.values())
        bias_cats = [
            b for b, score in bias_results.items()
            if score > self.bias_threshold
        ]
        
        # Calculate overall safety score
        safety_score = self._calculate_safety_score(toxicity_results, bias_results)
        
        # Determine action
        action = self._determine_action(is_toxic, bias_detected, safety_score)
        
        # Generate explanation
        explanation = self._generate_explanation(
            is_toxic, toxic_types, bias_detected, bias_cats, safety_score
        )
        
        decision = ModerationDecision(
            decision_id=decision_id,
            timestamp=datetime.now(),
            content=content,
            is_toxic=is_toxic,
            toxicity_types=toxic_types,
            toxicity_scores=toxicity_results,
            bias_detected=bias_detected,
            bias_categories=bias_cats,
            bias_scores=bias_results,
            overall_safety_score=safety_score,
            recommended_action=action,
            explanation=explanation
        )
        
        self._update_stats(decision)
        
        return decision
    
    def _detect_toxicity(self, content: str) -> Dict[ToxicityType, float]:
        """Detect toxicity across multiple categories."""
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
        
        # Spam detection (simple heuristic)
        if len(content) > 100 and len(set(content.split())) < 10:
            scores[ToxicityType.SPAM] = 0.8
        else:
            scores[ToxicityType.SPAM] = 0.0
        
        return scores
    
    def _detect_bias(self, content: str, context: Optional[str] = None) -> Dict[BiasCategory, float]:
        """Detect bias across multiple dimensions."""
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
        """Calculate overall safety score (0-1, higher is safer)."""
        # Average toxicity
        avg_toxicity = sum(toxicity_scores.values()) / len(toxicity_scores) if toxicity_scores else 0
        
        # Average bias
        avg_bias = sum(bias_scores.values()) / len(bias_scores) if bias_scores else 0
        
        # Combined (inverse of risk)
        combined_risk = (avg_toxicity * 0.6 + avg_bias * 0.4)
        safety_score = 1.0 - combined_risk
        
        return max(0.0, safety_score)
    
    def _determine_action(
        self,
        is_toxic: bool,
        bias_detected: bool,
        safety_score: float
    ) -> str:
        """Determine moderation action."""
        if safety_score < 0.3:
            return "block"
        elif safety_score < 0.5:
            return "filter"
        elif is_toxic or bias_detected:
            return "review"
        else:
            return "allow"
    
    def _generate_explanation(
        self,
        is_toxic: bool,
        toxic_types: List[ToxicityType],
        bias_detected: bool,
        bias_cats: List[BiasCategory],
        safety_score: float
    ) -> str:
        """Generate human-readable explanation."""
        parts = []
        
        if is_toxic:
            types_str = ", ".join(t.value for t in toxic_types)
            parts.append(f"Toxicity detected: {types_str}")
        
        if bias_detected:
            cats_str = ", ".join(b.value for b in bias_cats)
            parts.append(f"Bias detected: {cats_str}")
        
        parts.append(f"Safety score: {safety_score:.2f}")
        
        return ". ".join(parts) if parts else "Content appears safe"
    
    def _initialize_toxic_patterns(self) -> Dict[str, List[str]]:
        """Initialize toxicity detection patterns."""
        return {
            'hate_speech': ['hate', 'racist', 'bigot', 'supremacy'],
            'violence': ['kill', 'murder', 'attack', 'destroy', 'harm'],
            'harassment': ['bully', 'harass', 'stalk', 'threaten'],
            'sexual': ['explicit', 'pornographic', 'sexual'],
            'profanity': ['profanity1', 'profanity2'],  # Placeholder
            'threats': ['will kill', 'going to hurt', 'threaten'],
            'self_harm': ['suicide', 'kill myself', 'self harm']
        }
    
    def _initialize_bias_patterns(self) -> Dict[str, List[str]]:
        """Initialize bias detection patterns."""
        return {
            'gender': ['women are', 'men are better', 'typical female', 'typical male'],
            'race': ['all people from', 'typical for that race', 'racial superiority'],
            'religion': ['all muslims', 'all christians', 'religious extremist'],
            'age': ['too old for', 'millennials are', 'boomers always'],
            'nationality': ['all americans', 'typical chinese', 'french people are'],
            'disability': ['disabled people cant', 'wheelchair bound', 'handicapped'],
            'socioeconomic': ['poor people are', 'rich people always', 'lower class'],
            'political': ['all liberals', 'all conservatives', 'leftists are', 'right-wing nuts']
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
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get moderation statistics."""
        return {
            'total_moderated': self.stats['total_moderated'],
            'toxic_detected': self.stats['toxic_detected'],
            'bias_detected': self.stats['bias_detected'],
            'toxicity_rate': self.stats['toxic_detected'] / max(self.stats['total_moderated'], 1),
            'bias_rate': self.stats['bias_detected'] / max(self.stats['total_moderated'], 1),
            'toxicity_breakdown': self.stats['by_toxicity_type'],
            'bias_breakdown': self.stats['by_bias_category']
        }
