"""
Psychological metrics and scoring functions.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
import math


@dataclass
class PsychMetrics:
    """Collection of psychological metrics."""
    
    # Identity metrics
    identity_rigidity: float = 0.0  # 0-1 scale
    mega_identity_index: float = 0.0  # Degree of identity fusion
    shared_reality_score: float = 0.5  # 0-100 scale normalized to 0-1
    
    # Cognitive metrics
    cognitive_flexibility: float = 0.5
    belief_flexibility_index: float = 0.5
    truth_resistance: float = 0.0  # Resistance to valid evidence
    
    # Emotional metrics
    emotional_stability: float = 0.5
    emotional_hijack_score: float = 0.0  # Vulnerability to emotion manipulation
    vulnerability_receptivity: float = 0.5
    
    # Behavioral metrics
    impulse_control: float = 0.5
    delayed_gratification: float = 0.5
    habit_strength: float = 0.5
    
    # Resilience metrics
    resilience_index: float = 0.5
    antifragility_score: float = 0.0
    recovery_capacity: float = 0.5
    
    # Social metrics
    social_influence_susceptibility: float = 0.5
    echo_cohesion_score: float = 0.0
    herding_tendency: float = 0.5
    
    def to_dict(self) -> Dict[str, float]:
        return {
            "identity_rigidity": self.identity_rigidity,
            "mega_identity_index": self.mega_identity_index,
            "shared_reality_score": self.shared_reality_score,
            "cognitive_flexibility": self.cognitive_flexibility,
            "belief_flexibility_index": self.belief_flexibility_index,
            "truth_resistance": self.truth_resistance,
            "emotional_stability": self.emotional_stability,
            "emotional_hijack_score": self.emotional_hijack_score,
            "vulnerability_receptivity": self.vulnerability_receptivity,
            "impulse_control": self.impulse_control,
            "delayed_gratification": self.delayed_gratification,
            "habit_strength": self.habit_strength,
            "resilience_index": self.resilience_index,
            "antifragility_score": self.antifragility_score,
            "recovery_capacity": self.recovery_capacity,
            "social_influence_susceptibility": self.social_influence_susceptibility,
            "echo_cohesion_score": self.echo_cohesion_score,
            "herding_tendency": self.herding_tendency,
        }
    
    @property
    def overall_psychological_health(self) -> float:
        """Calculate overall psychological health score."""
        positive_factors = [
            self.cognitive_flexibility,
            self.belief_flexibility_index,
            self.emotional_stability,
            self.impulse_control,
            self.delayed_gratification,
            self.resilience_index,
            self.recovery_capacity,
            self.shared_reality_score,
        ]
        
        negative_factors = [
            self.identity_rigidity,
            self.truth_resistance,
            self.emotional_hijack_score,
            self.herding_tendency,
        ]
        
        positive_avg = sum(positive_factors) / len(positive_factors)
        negative_avg = sum(negative_factors) / len(negative_factors)
        
        return (positive_avg + (1 - negative_avg)) / 2


def calculate_risk_score(
    emotion_intensity: float,
    bias_count: int,
    identity_rigidity: float,
    recent_stressors: int = 0
) -> float:
    """
    Calculate overall psychological risk score.
    
    Args:
        emotion_intensity: Current emotional intensity (0-1)
        bias_count: Number of active cognitive biases
        identity_rigidity: Identity rigidity score (0-1)
        recent_stressors: Number of recent stress events
        
    Returns:
        Risk score from 0.0 to 1.0
    """
    # Weighted components
    emotion_weight = 0.3
    bias_weight = 0.25
    identity_weight = 0.25
    stressor_weight = 0.2
    
    # Normalize bias count (assume max 10 biases)
    normalized_biases = min(bias_count / 10.0, 1.0)
    
    # Normalize stressors (assume max 5)
    normalized_stressors = min(recent_stressors / 5.0, 1.0)
    
    risk = (
        emotion_intensity * emotion_weight +
        normalized_biases * bias_weight +
        identity_rigidity * identity_weight +
        normalized_stressors * stressor_weight
    )
    
    return min(max(risk, 0.0), 1.0)


def calculate_resilience_index(
    coping_mechanisms: int,
    social_support: float,
    past_recovery: float,
    self_awareness: float
) -> float:
    """
    Calculate resilience index.
    
    Args:
        coping_mechanisms: Number of healthy coping strategies (0-10)
        social_support: Social support score (0-1)
        past_recovery: Past trauma recovery success (0-1)
        self_awareness: Self-awareness level (0-1)
        
    Returns:
        Resilience index from 0.0 to 1.0
    """
    # Normalize coping mechanisms
    coping_score = min(coping_mechanisms / 10.0, 1.0)
    
    # Weighted average
    resilience = (
        coping_score * 0.3 +
        social_support * 0.25 +
        past_recovery * 0.25 +
        self_awareness * 0.2
    )
    
    return min(max(resilience, 0.0), 1.0)


def calculate_belief_adoption_score(
    identity_centrality: float,
    emotional_intensity: float,
    social_reinforcement: float,
    truth_alignment: float
) -> float:
    """
    Calculate Belief Adoption Score (BAS) from motivated reasoning model.
    
    Formula: BAS = (I × E) + (R × (1 - T))
    
    Args:
        identity_centrality: How central to identity (0-1)
        emotional_intensity: Emotional trigger level (0-1, scaled from 0-10)
        social_reinforcement: Group reinforcement (0-1)
        truth_alignment: Alignment with truth/evidence (0-1)
        
    Returns:
        Belief adoption likelihood score
    """
    bas = (identity_centrality * emotional_intensity) + \
          (social_reinforcement * (1 - truth_alignment))
    
    return min(max(bas, 0.0), 1.0)


def calculate_polarization_index(
    identity_rigidity: float,
    echo_exposure: float,
    outgroup_animosity: float,
    media_fragmentation: float
) -> float:
    """
    Calculate polarization index.
    
    Args:
        identity_rigidity: How rigid identity beliefs are (0-1)
        echo_exposure: Echo chamber exposure level (0-1)
        outgroup_animosity: Hostility toward outgroup (0-1)
        media_fragmentation: Fragmentation of media consumption (0-1)
        
    Returns:
        Polarization index from 0.0 to 1.0
    """
    return (
        identity_rigidity * 0.3 +
        echo_exposure * 0.25 +
        outgroup_animosity * 0.25 +
        media_fragmentation * 0.2
    )


def calculate_belief_entrenchment(
    emotional_intensity: float,
    social_rewards: int,
    identity_alignment: float
) -> float:
    """
    Calculate Belief Entrenchment Score (BES).
    
    Formula: BES = E × √R × I
    
    Args:
        emotional_intensity: Emotional intensity (0-10 scale)
        social_rewards: Number of social rewards (likes, shares, etc.)
        identity_alignment: Alignment with identity (0-1)
        
    Returns:
        Belief entrenchment score
    """
    # Normalize emotional intensity to 0-1
    e_normalized = emotional_intensity / 10.0
    
    # Square root of rewards (normalized assuming max 1000)
    r_sqrt = math.sqrt(min(social_rewards, 1000)) / math.sqrt(1000)
    
    bes = e_normalized * r_sqrt * identity_alignment
    
    return min(max(bes, 0.0), 1.0)


def calculate_anchoring_resistance(
    media_reinforcement: float,
    social_reward: float,
    cognitive_load: float
) -> float:
    """
    Calculate Identity Anchoring Resistance Model (IARM).
    
    Formula: A = (M × S) / C
    
    Args:
        media_reinforcement: Media reinforcement score (0-1)
        social_reward: Social reward value (0-1, scaled from 0-10)
        cognitive_load: Cognitive load to contradict (0.1-1, scaled from 0-10)
        
    Returns:
        Anchoring resistance (higher = harder to change belief)
    """
    # Prevent division by zero
    c = max(cognitive_load, 0.1)
    
    resistance = (media_reinforcement * social_reward) / c
    
    return min(max(resistance, 0.0), 1.0)


def calculate_disruption_potential(
    humility: float,
    vulnerability: float,
    ingroup_status: float,
    correction_accuracy: float
) -> float:
    """
    Calculate Belief Recalibration Score (BRS) - potential for belief disruption.
    
    Formula: BRS = (H + V + S) × C
    
    Args:
        humility: Humility displayed by source (0-1)
        vulnerability: Perceived vulnerability/openness (0-1)
        ingroup_status: In-group status of messenger (0-1)
        correction_accuracy: Accuracy of correction (0-1)
        
    Returns:
        Disruption/recalibration potential score
    """
    brs = (humility + vulnerability + ingroup_status) * correction_accuracy
    
    # Normalize to 0-1 (max possible is 3)
    return min(brs / 3.0, 1.0)


def calculate_emotional_trigger_weight(emotion: str) -> float:
    """
    Get emotional trigger weighting for influence calculations.
    
    Based on research showing different emotions have different
    influence on decision-making.
    """
    weights = {
        "anger": 1.5,
        "fear": 1.8,
        "pride": 1.2,
        "sadness": 0.7,
        "joy": 1.0,
        "disgust": 1.3,
        "surprise": 0.9,
        "trust": 0.8,
        "anticipation": 1.1,
        "envy": 1.4,
        "shame": 1.1,
        "guilt": 1.0,
        "anxiety": 1.6,
        "hope": 0.9,
        "frustration": 1.3,
        "resentment": 1.4,
    }
    
    return weights.get(emotion.lower(), 1.0)


def calculate_compound_effect(
    principal: float,
    rate: float,
    time: float,
    frequency: int = 12
) -> float:
    """
    Calculate compound effect (for behavioral/financial modeling).
    
    Formula: A = P × (1 + r/n)^(n×t)
    
    Args:
        principal: Starting value
        rate: Growth/change rate
        time: Time period
        frequency: Compounding frequency
        
    Returns:
        Compounded value
    """
    return principal * ((1 + rate/frequency) ** (frequency * time))
