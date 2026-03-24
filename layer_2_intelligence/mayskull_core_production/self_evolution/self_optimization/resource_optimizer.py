# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Resource Optimizer
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class ResourceType(str, Enum):
    """Types of resources."""
    MEMORY = "memory"
    CPU = "cpu"
    STORAGE = "storage"
    NETWORK = "network"
    TOKENS = "tokens"


class AllocationStrategy(str, Enum):
    """Resource allocation strategies."""
    PROPORTIONAL = "proportional"
    PRIORITY = "priority"
    FAIR = "fair"
    DEMAND = "demand"
    ADAPTIVE = "adaptive"


@dataclass
class ResourceAllocation:
    """A resource allocation."""
    allocation_id: str
    resource_type: ResourceType
    component: str
    allocated: float
    used: float
    efficiency: float
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ResourceOptimization:
    """A resource optimization result."""
    optimization_id: str
    resource_type: ResourceType
    original_allocation: Dict[str, float]
    optimized_allocation: Dict[str, float]
    savings: float
    timestamp: datetime = field(default_factory=datetime.now)


class ResourceOptimizer:
    """
    Optimizer for resource allocation.
    
    Manages:
    - Memory optimization
    - CPU optimization
    - Storage optimization
    - Token budget optimization
    """
    
    def __init__(self):
        self._allocations: Dict[str, Dict[ResourceType, ResourceAllocation]] = {}
        self._optimizations: List[ResourceOptimization] = []
        self._budgets: Dict[ResourceType, float] = {}
        self._strategy = AllocationStrategy.ADAPTIVE
    
    def set_budget(
        self,
        resource_type: ResourceType,
        budget: float,
    ) -> None:
        """Set resource budget."""
        self._budgets[resource_type] = budget
    
    def set_strategy(self, strategy: AllocationStrategy) -> None:
        """Set allocation strategy."""
        self._strategy = strategy
    
    def allocate(
        self,
        component: str,
        resource_type: ResourceType,
        amount: float,
    ) -> ResourceAllocation:
        """Allocate resources to a component."""
        if component not in self._allocations:
            self._allocations[component] = {}
        
        allocation = ResourceAllocation(
            allocation_id=str(uuid.uuid4()),
            resource_type=resource_type,
            component=component,
            allocated=amount,
            used=0.0,
            efficiency=0.0,
        )
        
        self._allocations[component][resource_type] = allocation
        return allocation
    
    def update_usage(
        self,
        component: str,
        resource_type: ResourceType,
        used: float,
    ) -> Optional[ResourceAllocation]:
        """Update resource usage for a component."""
        if component not in self._allocations:
            return None
        if resource_type not in self._allocations[component]:
            return None
        
        allocation = self._allocations[component][resource_type]
        allocation.used = used
        allocation.efficiency = used / allocation.allocated if allocation.allocated > 0 else 0.0
        
        return allocation
    
    def analyze_efficiency(
        self,
        resource_type: ResourceType,
    ) -> Dict[str, Any]:
        """Analyze resource efficiency across components."""
        efficiencies = []
        underutilized = []
        overutilized = []
        
        for component, allocations in self._allocations.items():
            if resource_type in allocations:
                alloc = allocations[resource_type]
                efficiencies.append(alloc.efficiency)
                
                if alloc.efficiency < 0.5:
                    underutilized.append(component)
                elif alloc.efficiency > 0.9:
                    overutilized.append(component)
        
        avg_efficiency = sum(efficiencies) / len(efficiencies) if efficiencies else 0.0
        
        return {
            "resource_type": resource_type.value,
            "avg_efficiency": avg_efficiency,
            "underutilized": underutilized,
            "overutilized": overutilized,
            "recommendation": "rebalance" if avg_efficiency < 0.7 else "stable",
        }
    
    def optimize(
        self,
        resource_type: ResourceType,
    ) -> ResourceOptimization:
        """Optimize resource allocation."""
        original = {}
        optimized = {}
        
        for component, allocations in self._allocations.items():
            if resource_type in allocations:
                alloc = allocations[resource_type]
                original[component] = alloc.allocated
                
                # Optimize based on usage
                if alloc.efficiency < 0.5:
                    # Reduce allocation for underutilized
                    optimized[component] = alloc.used * 1.5  # 50% buffer
                elif alloc.efficiency > 0.9:
                    # Increase allocation for overutilized
                    optimized[component] = alloc.allocated * 1.3
                else:
                    optimized[component] = alloc.allocated
        
        # Calculate savings
        total_original = sum(original.values())
        total_optimized = sum(optimized.values())
        savings = total_original - total_optimized
        
        # Apply optimizations
        for component, amount in optimized.items():
            self._allocations[component][resource_type].allocated = amount
        
        optimization = ResourceOptimization(
            optimization_id=str(uuid.uuid4()),
            resource_type=resource_type,
            original_allocation=original,
            optimized_allocation=optimized,
            savings=savings,
        )
        
        self._optimizations.append(optimization)
        return optimization
    
    def rebalance(self, resource_type: ResourceType) -> Dict[str, float]:
        """Rebalance resources based on strategy."""
        components = []
        total_demand = 0.0
        
        for component, allocations in self._allocations.items():
            if resource_type in allocations:
                alloc = allocations[resource_type]
                components.append((component, alloc.used, alloc.allocated))
                total_demand += alloc.used
        
        budget = self._budgets.get(resource_type, total_demand * 1.5)
        new_allocation = {}
        
        if self._strategy == AllocationStrategy.PROPORTIONAL:
            for comp, used, _ in components:
                share = used / total_demand if total_demand > 0 else 1 / len(components)
                new_allocation[comp] = budget * share
        
        elif self._strategy == AllocationStrategy.FAIR:
            equal_share = budget / len(components) if components else 0
            for comp, _, _ in components:
                new_allocation[comp] = equal_share
        
        elif self._strategy == AllocationStrategy.DEMAND:
            for comp, used, _ in components:
                new_allocation[comp] = used * 1.2  # 20% buffer
        
        else:  # ADAPTIVE
            for comp, used, allocated in components:
                efficiency = used / allocated if allocated > 0 else 0.5
                if efficiency > 0.8:
                    new_allocation[comp] = allocated * 1.2
                elif efficiency < 0.5:
                    new_allocation[comp] = used * 1.3
                else:
                    new_allocation[comp] = allocated
        
        # Apply new allocations
        for comp, amount in new_allocation.items():
            if comp in self._allocations and resource_type in self._allocations[comp]:
                self._allocations[comp][resource_type].allocated = amount
        
        return new_allocation
    
    def get_utilization_report(self) -> Dict[str, Any]:
        """Get resource utilization report."""
        by_resource: Dict[str, Dict[str, float]] = {}
        
        for resource_type in ResourceType:
            by_resource[resource_type.value] = {
                "total_allocated": 0.0,
                "total_used": 0.0,
                "efficiency": 0.0,
            }
        
        for _, allocations in self._allocations.items():
            for resource_type, alloc in allocations.items():
                by_resource[resource_type.value]["total_allocated"] += alloc.allocated
                by_resource[resource_type.value]["total_used"] += alloc.used
        
        for resource_type in by_resource:
            allocated = by_resource[resource_type]["total_allocated"]
            used = by_resource[resource_type]["total_used"]
            by_resource[resource_type]["efficiency"] = used / allocated if allocated > 0 else 0.0
        
        return by_resource
    
    def get_stats(self) -> Dict[str, Any]:
        """Get resource optimizer statistics."""
        total_savings = sum(o.savings for o in self._optimizations)
        
        return {
            "components_tracked": len(self._allocations),
            "total_optimizations": len(self._optimizations),
            "budgets_set": len(self._budgets),
            "current_strategy": self._strategy.value,
            "total_savings": total_savings,
        }
