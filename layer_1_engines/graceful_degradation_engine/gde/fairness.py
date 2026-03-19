"""
Fairness Enforcement - Noisy Neighbor Protection

Ensures graceful load shedding without favoritism bugs.

Key Principle: Under high global load, lower tiers are degraded first,
protecting premium tenants and maintaining system stability.
"""

from gde.config import SubscriptionTier
from typing import Optional


class FairnessPolicy:
    """
    Load-based fairness policy for multi-tenant environments.
    
    Implements tiered load shedding:
    - Under 80% load: No restrictions
    - 80-90% load: Degrade free tier
    - 90-95% load: Degrade free + pro tier
    - 95%+ load: Degrade all (but enterprise last)
    """
    
    def __init__(
        self,
        light_load_threshold: float = 0.8,
        medium_load_threshold: float = 0.9,
        heavy_load_threshold: float = 0.95,
    ):
        """
        Initialize fairness policy.
        
        Args:
            light_load_threshold: Load below which no degradation
            medium_load_threshold: Load at which free tier degraded
            heavy_load_threshold: Load at which pro tier degraded
        """
        self.light_load = light_load_threshold
        self.medium_load = medium_load_threshold
        self.heavy_load = heavy_load_threshold
    
    def should_degrade(
        self,
        global_load: float,
        tenant_tier: SubscriptionTier,
        priority_boost: int = 0,
    ) -> bool:
        """
        Determine if tenant should be preemptively degraded.
        
        Args:
            global_load: System load (0.0-1.0)
            tenant_tier: Tenant subscription tier
            priority_boost: Additional priority (0-N)
            
        Returns:
            True if tenant should be degraded for fairness
        """
        # Under light load, no degradation
        if global_load < self.light_load:
            return False
        
        # Enterprise with priority boost is always protected
        if tenant_tier == SubscriptionTier.ENTERPRISE and priority_boost > 0:
            return False
        
        # Tiered load shedding
        if global_load >= self.heavy_load:
            # Above 95% - only enterprise protected
            return tenant_tier != SubscriptionTier.ENTERPRISE
        
        if global_load >= self.medium_load:
            # 90-95% - free and premium degraded
            return tenant_tier in (SubscriptionTier.FREE, SubscriptionTier.PREMIUM)
        
        # 80-90% - only free degraded
        return tenant_tier == SubscriptionTier.FREE
    
    def get_degradation_priority(
        self,
        tenant_tier: SubscriptionTier,
        priority_boost: int = 0,
    ) -> int:
        """
        Get degradation priority for load shedding.
        
        Lower priority = degraded first.
        
        Args:
            tenant_tier: Tenant subscription tier
            priority_boost: Additional priority from tenant profile
            
        Returns:
            Priority value (higher = better)
        """
        base_priority = {
            SubscriptionTier.FREE: 0,
            SubscriptionTier.PREMIUM: 10,
            SubscriptionTier.ENTERPRISE: 20,
        }.get(tenant_tier, 0)
        
        return base_priority + priority_boost


def enforce_fairness(
    global_load: float,
    tenant_tier: str,
    priority_boost: int = 0,
) -> bool:
    """
    Simple fairness check (backwards compatible).
    
    Args:
        global_load: System load (0.0-1.0)
        tenant_tier: Tier as string ("free", "pro", "enterprise")
        priority_boost: Additional priority
        
    Returns:
        True if tenant should be degraded
    """
    # Map string to enum
    tier_map = {
        "free": SubscriptionTier.FREE,
        "pro": SubscriptionTier.PREMIUM,
        "premium": SubscriptionTier.PREMIUM,
        "enterprise": SubscriptionTier.ENTERPRISE,
    }
    
    tier = tier_map.get(tenant_tier.lower(), SubscriptionTier.FREE)
    
    policy = FairnessPolicy()
    return policy.should_degrade(global_load, tier, priority_boost)


class LoadCalculator:
    """
    Calculate system load based on various metrics.
    
    Example:
        >>> calc = LoadCalculator(max_rps=1000, max_cpu=0.8)
        >>> load = calc.calculate(current_rps=850, current_cpu=0.75)
        >>> print(f"Load: {load:.1%}")
    """
    
    def __init__(
        self,
        max_rps: Optional[int] = None,
        max_cpu: Optional[float] = None,
        max_memory: Optional[float] = None,
    ):
        """
        Initialize load calculator.
        
        Args:
            max_rps: Maximum requests per second
            max_cpu: Maximum CPU utilization (0.0-1.0)
            max_memory: Maximum memory utilization (0.0-1.0)
        """
        self.max_rps = max_rps
        self.max_cpu = max_cpu
        self.max_memory = max_memory
    
    def calculate(
        self,
        current_rps: Optional[int] = None,
        current_cpu: Optional[float] = None,
        current_memory: Optional[float] = None,
    ) -> float:
        """
        Calculate overall system load.
        
        Takes maximum of all provided metrics.
        
        Args:
            current_rps: Current requests per second
            current_cpu: Current CPU utilization
            current_memory: Current memory utilization
            
        Returns:
            Load value (0.0-1.0)
        """
        loads = []
        
        if current_rps is not None and self.max_rps:
            loads.append(current_rps / self.max_rps)
        
        if current_cpu is not None and self.max_cpu:
            loads.append(current_cpu / self.max_cpu)
        
        if current_memory is not None and self.max_memory:
            loads.append(current_memory / self.max_memory)
        
        return max(loads) if loads else 0.0


class FairnessMetrics:
    """
    Track fairness enforcement metrics for observability.
    
    Example:
        >>> metrics = FairnessMetrics()
        >>> metrics.record_degradation("free_001", "FREE")
        >>> metrics.record_protected("ent_999", "ENTERPRISE")
        >>> print(metrics.summary())
    """
    
    def __init__(self):
        self.degradations_by_tier = {
            "FREE": 0,
            "BASIC": 0,
            "PREMIUM": 0,
            "ENTERPRISE": 0,
        }
        self.protections_by_tier = {
            "FREE": 0,
            "BASIC": 0,
            "PREMIUM": 0,
            "ENTERPRISE": 0,
        }
    
    def record_degradation(self, tenant_id: str, tier: str):
        """Record a fairness-based degradation"""
        if tier.upper() in self.degradations_by_tier:
            self.degradations_by_tier[tier.upper()] += 1
    
    def record_protected(self, tenant_id: str, tier: str):
        """Record a tenant protected from degradation"""
        if tier.upper() in self.protections_by_tier:
            self.protections_by_tier[tier.upper()] += 1
    
    def summary(self):
        """Get summary of fairness metrics"""
        return {
            "degradations": self.degradations_by_tier.copy(),
            "protections": self.protections_by_tier.copy(),
        }
    
    def reset(self):
        """Reset all metrics"""
        for tier in self.degradations_by_tier:
            self.degradations_by_tier[tier] = 0
            self.protections_by_tier[tier] = 0
