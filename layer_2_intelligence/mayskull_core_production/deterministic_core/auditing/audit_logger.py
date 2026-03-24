# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Audit Logger
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
from enum import Enum
import uuid
import json


class AuditAction(str, Enum):
    """Types of auditable actions."""
    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"
    EXECUTE = "execute"
    ROLLBACK = "rollback"
    REPLAY = "replay"
    SNAPSHOT = "snapshot"


class AuditLevel(str, Enum):
    """Audit levels."""
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class AuditEntry:
    """A single audit log entry."""
    entry_id: str
    timestamp: datetime
    action: AuditAction
    level: AuditLevel
    component: str
    actor: str
    resource: str
    details: Dict[str, Any] = field(default_factory=dict)
    success: bool = True
    hash: Optional[str] = None


class AuditLogger:
    """
    Logs auditable events for deterministic execution.
    
    Provides:
    - Structured logging
    - Entry chaining
    - Export/import
    """
    
    def __init__(self, component: str = "system"):
        self._component = component
        self._entries: List[AuditEntry] = []
        self._handlers: List[Callable[[AuditEntry], None]] = []
        self._min_level = AuditLevel.INFO
        self._enabled = True
    
    def log(
        self,
        action: AuditAction,
        resource: str,
        actor: str = "system",
        level: AuditLevel = AuditLevel.INFO,
        details: Optional[Dict[str, Any]] = None,
        success: bool = True,
    ) -> AuditEntry:
        """Log an audit entry."""
        if not self._enabled:
            return None
        
        if self._get_level_value(level) < self._get_level_value(self._min_level):
            return None
        
        # Compute hash including previous entry for chaining
        previous_hash = self._entries[-1].hash if self._entries else None
        entry_hash = self._compute_hash(action, resource, actor, details, previous_hash)
        
        entry = AuditEntry(
            entry_id=str(uuid.uuid4()),
            timestamp=datetime.now(),
            action=action,
            level=level,
            component=self._component,
            actor=actor,
            resource=resource,
            details=details or {},
            success=success,
            hash=entry_hash,
        )
        
        self._entries.append(entry)
        
        # Call handlers
        for handler in self._handlers:
            try:
                handler(entry)
            except Exception:
                pass
        
        return entry
    
    def _compute_hash(
        self,
        action: AuditAction,
        resource: str,
        actor: str,
        details: Optional[Dict[str, Any]],
        previous_hash: Optional[str],
    ) -> str:
        """Compute entry hash."""
        import hashlib
        data = {
            "action": action.value,
            "resource": resource,
            "actor": actor,
            "details": details,
            "previous": previous_hash,
        }
        return hashlib.sha256(
            json.dumps(data, sort_keys=True, default=str).encode()
        ).hexdigest()[:32]
    
    def _get_level_value(self, level: AuditLevel) -> int:
        """Get numeric value for level."""
        values = {
            AuditLevel.DEBUG: 0,
            AuditLevel.INFO: 1,
            AuditLevel.WARNING: 2,
            AuditLevel.ERROR: 3,
            AuditLevel.CRITICAL: 4,
        }
        return values.get(level, 1)
    
    def create(self, resource: str, **kwargs) -> AuditEntry:
        """Log a create action."""
        return self.log(AuditAction.CREATE, resource, **kwargs)
    
    def read(self, resource: str, **kwargs) -> AuditEntry:
        """Log a read action."""
        return self.log(AuditAction.READ, resource, **kwargs)
    
    def update(self, resource: str, **kwargs) -> AuditEntry:
        """Log an update action."""
        return self.log(AuditAction.UPDATE, resource, **kwargs)
    
    def delete(self, resource: str, **kwargs) -> AuditEntry:
        """Log a delete action."""
        return self.log(AuditAction.DELETE, resource, **kwargs)
    
    def execute(self, resource: str, **kwargs) -> AuditEntry:
        """Log an execute action."""
        return self.log(AuditAction.EXECUTE, resource, **kwargs)
    
    def add_handler(self, handler: Callable[[AuditEntry], None]) -> None:
        """Add an entry handler."""
        self._handlers.append(handler)
    
    def set_level(self, level: AuditLevel) -> None:
        """Set minimum audit level."""
        self._min_level = level
    
    def enable(self) -> None:
        """Enable logging."""
        self._enabled = True
    
    def disable(self) -> None:
        """Disable logging."""
        self._enabled = False
    
    def get_entries(
        self,
        action: Optional[AuditAction] = None,
        actor: Optional[str] = None,
        resource: Optional[str] = None,
        limit: int = 100,
    ) -> List[AuditEntry]:
        """Get audit entries."""
        entries = self._entries
        
        if action:
            entries = [e for e in entries if e.action == action]
        if actor:
            entries = [e for e in entries if e.actor == actor]
        if resource:
            entries = [e for e in entries if resource in e.resource]
        
        return entries[-limit:]
    
    def verify_chain(self) -> bool:
        """Verify the hash chain integrity."""
        if not self._entries:
            return True
        
        for i, entry in enumerate(self._entries):
            previous_hash = self._entries[i - 1].hash if i > 0 else None
            expected_hash = self._compute_hash(
                entry.action,
                entry.resource,
                entry.actor,
                entry.details,
                previous_hash,
            )
            if entry.hash != expected_hash:
                return False
        
        return True
    
    def export(self) -> List[Dict[str, Any]]:
        """Export entries as dictionaries."""
        return [
            {
                "entry_id": e.entry_id,
                "timestamp": e.timestamp.isoformat(),
                "action": e.action.value,
                "level": e.level.value,
                "component": e.component,
                "actor": e.actor,
                "resource": e.resource,
                "details": e.details,
                "success": e.success,
                "hash": e.hash,
            }
            for e in self._entries
        ]
    
    def clear(self) -> int:
        """Clear all entries."""
        count = len(self._entries)
        self._entries.clear()
        return count
    
    def get_stats(self) -> Dict[str, Any]:
        """Get logger statistics."""
        action_counts = {}
        for e in self._entries:
            a = e.action.value
            action_counts[a] = action_counts.get(a, 0) + 1
        
        return {
            "total_entries": len(self._entries),
            "action_counts": action_counts,
            "handlers": len(self._handlers),
            "enabled": self._enabled,
            "min_level": self._min_level.value,
        }
