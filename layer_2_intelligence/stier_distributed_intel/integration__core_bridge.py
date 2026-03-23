# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Core Bridge
# ═══════════════════════════════════════════════════════════════════════════════

"""
Core bridge.

Integrates with S_TIER_LLM_CORE base components.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class CoreComponent(Enum):
    """Core components."""
    THINKING = "thinking"
    MEMORY = "memory"
    REASONING = "reasoning"
    PLANNING = "planning"
    EXECUTION = "execution"


class BridgeState(Enum):
    """Bridge states."""
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    ERROR = "error"


@dataclass
class CoreConnection:
    """Connection to core component."""
    component: CoreComponent
    node_id: str
    state: BridgeState
    latency_ms: float = 0.0
    connected_at: Optional[datetime] = None


class CoreBridge:
    """
    Core bridge.
    
    Connects distributed nodes to core LLM components.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._connections: Dict[CoreComponent, CoreConnection] = {}
        
        # Message queue
        self._pending_messages: List[Dict[str, Any]] = []
        
        # Statistics
        self._stats = {
            "connections_established": 0,
            "messages_sent": 0,
            "messages_received": 0,
        }
    
    def connect(
        self,
        component: CoreComponent,
        target_node: str,
    ) -> CoreConnection:
        """Connect to core component."""
        connection = CoreConnection(
            component=component,
            node_id=target_node,
            state=BridgeState.CONNECTING,
        )
        
        # Simulate connection
        connection.state = BridgeState.CONNECTED
        connection.connected_at = datetime.now()
        connection.latency_ms = 5.0  # Simulated
        
        self._connections[component] = connection
        self._stats["connections_established"] += 1
        
        return connection
    
    def disconnect(
        self,
        component: CoreComponent,
    ) -> bool:
        """Disconnect from core component."""
        if component not in self._connections:
            return False
        
        del self._connections[component]
        return True
    
    def send_to_thinking(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Send to thinking module."""
        if CoreComponent.THINKING not in self._connections:
            return {"sent": False, "reason": "not_connected"}
        
        message = {
            "type": "thinking_request",
            "prompt": prompt,
            "context": context or {},
            "from_node": self._node_id,
            "timestamp": datetime.now().isoformat(),
        }
        
        self._pending_messages.append(message)
        self._stats["messages_sent"] += 1
        
        return {"sent": True, "message_id": len(self._pending_messages)}
    
    def send_to_memory(
        self,
        operation: str,
        key: str,
        value: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """Send to memory module."""
        if CoreComponent.MEMORY not in self._connections:
            return {"sent": False, "reason": "not_connected"}
        
        message = {
            "type": "memory_operation",
            "operation": operation,
            "key": key,
            "value": value,
            "from_node": self._node_id,
        }
        
        self._pending_messages.append(message)
        self._stats["messages_sent"] += 1
        
        return {"sent": True}
    
    def send_to_reasoning(
        self,
        problem: str,
        approach: str = "chain_of_thought",
    ) -> Dict[str, Any]:
        """Send to reasoning module."""
        if CoreComponent.REASONING not in self._connections:
            return {"sent": False, "reason": "not_connected"}
        
        message = {
            "type": "reasoning_request",
            "problem": problem,
            "approach": approach,
            "from_node": self._node_id,
        }
        
        self._pending_messages.append(message)
        self._stats["messages_sent"] += 1
        
        return {"sent": True}
    
    def send_to_planning(
        self,
        goal: str,
        constraints: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Send to planning module."""
        if CoreComponent.PLANNING not in self._connections:
            return {"sent": False, "reason": "not_connected"}
        
        message = {
            "type": "planning_request",
            "goal": goal,
            "constraints": constraints or [],
            "from_node": self._node_id,
        }
        
        self._pending_messages.append(message)
        self._stats["messages_sent"] += 1
        
        return {"sent": True}
    
    def receive_response(
        self,
        response: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Receive response from core."""
        self._stats["messages_received"] += 1
        
        return {
            "received": True,
            "response_type": response.get("type"),
        }
    
    def get_connection(
        self,
        component: CoreComponent,
    ) -> Optional[CoreConnection]:
        """Get connection to component."""
        return self._connections.get(component)
    
    def get_pending_messages(self) -> List[Dict[str, Any]]:
        """Get and clear pending messages."""
        messages = self._pending_messages.copy()
        self._pending_messages.clear()
        return messages
    
    def is_connected(
        self,
        component: CoreComponent,
    ) -> bool:
        """Check if connected to component."""
        conn = self._connections.get(component)
        return conn is not None and conn.state == BridgeState.CONNECTED
    
    def get_stats(self) -> Dict[str, Any]:
        """Get bridge statistics."""
        return {
            "node_id": self._node_id,
            "connected_components": [
                c.value for c in self._connections.keys()
            ],
            **self._stats,
        }
