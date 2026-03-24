"""
Tenant Profile Management

Defines per-tenant contracts, budgets, and strategy restrictions.

Key Principle: Tenants can only RESTRICT behavior, not expand beyond
global policy. This ensures security and prevents privilege escalation.
"""

from dataclasses import dataclass, field
from typing import Optional, Set
from gde.config import StrategyType, SubscriptionTier


@dataclass
class TenantProfile:
    """
    Per-tenant configuration contract.
    
    Attributes:
        tenant_id: Unique tenant identifier
        tier: Subscription tier (FREE, PRO, ENTERPRISE)
        max_cost_usd: Maximum allowed cost per rolling window
        max_latency_ms: Maximum allowed latency threshold
        allowed_strategies: Set of strategies tenant can use
        blocked_strategies: Set of strategies explicitly blocked
        forced_strategy: Override strategy for emergency/support
        priority_boost: Additional priority for enterprise tenants
        sla_latency_p99_ms: SLA commitment for P99 latency
        sla_error_rate: SLA commitment for error rate
    """
    tenant_id: str
    tier: SubscriptionTier
    max_cost_usd: float
    max_latency_ms: int
    allowed_strategies: Set[StrategyType] = field(default_factory=set)
    blocked_strategies: Set[StrategyType] = field(default_factory=set)
    forced_strategy: Optional[StrategyType] = None
    priority_boost: int = 0
    sla_latency_p99_ms: Optional[int] = None
    sla_error_rate: Optional[float] = None
    
    def __post_init__(self):
        """Validate tenant profile constraints"""
        # If no allowed strategies specified, allow all except blocked
        if not self.allowed_strategies:
            self.allowed_strategies = set(StrategyType) - self.blocked_strategies
        
        # Ensure forced strategy is in allowed set
        if self.forced_strategy and self.forced_strategy not in self.allowed_strategies:
            raise ValueError(
                f"Forced strategy {self.forced_strategy} not in allowed strategies"
            )
        
        # Validate cost/latency budgets
        if self.max_cost_usd <= 0:
            raise ValueError("max_cost_usd must be positive")
        
        if self.max_latency_ms <= 0:
            raise ValueError("max_latency_ms must be positive")
    
    def can_use_strategy(self, strategy: StrategyType) -> bool:
        """
        Check if tenant is allowed to use a strategy.
        
        Args:
            strategy: Strategy to check
            
        Returns:
            True if allowed, False otherwise
        """
        if strategy in self.blocked_strategies:
            return False
        
        return strategy in self.allowed_strategies
    
    def should_force_strategy(self) -> bool:
        """Check if forced strategy override is active"""
        return self.forced_strategy is not None
    
    @classmethod
    def for_free_tier(cls, tenant_id: str) -> 'TenantProfile':
        """
        Create profile for free tier tenant.
        
        Free tier restrictions:
        - Low cost budget ($1/window)
        - High latency allowed (2s)
        - Limited strategies (warn, throttle, reduce)
        """
        return cls(
            tenant_id=tenant_id,
            tier=SubscriptionTier.FREE,
            max_cost_usd=1.0,
            max_latency_ms=2000,
            allowed_strategies={
                StrategyType.LATENCY_QUEUE,
                StrategyType.OUTPUT_LENGTH_REDUCE,
                StrategyType.FEATURE_DISABLE_OPTIONAL,
                StrategyType.CACHE_STALE,
            },
            sla_latency_p99_ms=5000,
            sla_error_rate=0.05,
        )
    
    @classmethod
    def for_pro_tier(cls, tenant_id: str) -> 'TenantProfile':
        """
        Create profile for pro tier tenant.
        
        Pro tier features:
        - Moderate cost budget ($10/window)
        - Lower latency tolerance (1s)
        - Most strategies allowed
        """
        return cls(
            tenant_id=tenant_id,
            tier=SubscriptionTier.PREMIUM,
            max_cost_usd=10.0,
            max_latency_ms=1000,
            blocked_strategies={
                StrategyType.HARD_STOP,  # Pro gets degraded, not stopped
            },
            priority_boost=1,
            sla_latency_p99_ms=2000,
            sla_error_rate=0.01,
        )
    
    @classmethod
    def for_enterprise_tier(cls, tenant_id: str) -> 'TenantProfile':
        """
        Create profile for enterprise tier tenant.
        
        Enterprise tier features:
        - High cost budget ($50/window)
        - Strict latency requirements (500ms)
        - All strategies allowed
        - Priority boost for load shedding
        """
        return cls(
            tenant_id=tenant_id,
            tier=SubscriptionTier.ENTERPRISE,
            max_cost_usd=50.0,
            max_latency_ms=500,
            allowed_strategies=set(StrategyType),  # All strategies
            priority_boost=2,
            sla_latency_p99_ms=1000,
            sla_error_rate=0.001,
        )
    
    def to_dict(self):
        """Convert profile to dict for serialization"""
        return {
            "tenant_id": self.tenant_id,
            "tier": self.tier.value,
            "max_cost_usd": self.max_cost_usd,
            "max_latency_ms": self.max_latency_ms,
            "allowed_strategies": [s.value for s in self.allowed_strategies],
            "blocked_strategies": [s.value for s in self.blocked_strategies],
            "forced_strategy": self.forced_strategy.value if self.forced_strategy else None,
            "priority_boost": self.priority_boost,
            "sla_latency_p99_ms": self.sla_latency_p99_ms,
            "sla_error_rate": self.sla_error_rate,
        }


class TenantRegistry:
    """
    Registry for managing tenant profiles.
    
    Example:
        >>> registry = TenantRegistry()
        >>> registry.register(TenantProfile.for_free_tier("free_001"))
        >>> profile = registry.get("free_001")
    """
    
    def __init__(self):
        self.profiles = {}
    
    def register(self, profile: TenantProfile):
        """Register a tenant profile"""
        self.profiles[profile.tenant_id] = profile
    
    def get(self, tenant_id: str) -> Optional[TenantProfile]:
        """Get tenant profile by ID"""
        return self.profiles.get(tenant_id)
    
    def get_or_default(self, tenant_id: str) -> TenantProfile:
        """
        Get tenant profile or create default free tier profile.
        
        Args:
            tenant_id: Tenant identifier
            
        Returns:
            Existing profile or new free tier profile
        """
        if tenant_id in self.profiles:
            return self.profiles[tenant_id]
        
        # Default to free tier for unknown tenants
        profile = TenantProfile.for_free_tier(tenant_id)
        self.register(profile)
        return profile
    
    def list_by_tier(self, tier: SubscriptionTier) -> list:
        """List all tenants in a specific tier"""
        return [
            p for p in self.profiles.values()
            if p.tier == tier
        ]
    
    def count(self) -> int:
        """Get total number of registered tenants"""
        return len(self.profiles)
