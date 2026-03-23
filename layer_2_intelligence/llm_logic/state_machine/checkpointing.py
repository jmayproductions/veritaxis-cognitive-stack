"""
Checkpointing

State checkpointing and recovery for graph execution.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json


class CheckpointStrategy(Enum):
    """Checkpoint strategies"""
    NONE = "none"
    EVERY_NODE = "every_node"
    EVERY_N_NODES = "every_n_nodes"
    ON_CONDITION = "on_condition"
    MANUAL = "manual"


@dataclass
class StateSnapshot:
    """Snapshot of graph state"""
    snapshot_id: str
    graph_id: str
    node_id: str
    state: Dict[str, Any]
    timestamp: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Checkpoint:
    """Checkpoint for graph execution"""
    checkpoint_id: str
    execution_id: str
    graph_id: str
    snapshots: List[StateSnapshot] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    
    def add_snapshot(self, snapshot: StateSnapshot) -> None:
        """Add state snapshot to checkpoint"""
        self.snapshots.append(snapshot)
    
    def get_latest_snapshot(self) -> Optional[StateSnapshot]:
        """Get most recent snapshot"""
        return self.snapshots[-1] if self.snapshots else None
    
    def get_snapshot_at_node(self, node_id: str) -> Optional[StateSnapshot]:
        """Get snapshot at specific node"""
        for snapshot in reversed(self.snapshots):
            if snapshot.node_id == node_id:
                return snapshot
        return None


class CheckpointManager:
    """
    Manage checkpoints for graph execution.
    
    Features:
    - Multiple checkpoint strategies
    - State recovery from checkpoints
    - Checkpoint persistence
    - Automatic cleanup
    """
    
    def __init__(
        self,
        strategy: CheckpointStrategy = CheckpointStrategy.EVERY_NODE,
        checkpoint_interval: int = 5,
        max_checkpoints: int = 100
    ):
        self.strategy = strategy
        self.checkpoint_interval = checkpoint_interval
        self.max_checkpoints = max_checkpoints
        
        # Storage
        self.checkpoints: Dict[str, Checkpoint] = {}
        self.active_checkpoint: Optional[Checkpoint] = None
        
        # Tracking
        self.total_checkpoints: int = 0
        self.total_snapshots: int = 0
        self.nodes_since_checkpoint: int = 0
    
    def create_checkpoint(
        self,
        execution_id: str,
        graph_id: str
    ) -> Checkpoint:
        """Create new checkpoint"""
        checkpoint_id = f"cp_{execution_id}_{int(datetime.now().timestamp())}"
        
        checkpoint = Checkpoint(
            checkpoint_id=checkpoint_id,
            execution_id=execution_id,
            graph_id=graph_id
        )
        
        self.checkpoints[checkpoint_id] = checkpoint
        self.active_checkpoint = checkpoint
        self.total_checkpoints += 1
        
        # Cleanup old checkpoints
        if len(self.checkpoints) > self.max_checkpoints:
            self._cleanup_old_checkpoints()
        
        return checkpoint
    
    def should_checkpoint(self, node_id: str) -> bool:
        """Determine if checkpoint should be created"""
        if self.strategy == CheckpointStrategy.NONE:
            return False
        
        elif self.strategy == CheckpointStrategy.EVERY_NODE:
            return True
        
        elif self.strategy == CheckpointStrategy.EVERY_N_NODES:
            self.nodes_since_checkpoint += 1
            if self.nodes_since_checkpoint >= self.checkpoint_interval:
                self.nodes_since_checkpoint = 0
                return True
            return False
        
        elif self.strategy == CheckpointStrategy.MANUAL:
            return False
        
        return False
    
    def save_snapshot(
        self,
        graph_id: str,
        node_id: str,
        state: Dict[str, Any],
        metadata: Optional[Dict[str, Any]] = None
    ) -> StateSnapshot:
        """Save state snapshot"""
        snapshot = StateSnapshot(
            snapshot_id=f"snap_{int(datetime.now().timestamp())}",
            graph_id=graph_id,
            node_id=node_id,
            state=state.copy(),
            timestamp=datetime.now(),
            metadata=metadata or {}
        )
        
        if self.active_checkpoint:
            self.active_checkpoint.add_snapshot(snapshot)
        
        self.total_snapshots += 1
        return snapshot
    
    def restore_from_checkpoint(
        self,
        checkpoint_id: str,
        node_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Restore state from checkpoint"""
        if checkpoint_id not in self.checkpoints:
            return None
        
        checkpoint = self.checkpoints[checkpoint_id]
        
        if node_id:
            # Restore from specific node
            snapshot = checkpoint.get_snapshot_at_node(node_id)
        else:
            # Restore latest
            snapshot = checkpoint.get_latest_snapshot()
        
        return snapshot.state if snapshot else None
    
    def get_checkpoint_history(
        self,
        graph_id: str
    ) -> List[Checkpoint]:
        """Get checkpoint history for graph"""
        return [
            cp for cp in self.checkpoints.values()
            if cp.graph_id == graph_id
        ]
    
    def _cleanup_old_checkpoints(self) -> None:
        """Remove oldest checkpoints"""
        sorted_checkpoints = sorted(
            self.checkpoints.items(),
            key=lambda x: x[1].created_at
        )
        
        # Keep only most recent max_checkpoints
        to_remove = sorted_checkpoints[:-self.max_checkpoints]
        
        for checkpoint_id, _ in to_remove:
            del self.checkpoints[checkpoint_id]
    
    def export_checkpoint(
        self,
        checkpoint_id: str
    ) -> Optional[Dict[str, Any]]:
        """Export checkpoint to dict"""
        if checkpoint_id not in self.checkpoints:
            return None
        
        checkpoint = self.checkpoints[checkpoint_id]
        
        return {
            'checkpoint_id': checkpoint.checkpoint_id,
            'execution_id': checkpoint.execution_id,
            'graph_id': checkpoint.graph_id,
            'created_at': checkpoint.created_at.isoformat(),
            'snapshots': [
                {
                    'snapshot_id': snap.snapshot_id,
                    'node_id': snap.node_id,
                    'state': snap.state,
                    'timestamp': snap.timestamp.isoformat(),
                    'metadata': snap.metadata
                }
                for snap in checkpoint.snapshots
            ]
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get checkpoint statistics"""
        return {
            'total_checkpoints': self.total_checkpoints,
            'active_checkpoints': len(self.checkpoints),
            'total_snapshots': self.total_snapshots,
            'strategy': self.strategy.value,
            'checkpoint_interval': self.checkpoint_interval,
            'max_checkpoints': self.max_checkpoints
        }
