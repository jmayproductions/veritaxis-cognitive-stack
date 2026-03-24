# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Mesh Protocol
# ═══════════════════════════════════════════════════════════════════════════════

"""
Mesh communication protocol.

Defines protocols for mesh communication.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class MessageType(Enum):
    """Protocol message types."""
    HEARTBEAT = "heartbeat"
    DISCOVERY = "discovery"
    ROUTE_REQUEST = "route_request"
    ROUTE_RESPONSE = "route_response"
    DATA = "data"
    CONTROL = "control"
    SYNC = "sync"


class MessagePriority(Enum):
    """Message priorities."""
    LOW = 0
    NORMAL = 1
    HIGH = 2
    URGENT = 3


@dataclass
class ProtocolMessage:
    """Mesh protocol message."""
    id: str
    msg_type: MessageType
    source: str
    destination: str
    payload: Dict[str, Any]
    priority: MessagePriority = MessagePriority.NORMAL
    ttl: int = 10
    hops: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ProtocolFrame:
    """Protocol frame wrapper."""
    message: ProtocolMessage
    checksum: str
    encrypted: bool = False
    compressed: bool = False


class MeshProtocol:
    """
    Mesh protocol handler.
    
    Handles mesh communication protocol.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._message_handlers: Dict[MessageType, List[callable]] = {}
        self._seen_messages: Dict[str, datetime] = {}
        
        # Protocol settings
        self._default_ttl = 10
        self._duplicate_window_seconds = 60
        
        # Statistics
        self._stats = {
            "messages_sent": 0,
            "messages_received": 0,
            "messages_forwarded": 0,
            "duplicates_dropped": 0,
        }
    
    def create_message(
        self,
        msg_type: MessageType,
        destination: str,
        payload: Dict[str, Any],
        priority: MessagePriority = MessagePriority.NORMAL,
    ) -> ProtocolMessage:
        """Create protocol message."""
        return ProtocolMessage(
            id=f"MSG-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
            msg_type=msg_type,
            source=self._node_id,
            destination=destination,
            payload=payload,
            priority=priority,
            ttl=self._default_ttl,
            hops=[self._node_id],
        )
    
    def create_frame(
        self,
        message: ProtocolMessage,
        encrypt: bool = False,
        compress: bool = False,
    ) -> ProtocolFrame:
        """Create protocol frame."""
        import hashlib
        
        # Simple checksum
        data = f"{message.id}:{message.source}:{message.destination}"
        checksum = hashlib.sha256(data.encode()).hexdigest()[:16]
        
        return ProtocolFrame(
            message=message,
            checksum=checksum,
            encrypted=encrypt,
            compressed=compress,
        )
    
    def send(
        self,
        destination: str,
        payload: Dict[str, Any],
        msg_type: MessageType = MessageType.DATA,
    ) -> ProtocolMessage:
        """Send message."""
        message = self.create_message(
            msg_type,
            destination,
            payload,
        )
        
        self._stats["messages_sent"] += 1
        
        return message
    
    def receive(
        self,
        frame: ProtocolFrame,
    ) -> Dict[str, Any]:
        """Receive and process frame."""
        message = frame.message
        
        # Check for duplicate
        if self._is_duplicate(message.id):
            self._stats["duplicates_dropped"] += 1
            return {"received": False, "reason": "duplicate"}
        
        self._seen_messages[message.id] = datetime.now()
        self._stats["messages_received"] += 1
        
        # Check destination
        if message.destination == self._node_id:
            self._process_message(message)
            return {
                "received": True,
                "processed": True,
                "message_id": message.id,
            }
        
        # Forward if not for us
        if message.ttl > 0:
            message.hops.append(self._node_id)
            message.ttl -= 1
            self._stats["messages_forwarded"] += 1
            return {
                "received": True,
                "forwarded": True,
                "message_id": message.id,
            }
        
        return {"received": True, "dropped": True, "reason": "ttl_expired"}
    
    def _is_duplicate(self, message_id: str) -> bool:
        """Check if message is duplicate."""
        if message_id not in self._seen_messages:
            return False
        
        seen_at = self._seen_messages[message_id]
        age = (datetime.now() - seen_at).total_seconds()
        
        return age < self._duplicate_window_seconds
    
    def _process_message(self, message: ProtocolMessage) -> None:
        """Process received message."""
        handlers = self._message_handlers.get(message.msg_type, [])
        
        for handler in handlers:
            try:
                handler(message)
            except Exception:
                pass
    
    def register_handler(
        self,
        msg_type: MessageType,
        handler: callable,
    ) -> None:
        """Register message handler."""
        if msg_type not in self._message_handlers:
            self._message_handlers[msg_type] = []
        self._message_handlers[msg_type].append(handler)
    
    def create_heartbeat(self) -> ProtocolMessage:
        """Create heartbeat message."""
        return self.create_message(
            MessageType.HEARTBEAT,
            "*",  # Broadcast
            {
                "node_id": self._node_id,
                "timestamp": datetime.now().isoformat(),
            },
        )
    
    def create_discovery_request(self) -> ProtocolMessage:
        """Create discovery request."""
        return self.create_message(
            MessageType.DISCOVERY,
            "*",
            {"action": "discover"},
        )
    
    def create_route_request(
        self,
        target: str,
    ) -> ProtocolMessage:
        """Create route request."""
        return self.create_message(
            MessageType.ROUTE_REQUEST,
            "*",
            {"target": target},
        )
    
    def cleanup_seen(self) -> int:
        """Clean up old seen messages."""
        now = datetime.now()
        old = [
            mid for mid, seen_at in self._seen_messages.items()
            if (now - seen_at).total_seconds() > self._duplicate_window_seconds
        ]
        
        for mid in old:
            del self._seen_messages[mid]
        
        return len(old)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get protocol statistics."""
        return {
            "node_id": self._node_id,
            "seen_messages": len(self._seen_messages),
            **self._stats,
        }
