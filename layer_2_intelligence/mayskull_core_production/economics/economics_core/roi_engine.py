"""
ROI Engine

Return-on-Intelligence modeling and value estimation.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import defaultdict
import logging

from .schemas import (
    ROIEstimate,
    ValueTier,
)


class ROIEngine:
    """
    Return-on-Intelligence (ROI) modeling engine.
    
    Features:
    - Task value estimation
    - ROI calculation and prediction
    - Business impact scoring
    - Opportunity cost modeling
    - Value tier classification
    - Historical ROI tracking
    - ROI-based prioritization
    
    Value Metrics:
    - Estimated value: Business value of outcome
    - Estimated cost: Total cost of operation
    - ROI: (value - cost) / cost
    - Business impact: Strategic importance (0.0-1.0)
    - Opportunity cost: Cost of not doing it
    
    Integration:
    - CostEngine: Cost data
    - EconomicRouter: ROI-based routing
    - ProfitOptimizer: Profit maximization
    - BudgetAllocator: Budget prioritization
    
    Usage:
        roi = ROIEngine()
        
        # Estimate ROI
        estimate = await roi.estimate_roi(
            task_id="generate_report",
            estimated_cost=0.50,
            task_type="analysis",
            business_priority="high",
        )
        
        # Check if worthwhile
        if estimate.estimated_roi > 2.0:
            # Proceed - good ROI
            pass
    """
    
    def __init__(
        self,
        enable_tracking: bool = True,
        enable_learning: bool = True,
    ):
        """
        Initialize ROI engine.
        
        Args:
            enable_tracking: Enable ROI tracking
            enable_learning: Enable learning from outcomes
        """
        self._enable_tracking = enable_tracking
        self._enable_learning = enable_learning
        
        # ROI tracking
        self._estimates: Dict[str, ROIEstimate] = {}
        self._roi_history: List[ROIEstimate] = []
        
        # Value models (task type -> base value)
        self._value_models = {
            "code_generation": 10.0,
            "analysis": 15.0,
            "summary": 5.0,
            "translation": 3.0,
            "qa": 2.0,
            "chat": 1.0,
            "search": 4.0,
            "classification": 2.0,
            "extraction": 8.0,
            "generation": 7.0,
        }
        
        # Business impact multipliers
        self._impact_multipliers = {
            "critical": 5.0,
            "high": 3.0,
            "medium": 1.5,
            "low": 1.0,
            "negligible": 0.5,
        }
        
        # Statistics
        self._stats = {
            "total_estimates": 0,
            "positive_roi_count": 0,
            "negative_roi_count": 0,
            "average_roi": 0.0,
            "by_value_tier": defaultdict(int),
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def estimate_roi(
        self,
        task_id: str,
        estimated_cost: float,
        task_type: str,
        business_priority: str = "medium",
        context: Optional[Dict[str, Any]] = None,
    ) -> ROIEstimate:
        """
        Estimate ROI for a task.
        
        Args:
            task_id: Task identifier
            estimated_cost: Estimated cost
            task_type: Type of task
            business_priority: Business priority (critical, high, medium, low)
            context: Additional context
            
        Returns:
            ROI estimate
        """
        context = context or {}
        
        # Base value from task type
        base_value = self._value_models.get(task_type, 5.0)
        
        # Apply business impact multiplier
        impact_multiplier = self._impact_multipliers.get(business_priority, 1.0)
        
        # Estimate value
        estimated_value = base_value * impact_multiplier
        
        # Apply context modifiers
        if context.get("user_tier") == "enterprise":
            estimated_value *= 1.5
        elif context.get("user_tier") == "premium":
            estimated_value *= 1.2
        
        # Custom value override
        if "custom_value" in context:
            estimated_value = context["custom_value"]
        
        # Calculate ROI
        if estimated_cost > 0:
            estimated_roi = (estimated_value - estimated_cost) / estimated_cost
        else:
            estimated_roi = float('inf')
        
        # Business impact score (0.0-1.0)
        business_impact = self._calculate_business_impact(
            task_type,
            business_priority,
            context,
        )
        
        # Opportunity cost (cost of NOT doing it)
        opportunity_cost = self._calculate_opportunity_cost(
            estimated_value,
            business_priority,
            context,
        )
        
        # Value tier
        value_tier = self._classify_value_tier(estimated_value, estimated_cost)
        
        # Confidence (0.0-1.0)
        confidence = self._calculate_confidence(task_type, context)
        
        estimate = ROIEstimate(
            task_id=task_id,
            estimated_cost=estimated_cost,
            estimated_value=estimated_value,
            estimated_roi=estimated_roi,
            confidence=confidence,
            value_tier=value_tier,
            business_impact=business_impact,
            opportunity_cost=opportunity_cost,
            metadata={
                "task_type": task_type,
                "business_priority": business_priority,
                "context": context,
            },
        )
        
        # Track
        async with self._lock:
            self._estimates[task_id] = estimate
            self._roi_history.append(estimate)
            
            if len(self._roi_history) > 10000:
                self._roi_history = self._roi_history[-10000:]
            
            self._stats["total_estimates"] += 1
            if estimated_roi > 0:
                self._stats["positive_roi_count"] += 1
            else:
                self._stats["negative_roi_count"] += 1
            
            self._stats["by_value_tier"][value_tier.value] += 1
        
        self._logger.debug(
            f"Estimated ROI for {task_id}: "
            f"value=${estimated_value:.2f}, cost=${estimated_cost:.2f}, ROI={estimated_roi:.2f}x"
        )
        
        return estimate
    
    def _calculate_business_impact(
        self,
        task_type: str,
        business_priority: str,
        context: Dict[str, Any],
    ) -> float:
        """Calculate business impact score (0.0-1.0)."""
        # Base impact from priority
        priority_scores = {
            "critical": 1.0,
            "high": 0.8,
            "medium": 0.5,
            "low": 0.3,
            "negligible": 0.1,
        }
        
        impact = priority_scores.get(business_priority, 0.5)
        
        # Adjust for task type
        high_impact_tasks = {"code_generation", "analysis", "extraction"}
        if task_type in high_impact_tasks:
            impact *= 1.2
        
        # Context modifiers
        if context.get("revenue_generating"):
            impact *= 1.3
        if context.get("customer_facing"):
            impact *= 1.2
        
        return min(impact, 1.0)
    
    def _calculate_opportunity_cost(
        self,
        estimated_value: float,
        business_priority: str,
        context: Dict[str, Any],
    ) -> float:
        """Calculate opportunity cost of not executing."""
        # Base opportunity cost = portion of value lost
        opportunity_cost = estimated_value * 0.5
        
        # Higher for critical tasks
        if business_priority == "critical":
            opportunity_cost = estimated_value * 0.9
        elif business_priority == "high":
            opportunity_cost = estimated_value * 0.7
        
        # Time sensitivity
        if context.get("time_sensitive"):
            opportunity_cost *= 1.5
        
        return opportunity_cost
    
    def _classify_value_tier(
        self,
        estimated_value: float,
        estimated_cost: float,
    ) -> ValueTier:
        """Classify task into value tier."""
        roi = (estimated_value - estimated_cost) / estimated_cost if estimated_cost > 0 else 0
        
        if roi >= 10.0 or estimated_value >= 50.0:
            return ValueTier.CRITICAL
        elif roi >= 5.0 or estimated_value >= 20.0:
            return ValueTier.HIGH
        elif roi >= 2.0 or estimated_value >= 5.0:
            return ValueTier.STANDARD
        elif roi >= 0.5:
            return ValueTier.LOW
        else:
            return ValueTier.NEGLIGIBLE
    
    def _calculate_confidence(
        self,
        task_type: str,
        context: Dict[str, Any],
    ) -> float:
        """Calculate confidence in estimate (0.0-1.0)."""
        # Base confidence
        confidence = 0.7
        
        # Higher confidence for known task types
        if task_type in self._value_models:
            confidence += 0.1
        
        # Historical data increases confidence
        if context.get("similar_tasks_count", 0) > 10:
            confidence += 0.1
        
        # User feedback increases confidence
        if context.get("has_feedback"):
            confidence += 0.1
        
        return min(confidence, 1.0)
    
    async def record_actual_outcome(
        self,
        task_id: str,
        actual_cost: float,
        actual_value: float,
    ) -> None:
        """
        Record actual outcome for learning.
        
        Args:
            task_id: Task identifier
            actual_cost: Actual cost incurred
            actual_value: Actual value delivered
        """
        if not self._enable_learning:
            return
        
        estimate = self._estimates.get(task_id)
        if not estimate:
            return
        
        # Calculate accuracy
        cost_accuracy = 1.0 - abs(actual_cost - estimate.estimated_cost) / max(estimate.estimated_cost, 0.01)
        value_accuracy = 1.0 - abs(actual_value - estimate.estimated_value) / max(estimate.estimated_value, 0.01)
        
        # Update models (simplified learning)
        task_type = estimate.metadata.get("task_type")
        if task_type and task_type in self._value_models:
            # Exponential moving average
            alpha = 0.1
            self._value_models[task_type] = (
                alpha * actual_value +
                (1 - alpha) * self._value_models[task_type]
            )
        
        self._logger.info(
            f"Recorded outcome for {task_id}: "
            f"cost_accuracy={cost_accuracy:.2f}, value_accuracy={value_accuracy:.2f}"
        )
    
    async def get_roi_estimate(
        self,
        task_id: str,
    ) -> Optional[ROIEstimate]:
        """Get ROI estimate for task."""
        return self._estimates.get(task_id)
    
    async def get_top_roi_tasks(
        self,
        limit: int = 10,
    ) -> List[ROIEstimate]:
        """
        Get tasks with highest ROI.
        
        Args:
            limit: Maximum tasks to return
            
        Returns:
            List of top ROI estimates
        """
        async with self._lock:
            sorted_estimates = sorted(
                self._roi_history,
                key=lambda e: e.estimated_roi,
                reverse=True,
            )
            return sorted_estimates[:limit]
    
    async def should_execute(
        self,
        task_id: str,
        min_roi: float = 0.5,
        min_value: float = 1.0,
    ) -> Dict[str, Any]:
        """
        Determine if task should be executed based on ROI.
        
        Args:
            task_id: Task to evaluate
            min_roi: Minimum acceptable ROI
            min_value: Minimum acceptable value
            
        Returns:
            Decision with rationale
        """
        estimate = self._estimates.get(task_id)
        if not estimate:
            return {
                "execute": False,
                "reason": "No ROI estimate available",
            }
        
        # Check ROI threshold
        if estimate.estimated_roi < min_roi:
            return {
                "execute": False,
                "reason": f"ROI {estimate.estimated_roi:.2f} below threshold {min_roi}",
                "roi": estimate.estimated_roi,
            }
        
        # Check value threshold
        if estimate.estimated_value < min_value:
            return {
                "execute": False,
                "reason": f"Value ${estimate.estimated_value:.2f} below threshold ${min_value}",
                "value": estimate.estimated_value,
            }
        
        # Consider opportunity cost
        if estimate.opportunity_cost > estimate.estimated_value * 1.5:
            return {
                "execute": True,
                "reason": "High opportunity cost of not executing",
                "roi": estimate.estimated_roi,
                "priority": "high",
            }
        
        return {
            "execute": True,
            "reason": f"ROI {estimate.estimated_roi:.2f}x meets threshold",
            "roi": estimate.estimated_roi,
            "value": estimate.estimated_value,
            "priority": "normal",
        }
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get ROI engine statistics."""
        async with self._lock:
            # Calculate average ROI
            if self._roi_history:
                avg_roi = sum(e.estimated_roi for e in self._roi_history) / len(self._roi_history)
                self._stats["average_roi"] = avg_roi
            
            return dict(self._stats)
    
    def update_value_model(
        self,
        task_type: str,
        base_value: float,
    ) -> None:
        """Update value model for task type."""
        self._value_models[task_type] = base_value
        self._logger.info(f"Updated value model for {task_type}: ${base_value}")
