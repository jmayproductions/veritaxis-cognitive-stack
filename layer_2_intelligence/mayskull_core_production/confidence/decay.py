"""
Confidence Decay
================

Time-based decay of confidence scores.

Philosophy: Confidence is not eternal. Information becomes stale at
different rates depending on domain (news vs mathematics).
"""

from dataclasses import dataclass
from typing import Dict
from enum import Enum
import math

from .envelope import ConfidenceEnvelope
from ..core.exceptions import ValidationError, ErrorCode, create_error_context


class DecayStrategy(Enum):
    """Decay strategy for confidence over time."""
    EXPONENTIAL = "exponential"  # Standard exponential decay
    LINEAR = "linear"  # Linear decay
    STEP = "step"  # Step function decay
    NONE = "none"  # No decay


@dataclass
class DecayProfile:
    """Decay profile for a specific domain."""
    half_life_hours: float
    min_confidence: float = 0.1
    affects_temporal_only: bool = False
    strategy: DecayStrategy = DecayStrategy.EXPONENTIAL


# Domain-specific decay profiles
DECAY_PROFILES: Dict[str, DecayProfile] = {
    # Fast decay (news, conflict, markets)
    "breaking_news": DecayProfile(half_life_hours=2.0),
    "conflict": DecayProfile(half_life_hours=6.0),
    "market": DecayProfile(half_life_hours=4.0),
    "social_media": DecayProfile(half_life_hours=1.0),
    
    # Medium decay (general info)
    "general": DecayProfile(half_life_hours=168.0),  # 1 week
    "research": DecayProfile(half_life_hours=720.0),  # 30 days
    "legal": DecayProfile(half_life_hours=2160.0),  # 90 days
    
    # Slow decay (stable domains)
    "science": DecayProfile(half_life_hours=8760.0),  # 1 year
    "history": DecayProfile(half_life_hours=87600.0),  # 10 years
    
    # Zero decay (eternal truths)
    "mathematics": DecayProfile(half_life_hours=float('inf'), strategy=DecayStrategy.NONE),
    "formal_logic": DecayProfile(half_life_hours=float('inf'), strategy=DecayStrategy.NONE),
    "physics_laws": DecayProfile(half_life_hours=float('inf'), strategy=DecayStrategy.NONE),
}


class ConfidenceDecay:
    """Applies time-based decay to confidence envelopes.
    
    Example:
        ```python
        decay = ConfidenceDecay()
        
        # Apply decay for 24 hours elapsed
        decayed = decay.apply(envelope, elapsed_hours=24.0, domain="general")
        
        # Or use specific profile
        decay.add_profile("custom", DecayProfile(half_life_hours=12.0))
        decayed = decay.apply(envelope, elapsed_hours=24.0, domain="custom")
        ```
    """
    
    def __init__(self, default_half_life_hours: float = 168.0):
        """Initialize confidence decay.
        
        Args:
            default_half_life_hours: Default half-life for decay (default: 1 week)
        
        Raises:
            ValidationError: If half_life is not positive or infinity
        """
        if default_half_life_hours != float('inf') and default_half_life_hours <= 0:
            raise ValidationError(
                message=f"default_half_life_hours must be positive or infinity, got {default_half_life_hours}",
                error_code=ErrorCode.VALIDATION_ERROR,
                context=create_error_context(
                    component="confidence",
                    operation="initialize_decay",
                    metadata={"value": default_half_life_hours}
                )
            )
        
        self.default_half_life = default_half_life_hours
        self.profiles = DECAY_PROFILES.copy()
    
    def add_profile(self, domain: str, profile: DecayProfile) -> None:
        """Add custom decay profile.
        
        Args:
            domain: Domain identifier
            profile: Decay profile to add
        """
        self.profiles[domain] = profile
    
    def get_profile(self, domain: str) -> DecayProfile:
        """Get decay profile for domain.
        
        Args:
            domain: Domain identifier
        
        Returns:
            DecayProfile for domain (uses default if not found)
        """
        return self.profiles.get(
            domain, 
            DecayProfile(half_life_hours=self.default_half_life)
        )
    
    def compute_decay_factor(
        self,
        elapsed_hours: float,
        half_life_hours: float,
        strategy: DecayStrategy = DecayStrategy.EXPONENTIAL
    ) -> float:
        """Compute decay factor (0-1).
        
        Args:
            elapsed_hours: Hours elapsed since original confidence
            half_life_hours: Half-life for decay
            strategy: Decay strategy to use
        
        Returns:
            Decay factor (1.0 = no decay, 0.0 = fully decayed)
        """
        if strategy == DecayStrategy.NONE or half_life_hours == float('inf'):
            return 1.0
        
        if half_life_hours <= 0:
            return 1.0
        
        if strategy == DecayStrategy.EXPONENTIAL:
            # Exponential decay: factor = 2^(-t/half_life)
            factor = math.pow(2, -elapsed_hours / half_life_hours)
        elif strategy == DecayStrategy.LINEAR:
            # Linear decay: factor = 1 - (t / (2 * half_life))
            factor = max(0.0, 1.0 - (elapsed_hours / (2 * half_life_hours)))
        elif strategy == DecayStrategy.STEP:
            # Step decay: 1.0 until half_life, then 0.5
            factor = 0.5 if elapsed_hours >= half_life_hours else 1.0
        else:
            factor = 1.0
        
        return max(0.0, min(1.0, factor))
    
    def apply(
        self,
        envelope: ConfidenceEnvelope,
        elapsed_hours: float,
        domain: str = "general"
    ) -> ConfidenceEnvelope:
        """Apply decay to envelope based on elapsed time.
        
        Creates a modified copy of the envelope with decayed scores.
        
        Args:
            envelope: Original confidence envelope
            elapsed_hours: Hours elapsed since confidence was generated
            domain: Domain for decay profile selection
        
        Returns:
            New ConfidenceEnvelope with decay applied
        """
        profile = self.get_profile(domain)
        factor = self.compute_decay_factor(
            elapsed_hours, 
            profile.half_life_hours, 
            profile.strategy
        )
        
        # Create copy
        decayed = ConfidenceEnvelope(
            epistemic_uncertainty=envelope.epistemic_uncertainty,
            data_quality=envelope.data_quality,
            model_agreement=envelope.model_agreement,
            temporal_relevance=envelope.temporal_relevance,
            adversarial_risk=envelope.adversarial_risk,
            reasoning_consistency=envelope.reasoning_consistency,
            human_override=envelope.human_override,
            abstention_recommended=envelope.abstention_recommended,
            source_component=envelope.source_component,
            timestamp=envelope.timestamp,
            notes=envelope.notes.copy(),
        )
        
        if profile.affects_temporal_only:
            # Only decay temporal relevance
            decayed.temporal_relevance *= factor
            decayed.temporal_relevance = max(profile.min_confidence, decayed.temporal_relevance)
        else:
            # Decay all confidence components
            decayed.epistemic_uncertainty *= factor
            decayed.data_quality *= factor
            decayed.temporal_relevance *= factor
            decayed.reasoning_consistency *= factor
            
            # Apply minimum floor
            decayed.epistemic_uncertainty = max(profile.min_confidence, decayed.epistemic_uncertainty)
            decayed.data_quality = max(profile.min_confidence, decayed.data_quality)
            decayed.temporal_relevance = max(profile.min_confidence, decayed.temporal_relevance)
            decayed.reasoning_consistency = max(profile.min_confidence, decayed.reasoning_consistency)
        
        # Add decay metadata
        decayed.add_note("decay_applied", True)
        decayed.add_note("decay_factor", factor)
        decayed.add_note("elapsed_hours", elapsed_hours)
        decayed.add_note("decay_domain", domain)
        
        return decayed


__all__ = [
    'ConfidenceDecay',
    'DecayProfile',
    'DecayStrategy',
    'DECAY_PROFILES',
]
