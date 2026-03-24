# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Resource Constraints
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class ResourceType(str, Enum):
    """Resource types."""
    COMPUTE = "compute"
    MEMORY = "memory"
    STORAGE = "storage"
    TOKENS = "tokens"
    TIME = "time"


class AllocationMode(str, Enum):
    """Allocation modes."""
    FIXED = "fixed"          # Fixed allocation
    DYNAMIC = "dynamic"      # Dynamic allocation
    BURST = "burst"          # Allow temporary bursts
    THROTTLED = "throttled"  # Rate-limited


@dataclass
class ResourceBound:
    """A resource bound."""
    bound_id: str
    resource: ResourceType
    limit: float
    mode: AllocationMode
    unit: str


@dataclass
class ResourceConstraint:
    """A resource constraint."""
    constraint_id: str
    name: str
    bounds: List[ResourceBound]
    priority: int
    description: str


@dataclass
class ResourceGuard:
    """A resource guard event."""
    guard_id: str
    constraint: ResourceConstraint
    bound_exceeded: ResourceBound
    requested: float
    available: float
    action_taken: str
    timestamp: datetime = field(default_factory=datetime.now)


class ResourceConstraintEngine:
    """
    Engine for resource constraints.
    
    Manages:
    - Compute limits
    - Memory bounds
    - Storage quotas
    - Token budgets
    """
    
    def __init__(self):
        self._constraints: List[ResourceConstraint] = []
        self._guards: List[ResourceGuard] = []
        self._allocations: Dict[ResourceType, float] = {}
        self._usage: Dict[ResourceType, float] = {}
        self._burst_allowance: Dict[ResourceType, float] = {}
    
    def add_constraint(
        self,
        name: str,
        bounds: List[ResourceBound],
        priority: int = 0,
        description: str = "",
    ) -> ResourceConstraint:
        """Add a resource constraint."""
        constraint = ResourceConstraint(
            constraint_id=str(uuid.uuid4()),
            name=name,
            bounds=bounds,
            priority=priority,
            description=description,
        )
        self._constraints.append(constraint)
        self._constraints.sort(key=lambda c: c.priority, reverse=True)
        return constraint
    
    def create_bound(
        self,
        resource: ResourceType,
        limit: float,
        mode: AllocationMode = AllocationMode.DYNAMIC,
        unit: str = "",
    ) -> ResourceBound:
        """Create a resource bound."""
        return ResourceBound(
            bound_id=str(uuid.uuid4()),
            resource=resource,
            limit=limit,
            mode=mode,
            unit=unit or resource.value,
        )
    
    def allocate(self, resource: ResourceType, amount: float) -> None:
        """Allocate resources."""
        self._allocations[resource] = amount
        if resource not in self._usage:
            self._usage[resource] = 0.0
    
    def use(self, resource: ResourceType, amount: float) -> tuple:
        """Use resources. Returns (allowed, guard)."""
        current_usage = self._usage.get(resource, 0.0)
        new_usage = current_usage + amount
        
        # Check constraints
        for constraint in self._constraints:
            for bound in constraint.bounds:
                if bound.resource != resource:
                    continue
                
                effective_limit = self._get_effective_limit(bound)
                
                if new_usage > effective_limit:
                    action = self._determine_action(bound.mode)
                    
                    guard = ResourceGuard(
                        guard_id=str(uuid.uuid4()),
                        constraint=constraint,
                        bound_exceeded=bound,
                        requested=amount,
                        available=effective_limit - current_usage,
                        action_taken=action,
                    )
                    self._guards.append(guard)
                    
                    if bound.mode != AllocationMode.BURST:
                        return False, guard
                    else:
                        # Allow burst but log it
                        self._burst_allowance[resource] = self._burst_allowance.get(resource, 0) + amount
        
        self._usage[resource] = new_usage
        return True, None
    
    def _get_effective_limit(self, bound: ResourceBound) -> float:
        """Get effective limit considering mode."""
        base_limit = bound.limit
        
        if bound.mode == AllocationMode.BURST:
            # Allow 20% burst
            return base_limit * 1.2
        elif bound.mode == AllocationMode.THROTTLED:
            # Reduce to 80%
            return base_limit * 0.8
        
        return base_limit
    
    def _determine_action(self, mode: AllocationMode) -> str:
        """Determine action based on mode."""
        actions = {
            AllocationMode.FIXED: "block",
            AllocationMode.DYNAMIC: "queue",
            AllocationMode.BURST: "allow_with_warning",
            AllocationMode.THROTTLED: "delay",
        }
        return actions.get(mode, "block")
    
    def release(self, resource: ResourceType, amount: float) -> None:
        """Release resources."""
        current = self._usage.get(resource, 0.0)
        self._usage[resource] = max(0.0, current - amount)
    
    def get_usage(self, resource: ResourceType) -> Dict[str, Any]:
        """Get resource usage."""
        usage = self._usage.get(resource, 0.0)
        allocated = self._allocations.get(resource, 0.0)
        burst = self._burst_allowance.get(resource, 0.0)
        
        return {
            "resource": resource.value,
            "usage": usage,
            "allocated": allocated,
            "available": max(0, allocated - usage),
            "usage_percent": (usage / allocated * 100) if allocated > 0 else 0.0,
            "burst_used": burst,
        }
    
    def get_all_usage(self) -> Dict[str, Any]:
        """Get all resource usage."""
        return {
            resource.value: self.get_usage(resource)
            for resource in ResourceType
            if resource in self._allocations
        }
    
    def check_availability(
        self,
        requirements: Dict[ResourceType, float],
    ) -> tuple:
        """Check if requirements can be met. Returns (can_allocate, shortfalls)."""
        shortfalls = []
        can_allocate = True
        
        for resource, needed in requirements.items():
            available = self._allocations.get(resource, 0.0) - self._usage.get(resource, 0.0)
            
            if needed > available:
                can_allocate = False
                shortfalls.append({
                    "resource": resource.value,
                    "needed": needed,
                    "available": available,
                    "shortfall": needed - available,
                })
        
        return can_allocate, shortfalls
    
    def get_stats(self) -> Dict[str, Any]:
        """Get resource constraint statistics."""
        by_resource = {}
        for g in self._guards:
            res = g.bound_exceeded.resource.value
            by_resource[res] = by_resource.get(res, 0) + 1
        
        return {
            "total_constraints": len(self._constraints),
            "total_guards": len(self._guards),
            "resources_allocated": len(self._allocations),
            "total_burst": sum(self._burst_allowance.values()),
            "usage_summary": self.get_all_usage(),
            "by_resource": by_resource,
        }
