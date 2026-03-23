# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Cost-Aware Routing
# ═══════════════════════════════════════════════════════════════════════════════
# Integrates cost tracking with provider gateway for budget-conscious routing.
# Wires CostTracker to routing decisions, enabling:
# - Budget limits (daily, monthly, per-request)
# - Cost-based model selection
# - Budget alerts and enforcement
# - Cost-aware provider fallbacks
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set

from .cost_tracking import (
    CostTracker,
    ModelProvider,
    TokenUsage,
    CostEstimate,
    BudgetAlert,
)

import uuid


# ═══════════════════════════════════════════════════════════════════════════════
# ENUMS
# ═══════════════════════════════════════════════════════════════════════════════

class CostStrategy(Enum):
    """Strategy for cost-aware routing."""
    MINIMIZE = "minimize"           # Always choose cheapest option
    BALANCED = "balanced"           # Balance cost vs performance
    PERFORMANCE = "performance"     # Prioritize performance over cost
    ADAPTIVE = "adaptive"           # Adjust based on budget remaining


class BudgetEnforcementLevel(Enum):
    """How strictly to enforce budget limits."""
    SOFT = "soft"       # Warn but allow
    HARD = "hard"       # Block requests that exceed budget
    ALERT = "alert"     # Alert on threshold, block on limit


# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class CostRoutingConfig:
    """Configuration for cost-aware routing."""
    
    # Budget limits
    daily_budget: Optional[float] = None
    monthly_budget: Optional[float] = None
    per_request_limit: Optional[float] = None
    
    # Enforcement
    enforcement_level: BudgetEnforcementLevel = BudgetEnforcementLevel.SOFT
    alert_threshold: float = 0.8  # Alert at 80% of budget
    
    # Strategy
    cost_strategy: CostStrategy = CostStrategy.BALANCED
    
    # Model preferences
    prefer_cheaper_models: bool = True
    cost_weight: float = 0.5  # 0=ignore cost, 1=only cost
    latency_weight: float = 0.3
    quality_weight: float = 0.2
    
    # Fallback behavior
    fallback_to_cheaper_on_budget: bool = True
    allow_expensive_for_critical: bool = True


# ═══════════════════════════════════════════════════════════════════════════════
# MODEL RANKING
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class ModelCandidate:
    """A model candidate with its cost and performance metrics."""
    provider: str
    model: str
    cost_per_1k_input: float
    cost_per_1k_output: float
    estimated_cost: float
    average_latency_ms: float
    quality_score: float
    score: float = 0.0


# ═══════════════════════════════════════════════════════════════════════════════
# COST-AWARE ROUTER
# ═══════════════════════════════════════════════════════════════════════════════

class CostAwareRouter:
    """
    Routes requests based on cost constraints and budget limits.
    
    Integrates CostTracker with provider selection to:
    1. Check budget before making requests
    2. Rank models by cost/performance tradeoff
    3. Enforce budget limits (soft or hard)
    4. Alert when approaching budget thresholds
    5. Adapt routing based on remaining budget
    
    Pattern: Cost-aware infrastructure from "What We Learned from a Year of Building with LLMs"
    """
    
    def __init__(
        self,
        cost_tracker: CostTracker,
        config: Optional[CostRoutingConfig] = None
    ):
        """
        Initialize cost-aware router.
        
        Args:
            cost_tracker: CostTracker instance
            config: Routing configuration
        """
        self.cost_tracker = cost_tracker
        self.config = config or CostRoutingConfig()
        
        # Alert callbacks
        self._alert_callbacks: List[callable] = []
    
    def register_alert_callback(self, callback: callable) -> None:
        """
        Register a callback for budget alerts.
        
        Args:
            callback: Function(BudgetAlert) -> None
        """
        self._alert_callbacks.append(callback)
    
    def check_budget(
        self,
        estimated_cost: float,
        priority: str = "normal"
    ) -> Dict[str, Any]:
        """
        Check if request is within budget.
        
        Args:
            estimated_cost: Estimated cost of request
            priority: Request priority (normal, high, critical)
        
        Returns:
            Dict with keys:
            - allowed: bool
            - reason: str
            - budget_status: Dict
        """
        # Get current budget status
        daily_spent = self.cost_tracker.get_current_period_cost()
        monthly_spent = self.cost_tracker.get_current_period_cost()  # TODO: separate method for monthly
        
        result = {
            'allowed': True,
            'reason': '',
            'budget_status': {
                'daily_spent': daily_spent,
                'monthly_spent': monthly_spent,
                'estimated_request_cost': estimated_cost
            }
        }
        
        # Check daily budget
        if self.config.daily_budget:
            remaining_daily = self.config.daily_budget - daily_spent
            threshold_daily = self.config.daily_budget * self.config.alert_threshold
            
            result['budget_status']['daily_budget'] = self.config.daily_budget
            result['budget_status']['daily_remaining'] = remaining_daily
            
            # Check threshold
            if daily_spent >= threshold_daily:
                alert = BudgetAlert(
                    alert_id=str(uuid.uuid4()),
                    timestamp=datetime.now(),
                    alert_type='threshold',
                    severity='warning',
                    message=f'Daily budget threshold reached: ${daily_spent:.2f} / ${self.config.daily_budget:.2f}',
                    current_spend=daily_spent,
                    budget_limit=self.config.daily_budget,
                    percentage_used=daily_spent / self.config.daily_budget
                )
                self._trigger_alert(alert)
            
            # Check hard limit
            if daily_spent + estimated_cost > self.config.daily_budget:
                if self.config.enforcement_level == BudgetEnforcementLevel.HARD:
                    # Block unless critical
                    if priority != 'critical' or not self.config.allow_expensive_for_critical:
                        result['allowed'] = False
                        result['reason'] = f"Daily budget exceeded: ${daily_spent:.4f} + ${estimated_cost:.4f} > ${self.config.daily_budget}"
                        return result
                
                alert = BudgetAlert(
                    alert_id=str(uuid.uuid4()),
                    timestamp=datetime.now(),
                    alert_type='exceeded',
                    severity='critical',
                    message=f'Daily budget exceeded: ${daily_spent + estimated_cost:.2f} > ${self.config.daily_budget:.2f}',
                    current_spend=daily_spent + estimated_cost,
                    budget_limit=self.config.daily_budget,
                    percentage_used=(daily_spent + estimated_cost) / self.config.daily_budget
                )
                self._trigger_alert(alert)
        
        # Check monthly budget
        if self.config.monthly_budget:
            remaining_monthly = self.config.monthly_budget - monthly_spent
            threshold_monthly = self.config.monthly_budget * self.config.alert_threshold
            
            result['budget_status']['monthly_budget'] = self.config.monthly_budget
            result['budget_status']['monthly_remaining'] = remaining_monthly
            
            # Check threshold
            if monthly_spent >= threshold_monthly:
                alert = BudgetAlert(
                    alert_id=str(uuid.uuid4()),
                    timestamp=datetime.now(),
                    alert_type='threshold',
                    severity='warning',
                    message=f'Monthly budget threshold reached: ${monthly_spent:.2f} / ${self.config.monthly_budget:.2f}',
                    current_spend=monthly_spent,
                    budget_limit=self.config.monthly_budget,
                    percentage_used=monthly_spent / self.config.monthly_budget
                )
                self._trigger_alert(alert)
            
            # Check hard limit
            if monthly_spent + estimated_cost > self.config.monthly_budget:
                if self.config.enforcement_level == BudgetEnforcementLevel.HARD:
                    if priority != 'critical' or not self.config.allow_expensive_for_critical:
                        result['allowed'] = False
                        result['reason'] = f"Monthly budget exceeded: ${monthly_spent:.4f} + ${estimated_cost:.4f} > ${self.config.monthly_budget}"
                        return result
                
                alert = BudgetAlert(
                    alert_id=str(uuid.uuid4()),
                    timestamp=datetime.now(),
                    alert_type='exceeded',
                    severity='critical',
                    message=f'Monthly budget exceeded: ${monthly_spent + estimated_cost:.2f} > ${self.config.monthly_budget:.2f}',
                    current_spend=monthly_spent + estimated_cost,
                    budget_limit=self.config.monthly_budget,
                    percentage_used=(monthly_spent + estimated_cost) / self.config.monthly_budget
                )
                self._trigger_alert(alert)
        
        # Check per-request limit
        if self.config.per_request_limit:
            if estimated_cost > self.config.per_request_limit:
                if self.config.enforcement_level == BudgetEnforcementLevel.HARD:
                    if priority != 'critical' or not self.config.allow_expensive_for_critical:
                        result['allowed'] = False
                        result['reason'] = f"Per-request limit exceeded: ${estimated_cost:.4f} > ${self.config.per_request_limit}"
                        return result
        
        return result
    
    def rank_models(
        self,
        candidates: List[ModelCandidate],
        estimated_tokens: int,
        priority: str = "normal"
    ) -> List[ModelCandidate]:
        """
        Rank model candidates by cost/performance tradeoff.
        
        Args:
            candidates: List of ModelCandidate objects
            estimated_tokens: Estimated token count
            priority: Request priority
        
        Returns:
            Ranked list of candidates (best first)
        """
        # Calculate scores based on strategy
        for candidate in candidates:
            score = 0.0
            
            if self.config.cost_strategy == CostStrategy.MINIMIZE:
                # Pure cost minimization (lower cost = higher score)
                max_cost = max(c.estimated_cost for c in candidates)
                if max_cost > 0:
                    score = 1.0 - (candidate.estimated_cost / max_cost)
            
            elif self.config.cost_strategy == CostStrategy.PERFORMANCE:
                # Pure performance (lower latency + higher quality)
                max_latency = max(c.average_latency_ms for c in candidates)
                if max_latency > 0:
                    latency_score = 1.0 - (candidate.average_latency_ms / max_latency)
                else:
                    latency_score = 1.0
                score = (latency_score + candidate.quality_score) / 2
            
            elif self.config.cost_strategy == CostStrategy.BALANCED:
                # Weighted balance of cost, latency, quality
                max_cost = max(c.estimated_cost for c in candidates)
                max_latency = max(c.average_latency_ms for c in candidates)
                
                # Normalize (lower is better for cost and latency)
                cost_score = 1.0 - (candidate.estimated_cost / max_cost) if max_cost > 0 else 1.0
                latency_score = 1.0 - (candidate.average_latency_ms / max_latency) if max_latency > 0 else 1.0
                quality_score = candidate.quality_score
                
                score = (
                    self.config.cost_weight * cost_score +
                    self.config.latency_weight * latency_score +
                    self.config.quality_weight * quality_score
                )
            
            elif self.config.cost_strategy == CostStrategy.ADAPTIVE:
                # Adapt based on remaining budget
                daily_spent = self.cost_tracker.get_current_period_cost()
                
                if self.config.daily_budget:
                    budget_used_pct = daily_spent / self.config.daily_budget
                    
                    # As budget depletes, weight cost more heavily
                    adaptive_cost_weight = 0.3 + (0.5 * budget_used_pct)  # 0.3 -> 0.8
                    adaptive_quality_weight = 0.5 - (0.3 * budget_used_pct)  # 0.5 -> 0.2
                    adaptive_latency_weight = 0.2
                else:
                    # No budget limit, use balanced weights
                    adaptive_cost_weight = 0.3
                    adaptive_quality_weight = 0.5
                    adaptive_latency_weight = 0.2
                
                max_cost = max(c.estimated_cost for c in candidates)
                max_latency = max(c.average_latency_ms for c in candidates)
                
                cost_score = 1.0 - (candidate.estimated_cost / max_cost) if max_cost > 0 else 1.0
                latency_score = 1.0 - (candidate.average_latency_ms / max_latency) if max_latency > 0 else 1.0
                quality_score = candidate.quality_score
                
                score = (
                    adaptive_cost_weight * cost_score +
                    adaptive_latency_weight * latency_score +
                    adaptive_quality_weight * quality_score
                )
            
            candidate.score = score
        
        # Sort by score (descending)
        ranked = sorted(candidates, key=lambda c: c.score, reverse=True)
        
        # If critical priority, prefer quality over cost
        if priority == 'critical' and self.config.allow_expensive_for_critical:
            ranked = sorted(candidates, key=lambda c: c.quality_score, reverse=True)
        
        return ranked
    
    def select_model(
        self,
        candidates: List[ModelCandidate],
        estimated_tokens: int,
        priority: str = "normal"
    ) -> Optional[ModelCandidate]:
        """
        Select the best model based on cost and performance.
        
        Args:
            candidates: List of available models
            estimated_tokens: Estimated token count
            priority: Request priority
        
        Returns:
            Selected model or None if budget exceeded
        """
        if not candidates:
            return None
        
        # Rank candidates
        ranked = self.rank_models(candidates, estimated_tokens, priority)
        
        # Try each candidate in order until budget allows
        for candidate in ranked:
            budget_check = self.check_budget(
                estimated_cost=candidate.estimated_cost,
                priority=priority
            )
            
            if budget_check['allowed']:
                return candidate
        
        # No candidate within budget
        return None
    
    def get_fallback_model(
        self,
        failed_model: str,
        candidates: List[ModelCandidate],
        max_cost: Optional[float] = None
    ) -> Optional[ModelCandidate]:
        """
        Get a cheaper fallback model after failure.
        
        Args:
            failed_model: Model that failed
            candidates: Available fallback options
            max_cost: Maximum cost for fallback
        
        Returns:
            Cheaper fallback model or None
        """
        if not self.config.fallback_to_cheaper_on_budget:
            return None
        
        # Filter to cheaper models
        cheaper = [
            c for c in candidates
            if c.model != failed_model and
            (max_cost is None or c.estimated_cost <= max_cost)
        ]
        
        if not cheaper:
            return None
        
        # Return cheapest option
        return min(cheaper, key=lambda c: c.estimated_cost)
    
    def estimate_request_cost(
        self,
        provider: str,
        model: str,
        input_tokens: int,
        output_tokens: int
    ) -> CostEstimate:
        """
        Estimate cost for a request.
        
        Args:
            provider: Provider name
            model: Model name
            input_tokens: Input token count
            output_tokens: Output token count
        
        Returns:
            CostEstimate object
        """
        return self.cost_tracker.estimate_cost(
            model_name=model,
            estimated_input_tokens=input_tokens,
            estimated_output_tokens=output_tokens
        )
    
    def track_actual_cost(
        self,
        provider: str,
        model: str,
        input_tokens: int,
        output_tokens: int,
        metadata: Optional[Dict[str, Any]] = None
    ) -> TokenUsage:
        """
        Track actual cost of a completed request.
        
        Args:
            provider: Provider name
            model: Model name
            input_tokens: Input token count
            output_tokens: Output token count
            metadata: Additional metadata
        
        Returns:
            TokenUsage object with cost
        """
        return self.cost_tracker.record_usage(
            operation_id=metadata.get('request_id', str(uuid.uuid4())) if metadata else str(uuid.uuid4()),
            model_name=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            metadata=metadata or {}
        )
    
    def get_budget_status(self) -> Dict[str, Any]:
        """
        Get current budget status.
        
        Returns:
            Dict with budget information
        """
        daily_cost = self.cost_tracker.get_current_period_cost()
        monthly_cost = self.cost_tracker.get_current_period_cost()  # TODO: separate monthly tracking
        
        status = {
            'daily': {
                'spent': daily_cost,
                'budget': self.config.daily_budget,
                'remaining': None,
                'percentage_used': None
            },
            'monthly': {
                'spent': monthly_cost,
                'budget': self.config.monthly_budget,
                'remaining': None,
                'percentage_used': None
            },
            'enforcement_level': self.config.enforcement_level.value,
            'strategy': self.config.cost_strategy.value
        }
        
        if self.config.daily_budget:
            status['daily']['remaining'] = self.config.daily_budget - daily_cost
            status['daily']['percentage_used'] = (daily_cost / self.config.daily_budget) * 100
        
        if self.config.monthly_budget:
            status['monthly']['remaining'] = self.config.monthly_budget - monthly_cost
            status['monthly']['percentage_used'] = (monthly_cost / self.config.monthly_budget) * 100
        
        return status
    
    def _trigger_alert(self, alert: BudgetAlert) -> None:
        """Trigger registered alert callbacks."""
        for callback in self._alert_callbacks:
            try:
                callback(alert)
            except Exception as e:
                # Don't let callback errors break routing
                print(f"Alert callback error: {e}")
