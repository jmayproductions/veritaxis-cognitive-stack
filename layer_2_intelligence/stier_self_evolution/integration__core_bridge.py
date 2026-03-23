# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Core Bridge
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class BridgeStatus(str, Enum):
    """Bridge connection status."""
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    SYNCING = "syncing"
    ERROR = "error"


class EventType(str, Enum):
    """Bridge event types."""
    CONNECT = "connect"
    DISCONNECT = "disconnect"
    SYNC = "sync"
    ERROR = "error"
    DATA = "data"


@dataclass
class BridgeEvent:
    """A bridge event."""
    event_id: str
    event_type: EventType
    source: str
    target: str
    data: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class BridgeConnection:
    """A bridge connection."""
    connection_id: str
    source: str
    target: str
    status: BridgeStatus
    established: datetime
    last_sync: Optional[datetime] = None


class CoreBridge:
    """
    Bridge to S_TIER_LLM_CORE components.
    
    Integrates:
    - Core LLM components
    - Base infrastructure
    - Shared utilities
    """
    
    def __init__(self):
        self._connections: Dict[str, BridgeConnection] = {}
        self._events: List[BridgeEvent] = []
        self._handlers: Dict[EventType, List[Callable]] = {}
        self._status = BridgeStatus.DISCONNECTED
        self._core_components: List[str] = []
    
    def register_handler(
        self,
        event_type: EventType,
        handler: Callable[[BridgeEvent], None],
    ) -> None:
        """Register an event handler."""
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)
    
    def connect(self, component: str) -> BridgeConnection:
        """Connect to a core component."""
        connection = BridgeConnection(
            connection_id=str(uuid.uuid4()),
            source="self_evolution",
            target=component,
            status=BridgeStatus.CONNECTING,
            established=datetime.now(),
        )
        
        self._connections[component] = connection
        
        # Simulate connection
        connection.status = BridgeStatus.CONNECTED
        self._core_components.append(component)
        
        self._emit_event(EventType.CONNECT, component, {"status": "connected"})
        
        if len(self._connections) > 0:
            self._status = BridgeStatus.CONNECTED
        
        return connection
    
    def disconnect(self, component: str) -> bool:
        """Disconnect from a core component."""
        if component not in self._connections:
            return False
        
        self._connections[component].status = BridgeStatus.DISCONNECTED
        del self._connections[component]
        
        if component in self._core_components:
            self._core_components.remove(component)
        
        self._emit_event(EventType.DISCONNECT, component, {"status": "disconnected"})
        
        if len(self._connections) == 0:
            self._status = BridgeStatus.DISCONNECTED
        
        return True
    
    def sync(self, component: str, data: Dict[str, Any]) -> bool:
        """Sync data with a core component."""
        if component not in self._connections:
            return False
        
        connection = self._connections[component]
        if connection.status != BridgeStatus.CONNECTED:
            return False
        
        connection.status = BridgeStatus.SYNCING
        connection.last_sync = datetime.now()
        
        self._emit_event(EventType.SYNC, component, data)
        
        connection.status = BridgeStatus.CONNECTED
        return True
    
    def send(
        self,
        component: str,
        data: Dict[str, Any],
    ) -> bool:
        """Send data to a core component."""
        if component not in self._connections:
            return False
        
        self._emit_event(EventType.DATA, component, data)
        return True
    
    def _emit_event(
        self,
        event_type: EventType,
        target: str,
        data: Dict[str, Any],
    ) -> None:
        """Emit an event."""
        event = BridgeEvent(
            event_id=str(uuid.uuid4()),
            event_type=event_type,
            source="self_evolution",
            target=target,
            data=data,
        )
        
        self._events.append(event)
        
        # Call handlers
        for handler in self._handlers.get(event_type, []):
            try:
                handler(event)
            except Exception:
                pass
    
    def get_connection(self, component: str) -> Optional[BridgeConnection]:
        """Get connection for a component."""
        return self._connections.get(component)
    
    def get_status(self) -> BridgeStatus:
        """Get overall bridge status."""
        return self._status
    
    def get_connected_components(self) -> List[str]:
        """Get list of connected components."""
        return [
            c for c, conn in self._connections.items()
            if conn.status == BridgeStatus.CONNECTED
        ]
    
    def get_recent_events(self, limit: int = 10) -> List[BridgeEvent]:
        """Get recent events."""
        return self._events[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get bridge statistics."""
        by_status = {}
        for conn in self._connections.values():
            status = conn.status.value
            by_status[status] = by_status.get(status, 0) + 1
        
        return {
            "status": self._status.value,
            "total_connections": len(self._connections),
            "total_events": len(self._events),
            "handlers_registered": sum(len(h) for h in self._handlers.values()),
            "by_status": by_status,
        }
