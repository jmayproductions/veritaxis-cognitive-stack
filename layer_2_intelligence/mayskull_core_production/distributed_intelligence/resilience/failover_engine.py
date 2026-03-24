# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Failover Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Failover engine.

Manages automatic failover for distributed nodes.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class FailoverMode(Enum):
    """Failover modes."""
    AUTOMATIC = "automatic"
    MANUAL = "manual"
    SCHEDULED = "scheduled"


class FailoverStatus(Enum):
    """Failover statuses."""
    IDLE = "idle"
    MONITORING = "monitoring"
    TRIGGERED = "triggered"
    IN_PROGRESS = "in_progress"
    COMPLETE = "complete"
    FAILED = "failed"


@dataclass
class FailoverTarget:
    """Failover target node."""
    node_id: str
    priority: int
    ready: bool = True
    last_health_check: datetime = field(default_factory=datetime.now)


@dataclass
class FailoverEvent:
    """Failover event."""
    id: str
    source_node: str
    target_node: str
    reason: str
    status: FailoverStatus
    triggered_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None


class FailoverEngine:
    """
    Failover engine.
    
    Manages automatic failover.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._targets: Dict[str, List[FailoverTarget]] = {}
        self._events: Dict[str, FailoverEvent] = {}
        
        # Configuration
        self._mode = FailoverMode.AUTOMATIC
        self._health_check_interval = 30  # seconds
        self._max_failures_before_failover = 3
        
        # Failure tracking
        self._failure_counts: Dict[str, int] = {}
        
        # Statistics
        self._stats = {
            "failovers_triggered": 0,
            "failovers_completed": 0,
            "failovers_failed": 0,
        }
    
    def register_target(
        self,
        source_node: str,
        target_node: str,
        priority: int = 1,
    ) -> FailoverTarget:
        """Register failover target."""
        target = FailoverTarget(
            node_id=target_node,
            priority=priority,
        )
        
        if source_node not in self._targets:
            self._targets[source_node] = []
        
        self._targets[source_node].append(target)
        
        # Sort by priority
        self._targets[source_node].sort(key=lambda t: t.priority)
        
        return target
    
    def report_failure(
        self,
        node_id: str,
    ) -> Dict[str, Any]:
        """Report node failure."""
        self._failure_counts[node_id] = self._failure_counts.get(node_id, 0) + 1
        
        if self._mode == FailoverMode.AUTOMATIC:
            if self._failure_counts[node_id] >= self._max_failures_before_failover:
                return self.trigger_failover(node_id, "max_failures_exceeded")
        
        return {
            "reported": True,
            "failure_count": self._failure_counts[node_id],
            "threshold": self._max_failures_before_failover,
        }
    
    def trigger_failover(
        self,
        source_node: str,
        reason: str = "manual",
    ) -> Dict[str, Any]:
        """Trigger failover for node."""
        targets = self._targets.get(source_node, [])
        
        # Find ready target
        target = None
        for t in targets:
            if t.ready:
                target = t
                break
        
        if not target:
            return {"triggered": False, "reason": "no_ready_targets"}
        
        event = FailoverEvent(
            id=f"fo-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            source_node=source_node,
            target_node=target.node_id,
            reason=reason,
            status=FailoverStatus.TRIGGERED,
        )
        
        self._events[event.id] = event
        self._stats["failovers_triggered"] += 1
        
        # Reset failure count
        self._failure_counts[source_node] = 0
        
        return {
            "triggered": True,
            "event_id": event.id,
            "target_node": target.node_id,
        }
    
    def start_failover(
        self,
        event_id: str,
    ) -> Dict[str, Any]:
        """Start failover process."""
        if event_id not in self._events:
            return {"started": False, "reason": "event_not_found"}
        
        event = self._events[event_id]
        event.status = FailoverStatus.IN_PROGRESS
        
        return {"started": True, "event_id": event_id}
    
    def complete_failover(
        self,
        event_id: str,
    ) -> Dict[str, Any]:
        """Complete failover."""
        if event_id not in self._events:
            return {"completed": False, "reason": "event_not_found"}
        
        event = self._events[event_id]
        event.status = FailoverStatus.COMPLETE
        event.completed_at = datetime.now()
        
        self._stats["failovers_completed"] += 1
        
        return {"completed": True, "event_id": event_id}
    
    def fail_failover(
        self,
        event_id: str,
        reason: str = "unknown",
    ) -> Dict[str, Any]:
        """Mark failover as failed."""
        if event_id not in self._events:
            return {"failed": False, "reason": "event_not_found"}
        
        event = self._events[event_id]
        event.status = FailoverStatus.FAILED
        event.completed_at = datetime.now()
        
        self._stats["failovers_failed"] += 1
        
        return {"failed": True, "event_id": event_id, "reason": reason}
    
    def update_target_health(
        self,
        source_node: str,
        target_node: str,
        ready: bool,
    ) -> Dict[str, Any]:
        """Update target health status."""
        targets = self._targets.get(source_node, [])
        
        for target in targets:
            if target.node_id == target_node:
                target.ready = ready
                target.last_health_check = datetime.now()
                return {"updated": True}
        
        return {"updated": False, "reason": "target_not_found"}
    
    def set_mode(
        self,
        mode: FailoverMode,
    ) -> Dict[str, Any]:
        """Set failover mode."""
        self._mode = mode
        return {"mode": mode.value}
    
    def get_targets(
        self,
        source_node: str,
    ) -> List[FailoverTarget]:
        """Get failover targets for node."""
        return self._targets.get(source_node, [])
    
    def get_event(
        self,
        event_id: str,
    ) -> Optional[FailoverEvent]:
        """Get failover event."""
        return self._events.get(event_id)
    
    def get_active_failovers(self) -> List[FailoverEvent]:
        """Get active failover events."""
        return [
            e for e in self._events.values()
            if e.status in (FailoverStatus.TRIGGERED, FailoverStatus.IN_PROGRESS)
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get failover statistics."""
        return {
            "node_id": self._node_id,
            "mode": self._mode.value,
            "monitored_nodes": len(self._targets),
            **self._stats,
        }
