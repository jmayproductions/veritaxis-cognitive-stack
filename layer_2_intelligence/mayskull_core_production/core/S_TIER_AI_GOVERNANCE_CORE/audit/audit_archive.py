# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Audit Archive
# ═══════════════════════════════════════════════════════════════════════════════

"""
Audit archive management.

Long-term storage and retention of audit data.
"""

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional


class RetentionPeriod(Enum):
    """Retention periods."""
    DAYS_30 = 30
    DAYS_90 = 90
    DAYS_180 = 180
    YEAR_1 = 365
    YEARS_3 = 1095
    YEARS_5 = 1825
    YEARS_7 = 2555
    PERMANENT = -1


class ArchiveStatus(Enum):
    """Archive status."""
    ACTIVE = "active"
    ARCHIVED = "archived"
    EXPIRED = "expired"
    DELETED = "deleted"


@dataclass
class ArchivePolicy:
    """Archive policy definition."""
    id: str
    name: str
    category: str
    retention: RetentionPeriod
    encryption_required: bool = True
    immutable: bool = True
    legal_hold_eligible: bool = False


@dataclass
class ArchiveBundle:
    """Bundle of archived entries."""
    id: str
    created: datetime
    entries_start: datetime
    entries_end: datetime
    entry_count: int
    policy_id: str
    status: ArchiveStatus
    checksum: str
    expires: Optional[datetime] = None
    legal_hold: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


class AuditArchive:
    """
    Audit archive manager.
    
    Manages long-term audit data retention.
    """
    
    def __init__(self):
        self._policies: Dict[str, ArchivePolicy] = {}
        self._bundles: Dict[str, ArchiveBundle] = {}
        self._storage: Dict[str, List[Dict[str, Any]]] = {}
        self._bundle_counter = 0
        
        # Initialize default policies
        self._init_default_policies()
        
        # Statistics
        self._stats = {
            "total_bundles": 0,
            "total_entries": 0,
            "expired": 0,
            "on_legal_hold": 0,
        }
    
    def _init_default_policies(self) -> None:
        """Initialize default archive policies."""
        defaults = [
            ArchivePolicy(
                id="standard",
                name="Standard Retention",
                category="general",
                retention=RetentionPeriod.YEAR_1,
            ),
            ArchivePolicy(
                id="compliance",
                name="Compliance Retention",
                category="compliance",
                retention=RetentionPeriod.YEARS_5,
                legal_hold_eligible=True,
            ),
            ArchivePolicy(
                id="security",
                name="Security Audit Retention",
                category="security",
                retention=RetentionPeriod.YEARS_3,
            ),
            ArchivePolicy(
                id="legal",
                name="Legal Retention",
                category="legal",
                retention=RetentionPeriod.YEARS_7,
                legal_hold_eligible=True,
            ),
            ArchivePolicy(
                id="permanent",
                name="Permanent Archive",
                category="permanent",
                retention=RetentionPeriod.PERMANENT,
                immutable=True,
            ),
        ]
        
        for policy in defaults:
            self._policies[policy.id] = policy
    
    def archive(
        self,
        entries: List[Dict[str, Any]],
        policy_id: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Optional[ArchiveBundle]:
        """Archive entries with specified policy."""
        if policy_id not in self._policies:
            return None
        
        if not entries:
            return None
        
        policy = self._policies[policy_id]
        self._bundle_counter += 1
        now = datetime.now()
        
        # Calculate checksum
        checksum = self._compute_checksum(entries)
        
        # Calculate expiry
        if policy.retention == RetentionPeriod.PERMANENT:
            expires = None
        else:
            expires = now + timedelta(days=policy.retention.value)
        
        # Parse timestamps
        timestamps = []
        for entry in entries:
            ts = entry.get("timestamp")
            if isinstance(ts, str):
                timestamps.append(datetime.fromisoformat(ts))
            elif isinstance(ts, datetime):
                timestamps.append(ts)
        
        bundle = ArchiveBundle(
            id=f"ARB-{self._bundle_counter:08d}",
            created=now,
            entries_start=min(timestamps) if timestamps else now,
            entries_end=max(timestamps) if timestamps else now,
            entry_count=len(entries),
            policy_id=policy_id,
            status=ArchiveStatus.ARCHIVED,
            checksum=checksum,
            expires=expires,
            metadata=metadata or {},
        )
        
        self._bundles[bundle.id] = bundle
        self._storage[bundle.id] = entries
        
        self._stats["total_bundles"] += 1
        self._stats["total_entries"] += len(entries)
        
        return bundle
    
    def _compute_checksum(self, entries: List[Dict[str, Any]]) -> str:
        """Compute checksum for entries."""
        serialized = json.dumps(entries, sort_keys=True, default=str)
        return hashlib.sha256(serialized.encode()).hexdigest()
    
    def retrieve(
        self,
        bundle_id: str,
        verify: bool = True,
    ) -> Optional[Dict[str, Any]]:
        """Retrieve archived bundle."""
        if bundle_id not in self._bundles:
            return None
        
        bundle = self._bundles[bundle_id]
        entries = self._storage.get(bundle_id, [])
        
        result = {
            "bundle": bundle,
            "entries": entries,
            "verified": True,
        }
        
        if verify:
            checksum = self._compute_checksum(entries)
            result["verified"] = checksum == bundle.checksum
        
        return result
    
    def verify_bundle(self, bundle_id: str) -> Dict[str, Any]:
        """Verify bundle integrity."""
        if bundle_id not in self._bundles:
            return {"valid": False, "error": "Bundle not found"}
        
        bundle = self._bundles[bundle_id]
        entries = self._storage.get(bundle_id, [])
        
        checksum = self._compute_checksum(entries)
        
        return {
            "valid": checksum == bundle.checksum,
            "bundle_id": bundle_id,
            "stored_checksum": bundle.checksum,
            "computed_checksum": checksum,
            "entry_count": len(entries),
            "expected_count": bundle.entry_count,
        }
    
    def apply_legal_hold(
        self,
        bundle_id: str,
        reason: str,
    ) -> bool:
        """Apply legal hold to bundle."""
        if bundle_id not in self._bundles:
            return False
        
        bundle = self._bundles[bundle_id]
        policy = self._policies.get(bundle.policy_id)
        
        if not policy or not policy.legal_hold_eligible:
            return False
        
        bundle.legal_hold = True
        bundle.metadata["legal_hold_reason"] = reason
        bundle.metadata["legal_hold_date"] = datetime.now().isoformat()
        
        self._stats["on_legal_hold"] += 1
        
        return True
    
    def release_legal_hold(
        self,
        bundle_id: str,
        reason: str,
    ) -> bool:
        """Release legal hold on bundle."""
        if bundle_id not in self._bundles:
            return False
        
        bundle = self._bundles[bundle_id]
        
        if not bundle.legal_hold:
            return False
        
        bundle.legal_hold = False
        bundle.metadata["legal_hold_released"] = reason
        bundle.metadata["legal_hold_release_date"] = datetime.now().isoformat()
        
        self._stats["on_legal_hold"] -= 1
        
        return True
    
    def check_expired(self) -> List[ArchiveBundle]:
        """Check for expired bundles."""
        expired = []
        now = datetime.now()
        
        for bundle in self._bundles.values():
            if bundle.status == ArchiveStatus.ARCHIVED:
                if bundle.expires and bundle.expires < now:
                    if not bundle.legal_hold:
                        bundle.status = ArchiveStatus.EXPIRED
                        expired.append(bundle)
                        self._stats["expired"] += 1
        
        return expired
    
    def delete_expired(self) -> List[str]:
        """Delete expired bundles."""
        self.check_expired()
        
        deleted = []
        
        for bundle_id, bundle in list(self._bundles.items()):
            if bundle.status == ArchiveStatus.EXPIRED:
                if not bundle.legal_hold:
                    del self._storage[bundle_id]
                    bundle.status = ArchiveStatus.DELETED
                    deleted.append(bundle_id)
                    self._stats["total_entries"] -= bundle.entry_count
        
        return deleted
    
    def add_policy(self, policy: ArchivePolicy) -> None:
        """Add archive policy."""
        self._policies[policy.id] = policy
    
    def get_policy(self, policy_id: str) -> Optional[ArchivePolicy]:
        """Get archive policy."""
        return self._policies.get(policy_id)
    
    def get_bundle(self, bundle_id: str) -> Optional[ArchiveBundle]:
        """Get bundle metadata."""
        return self._bundles.get(bundle_id)
    
    def list_bundles(
        self,
        policy_id: Optional[str] = None,
        status: Optional[ArchiveStatus] = None,
        limit: int = 100,
    ) -> List[ArchiveBundle]:
        """List archive bundles."""
        bundles = list(self._bundles.values())
        
        if policy_id:
            bundles = [b for b in bundles if b.policy_id == policy_id]
        
        if status:
            bundles = [b for b in bundles if b.status == status]
        
        return bundles[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get archive statistics."""
        return {
            **self._stats,
            "policies": len(self._policies),
            "by_status": {
                s.value: len([b for b in self._bundles.values() if b.status == s])
                for s in ArchiveStatus
            },
        }
