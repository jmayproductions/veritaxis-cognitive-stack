"""
Tenant-Aware Engine - Multi-Tenant Degradation Orchestration

Wraps the base degradation engine with tenant-specific logic:
- Budget enforcement
- Fairness under load
- Strategy restrictions
- SLA awareness
- Audit trails

This is the difference between "multi-tenant" and actually safe multi-tenant.
"""

from typing import Optional
from gde.engine import GracefulDegradationEngine
from gde.tenants import TenantProfile, TenantRegistry
from gde.budgets import BudgetManager
from gde.fairness import FairnessPolicy, FairnessMetrics
from gde.config import StrategyType
from gde.signals import SystemSignals
from gde.audit import audit_log


class TenantAwareEngine:
    """
    Tenant-aware degradation engine.
    
    Enforces per-tenant policies on top of global degradation logic.
    
    Example:
        >>> base_engine = GracefulDegradationEngine(config)
        >>> tenant_engine = TenantAwareEngine(base_engine)
        >>> 
        >>> profile = TenantProfile.for_free_tier("tenant_123")
        >>> strategy = tenant_engine.evaluate(
        ...     signals,
        ...     profile,
        ...     global_load=0.85
        ... )
    """
    
    def __init__(
        self,
        base_engine: GracefulDegradationEngine,
        budget_window_seconds: int = 60,
    ):
        """
        Initialize tenant-aware engine.
        
        Args:
            base_engine: Base GracefulDegradationEngine
            budget_window_seconds: Rolling window for budget tracking
        """
        self.engine = base_engine
        self.budgets = BudgetManager(budget_window_seconds)
        self.fairness = FairnessPolicy()
        self.metrics = FairnessMetrics()
        self.registry = TenantRegistry()
    
    def register_tenant(self, profile: TenantProfile):
        """
        Register a tenant profile.
        
        Args:
            profile: TenantProfile to register
        """
        self.registry.register(profile)
    
    def evaluate(
        self,
        signals: SystemSignals,
        tenant_profile: TenantProfile,
        global_load: float,
        cost_usd: float = 0.0,
        latency_ms: int = 0,
    ) -> Optional[StrategyType]:
        """
        Evaluate degradation strategy for a tenant.
        
        Enforcement order:
        1. Track budget usage
        2. Check budget limits
        3. Check fairness under load
        4. Apply forced overrides
        5. Run base engine evaluation
        6. Filter by allowed strategies
        
        Args:
            signals: System signals
            tenant_profile: Tenant configuration
            global_load: System load (0.0-1.0)
            cost_usd: Request cost to track
            latency_ms: Request latency to track
            
        Returns:
            Selected strategy or None
        """
        # 1. Track budget usage
        if cost_usd > 0 or latency_ms > 0:
            self.budgets.track(
                tenant_profile.tenant_id,
                cost_usd,
                latency_ms
            )
        
        # 2. Check budget limits
        snapshot = self.budgets.get_snapshot(tenant_profile.tenant_id)
        
        if snapshot.is_over_budget(
            tenant_profile.max_cost_usd,
            tenant_profile.max_latency_ms
        ):
            audit_log("tenant_budget_exceeded", {
                "tenant_id": tenant_profile.tenant_id,
                "tier": tenant_profile.tier.value,
                "total_cost": snapshot.total_cost_usd,
                "max_cost": tenant_profile.max_cost_usd,
                "avg_latency": snapshot.avg_latency_ms,
                "max_latency": tenant_profile.max_latency_ms,
            })
            
            # Budget exceeded - use conservative strategy
            return self._select_budget_strategy(tenant_profile)
        
        # 3. Check fairness under global load
        if self.fairness.should_degrade(
            global_load,
            tenant_profile.tier,
            tenant_profile.priority_boost
        ):
            audit_log("fairness_degradation", {
                "tenant_id": tenant_profile.tenant_id,
                "tier": tenant_profile.tier.value,
                "global_load": global_load,
            })
            
            self.metrics.record_degradation(
                tenant_profile.tenant_id,
                tenant_profile.tier.value
            )
            
            # Load shedding - use gentle degradation
            return self._select_fairness_strategy(tenant_profile)
        else:
            self.metrics.record_protected(
                tenant_profile.tenant_id,
                tenant_profile.tier.value
            )
        
        # 4. Apply forced override (support/contract)
        if tenant_profile.should_force_strategy():
            audit_log("tenant_forced_strategy", {
                "tenant_id": tenant_profile.tenant_id,
                "strategy": tenant_profile.forced_strategy.value,
            })
            return tenant_profile.forced_strategy
        
        # 5. Run base engine evaluation
        # Note: Base engine uses handle_request, not evaluate
        # For multi-tenant, we need decision logic without full request handling
        strategy = self._evaluate_with_base_engine(signals, tenant_profile)
        
        # 6. Filter by allowed strategies
        if strategy and not tenant_profile.can_use_strategy(strategy):
            audit_log("strategy_blocked_by_tenant_policy", {
                "tenant_id": tenant_profile.tenant_id,
                "tier": tenant_profile.tier.value,
                "blocked_strategy": strategy.value,
            })
            
            # Fall back to output reduction
            return StrategyType.OUTPUT_LENGTH_REDUCE
        
        return strategy
    
    def _evaluate_with_base_engine(
        self,
        signals: SystemSignals,
        tenant_profile: TenantProfile
    ) -> Optional[StrategyType]:
        """
        Evaluate using base engine logic.
        
        Simplified for multi-tenant demonstration - checks basic conditions
        and returns appropriate strategies based on signal severity.
        """
        # Check for critical conditions
        if not signals.model_health.primary.available:
            # Model unavailable - use fallback if allowed
            if tenant_profile.can_use_strategy(StrategyType.MODEL_SWITCH_FALLBACK):
                return StrategyType.MODEL_SWITCH_FALLBACK
            return StrategyType.CACHE_STALE
        
        # Check latency
        if signals.model_health.primary.latency_p99_ms > 2000:
            # High latency - queue or shed
            if tenant_profile.can_use_strategy(StrategyType.LATENCY_QUEUE):
                return StrategyType.LATENCY_QUEUE
            return StrategyType.LATENCY_SHED
        
        # Check error rate
        if signals.model_health.primary.error_rate > 0.1:
            # High errors - use cache or reduce output
            if tenant_profile.can_use_strategy(StrategyType.CACHE_STALE):
                return StrategyType.CACHE_STALE
            return StrategyType.OUTPUT_LENGTH_REDUCE
        
        # No degradation needed
        return None
    
    def _select_budget_strategy(
        self,
        tenant_profile: TenantProfile
    ) -> Optional[StrategyType]:
        """
        Select strategy for budget-exceeded condition.
        
        Tries strategies in order of severity:
        1. Reduce features (least impactful)
        2. Output length reduce
        3. Warn user
        4. Hard stop (if allowed)
        """
        candidates = [
            StrategyType.FEATURE_DISABLE_OPTIONAL,
            StrategyType.OUTPUT_LENGTH_REDUCE,
            StrategyType.LATENCY_QUEUE,
            StrategyType.HARD_STOP,
        ]
        
        for strategy in candidates:
            if tenant_profile.can_use_strategy(strategy):
                return strategy
        
        return None
    
    def _select_fairness_strategy(
        self,
        tenant_profile: TenantProfile
    ) -> Optional[StrategyType]:
        """
        Select strategy for fairness degradation.
        
        Uses gentle degradation to shed load:
        1. Queue latency (delays requests)
        2. Reduce output (lighter responses)
        3. Disable optional features
        """
        candidates = [
            StrategyType.LATENCY_QUEUE,
            StrategyType.OUTPUT_LENGTH_REDUCE,
            StrategyType.FEATURE_DISABLE_OPTIONAL,
        ]
        
        for strategy in candidates:
            if tenant_profile.can_use_strategy(strategy):
                return strategy
        
        return StrategyType.OUTPUT_LENGTH_REDUCE
    
    def get_tenant_stats(self, tenant_id: str):
        """
        Get statistics for a tenant.
        
        Args:
            tenant_id: Tenant identifier
            
        Returns:
            Dict with budget and usage stats
        """
        snapshot = self.budgets.get_snapshot(tenant_id)
        profile = self.registry.get(tenant_id)
        
        return {
            "tenant_id": tenant_id,
            "tier": profile.tier.value if profile else "UNKNOWN",
            "total_cost_usd": snapshot.total_cost_usd,
            "avg_latency_ms": snapshot.avg_latency_ms,
            "event_count": snapshot.event_count,
            "is_over_budget": snapshot.is_over_budget(
                profile.max_cost_usd if profile else float('inf'),
                profile.max_latency_ms if profile else float('inf')
            ) if profile else False,
        }
    
    def get_fairness_metrics(self):
        """Get fairness enforcement metrics"""
        return self.metrics.summary()
    
    def reset_metrics(self):
        """Reset all metrics"""
        self.metrics.reset()
