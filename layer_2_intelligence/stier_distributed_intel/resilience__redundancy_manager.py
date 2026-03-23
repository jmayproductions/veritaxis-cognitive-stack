# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Redundancy Manager
# ═══════════════════════════════════════════════════════════════════════════════

"""
Redundancy manager.

Manages data and compute redundancy.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class RedundancyLevel(Enum):
    """Redundancy levels."""
    NONE = 0
    SINGLE = 1
    DUAL = 2
    TRIPLE = 3
    QUORUM = 4


class ReplicaState(Enum):
    """Replica states."""
    SYNCED = "synced"
    SYNCING = "syncing"
    STALE = "stale"
    OFFLINE = "offline"


@dataclass
class Replica:
    """Data replica."""
    id: str
    node_id: str
    data_id: str
    state: ReplicaState
    version: int = 0
    last_sync: datetime = field(default_factory=datetime.now)


@dataclass
class ReplicationGroup:
    """Replication group."""
    id: str
    data_id: str
    primary: str
    replicas: List[str]
    level: RedundancyLevel
    created_at: datetime = field(default_factory=datetime.now)


class RedundancyManager:
    """
    Redundancy manager.
    
    Manages data and compute redundancy.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._replicas: Dict[str, Replica] = {}
        self._groups: Dict[str, ReplicationGroup] = {}
        
        # Node pools for replication
        self._node_pool: Set[str] = set()
        
        # Default settings
        self._default_level = RedundancyLevel.DUAL
        
        # Statistics
        self._stats = {
            "replicas_created": 0,
            "replicas_synced": 0,
            "groups_created": 0,
        }
    
    def add_to_pool(
        self,
        node_id: str,
    ) -> Dict[str, Any]:
        """Add node to replication pool."""
        self._node_pool.add(node_id)
        return {"added": True, "pool_size": len(self._node_pool)}
    
    def create_group(
        self,
        data_id: str,
        level: Optional[RedundancyLevel] = None,
    ) -> ReplicationGroup:
        """Create replication group."""
        level = level or self._default_level
        
        # Select nodes for replication
        available = list(self._node_pool)
        replica_count = min(level.value, len(available))
        
        primary = self._node_id
        replicas = available[:replica_count] if replica_count > 0 else []
        
        group = ReplicationGroup(
            id=f"grp-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            data_id=data_id,
            primary=primary,
            replicas=replicas,
            level=level,
        )
        
        self._groups[group.id] = group
        self._stats["groups_created"] += 1
        
        # Create replica records
        for node_id in replicas:
            self._create_replica(node_id, data_id)
        
        return group
    
    def _create_replica(
        self,
        node_id: str,
        data_id: str,
    ) -> Replica:
        """Create replica record."""
        replica = Replica(
            id=f"rep-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            node_id=node_id,
            data_id=data_id,
            state=ReplicaState.SYNCING,
        )
        
        self._replicas[replica.id] = replica
        self._stats["replicas_created"] += 1
        
        return replica
    
    def sync_replica(
        self,
        replica_id: str,
        version: int,
    ) -> Dict[str, Any]:
        """Mark replica as synced."""
        if replica_id not in self._replicas:
            return {"synced": False, "reason": "not_found"}
        
        replica = self._replicas[replica_id]
        replica.state = ReplicaState.SYNCED
        replica.version = version
        replica.last_sync = datetime.now()
        
        self._stats["replicas_synced"] += 1
        
        return {"synced": True, "replica_id": replica_id}
    
    def mark_stale(
        self,
        replica_id: str,
    ) -> Dict[str, Any]:
        """Mark replica as stale."""
        if replica_id not in self._replicas:
            return {"marked": False, "reason": "not_found"}
        
        self._replicas[replica_id].state = ReplicaState.STALE
        
        return {"marked": True, "replica_id": replica_id}
    
    def get_replicas(
        self,
        data_id: str,
    ) -> List[Replica]:
        """Get replicas for data."""
        return [r for r in self._replicas.values() if r.data_id == data_id]
    
    def get_synced_replicas(
        self,
        data_id: str,
    ) -> List[Replica]:
        """Get synced replicas for data."""
        return [
            r for r in self._replicas.values()
            if r.data_id == data_id and r.state == ReplicaState.SYNCED
        ]
    
    def check_redundancy(
        self,
        data_id: str,
    ) -> Dict[str, Any]:
        """Check redundancy level for data."""
        replicas = self.get_synced_replicas(data_id)
        
        # Find group
        group = None
        for g in self._groups.values():
            if g.data_id == data_id:
                group = g
                break
        
        if not group:
            return {
                "data_id": data_id,
                "required": 0,
                "actual": len(replicas),
                "sufficient": False,
            }
        
        return {
            "data_id": data_id,
            "required": group.level.value,
            "actual": len(replicas),
            "sufficient": len(replicas) >= group.level.value,
        }
    
    def promote_replica(
        self,
        replica_id: str,
    ) -> Dict[str, Any]:
        """Promote replica to primary."""
        if replica_id not in self._replicas:
            return {"promoted": False, "reason": "replica_not_found"}
        
        replica = self._replicas[replica_id]
        
        # Find group
        for group in self._groups.values():
            if group.data_id == replica.data_id:
                old_primary = group.primary
                group.primary = replica.node_id
                
                # Old primary becomes replica
                if old_primary in group.replicas:
                    group.replicas.remove(old_primary)
                group.replicas.append(old_primary)
                
                return {
                    "promoted": True,
                    "new_primary": replica.node_id,
                    "old_primary": old_primary,
                }
        
        return {"promoted": False, "reason": "group_not_found"}
    
    def get_group(
        self,
        group_id: str,
    ) -> Optional[ReplicationGroup]:
        """Get replication group."""
        return self._groups.get(group_id)
    
    def set_default_level(
        self,
        level: RedundancyLevel,
    ) -> Dict[str, Any]:
        """Set default redundancy level."""
        self._default_level = level
        return {"level": level.value}
    
    def get_stats(self) -> Dict[str, Any]:
        """Get redundancy statistics."""
        return {
            "node_id": self._node_id,
            "pool_size": len(self._node_pool),
            "total_replicas": len(self._replicas),
            "synced_replicas": len([r for r in self._replicas.values() if r.state == ReplicaState.SYNCED]),
            **self._stats,
        }
