"""
Cost Engine

Unified cost computation and tracking for AI operations.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import defaultdict
import logging

from .schemas import (
    CostCategory,
    TokenCost,
    ComputeCost,
    CostBreakdown,
)


class CostEngine:
    """
    Unified cost computation engine for AI operations.
    
    Features:
    - Real-time cost tracking
    - Multi-dimensional cost modeling (token, compute, memory, etc.)
    - Cost breakdown and analysis
    - Historical cost tracking
    - Cost prediction
    - Cost optimization recommendations
    
    Cost Categories:
    - TOKEN: Token-based costs (input/output)
    - COMPUTE: GPU/CPU compute costs
    - MEMORY: Memory storage costs
    - ORCHESTRATION: Orchestration overhead
    - INFRASTRUCTURE: Infrastructure costs
    - NETWORK: Network/transfer costs
    
    Integration:
    - ModelIntelligenceCore: Model cost tracking
    - CognitiveRouter: Routing cost analysis
    - MemoryCore: Memory operation costs
    - GovernanceCore: Cost compliance
    
    Usage:
        engine = CostEngine()
        
        # Track token cost
        token_cost = await engine.compute_token_cost(
            model_id="gpt-4",
            input_tokens=1000,
            output_tokens=500,
        )
        
        # Get cost breakdown
        breakdown = await engine.get_cost_breakdown("task_123")
    """
    
    def __init__(
        self,
        enable_tracking: bool = True,
        enable_optimization: bool = True,
    ):
        """
        Initialize cost engine.
        
        Args:
            enable_tracking: Enable cost tracking
            enable_optimization: Enable optimization suggestions
        """
        self._enable_tracking = enable_tracking
        self._enable_optimization = enable_optimization
        
        # Cost tracking
        self._costs: Dict[str, CostBreakdown] = {}
        self._cost_history: List[CostBreakdown] = []
        
        # Model pricing (per 1K tokens)
        self._model_pricing = {
            "gpt-4": {"input": 0.03, "output": 0.06},
            "gpt-4-turbo": {"input": 0.01, "output": 0.03},
            "gpt-3.5-turbo": {"input": 0.0015, "output": 0.002},
            "claude-3-opus": {"input": 0.015, "output": 0.075},
            "claude-3-sonnet": {"input": 0.003, "output": 0.015},
            "claude-3-haiku": {"input": 0.00025, "output": 0.00125},
            "gemini-pro": {"input": 0.00025, "output": 0.0005},
            "llama-70b": {"input": 0.0007, "output": 0.0009},
        }
        
        # Compute pricing (per second)
        self._compute_pricing = {
            "a100": 3.0,  # $3/hour = $0.000833/sec
            "h100": 5.0,
            "v100": 1.5,
            "t4": 0.5,
            "cpu": 0.1,
        }
        
        # Statistics
        self._stats = {
            "total_operations": 0,
            "total_cost": 0.0,
            "by_category": defaultdict(float),
            "by_model": defaultdict(float),
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def compute_token_cost(
        self,
        model_id: str,
        input_tokens: int,
        output_tokens: int,
    ) -> TokenCost:
        """
        Compute token-based cost.
        
        Args:
            model_id: Model identifier
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            
        Returns:
            Token cost breakdown
        """
        pricing = self._model_pricing.get(model_id, {"input": 0.001, "output": 0.002})
        
        # Cost per 1K tokens
        input_cost_per_1k = pricing["input"]
        output_cost_per_1k = pricing["output"]
        
        # Total costs
        input_cost = (input_tokens / 1000.0) * input_cost_per_1k
        output_cost = (output_tokens / 1000.0) * output_cost_per_1k
        total_cost = input_cost + output_cost
        
        token_cost = TokenCost(
            model_id=model_id,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            input_cost_per_token=input_cost_per_1k / 1000.0,
            output_cost_per_token=output_cost_per_1k / 1000.0,
            total_cost=total_cost,
        )
        
        # Track
        async with self._lock:
            self._stats["by_model"][model_id] += total_cost
            self._stats["by_category"][CostCategory.TOKEN.value] += total_cost
        
        return token_cost
    
    async def compute_compute_cost(
        self,
        compute_type: str,
        instance_type: str,
        duration_seconds: float,
        utilization: float = 1.0,
    ) -> ComputeCost:
        """
        Compute compute-level cost.
        
        Args:
            compute_type: GPU, CPU, TPU
            instance_type: Instance type (a100, h100, etc.)
            duration_seconds: Duration in seconds
            utilization: Utilization rate (0.0-1.0)
            
        Returns:
            Compute cost
        """
        cost_per_hour = self._compute_pricing.get(instance_type, 1.0)
        cost_per_second = cost_per_hour / 3600.0
        
        total_cost = duration_seconds * cost_per_second * utilization
        
        compute_cost = ComputeCost(
            compute_type=compute_type,
            instance_type=instance_type,
            duration_seconds=duration_seconds,
            cost_per_second=cost_per_second,
            total_cost=total_cost,
            utilization=utilization,
        )
        
        # Track
        async with self._lock:
            self._stats["by_category"][CostCategory.COMPUTE.value] += total_cost
        
        return compute_cost
    
    async def track_operation_cost(
        self,
        task_id: str,
        token_cost: float = 0.0,
        compute_cost: float = 0.0,
        memory_cost: float = 0.0,
        orchestration_cost: float = 0.0,
        infrastructure_cost: float = 0.0,
        network_cost: float = 0.0,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> CostBreakdown:
        """
        Track complete operation cost.
        
        Args:
            task_id: Task identifier
            token_cost: Token costs
            compute_cost: Compute costs
            memory_cost: Memory costs
            orchestration_cost: Orchestration costs
            infrastructure_cost: Infrastructure costs
            network_cost: Network costs
            metadata: Additional metadata
            
        Returns:
            Cost breakdown
        """
        total_cost = (
            token_cost +
            compute_cost +
            memory_cost +
            orchestration_cost +
            infrastructure_cost +
            network_cost
        )
        
        breakdown = CostBreakdown(
            task_id=task_id,
            timestamp=datetime.utcnow(),
            token_cost=token_cost,
            compute_cost=compute_cost,
            memory_cost=memory_cost,
            orchestration_cost=orchestration_cost,
            infrastructure_cost=infrastructure_cost,
            network_cost=network_cost,
            total_cost=total_cost,
            metadata=metadata or {},
        )
        
        async with self._lock:
            self._costs[task_id] = breakdown
            self._cost_history.append(breakdown)
            
            # Limit history
            if len(self._cost_history) > 10000:
                self._cost_history = self._cost_history[-10000:]
            
            self._stats["total_operations"] += 1
            self._stats["total_cost"] += total_cost
        
        self._logger.debug(f"Tracked cost for {task_id}: ${total_cost:.6f}")
        
        return breakdown
    
    async def get_cost_breakdown(
        self,
        task_id: str,
    ) -> Optional[CostBreakdown]:
        """Get cost breakdown for task."""
        return self._costs.get(task_id)
    
    async def predict_cost(
        self,
        model_id: str,
        estimated_input_tokens: int,
        estimated_output_tokens: int,
        estimated_compute_seconds: float = 0.0,
        compute_type: str = "a100",
    ) -> float:
        """
        Predict total cost for operation.
        
        Args:
            model_id: Model to use
            estimated_input_tokens: Estimated input tokens
            estimated_output_tokens: Estimated output tokens
            estimated_compute_seconds: Estimated compute time
            compute_type: Compute instance type
            
        Returns:
            Predicted total cost
        """
        # Token cost
        token_cost = await self.compute_token_cost(
            model_id,
            estimated_input_tokens,
            estimated_output_tokens,
        )
        
        # Compute cost
        compute_cost = 0.0
        if estimated_compute_seconds > 0:
            compute = await self.compute_compute_cost(
                "GPU",
                compute_type,
                estimated_compute_seconds,
            )
            compute_cost = compute.total_cost
        
        return token_cost.total_cost + compute_cost
    
    async def get_cost_statistics(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """
        Get cost statistics for time period.
        
        Args:
            start_time: Start time filter
            end_time: End time filter
            
        Returns:
            Cost statistics
        """
        async with self._lock:
            costs = self._cost_history
            
            # Filter by time
            if start_time or end_time:
                if start_time:
                    costs = [c for c in costs if c.timestamp >= start_time]
                if end_time:
                    costs = [c for c in costs if c.timestamp <= end_time]
            
            if not costs:
                return {
                    "total_operations": 0,
                    "total_cost": 0.0,
                    "average_cost": 0.0,
                    "by_category": {},
                }
            
            total_cost = sum(c.total_cost for c in costs)
            
            # Breakdown by category
            by_category = {
                "token": sum(c.token_cost for c in costs),
                "compute": sum(c.compute_cost for c in costs),
                "memory": sum(c.memory_cost for c in costs),
                "orchestration": sum(c.orchestration_cost for c in costs),
                "infrastructure": sum(c.infrastructure_cost for c in costs),
                "network": sum(c.network_cost for c in costs),
            }
            
            return {
                "total_operations": len(costs),
                "total_cost": total_cost,
                "average_cost": total_cost / len(costs),
                "by_category": by_category,
                "period_start": costs[0].timestamp.isoformat() if costs else None,
                "period_end": costs[-1].timestamp.isoformat() if costs else None,
            }
    
    async def get_optimization_suggestions(
        self,
        task_id: str,
    ) -> List[Dict[str, Any]]:
        """
        Get cost optimization suggestions.
        
        Args:
            task_id: Task to analyze
            
        Returns:
            List of optimization suggestions
        """
        if not self._enable_optimization:
            return []
        
        breakdown = self._costs.get(task_id)
        if not breakdown:
            return []
        
        suggestions = []
        
        # High token cost
        if breakdown.token_cost > breakdown.total_cost * 0.7:
            suggestions.append({
                "type": "token_optimization",
                "priority": "high",
                "suggestion": "Consider using a cheaper model or reducing context size",
                "potential_savings": breakdown.token_cost * 0.3,
            })
        
        # High compute cost
        if breakdown.compute_cost > breakdown.total_cost * 0.5:
            suggestions.append({
                "type": "compute_optimization",
                "priority": "high",
                "suggestion": "Consider batch processing or smaller instance type",
                "potential_savings": breakdown.compute_cost * 0.2,
            })
        
        # Memory cost
        if breakdown.memory_cost > 0.01:
            suggestions.append({
                "type": "memory_optimization",
                "priority": "medium",
                "suggestion": "Optimize memory usage or implement caching",
                "potential_savings": breakdown.memory_cost * 0.4,
            })
        
        return suggestions
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get cost engine statistics."""
        async with self._lock:
            return dict(self._stats)
    
    def update_model_pricing(
        self,
        model_id: str,
        input_cost_per_1k: float,
        output_cost_per_1k: float,
    ) -> None:
        """Update pricing for a model."""
        self._model_pricing[model_id] = {
            "input": input_cost_per_1k,
            "output": output_cost_per_1k,
        }
        self._logger.info(f"Updated pricing for {model_id}")
