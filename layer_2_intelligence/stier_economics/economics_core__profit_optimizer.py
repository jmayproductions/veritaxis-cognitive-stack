"""
Profit Optimizer

Profit maximization and value optimization engine.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from collections import defaultdict
import logging

from .schemas import ProfitMetrics, EconomicDecision


class ProfitOptimizer:
    """
    Profit maximization and optimization engine.
    
    Features:
    - Profit-aware routing
    - Model selection optimization
    - Resource allocation optimization
    - Margin maximization
    - Value optimization
    - Trade-off analysis
    - Multi-objective optimization
    
    Optimization Goals:
    - Maximize profit = revenue - cost
    - Maximize margin = profit / revenue
    - Maximize ROI = (value - cost) / cost
    - Maximize throughput at target margin
    - Minimize cost at target quality
    
    Integration:
    - CostEngine: Cost optimization
    - ROIEngine: Value optimization
    - PricingEngine: Revenue optimization
    - MarginGuard: Margin enforcement
    
    Usage:
        optimizer = ProfitOptimizer()
        
        # Optimize model selection
        best_model = await optimizer.optimize_model_selection(
            task="summarization",
            quality_threshold=0.8,
            budget=1.0,
        )
        
        # Optimize resource allocation
        allocation = await optimizer.optimize_resources(
            tasks=[...],
            total_budget=100.0,
        )
    """
    
    def __init__(
        self,
        target_margin: float = 0.3,  # 30% target margin
        min_margin: float = 0.1,  # 10% minimum margin
    ):
        """
        Initialize profit optimizer.
        
        Args:
            target_margin: Target profit margin
            min_margin: Minimum acceptable margin
        """
        self._target_margin = target_margin
        self._min_margin = min_margin
        
        # Model performance data (quality vs cost)
        self._model_profiles = {
            "gpt-4": {"quality": 0.95, "cost_per_unit": 0.03, "speed": 0.6},
            "gpt-4-turbo": {"quality": 0.92, "cost_per_unit": 0.01, "speed": 0.8},
            "gpt-3.5-turbo": {"quality": 0.85, "cost_per_unit": 0.0015, "speed": 1.0},
            "claude-3-opus": {"quality": 0.94, "cost_per_unit": 0.015, "speed": 0.7},
            "claude-3-sonnet": {"quality": 0.88, "cost_per_unit": 0.003, "speed": 0.9},
            "claude-3-haiku": {"quality": 0.80, "cost_per_unit": 0.00025, "speed": 1.0},
        }
        
        # Optimization history
        self._optimization_history: List[Dict[str, Any]] = []
        
        # Statistics
        self._stats = {
            "total_optimizations": 0,
            "profit_improvements": 0,
            "cost_savings": 0.0,
            "revenue_increases": 0.0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def optimize_model_selection(
        self,
        task: str,
        quality_threshold: float,
        budget: float,
        revenue: float,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Optimize model selection for profit.
        
        Args:
            task: Task type
            quality_threshold: Minimum acceptable quality
            budget: Maximum cost budget
            revenue: Expected revenue
            context: Additional context
            
        Returns:
            Optimization result with model recommendation
        """
        context = context or {}
        
        # Filter models meeting quality threshold
        viable_models = {
            model_id: profile
            for model_id, profile in self._model_profiles.items()
            if profile["quality"] >= quality_threshold
            and profile["cost_per_unit"] <= budget
        }
        
        if not viable_models:
            return {
                "success": False,
                "reason": "No models meet quality and budget constraints",
                "quality_threshold": quality_threshold,
                "budget": budget,
            }
        
        # Calculate profit for each model
        model_profits = {}
        for model_id, profile in viable_models.items():
            cost = profile["cost_per_unit"]
            profit = revenue - cost
            margin = profit / revenue if revenue > 0 else 0
            
            # Profit score (considers profit, margin, quality)
            profit_score = (
                profit * 0.5 +  # Raw profit
                margin * revenue * 0.3 +  # Margin component
                profile["quality"] * 10 * 0.2  # Quality bonus
            )
            
            model_profits[model_id] = {
                "model_id": model_id,
                "cost": cost,
                "profit": profit,
                "margin": margin,
                "quality": profile["quality"],
                "speed": profile["speed"],
                "profit_score": profit_score,
            }
        
        # Select model with highest profit score
        best_model = max(
            model_profits.values(),
            key=lambda x: x["profit_score"],
        )
        
        # Track optimization
        async with self._lock:
            self._stats["total_optimizations"] += 1
            self._optimization_history.append({
                "timestamp": datetime.utcnow().isoformat(),
                "type": "model_selection",
                "result": best_model,
            })
        
        self._logger.info(
            f"Optimized model selection: {best_model['model_id']} "
            f"(profit=${best_model['profit']:.4f}, margin={best_model['margin']:.2%})"
        )
        
        return {
            "success": True,
            "recommended_model": best_model["model_id"],
            "expected_cost": best_model["cost"],
            "expected_profit": best_model["profit"],
            "expected_margin": best_model["margin"],
            "quality": best_model["quality"],
            "alternatives": sorted(
                model_profits.values(),
                key=lambda x: x["profit_score"],
                reverse=True,
            )[:3],
        }
    
    async def optimize_cost_quality_tradeoff(
        self,
        target_quality: float,
        max_cost: float,
    ) -> Dict[str, Any]:
        """
        Optimize cost-quality trade-off.
        
        Args:
            target_quality: Target quality level
            max_cost: Maximum acceptable cost
            
        Returns:
            Optimization result
        """
        # Find models within cost constraint
        candidates = [
            (model_id, profile)
            for model_id, profile in self._model_profiles.items()
            if profile["cost_per_unit"] <= max_cost
        ]
        
        if not candidates:
            return {
                "success": False,
                "reason": "No models within cost constraint",
            }
        
        # Find best quality within budget
        best = max(candidates, key=lambda x: x[1]["quality"])
        model_id, profile = best
        
        # Check if meets target
        meets_target = profile["quality"] >= target_quality
        
        return {
            "success": meets_target,
            "model_id": model_id,
            "quality": profile["quality"],
            "cost": profile["cost_per_unit"],
            "meets_target": meets_target,
            "quality_gap": target_quality - profile["quality"] if not meets_target else 0,
        }
    
    async def optimize_resources(
        self,
        tasks: List[Dict[str, Any]],
        total_budget: float,
    ) -> Dict[str, Any]:
        """
        Optimize resource allocation across tasks.
        
        Args:
            tasks: List of tasks with value and cost estimates
            total_budget: Total budget available
            
        Returns:
            Optimal allocation
        """
        # Sort tasks by ROI (value/cost ratio)
        tasks_with_roi = [
            {
                **task,
                "roi": task["value"] / task["cost"] if task["cost"] > 0 else float('inf'),
            }
            for task in tasks
        ]
        
        sorted_tasks = sorted(
            tasks_with_roi,
            key=lambda t: t["roi"],
            reverse=True,
        )
        
        # Greedy allocation (highest ROI first)
        allocated = []
        remaining_budget = total_budget
        total_value = 0.0
        
        for task in sorted_tasks:
            if task["cost"] <= remaining_budget:
                allocated.append(task)
                remaining_budget -= task["cost"]
                total_value += task["value"]
        
        total_cost = total_budget - remaining_budget
        profit = total_value - total_cost
        margin = profit / total_value if total_value > 0 else 0
        
        return {
            "allocated_tasks": len(allocated),
            "total_tasks": len(tasks),
            "total_cost": total_cost,
            "total_value": total_value,
            "total_profit": profit,
            "margin": margin,
            "utilization": total_cost / total_budget,
            "tasks": allocated,
        }
    
    async def calculate_profit_metrics(
        self,
        revenue: float,
        costs: Dict[str, float],
    ) -> ProfitMetrics:
        """
        Calculate comprehensive profit metrics.
        
        Args:
            revenue: Total revenue
            costs: Cost breakdown
            
        Returns:
            Profit metrics
        """
        total_cost = sum(costs.values())
        gross_profit = revenue - total_cost
        margin_percentage = (gross_profit / revenue * 100) if revenue > 0 else 0
        roi = (gross_profit / total_cost) if total_cost > 0 else 0
        
        return ProfitMetrics(
            revenue=revenue,
            total_cost=total_cost,
            gross_profit=gross_profit,
            margin_percentage=margin_percentage,
            roi=roi,
            breakdown=costs,
        )
    
    async def recommend_pricing(
        self,
        cost: float,
        target_margin: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Recommend pricing based on cost and target margin.
        
        Args:
            cost: Cost to cover
            target_margin: Target profit margin (default: self._target_margin)
            
        Returns:
            Pricing recommendation
        """
        target = target_margin or self._target_margin
        
        # Calculate required revenue for target margin
        # margin = (revenue - cost) / revenue
        # margin * revenue = revenue - cost
        # revenue * (1 - margin) = cost
        # revenue = cost / (1 - margin)
        
        required_revenue = cost / (1 - target)
        recommended_price = required_revenue
        
        # Also calculate for min margin
        min_revenue = cost / (1 - self._min_margin)
        min_price = min_revenue
        
        return {
            "cost": cost,
            "target_margin": target,
            "recommended_price": recommended_price,
            "minimum_price": min_price,
            "expected_profit": recommended_price - cost,
        }
    
    async def evaluate_profitability(
        self,
        revenue: float,
        cost: float,
    ) -> Dict[str, Any]:
        """
        Evaluate profitability of an operation.
        
        Args:
            revenue: Expected revenue
            cost: Expected cost
            
        Returns:
            Profitability evaluation
        """
        profit = revenue - cost
        margin = (profit / revenue) if revenue > 0 else 0
        roi = (profit / cost) if cost > 0 else 0
        
        # Decision
        if margin < self._min_margin:
            decision = EconomicDecision.DENY
            rationale = f"Margin {margin:.1%} below minimum {self._min_margin:.1%}"
        elif margin < self._target_margin:
            decision = EconomicDecision.OPTIMIZE
            rationale = f"Margin {margin:.1%} below target {self._target_margin:.1%}, consider optimization"
        else:
            decision = EconomicDecision.APPROVE
            rationale = f"Margin {margin:.1%} meets target"
        
        return {
            "revenue": revenue,
            "cost": cost,
            "profit": profit,
            "margin": margin,
            "roi": roi,
            "decision": decision.value,
            "rationale": rationale,
            "meets_minimum": margin >= self._min_margin,
            "meets_target": margin >= self._target_margin,
        }
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get profit optimizer statistics."""
        async with self._lock:
            return dict(self._stats)
    
    def update_model_profile(
        self,
        model_id: str,
        quality: float,
        cost_per_unit: float,
        speed: float,
    ) -> None:
        """Update model performance profile."""
        self._model_profiles[model_id] = {
            "quality": quality,
            "cost_per_unit": cost_per_unit,
            "speed": speed,
        }
        self._logger.info(f"Updated model profile: {model_id}")
