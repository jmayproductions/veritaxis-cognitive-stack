# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Session State
# ═══════════════════════════════════════════════════════════════════════════════
# Manages session-scoped state with persistence.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class SessionConfig:
    """Configuration for session state."""
    session_ttl: timedelta = field(default_factory=lambda: timedelta(hours=24))
    max_history_size: int = 1000
    auto_persist: bool = True
    persist_interval: timedelta = field(default_factory=lambda: timedelta(minutes=5))
    compress: bool = True


@dataclass
class SessionState:
    """
    Represents a complete session state.
    
    Contains:
    - Session metadata
    - Memory state
    - Conversation history
    - Agent states
    - Custom data
    """
    session_id: str
    created_at: datetime
    updated_at: datetime
    
    # Core state
    memory_state: Dict[str, Any] = field(default_factory=dict)
    conversation_history: List[Dict[str, Any]] = field(default_factory=list)
    agent_states: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    
    # Custom data
    custom_data: Dict[str, Any] = field(default_factory=dict)
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    version: int = 1
    is_active: bool = True
    
    @classmethod
    def create(
        cls,
        session_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> 'SessionState':
        """Create a new session state."""
        now = datetime.utcnow()
        return cls(
            session_id=session_id or f"sess-{uuid.uuid4().hex[:16]}",
            created_at=now,
            updated_at=now,
            metadata=metadata or {},
        )
    
    def update(self) -> None:
        """Update the timestamp."""
        self.updated_at = datetime.utcnow()
        self.version += 1
    
    def add_message(
        self,
        role: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Add a message to conversation history."""
        self.conversation_history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
            "metadata": metadata or {},
        })
        self.update()
    
    def set_memory(self, key: str, value: Any) -> None:
        """Set a memory value."""
        self.memory_state[key] = value
        self.update()
    
    def get_memory(self, key: str, default: Any = None) -> Any:
        """Get a memory value."""
        return self.memory_state.get(key, default)
    
    def set_agent_state(self, agent_id: str, state: Dict[str, Any]) -> None:
        """Set an agent's state."""
        self.agent_states[agent_id] = state
        self.update()
    
    def get_agent_state(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Get an agent's state."""
        return self.agent_states.get(agent_id)
    
    def set_custom(self, key: str, value: Any) -> None:
        """Set custom data."""
        self.custom_data[key] = value
        self.update()
    
    def get_custom(self, key: str, default: Any = None) -> Any:
        """Get custom data."""
        return self.custom_data.get(key, default)
    
    def clear_history(self, keep_last: int = 0) -> None:
        """Clear conversation history."""
        if keep_last > 0:
            self.conversation_history = self.conversation_history[-keep_last:]
        else:
            self.conversation_history = []
        self.update()
    
    def is_expired(self, ttl: timedelta) -> bool:
        """Check if session has expired."""
        return datetime.utcnow() - self.updated_at > ttl
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "session_id": self.session_id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "memory_state": self.memory_state,
            "conversation_history": self.conversation_history,
            "agent_states": self.agent_states,
            "custom_data": self.custom_data,
            "metadata": self.metadata,
            "version": self.version,
            "is_active": self.is_active,
        }
    
    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> 'SessionState':
        """Create from dictionary."""
        return cls(
            session_id=d["session_id"],
            created_at=datetime.fromisoformat(d["created_at"]),
            updated_at=datetime.fromisoformat(d["updated_at"]),
            memory_state=d.get("memory_state", {}),
            conversation_history=d.get("conversation_history", []),
            agent_states=d.get("agent_states", {}),
            custom_data=d.get("custom_data", {}),
            metadata=d.get("metadata", {}),
            version=d.get("version", 1),
            is_active=d.get("is_active", True),
        )
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), default=str)
    
    @classmethod
    def from_json(cls, json_str: str) -> 'SessionState':
        """Create from JSON string."""
        return cls.from_dict(json.loads(json_str))
    
    def merge_from(self, other: 'SessionState') -> None:
        """Merge state from another session."""
        # Merge memory (other takes precedence)
        self.memory_state.update(other.memory_state)
        
        # Append conversation history
        self.conversation_history.extend(other.conversation_history)
        
        # Merge agent states
        self.agent_states.update(other.agent_states)
        
        # Merge custom data
        self.custom_data.update(other.custom_data)
        
        self.update()
    
    def clone(self) -> 'SessionState':
        """Create a deep copy."""
        return SessionState.from_dict(self.to_dict())
