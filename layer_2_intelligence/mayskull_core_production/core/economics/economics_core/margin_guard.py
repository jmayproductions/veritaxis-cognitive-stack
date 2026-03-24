"""
Margin Guard

Real-time margin protection and enforcement engine.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any
from collections import defaultdict, deque
import logging

from .schemas import MarginRequirement, EconomicDecision


class MarginGuard:
    """
    Real-time margin protection and enforcement.
    
    Features:
    - Margin threshold enforcement
    - Real-time margin monitoring
    - Automatic margin protection
    - Kill-switch for negative margins
    - Dynamic pricing adjustments
    - Margin violation alerts
    - Historical margin tracking
    
    Enforcement Levels:
    - CRITICAL: Negative margin → reject immediately
    - WARNING: Below minimum → optimize or reject
    - WATCH: Below target → optimize
    - HEALTHY: Above target → approve
    
    Integration:
    - ProfitOptimizer: Margin optimization
    - PricingEngine: Dynamic pricing
    - CostEngine: Cost tracking
    - GovernanceCore: Compliance alerts
    
    Usage:
        guard = MarginGuard(
            min_margin=0.1,  # 10% minimum
            target_margin=0.3,  # 30% target
        )
        
        # Check if operation meets margin requirements
        decision = await guard.check_margin(
            revenue=10.0,
            cost=7.0,
        )
        
        # Monitor margin over time
        await guard.record_margin(
            revenue=10.0,
            cost=7.0,
        )
    """
    
    def __init__(
        self,
        min_margin: float = 0.1,  # 10% minimum margin
        target_margin: float = 0.3,  # 30% target margin
        warning_threshold: float = 0.15,  # 15% warning threshold
        max_history: int = 10000,
    ):
        """
        Initialize margin guard.
        
        Args:
            min_margin: Minimum acceptable margin
            target_margin: Target margin
            warning_threshold: Threshold for warnings
            max_history: Maximum history size
        """
        self._min_margin = min_margin
        self._target_margin = target_margin
        self._warning_threshold = warning_threshold
        self._max_history = max_history
        
        # Margin history
        self._margin_history: deque = deque(maxlen=max_history)
        
        # Violations tracking
        self._violations: List[Dict[str, Any]] = []
        
        # Statistics
        self._stats = {
            "total_checks": 0,
            "approved": 0,
            "optimized": 0,
            "denied": 0,
            "violations": 0,
            "critical_violations": 0,
            "total_revenue": 0.0,
            "total_cost": 0.0,
            "total_profit": 0.0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def check_margin(
        self,
        revenue: float,
        cost: float,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Check if operation meets margin requirements.
        
        Args:
            revenue: Expected revenue
            cost: Expected cost
            context: Additional context
            
        Returns:
            Margin check result with decision
        """
        context = context or {}
        
        profit = revenue - cost
        margin = (profit / revenue) if revenue > 0 else -1.0
        
        # Determine decision
        if margin < 0:
            # CRITICAL: Negative margin
            decision = EconomicDecision.DENY
            severity = "CRITICAL"
            rationale = f"Negative margin ({margin:.1%}), operation would lose money"
            
        elif margin < self._min_margin:
            # DENY: Below minimum
            decision = EconomicDecision.DENY
            severity = "HIGH"
            rationale = f"Margin {margin:.1%} below minimum {self._min_margin:.1%}"
            
        elif margin < self._warning_threshold:
            # OPTIMIZE: Below warning threshold
            decision = EconomicDecision.OPTIMIZE
            severity = "MEDIUM"
            rationale = f"Margin {margin:.1%} below warning threshold {self._warning_threshold:.1%}"
            
        elif margin < self._target_margin:
            # OPTIMIZE: Below target
            decision = EconomicDecision.OPTIMIZE
            severity = "LOW"
            rationale = f"Margin {margin:.1%} below target {self._target_margin:.1%}, consider optimization"
            
        else:
            # APPROVE: Meets target
            decision = EconomicDecision.APPROVE
            severity = "NONE"
            rationale = f"Margin {margin:.1%} meets target"
        
        # Track statistics
        async with self._lock:
            self._stats["total_checks"] += 1
            
            if decision == EconomicDecision.APPROVE:
                self._stats["approved"] += 1
            elif decision == EconomicDecision.OPTIMIZE:
                self._stats["optimized"] += 1
            else:
                self._stats["denied"] += 1
            
            # Track violations
            if margin < self._min_margin:
                self._stats["violations"] += 1
                if margin < 0:
                    self._stats["critical_violations"] += 1
                
                self._violations.append({
                    "timestamp": datetime.utcnow().isoformat(),
                    "revenue": revenue,
                    "cost": cost,
                    "margin": margin,
                    "severity": severity,
                })
        
        result = {
            "decision": decision.value,
            "revenue": revenue,
            "cost": cost,
            "profit": profit,
            "margin": margin,
            "severity": severity,
            "rationale": rationale,
            "meets_minimum": margin >= self._min_margin,
            "meets_warning": margin >= self._warning_threshold,
            "meets_target": margin >= self._target_margin,
            "min_required_margin": self._min_margin,
            "target_margin": self._target_margin,
        }
        
        # Log violations
        if decision == EconomicDecision.DENY:
            self._logger.warning(
                f"Margin violation: {rationale} "
                f"(revenue=${revenue:.2f}, cost=${cost:.2f}, margin={margin:.1%})"
            )
        
        return result
    
    async def record_margin(
        self,
        revenue: float,
        cost: float,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Record margin for tracking.
        
        Args:
            revenue: Revenue
            cost: Cost
            metadata: Additional metadata
        """
        profit = revenue - cost
        margin = (profit / revenue) if revenue > 0 else -1.0
        
        record = {
            "timestamp": datetime.utcnow().isoformat(),
            "revenue": revenue,
            "cost": cost,
            "profit": profit,
            "margin": margin,
            "metadata": metadata or {},
        }
        
        async with self._lock:
            self._margin_history.append(record)
            
            # Update totals
            self._stats["total_revenue"] += revenue
            self._stats["total_cost"] += cost
            self._stats["total_profit"] += profit
    
    async def get_margin_requirement(
        self,
        cost: float,
        target_margin: Optional[float] = None,
    ) -> MarginRequirement:
        """
        Calculate margin requirement for given cost.
        
        Args:
            cost: Cost to cover
            target_margin: Target margin (default: self._target_margin)
            
        Returns:
            Margin requirement
        """
        target = target_margin or self._target_margin
        
        # Required revenue = cost / (1 - margin)
        min_revenue = cost / (1 - self._min_margin) if self._min_margin < 1 else float('inf')
        target_revenue = cost / (1 - target) if target < 1 else float('inf')
        
        return MarginRequirement(
            min_revenue=min_revenue,
            target_revenue=target_revenue,
            cost=cost,
            min_margin=self._min_margin,
            target_margin=target,
        )
    
    async def adjust_pricing_for_margin(
        self,
        cost: float,
        current_price: float,
    ) -> Dict[str, Any]:
        """
        Suggest price adjustment to meet margin.
        
        Args:
            cost: Cost
            current_price: Current price
            
        Returns:
            Pricing adjustment recommendation
        """
        current_margin = (current_price - cost) / current_price if current_price > 0 else -1
        
        # Calculate required price for target margin
        required_price = cost / (1 - self._target_margin) if self._target_margin < 1 else float('inf')
        
        # Calculate minimum price
        min_price = cost / (1 - self._min_margin) if self._min_margin < 1 else float('inf')
        
        needs_adjustment = current_margin < self._target_margin
        price_increase = required_price - current_price if needs_adjustment else 0
        
        return {
            "cost": cost,
            "current_price": current_price,
            "current_margin": current_margin,
            "required_price": required_price,
            "minimum_price": min_price,
            "needs_adjustment": needs_adjustment,
            "price_increase": price_increase,
            "increase_percentage": (price_increase / current_price * 100) if current_price > 0 else 0,
        }
    
    async def get_margin_statistics(self) -> Dict[str, Any]:
        """Get margin statistics."""
        async with self._lock:
            total_checks = self._stats["total_checks"]
            
            if total_checks == 0:
                return {
                    **self._stats,
                    "average_margin": 0.0,
                    "approval_rate": 0.0,
                    "violation_rate": 0.0,
                }
            
            overall_margin = (
                (self._stats["total_profit"] / self._stats["total_revenue"])
                if self._stats["total_revenue"] > 0
                else 0.0
            )
            
            return {
                **self._stats,
                "average_margin": overall_margin,
                "approval_rate": self._stats["approved"] / total_checks,
                "optimization_rate": self._stats["optimized"] / total_checks,
                "denial_rate": self._stats["denied"] / total_checks,
                "violation_rate": self._stats["violations"] / total_checks,
            }
    
    async def get_recent_violations(
        self,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """Get recent margin violations."""
        async with self._lock:
            return list(self._violations[-limit:])
    
    async def get_margin_trend(
        self,
        window: int = 100,
    ) -> Dict[str, Any]:
        """
        Get margin trend.
        
        Args:
            window: Number of recent operations to analyze
            
        Returns:
            Margin trend analysis
        """
        async with self._lock:
            recent = list(self._margin_history)[-window:]
            
            if not recent:
                return {
                    "window_size": 0,
                    "average_margin": 0.0,
                    "min_margin": 0.0,
                    "max_margin": 0.0,
                }
            
            margins = [r["margin"] for r in recent]
            
            return {
                "window_size": len(recent),
                "average_margin": sum(margins) / len(margins),
                "min_margin": min(margins),
                "max_margin": max(margins),
                "below_target_count": sum(1 for m in margins if m < self._target_margin),
                "below_minimum_count": sum(1 for m in margins if m < self._min_margin),
                "negative_count": sum(1 for m in margins if m < 0),
            }
    
    def update_thresholds(
        self,
        min_margin: Optional[float] = None,
        target_margin: Optional[float] = None,
        warning_threshold: Optional[float] = None,
    ) -> None:
        """Update margin thresholds."""
        if min_margin is not None:
            self._min_margin = min_margin
        if target_margin is not None:
            self._target_margin = target_margin
        if warning_threshold is not None:
            self._warning_threshold = warning_threshold
        
        self._logger.info(
            f"Updated thresholds: min={self._min_margin:.1%}, "
            f"target={self._target_margin:.1%}, warning={self._warning_threshold:.1%}"
        )
