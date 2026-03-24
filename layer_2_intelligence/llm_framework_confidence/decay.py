"""
Confidence Decay - Time Is A Weapon
====================================

Prevents stale certainty. Different domains decay differently.
"""

from dataclasses import dataclass
from typing import Dict, Optional
import math
import time
from pathlib import Path
import sys

from .envelope import ConfidenceEnvelope

# Setup path for core exceptions
_core_path = Path(__file__).parent.parent / "core"
sys.path.insert(0, str(_core_path))
from exceptions import RangeViolationError


@dataclass
class DecayProfile:
    """Decay profile for a domain."""
    half_life_hours: float
    min_confidence: float = 0.1
    affects_temporal_only: bool = False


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
    "mathematics": DecayProfile(half_life_hours=float('inf')),
    "formal_logic": DecayProfile(half_life_hours=float('inf')),
    "physics_laws": DecayProfile(half_life_hours=float('inf')),
}


class ConfidenceDecay:
    """Applies time-based decay to confidence envelopes."""
    
    def __init__(self, default_half_life_hours: float = 168.0):
        """
        Initialize ConfidenceDecay.
        
        HARDENING (Phase 2):
        - Validates half_life is positive (CONF-004)
        """
        # CONF-004: Validate half-life is positive or infinity
        if default_half_life_hours != float('inf') and default_half_life_hours <= 0:
            raise RangeViolationError(
                message=f"default_half_life_hours must be positive or infinity, got {default_half_life_hours}",
                error_code="INVALID_HALF_LIFE",
                module="confidence",
                context={"value": default_half_life_hours}
            )
        
        self.default_half_life = default_half_life_hours
        self.profiles = DECAY_PROFILES.copy()
    
    def add_profile(self, domain: str, profile: DecayProfile) -> None:
        """Add a custom decay profile."""
        self.profiles[domain] = profile
    
    def get_profile(self, domain: str) -> DecayProfile:
        """Get decay profile for domain."""
        return self.profiles.get(domain, DecayProfile(half_life_hours=self.default_half_life))
    
    def compute_decay_factor(
        self,
        elapsed_hours: float,
        half_life_hours: float
    ) -> float:
        """Compute decay factor (0-1)."""
        if half_life_hours == float('inf') or half_life_hours <= 0:
            return 1.0
        
        # Exponential decay: factor = 2^(-t/half_life)
        factor = math.pow(2, -elapsed_hours / half_life_hours)
        return max(0.0, min(1.0, factor))
    
    def apply(
        self,
        envelope: ConfidenceEnvelope,
        elapsed_hours: float,
        domain: str = "general"
    ) -> ConfidenceEnvelope:
        """Apply decay to envelope based on elapsed time."""
        profile = self.get_profile(domain)
        factor = self.compute_decay_factor(elapsed_hours, profile.half_life_hours)
        
        if profile.affects_temporal_only:
            # Only decay temporal relevance
            envelope.temporal_relevance *= factor
            envelope.temporal_relevance = max(profile.min_confidence, envelope.temporal_relevance)
        else:
            # Decay all confidence components
            envelope.epistemic_uncertainty *= factor
            envelope.data_quality *= factor
            envelope.temporal_relevance *= factor
            
            # Apply minimum floor
            envelope.epistemic_uncertainty = max(profile.min_confidence, envelope.epistemic_uncertainty)
            envelope.data_quality = max(profile.min_confidence, envelope.data_quality)
            envelope.temporal_relevance = max(profile.min_confidence, envelope.temporal_relevance)
        
        # Add decay note
        envelope.add_note("decay_applied", {
            "elapsed_hours": elapsed_hours,
            "domain": domain,
            "factor": factor,
        })
        
        return envelope
    
    def apply_from_timestamp(
        self,
        envelope: ConfidenceEnvelope,
        original_timestamp: float,
        domain: str = "general"
    ) -> ConfidenceEnvelope:
        """Apply decay based on timestamp difference."""
        current = time.time()
        elapsed_seconds = current - original_timestamp
        elapsed_hours = elapsed_seconds / 3600.0
        return self.apply(envelope, elapsed_hours, domain)


def create_decay_engine(default_half_life: float = 168.0) -> ConfidenceDecay:
    """Factory function."""
    return ConfidenceDecay(default_half_life_hours=default_half_life)


def apply_decay(
    envelope: ConfidenceEnvelope,
    elapsed_hours: float,
    domain: str = "general"
) -> ConfidenceEnvelope:
    """Convenience function to apply decay."""
    return create_decay_engine().apply(envelope, elapsed_hours, domain)
