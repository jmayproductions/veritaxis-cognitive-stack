# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Audit Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Audit and logging engine.

Provides immutable audit trails for all governance decisions.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
import hashlib
import json


class AuditLevel(Enum):
    """Audit event severity levels."""
    DEBUG = "debug"
    INFO = "info"
    NOTICE = "notice"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"
    ALERT = "alert"


class AuditCategory(Enum):
    """Audit event categories."""
    GOVERNANCE = "governance"
    LEGAL = "legal"
    COMPLIANCE = "compliance"
    POLICY = "policy"
    ETHICS = "ethics"
    OVERSIGHT = "oversight"
    ACCESS = "access"
    DATA = "data"
    SYSTEM = "system"


@dataclass
class AuditEvent:
    """Audit event record."""
    id: str
    timestamp: datetime
    level: AuditLevel
    category: AuditCategory
    action: str
    actor: str
    target: str
    decision: str
    details: Dict[str, Any]
    context: Dict[str, Any]
    hash: str = ""
    previous_hash: str = ""
    
    def __post_init__(self):
        if not self.hash:
            self.hash = self._calculate_hash()
    
    def _calculate_hash(self) -> str:
        """Calculate event hash for integrity."""
        content = json.dumps({
            "id": self.id,
            "timestamp": self.timestamp.isoformat(),
            "level": self.level.value,
            "category": self.category.value,
            "action": self.action,
            "actor": self.actor,
            "target": self.target,
            "decision": self.decision,
            "previous_hash": self.previous_hash,
        }, sort_keys=True)
        return hashlib.sha256(content.encode()).hexdigest()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "timestamp": self.timestamp.isoformat(),
            "level": self.level.value,
            "category": self.category.value,
            "action": self.action,
            "actor": self.actor,
            "target": self.target,
            "decision": self.decision,
            "details": self.details,
            "context": self.context,
            "hash": self.hash,
            "previous_hash": self.previous_hash,
        }


class AuditEngine:
    """
    Audit and logging engine.
    
    Maintains immutable, hash-chained audit trails for governance decisions.
    """
    
    def __init__(self, retention_days: int = 365):
        self._events: List[AuditEvent] = []
        self._retention_days = retention_days
        self._event_counter = 0
        self._last_hash = "genesis"
        
        # Indexes for efficient querying
        self._by_category: Dict[str, List[int]] = {}
        self._by_actor: Dict[str, List[int]] = {}
        self._by_level: Dict[str, List[int]] = {}
        
        # Statistics
        self._stats = {
            "total_events": 0,
            "by_level": {},
            "by_category": {},
        }
    
    def log(
        self,
        level: AuditLevel,
        category: AuditCategory,
        action: str,
        actor: str,
        target: str,
        decision: str,
        details: Optional[Dict[str, Any]] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> AuditEvent:
        """
        Log an audit event.
        
        Creates an immutable, hash-chained audit record.
        """
        self._event_counter += 1
        event_id = f"AUDIT-{self._event_counter:08d}"
        
        event = AuditEvent(
            id=event_id,
            timestamp=datetime.now(),
            level=level,
            category=category,
            action=action,
            actor=actor,
            target=target,
            decision=decision,
            details=details or {},
            context=context or {},
            previous_hash=self._last_hash,
        )
        
        # Update chain
        self._last_hash = event.hash
        
        # Store event
        event_idx = len(self._events)
        self._events.append(event)
        
        # Update indexes
        self._index_event(event, event_idx)
        
        # Update statistics
        self._update_stats(event)
        
        return event
    
    def _index_event(self, event: AuditEvent, idx: int) -> None:
        """Index an event for efficient querying."""
        # By category
        cat_key = event.category.value
        if cat_key not in self._by_category:
            self._by_category[cat_key] = []
        self._by_category[cat_key].append(idx)
        
        # By actor
        if event.actor not in self._by_actor:
            self._by_actor[event.actor] = []
        self._by_actor[event.actor].append(idx)
        
        # By level
        level_key = event.level.value
        if level_key not in self._by_level:
            self._by_level[level_key] = []
        self._by_level[level_key].append(idx)
    
    def _update_stats(self, event: AuditEvent) -> None:
        """Update audit statistics."""
        self._stats["total_events"] += 1
        
        level_key = event.level.value
        self._stats["by_level"][level_key] = self._stats["by_level"].get(level_key, 0) + 1
        
        cat_key = event.category.value
        self._stats["by_category"][cat_key] = self._stats["by_category"].get(cat_key, 0) + 1
    
    def query(
        self,
        category: Optional[AuditCategory] = None,
        level: Optional[AuditLevel] = None,
        actor: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100,
    ) -> List[AuditEvent]:
        """Query audit events with filters."""
        # Get candidate indexes
        candidates = set(range(len(self._events)))
        
        if category:
            cat_indexes = set(self._by_category.get(category.value, []))
            candidates &= cat_indexes
        
        if level:
            level_indexes = set(self._by_level.get(level.value, []))
            candidates &= level_indexes
        
        if actor:
            actor_indexes = set(self._by_actor.get(actor, []))
            candidates &= actor_indexes
        
        # Filter by time
        results: List[AuditEvent] = []
        for idx in sorted(candidates, reverse=True):
            event = self._events[idx]
            
            if start_time and event.timestamp < start_time:
                continue
            if end_time and event.timestamp > end_time:
                continue
            
            results.append(event)
            
            if len(results) >= limit:
                break
        
        return results
    
    def verify_chain(self) -> Dict[str, Any]:
        """Verify the integrity of the audit chain."""
        if not self._events:
            return {"valid": True, "verified_count": 0}
        
        broken_links: List[str] = []
        invalid_hashes: List[str] = []
        
        expected_prev = "genesis"
        
        for event in self._events:
            # Check previous hash link
            if event.previous_hash != expected_prev:
                broken_links.append(event.id)
            
            # Verify hash integrity
            recalculated = event._calculate_hash()
            if recalculated != event.hash:
                invalid_hashes.append(event.id)
            
            expected_prev = event.hash
        
        is_valid = len(broken_links) == 0 and len(invalid_hashes) == 0
        
        return {
            "valid": is_valid,
            "verified_count": len(self._events),
            "broken_links": broken_links,
            "invalid_hashes": invalid_hashes,
        }
    
    def get_trail(self, action: str, limit: int = 50) -> List[AuditEvent]:
        """Get audit trail for a specific action."""
        results = []
        
        for event in reversed(self._events):
            if action.lower() in event.action.lower():
                results.append(event)
                if len(results) >= limit:
                    break
        
        return results
    
    def export(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> List[Dict[str, Any]]:
        """Export audit events as dictionaries."""
        events = self.query(start_time=start_time, end_time=end_time, limit=10000)
        return [e.to_dict() for e in events]
    
    def get_recent(self, count: int = 100) -> List[AuditEvent]:
        """Get recent audit events."""
        return list(reversed(self._events[-count:]))
    
    def get_stats(self) -> Dict[str, Any]:
        """Get audit engine statistics."""
        return {
            **self._stats,
            "chain_length": len(self._events),
            "unique_actors": len(self._by_actor),
            "categories_used": len(self._by_category),
            "retention_days": self._retention_days,
        }
