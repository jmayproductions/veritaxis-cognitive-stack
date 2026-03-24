"""
MemoryPolicy - What Can Influence Behavior
===========================================

Rules for how memory influences the system.
Memory must not become superstition.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, Set
from datetime import datetime, timedelta
from enum import Enum
import math


class DecayType(Enum):
    """How memory decays."""
    LINEAR = "linear"
    EXPONENTIAL = "exponential"
    STEP = "step"
    NEVER = "never"


@dataclass
class DecayConfig:
    """Configuration for memory decay."""
    decay_type: DecayType = DecayType.EXPONENTIAL
    half_life_days: float = 90.0  # For exponential
    linear_rate_per_day: float = 0.01  # For linear
    step_days: int = 30  # For step
    step_amount: float = 0.1
    minimum_influence: float = 0.1  # Never go below this
    
    def compute_decay(self, age_days: float) -> float:
        """Compute decay factor (0-1) based on age."""
        if self.decay_type == DecayType.NEVER:
            return 1.0
        elif self.decay_type == DecayType.LINEAR:
            decay = 1.0 - (age_days * self.linear_rate_per_day)
        elif self.decay_type == DecayType.EXPONENTIAL:
            decay = math.pow(0.5, age_days / self.half_life_days)
        elif self.decay_type == DecayType.STEP:
            steps = int(age_days / self.step_days)
            decay = max(0, 1.0 - (steps * self.step_amount))
        else:
            decay = 1.0
        
        return max(decay, self.minimum_influence)


@dataclass
class DomainPolicy:
    """Policy for a specific domain."""
    domain: str
    max_influence: float = 0.3
    decay_config: DecayConfig = field(default_factory=DecayConfig)
    require_human_review: bool = False
    confidence_floor: float = 0.0
    adversarial_threshold: float = 0.7


@dataclass
class MemoryPolicy:
    """
    Policy controlling memory influence on behavior.
    
    Rules:
    - Memory influence decays over time
    - Catastrophic failures decay slower
    - Resolved vulnerabilities decay faster
    - Memory must not become superstition
    """
    
    # Global limits
    max_influence_weight: float = 0.3  # Max total influence on any decision
    max_confidence_adjustment: float = 0.2  # Max confidence change from memory
    max_routing_restrictions: int = 5  # Max domains restricted simultaneously
    
    # Decay configuration
    default_decay: DecayConfig = field(default_factory=DecayConfig)
    
    # Special decay rates
    catastrophic_failure_decay: DecayConfig = field(
        default_factory=lambda: DecayConfig(
            decay_type=DecayType.EXPONENTIAL,
            half_life_days=365.0,  # Catastrophic failures linger
            minimum_influence=0.2,
        )
    )
    resolved_vulnerability_decay: DecayConfig = field(
        default_factory=lambda: DecayConfig(
            decay_type=DecayType.EXPONENTIAL,
            half_life_days=30.0,  # Resolved issues fade faster
            minimum_influence=0.05,
        )
    )
    override_decay: DecayConfig = field(
        default_factory=lambda: DecayConfig(
            decay_type=DecayType.EXPONENTIAL,
            half_life_days=60.0,
            minimum_influence=0.1,
        )
    )
    
    # Domain-specific policies
    domain_policies: Dict[str, DomainPolicy] = field(default_factory=dict)
    
    # Safety rails
    never_forget_domains: Set[str] = field(
        default_factory=lambda: {"legal", "medical", "financial", "safety"}
    )
    always_remember_failure_types: Set[str] = field(
        default_factory=lambda: {"catastrophic", "human_override", "security"}
    )
    
    # MEM-006: Effectiveness tracking
    fire_count: int = field(default=0)  # How often policy triggers
    suppression_count: int = field(default=0)  # How often it prevents actions
    last_fired: Optional[datetime] = field(default=None)  # When policy last applied
    
    def get_decay_factor(
        self,
        memory_type: str,
        age: timedelta,
        is_catastrophic: bool = False,
        is_resolved: bool = False
    ) -> float:
        """Get decay factor for a memory item."""
        age_days = age.total_seconds() / 86400
        
        if is_catastrophic:
            return self.catastrophic_failure_decay.compute_decay(age_days)
        elif is_resolved:
            return self.resolved_vulnerability_decay.compute_decay(age_days)
        elif memory_type == "override":
            return self.override_decay.compute_decay(age_days)
        else:
            return self.default_decay.compute_decay(age_days)
    
    def get_domain_policy(self, domain: str) -> DomainPolicy:
        """Get policy for domain."""
        if domain in self.domain_policies:
            return self.domain_policies[domain]
        return DomainPolicy(domain=domain)
    
    def set_domain_policy(self, policy: DomainPolicy):
        """Set policy for domain."""
        self.domain_policies[policy.domain] = policy
    
    def should_remember(
        self,
        memory_type: str,
        domain: str = "",
        is_catastrophic: bool = False
    ) -> bool:
        """Determine if something should be remembered."""
        # Always remember catastrophic failures
        if is_catastrophic:
            return True
        
        # Always remember for critical domains
        if domain in self.never_forget_domains:
            return True
        
        # Always remember certain failure types
        if memory_type in self.always_remember_failure_types:
            return True
        
        return True  # Default to remembering
    
    def compute_influence(
        self,
        base_influence: float,
        age: timedelta,
        memory_type: str = "",
        is_catastrophic: bool = False,
        is_resolved: bool = False,
    ) -> float:
        """Compute actual influence after decay and caps."""
        decay = self.get_decay_factor(memory_type, age, is_catastrophic, is_resolved)
        influence = base_influence * decay
        return min(influence, self.max_influence_weight)
    
    def record_fire(self):
        """Record policy application - MEM-006."""
        self.fire_count += 1
        self.last_fired = datetime.now()
    
    def record_suppression(self):
        """Record policy prevented an action - MEM-006."""
        self.suppression_count += 1
        self.last_fired = datetime.now()
    
    def get_effectiveness_metrics(self) -> Dict[str, Any]:
        """Get effectiveness tracking metrics - MEM-006."""
        return {
            "fire_count": self.fire_count,
            "suppression_count": self.suppression_count,
            "last_fired": self.last_fired.isoformat() if self.last_fired else None,
            "total_interventions": self.fire_count + self.suppression_count,
        }
    
    def validate_adjustment(
        self,
        adjustment_type: str,
        value: float
    ) -> float:
        """Validate and cap an adjustment."""
        if adjustment_type == "confidence":
            return max(-self.max_confidence_adjustment, min(value, self.max_confidence_adjustment))
        elif adjustment_type == "influence":
            return max(0, min(value, self.max_influence_weight))
        return value
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "max_influence_weight": self.max_influence_weight,
            "max_confidence_adjustment": self.max_confidence_adjustment,
            "never_forget_domains": list(self.never_forget_domains),
            "domain_policies": {
                k: {"max_influence": v.max_influence, "require_human_review": v.require_human_review}
                for k, v in self.domain_policies.items()
            },
        }


def create_memory_policy() -> MemoryPolicy:
    """Factory function."""
    return MemoryPolicy()


def create_strict_policy() -> MemoryPolicy:
    """Create a strict memory policy."""
    return MemoryPolicy(
        max_influence_weight=0.2,
        max_confidence_adjustment=0.15,
        default_decay=DecayConfig(
            decay_type=DecayType.EXPONENTIAL,
            half_life_days=60.0,
            minimum_influence=0.15,
        ),
    )


def create_permissive_policy() -> MemoryPolicy:
    """Create a more permissive memory policy."""
    return MemoryPolicy(
        max_influence_weight=0.4,
        max_confidence_adjustment=0.3,
        default_decay=DecayConfig(
            decay_type=DecayType.EXPONENTIAL,
            half_life_days=180.0,
            minimum_influence=0.05,
        ),
    )
