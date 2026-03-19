"""
Intermittent Reinforcement and Conditioning Models.

Based on operant conditioning principles used in 
manipulation and behavior modification.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum
import random


class ReinforcementSchedule(Enum):
    """Types of reinforcement schedules."""
    CONTINUOUS = "continuous"
    FIXED_RATIO = "fixed_ratio"
    VARIABLE_RATIO = "variable_ratio"
    FIXED_INTERVAL = "fixed_interval"
    VARIABLE_INTERVAL = "variable_interval"


class ReinforcementType(Enum):
    """Types of reinforcement."""
    POSITIVE = "positive"  # Add something desirable
    NEGATIVE = "negative"  # Remove something aversive
    PUNISHMENT = "punishment"  # Add something aversive
    EXTINCTION = "extinction"  # Remove reinforcement


@dataclass
class ReinforcementEvent:
    """A single reinforcement event."""
    event_type: ReinforcementType
    intensity: float  # 0-1
    timing: int  # Trial number
    response: str


class IntermittentReinforcement:
    """
    Models intermittent reinforcement for behavior persistence.
    
    Variable schedules create behavior highly resistant to extinction,
    used in gambling, social media, and manipulation.
    """
    
    def __init__(self, rate: float = 0.3):
        """
        Initialize with reinforcement rate.
        
        Args:
            rate: Probability of reinforcement (0-1)
        """
        self.rate = rate
        self.trial_count = 0
        self.reinforcement_count = 0
        self.history: List[bool] = []
    
    def attempt(self) -> bool:
        """
        Make an attempt and get probabilistic reinforcement.
        
        Returns:
            True if reinforced, False otherwise
        """
        self.trial_count += 1
        reinforced = random.random() < self.rate
        self.history.append(reinforced)
        if reinforced:
            self.reinforcement_count += 1
        return reinforced
    
    def actual_rate(self) -> float:
        """Calculate actual reinforcement rate."""
        if self.trial_count == 0:
            return 0.0
        return self.reinforcement_count / self.trial_count
    
    def extinction_resistance(self) -> float:
        """
        Calculate resistance to extinction.
        
        Lower rates create MORE resistance (counterintuitive but true).
        """
        if self.rate >= 1.0:
            return 0.1  # Continuous reinforcement = easy to extinguish
        elif self.rate >= 0.5:
            return 0.4
        elif self.rate >= 0.3:
            return 0.7  # Sweet spot for addiction
        elif self.rate >= 0.1:
            return 0.9  # Very resistant
        else:
            return 0.5  # Too rare to establish
    
    def predict_persistence(self, without_reinforcement_trials: int) -> float:
        """Predict behavior persistence without reinforcement."""
        resistance = self.extinction_resistance()
        decay = (1 - resistance) * 0.1
        return max(0.0, 1.0 - (decay * without_reinforcement_trials))


class VariableRatioSchedule:
    """
    Variable ratio reinforcement schedule.
    
    The most addictive schedule - reinforcement after unpredictable
    number of responses. Used in slot machines, social media likes.
    """
    
    def __init__(self, average_ratio: int = 5):
        """
        Initialize with average responses needed for reinforcement.
        
        Args:
            average_ratio: Average responses per reinforcement
        """
        self.average_ratio = average_ratio
        self.responses_since_last = 0
        self.next_reinforcement = self._calculate_next()
        self.total_responses = 0
        self.total_reinforcements = 0
    
    def _calculate_next(self) -> int:
        """Calculate next reinforcement point."""
        # Exponential distribution around average
        return max(1, int(random.expovariate(1 / self.average_ratio)))
    
    def respond(self) -> bool:
        """
        Make a response.
        
        Returns:
            True if reinforced
        """
        self.total_responses += 1
        self.responses_since_last += 1
        
        if self.responses_since_last >= self.next_reinforcement:
            self.total_reinforcements += 1
            self.responses_since_last = 0
            self.next_reinforcement = self._calculate_next()
            return True
        return False
    
    def addiction_potential(self) -> float:
        """Calculate addiction potential of this schedule."""
        # Variable ratio with average 3-10 is most addictive
        if 3 <= self.average_ratio <= 10:
            return 0.9
        elif self.average_ratio < 3:
            return 0.6  # Too frequent
        else:
            return max(0.3, 0.9 - (self.average_ratio - 10) * 0.05)


class ConditioningModel:
    """
    General conditioning model for behavior modification.
    
    Tracks associations between stimuli, behaviors, and outcomes.
    """
    
    def __init__(self):
        self.associations: Dict[str, Dict[str, float]] = {}
        self.behavior_strengths: Dict[str, float] = {}
    
    def associate(
        self,
        stimulus: str,
        behavior: str,
        outcome_valence: float
    ) -> None:
        """
        Create/strengthen association between stimulus and behavior.
        
        Args:
            stimulus: Triggering stimulus
            behavior: Resulting behavior
            outcome_valence: -1 to 1 (negative to positive outcome)
        """
        if stimulus not in self.associations:
            self.associations[stimulus] = {}
        
        current = self.associations[stimulus].get(behavior, 0.0)
        # Learning rate of 0.1
        new_strength = current + 0.1 * (outcome_valence - current)
        self.associations[stimulus][behavior] = new_strength
        
        # Update overall behavior strength
        self.behavior_strengths[behavior] = self.behavior_strengths.get(behavior, 0.5)
        self.behavior_strengths[behavior] += 0.05 * outcome_valence
        self.behavior_strengths[behavior] = max(0, min(1, self.behavior_strengths[behavior]))
    
    def predict_behavior(self, stimulus: str) -> Optional[str]:
        """Predict most likely behavior given stimulus."""
        if stimulus not in self.associations:
            return None
        
        behaviors = self.associations[stimulus]
        if not behaviors:
            return None
        
        return max(behaviors, key=behaviors.get)
    
    def behavior_probability(self, stimulus: str, behavior: str) -> float:
        """Get probability of specific behavior given stimulus."""
        if stimulus not in self.associations:
            return 0.0
        if behavior not in self.associations[stimulus]:
            return 0.0
        
        # Softmax-like normalization
        strengths = self.associations[stimulus]
        total = sum(max(0, s) for s in strengths.values())
        if total == 0:
            return 0.0
        
        return max(0, strengths[behavior]) / total
    
    def extinguish(self, stimulus: str, behavior: str, trials: int = 10) -> None:
        """Simulate extinction of conditioned response."""
        for _ in range(trials):
            if stimulus in self.associations and behavior in self.associations[stimulus]:
                self.associations[stimulus][behavior] *= 0.9


class TraumaticConditioning:
    """
    Models traumatic conditioning and its effects.
    
    Single-trial learning from traumatic events creates
    strong, persistent associations.
    """
    
    def __init__(self):
        self.traumatic_associations: Dict[str, float] = {}
        self.generalization_radius: float = 0.3
    
    def encode_trauma(
        self,
        stimulus: str,
        intensity: float
    ) -> None:
        """Encode a traumatic association."""
        # Traumatic learning is immediate and strong
        self.traumatic_associations[stimulus] = min(1.0, intensity)
    
    def trigger_response(self, stimulus: str) -> float:
        """Get trauma response intensity for stimulus."""
        if stimulus in self.traumatic_associations:
            return self.traumatic_associations[stimulus]
        
        # Check for generalization to similar stimuli
        for trauma_stimulus, intensity in self.traumatic_associations.items():
            # Simple similarity based on shared words
            trauma_words = set(trauma_stimulus.lower().split())
            stimulus_words = set(stimulus.lower().split())
            overlap = len(trauma_words & stimulus_words)
            if overlap > 0:
                similarity = overlap / max(len(trauma_words), len(stimulus_words))
                if similarity >= self.generalization_radius:
                    return intensity * similarity
        
        return 0.0
    
    def desensitize(
        self,
        stimulus: str,
        safe_exposures: int
    ) -> float:
        """Simulate gradual desensitization."""
        if stimulus not in self.traumatic_associations:
            return 0.0
        
        # Each safe exposure reduces intensity
        reduction_per_exposure = 0.05
        new_intensity = self.traumatic_associations[stimulus] - (safe_exposures * reduction_per_exposure)
        self.traumatic_associations[stimulus] = max(0.0, new_intensity)
        
        return self.traumatic_associations[stimulus]
