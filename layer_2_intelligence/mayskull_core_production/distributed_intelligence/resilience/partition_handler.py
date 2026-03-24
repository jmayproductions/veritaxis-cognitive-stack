# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Partition Handler
# ═══════════════════════════════════════════════════════════════════════════════

"""
Partition handler.

Handles network partitions in distributed systems.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class PartitionState(Enum):
    """Partition states."""
    CONNECTED = "connected"
    SUSPECTED = "suspected"
    PARTITIONED = "partitioned"
    HEALING = "healing"
    HEALED = "healed"


class PartitionStrategy(Enum):
    """Partition handling strategies."""
    MAJORITY_WINS = "majority_wins"
    DESIGNATED_PRIMARY = "designated_primary"
    READ_ONLY = "read_only"
    FULL_STOP = "full_stop"


@dataclass
class Partition:
    """Network partition."""
    id: str
    nodes: Set[str]
    isolated_from: Set[str]
    state: PartitionState
    strategy: PartitionStrategy
    detected_at: datetime = field(default_factory=datetime.now)
    healed_at: Optional[datetime] = None


class PartitionHandler:
    """
    Partition handler.
    
    Handles network partitions.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._partitions: Dict[str, Partition] = {}
        self._node_connectivity: Dict[str, Set[str]] = {}
        
        # Configuration
        self._strategy = PartitionStrategy.MAJORITY_WINS
        self._detection_threshold = 3  # missed heartbeats
        
        # Health tracking
        self._missed_heartbeats: Dict[str, int] = {}
        
        # Statistics
        self._stats = {
            "partitions_detected": 0,
            "partitions_healed": 0,
            "nodes_isolated": 0,
        }
    
    def register_node(
        self,
        node_id: str,
        connected_to: Set[str],
    ) -> Dict[str, Any]:
        """Register node connectivity."""
        self._node_connectivity[node_id] = connected_to
        self._missed_heartbeats[node_id] = 0
        return {"registered": True, "node_id": node_id}
    
    def report_heartbeat(
        self,
        node_id: str,
    ) -> Dict[str, Any]:
        """Report heartbeat from node."""
        if node_id in self._missed_heartbeats:
            self._missed_heartbeats[node_id] = 0
        return {"received": True}
    
    def report_missed_heartbeat(
        self,
        node_id: str,
    ) -> Dict[str, Any]:
        """Report missed heartbeat."""
        self._missed_heartbeats[node_id] = self._missed_heartbeats.get(node_id, 0) + 1
        
        if self._missed_heartbeats[node_id] >= self._detection_threshold:
            return self.detect_partition([node_id])
        
        return {
            "reported": True,
            "missed_count": self._missed_heartbeats[node_id],
        }
    
    def detect_partition(
        self,
        isolated_nodes: List[str],
    ) -> Dict[str, Any]:
        """Detect network partition."""
        # Find connected group
        connected = set(self._node_connectivity.keys()) - set(isolated_nodes)
        isolated = set(isolated_nodes)
        
        partition = Partition(
            id=f"part-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            nodes=connected,
            isolated_from=isolated,
            state=PartitionState.PARTITIONED,
            strategy=self._strategy,
        )
        
        self._partitions[partition.id] = partition
        self._stats["partitions_detected"] += 1
        self._stats["nodes_isolated"] += len(isolated)
        
        return {
            "detected": True,
            "partition_id": partition.id,
            "isolated_nodes": list(isolated),
        }
    
    def apply_strategy(
        self,
        partition_id: str,
    ) -> Dict[str, Any]:
        """Apply partition handling strategy."""
        if partition_id not in self._partitions:
            return {"applied": False, "reason": "not_found"}
        
        partition = self._partitions[partition_id]
        
        if partition.strategy == PartitionStrategy.MAJORITY_WINS:
            # Connected group continues, isolated becomes read-only
            return {
                "applied": True,
                "action": "majority_continues",
                "active_nodes": len(partition.nodes),
            }
        
        elif partition.strategy == PartitionStrategy.READ_ONLY:
            return {
                "applied": True,
                "action": "all_read_only",
            }
        
        elif partition.strategy == PartitionStrategy.FULL_STOP:
            return {
                "applied": True,
                "action": "halt_operations",
            }
        
        return {"applied": True, "strategy": partition.strategy.value}
    
    def begin_healing(
        self,
        partition_id: str,
    ) -> Dict[str, Any]:
        """Begin partition healing."""
        if partition_id not in self._partitions:
            return {"started": False, "reason": "not_found"}
        
        partition = self._partitions[partition_id]
        partition.state = PartitionState.HEALING
        
        return {"started": True, "partition_id": partition_id}
    
    def complete_healing(
        self,
        partition_id: str,
    ) -> Dict[str, Any]:
        """Complete partition healing."""
        if partition_id not in self._partitions:
            return {"healed": False, "reason": "not_found"}
        
        partition = self._partitions[partition_id]
        partition.state = PartitionState.HEALED
        partition.healed_at = datetime.now()
        
        # Reset heartbeat counters
        for node_id in partition.isolated_from:
            self._missed_heartbeats[node_id] = 0
        
        self._stats["partitions_healed"] += 1
        
        return {"healed": True, "partition_id": partition_id}
    
    def get_partition(
        self,
        partition_id: str,
    ) -> Optional[Partition]:
        """Get partition."""
        return self._partitions.get(partition_id)
    
    def get_active_partitions(self) -> List[Partition]:
        """Get active partitions."""
        return [
            p for p in self._partitions.values()
            if p.state in (PartitionState.PARTITIONED, PartitionState.HEALING)
        ]
    
    def is_partitioned(self) -> bool:
        """Check if network is partitioned."""
        return len(self.get_active_partitions()) > 0
    
    def set_strategy(
        self,
        strategy: PartitionStrategy,
    ) -> Dict[str, Any]:
        """Set partition handling strategy."""
        self._strategy = strategy
        return {"strategy": strategy.value}
    
    def get_stats(self) -> Dict[str, Any]:
        """Get handler statistics."""
        return {
            "node_id": self._node_id,
            "strategy": self._strategy.value,
            "known_nodes": len(self._node_connectivity),
            "active_partitions": len(self.get_active_partitions()),
            **self._stats,
        }
