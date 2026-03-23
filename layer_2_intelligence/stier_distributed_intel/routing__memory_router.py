# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Memory Router
# ═══════════════════════════════════════════════════════════════════════════════

"""
Memory router.

Routes memory access across distributed memory stores.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class MemoryType(Enum):
    """Memory types."""
    WORKING = "working"
    EPISODIC = "episodic"
    SEMANTIC = "semantic"
    PROCEDURAL = "procedural"
    LONG_TERM = "long_term"


class MemoryTier(Enum):
    """Memory storage tiers."""
    HOT = "hot"
    WARM = "warm"
    COLD = "cold"
    ARCHIVE = "archive"


@dataclass
class MemoryNode:
    """Memory storage node."""
    id: str
    memory_type: MemoryType
    tier: MemoryTier
    capacity_gb: float
    used_gb: float = 0.0
    latency_ms: float = 1.0
    available: bool = True


@dataclass
class MemoryRoute:
    """Memory routing decision."""
    id: str
    operation: str  # read, write, query
    memory_type: MemoryType
    selected_node: str
    tier: MemoryTier
    created_at: datetime = field(default_factory=datetime.now)


class MemoryRouter:
    """
    Memory router.
    
    Routes memory access across distributed stores.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._memory_nodes: Dict[str, MemoryNode] = {}
        self._routes: Dict[str, MemoryRoute] = {}
        
        # Indexes
        self._by_type: Dict[MemoryType, List[str]] = {t: [] for t in MemoryType}
        self._by_tier: Dict[MemoryTier, List[str]] = {t: [] for t in MemoryTier}
        
        # Statistics
        self._stats = {
            "reads_routed": 0,
            "writes_routed": 0,
            "queries_routed": 0,
        }
    
    def register_memory_node(
        self,
        node_id: str,
        memory_type: MemoryType,
        tier: MemoryTier,
        capacity_gb: float,
    ) -> MemoryNode:
        """Register memory node."""
        node = MemoryNode(
            id=node_id,
            memory_type=memory_type,
            tier=tier,
            capacity_gb=capacity_gb,
        )
        
        self._memory_nodes[node_id] = node
        self._by_type[memory_type].append(node_id)
        self._by_tier[tier].append(node_id)
        
        return node
    
    def route_read(
        self,
        memory_type: MemoryType,
        prefer_tier: Optional[MemoryTier] = None,
    ) -> MemoryRoute:
        """Route read operation."""
        node = self._find_best_node(memory_type, prefer_tier, "read")
        
        route = MemoryRoute(
            id=f"mread-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            operation="read",
            memory_type=memory_type,
            selected_node=node.id if node else "",
            tier=node.tier if node else MemoryTier.HOT,
        )
        
        self._routes[route.id] = route
        self._stats["reads_routed"] += 1
        
        return route
    
    def route_write(
        self,
        memory_type: MemoryType,
        size_gb: float = 0.001,
        prefer_tier: Optional[MemoryTier] = None,
    ) -> MemoryRoute:
        """Route write operation."""
        node = self._find_best_node(memory_type, prefer_tier, "write", size_gb)
        
        route = MemoryRoute(
            id=f"mwrite-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            operation="write",
            memory_type=memory_type,
            selected_node=node.id if node else "",
            tier=node.tier if node else MemoryTier.HOT,
        )
        
        if node:
            node.used_gb += size_gb
        
        self._routes[route.id] = route
        self._stats["writes_routed"] += 1
        
        return route
    
    def route_query(
        self,
        memory_type: MemoryType,
    ) -> MemoryRoute:
        """Route query operation."""
        # Prefer hot tier for queries
        node = self._find_best_node(memory_type, MemoryTier.HOT, "query")
        
        route = MemoryRoute(
            id=f"mquery-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            operation="query",
            memory_type=memory_type,
            selected_node=node.id if node else "",
            tier=node.tier if node else MemoryTier.HOT,
        )
        
        self._routes[route.id] = route
        self._stats["queries_routed"] += 1
        
        return route
    
    def _find_best_node(
        self,
        memory_type: MemoryType,
        prefer_tier: Optional[MemoryTier],
        operation: str,
        required_space_gb: float = 0.0,
    ) -> Optional[MemoryNode]:
        """Find best memory node."""
        candidates = []
        
        # Get nodes of type
        node_ids = self._by_type.get(memory_type, [])
        
        for node_id in node_ids:
            node = self._memory_nodes.get(node_id)
            if not node or not node.available:
                continue
            
            # Check capacity for writes
            if operation == "write":
                if node.used_gb + required_space_gb > node.capacity_gb:
                    continue
            
            candidates.append(node)
        
        if not candidates:
            return None
        
        # Sort by preference
        if prefer_tier:
            # Prefer specified tier, then by latency
            candidates.sort(key=lambda n: (
                0 if n.tier == prefer_tier else 1,
                n.latency_ms,
            ))
        else:
            # Sort by tier hotness, then latency
            tier_order = {
                MemoryTier.HOT: 0,
                MemoryTier.WARM: 1,
                MemoryTier.COLD: 2,
                MemoryTier.ARCHIVE: 3,
            }
            candidates.sort(key=lambda n: (
                tier_order.get(n.tier, 4),
                n.latency_ms,
            ))
        
        return candidates[0]
    
    def migrate_to_tier(
        self,
        node_id: str,
        new_tier: MemoryTier,
    ) -> Dict[str, Any]:
        """Migrate memory node to different tier."""
        if node_id not in self._memory_nodes:
            return {"migrated": False, "reason": "not_found"}
        
        node = self._memory_nodes[node_id]
        old_tier = node.tier
        
        # Update indexes
        if node_id in self._by_tier[old_tier]:
            self._by_tier[old_tier].remove(node_id)
        self._by_tier[new_tier].append(node_id)
        
        node.tier = new_tier
        
        return {
            "migrated": True,
            "node_id": node_id,
            "old_tier": old_tier.value,
            "new_tier": new_tier.value,
        }
    
    def update_availability(
        self,
        node_id: str,
        available: bool,
    ) -> Dict[str, Any]:
        """Update node availability."""
        if node_id not in self._memory_nodes:
            return {"updated": False, "reason": "not_found"}
        
        self._memory_nodes[node_id].available = available
        
        return {"updated": True, "node_id": node_id}
    
    def get_capacity_summary(self) -> Dict[str, Any]:
        """Get capacity summary by type and tier."""
        summary = {
            "by_type": {},
            "by_tier": {},
        }
        
        for memory_type in MemoryType:
            nodes = [self._memory_nodes[id] for id in self._by_type[memory_type] if id in self._memory_nodes]
            if nodes:
                summary["by_type"][memory_type.value] = {
                    "total_gb": sum(n.capacity_gb for n in nodes),
                    "used_gb": sum(n.used_gb for n in nodes),
                }
        
        for tier in MemoryTier:
            nodes = [self._memory_nodes[id] for id in self._by_tier[tier] if id in self._memory_nodes]
            if nodes:
                summary["by_tier"][tier.value] = {
                    "nodes": len(nodes),
                    "total_gb": sum(n.capacity_gb for n in nodes),
                    "avg_latency_ms": sum(n.latency_ms for n in nodes) / len(nodes),
                }
        
        return summary
    
    def get_memory_node(
        self,
        node_id: str,
    ) -> Optional[MemoryNode]:
        """Get memory node by ID."""
        return self._memory_nodes.get(node_id)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get router statistics."""
        return {
            "node_id": self._node_id,
            "memory_nodes": len(self._memory_nodes),
            "total_routes": len(self._routes),
            **self._stats,
        }
