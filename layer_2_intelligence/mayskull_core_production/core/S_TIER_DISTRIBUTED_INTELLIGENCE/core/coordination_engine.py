# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Coordination Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Distributed coordination engine.

Coordinates activities across distributed nodes.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class CoordinationType(Enum):
    """Types of coordination."""
    CONSENSUS = "consensus"
    LEADER_ELECTION = "leader_election"
    DISTRIBUTED_LOCK = "distributed_lock"
    BARRIER = "barrier"
    TASK_ASSIGNMENT = "task_assignment"


class ConsensusState(Enum):
    """Consensus states."""
    PROPOSING = "proposing"
    VOTING = "voting"
    COMMITTED = "committed"
    ABORTED = "aborted"


@dataclass
class CoordinationTask:
    """Coordination task."""
    id: str
    coord_type: CoordinationType
    participants: Set[str]
    state: str
    data: Dict[str, Any]
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class Lock:
    """Distributed lock."""
    id: str
    resource: str
    holder: str
    acquired_at: datetime
    expires_at: Optional[datetime] = None


class CoordinationEngine:
    """
    Distributed coordination engine.
    
    Coordinates distributed activities.
    """
    
    def __init__(self, node_id: str = "primary"):
        self._node_id = node_id
        self._tasks: Dict[str, CoordinationTask] = {}
        self._locks: Dict[str, Lock] = {}
        self._leader: Optional[str] = None
        self._barriers: Dict[str, Set[str]] = {}
        
        # Statistics
        self._stats = {
            "consensus_rounds": 0,
            "locks_acquired": 0,
            "leader_elections": 0,
        }
    
    def propose_consensus(
        self,
        proposal: Dict[str, Any],
        participants: Set[str],
    ) -> CoordinationTask:
        """Propose consensus to participants."""
        task = CoordinationTask(
            id=f"CONS-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            coord_type=CoordinationType.CONSENSUS,
            participants=participants,
            state=ConsensusState.PROPOSING.value,
            data={
                "proposal": proposal,
                "votes": {},
            },
        )
        
        self._tasks[task.id] = task
        self._stats["consensus_rounds"] += 1
        
        return task
    
    def vote(
        self,
        task_id: str,
        vote: bool,
        voter: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Vote on consensus proposal."""
        if task_id not in self._tasks:
            return {"voted": False, "reason": "task_not_found"}
        
        task = self._tasks[task_id]
        voter = voter or self._node_id
        
        task.data["votes"][voter] = vote
        task.state = ConsensusState.VOTING.value
        
        # Check if consensus reached
        votes = task.data["votes"]
        if len(votes) >= len(task.participants):
            if all(votes.values()):
                task.state = ConsensusState.COMMITTED.value
            else:
                task.state = ConsensusState.ABORTED.value
        
        return {
            "voted": True,
            "task_id": task_id,
            "state": task.state,
        }
    
    def acquire_lock(
        self,
        resource: str,
        timeout_seconds: Optional[int] = None,
    ) -> Optional[Lock]:
        """Acquire distributed lock."""
        if resource in self._locks:
            existing = self._locks[resource]
            if existing.expires_at and existing.expires_at < datetime.now():
                # Lock expired
                del self._locks[resource]
            else:
                return None
        
        now = datetime.now()
        
        lock = Lock(
            id=f"LOCK-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            resource=resource,
            holder=self._node_id,
            acquired_at=now,
            expires_at=(
                datetime.fromtimestamp(now.timestamp() + timeout_seconds)
                if timeout_seconds else None
            ),
        )
        
        self._locks[resource] = lock
        self._stats["locks_acquired"] += 1
        
        return lock
    
    def release_lock(
        self,
        resource: str,
    ) -> Dict[str, Any]:
        """Release distributed lock."""
        if resource not in self._locks:
            return {"released": False, "reason": "lock_not_found"}
        
        lock = self._locks[resource]
        
        if lock.holder != self._node_id:
            return {"released": False, "reason": "not_lock_holder"}
        
        del self._locks[resource]
        
        return {"released": True, "resource": resource}
    
    def elect_leader(
        self,
        candidates: Set[str],
    ) -> str:
        """Elect leader from candidates."""
        self._stats["leader_elections"] += 1
        
        # Simple election: highest ID wins
        if not candidates:
            self._leader = self._node_id
        else:
            self._leader = max(candidates)
        
        return self._leader
    
    def get_leader(self) -> Optional[str]:
        """Get current leader."""
        return self._leader
    
    def is_leader(self) -> bool:
        """Check if this node is leader."""
        return self._leader == self._node_id
    
    def create_barrier(
        self,
        barrier_id: str,
        participants: Set[str],
    ) -> Dict[str, Any]:
        """Create synchronization barrier."""
        self._barriers[barrier_id] = set()
        
        return {
            "barrier_id": barrier_id,
            "participants": len(participants),
        }
    
    def wait_at_barrier(
        self,
        barrier_id: str,
        node_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Wait at barrier."""
        if barrier_id not in self._barriers:
            return {"waiting": False, "reason": "barrier_not_found"}
        
        node_id = node_id or self._node_id
        self._barriers[barrier_id].add(node_id)
        
        return {
            "waiting": True,
            "barrier_id": barrier_id,
            "arrived": len(self._barriers[barrier_id]),
        }
    
    def check_barrier(
        self,
        barrier_id: str,
        expected: int,
    ) -> bool:
        """Check if barrier is complete."""
        if barrier_id not in self._barriers:
            return False
        
        return len(self._barriers[barrier_id]) >= expected
    
    def assign_task(
        self,
        task: Dict[str, Any],
        nodes: List[str],
    ) -> Dict[str, Any]:
        """Assign task to nodes."""
        if not nodes:
            return {"assigned": False, "reason": "no_nodes"}
        
        # Simple round-robin
        assigned_to = nodes[0]
        
        return {
            "assigned": True,
            "task": task,
            "node": assigned_to,
        }
    
    def get_task(self, task_id: str) -> Optional[CoordinationTask]:
        """Get coordination task."""
        return self._tasks.get(task_id)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get coordination statistics."""
        return {
            "node_id": self._node_id,
            "is_leader": self.is_leader(),
            "active_tasks": len(self._tasks),
            "active_locks": len(self._locks),
            **self._stats,
        }
