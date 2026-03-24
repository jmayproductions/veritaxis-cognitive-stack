"""
Compute Economics

Compute-level economic intelligence and optimization.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any
from collections import defaultdict, deque
import logging

from .schemas import ComputeCost


class ComputeEconomics:
    """
    Compute-level economic intelligence and optimization.
    
    Features:
    - Compute cost modeling
    - GPU vs CPU economics
    - Batch size optimization
    - Resource utilization analysis
    - Spot vs on-demand pricing
    - Compute scheduling
    - Cost per inference tracking
    
    Compute Resources:
    - A100: High performance, high cost
    - H100: Highest performance, highest cost
    - V100: Medium performance, medium cost
    - T4: Cost-effective inference
    - CPU: Lowest cost, lowest performance
    
    Integration:
    - CostEngine: Compute cost computation
    - ModelIntelligenceCore: Model requirements
    - BudgetAllocator: Resource allocation
    
    Usage:
        compute_econ = ComputeEconomics()
        
        # Calculate compute cost
        cost = await compute_econ.calculate_compute_cost(
            resource_type="A100",
            duration_seconds=10.0,
        )
        
        # Optimize resource selection
        optimized = await compute_econ.optimize_resource(
            model_size_gb=7.0,
            latency_requirement=1.0,
        )
    """
    
    def __init__(self):
        """Initialize compute economics engine."""
        # Resource pricing (per hour)
        self._resource_pricing = {
            "H100": {"hourly": 5.0, "spot": 2.5, "memory_gb": 80, "performance": 1.0},
            "A100": {"hourly": 3.0, "spot": 1.5, "memory_gb": 40, "performance": 0.8},
            "V100": {"hourly": 1.5, "spot": 0.75, "memory_gb": 16, "performance": 0.5},
            "T4": {"hourly": 0.5, "spot": 0.25, "memory_gb": 16, "performance": 0.3},
            "CPU": {"hourly": 0.1, "spot": 0.05, "memory_gb": 32, "performance": 0.1},
        }
        
        # Model requirements (estimated)
        self._model_requirements = {
            "gpt-4": {"min_memory_gb": 40, "min_performance": 0.8},
            "gpt-3.5-turbo": {"min_memory_gb": 16, "min_performance": 0.5},
            "claude-3-opus": {"min_memory_gb": 40, "min_performance": 0.8},
            "claude-3-sonnet": {"min_memory_gb": 16, "min_performance": 0.5},
            "claude-3-haiku": {"min_memory_gb": 8, "min_performance": 0.3},
        }
        
        # Compute usage history
        self._usage_history: deque = deque(maxlen=10000)
        
        # Statistics
        self._stats = {
            "total_compute_hours": 0.0,
            "total_compute_cost": 0.0,
            "gpu_hours": 0.0,
            "cpu_hours": 0.0,
            "spot_usage": 0.0,
            "on_demand_usage": 0.0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def calculate_compute_cost(
        self,
        resource_type: str,
        duration_seconds: float,
        use_spot: bool = False,
    ) -> ComputeCost:
        """
        Calculate compute cost.
        
        Args:
            resource_type: Type of compute resource
            duration_seconds: Duration in seconds
            use_spot: Whether to use spot pricing
            
        Returns:
            Compute cost breakdown
        """
        pricing = self._resource_pricing.get(resource_type)
        if not pricing:
            # Default pricing if resource unknown
            pricing = {"hourly": 1.0, "spot": 0.5, "memory_gb": 16, "performance": 0.5}
            self._logger.warning(f"Unknown resource {resource_type}, using default pricing")
        
        hours = duration_seconds / 3600.0
        hourly_rate = pricing["spot"] if use_spot else pricing["hourly"]
        total_cost = hours * hourly_rate
        
        # Track usage
        async with self._lock:
            self._stats["total_compute_hours"] += hours
            self._stats["total_compute_cost"] += total_cost
            
            if resource_type != "CPU":
                self._stats["gpu_hours"] += hours
            else:
                self._stats["cpu_hours"] += hours
            
            if use_spot:
                self._stats["spot_usage"] += total_cost
            else:
                self._stats["on_demand_usage"] += total_cost
            
            self._usage_history.append({
                "timestamp": datetime.utcnow().isoformat(),
                "resource_type": resource_type,
                "duration_seconds": duration_seconds,
                "use_spot": use_spot,
                "total_cost": total_cost,
            })
        
        return ComputeCost(
            resource_type=resource_type,
            duration_seconds=duration_seconds,
            hourly_rate=hourly_rate,
            total_cost=total_cost,
            is_spot=use_spot,
        )
    
    async def optimize_resource_selection(
        self,
        model_id: str,
        latency_requirement: float,  # seconds
        use_spot: bool = True,
    ) -> Dict[str, Any]:
        """
        Optimize compute resource selection.
        
        Args:
            model_id: Model to run
            latency_requirement: Maximum acceptable latency (seconds)
            use_spot: Allow spot instances
            
        Returns:
            Resource recommendation
        """
        requirements = self._model_requirements.get(model_id, {
            "min_memory_gb": 16,
            "min_performance": 0.5,
        })
        
        # Filter viable resources
        candidates = []
        
        for resource_type, pricing in self._resource_pricing.items():
            # Check if meets memory requirement
            if pricing["memory_gb"] < requirements["min_memory_gb"]:
                continue
            
            # Check if meets performance requirement
            if pricing["performance"] < requirements["min_performance"]:
                continue
            
            # Estimate latency (inverse of performance)
            estimated_latency = latency_requirement / pricing["performance"]
            
            if estimated_latency <= latency_requirement:
                hourly_rate = pricing["spot"] if use_spot else pricing["hourly"]
                cost_per_inference = (hourly_rate / 3600.0) * estimated_latency
                
                candidates.append({
                    "resource_type": resource_type,
                    "hourly_rate": hourly_rate,
                    "estimated_latency": estimated_latency,
                    "cost_per_inference": cost_per_inference,
                    "memory_gb": pricing["memory_gb"],
                    "performance": pricing["performance"],
                    "is_spot": use_spot,
                })
        
        if not candidates:
            return {
                "success": False,
                "reason": "No resources meet requirements",
            }
        
        # Select cheapest option
        best = min(candidates, key=lambda x: x["cost_per_inference"])
        
        return {
            "success": True,
            "recommended_resource": best["resource_type"],
            "cost_per_inference": best["cost_per_inference"],
            "estimated_latency": best["estimated_latency"],
            "hourly_rate": best["hourly_rate"],
            "alternatives": sorted(candidates, key=lambda x: x["cost_per_inference"])[:3],
        }
    
    async def optimize_batch_size(
        self,
        model_id: str,
        num_requests: int,
        latency_requirement: float,
    ) -> Dict[str, Any]:
        """
        Optimize batch size for cost efficiency.
        
        Args:
            model_id: Model to run
            num_requests: Number of requests to process
            latency_requirement: Maximum latency per request (seconds)
            
        Returns:
            Batch optimization result
        """
        # Larger batches are more cost-efficient but increase latency
        batch_sizes = [1, 2, 4, 8, 16, 32, 64]
        
        results = []
        
        for batch_size in batch_sizes:
            num_batches = (num_requests + batch_size - 1) // batch_size
            
            # Estimate latency (increases with batch size but not linearly)
            batch_overhead = 1.0 + (batch_size - 1) * 0.1  # 10% overhead per extra item
            latency_per_batch = latency_requirement * batch_overhead
            total_latency = latency_per_batch * num_batches
            
            # Estimate cost (batching is more efficient)
            efficiency_factor = min(batch_size / 4.0, 1.0)  # Up to 4x more efficient at batch_size=16
            cost_per_batch = latency_requirement * (1.0 / efficiency_factor)
            total_cost = cost_per_batch * num_batches
            
            if latency_per_batch <= latency_requirement * 2:  # Allow 2x latency for batching
                results.append({
                    "batch_size": batch_size,
                    "num_batches": num_batches,
                    "latency_per_batch": latency_per_batch,
                    "total_latency": total_latency,
                    "total_cost": total_cost,
                    "cost_per_request": total_cost / num_requests,
                })
        
        if not results:
            return {
                "success": False,
                "reason": "No batch sizes meet latency requirements",
            }
        
        # Select most cost-efficient option
        best = min(results, key=lambda x: x["cost_per_request"])
        
        return {
            "success": True,
            "recommended_batch_size": best["batch_size"],
            "num_batches": best["num_batches"],
            "cost_per_request": best["cost_per_request"],
            "total_cost": best["total_cost"],
            "alternatives": sorted(results, key=lambda x: x["cost_per_request"])[:3],
        }
    
    async def analyze_resource_utilization(
        self,
        resource_type: str,
        window_hours: int = 24,
    ) -> Dict[str, Any]:
        """
        Analyze resource utilization.
        
        Args:
            resource_type: Resource type to analyze
            window_hours: Analysis window (hours)
            
        Returns:
            Utilization analysis
        """
        async with self._lock:
            cutoff = datetime.utcnow() - timedelta(hours=window_hours)
            
            relevant = [
                u for u in self._usage_history
                if (u["resource_type"] == resource_type and
                    datetime.fromisoformat(u["timestamp"]) >= cutoff)
            ]
            
            if not relevant:
                return {
                    "resource_type": resource_type,
                    "window_hours": window_hours,
                    "sample_size": 0,
                    "total_hours": 0.0,
                    "total_cost": 0.0,
                    "utilization": 0.0,
                }
            
            total_seconds = sum(u["duration_seconds"] for u in relevant)
            total_hours = total_seconds / 3600.0
            total_cost = sum(u["total_cost"] for u in relevant)
            
            # Calculate utilization (percentage of time resource was active)
            utilization = (total_hours / window_hours) * 100
            
            return {
                "resource_type": resource_type,
                "window_hours": window_hours,
                "sample_size": len(relevant),
                "total_hours": total_hours,
                "total_cost": total_cost,
                "utilization": utilization,
                "average_cost_per_hour": total_cost / total_hours if total_hours > 0 else 0,
                "spot_percentage": sum(1 for u in relevant if u["use_spot"]) / len(relevant) * 100,
            }
    
    async def recommend_spot_usage(
        self,
        resource_type: str,
        tolerance_for_interruption: float = 0.9,  # 90% tolerance
    ) -> Dict[str, Any]:
        """
        Recommend spot instance usage.
        
        Args:
            resource_type: Resource type
            tolerance_for_interruption: Acceptable interruption rate
            
        Returns:
            Spot usage recommendation
        """
        pricing = self._resource_pricing.get(resource_type, {})
        
        if not pricing:
            return {
                "success": False,
                "reason": f"Unknown resource type: {resource_type}",
            }
        
        on_demand_cost = pricing.get("hourly", 1.0)
        spot_cost = pricing.get("spot", 0.5)
        
        savings = (on_demand_cost - spot_cost) / on_demand_cost * 100
        
        # Simplified interruption rate estimate (real-world would use actual data)
        interruption_rate = 0.05  # 5% interruption rate estimate
        
        recommend_spot = interruption_rate <= (1 - tolerance_for_interruption)
        
        return {
            "resource_type": resource_type,
            "on_demand_cost": on_demand_cost,
            "spot_cost": spot_cost,
            "savings_percentage": savings,
            "estimated_interruption_rate": interruption_rate,
            "tolerance": tolerance_for_interruption,
            "recommend_spot": recommend_spot,
            "rationale": (
                f"Spot instances offer {savings:.0f}% savings with ~{interruption_rate*100:.1f}% interruption rate"
                if recommend_spot
                else f"Interruption rate too high for tolerance level"
            ),
        }
    
    async def get_compute_statistics(self) -> Dict[str, Any]:
        """Get compute usage statistics."""
        async with self._lock:
            total_cost = self._stats["total_compute_cost"]
            
            return {
                **self._stats,
                "average_cost_per_hour": (
                    total_cost / self._stats["total_compute_hours"]
                    if self._stats["total_compute_hours"] > 0
                    else 0.0
                ),
                "gpu_percentage": (
                    self._stats["gpu_hours"] / self._stats["total_compute_hours"] * 100
                    if self._stats["total_compute_hours"] > 0
                    else 0.0
                ),
                "spot_percentage": (
                    self._stats["spot_usage"] / total_cost * 100
                    if total_cost > 0
                    else 0.0
                ),
            }
    
    def update_resource_pricing(
        self,
        resource_type: str,
        hourly: float,
        spot: float,
        memory_gb: int,
        performance: float,
    ) -> None:
        """Update resource pricing."""
        self._resource_pricing[resource_type] = {
            "hourly": hourly,
            "spot": spot,
            "memory_gb": memory_gb,
            "performance": performance,
        }
        self._logger.info(f"Updated pricing for {resource_type}")


# Missing import
from datetime import timedelta
