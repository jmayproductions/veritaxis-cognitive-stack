# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Resource Allocation
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set
import uuid


class AllocationStrategy(str, Enum):
    """Resource allocation strategies."""
    EQUAL = "equal"
    PROPORTIONAL = "proportional"
    PRIORITY_BASED = "priority_based"
    DEMAND_BASED = "demand_based"
    AUCTION = "auction"
    RESERVATION = "reservation"


class ResourceType(str, Enum):
    """Types of resources."""
    COMPUTE = "compute"
    MEMORY = "memory"
    BANDWIDTH = "bandwidth"
    STORAGE = "storage"
    TOKENS = "tokens"
    API_QUOTA = "api_quota"


@dataclass
class Resource:
    """A resource pool."""
    resource_id: str
    resource_type: ResourceType
    total_capacity: float
    available: float
    unit: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ResourceAllocation:
    """A resource allocation."""
    allocation_id: str
    agent_id: str
    resource_id: str
    amount: float
    priority: int
    strategy: AllocationStrategy
    allocated_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    released: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ResourceRequest:
    """A request for resources."""
    request_id: str
    agent_id: str
    resource_type: ResourceType
    amount: float
    priority: int
    requested_at: datetime
    fulfilled: bool = False
    allocation_id: Optional[str] = None


class ResourceAllocator:
    """
    Resource allocation engine.
    
    Provides:
    - Resource pool management
    - Allocation strategies
    - Request handling
    """
    
    def __init__(self, default_strategy: AllocationStrategy = AllocationStrategy.PRIORITY_BASED):
        self._resources: Dict[str, Resource] = {}
        self._allocations: Dict[str, ResourceAllocation] = {}
        self._requests: Dict[str, ResourceRequest] = {}
        self._agent_allocations: Dict[str, List[str]] = {}
        self._default_strategy = default_strategy
        self._agent_priorities: Dict[str, int] = {}
    
    def set_agent_priority(self, agent_id: str, priority: int) -> None:
        """Set priority for an agent."""
        self._agent_priorities[agent_id] = priority
    
    def register_resource(
        self,
        resource_type: ResourceType,
        capacity: float,
        unit: str,
    ) -> Resource:
        """Register a resource pool."""
        resource = Resource(
            resource_id=str(uuid.uuid4()),
            resource_type=resource_type,
            total_capacity=capacity,
            available=capacity,
            unit=unit,
        )
        
        self._resources[resource.resource_id] = resource
        return resource
    
    def request_allocation(
        self,
        agent_id: str,
        resource_type: ResourceType,
        amount: float,
        priority: Optional[int] = None,
    ) -> ResourceRequest:
        """Request resource allocation."""
        priority = priority or self._agent_priorities.get(agent_id, 50)
        
        request = ResourceRequest(
            request_id=str(uuid.uuid4()),
            agent_id=agent_id,
            resource_type=resource_type,
            amount=amount,
            priority=priority,
            requested_at=datetime.now(),
        )
        
        self._requests[request.request_id] = request
        return request
    
    def allocate(
        self,
        agent_id: str,
        resource_type: ResourceType,
        amount: float,
        strategy: Optional[AllocationStrategy] = None,
        duration_hours: Optional[int] = None,
    ) -> Optional[ResourceAllocation]:
        """Allocate resources to an agent."""
        strategy = strategy or self._default_strategy
        
        # Find resource pool
        resource = None
        for r in self._resources.values():
            if r.resource_type == resource_type:
                resource = r
                break
        
        if not resource:
            return None
        
        # Check availability
        if resource.available < amount:
            return None
        
        expires_at = None
        if duration_hours:
            from datetime import timedelta
            expires_at = datetime.now() + timedelta(hours=duration_hours)
        
        priority = self._agent_priorities.get(agent_id, 50)
        
        allocation = ResourceAllocation(
            allocation_id=str(uuid.uuid4()),
            agent_id=agent_id,
            resource_id=resource.resource_id,
            amount=amount,
            priority=priority,
            strategy=strategy,
            expires_at=expires_at,
        )
        
        self._allocations[allocation.allocation_id] = allocation
        resource.available -= amount
        
        if agent_id not in self._agent_allocations:
            self._agent_allocations[agent_id] = []
        self._agent_allocations[agent_id].append(allocation.allocation_id)
        
        return allocation
    
    def release(self, allocation_id: str) -> bool:
        """Release an allocation."""
        if allocation_id not in self._allocations:
            return False
        
        allocation = self._allocations[allocation_id]
        
        if allocation.released:
            return False
        
        allocation.released = True
        
        # Return to pool
        if allocation.resource_id in self._resources:
            self._resources[allocation.resource_id].available += allocation.amount
        
        return True
    
    def process_requests(self) -> List[ResourceAllocation]:
        """Process pending requests by priority."""
        pending = [r for r in self._requests.values() if not r.fulfilled]
        
        # Sort by priority (higher first)
        pending.sort(key=lambda r: r.priority, reverse=True)
        
        allocations = []
        
        for request in pending:
            allocation = self.allocate(
                request.agent_id,
                request.resource_type,
                request.amount,
            )
            
            if allocation:
                request.fulfilled = True
                request.allocation_id = allocation.allocation_id
                allocations.append(allocation)
        
        return allocations
    
    def expire_allocations(self) -> List[str]:
        """Expire old allocations."""
        expired = []
        now = datetime.now()
        
        for allocation in self._allocations.values():
            if not allocation.released and allocation.expires_at and now > allocation.expires_at:
                self.release(allocation.allocation_id)
                expired.append(allocation.allocation_id)
        
        return expired
    
    def get_agent_allocations(
        self,
        agent_id: str,
        active_only: bool = True,
    ) -> List[ResourceAllocation]:
        """Get allocations for an agent."""
        allocation_ids = self._agent_allocations.get(agent_id, [])
        allocations = [
            self._allocations[aid] for aid in allocation_ids
            if aid in self._allocations
        ]
        
        if active_only:
            allocations = [a for a in allocations if not a.released]
        
        return allocations
    
    def get_resource_usage(self, resource_type: ResourceType) -> Dict[str, float]:
        """Get usage statistics for a resource type."""
        resource = None
        for r in self._resources.values():
            if r.resource_type == resource_type:
                resource = r
                break
        
        if not resource:
            return {}
        
        used = resource.total_capacity - resource.available
        
        return {
            "total_capacity": resource.total_capacity,
            "available": resource.available,
            "used": used,
            "utilization": (used / resource.total_capacity) * 100 if resource.total_capacity > 0 else 0,
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get allocator statistics."""
        by_type = {}
        for r in self._resources.values():
            t = r.resource_type.value
            by_type[t] = {
                "total": r.total_capacity,
                "available": r.available,
            }
        
        return {
            "resource_pools": len(self._resources),
            "total_allocations": len(self._allocations),
            "active_allocations": sum(1 for a in self._allocations.values() if not a.released),
            "pending_requests": sum(1 for r in self._requests.values() if not r.fulfilled),
            "by_resource": by_type,
        }
