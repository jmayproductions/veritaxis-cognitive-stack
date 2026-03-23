"""
Unified Message Protocol
-----------------------

Defines a canonical message schema across auto-generated agents, crew workflows,
langgraph templates, and reflection systems. Adopting a shared protocol simplifies
logging, auditing, and interop between orchestrators.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional


class MessageType(Enum):
    SYSTEM = "system"
    USER = "user"
    AGENT = "agent"
    TOOL = "tool"
    CRITIQUE = "critique"
    METRIC = "metric"


@dataclass
class ProtocolMessage:
    message_id: str
    sender: str
    type: MessageType
    content: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)
    parent_id: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "message_id": self.message_id,
            "sender": self.sender,
            "type": self.type.value,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata,
            "parent_id": self.parent_id,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ProtocolMessage":
        return cls(
            message_id=data["message_id"],
            sender=data["sender"],
            type=MessageType(data["type"]),
            content=data["content"],
            timestamp=datetime.fromisoformat(data["timestamp"]),
            metadata=data.get("metadata", {}),
            parent_id=data.get("parent_id"),
        )
