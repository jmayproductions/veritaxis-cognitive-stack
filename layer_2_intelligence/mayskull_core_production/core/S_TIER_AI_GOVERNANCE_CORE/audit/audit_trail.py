# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Audit Trail
# ═══════════════════════════════════════════════════════════════════════════════

"""
Audit trail management.

Immutable, verifiable audit trail for all governance actions.
"""

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class AuditCategory(Enum):
    """Categories of audit events."""
    DECISION = "decision"
    POLICY = "policy"
    COMPLIANCE = "compliance"
    ACCESS = "access"
    CHANGE = "change"
    SECURITY = "security"
    ETHICS = "ethics"
    OVERRIDE = "override"
    VETO = "veto"
    ESCALATION = "escalation"


class AuditSeverity(Enum):
    """Severity of audit events."""
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class AuditEntry:
    """Single audit trail entry."""
    id: str
    timestamp: datetime
    category: AuditCategory
    severity: AuditSeverity
    action: str
    actor: str
    target: str
    details: Dict[str, Any]
    outcome: str
    previous_hash: str
    entry_hash: str
    metadata: Dict[str, Any] = field(default_factory=dict)


class AuditTrail:
    """
    Immutable audit trail.
    
    Hash-chained entries for tamper detection.
    """
    
    def __init__(self):
        self._entries: List[AuditEntry] = []
        self._entry_counter = 0
        self._index: Dict[str, List[int]] = {}
        
        # Genesis entry
        self._genesis_hash = self._compute_hash("GENESIS", datetime.now().isoformat(), {})
        
        # Statistics
        self._stats = {
            "total_entries": 0,
            "by_category": {},
            "by_severity": {},
        }
    
    def _compute_hash(
        self,
        action: str,
        timestamp: str,
        details: Dict[str, Any],
        previous: str = "",
    ) -> str:
        """Compute hash for entry."""
        payload = json.dumps({
            "action": action,
            "timestamp": timestamp,
            "details": details,
            "previous": previous,
        }, sort_keys=True)
        
        return hashlib.sha256(payload.encode()).hexdigest()
    
    def record(
        self,
        category: AuditCategory,
        severity: AuditSeverity,
        action: str,
        actor: str,
        target: str,
        details: Dict[str, Any],
        outcome: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> AuditEntry:
        """Record an audit entry."""
        self._entry_counter += 1
        now = datetime.now()
        
        previous_hash = (
            self._entries[-1].entry_hash if self._entries else self._genesis_hash
        )
        
        entry_hash = self._compute_hash(
            action,
            now.isoformat(),
            details,
            previous_hash,
        )
        
        entry = AuditEntry(
            id=f"AUD-{self._entry_counter:08d}",
            timestamp=now,
            category=category,
            severity=severity,
            action=action,
            actor=actor,
            target=target,
            details=details,
            outcome=outcome,
            previous_hash=previous_hash,
            entry_hash=entry_hash,
            metadata=metadata or {},
        )
        
        self._entries.append(entry)
        self._update_index(entry, len(self._entries) - 1)
        self._update_stats(entry)
        
        return entry
    
    def _update_index(self, entry: AuditEntry, position: int) -> None:
        """Update search indices."""
        # Index by category
        cat_key = f"cat:{entry.category.value}"
        if cat_key not in self._index:
            self._index[cat_key] = []
        self._index[cat_key].append(position)
        
        # Index by actor
        actor_key = f"actor:{entry.actor}"
        if actor_key not in self._index:
            self._index[actor_key] = []
        self._index[actor_key].append(position)
        
        # Index by target
        target_key = f"target:{entry.target}"
        if target_key not in self._index:
            self._index[target_key] = []
        self._index[target_key].append(position)
    
    def _update_stats(self, entry: AuditEntry) -> None:
        """Update statistics."""
        self._stats["total_entries"] += 1
        
        cat = entry.category.value
        self._stats["by_category"][cat] = self._stats["by_category"].get(cat, 0) + 1
        
        sev = entry.severity.value
        self._stats["by_severity"][sev] = self._stats["by_severity"].get(sev, 0) + 1
    
    def verify_chain(self) -> Dict[str, Any]:
        """Verify audit trail integrity."""
        if not self._entries:
            return {"valid": True, "entries_verified": 0}
        
        invalid_entries = []
        
        for i, entry in enumerate(self._entries):
            # Compute expected hash
            expected_previous = (
                self._entries[i - 1].entry_hash if i > 0 else self._genesis_hash
            )
            
            if entry.previous_hash != expected_previous:
                invalid_entries.append({
                    "entry_id": entry.id,
                    "position": i,
                    "error": "previous_hash_mismatch",
                })
            
            # Verify entry hash
            computed = self._compute_hash(
                entry.action,
                entry.timestamp.isoformat(),
                entry.details,
                entry.previous_hash,
            )
            
            if entry.entry_hash != computed:
                invalid_entries.append({
                    "entry_id": entry.id,
                    "position": i,
                    "error": "entry_hash_mismatch",
                })
        
        return {
            "valid": len(invalid_entries) == 0,
            "entries_verified": len(self._entries),
            "invalid_entries": invalid_entries,
        }
    
    def query(
        self,
        category: Optional[AuditCategory] = None,
        actor: Optional[str] = None,
        target: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        severity: Optional[AuditSeverity] = None,
        limit: int = 100,
    ) -> List[AuditEntry]:
        """Query audit entries."""
        results = self._entries
        
        if category:
            results = [e for e in results if e.category == category]
        
        if actor:
            results = [e for e in results if e.actor == actor]
        
        if target:
            results = [e for e in results if e.target == target]
        
        if severity:
            results = [e for e in results if e.severity == severity]
        
        if start_time:
            results = [e for e in results if e.timestamp >= start_time]
        
        if end_time:
            results = [e for e in results if e.timestamp <= end_time]
        
        return results[-limit:]
    
    def get_entry(self, entry_id: str) -> Optional[AuditEntry]:
        """Get entry by ID."""
        for entry in self._entries:
            if entry.id == entry_id:
                return entry
        return None
    
    def get_entries_by_hash(self, entry_hash: str) -> Optional[AuditEntry]:
        """Get entry by hash."""
        for entry in self._entries:
            if entry.entry_hash == entry_hash:
                return entry
        return None
    
    def export(self, start: int = 0, count: Optional[int] = None) -> List[Dict[str, Any]]:
        """Export audit entries."""
        entries = self._entries[start:start + count if count else None]
        
        return [
            {
                "id": e.id,
                "timestamp": e.timestamp.isoformat(),
                "category": e.category.value,
                "severity": e.severity.value,
                "action": e.action,
                "actor": e.actor,
                "target": e.target,
                "details": e.details,
                "outcome": e.outcome,
                "previous_hash": e.previous_hash,
                "entry_hash": e.entry_hash,
                "metadata": e.metadata,
            }
            for e in entries
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get audit trail statistics."""
        return {
            **self._stats,
            "chain_length": len(self._entries),
            "integrity": self.verify_chain()["valid"],
        }
