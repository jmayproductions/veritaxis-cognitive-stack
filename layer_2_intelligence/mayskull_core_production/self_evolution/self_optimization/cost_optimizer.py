# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Cost Optimizer
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class CostMetric(str, Enum):
    """Cost metrics."""
    TOKEN_USAGE = "token_usage"
    COMPUTE_TIME = "compute_time"
    API_CALLS = "api_calls"
    STORAGE = "storage"
    BANDWIDTH = "bandwidth"


class CostReductionStrategy(str, Enum):
    """Cost reduction strategies."""
    CACHING = "caching"
    BATCHING = "batching"
    MODEL_DOWNGRADE = "model_downgrade"
    REQUEST_COMPRESSION = "request_compression"
    LAZY_LOADING = "lazy_loading"


@dataclass
class CostProfile:
    """A cost profile."""
    profile_id: str
    component: str
    costs: Dict[CostMetric, float]
    total_cost: float
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class CostOptimization:
    """A cost optimization result."""
    optimization_id: str
    metric: CostMetric
    strategy: CostReductionStrategy
    cost_before: float
    cost_after: float
    savings: float
    savings_percent: float
    timestamp: datetime = field(default_factory=datetime.now)


class CostOptimizer:
    """
    Optimizer for operational costs.
    
    Reduces:
    - Token usage
    - Compute costs
    - API call costs
    - Storage costs
    """
    
    def __init__(self):
        self._profiles: Dict[str, CostProfile] = {}
        self._optimizations: List[CostOptimization] = []
        self._budgets: Dict[CostMetric, float] = {}
        self._rates: Dict[CostMetric, float] = {
            CostMetric.TOKEN_USAGE: 0.001,  # per 1K tokens
            CostMetric.COMPUTE_TIME: 0.01,  # per second
            CostMetric.API_CALLS: 0.002,    # per call
            CostMetric.STORAGE: 0.00001,    # per MB
            CostMetric.BANDWIDTH: 0.00005,  # per MB
        }
    
    def set_budget(
        self,
        metric: CostMetric,
        budget: float,
    ) -> None:
        """Set cost budget."""
        self._budgets[metric] = budget
    
    def set_rate(
        self,
        metric: CostMetric,
        rate: float,
    ) -> None:
        """Set cost rate."""
        self._rates[metric] = rate
    
    def profile(
        self,
        component: str,
        usage: Dict[CostMetric, float],
    ) -> CostProfile:
        """Create cost profile for a component."""
        costs = {}
        total = 0.0
        
        for metric, amount in usage.items():
            rate = self._rates.get(metric, 0.001)
            cost = amount * rate
            costs[metric] = cost
            total += cost
        
        profile = CostProfile(
            profile_id=str(uuid.uuid4()),
            component=component,
            costs=costs,
            total_cost=total,
        )
        
        self._profiles[component] = profile
        return profile
    
    def analyze(self, component: str) -> Dict[str, Any]:
        """Analyze cost optimization opportunities."""
        if component not in self._profiles:
            return {"component": component, "opportunities": []}
        
        profile = self._profiles[component]
        opportunities = []
        
        for metric, cost in profile.costs.items():
            # Check budget
            if metric in self._budgets and cost > self._budgets[metric]:
                opportunities.append({
                    "metric": metric.value,
                    "current_cost": cost,
                    "budget": self._budgets[metric],
                    "over_budget": cost - self._budgets[metric],
                    "suggested_strategy": self._suggest_strategy(metric),
                })
        
        # Also look for high-cost areas
        if profile.costs:
            max_metric = max(profile.costs.keys(), key=lambda m: profile.costs[m])
            if profile.costs[max_metric] > profile.total_cost * 0.5:
                opportunities.append({
                    "metric": max_metric.value,
                    "current_cost": profile.costs[max_metric],
                    "reason": "Dominates cost profile (>50%)",
                    "suggested_strategy": self._suggest_strategy(max_metric),
                })
        
        return {
            "component": component,
            "total_cost": profile.total_cost,
            "opportunities": opportunities,
        }
    
    def _suggest_strategy(self, metric: CostMetric) -> str:
        """Suggest optimization strategy for a metric."""
        strategies = {
            CostMetric.TOKEN_USAGE: CostReductionStrategy.CACHING,
            CostMetric.COMPUTE_TIME: CostReductionStrategy.BATCHING,
            CostMetric.API_CALLS: CostReductionStrategy.BATCHING,
            CostMetric.STORAGE: CostReductionStrategy.LAZY_LOADING,
            CostMetric.BANDWIDTH: CostReductionStrategy.REQUEST_COMPRESSION,
        }
        return strategies.get(metric, CostReductionStrategy.CACHING).value
    
    def optimize(
        self,
        component: str,
        metric: CostMetric,
        strategy: Optional[CostReductionStrategy] = None,
    ) -> CostOptimization:
        """Optimize cost for a specific metric."""
        if component not in self._profiles:
            self.profile(component, {metric: 1000.0})
        
        profile = self._profiles[component]
        cost_before = profile.costs.get(metric, 0.0)
        
        # Select strategy
        if strategy is None:
            strategy = CostReductionStrategy(self._suggest_strategy(metric))
        
        # Calculate savings based on strategy
        reduction_factors = {
            CostReductionStrategy.CACHING: 0.4,      # 60% reduction
            CostReductionStrategy.BATCHING: 0.3,     # 70% reduction
            CostReductionStrategy.MODEL_DOWNGRADE: 0.5,  # 50% reduction
            CostReductionStrategy.REQUEST_COMPRESSION: 0.2,  # 80% reduction
            CostReductionStrategy.LAZY_LOADING: 0.25,  # 75% reduction
        }
        
        factor = reduction_factors.get(strategy, 0.5)
        cost_after = cost_before * factor
        savings = cost_before - cost_after
        savings_percent = (savings / cost_before) * 100 if cost_before > 0 else 0
        
        # Update profile
        profile.costs[metric] = cost_after
        profile.total_cost = sum(profile.costs.values())
        
        optimization = CostOptimization(
            optimization_id=str(uuid.uuid4()),
            metric=metric,
            strategy=strategy,
            cost_before=cost_before,
            cost_after=cost_after,
            savings=savings,
            savings_percent=savings_percent,
        )
        
        self._optimizations.append(optimization)
        return optimization
    
    def get_cost_breakdown(self) -> Dict[str, Any]:
        """Get cost breakdown across all components."""
        by_metric: Dict[str, float] = {}
        by_component: Dict[str, float] = {}
        
        for component, profile in self._profiles.items():
            by_component[component] = profile.total_cost
            for metric, cost in profile.costs.items():
                by_metric[metric.value] = by_metric.get(metric.value, 0.0) + cost
        
        return {
            "by_metric": by_metric,
            "by_component": by_component,
            "total": sum(by_component.values()),
        }
    
    def get_budget_status(self) -> Dict[str, Any]:
        """Get budget status."""
        status = {}
        
        for metric, budget in self._budgets.items():
            total_cost = 0.0
            for profile in self._profiles.values():
                total_cost += profile.costs.get(metric, 0.0)
            
            status[metric.value] = {
                "budget": budget,
                "spent": total_cost,
                "remaining": budget - total_cost,
                "utilization": total_cost / budget if budget > 0 else 0.0,
            }
        
        return status
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cost optimizer statistics."""
        total_savings = sum(o.savings for o in self._optimizations)
        
        by_strategy = {}
        for opt in self._optimizations:
            by_strategy[opt.strategy.value] = by_strategy.get(opt.strategy.value, 0) + 1
        
        return {
            "components_profiled": len(self._profiles),
            "total_optimizations": len(self._optimizations),
            "budgets_set": len(self._budgets),
            "total_savings": total_savings,
            "by_strategy": by_strategy,
        }
