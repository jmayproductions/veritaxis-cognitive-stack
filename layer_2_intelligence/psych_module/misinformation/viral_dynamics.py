"""
Viral Dynamics - Models for information spread, virality, and cascade effects.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple
from enum import Enum
from datetime import datetime
import math
import random

from ..core.base import PsychModel


class ContentType(Enum):
    """Types of viral content."""
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    MEME = "meme"
    NEWS = "news"
    RUMOR = "rumor"
    CONSPIRACY = "conspiracy"


class EmotionalValence(Enum):
    """Emotional tone of content."""
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    MIXED = "mixed"
    OUTRAGE = "outrage"
    AWE = "awe"
    FEAR = "fear"
    DISGUST = "disgust"


@dataclass
class ViralContent:
    """A piece of viral content."""
    content_id: str
    content_type: ContentType
    emotional_valence: EmotionalValence
    moral_content: bool = False
    novelty_score: float = 0.5
    complexity: float = 0.5
    share_count: int = 0
    engagement_rate: float = 0.0
    first_seen: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class ViralityPredictor(PsychModel):
    """
    Predict viral potential of content.
    
    Based on research showing key drivers of virality:
    - Emotional arousal (especially high-arousal emotions)
    - Moral-emotional content
    - Social currency/novelty
    - Practical value
    - Identity signaling value
    """
    
    def __init__(self):
        super().__init__()
        
        # Emotional arousal multipliers (based on Berger & Milkman research)
        self.emotion_virality = {
            EmotionalValence.OUTRAGE: 2.5,
            EmotionalValence.AWE: 2.2,
            EmotionalValence.FEAR: 1.8,
            EmotionalValence.DISGUST: 1.6,
            EmotionalValence.POSITIVE: 1.4,
            EmotionalValence.NEGATIVE: 1.1,
            EmotionalValence.MIXED: 1.2,
            EmotionalValence.NEUTRAL: 0.6,
        }
        
        # Content type base rates
        self.content_base_rates = {
            ContentType.VIDEO: 1.5,
            ContentType.MEME: 1.8,
            ContentType.IMAGE: 1.3,
            ContentType.TEXT: 0.8,
            ContentType.NEWS: 1.0,
            ContentType.RUMOR: 1.4,
            ContentType.CONSPIRACY: 1.6,
        }
        
        # Moral-emotional multiplier
        self.moral_content_multiplier = 1.6
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Predict virality of content."""
        content_type = data.get("content_type", ContentType.TEXT)
        emotional_valence = data.get("emotional_valence", EmotionalValence.NEUTRAL)
        has_moral_content = data.get("moral_content", False)
        novelty = data.get("novelty_score", 0.5)
        practical_value = data.get("practical_value", 0.3)
        identity_signal = data.get("identity_signal_value", 0.3)
        
        # Handle enum or string input
        if isinstance(content_type, str):
            content_type = ContentType(content_type)
        if isinstance(emotional_valence, str):
            emotional_valence = EmotionalValence(emotional_valence)
        
        # Base viral score
        base_score = self.content_base_rates.get(content_type, 1.0)
        
        # Emotional multiplier
        emotion_mult = self.emotion_virality.get(emotional_valence, 1.0)
        
        # Moral-emotional boost
        moral_mult = self.moral_content_multiplier if has_moral_content else 1.0
        
        # Value multipliers
        novelty_mult = 0.8 + (novelty * 0.4)  # 0.8 to 1.2
        practical_mult = 0.9 + (practical_value * 0.2)  # 0.9 to 1.1
        identity_mult = 0.9 + (identity_signal * 0.3)  # 0.9 to 1.2
        
        # Combined viral score
        viral_score = (
            base_score * 
            emotion_mult * 
            moral_mult * 
            novelty_mult * 
            practical_mult * 
            identity_mult
        )
        
        # Normalize to 0-100 scale
        viral_index = min(viral_score * 20, 100)
        
        # Calculate share probability
        share_probability = 1 - math.exp(-viral_score * 0.1)
        
        result = {
            "viral_index": viral_index,
            "viral_score_raw": viral_score,
            "share_probability": share_probability,
            "primary_driver": self._identify_primary_driver(emotion_mult, novelty, identity_signal),
            "factors": {
                "base_score": base_score,
                "emotion_multiplier": emotion_mult,
                "moral_multiplier": moral_mult,
                "novelty_multiplier": novelty_mult,
                "practical_multiplier": practical_mult,
                "identity_multiplier": identity_mult,
            },
            "prediction": self._interpret_viral_index(viral_index),
            "optimization_suggestions": self._get_optimization_suggestions(data),
        }
        
        self._record_analysis(result)
        return result
    
    def _identify_primary_driver(
        self, emotion: float, novelty: float, identity: float
    ) -> str:
        """Identify the primary virality driver."""
        drivers = {
            "emotional_arousal": emotion,
            "novelty": novelty,
            "identity_signaling": identity,
        }
        return max(drivers, key=drivers.get)
    
    def _interpret_viral_index(self, index: float) -> str:
        """Interpret viral index."""
        if index >= 80:
            return "Highly viral - expect rapid, widespread sharing"
        elif index >= 60:
            return "Viral potential - likely to spread significantly"
        elif index >= 40:
            return "Moderate potential - may gain some traction"
        elif index >= 20:
            return "Low potential - limited organic spread expected"
        else:
            return "Unlikely to spread - lacks viral characteristics"
    
    def _get_optimization_suggestions(self, data: Dict[str, Any]) -> List[str]:
        """Suggest ways to increase virality."""
        suggestions = []
        
        if data.get("emotional_valence") == EmotionalValence.NEUTRAL:
            suggestions.append("Add emotional content - neutral content rarely goes viral")
        
        if not data.get("moral_content"):
            suggestions.append("Include moral dimension - moral-emotional content shares 20% more")
        
        if data.get("novelty_score", 0.5) < 0.5:
            suggestions.append("Increase novelty - surprising content spreads further")
        
        if data.get("content_type") == ContentType.TEXT:
            suggestions.append("Consider visual format - images and video spread more")
        
        return suggestions if suggestions else ["Content already optimized for virality"]


class CascadeSimulator(PsychModel):
    """
    Simulate information cascade through a network.
    
    Models how information spreads based on network structure
    and individual decision thresholds.
    """
    
    def __init__(self):
        super().__init__()
        self.default_network_size = 1000
        self.default_avg_connections = 10
        self.default_adoption_threshold = 0.3
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate cascade spread."""
        network_size = data.get("network_size", self.default_network_size)
        initial_adopters = data.get("initial_adopters", 5)
        adoption_threshold = data.get("adoption_threshold", self.default_adoption_threshold)
        avg_connections = data.get("avg_connections", self.default_avg_connections)
        max_steps = data.get("max_steps", 50)
        viral_content_boost = data.get("viral_content_boost", 1.0)
        
        # Initialize network (simplified simulation)
        adopted = set(range(initial_adopters))
        not_adopted = set(range(initial_adopters, network_size))
        
        cascade_history = [{"step": 0, "adopters": len(adopted)}]
        
        # Simulate cascade
        for step in range(1, max_steps + 1):
            new_adopters = set()
            
            for node in not_adopted:
                # Calculate exposure (simplified - random connections)
                num_adopted_neighbors = int(
                    avg_connections * (len(adopted) / network_size) * 
                    random.uniform(0.5, 1.5)
                )
                
                exposure_ratio = num_adopted_neighbors / avg_connections
                
                # Apply viral boost
                adjusted_threshold = adoption_threshold / viral_content_boost
                
                if exposure_ratio >= adjusted_threshold:
                    new_adopters.add(node)
            
            if not new_adopters:
                break
            
            adopted.update(new_adopters)
            not_adopted -= new_adopters
            
            cascade_history.append({
                "step": step,
                "adopters": len(adopted),
                "new_this_step": len(new_adopters),
            })
        
        # Calculate cascade metrics
        final_adoption_rate = len(adopted) / network_size
        cascade_size = len(adopted)
        cascade_depth = len(cascade_history)
        peak_growth = max(h.get("new_this_step", 0) for h in cascade_history)
        
        result = {
            "cascade_size": cascade_size,
            "adoption_rate": final_adoption_rate,
            "cascade_depth": cascade_depth,
            "peak_growth_rate": peak_growth,
            "cascade_type": self._classify_cascade(final_adoption_rate, cascade_depth),
            "history_sample": cascade_history[:10],
            "tipping_point_reached": final_adoption_rate > 0.15,
            "critical_mass_threshold": adoption_threshold,
        }
        
        self._record_analysis(result)
        return result
    
    def _classify_cascade(self, adoption_rate: float, depth: int) -> str:
        """Classify the type of cascade."""
        if adoption_rate > 0.5 and depth < 10:
            return "explosive"
        elif adoption_rate > 0.3:
            return "successful"
        elif adoption_rate > 0.1:
            return "moderate"
        elif depth > 5:
            return "slow_burn"
        else:
            return "failed"


class EchoChamberDynamics(PsychModel):
    """
    Model echo chamber formation and effects on information spread.
    
    Echo chambers accelerate spread within groups but limit 
    cross-group transmission.
    """
    
    def __init__(self):
        super().__init__()
        self.polarization_effect = 1.5  # Boost within echo chamber
        self.bridge_penalty = 0.2  # Penalty for cross-chamber spread
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze echo chamber effects."""
        chamber_size = data.get("chamber_size", 1000)
        chamber_density = data.get("internal_connection_density", 0.8)
        external_bridges = data.get("external_bridge_ratio", 0.05)
        content_alignment = data.get("ideological_alignment", 0.9)
        
        # Internal spread rate
        internal_spread_rate = chamber_density * content_alignment * self.polarization_effect
        
        # External spread (breaking out of echo chamber)
        external_spread_rate = external_bridges * (1 - content_alignment) * self.bridge_penalty
        
        # Echo chamber amplification
        amplification_factor = internal_spread_rate / max(external_spread_rate, 0.01)
        
        # Belief reinforcement
        belief_reinforcement = min(chamber_density * content_alignment * 1.5, 1.0)
        
        # Exposure diversity
        diversity_score = external_bridges * (1 - content_alignment)
        
        result = {
            "internal_spread_rate": internal_spread_rate,
            "external_spread_rate": external_spread_rate,
            "amplification_factor": amplification_factor,
            "belief_reinforcement": belief_reinforcement,
            "exposure_diversity": diversity_score,
            "echo_chamber_strength": self._classify_strength(amplification_factor),
            "breakout_probability": min(external_spread_rate * 10, 1.0),
            "radicalization_risk": self._assess_radicalization_risk(
                belief_reinforcement, diversity_score
            ),
            "recommendations": self._get_recommendations(diversity_score, external_bridges),
        }
        
        self._record_analysis(result)
        return result
    
    def _classify_strength(self, amplification: float) -> str:
        """Classify echo chamber strength."""
        if amplification > 50:
            return "Extreme - almost no external information"
        elif amplification > 20:
            return "Strong - significant filtering"
        elif amplification > 5:
            return "Moderate - some filtering"
        else:
            return "Weak - relatively open"
    
    def _assess_radicalization_risk(
        self, reinforcement: float, diversity: float
    ) -> str:
        """Assess radicalization risk."""
        risk = reinforcement * (1 - diversity)
        if risk > 0.8:
            return "High"
        elif risk > 0.5:
            return "Moderate"
        else:
            return "Low"
    
    def _get_recommendations(
        self, diversity: float, bridges: float
    ) -> List[str]:
        """Recommendations for healthier information environment."""
        recs = []
        
        if diversity < 0.2:
            recs.append("Increase exposure to diverse viewpoints")
        
        if bridges < 0.1:
            recs.append("Build more connections outside primary network")
        
        recs.append("Actively seek out challenging perspectives")
        recs.append("Follow sources with different viewpoints")
        
        return recs


class SocialProofCascade(PsychModel):
    """
    Model social proof effects on sharing behavior.
    
    People are more likely to share content that others have already shared.
    This creates rich-get-richer dynamics.
    """
    
    def __init__(self):
        super().__init__()
        # Social proof sensitivity varies by platform
        self.platform_sensitivity = {
            "twitter": 1.2,
            "facebook": 1.0,
            "instagram": 1.3,
            "tiktok": 1.5,
            "reddit": 0.8,  # More contrarian
            "youtube": 1.1,
        }
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze social proof effects on sharing."""
        current_shares = data.get("current_shares", 0)
        platform = data.get("platform", "twitter")
        content_quality = data.get("quality_score", 0.5)
        time_since_post_hours = data.get("hours_since_post", 1)
        
        # Base share probability from quality
        base_prob = content_quality * 0.1
        
        # Social proof multiplier (logarithmic to prevent runaway)
        if current_shares > 0:
            social_proof_mult = 1 + (math.log10(current_shares + 1) * 0.3)
        else:
            social_proof_mult = 0.5  # Penalty for no shares
        
        # Platform sensitivity
        platform_mult = self.platform_sensitivity.get(platform, 1.0)
        
        # Time decay
        time_decay = math.exp(-0.05 * time_since_post_hours)
        
        # Final share probability
        share_prob = min(base_prob * social_proof_mult * platform_mult * time_decay, 0.95)
        
        # Expected additional shares in next hour
        audience_reached = data.get("audience_size", 10000)
        expected_new_shares = int(audience_reached * share_prob * 0.01)
        
        result = {
            "share_probability": share_prob,
            "social_proof_multiplier": social_proof_mult,
            "expected_new_shares_1h": expected_new_shares,
            "critical_mass_threshold": self._calculate_critical_mass(platform),
            "is_past_critical_mass": current_shares > self._calculate_critical_mass(platform),
            "time_decay_factor": time_decay,
            "viral_trajectory": self._predict_trajectory(current_shares, expected_new_shares),
        }
        
        self._record_analysis(result)
        return result
    
    def _calculate_critical_mass(self, platform: str) -> int:
        """Calculate critical mass threshold for platform."""
        thresholds = {
            "twitter": 100,
            "facebook": 50,
            "instagram": 200,
            "tiktok": 1000,
            "reddit": 50,
            "youtube": 500,
        }
        return thresholds.get(platform, 100)
    
    def _predict_trajectory(self, current: int, expected_new: int) -> str:
        """Predict viral trajectory."""
        if expected_new == 0:
            return "stalled"
        
        growth_rate = expected_new / max(current, 1)
        
        if growth_rate > 0.5:
            return "exponential"
        elif growth_rate > 0.1:
            return "growing"
        elif growth_rate > 0.01:
            return "steady"
        else:
            return "declining"
