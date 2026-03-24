"""
Economic Router

Economic-aware routing and orchestration decisions.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
import logging

from .schemas import EconomicContext, EconomicDecisionResult, EconomicDecision
from .cost_engine import CostEngine
from .roi_engine import ROIEngine
from .pricing_engine import PricingEngine
from .profit_optimizer import ProfitOptimizer
from .margin_guard import MarginGuard


class EconomicRouter:
    """
    Economic-aware routing and orchestration engine.
    
    Features:
    - Cost-aware model selection
    - ROI-optimized routing
    - Margin-protected decisions
    - Budget-aware orchestration
    - Profit-maximizing choices
    - Multi-objective optimization
    
    Decision Factors:
    - Cost (minimize)
    - Value (maximize)
    - Quality (meet threshold)
    - Latency (meet SLA)
    - Margin (maintain minimum)
    - Budget (stay within limits)
    
    Integration:
    - CognitiveRouter: Routing decisions
    - ModelIntelligenceCore: Model selection
    - CostEngine: Cost computation
    - ROIEngine: Value estimation
    - PricingEngine: Revenue calculation
    - MarginGuard: Margin enforcement
    
    Usage:
        router = EconomicRouter()
        
        # Make economic routing decision
        decision = await router.route(
            task_type="code_generation",
            quality_threshold=0.8,
            budget=1.0,
            expected_revenue=10.0,
        )
    """
    
    def __init__(
        self,
        cost_engine: Optional[CostEngine] = None,
        roi_engine: Optional[ROIEngine] = None,
        pricing_engine: Optional[PricingEngine] = None,
        profit_optimizer: Optional[ProfitOptimizer] = None,
        margin_guard: Optional[MarginGuard] = None,
    ):
        """
        Initialize economic router.
        
        Args:
            cost_engine: Cost computation engine
            roi_engine: ROI estimation engine
            pricing_engine: Pricing engine
            profit_optimizer: Profit optimizer
            margin_guard: Margin guard
        """
        self._cost_engine = cost_engine or CostEngine()
        self._roi_engine = roi_engine or ROIEngine()
        self._pricing_engine = pricing_engine or PricingEngine()
        self._profit_optimizer = profit_optimizer or ProfitOptimizer()
        self._margin_guard = margin_guard or MarginGuard()
        
        # Routing history
        self._routing_history: List[Dict[str, Any]] = []
        
        # Statistics
        self._stats = {
            "total_routes": 0,
            "approved": 0,
            "optimized": 0,
            "denied": 0,
            "cost_savings": 0.0,
            "margin_improvements": 0.0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def route(
        self,
        task_type: str,
        quality_threshold: float,
        budget: float,
        expected_revenue: float,
        context: Optional[EconomicContext] = None,
    ) -> EconomicDecisionResult:
        """
        Make economic routing decision.
        
        Args:
            task_type: Type of task
            quality_threshold: Minimum quality threshold
            budget: Maximum budget
            expected_revenue: Expected revenue
            context: Economic context
            
        Returns:
            Economic decision result
        """
        # Optimize model selection for profit
        optimization = await self._profit_optimizer.optimize_model_selection(
            task=task_type,
            quality_threshold=quality_threshold,
            budget=budget,
            revenue=expected_revenue,
            context=context.metadata if context else {},
        )
        
        if not optimization["success"]:
            async with self._lock:
                self._stats["total_routes"] += 1
                self._stats["denied"] += 1
            
            return EconomicDecisionResult(
                decision=EconomicDecision.DENY,
                rationale=optimization.get("reason", "No viable options"),
                expected_cost=0.0,
                expected_value=0.0,
                expected_roi=0.0,
                confidence=0.0,
                alternatives=[],
            )
        
        # Get recommended model
        model_id = optimization["recommended_model"]
        expected_cost = optimization["expected_cost"]
        expected_profit = optimization["expected_profit"]
        expected_margin = optimization["expected_margin"]
        
        # Check margin requirements
        margin_check = await self._margin_guard.check_margin(
            revenue=expected_revenue,
            cost=expected_cost,
        )
        
        # Make decision
        if margin_check["decision"] == EconomicDecision.DENY.value:
            decision = EconomicDecision.DENY
            rationale = margin_check["rationale"]
            
            async with self._lock:
                self._stats["denied"] += 1
        
        elif margin_check["decision"] == EconomicDecision.OPTIMIZE.value:
            decision = EconomicDecision.OPTIMIZE
            rationale = f"Model: {model_id}, {margin_check['rationale']}"
            
            async with self._lock:
                self._stats["optimized"] += 1
        
        else:
            decision = EconomicDecision.APPROVE
            rationale = f"Model: {model_id}, margin {expected_margin:.1%} meets requirements"
            
            async with self._lock:
                self._stats["approved"] += 1
        
        # Calculate ROI
        expected_roi = expected_profit / expected_cost if expected_cost > 0 else 0
        
        # Calculate value (profit in this case)
        expected_value = expected_revenue
        
        # Confidence (based on margin above minimum)
        confidence = min(expected_margin / 0.3, 1.0) if expected_margin > 0 else 0.0
        
        result = EconomicDecisionResult(
            decision=decision,
            rationale=rationale,
            expected_cost=expected_cost,
            expected_value=expected_value,
            expected_roi=expected_roi,
            confidence=confidence,
            alternatives=optimization.get("alternatives", []),
            metadata={
                "model_id": model_id,
                "expected_profit": expected_profit,
                "expected_margin": expected_margin,
                "margin_check": margin_check,
            },
        )
        
        # Track routing
        async with self._lock:
            self._stats["total_routes"] += 1
            
            self._routing_history.append({
                "timestamp": datetime.utcnow().isoformat(),
                "task_type": task_type,
                "decision": decision.value,
                "model_id": model_id,
                "cost": expected_cost,
                "revenue": expected_revenue,
                "margin": expected_margin,
            })
        
        self._logger.info(
            f"Economic routing: {decision.value} - {model_id} "
            f"(cost=${expected_cost:.4f}, margin={expected_margin:.1%})"
        )
        
        return result
    
    async def batch_route(
        self,
        tasks: List[Dict[str, Any]],
        total_budget: float,
    ) -> Dict[str, Any]:
        """
        Route multiple tasks with budget constraints.
        
        Args:
            tasks: List of tasks to route
            total_budget: Total budget available
            
        Returns:
            Batch routing result
        """
        # Use profit optimizer for resource allocation
        allocation = await self._profit_optimizer.optimize_resources(
            tasks=tasks,
            total_budget=total_budget,
        )
        
        # Route allocated tasks
        routed_tasks = []
        
        for task in allocation.get("tasks", []):
            decision = await self.route(
                task_type=task.get("type", "unknown"),
                quality_threshold=task.get("quality_threshold", 0.8),
                budget=task.get("cost", 0),
                expected_revenue=task.get("value", 0),
            )
            
            routed_tasks.append({
                "task_id": task.get("id"),
                "decision": decision,
            })
        
        return {
            "total_tasks": len(tasks),
            "allocated_tasks": len(allocation.get("tasks", [])),
            "total_cost": allocation.get("total_cost", 0),
            "total_value": allocation.get("total_value", 0),
            "total_profit": allocation.get("total_profit", 0),
            "margin": allocation.get("margin", 0),
            "routed_tasks": routed_tasks,
        }
    
    async def recommend_optimization(
        self,
        current_cost: float,
        current_quality: float,
        target_margin: float,
    ) -> Dict[str, Any]:
        """
        Recommend optimization to improve economics.
        
        Args:
            current_cost: Current cost
            current_quality: Current quality
            target_margin: Target margin
            
        Returns:
            Optimization recommendations
        """
        recommendations = []
        
        # Calculate required revenue for target margin
        required_revenue = current_cost / (1 - target_margin) if target_margin < 1 else float('inf')
        
        # Cost optimization
        recommendations.append({
            "strategy": "reduce_cost",
            "description": f"Reduce cost to improve margin",
            "target_cost": current_cost * 0.8,  # 20% reduction
            "expected_improvement": "Improve margin by ~8%",
        })
        
        # Revenue optimization
        recommendations.append({
            "strategy": "increase_revenue",
            "description": "Increase pricing to meet target margin",
            "target_revenue": required_revenue,
            "price_increase": required_revenue - (current_cost / 0.7),  # Assuming 30% current margin
        })
        
        # Quality vs cost trade-off
        if current_quality > 0.9:
            recommendations.append({
                "strategy": "lower_quality",
                "description": "Consider lower quality model for cost savings",
                "expected_cost_savings": current_cost * 0.3,  # 30% savings
                "quality_impact": current_quality - 0.1,
            })
        
        return {
            "current_cost": current_cost,
            "current_quality": current_quality,
            "target_margin": target_margin,
            "required_revenue": required_revenue,
            "recommendations": recommendations,
        }
    
    async def get_routing_statistics(self) -> Dict[str, Any]:
        """Get routing statistics."""
        async with self._lock:
            total = self._stats["total_routes"]
            
            if total == 0:
                return {
                    **self._stats,
                    "approval_rate": 0.0,
                    "optimization_rate": 0.0,
                    "denial_rate": 0.0,
                }
            
            return {
                **self._stats,
                "approval_rate": self._stats["approved"] / total,
                "optimization_rate": self._stats["optimized"] / total,
                "denial_rate": self._stats["denied"] / total,
            }
