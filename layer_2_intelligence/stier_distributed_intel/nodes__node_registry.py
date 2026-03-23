# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Node Registry
# ═══════════════════════════════════════════════════════════════════════════════

"""
Node registry for distributed intelligence.

Manages registration and lookup of network nodes.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Set

from .node_model import NodeModel, NodeType, NodeRole


@dataclass
class RegistryEntry:
    """Registry entry for a node."""
    node: NodeModel
    registered_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    heartbeat_count: int = 0


class NodeRegistry:
    """
    Node registry.
    
    Central registry for distributed nodes.
    """
    
    def __init__(self):
        self._entries: Dict[str, RegistryEntry] = {}
        self._by_type: Dict[NodeType, Set[str]] = {}
        self._by_capability: Dict[str, Set[str]] = {}
        
        # Registry settings
        self._default_ttl = 300  # seconds
        
        # Statistics
        self._stats = {
            "registrations": 0,
            "deregistrations": 0,
            "lookups": 0,
            "expirations": 0,
        }
    
    def register(
        self,
        node: NodeModel,
        ttl_seconds: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Register a node."""
        ttl = ttl_seconds or self._default_ttl
        
        entry = RegistryEntry(
            node=node,
            expires_at=datetime.now() + timedelta(seconds=ttl),
        )
        
        self._entries[node.id] = entry
        
        # Index by type
        if node.node_type not in self._by_type:
            self._by_type[node.node_type] = set()
        self._by_type[node.node_type].add(node.id)
        
        # Index by capabilities
        for cap in node.capabilities:
            if cap not in self._by_capability:
                self._by_capability[cap] = set()
            self._by_capability[cap].add(node.id)
        
        self._stats["registrations"] += 1
        
        return {
            "registered": True,
            "node_id": node.id,
            "expires_at": entry.expires_at.isoformat(),
        }
    
    def deregister(self, node_id: str) -> Dict[str, Any]:
        """Deregister a node."""
        if node_id not in self._entries:
            return {"deregistered": False, "reason": "not_found"}
        
        entry = self._entries.pop(node_id)
        node = entry.node
        
        # Remove from type index
        if node.node_type in self._by_type:
            self._by_type[node.node_type].discard(node_id)
        
        # Remove from capability index
        for cap in node.capabilities:
            if cap in self._by_capability:
                self._by_capability[cap].discard(node_id)
        
        self._stats["deregistrations"] += 1
        
        return {"deregistered": True, "node_id": node_id}
    
    def heartbeat(self, node_id: str) -> Dict[str, Any]:
        """Process heartbeat from node."""
        if node_id not in self._entries:
            return {"heartbeat": False, "reason": "not_found"}
        
        entry = self._entries[node_id]
        entry.node.update_last_seen()
        entry.heartbeat_count += 1
        entry.expires_at = datetime.now() + timedelta(seconds=self._default_ttl)
        
        return {
            "heartbeat": True,
            "node_id": node_id,
            "count": entry.heartbeat_count,
        }
    
    def get(self, node_id: str) -> Optional[NodeModel]:
        """Get node by ID."""
        self._stats["lookups"] += 1
        
        entry = self._entries.get(node_id)
        return entry.node if entry else None
    
    def get_all(self) -> List[NodeModel]:
        """Get all registered nodes."""
        return [e.node for e in self._entries.values()]
    
    def get_by_type(self, node_type: NodeType) -> List[NodeModel]:
        """Get nodes by type."""
        self._stats["lookups"] += 1
        
        node_ids = self._by_type.get(node_type, set())
        return [
            self._entries[nid].node
            for nid in node_ids
            if nid in self._entries
        ]
    
    def get_by_capability(self, capability: str) -> List[NodeModel]:
        """Get nodes by capability."""
        self._stats["lookups"] += 1
        
        node_ids = self._by_capability.get(capability, set())
        return [
            self._entries[nid].node
            for nid in node_ids
            if nid in self._entries
        ]
    
    def get_by_capabilities(
        self,
        capabilities: List[str],
    ) -> List[NodeModel]:
        """Get nodes with all specified capabilities."""
        if not capabilities:
            return self.get_all()
        
        # Intersection of all capability sets
        node_sets = [
            self._by_capability.get(cap, set())
            for cap in capabilities
        ]
        
        if not node_sets:
            return []
        
        matching = node_sets[0].copy()
        for ns in node_sets[1:]:
            matching &= ns
        
        return [
            self._entries[nid].node
            for nid in matching
            if nid in self._entries
        ]
    
    def find_nodes(
        self,
        node_type: Optional[NodeType] = None,
        capabilities: Optional[List[str]] = None,
        min_trust: float = 0.0,
        max_load: float = 1.0,
    ) -> List[NodeModel]:
        """Find nodes matching criteria."""
        nodes = self.get_all()
        
        if node_type:
            nodes = [n for n in nodes if n.node_type == node_type]
        
        if capabilities:
            nodes = [
                n for n in nodes
                if all(c in n.capabilities for c in capabilities)
            ]
        
        if min_trust > 0:
            nodes = [n for n in nodes if n.trust_score >= min_trust]
        
        if max_load < 1.0:
            nodes = [n for n in nodes if n.load <= max_load]
        
        return nodes
    
    def prune_expired(self) -> Dict[str, Any]:
        """Remove expired entries."""
        now = datetime.now()
        expired = []
        
        for node_id, entry in list(self._entries.items()):
            if entry.expires_at and entry.expires_at < now:
                expired.append(node_id)
                self.deregister(node_id)
        
        self._stats["expirations"] += len(expired)
        
        return {
            "pruned": len(expired),
            "node_ids": expired,
        }
    
    def update_node(
        self,
        node_id: str,
        updates: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Update node properties."""
        if node_id not in self._entries:
            return {"updated": False, "reason": "not_found"}
        
        node = self._entries[node_id].node
        
        for key, value in updates.items():
            if hasattr(node, key):
                setattr(node, key, value)
        
        return {"updated": True, "node_id": node_id}
    
    def count(self) -> int:
        """Get node count."""
        return len(self._entries)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get registry statistics."""
        return {
            "total_nodes": len(self._entries),
            "node_types": {
                t.value: len(ids) for t, ids in self._by_type.items()
            },
            **self._stats,
        }
