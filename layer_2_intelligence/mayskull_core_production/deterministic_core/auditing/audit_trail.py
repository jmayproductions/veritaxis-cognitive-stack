# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Audit Trail
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid
import hashlib
import json


@dataclass
class TrailEntry:
    """An entry in an audit trail."""
    entry_id: str
    trail_id: str
    sequence: int
    timestamp: datetime
    event_type: str
    before_state: Optional[Dict[str, Any]] = None
    after_state: Optional[Dict[str, Any]] = None
    delta: Optional[Dict[str, Any]] = None
    actor: str = "system"
    hash: Optional[str] = None


@dataclass
class Trail:
    """A complete audit trail."""
    trail_id: str
    resource_type: str
    resource_id: str
    created_at: datetime
    entries: List[TrailEntry] = field(default_factory=list)
    final_hash: Optional[str] = None


class AuditTrail:
    """
    Maintains audit trails for resources.
    
    Tracks:
    - State changes
    - State history
    - Change deltas
    """
    
    def __init__(self):
        self._trails: Dict[str, Trail] = {}
    
    def create_trail(
        self,
        resource_type: str,
        resource_id: str,
    ) -> Trail:
        """Create a new audit trail."""
        trail = Trail(
            trail_id=str(uuid.uuid4()),
            resource_type=resource_type,
            resource_id=resource_id,
            created_at=datetime.now(),
        )
        
        self._trails[trail.trail_id] = trail
        return trail
    
    def get_or_create_trail(
        self,
        resource_type: str,
        resource_id: str,
    ) -> Trail:
        """Get existing trail or create new one."""
        # Look for existing trail
        for trail in self._trails.values():
            if (trail.resource_type == resource_type and 
                trail.resource_id == resource_id):
                return trail
        
        return self.create_trail(resource_type, resource_id)
    
    def add_entry(
        self,
        trail_id: str,
        event_type: str,
        before_state: Optional[Dict[str, Any]] = None,
        after_state: Optional[Dict[str, Any]] = None,
        actor: str = "system",
    ) -> Optional[TrailEntry]:
        """Add an entry to a trail."""
        if trail_id not in self._trails:
            return None
        
        trail = self._trails[trail_id]
        sequence = len(trail.entries)
        
        # Compute delta
        delta = None
        if before_state and after_state:
            delta = self._compute_delta(before_state, after_state)
        
        # Compute hash
        previous_hash = trail.entries[-1].hash if trail.entries else None
        entry_hash = self._compute_hash(
            event_type, before_state, after_state, actor, previous_hash
        )
        
        entry = TrailEntry(
            entry_id=str(uuid.uuid4()),
            trail_id=trail_id,
            sequence=sequence,
            timestamp=datetime.now(),
            event_type=event_type,
            before_state=before_state,
            after_state=after_state,
            delta=delta,
            actor=actor,
            hash=entry_hash,
        )
        
        trail.entries.append(entry)
        trail.final_hash = entry_hash
        
        return entry
    
    def _compute_delta(
        self,
        before: Dict[str, Any],
        after: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Compute delta between states."""
        delta = {
            "added": {},
            "removed": {},
            "changed": {},
        }
        
        before_keys = set(before.keys())
        after_keys = set(after.keys())
        
        for key in after_keys - before_keys:
            delta["added"][key] = after[key]
        
        for key in before_keys - after_keys:
            delta["removed"][key] = before[key]
        
        for key in before_keys & after_keys:
            if before[key] != after[key]:
                delta["changed"][key] = {
                    "before": before[key],
                    "after": after[key],
                }
        
        return delta
    
    def _compute_hash(
        self,
        event_type: str,
        before_state: Optional[Dict[str, Any]],
        after_state: Optional[Dict[str, Any]],
        actor: str,
        previous_hash: Optional[str],
    ) -> str:
        """Compute entry hash."""
        data = {
            "event_type": event_type,
            "before": before_state,
            "after": after_state,
            "actor": actor,
            "previous": previous_hash,
        }
        return hashlib.sha256(
            json.dumps(data, sort_keys=True, default=str).encode()
        ).hexdigest()[:32]
    
    def get_trail(self, trail_id: str) -> Optional[Trail]:
        """Get a trail by ID."""
        return self._trails.get(trail_id)
    
    def get_trail_for_resource(
        self,
        resource_type: str,
        resource_id: str,
    ) -> Optional[Trail]:
        """Get trail for a specific resource."""
        for trail in self._trails.values():
            if (trail.resource_type == resource_type and 
                trail.resource_id == resource_id):
                return trail
        return None
    
    def get_state_at(
        self,
        trail_id: str,
        sequence: int,
    ) -> Optional[Dict[str, Any]]:
        """Get state at a specific sequence number."""
        trail = self._trails.get(trail_id)
        if not trail or sequence >= len(trail.entries):
            return None
        
        return trail.entries[sequence].after_state
    
    def replay_trail(
        self,
        trail_id: str,
        from_sequence: int = 0,
        to_sequence: Optional[int] = None,
    ) -> List[TrailEntry]:
        """Replay a trail from a specific point."""
        trail = self._trails.get(trail_id)
        if not trail:
            return []
        
        end = to_sequence if to_sequence is not None else len(trail.entries)
        return trail.entries[from_sequence:end]
    
    def verify_trail(self, trail_id: str) -> bool:
        """Verify trail integrity."""
        trail = self._trails.get(trail_id)
        if not trail:
            return False
        
        previous_hash = None
        for entry in trail.entries:
            expected = self._compute_hash(
                entry.event_type,
                entry.before_state,
                entry.after_state,
                entry.actor,
                previous_hash,
            )
            if entry.hash != expected:
                return False
            previous_hash = entry.hash
        
        return True
    
    def get_stats(self) -> Dict[str, Any]:
        """Get trail statistics."""
        total_entries = sum(len(t.entries) for t in self._trails.values())
        return {
            "total_trails": len(self._trails),
            "total_entries": total_entries,
        }
