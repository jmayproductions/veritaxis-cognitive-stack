"""
Emotion Detection and Analysis.

Comprehensive emotion detection, emotional state modeling,
and affect analysis.
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

from ..core.base import PsychModel, PsychOutput, AnalysisDomain
from ..core.schemas import EmotionState, EmotionCategory


class EmotionIntensity(Enum):
    """Emotion intensity levels."""
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    EXTREME = "extreme"


class AffectQuadrant(Enum):
    """Russell's affect circumplex quadrants."""
    HIGH_AROUSAL_POSITIVE = "activated_pleasant"  # excited, happy
    HIGH_AROUSAL_NEGATIVE = "activated_unpleasant"  # angry, anxious
    LOW_AROUSAL_POSITIVE = "deactivated_pleasant"  # calm, relaxed
    LOW_AROUSAL_NEGATIVE = "deactivated_unpleasant"  # sad, depressed


@dataclass
class EmotionalProfile:
    """Complete emotional profile."""
    
    # Current state
    primary_emotion: EmotionCategory
    secondary_emotions: List[EmotionCategory]
    
    # Dimensional measures (0-1 scale)
    valence: float = 0.5  # Negative to positive
    arousal: float = 0.5  # Low to high activation
    dominance: float = 0.5  # Submissive to dominant
    
    # Emotional patterns
    emotional_variability: float = 0.5
    emotional_granularity: float = 0.5  # Ability to differentiate emotions
    
    # Regulation
    regulation_capacity: float = 0.5
    regulation_strategies: List[str] = field(default_factory=list)
    
    @property
    def affect_quadrant(self) -> AffectQuadrant:
        """Determine affect quadrant."""
        if self.arousal > 0.5:
            if self.valence > 0.5:
                return AffectQuadrant.HIGH_AROUSAL_POSITIVE
            else:
                return AffectQuadrant.HIGH_AROUSAL_NEGATIVE
        else:
            if self.valence > 0.5:
                return AffectQuadrant.LOW_AROUSAL_POSITIVE
            else:
                return AffectQuadrant.LOW_AROUSAL_NEGATIVE


# =============================================================================
# EMOTION LEXICON
# =============================================================================

EMOTION_LEXICON: Dict[EmotionCategory, Dict[str, Any]] = {
    EmotionCategory.JOY: {
        "words": ["happy", "joyful", "delighted", "pleased", "cheerful", "elated"],
        "valence": 0.9,
        "arousal": 0.7,
        "dominance": 0.7,
    },
    EmotionCategory.SADNESS: {
        "words": ["sad", "unhappy", "depressed", "miserable", "gloomy", "heartbroken"],
        "valence": 0.2,
        "arousal": 0.3,
        "dominance": 0.3,
    },
    EmotionCategory.ANGER: {
        "words": ["angry", "furious", "enraged", "irritated", "annoyed", "mad"],
        "valence": 0.2,
        "arousal": 0.8,
        "dominance": 0.7,
    },
    EmotionCategory.FEAR: {
        "words": ["afraid", "scared", "terrified", "anxious", "worried", "nervous"],
        "valence": 0.2,
        "arousal": 0.8,
        "dominance": 0.2,
    },
    EmotionCategory.DISGUST: {
        "words": ["disgusted", "repulsed", "revolted", "nauseated", "sick"],
        "valence": 0.2,
        "arousal": 0.5,
        "dominance": 0.5,
    },
    EmotionCategory.SURPRISE: {
        "words": ["surprised", "amazed", "astonished", "shocked", "startled"],
        "valence": 0.5,
        "arousal": 0.8,
        "dominance": 0.5,
    },
    EmotionCategory.TRUST: {
        "words": ["trusting", "confident", "secure", "safe", "assured"],
        "valence": 0.7,
        "arousal": 0.4,
        "dominance": 0.6,
    },
    EmotionCategory.ANTICIPATION: {
        "words": ["anticipating", "expecting", "hopeful", "eager", "excited"],
        "valence": 0.6,
        "arousal": 0.6,
        "dominance": 0.6,
    },
    EmotionCategory.ANXIETY: {
        "words": ["anxious", "worried", "tense", "uneasy", "apprehensive", "stressed"],
        "valence": 0.3,
        "arousal": 0.7,
        "dominance": 0.3,
    },
    EmotionCategory.SHAME: {
        "words": ["ashamed", "embarrassed", "humiliated", "mortified"],
        "valence": 0.2,
        "arousal": 0.5,
        "dominance": 0.2,
    },
    EmotionCategory.GUILT: {
        "words": ["guilty", "remorseful", "regretful", "sorry"],
        "valence": 0.3,
        "arousal": 0.4,
        "dominance": 0.3,
    },
    EmotionCategory.ENVY: {
        "words": ["envious", "jealous", "covetous", "resentful"],
        "valence": 0.3,
        "arousal": 0.5,
        "dominance": 0.4,
    },
    EmotionCategory.PRIDE: {
        "words": ["proud", "accomplished", "triumphant", "successful"],
        "valence": 0.8,
        "arousal": 0.6,
        "dominance": 0.8,
    },
    EmotionCategory.HOPE: {
        "words": ["hopeful", "optimistic", "encouraged", "inspired"],
        "valence": 0.7,
        "arousal": 0.5,
        "dominance": 0.6,
    },
    EmotionCategory.FRUSTRATION: {
        "words": ["frustrated", "exasperated", "aggravated", "stuck"],
        "valence": 0.3,
        "arousal": 0.6,
        "dominance": 0.4,
    },
    EmotionCategory.CONTEMPT: {
        "words": ["contemptuous", "scornful", "disdainful", "condescending"],
        "valence": 0.3,
        "arousal": 0.5,
        "dominance": 0.7,
    },
}


class EmotionAnalyzer(PsychModel):
    """
    Analyzes emotional states and patterns.
    """
    
    def __init__(self, sensitivity: float = 0.5):
        """
        Initialize emotion analyzer.
        
        Args:
            sensitivity: Detection sensitivity (0-1)
        """
        self.sensitivity = sensitivity
        self.lexicon = EMOTION_LEXICON
        self.profiles: List[EmotionalProfile] = []
        
    def analyze(self, input_data: Dict[str, Any]) -> PsychOutput:
        """Analyze emotions in input."""
        text = input_data.get("text", "")
        context = input_data.get("context", {})
        
        # Detect emotions
        emotions = self.detect_emotions(text)
        
        # Build profile
        profile = self.build_profile(emotions, context)
        
        # Convert to EmotionState objects
        emotion_states = [
            EmotionState(
                emotion=e["emotion"],
                intensity=e["intensity"],
                valence=e["valence"],
                arousal=e["arousal"],
                trigger=e.get("trigger", ""),
            )
            for e in emotions[:5]
        ]
        
        return PsychOutput(
            biases=[],
            emotions=emotion_states,
            behaviors=[],
            identity_markers=[],
            risk_factors=[
                "High emotional arousal detected"
            ] if profile.arousal > 0.7 else [],
            confidence=0.7,
            raw_output={
                "profile": {
                    "primary": profile.primary_emotion.value,
                    "valence": profile.valence,
                    "arousal": profile.arousal,
                    "quadrant": profile.affect_quadrant.value,
                },
                "all_emotions": emotions,
            }
        )
    
    def detect_emotions(self, text: str) -> List[Dict[str, Any]]:
        """
        Detect emotions in text.
        
        Args:
            text: Text to analyze
            
        Returns:
            List of detected emotions with metadata
        """
        text_lower = text.lower()
        detected = []
        
        for emotion_cat, emotion_info in self.lexicon.items():
            words = emotion_info["words"]
            matches = sum(1 for w in words if w in text_lower)
            
            if matches > 0:
                intensity = min(matches / len(words) * 2, 1.0)
                
                # Adjust for sensitivity
                if intensity >= (1 - self.sensitivity) * 0.5:
                    detected.append({
                        "emotion": emotion_cat,
                        "intensity": intensity,
                        "valence": emotion_info["valence"],
                        "arousal": emotion_info["arousal"],
                        "dominance": emotion_info["dominance"],
                        "word_count": matches,
                    })
        
        # Sort by intensity
        detected.sort(key=lambda x: x["intensity"], reverse=True)
        
        return detected
    
    def build_profile(
        self,
        detected_emotions: List[Dict[str, Any]],
        context: Dict[str, Any]
    ) -> EmotionalProfile:
        """Build emotional profile from detections."""
        if not detected_emotions:
            profile = EmotionalProfile(
                primary_emotion=EmotionCategory.NEUTRAL,
                secondary_emotions=[],
                valence=0.5,
                arousal=0.5,
            )
        else:
            primary = detected_emotions[0]
            secondary = [e["emotion"] for e in detected_emotions[1:4]]
            
            # Calculate aggregate dimensions
            valence = sum(e["valence"] * e["intensity"] for e in detected_emotions) / \
                     sum(e["intensity"] for e in detected_emotions)
            arousal = sum(e["arousal"] * e["intensity"] for e in detected_emotions) / \
                     sum(e["intensity"] for e in detected_emotions)
            
            profile = EmotionalProfile(
                primary_emotion=primary["emotion"],
                secondary_emotions=secondary,
                valence=valence,
                arousal=arousal,
                dominance=primary.get("dominance", 0.5),
                emotional_variability=context.get("variability", 0.5),
                emotional_granularity=context.get("granularity", 0.5),
                regulation_capacity=context.get("regulation", 0.5),
            )
        
        self.profiles.append(profile)
        return profile
    
    def analyze_emotional_trajectory(
        self,
        texts: List[str]
    ) -> Dict[str, Any]:
        """
        Analyze emotional trajectory over multiple texts.
        """
        trajectory = []
        
        for text in texts:
            emotions = self.detect_emotions(text)
            if emotions:
                trajectory.append({
                    "primary": emotions[0]["emotion"].value,
                    "valence": emotions[0]["valence"],
                    "arousal": emotions[0]["arousal"],
                    "intensity": emotions[0]["intensity"],
                })
            else:
                trajectory.append({
                    "primary": "neutral",
                    "valence": 0.5,
                    "arousal": 0.5,
                    "intensity": 0.0,
                })
        
        # Calculate trends
        if len(trajectory) >= 2:
            valence_trend = trajectory[-1]["valence"] - trajectory[0]["valence"]
            arousal_trend = trajectory[-1]["arousal"] - trajectory[0]["arousal"]
        else:
            valence_trend = 0
            arousal_trend = 0
        
        return {
            "trajectory": trajectory,
            "valence_trend": valence_trend,
            "arousal_trend": arousal_trend,
            "trend_interpretation": self._interpret_trend(valence_trend, arousal_trend),
            "emotional_stability": self._calculate_stability(trajectory),
        }
    
    def _interpret_trend(
        self,
        valence_trend: float,
        arousal_trend: float
    ) -> str:
        """Interpret emotional trends."""
        if valence_trend > 0.2 and arousal_trend > 0.2:
            return "Increasing positive activation (enthusiasm building)"
        elif valence_trend > 0.2 and arousal_trend < -0.2:
            return "Moving toward calm positivity (settling)"
        elif valence_trend < -0.2 and arousal_trend > 0.2:
            return "Increasing negative activation (agitation building)"
        elif valence_trend < -0.2 and arousal_trend < -0.2:
            return "Moving toward low-energy negativity (withdrawal)"
        else:
            return "Emotionally stable"
    
    def _calculate_stability(
        self,
        trajectory: List[Dict[str, Any]]
    ) -> float:
        """Calculate emotional stability from trajectory."""
        if len(trajectory) < 2:
            return 0.5
        
        # Calculate variance in valence
        valences = [t["valence"] for t in trajectory]
        mean_valence = sum(valences) / len(valences)
        variance = sum((v - mean_valence) ** 2 for v in valences) / len(valences)
        
        # Convert to stability (lower variance = higher stability)
        stability = max(0, 1 - variance * 4)
        
        return stability
    
    def detect_emotional_triggers(
        self,
        text: str,
        emotion: EmotionCategory
    ) -> List[str]:
        """
        Identify potential triggers for a specific emotion.
        """
        triggers = []
        words = text.lower().split()
        
        # Look for words preceding emotion indicators
        emotion_words = self.lexicon.get(emotion, {}).get("words", [])
        
        for i, word in enumerate(words):
            if any(ew in word for ew in emotion_words):
                # Get preceding context
                start = max(0, i - 5)
                context = " ".join(words[start:i])
                if context:
                    triggers.append(context)
        
        return triggers[:5]
    
    def suggest_regulation_strategies(
        self,
        profile: EmotionalProfile
    ) -> List[str]:
        """
        Suggest emotion regulation strategies based on profile.
        """
        strategies = []
        
        # Based on quadrant
        quadrant = profile.affect_quadrant
        
        if quadrant == AffectQuadrant.HIGH_AROUSAL_NEGATIVE:
            strategies.extend([
                "Deep breathing exercises to reduce arousal",
                "Physical activity to discharge energy",
                "Cognitive reframing of the situation",
            ])
        elif quadrant == AffectQuadrant.LOW_AROUSAL_NEGATIVE:
            strategies.extend([
                "Behavioral activation - engage in activities",
                "Social connection with supportive people",
                "Savoring positive memories",
            ])
        elif quadrant == AffectQuadrant.HIGH_AROUSAL_POSITIVE:
            strategies.extend([
                "Savor the positive experience",
                "Share the experience with others",
                "Channel energy productively",
            ])
        else:  # Low arousal positive
            strategies.extend([
                "Maintain the calm state",
                "Practice gratitude",
                "Engage in mindfulness",
            ])
        
        # Based on regulation capacity
        if profile.regulation_capacity < 0.4:
            strategies.insert(0, "Consider professional support for emotional skills")
        
        return strategies[:5]
    
    def train(self, examples: List[Dict[str, Any]]) -> None:
        """Train on emotion examples."""
        pass
    
    def export(self) -> Dict[str, Any]:
        """Export analyzer configuration."""
        return {
            "type": "emotion_analyzer",
            "sensitivity": self.sensitivity,
            "profile_count": len(self.profiles),
        }
    
    def reset(self) -> None:
        """Reset analyzer state."""
        self.profiles = []
