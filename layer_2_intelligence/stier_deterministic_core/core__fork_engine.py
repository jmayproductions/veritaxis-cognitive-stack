# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Fork Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from enum import Enum
import copy
import uuid


class ForkType(str, Enum):
    """Types of forks."""
    BRANCH = "branch"         # Parallel development
    EXPERIMENT = "experiment"  # Experimental path
    ROLLBACK = "rollback"     # Rollback fork
    SIMULATION = "simulation"  # Simulation fork


@dataclass
class Fork:
    """Represents a fork in execution."""
    fork_id: str
    fork_type: ForkType
    created_at: datetime
    source_snapshot_id: str
    source_execution_id: str
    name: str
    state: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    active: bool = True
    merged_into: Optional[str] = None


class ForkEngine:
    """
    Manages execution forks for parallel intelligence paths.
    
    Enables:
    - Parallel execution experiments
    - A/B testing of prompts
    - Rollback alternatives
    - Simulation branching
    """
    
    def __init__(self):
        self._forks: Dict[str, Fork] = {}
        self._main_line: List[str] = []  # Main execution line
        self._active_fork: Optional[str] = None
    
    def fork(
        self,
        snapshot_id: str,
        execution_id: str,
        name: str,
        fork_type: ForkType = ForkType.BRANCH,
        state: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Fork:
        """
        Create a fork from a snapshot.
        
        Args:
            snapshot_id: Snapshot to fork from
            execution_id: Current execution ID
            name: Name for the fork
            fork_type: Type of fork
            state: Optional state to copy
            metadata: Optional metadata
            
        Returns:
            New Fork object
        """
        fork_id = str(uuid.uuid4())
        
        fork = Fork(
            fork_id=fork_id,
            fork_type=fork_type,
            created_at=datetime.now(),
            source_snapshot_id=snapshot_id,
            source_execution_id=execution_id,
            name=name,
            state=copy.deepcopy(state) if state else {},
            metadata=metadata or {},
        )
        
        self._forks[fork_id] = fork
        
        return fork
    
    def switch_to_fork(self, fork_id: str) -> bool:
        """Switch active execution to a fork."""
        if fork_id in self._forks:
            fork = self._forks[fork_id]
            if fork.active:
                self._active_fork = fork_id
                return True
        return False
    
    def get_active_fork(self) -> Optional[Fork]:
        """Get the currently active fork."""
        if self._active_fork:
            return self._forks.get(self._active_fork)
        return None
    
    def merge(
        self,
        source_fork_id: str,
        target_fork_id: Optional[str] = None,
        strategy: str = "replace",
    ) -> bool:
        """
        Merge a fork back into main line or another fork.
        
        Args:
            source_fork_id: Fork to merge from
            target_fork_id: Optional target fork (None = main line)
            strategy: Merge strategy (replace, combine, selective)
            
        Returns:
            True if merge successful
        """
        source = self._forks.get(source_fork_id)
        if not source:
            return False
        
        if target_fork_id:
            target = self._forks.get(target_fork_id)
            if not target:
                return False
            
            # Merge into target fork
            if strategy == "replace":
                target.state = copy.deepcopy(source.state)
            elif strategy == "combine":
                target.state.update(source.state)
            
            source.merged_into = target_fork_id
        else:
            # Merge into main line
            source.merged_into = "main"
            self._main_line.append(source_fork_id)
        
        source.active = False
        
        if self._active_fork == source_fork_id:
            self._active_fork = target_fork_id
        
        return True
    
    def close_fork(self, fork_id: str) -> bool:
        """Close a fork without merging."""
        fork = self._forks.get(fork_id)
        if fork:
            fork.active = False
            if self._active_fork == fork_id:
                self._active_fork = None
            return True
        return False
    
    def compare_forks(
        self,
        fork_a_id: str,
        fork_b_id: str,
    ) -> Dict[str, Any]:
        """Compare two forks."""
        fork_a = self._forks.get(fork_a_id)
        fork_b = self._forks.get(fork_b_id)
        
        if not fork_a or not fork_b:
            return {"error": "Fork not found"}
        
        # Compare states
        keys_a = set(fork_a.state.keys())
        keys_b = set(fork_b.state.keys())
        
        only_in_a = keys_a - keys_b
        only_in_b = keys_b - keys_a
        common = keys_a & keys_b
        
        different = {}
        for key in common:
            if fork_a.state[key] != fork_b.state[key]:
                different[key] = {
                    "fork_a": fork_a.state[key],
                    "fork_b": fork_b.state[key],
                }
        
        return {
            "fork_a": fork_a_id,
            "fork_b": fork_b_id,
            "only_in_a": list(only_in_a),
            "only_in_b": list(only_in_b),
            "different": different,
            "common_unchanged": len(common) - len(different),
        }
    
    def get_fork(self, fork_id: str) -> Optional[Fork]:
        """Get a fork by ID."""
        return self._forks.get(fork_id)
    
    def get_forks_from_snapshot(self, snapshot_id: str) -> List[Fork]:
        """Get all forks from a specific snapshot."""
        return [
            fork for fork in self._forks.values()
            if fork.source_snapshot_id == snapshot_id
        ]
    
    def get_active_forks(self) -> List[Fork]:
        """Get all active forks."""
        return [fork for fork in self._forks.values() if fork.active]
    
    def get_fork_tree(self) -> Dict[str, Any]:
        """Get tree structure of all forks."""
        tree = {"main": [], "branches": {}}
        
        for fork_id in self._main_line:
            fork = self._forks.get(fork_id)
            if fork:
                tree["main"].append({
                    "fork_id": fork_id,
                    "name": fork.name,
                    "created_at": fork.created_at.isoformat(),
                })
        
        for fork in self._forks.values():
            if fork.fork_id not in self._main_line:
                tree["branches"][fork.fork_id] = {
                    "name": fork.name,
                    "type": fork.fork_type.value,
                    "source": fork.source_snapshot_id,
                    "active": fork.active,
                    "created_at": fork.created_at.isoformat(),
                }
        
        return tree
    
    def get_stats(self) -> Dict[str, Any]:
        """Get fork statistics."""
        active = sum(1 for f in self._forks.values() if f.active)
        merged = sum(1 for f in self._forks.values() if f.merged_into)
        
        return {
            "total_forks": len(self._forks),
            "active_forks": active,
            "merged_forks": merged,
            "main_line_length": len(self._main_line),
        }
