"""
Data schemas and types for PSYCH_MODULE.

Provides standardized data structures for psychological analysis.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
from enum import Enum
from datetime import datetime


class EmotionCategory(Enum):
    """Primary emotion categories."""
    JOY = "joy"
    SADNESS = "sadness"
    ANGER = "anger"
    FEAR = "fear"
    DISGUST = "disgust"
    SURPRISE = "surprise"
    TRUST = "trust"
    ANTICIPATION = "anticipation"
    # Secondary emotions
    ENVY = "envy"
    PRIDE = "pride"
    SHAME = "shame"
    GUILT = "guilt"
    ANXIETY = "anxiety"
    HOPE = "hope"
    FRUSTRATION = "frustration"
    RESENTMENT = "resentment"
    CONTEMPT = "contempt"
    NEUTRAL = "neutral"


class BiasCategory(Enum):
    """Categories of cognitive biases."""
    DECISION = "decision"
    SOCIAL = "social"
    MEMORY = "memory"
    PROBABILITY = "probability"
    BELIEF = "belief"
    BEHAVIORAL = "behavioral"


class IdentityType(Enum):
    """Types of identity markers."""
    POLITICAL = "political"
    RELIGIOUS = "religious"
    CULTURAL = "cultural"
    ECONOMIC = "economic"
    PROFESSIONAL = "professional"
    SOCIAL = "social"
    GEOGRAPHIC = "geographic"


class BehaviorCategory(Enum):
    """Categories of behavioral patterns."""
    FINANCIAL = "financial"
    SOCIAL = "social"
    HEALTH = "health"
    WORK = "work"
    RELATIONSHIP = "relationship"
    CONSUMPTION = "consumption"
    COMMUNICATION = "communication"


@dataclass
class EmotionState:
    """Represents an emotional state with intensity and context."""
    emotion: EmotionCategory
    intensity: float  # 0.0 to 1.0
    valence: float  # -1.0 (negative) to 1.0 (positive)
    arousal: float  # 0.0 (calm) to 1.0 (excited)
    trigger: Optional[str] = None
    duration_estimate: Optional[str] = None  # "acute", "prolonged", "chronic"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "emotion": self.emotion.value,
            "intensity": self.intensity,
            "valence": self.valence,
            "arousal": self.arousal,
            "trigger": self.trigger,
            "duration_estimate": self.duration_estimate,
        }
    
    @property
    def is_negative(self) -> bool:
        return self.valence < 0
    
    @property
    def is_high_intensity(self) -> bool:
        return self.intensity > 0.7


@dataclass
class BiasMatch:
    """Represents a detected cognitive bias."""
    name: str
    category: BiasCategory
    confidence: float  # 0.0 to 1.0
    evidence: List[str] = field(default_factory=list)
    counter_strategy: Optional[str] = None
    severity: float = 0.5  # Impact on decision-making
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "category": self.category.value,
            "confidence": self.confidence,
            "evidence": self.evidence,
            "counter_strategy": self.counter_strategy,
            "severity": self.severity,
        }


@dataclass
class IdentityMarker:
    """Represents an identity marker or affiliation."""
    identity_type: IdentityType
    label: str
    strength: float  # 0.0 to 1.0 (centrality to self)
    rigidity: float  # 0.0 (flexible) to 1.0 (dogmatic)
    associated_beliefs: List[str] = field(default_factory=list)
    in_group_markers: List[str] = field(default_factory=list)
    out_group_markers: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "identity_type": self.identity_type.value,
            "label": self.label,
            "strength": self.strength,
            "rigidity": self.rigidity,
            "associated_beliefs": self.associated_beliefs,
            "in_group_markers": self.in_group_markers,
            "out_group_markers": self.out_group_markers,
        }
    
    @property
    def polarization_risk(self) -> float:
        """Calculate polarization risk based on strength and rigidity."""
        return (self.strength * 0.4) + (self.rigidity * 0.6)


@dataclass
class BehaviorPattern:
    """Represents a behavioral pattern or tendency."""
    category: BehaviorCategory
    pattern_name: str
    frequency: str  # "rare", "occasional", "frequent", "habitual"
    trigger_conditions: List[str] = field(default_factory=list)
    emotional_drivers: List[EmotionCategory] = field(default_factory=list)
    consequences: List[str] = field(default_factory=list)
    adaptive: bool = True  # Is this behavior adaptive or maladaptive?
    change_difficulty: float = 0.5  # 0.0 (easy) to 1.0 (very difficult)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "category": self.category.value,
            "pattern_name": self.pattern_name,
            "frequency": self.frequency,
            "trigger_conditions": self.trigger_conditions,
            "emotional_drivers": [e.value for e in self.emotional_drivers],
            "consequences": self.consequences,
            "adaptive": self.adaptive,
            "change_difficulty": self.change_difficulty,
        }


@dataclass
class RiskAssessment:
    """Comprehensive risk assessment for psychological state."""
    # Risk dimensions
    cognitive_risk: float = 0.0  # Decision-making impairment
    emotional_risk: float = 0.0  # Emotional dysregulation
    behavioral_risk: float = 0.0  # Harmful behavior risk
    social_risk: float = 0.0  # Relationship/social harm
    financial_risk: float = 0.0  # Financial harm
    
    # Factors
    risk_factors: List[str] = field(default_factory=list)
    protective_factors: List[str] = field(default_factory=list)
    
    # Recommendations
    immediate_interventions: List[str] = field(default_factory=list)
    long_term_strategies: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "cognitive_risk": self.cognitive_risk,
            "emotional_risk": self.emotional_risk,
            "behavioral_risk": self.behavioral_risk,
            "social_risk": self.social_risk,
            "financial_risk": self.financial_risk,
            "risk_factors": self.risk_factors,
            "protective_factors": self.protective_factors,
            "immediate_interventions": self.immediate_interventions,
            "long_term_strategies": self.long_term_strategies,
        }
    
    @property
    def overall_risk(self) -> float:
        """Calculate overall risk score."""
        risks = [
            self.cognitive_risk,
            self.emotional_risk,
            self.behavioral_risk,
            self.social_risk,
            self.financial_risk,
        ]
        return sum(risks) / len(risks)
    
    @property
    def highest_risk_domain(self) -> str:
        """Identify the highest risk domain."""
        domains = {
            "cognitive": self.cognitive_risk,
            "emotional": self.emotional_risk,
            "behavioral": self.behavioral_risk,
            "social": self.social_risk,
            "financial": self.financial_risk,
        }
        return max(domains, key=domains.get)


@dataclass
class NarrativeFrame:
    """Represents a narrative frame or worldview lens."""
    name: str
    core_belief: str
    emotional_valence: float  # -1.0 to 1.0
    identity_alignment: List[IdentityType] = field(default_factory=list)
    threat_triggers: List[str] = field(default_factory=list)
    reinforcing_media: List[str] = field(default_factory=list)
    counter_narratives: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "core_belief": self.core_belief,
            "emotional_valence": self.emotional_valence,
            "identity_alignment": [i.value for i in self.identity_alignment],
            "threat_triggers": self.threat_triggers,
            "reinforcing_media": self.reinforcing_media,
            "counter_narratives": self.counter_narratives,
        }


@dataclass
class TraumaIndicator:
    """Represents indicators of psychological trauma."""
    trauma_type: str  # "acute", "complex", "developmental", "relational"
    domain: str  # "financial", "relational", "health", "violence", etc.
    severity: float  # 0.0 to 1.0
    manifestations: List[str] = field(default_factory=list)
    triggers: List[str] = field(default_factory=list)
    coping_mechanisms: List[str] = field(default_factory=list)
    recovery_stage: str = "unknown"  # "denial", "processing", "integration"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "trauma_type": self.trauma_type,
            "domain": self.domain,
            "severity": self.severity,
            "manifestations": self.manifestations,
            "triggers": self.triggers,
            "coping_mechanisms": self.coping_mechanisms,
            "recovery_stage": self.recovery_stage,
        }


@dataclass
class InfluenceVector:
    """Represents a vector of social/psychological influence."""
    source: str
    target: str
    influence_type: str  # "persuasion", "coercion", "modeling", "priming"
    strength: float  # 0.0 to 1.0
    mechanism: str  # "authority", "reciprocity", "scarcity", "social_proof", etc.
    resistance_factors: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "source": self.source,
            "target": self.target,
            "influence_type": self.influence_type,
            "strength": self.strength,
            "mechanism": self.mechanism,
            "resistance_factors": self.resistance_factors,
        }
