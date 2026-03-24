"""
Scheduler - Latency & Priority Control
=======================================

Supports early exits, parallel-safe planning, and graceful degradation hooks.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Set
from enum import Enum
import heapq
import time
import logging

logger = logging.getLogger(__name__)


class Priority(Enum):
    """Execution priorities."""
    CRITICAL = 0
    HIGH = 1
    NORMAL = 2
    LOW = 3
    BACKGROUND = 4


class ScheduleStatus(Enum):
    """Status of scheduled items."""
    PENDING = "pending"
    READY = "ready"
    RUNNING = "running"
    COMPLETED = "completed"
    PREEMPTED = "preempted"
    CANCELLED = "cancelled"


@dataclass(order=True)
class ScheduledItem:
    """Item in the schedule queue."""
    priority: int
    scheduled_at: float = field(compare=False)
    node_id: str = field(compare=False)
    status: ScheduleStatus = field(default=ScheduleStatus.PENDING, compare=False)
    dependencies: Set[str] = field(default_factory=set, compare=False)
    metadata: Dict[str, Any] = field(default_factory=dict, compare=False)


class Scheduler:
    """
    Latency and priority control for execution.
    
    Supports:
    - Early exits
    - Parallel-safe planning
    - Graceful degradation hooks
    - Priority-based scheduling
    """
    
    def __init__(self, max_parallel: int = 4):
        self.max_parallel = max_parallel
        self._queue: List[ScheduledItem] = []
        self._running: Dict[str, ScheduledItem] = {}
        self._completed: Dict[str, ScheduledItem] = {}
        self._preempted: List[str] = []
        # RT-010: Track latency per node for execution timing metrics
        self._node_latencies: Dict[str, Dict[str, float]] = {}
        self._node_start_times: Dict[str, float] = {}
    
    def schedule(
        self,
        node_id: str,
        priority: Priority = Priority.NORMAL,
        dependencies: Optional[Set[str]] = None
    ) -> ScheduledItem:
        """Schedule a node for execution."""
        item = ScheduledItem(
            priority=priority.value,
            scheduled_at=time.time(),
            node_id=node_id,
            dependencies=dependencies or set()
        )
        heapq.heappush(self._queue, item)
        logger.debug(f"Scheduled {node_id} with priority {priority.name}")
        return item
    
    def get_next(self) -> Optional[ScheduledItem]:
        """Get the next item ready for execution."""
        if len(self._running) >= self.max_parallel:
            return None
        
        # Find first item with satisfied dependencies
        ready_items = []
        for item in self._queue:
            if item.status != ScheduleStatus.PENDING:
                continue
            if item.dependencies.issubset(self._completed.keys()):
                ready_items.append(item)
        
        if not ready_items:
            return None
        
        # Get highest priority ready item
        ready_items.sort(key=lambda x: x.priority)
        item = ready_items[0]
        
        self._queue.remove(item)
        item.status = ScheduleStatus.RUNNING
        self._running[item.node_id] = item
        # RT-010: Record start time for latency measurement
        self._node_start_times[item.node_id] = time.time()
        
        return item
    
    def complete(self, node_id: str) -> None:
        """Mark a node as completed."""
        if node_id in self._running:
            item = self._running.pop(node_id)
            item.status = ScheduleStatus.COMPLETED
            self._completed[node_id] = item
            # RT-010: Calculate and record latency metrics
            if node_id in self._node_start_times:
                start_time = self._node_start_times.pop(node_id)
                latency_ms = (time.time() - start_time) * 1000
                self._node_latencies[node_id] = {
                    "start_time": start_time,
                    "end_time": time.time(),
                    "latency_ms": latency_ms,
                }
            logger.debug(f"Completed {node_id}")
    
    def preempt(self, node_id: str) -> bool:
        """Preempt a running or scheduled node."""
        # Check running
        if node_id in self._running:
            item = self._running.pop(node_id)
            item.status = ScheduleStatus.PREEMPTED
            self._preempted.append(node_id)
            logger.info(f"Preempted running node {node_id}")
            return True
        
        # Check queue
        for item in self._queue:
            if item.node_id == node_id:
                item.status = ScheduleStatus.PREEMPTED
                self._queue.remove(item)
                self._preempted.append(node_id)
                logger.info(f"Preempted scheduled node {node_id}")
                return True
        
        return False
    
    def cancel(self, node_id: str) -> bool:
        """Cancel a scheduled node."""
        for item in self._queue:
            if item.node_id == node_id:
                item.status = ScheduleStatus.CANCELLED
                self._queue.remove(item)
                logger.info(f"Cancelled {node_id}")
                return True
        return False
    
    def cancel_all(self) -> int:
        """Cancel all pending items."""
        count = len(self._queue)
        for item in self._queue:
            item.status = ScheduleStatus.CANCELLED
        self._queue.clear()
        logger.info(f"Cancelled {count} scheduled items")
        return count
    
    def is_empty(self) -> bool:
        """Check if schedule is empty."""
        return len(self._queue) == 0 and len(self._running) == 0
    
    def pending_count(self) -> int:
        """Get count of pending items."""
        return len(self._queue)
    
    def running_count(self) -> int:
        """Get count of running items."""
        return len(self._running)
    
    def get_status(self) -> Dict[str, Any]:
        """Get scheduler status."""
        return {
            "pending": self.pending_count(),
            "running": self.running_count(),
            "completed": len(self._completed),
            "preempted": len(self._preempted),
            "max_parallel": self.max_parallel,
        }
    
    def get_running_nodes(self) -> List[str]:
        """Get list of currently running node IDs."""
        return list(self._running.keys())
    
    def get_pending_nodes(self) -> List[str]:
        """Get list of pending node IDs."""
        return [item.node_id for item in self._queue]
    
    def has_dependency(self, node_id: str, dependency: str) -> bool:
        """Check if node has a specific dependency."""
        for item in self._queue:
            if item.node_id == node_id:
                return dependency in item.dependencies
        return False
    
    def add_dependency(self, node_id: str, dependency: str) -> bool:
        """Add a dependency to a scheduled node."""
        for item in self._queue:
            if item.node_id == node_id:
                item.dependencies.add(dependency)
                return True
        return False
    
    def get_node_latency(self, node_id: str) -> Optional[Dict[str, float]]:
        """RT-010: Get latency metrics for a specific node."""
        return self._node_latencies.get(node_id)
    
    def get_all_latencies(self) -> Dict[str, Dict[str, float]]:
        """RT-010: Get latency metrics for all completed nodes."""
        return self._node_latencies.copy()
    
    def get_average_latency(self) -> float:
        """RT-010: Get average latency across all completed nodes (in ms)."""
        if not self._node_latencies:
            return 0.0
        latencies = [entry["latency_ms"] for entry in self._node_latencies.values()]
        return sum(latencies) / len(latencies)
    
    def get_slowest_node(self) -> Optional[tuple]:
        """RT-010: Get slowest node ID and its latency (in ms)."""
        if not self._node_latencies:
            return None
        slowest_id = max(self._node_latencies.keys(), 
                        key=lambda nid: self._node_latencies[nid]["latency_ms"])
        latency = self._node_latencies[slowest_id]["latency_ms"]
        return (slowest_id, latency)


def create_scheduler(max_parallel: int = 4) -> Scheduler:
    """Factory function."""
    return Scheduler(max_parallel=max_parallel)
