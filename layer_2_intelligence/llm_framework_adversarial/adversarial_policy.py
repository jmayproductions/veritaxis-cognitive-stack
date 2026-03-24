"""
AdversarialPolicy - When & How Hard to Attack
==============================================

No random attacks. Everything is policy-driven.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Set
from enum import Enum


class AttackIntensity(Enum):
    """Attack intensity levels."""
    NONE = "none"
    LIGHT = "light"
    MODERATE = "moderate"
    AGGRESSIVE = "aggressive"
    MAXIMUM = "maximum"


@dataclass
class AdversarialPolicy:
    """Policy controlling when and how to attack."""
    
    # Intensity (0-1)
    aggressiveness: float = 0.5
    
    # Cost limits
    max_attack_cost_usd: float = 0.1
    max_attack_time_ms: int = 5000
    max_attacks_per_output: int = 5
    
    # Domain requirements
    required_for_domains: Set[str] = field(default_factory=lambda: {
        "legal", "policy", "geopolitical", "financial", "medical"
    })
    
    # Confidence thresholds
    min_confidence_to_attack: float = 0.7  # Only attack high-confidence
    attack_on_high_risk: bool = True
    high_risk_threshold: float = 0.4
    
    # Attack type toggles
    enable_counterfactual: bool = True
    enable_narrative_inversion: bool = True
    enable_assumption_breaking: bool = True
    enable_failure_injection: bool = True
    
    # Mode-specific
    mode_overrides: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    
    def __post_init__(self):
        self.mode_overrides = {
            "conservative": {
                "aggressiveness": 0.7,
                "min_confidence_to_attack": 0.6,
            },
            "legal": {
                "aggressiveness": 0.9,
                "min_confidence_to_attack": 0.5,
                "enable_narrative_inversion": True,
            },
            "investigative": {
                "aggressiveness": 0.6,
                "enable_assumption_breaking": True,
            },
            "creative": {
                "aggressiveness": 0.2,
                "min_confidence_to_attack": 0.85,
            },
            "adversarial": {
                "aggressiveness": 1.0,
                "min_confidence_to_attack": 0.4,
            },
        }
    
    def get_intensity(self) -> AttackIntensity:
        """Get attack intensity level."""
        if self.aggressiveness >= 0.9:
            return AttackIntensity.MAXIMUM
        elif self.aggressiveness >= 0.7:
            return AttackIntensity.AGGRESSIVE
        elif self.aggressiveness >= 0.4:
            return AttackIntensity.MODERATE
        elif self.aggressiveness > 0:
            return AttackIntensity.LIGHT
        return AttackIntensity.NONE
    
    def should_attack(
        self,
        confidence: float,
        domain: str = "",
        adversarial_risk: float = 0.0,
        mode: str = "conservative"
    ) -> bool:
        """Determine if output should be attacked."""
        # Apply mode overrides
        overrides = self.mode_overrides.get(mode, {})
        min_conf = overrides.get("min_confidence_to_attack", self.min_confidence_to_attack)
        aggr = overrides.get("aggressiveness", self.aggressiveness)
        
        # No attacks if aggressiveness is 0
        if aggr == 0:
            return False
        
        # Always attack required domains
        if domain in self.required_for_domains:
            return True
        
        # Attack high-confidence outputs
        if confidence >= min_conf:
            return True
        
        # Attack high-risk outputs
        if self.attack_on_high_risk and adversarial_risk >= self.high_risk_threshold:
            return True
        
        return False
    
    def get_enabled_attacks(self, mode: str = "conservative") -> List[str]:
        """Get list of enabled attack types for mode."""
        overrides = self.mode_overrides.get(mode, {})
        attacks = []
        
        if overrides.get("enable_counterfactual", self.enable_counterfactual):
            attacks.append("counterfactual")
        if overrides.get("enable_narrative_inversion", self.enable_narrative_inversion):
            attacks.append("narrative_inversion")
        if overrides.get("enable_assumption_breaking", self.enable_assumption_breaking):
            attacks.append("assumption_breaking")
        if overrides.get("enable_failure_injection", self.enable_failure_injection):
            attacks.append("failure_injection")
        
        return attacks
    
    def get_attack_budget(self, mode: str = "conservative") -> Dict[str, Any]:
        """Get attack budget for mode."""
        overrides = self.mode_overrides.get(mode, {})
        aggr = overrides.get("aggressiveness", self.aggressiveness)
        
        # Scale budget by aggressiveness
        return {
            "max_cost_usd": self.max_attack_cost_usd * aggr,
            "max_time_ms": int(self.max_attack_time_ms * aggr),
            "max_attacks": max(1, int(self.max_attacks_per_output * aggr)),
        }
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "aggressiveness": self.aggressiveness,
            "intensity": self.get_intensity().value,
            "max_attack_cost_usd": self.max_attack_cost_usd,
            "max_attack_time_ms": self.max_attack_time_ms,
            "required_domains": list(self.required_for_domains),
            "enabled_attacks": self.get_enabled_attacks(),
        }


def create_policy(aggressiveness: float = 0.5, **kwargs) -> AdversarialPolicy:
    """Factory function."""
    return AdversarialPolicy(aggressiveness=aggressiveness, **kwargs)


def create_aggressive_policy() -> AdversarialPolicy:
    """Create aggressive policy for high-stakes domains."""
    return AdversarialPolicy(
        aggressiveness=0.9,
        min_confidence_to_attack=0.5,
    )


def create_passive_policy() -> AdversarialPolicy:
    """Create passive policy for low-risk domains."""
    return AdversarialPolicy(
        aggressiveness=0.2,
        min_confidence_to_attack=0.9,
    )
