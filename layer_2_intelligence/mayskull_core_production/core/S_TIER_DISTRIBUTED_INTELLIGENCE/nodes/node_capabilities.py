# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Node Capabilities
# ═══════════════════════════════════════════════════════════════════════════════

"""
Node capability management.

Manages and advertises node capabilities.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class CapabilityType(Enum):
    """Types of capabilities."""
    COMPUTE = "compute"
    MEMORY = "memory"
    REASONING = "reasoning"
    MODEL = "model"
    STORAGE = "storage"
    NETWORK = "network"
    GOVERNANCE = "governance"


class CapabilityLevel(Enum):
    """Capability levels."""
    BASIC = "basic"
    STANDARD = "standard"
    ADVANCED = "advanced"
    EXPERT = "expert"


@dataclass
class Capability:
    """Node capability definition."""
    id: str
    cap_type: CapabilityType
    name: str
    level: CapabilityLevel
    version: str = "1.0"
    capacity: float = 1.0
    available: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)


class NodeCapabilities:
    """
    Node capability manager.
    
    Manages capabilities for a cognitive node.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._capabilities: Dict[str, Capability] = {}
        self._by_type: Dict[CapabilityType, Set[str]] = {}
        
        # Statistics
        self._stats = {
            "capabilities_registered": 0,
            "capability_queries": 0,
        }
    
    def register(
        self,
        cap_type: CapabilityType,
        name: str,
        level: CapabilityLevel = CapabilityLevel.STANDARD,
        capacity: float = 1.0,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Capability:
        """Register a capability."""
        cap_id = f"{cap_type.value}:{name}"
        
        capability = Capability(
            id=cap_id,
            cap_type=cap_type,
            name=name,
            level=level,
            capacity=capacity,
            available=capacity,
            metadata=metadata or {},
        )
        
        self._capabilities[cap_id] = capability
        
        # Index by type
        if cap_type not in self._by_type:
            self._by_type[cap_type] = set()
        self._by_type[cap_type].add(cap_id)
        
        self._stats["capabilities_registered"] += 1
        
        return capability
    
    def unregister(self, cap_id: str) -> Dict[str, Any]:
        """Unregister a capability."""
        if cap_id not in self._capabilities:
            return {"unregistered": False, "reason": "not_found"}
        
        cap = self._capabilities.pop(cap_id)
        
        if cap.cap_type in self._by_type:
            self._by_type[cap.cap_type].discard(cap_id)
        
        return {"unregistered": True, "cap_id": cap_id}
    
    def get(self, cap_id: str) -> Optional[Capability]:
        """Get capability by ID."""
        self._stats["capability_queries"] += 1
        return self._capabilities.get(cap_id)
    
    def get_all(self) -> List[Capability]:
        """Get all capabilities."""
        return list(self._capabilities.values())
    
    def get_by_type(
        self,
        cap_type: CapabilityType,
    ) -> List[Capability]:
        """Get capabilities by type."""
        self._stats["capability_queries"] += 1
        
        cap_ids = self._by_type.get(cap_type, set())
        return [
            self._capabilities[cid]
            for cid in cap_ids
            if cid in self._capabilities
        ]
    
    def has_capability(
        self,
        name: str,
        min_level: Optional[CapabilityLevel] = None,
    ) -> bool:
        """Check if node has capability."""
        for cap in self._capabilities.values():
            if cap.name == name:
                if min_level is None:
                    return True
                
                level_order = list(CapabilityLevel)
                if level_order.index(cap.level) >= level_order.index(min_level):
                    return True
        
        return False
    
    def matches(
        self,
        requirements: List[str],
    ) -> bool:
        """Check if node matches capability requirements."""
        cap_names = {c.name for c in self._capabilities.values()}
        return all(req in cap_names for req in requirements)
    
    def allocate(
        self,
        cap_id: str,
        amount: float,
    ) -> Dict[str, Any]:
        """Allocate capability capacity."""
        if cap_id not in self._capabilities:
            return {"allocated": False, "reason": "not_found"}
        
        cap = self._capabilities[cap_id]
        
        if cap.available < amount:
            return {
                "allocated": False,
                "reason": "insufficient_capacity",
                "available": cap.available,
            }
        
        cap.available -= amount
        
        return {
            "allocated": True,
            "cap_id": cap_id,
            "amount": amount,
            "remaining": cap.available,
        }
    
    def release(
        self,
        cap_id: str,
        amount: float,
    ) -> Dict[str, Any]:
        """Release capability capacity."""
        if cap_id not in self._capabilities:
            return {"released": False, "reason": "not_found"}
        
        cap = self._capabilities[cap_id]
        cap.available = min(cap.capacity, cap.available + amount)
        
        return {
            "released": True,
            "cap_id": cap_id,
            "amount": amount,
            "available": cap.available,
        }
    
    def get_utilization(self) -> Dict[str, float]:
        """Get capability utilization."""
        util = {}
        
        for cap in self._capabilities.values():
            if cap.capacity > 0:
                util[cap.id] = 1.0 - (cap.available / cap.capacity)
            else:
                util[cap.id] = 0.0
        
        return util
    
    def advertise(self) -> Dict[str, Any]:
        """Get capability advertisement."""
        return {
            "node_id": self._node_id,
            "capabilities": [
                {
                    "id": c.id,
                    "type": c.cap_type.value,
                    "name": c.name,
                    "level": c.level.value,
                    "capacity": c.capacity,
                    "available": c.available,
                }
                for c in self._capabilities.values()
            ],
            "timestamp": datetime.now().isoformat(),
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get capability statistics."""
        return {
            "node_id": self._node_id,
            "total_capabilities": len(self._capabilities),
            "by_type": {
                t.value: len(ids) for t, ids in self._by_type.items()
            },
            **self._stats,
        }
