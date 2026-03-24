"""
Provenance Tracking and Chain-of-Custody

Complete provenance tracking for AI operations with cryptographic integrity,
chain-of-custody, evidence management, and forensic reconstruction.
"""

import hashlib
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Set
from collections import defaultdict
from dataclasses import dataclass, field
import logging


@dataclass
class ProvenanceRecord:
    """Single provenance record in the chain."""
    record_id: str
    timestamp: datetime
    operation: str
    actor: str  # User, agent, or system
    inputs: Dict[str, Any]
    outputs: Dict[str, Any]
    context: Dict[str, Any]
    parent_id: Optional[str] = None
    children_ids: List[str] = field(default_factory=list)
    hash: Optional[str] = None  # Cryptographic hash
    signature: Optional[str] = None  # Digital signature
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ChainOfCustody:
    """Chain of custody for a resource."""
    resource_id: str
    created_at: datetime
    created_by: str
    current_owner: str
    custody_history: List[Dict[str, Any]] = field(default_factory=list)
    access_log: List[Dict[str, Any]] = field(default_factory=list)
    modifications: List[Dict[str, Any]] = field(default_factory=list)
    hash_chain: List[str] = field(default_factory=list)


class ProvenanceTracker:
    """
    Complete AI provenance tracking system.
    
    Features:
    - End-to-end provenance tracking
    - Chain-of-custody management
    - Cryptographic integrity (SHA-256)
    - Forensic reconstruction
    - Evidence collection
    - Tamper detection
    - Parent-child lineage
    - Multi-actor tracking
    
    Provenance Types:
    - Operation provenance (what was done)
    - Data provenance (data origins/transformations)
    - Model provenance (model usage/versions)
    - Decision provenance (decision rationale)
    - Actor provenance (who did what)
    
    Integration:
    - LineageTracker: Adds lineage graphs
    - AuditTrail: Immutable audit records
    - TraceReconstructor: Forensic analysis
    - DecisionLogger: Decision tracking
    
    Usage:
        tracker = ProvenanceTracker()
        
        # Track operation
        record = await tracker.record_operation(
            operation="generate_response",
            actor="user:john@example.com",
            inputs={"prompt": "Hello"},
            outputs={"response": "Hi there!"},
        )
        
        # Get complete chain
        chain = await tracker.get_provenance_chain(record.record_id)
        
        # Verify integrity
        valid = await tracker.verify_integrity(record.record_id)
    """
    
    def __init__(
        self,
        enable_signatures: bool = False,
        retention_days: int = 2555,  # 7 years
    ):
        """
        Initialize provenance tracker.
        
        Args:
            enable_signatures: Enable digital signatures
            retention_days: Retention period in days
        """
        self._enable_signatures = enable_signatures
        self._retention_days = retention_days
        
        # Provenance storage
        self._records: Dict[str, ProvenanceRecord] = {}
        self._custody_chains: Dict[str, ChainOfCustody] = {}
        
        # Indexing
        self._by_operation: Dict[str, List[str]] = defaultdict(list)
        self._by_actor: Dict[str, List[str]] = defaultdict(list)
        self._by_resource: Dict[str, List[str]] = defaultdict(list)
        
        # Statistics
        self._stats = {
            "total_records": 0,
            "chains_tracked": 0,
            "integrity_checks": 0,
            "tampering_detected": 0,
            "by_operation": defaultdict(int),
            "by_actor": defaultdict(int),
        }
        
        self._logger = logging.getLogger(__name__)
    
    async def record_operation(
        self,
        operation: str,
        actor: str,
        inputs: Dict[str, Any],
        outputs: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None,
        parent_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> ProvenanceRecord:
        """
        Record operation in provenance chain.
        
        Args:
            operation: Operation name
            actor: Actor identifier (user:email, agent:name, system)
            inputs: Operation inputs
            outputs: Operation outputs
            context: Additional context
            parent_id: Parent record ID
            metadata: Additional metadata
            
        Returns:
            Provenance record
        """
        timestamp = datetime.utcnow()
        record_id = self._generate_record_id(operation, actor, timestamp)
        
        record = ProvenanceRecord(
            record_id=record_id,
            timestamp=timestamp,
            operation=operation,
            actor=actor,
            inputs=inputs,
            outputs=outputs,
            context=context or {},
            parent_id=parent_id,
            metadata=metadata or {},
        )
        
        # Compute hash
        record.hash = self._compute_hash(record)
        
        # Optional signature
        if self._enable_signatures:
            record.signature = self._sign_record(record)
        
        # Store record
        self._records[record_id] = record
        
        # Update parent-child relationships
        if parent_id and parent_id in self._records:
            self._records[parent_id].children_ids.append(record_id)
        
        # Index
        self._by_operation[operation].append(record_id)
        self._by_actor[actor].append(record_id)
        
        # Extract resource IDs from inputs/outputs
        resource_ids = self._extract_resource_ids(inputs, outputs)
        for res_id in resource_ids:
            self._by_resource[res_id].append(record_id)
        
        # Statistics
        self._stats["total_records"] += 1
        self._stats["by_operation"][operation] += 1
        self._stats["by_actor"][actor] += 1
        
        self._logger.debug(f"Recorded provenance: {record_id} ({operation} by {actor})")
        
        return record
    
    async def create_custody_chain(
        self,
        resource_id: str,
        owner: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> ChainOfCustody:
        """
        Create chain of custody for a resource.
        
        Args:
            resource_id: Resource identifier
            owner: Initial owner
            metadata: Additional metadata
            
        Returns:
            Chain of custody
        """
        now = datetime.utcnow()
        
        chain = ChainOfCustody(
            resource_id=resource_id,
            created_at=now,
            created_by=owner,
            current_owner=owner,
        )
        
        # Initial custody entry
        chain.custody_history.append({
            "timestamp": now.isoformat(),
            "from": None,
            "to": owner,
            "action": "created",
            "metadata": metadata or {},
        })
        
        # Initial hash
        initial_hash = self._hash_resource_state(resource_id, owner, now)
        chain.hash_chain.append(initial_hash)
        
        self._custody_chains[resource_id] = chain
        self._stats["chains_tracked"] += 1
        
        self._logger.debug(f"Created custody chain: {resource_id}")
        
        return chain
    
    async def transfer_custody(
        self,
        resource_id: str,
        from_owner: str,
        to_owner: str,
        reason: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """
        Transfer custody of a resource.
        
        Args:
            resource_id: Resource identifier
            from_owner: Current owner
            to_owner: New owner
            reason: Transfer reason
            metadata: Additional metadata
            
        Returns:
            True if transferred
        """
        if resource_id not in self._custody_chains:
            self._logger.warning(f"Custody chain not found: {resource_id}")
            return False
        
        chain = self._custody_chains[resource_id]
        
        # Verify current owner
        if chain.current_owner != from_owner:
            self._logger.error(
                f"Custody transfer denied: expected {chain.current_owner}, "
                f"got {from_owner}"
            )
            return False
        
        now = datetime.utcnow()
        
        # Record transfer
        chain.custody_history.append({
            "timestamp": now.isoformat(),
            "from": from_owner,
            "to": to_owner,
            "action": "transferred",
            "reason": reason,
            "metadata": metadata or {},
        })
        
        chain.current_owner = to_owner
        
        # Update hash chain
        new_hash = self._hash_resource_state(resource_id, to_owner, now)
        chain.hash_chain.append(new_hash)
        
        self._logger.info(f"Custody transferred: {resource_id} ({from_owner} → {to_owner})")
        
        return True
    
    async def log_access(
        self,
        resource_id: str,
        accessor: str,
        action: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """
        Log access to a resource.
        
        Args:
            resource_id: Resource identifier
            accessor: Accessor identifier
            action: Action performed
            metadata: Additional metadata
            
        Returns:
            True if logged
        """
        if resource_id not in self._custody_chains:
            return False
        
        chain = self._custody_chains[resource_id]
        
        chain.access_log.append({
            "timestamp": datetime.utcnow().isoformat(),
            "accessor": accessor,
            "action": action,
            "metadata": metadata or {},
        })
        
        return True
    
    async def log_modification(
        self,
        resource_id: str,
        modifier: str,
        changes: Dict[str, Any],
        metadata: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """
        Log modification to a resource.
        
        Args:
            resource_id: Resource identifier
            modifier: Modifier identifier
            changes: Changes made
            metadata: Additional metadata
            
        Returns:
            True if logged
        """
        if resource_id not in self._custody_chains:
            return False
        
        chain = self._custody_chains[resource_id]
        
        now = datetime.utcnow()
        
        chain.modifications.append({
            "timestamp": now.isoformat(),
            "modifier": modifier,
            "changes": changes,
            "metadata": metadata or {},
        })
        
        # Update hash chain
        new_hash = self._hash_resource_state(resource_id, modifier, now, changes)
        chain.hash_chain.append(new_hash)
        
        return True
    
    async def get_provenance_chain(
        self,
        record_id: str,
        include_children: bool = True,
    ) -> List[ProvenanceRecord]:
        """
        Get complete provenance chain for a record.
        
        Args:
            record_id: Starting record ID
            include_children: Include child records
            
        Returns:
            List of records in chain
        """
        if record_id not in self._records:
            return []
        
        chain: List[ProvenanceRecord] = []
        
        # Get ancestors
        current_id: Optional[str] = record_id
        while current_id:
            if current_id in self._records:
                record = self._records[current_id]
                chain.insert(0, record)
                current_id = record.parent_id
            else:
                break
        
        # Get descendants
        if include_children:
            descendants = self._get_descendants(record_id)
            chain.extend(descendants)
        
        return chain
    
    def _get_descendants(
        self,
        record_id: str,
        visited: Optional[Set[str]] = None,
    ) -> List[ProvenanceRecord]:
        """Recursively get all descendant records."""
        if visited is None:
            visited = set()
        
        if record_id in visited or record_id not in self._records:
            return []
        
        visited.add(record_id)
        record = self._records[record_id]
        
        descendants: List[ProvenanceRecord] = []
        
        for child_id in record.children_ids:
            if child_id in self._records:
                descendants.append(self._records[child_id])
                descendants.extend(self._get_descendants(child_id, visited))
        
        return descendants
    
    async def verify_integrity(
        self,
        record_id: str,
        verify_chain: bool = True,
    ) -> Dict[str, Any]:
        """
        Verify cryptographic integrity of a record.
        
        Args:
            record_id: Record ID
            verify_chain: Also verify parent chain
            
        Returns:
            Verification result with details
        """
        self._stats["integrity_checks"] += 1
        
        if record_id not in self._records:
            return {
                "valid": False,
                "reason": "Record not found",
            }
        
        record = self._records[record_id]
        
        # Verify hash
        computed_hash = self._compute_hash(record)
        hash_valid = computed_hash == record.hash
        
        if not hash_valid:
            self._stats["tampering_detected"] += 1
            self._logger.error(f"Hash mismatch detected: {record_id}")
            return {
                "valid": False,
                "reason": "Hash mismatch",
                "record_id": record_id,
                "expected_hash": record.hash,
                "computed_hash": computed_hash,
            }
        
        # Verify signature
        if self._enable_signatures and record.signature:
            signature_valid = self._verify_signature(record)
            if not signature_valid:
                self._stats["tampering_detected"] += 1
                return {
                    "valid": False,
                    "reason": "Invalid signature",
                    "record_id": record_id,
                }
        
        # Verify chain
        if verify_chain and record.parent_id:
            parent_result = await self.verify_integrity(record.parent_id, verify_chain=True)
            if not parent_result["valid"]:
                return {
                    "valid": False,
                    "reason": "Parent chain invalid",
                    "parent_result": parent_result,
                }
        
        return {
            "valid": True,
            "record_id": record_id,
            "hash_verified": True,
            "signature_verified": self._enable_signatures,
        }
    
    async def get_custody_chain(
        self,
        resource_id: str,
    ) -> Optional[ChainOfCustody]:
        """Get chain of custody for a resource."""
        return self._custody_chains.get(resource_id)
    
    async def verify_custody_integrity(
        self,
        resource_id: str,
    ) -> Dict[str, Any]:
        """
        Verify integrity of custody chain.
        
        Args:
            resource_id: Resource identifier
            
        Returns:
            Verification result
        """
        if resource_id not in self._custody_chains:
            return {
                "valid": False,
                "reason": "Chain not found",
            }
        
        chain = self._custody_chains[resource_id]
        
        # Verify hash chain
        for i, recorded_hash in enumerate(chain.hash_chain):
            if i == 0:
                # Verify initial hash
                expected = self._hash_resource_state(
                    resource_id,
                    chain.created_by,
                    chain.created_at,
                )
            else:
                # Verify subsequent hashes
                history_entry = chain.custody_history[i]
                timestamp = datetime.fromisoformat(history_entry["timestamp"])
                owner = history_entry["to"]
                expected = self._hash_resource_state(resource_id, owner, timestamp)
            
            if recorded_hash != expected:
                self._stats["tampering_detected"] += 1
                return {
                    "valid": False,
                    "reason": "Hash chain broken",
                    "index": i,
                    "expected": expected,
                    "recorded": recorded_hash,
                }
        
        return {
            "valid": True,
            "resource_id": resource_id,
            "chain_length": len(chain.hash_chain),
            "transfers": len(chain.custody_history) - 1,
            "accesses": len(chain.access_log),
            "modifications": len(chain.modifications),
        }
    
    async def search_provenance(
        self,
        operation: Optional[str] = None,
        actor: Optional[str] = None,
        resource_id: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100,
    ) -> List[ProvenanceRecord]:
        """
        Search provenance records.
        
        Args:
            operation: Filter by operation
            actor: Filter by actor
            resource_id: Filter by resource
            start_time: Filter by start time
            end_time: Filter by end time
            limit: Maximum records to return
            
        Returns:
            Matching provenance records
        """
        # Start with all records or filtered by index
        if operation:
            record_ids = self._by_operation.get(operation, [])
        elif actor:
            record_ids = self._by_actor.get(actor, [])
        elif resource_id:
            record_ids = self._by_resource.get(resource_id, [])
        else:
            record_ids = list(self._records.keys())
        
        records = [self._records[rid] for rid in record_ids if rid in self._records]
        
        # Apply time filters
        if start_time:
            records = [r for r in records if r.timestamp >= start_time]
        if end_time:
            records = [r for r in records if r.timestamp <= end_time]
        
        # Sort by timestamp (newest first)
        records.sort(key=lambda r: r.timestamp, reverse=True)
        
        return records[:limit]
    
    def _generate_record_id(self, operation: str, actor: str, timestamp: datetime) -> str:
        """Generate unique record ID."""
        data = f"{operation}:{actor}:{timestamp.isoformat()}"
        return f"prov_{hashlib.sha256(data.encode()).hexdigest()[:16]}"
    
    def _compute_hash(self, record: ProvenanceRecord) -> str:
        """Compute cryptographic hash of record."""
        data = {
            "record_id": record.record_id,
            "timestamp": record.timestamp.isoformat(),
            "operation": record.operation,
            "actor": record.actor,
            "inputs": record.inputs,
            "outputs": record.outputs,
            "context": record.context,
            "parent_id": record.parent_id,
        }
        
        canonical = json.dumps(data, sort_keys=True)
        return hashlib.sha256(canonical.encode()).hexdigest()
    
    def _hash_resource_state(
        self,
        resource_id: str,
        owner: str,
        timestamp: datetime,
        changes: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Hash resource state for custody chain."""
        data = {
            "resource_id": resource_id,
            "owner": owner,
            "timestamp": timestamp.isoformat(),
            "changes": changes or {},
        }
        
        canonical = json.dumps(data, sort_keys=True)
        return hashlib.sha256(canonical.encode()).hexdigest()
    
    def _sign_record(self, record: ProvenanceRecord) -> str:
        """Sign record (placeholder for actual signature)."""
        # In production, use actual digital signature
        return f"sig_{record.hash[:32]}"
    
    def _verify_signature(self, record: ProvenanceRecord) -> bool:
        """Verify record signature (placeholder)."""
        # In production, verify actual digital signature
        return record.signature == f"sig_{record.hash[:32]}"
    
    def _extract_resource_ids(self, inputs: Dict[str, Any], outputs: Dict[str, Any]) -> List[str]:
        """Extract resource IDs from inputs/outputs."""
        resource_ids: List[str] = []
        
        for data in [inputs, outputs]:
            if isinstance(data, dict):
                for key, value in data.items():
                    if key.endswith("_id") and isinstance(value, str):
                        resource_ids.append(value)
        
        return resource_ids
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get provenance tracking statistics."""
        return {
            **self._stats,
            "records_stored": len(self._records),
            "custody_chains": len(self._custody_chains),
        }
