# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Federation Protocol
# ═══════════════════════════════════════════════════════════════════════════════

"""
Federation protocol.

Protocol for federated intelligence networks.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class MessageType(Enum):
    """Federation message types."""
    JOIN_REQUEST = "join_request"
    JOIN_ACCEPT = "join_accept"
    JOIN_REJECT = "join_reject"
    LEAVE_NOTIFY = "leave_notify"
    HEARTBEAT = "heartbeat"
    SYNC_REQUEST = "sync_request"
    SYNC_RESPONSE = "sync_response"
    POLICY_UPDATE = "policy_update"


class ProtocolState(Enum):
    """Protocol states."""
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    SYNCING = "syncing"
    ACTIVE = "active"


@dataclass
class ProtocolMessage:
    """Federation protocol message."""
    id: str
    type: MessageType
    source: str
    target: str
    payload: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)


class FederationProtocol:
    """
    Federation protocol.
    
    Handles federation communication.
    """
    
    def __init__(self, node_id: str, federation_id: str):
        self._node_id = node_id
        self._federation_id = federation_id
        self._state = ProtocolState.DISCONNECTED
        
        # Message queues
        self._outgoing: List[ProtocolMessage] = []
        self._incoming: List[ProtocolMessage] = []
        
        # Protocol version
        self._version = "1.0"
        
        # Statistics
        self._stats = {
            "messages_sent": 0,
            "messages_received": 0,
        }
    
    def create_message(
        self,
        msg_type: MessageType,
        target: str,
        payload: Dict[str, Any],
    ) -> ProtocolMessage:
        """Create protocol message."""
        message = ProtocolMessage(
            id=f"msg-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            type=msg_type,
            source=self._node_id,
            target=target,
            payload=payload,
        )
        
        self._outgoing.append(message)
        self._stats["messages_sent"] += 1
        
        return message
    
    def request_join(
        self,
        target_federation: str,
        capabilities: Dict[str, Any],
    ) -> ProtocolMessage:
        """Request to join federation."""
        self._state = ProtocolState.CONNECTING
        
        return self.create_message(
            MessageType.JOIN_REQUEST,
            target_federation,
            {
                "node_id": self._node_id,
                "capabilities": capabilities,
                "protocol_version": self._version,
            },
        )
    
    def accept_join(
        self,
        requester: str,
        terms: Dict[str, Any],
    ) -> ProtocolMessage:
        """Accept join request."""
        return self.create_message(
            MessageType.JOIN_ACCEPT,
            requester,
            {
                "federation_id": self._federation_id,
                "terms": terms,
                "timestamp": datetime.now().isoformat(),
            },
        )
    
    def reject_join(
        self,
        requester: str,
        reason: str,
    ) -> ProtocolMessage:
        """Reject join request."""
        return self.create_message(
            MessageType.JOIN_REJECT,
            requester,
            {"reason": reason},
        )
    
    def send_heartbeat(
        self,
        target: str,
    ) -> ProtocolMessage:
        """Send heartbeat."""
        return self.create_message(
            MessageType.HEARTBEAT,
            target,
            {
                "node_id": self._node_id,
                "state": self._state.value,
            },
        )
    
    def request_sync(
        self,
        target: str,
        since_version: int = 0,
    ) -> ProtocolMessage:
        """Request sync from peer."""
        self._state = ProtocolState.SYNCING
        
        return self.create_message(
            MessageType.SYNC_REQUEST,
            target,
            {"since_version": since_version},
        )
    
    def receive_message(
        self,
        message_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Receive and process message."""
        msg_type = MessageType(message_data.get("type"))
        
        message = ProtocolMessage(
            id=message_data.get("id", ""),
            type=msg_type,
            source=message_data.get("source", ""),
            target=message_data.get("target", ""),
            payload=message_data.get("payload", {}),
        )
        
        self._incoming.append(message)
        self._stats["messages_received"] += 1
        
        # Handle message
        return self._handle_message(message)
    
    def _handle_message(
        self,
        message: ProtocolMessage,
    ) -> Dict[str, Any]:
        """Handle received message."""
        if message.type == MessageType.JOIN_ACCEPT:
            self._state = ProtocolState.CONNECTED
            return {"handled": True, "state": "connected"}
        
        elif message.type == MessageType.JOIN_REJECT:
            self._state = ProtocolState.DISCONNECTED
            return {"handled": True, "state": "rejected"}
        
        elif message.type == MessageType.HEARTBEAT:
            return {"handled": True, "type": "heartbeat"}
        
        elif message.type == MessageType.SYNC_RESPONSE:
            self._state = ProtocolState.ACTIVE
            return {"handled": True, "state": "synced"}
        
        return {"handled": True}
    
    def get_outgoing(self) -> List[ProtocolMessage]:
        """Get and clear outgoing messages."""
        messages = self._outgoing.copy()
        self._outgoing.clear()
        return messages
    
    def set_state(
        self,
        state: ProtocolState,
    ) -> None:
        """Set protocol state."""
        self._state = state
    
    def get_state(self) -> ProtocolState:
        """Get protocol state."""
        return self._state
    
    def get_stats(self) -> Dict[str, Any]:
        """Get protocol statistics."""
        return {
            "node_id": self._node_id,
            "federation_id": self._federation_id,
            "state": self._state.value,
            "version": self._version,
            **self._stats,
        }
