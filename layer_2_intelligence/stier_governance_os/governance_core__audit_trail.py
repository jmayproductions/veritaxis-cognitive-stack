"""
GovernanceCore - Immutable Audit Trail
======================================

Tamper-resistant audit logging with cryptographic integrity.
"""

import asyncio
import hashlib
import json
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from collections import defaultdict

from .schemas import (
    AuditEntry,
    AuditTrail,
    AuditEventType,
    DecisionType,
    RiskLevel,
    ComplianceFramework,
)


class AuditTrailManager:
    """
    Immutable audit trail with cryptographic integrity.
    
    Features:
    - Immutable log entries
    - Chain of custody via checksums
    - Tamper detection
    - Long-term retention
    - Compliance-ready formatting
    """
    
    def __init__(
        self,
        default_retention_days: int = 2555,  # 7 years
        enable_chain_verification: bool = True
    ):
        """
        Initialize audit trail manager.
        
        Args:
            default_retention_days: Default retention period
            enable_chain_verification: Enable chain verification
        """
        self.default_retention_days = default_retention_days
        self.enable_chain_verification = enable_chain_verification
        
        # Storage
        self._entries: Dict[str, AuditEntry] = {}
        self._trails: Dict[str, AuditTrail] = {}
        self._entry_order: List[str] = []  # Chronological order
        
        # Indexes
        self._index_by_event_type: Dict[AuditEventType, Set[str]] = defaultdict(set)
        self._index_by_request: Dict[str, List[str]] = defaultdict(list)
        self._index_by_user: Dict[str, List[str]] = defaultdict(list)
        
        # Last entry checksum for chaining
        self._last_checksum: Optional[str] = None
        
        # Statistics
        self._stats = {
            "total_entries": 0,
            "entries_by_type": defaultdict(int),
            "total_size_bytes": 0
        }
        
        # Lock for thread-safety
        self._lock = asyncio.Lock()
    
    async def log(
        self,
        event_type: AuditEventType,
        action: str,
        resource: str,
        outcome: str,
        request_id: str = "",
        session_id: str = "",
        user_id: str = "",
        agent_id: str = "",
        metadata: Optional[Dict[str, Any]] = None,
        attributes: Optional[Dict[str, Any]] = None,
        policy_decision: Optional[DecisionType] = None,
        risk_level: Optional[RiskLevel] = None,
        compliance_frameworks: Optional[List[ComplianceFramework]] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        authentication_method: Optional[str] = None,
        retention_days: Optional[int] = None
    ) -> AuditEntry:
        """
        Log an audit event.
        
        Args:
            event_type: Type of event
            action: Action performed
            resource: Resource accessed
            outcome: Outcome (success, failure, etc.)
            request_id: Request identifier
            session_id: Session identifier
            user_id: User identifier
            agent_id: Agent identifier
            metadata: Event metadata
            attributes: Event attributes
            policy_decision: Governance decision
            risk_level: Risk level
            compliance_frameworks: Applicable frameworks
            ip_address: Source IP
            user_agent: User agent string
            authentication_method: Auth method
            retention_days: Retention period
            
        Returns:
            Created audit entry
        """
        async with self._lock:
            # Create entry
            entry = AuditEntry(
                event_type=event_type,
                action=action,
                resource=resource,
                outcome=outcome,
                request_id=request_id,
                session_id=session_id,
                user_id=user_id,
                agent_id=agent_id,
                metadata=metadata or {},
                attributes=attributes or {},
                policy_decision=policy_decision,
                risk_level=risk_level,
                compliance_frameworks=compliance_frameworks or [],
                ip_address=ip_address,
                user_agent=user_agent,
                authentication_method=authentication_method,
                retention_period_days=retention_days or self.default_retention_days,
                previous_entry_checksum=self._last_checksum
            )
            
            # Compute checksum (making entry immutable)
            entry.checksum = self._compute_checksum(entry)
            self._last_checksum = entry.checksum
            
            # Store entry
            self._entries[entry.entry_id] = entry
            self._entry_order.append(entry.entry_id)
            
            # Update indexes
            self._index_by_event_type[event_type].add(entry.entry_id)
            if request_id:
                self._index_by_request[request_id].append(entry.entry_id)
            if user_id:
                self._index_by_user[user_id].append(entry.entry_id)
            
            # Update statistics
            self._stats["total_entries"] += 1
            self._stats["entries_by_type"][event_type.value] += 1
            self._stats["total_size_bytes"] += len(json.dumps(entry.metadata))
            
            return entry
    
    async def get_entry(
        self,
        entry_id: str
    ) -> Optional[AuditEntry]:
        """Get audit entry by ID."""
        async with self._lock:
            return self._entries.get(entry_id)
    
    async def query(
        self,
        event_types: Optional[List[AuditEventType]] = None,
        request_id: Optional[str] = None,
        user_id: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[AuditEntry]:
        """
        Query audit entries.
        
        Args:
            event_types: Filter by event types
            request_id: Filter by request
            user_id: Filter by user
            start_time: Start timestamp
            end_time: End timestamp
            limit: Maximum results
            
        Returns:
            List of matching audit entries
        """
        async with self._lock:
            # Collect candidate entry IDs
            candidate_ids = set()
            
            if request_id:
                candidate_ids = set(self._index_by_request.get(request_id, []))
            elif user_id:
                candidate_ids = set(self._index_by_user.get(user_id, []))
            elif event_types:
                for event_type in event_types:
                    candidate_ids.update(self._index_by_event_type.get(event_type, set()))
            else:
                candidate_ids = set(self._entry_order)
            
            # Filter by time range
            results = []
            for entry_id in candidate_ids:
                entry = self._entries.get(entry_id)
                if not entry:
                    continue
                
                # Time filter
                if start_time and entry.timestamp < start_time:
                    continue
                if end_time and entry.timestamp > end_time:
                    continue
                
                # Event type filter
                if event_types and entry.event_type not in event_types:
                    continue
                
                results.append(entry)
                
                if len(results) >= limit:
                    break
            
            # Sort by timestamp
            results.sort(key=lambda e: e.timestamp, reverse=True)
            return results[:limit]
    
    async def verify_chain(
        self,
        start_entry_id: Optional[str] = None,
        end_entry_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Verify audit trail integrity.
        
        Args:
            start_entry_id: Start of chain (None = beginning)
            end_entry_id: End of chain (None = end)
            
        Returns:
            Verification results
        """
        async with self._lock:
            if not self.enable_chain_verification:
                return {"verified": False, "error": "Chain verification disabled"}
            
            # Determine range
            start_idx = 0 if not start_entry_id else self._entry_order.index(start_entry_id)
            end_idx = len(self._entry_order) if not end_entry_id else self._entry_order.index(end_entry_id) + 1
            
            results = {
                "verified": True,
                "entries_checked": 0,
                "entries_valid": 0,
                "entries_invalid": 0,
                "chain_intact": True,
                "errors": []
            }
            
            previous_checksum = None
            
            for i in range(start_idx, end_idx):
                entry_id = self._entry_order[i]
                entry = self._entries[entry_id]
                
                results["entries_checked"] += 1
                
                # Verify checksum
                computed = self._compute_checksum(entry)
                if computed != entry.checksum:
                    results["entries_invalid"] += 1
                    results["verified"] = False
                    results["errors"].append(
                        f"Entry {entry_id} checksum mismatch"
                    )
                else:
                    results["entries_valid"] += 1
                
                # Verify chain link
                if i > start_idx:
                    if entry.previous_entry_checksum != previous_checksum:
                        results["chain_intact"] = False
                        results["verified"] = False
                        results["errors"].append(
                            f"Chain break at entry {entry_id}"
                        )
                
                previous_checksum = entry.checksum
            
            return results
    
    async def create_trail(
        self,
        name: str,
        description: str,
        entry_ids: List[str]
    ) -> AuditTrail:
        """
        Create a named audit trail from entries.
        
        Args:
            name: Trail name
            description: Trail description
            entry_ids: Entry IDs to include
            
        Returns:
            Created audit trail
        """
        async with self._lock:
            entries = [
                self._entries[eid]
                for eid in entry_ids
                if eid in self._entries
            ]
            
            trail = AuditTrail(
                name=name,
                description=description,
                entries=entries,
                entry_count=len(entries),
                immutable=True
            )
            
            # Compute trail checksum
            checksums = [e.checksum for e in entries if e.checksum]
            combined = "".join(checksums)
            trail.checksum = hashlib.sha256(combined.encode()).hexdigest()
            
            # Verify chain
            if self.enable_chain_verification:
                verification = await self._verify_trail_chain(entries)
                trail.chain_verified = verification["verified"]
            
            self._trails[trail.trail_id] = trail
            return trail
    
    async def _verify_trail_chain(self, entries: List[AuditEntry]) -> Dict[str, Any]:
        """Verify chain integrity for trail entries."""
        if not entries:
            return {"verified": True}
        
        # Sort by timestamp
        sorted_entries = sorted(entries, key=lambda e: e.timestamp)
        
        results = {"verified": True, "errors": []}
        
        for i in range(1, len(sorted_entries)):
            prev_entry = sorted_entries[i-1]
            curr_entry = sorted_entries[i]
            
            if curr_entry.previous_entry_checksum != prev_entry.checksum:
                results["verified"] = False
                results["errors"].append(
                    f"Chain break between {prev_entry.entry_id} and {curr_entry.entry_id}"
                )
        
        return results
    
    async def export_compliance_report(
        self,
        framework: ComplianceFramework,
        start_time: datetime,
        end_time: datetime
    ) -> Dict[str, Any]:
        """
        Export compliance report for specific framework.
        
        Args:
            framework: Compliance framework
            start_time: Report period start
            end_time: Report period end
            
        Returns:
            Compliance report
        """
        async with self._lock:
            # Query relevant entries
            all_entries = []
            for entry_id in self._entry_order:
                entry = self._entries[entry_id]
                
                if entry.timestamp < start_time or entry.timestamp > end_time:
                    continue
                
                if framework in entry.compliance_frameworks:
                    all_entries.append(entry)
            
            # Aggregate by event type
            by_type = defaultdict(list)
            for entry in all_entries:
                by_type[entry.event_type.value].append(entry)
            
            return {
                "framework": framework.value,
                "period_start": start_time.isoformat(),
                "period_end": end_time.isoformat(),
                "total_events": len(all_entries),
                "events_by_type": {
                    event_type: len(entries)
                    for event_type, entries in by_type.items()
                },
                "entries": [
                    {
                        "timestamp": e.timestamp.isoformat(),
                        "event_type": e.event_type.value,
                        "action": e.action,
                        "outcome": e.outcome,
                        "risk_level": e.risk_level.value if e.risk_level else None,
                        "checksum": e.checksum
                    }
                    for e in all_entries
                ]
            }
    
    def _compute_checksum(self, entry: AuditEntry) -> str:
        """Compute cryptographic checksum for audit entry."""
        # Create deterministic representation
        data = {
            "entry_id": entry.entry_id,
            "timestamp": entry.timestamp.isoformat(),
            "event_type": entry.event_type.value,
            "action": entry.action,
            "resource": entry.resource,
            "outcome": entry.outcome,
            "request_id": entry.request_id,
            "user_id": entry.user_id,
            "metadata": entry.metadata,
            "previous_checksum": entry.previous_entry_checksum
        }
        
        # Compute SHA-256
        json_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(json_str.encode()).hexdigest()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get audit trail statistics."""
        return {
            "total_entries": self._stats["total_entries"],
            "entries_by_type": dict(self._stats["entries_by_type"]),
            "total_size_bytes": self._stats["total_size_bytes"],
            "total_trails": len(self._trails),
            "chain_verification_enabled": self.enable_chain_verification
        }
