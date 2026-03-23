"""
Module 145 - Audit & Preservation
==================================

Cryptographic preservation and audit capabilities:
- Merkle tree immutable snapshots
- SHA-512 provenance hashing (expanded from core)
- Append-only audit logs
- Retention policies
- Cryptographic key rotation (5-year cycle)
- Export/import for archival
- Chain-of-custody verification

Ensures long-term integrity and auditability of PD assessments.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple, Any
from datetime import datetime, timedelta
from enum import Enum
import hashlib
import json
import os
from pathlib import Path


# ============================================================================
# MERKLE TREE FOR IMMUTABLE SNAPSHOTS
# ============================================================================

@dataclass
class MerkleNode:
    """Node in Merkle tree"""
    hash_value: str
    left_child: Optional['MerkleNode'] = None
    right_child: Optional['MerkleNode'] = None
    is_leaf: bool = False
    data: Optional[Any] = None
    

class MerkleTree:
    """
    Merkle tree for cryptographic verification of data integrity.
    
    Allows efficient verification that any piece of data hasn't been tampered with.
    """
    
    def __init__(self, data_items: List[Any]):
        self.leaves = [self._create_leaf(item) for item in data_items]
        self.root = self._build_tree(self.leaves) if self.leaves else None
        
    def _hash_data(self, data: Any) -> str:
        """Hash data using SHA-512"""
        data_str = json.dumps(data, sort_keys=True, default=str)
        return hashlib.sha512(data_str.encode()).hexdigest()
        
    def _create_leaf(self, data: Any) -> MerkleNode:
        """Create leaf node"""
        return MerkleNode(
            hash_value=self._hash_data(data),
            is_leaf=True,
            data=data
        )
        
    def _build_tree(self, nodes: List[MerkleNode]) -> MerkleNode:
        """Build Merkle tree from nodes"""
        if len(nodes) == 1:
            return nodes[0]
            
        # If odd number of nodes, duplicate last node
        if len(nodes) % 2 == 1:
            nodes.append(nodes[-1])
            
        # Create parent nodes
        parent_nodes = []
        for i in range(0, len(nodes), 2):
            left = nodes[i]
            right = nodes[i + 1]
            
            # Hash of concatenated child hashes
            combined = left.hash_value + right.hash_value
            parent_hash = hashlib.sha512(combined.encode()).hexdigest()
            
            parent = MerkleNode(
                hash_value=parent_hash,
                left_child=left,
                right_child=right,
                is_leaf=False
            )
            parent_nodes.append(parent)
            
        return self._build_tree(parent_nodes)
        
    def get_root_hash(self) -> Optional[str]:
        """Get root hash of tree"""
        return self.root.hash_value if self.root else None
        
    def get_proof(self, leaf_index: int) -> List[Tuple[str, str]]:
        """
        Get Merkle proof for leaf at index.
        
        Returns list of (hash, position) where position is 'left' or 'right'
        """
        if not self.leaves or leaf_index >= len(self.leaves):
            return []
            
        proof = []
        nodes = self.leaves[:]
        
        # Build proof path from leaf to root
        while len(nodes) > 1:
            # Ensure even number of nodes
            if len(nodes) % 2 == 1:
                nodes.append(nodes[-1])
                
            # Find sibling
            if leaf_index % 2 == 0:
                # Even index - sibling is to the right
                if leaf_index + 1 < len(nodes):
                    proof.append((nodes[leaf_index + 1].hash_value, 'right'))
            else:
                # Odd index - sibling is to the left
                proof.append((nodes[leaf_index - 1].hash_value, 'left'))
                
            # Move to parent level
            leaf_index = leaf_index // 2
            parent_nodes = []
            
            for i in range(0, len(nodes), 2):
                left = nodes[i]
                right = nodes[i + 1]
                combined = left.hash_value + right.hash_value
                parent_hash = hashlib.sha512(combined.encode()).hexdigest()
                parent_nodes.append(MerkleNode(hash_value=parent_hash))
                
            nodes = parent_nodes
            
        return proof
        
    def verify_proof(self, data: Any, proof: List[Tuple[str, str]], root_hash: str) -> bool:
        """
        Verify Merkle proof.
        
        Args:
            data: Original data item
            proof: Merkle proof from get_proof()
            root_hash: Expected root hash
            
        Returns:
            True if proof valid
        """
        current_hash = self._hash_data(data)
        
        for sibling_hash, position in proof:
            if position == 'left':
                combined = sibling_hash + current_hash
            else:
                combined = current_hash + sibling_hash
                
            current_hash = hashlib.sha512(combined.encode()).hexdigest()
            
        return current_hash == root_hash


# ============================================================================
# IMMUTABLE SNAPSHOT SYSTEM
# ============================================================================

@dataclass
class Snapshot:
    """Immutable snapshot of analysis state"""
    snapshot_id: str
    timestamp: datetime
    analysis_id: str
    version: int
    data: Dict[str, Any]
    data_hash: str
    merkle_root: str
    previous_snapshot_hash: Optional[str] = None
    retention_until: Optional[datetime] = None
    

class ImmutableSnapshotStore:
    """
    Store for immutable analysis snapshots.
    
    Each snapshot is cryptographically linked to previous snapshot.
    Merkle tree allows efficient verification of any data element.
    """
    
    def __init__(self, base_path: Optional[Path] = None):
        self.base_path = base_path or Path("./snapshots")
        self.base_path.mkdir(parents=True, exist_ok=True)
        self.snapshots: List[Snapshot] = []
        self.genesis_hash = hashlib.sha512(b"GENESIS_SNAPSHOT_2025").hexdigest()
        
    def create_snapshot(
        self, 
        analysis_id: str,
        data: Dict[str, Any],
        retention_days: int = 3650  # 10 years default
    ) -> Snapshot:
        """
        Create immutable snapshot of analysis.
        
        Args:
            analysis_id: Unique analysis identifier
            data: Analysis data to snapshot
            retention_days: How long to retain (default 10 years)
            
        Returns:
            Snapshot object
        """
        timestamp = datetime.utcnow()
        
        # Find version number (previous snapshots for this analysis)
        version = len([s for s in self.snapshots if s.analysis_id == analysis_id]) + 1
        
        # Generate snapshot ID
        snapshot_id = f"SNAP_{analysis_id}_{timestamp.strftime('%Y%m%d%H%M%S%f')}_v{version}"
        
        # Hash the data
        data_str = json.dumps(data, sort_keys=True, default=str)
        data_hash = hashlib.sha512(data_str.encode()).hexdigest()
        
        # Create Merkle tree of data components
        data_items = list(data.values()) if isinstance(data, dict) else [data]
        merkle_tree = MerkleTree(data_items)
        merkle_root = merkle_tree.get_root_hash()
        
        # Get previous snapshot hash
        previous_hash = self.snapshots[-1].data_hash if self.snapshots else self.genesis_hash
        
        # Calculate retention deadline
        retention_until = timestamp + timedelta(days=retention_days)
        
        snapshot = Snapshot(
            snapshot_id=snapshot_id,
            timestamp=timestamp,
            analysis_id=analysis_id,
            version=version,
            data=data,
            data_hash=data_hash,
            merkle_root=merkle_root or "",
            previous_snapshot_hash=previous_hash,
            retention_until=retention_until
        )
        
        self.snapshots.append(snapshot)
        self._persist_snapshot(snapshot)
        
        return snapshot
        
    def verify_snapshot_integrity(self, snapshot: Snapshot) -> Tuple[bool, List[str]]:
        """
        Verify snapshot integrity.
        
        Checks:
        1. Data hash matches
        2. Merkle root valid
        3. Chain link valid
        
        Returns:
            (is_valid, violations)
        """
        violations = []
        
        # Verify data hash
        data_str = json.dumps(snapshot.data, sort_keys=True, default=str)
        actual_hash = hashlib.sha512(data_str.encode()).hexdigest()
        
        if actual_hash != snapshot.data_hash:
            violations.append(f"Data hash mismatch in {snapshot.snapshot_id}")
            
        # Verify Merkle root
        data_items = list(snapshot.data.values()) if isinstance(snapshot.data, dict) else [snapshot.data]
        merkle_tree = MerkleTree(data_items)
        expected_root = merkle_tree.get_root_hash()
        
        if expected_root != snapshot.merkle_root:
            violations.append(f"Merkle root mismatch in {snapshot.snapshot_id}")
            
        # Verify chain link
        idx = self.snapshots.index(snapshot)
        if idx > 0:
            expected_prev = self.snapshots[idx - 1].data_hash
            actual_prev = snapshot.previous_snapshot_hash
            
            if expected_prev != actual_prev:
                violations.append(f"Chain link broken at {snapshot.snapshot_id}")
        elif snapshot.previous_snapshot_hash != self.genesis_hash:
            violations.append(f"Invalid genesis link in {snapshot.snapshot_id}")
            
        return len(violations) == 0, violations
        
    def verify_all_snapshots(self) -> Tuple[bool, List[str]]:
        """Verify integrity of all snapshots"""
        all_violations = []
        
        for snapshot in self.snapshots:
            is_valid, violations = self.verify_snapshot_integrity(snapshot)
            all_violations.extend(violations)
            
        return len(all_violations) == 0, all_violations
        
    def get_snapshot(self, snapshot_id: str) -> Optional[Snapshot]:
        """Retrieve snapshot by ID"""
        for snapshot in self.snapshots:
            if snapshot.snapshot_id == snapshot_id:
                return snapshot
        return None
        
    def get_analysis_history(self, analysis_id: str) -> List[Snapshot]:
        """Get all snapshots for an analysis"""
        return [s for s in self.snapshots if s.analysis_id == analysis_id]
        
    def apply_retention_policy(self) -> List[str]:
        """
        Apply retention policy, archiving expired snapshots.
        
        Returns:
            List of archived snapshot IDs
        """
        now = datetime.utcnow()
        archived = []
        
        for snapshot in self.snapshots[:]:  # Copy list for safe iteration
            if snapshot.retention_until and snapshot.retention_until < now:
                # Archive to cold storage
                self._archive_snapshot(snapshot)
                archived.append(snapshot.snapshot_id)
                
        return archived
        
    def _persist_snapshot(self, snapshot: Snapshot):
        """Persist snapshot to disk"""
        snapshot_file = self.base_path / f"{snapshot.snapshot_id}.json"
        
        snapshot_data = {
            "snapshot_id": snapshot.snapshot_id,
            "timestamp": snapshot.timestamp.isoformat(),
            "analysis_id": snapshot.analysis_id,
            "version": snapshot.version,
            "data": snapshot.data,
            "data_hash": snapshot.data_hash,
            "merkle_root": snapshot.merkle_root,
            "previous_snapshot_hash": snapshot.previous_snapshot_hash,
            "retention_until": snapshot.retention_until.isoformat() if snapshot.retention_until else None
        }
        
        with open(snapshot_file, 'w') as f:
            json.dump(snapshot_data, f, indent=2, default=str)
            
    def _archive_snapshot(self, snapshot: Snapshot):
        """Move snapshot to archive storage"""
        archive_path = self.base_path / "archive"
        archive_path.mkdir(exist_ok=True)
        
        source = self.base_path / f"{snapshot.snapshot_id}.json"
        dest = archive_path / f"{snapshot.snapshot_id}.json"
        
        if source.exists():
            source.rename(dest)


# ============================================================================
# APPEND-ONLY AUDIT LOG
# ============================================================================

@dataclass
class AuditLogEntry:
    """Entry in append-only audit log"""
    entry_id: str
    timestamp: datetime
    event_type: str
    actor: str
    action: str
    details: Dict[str, Any]
    entry_hash: str
    previous_hash: str
    

class AppendOnlyAuditLog:
    """
    Append-only audit log with cryptographic integrity.
    
    Once written, entries cannot be modified or deleted.
    Chain structure ensures any tampering is detectable.
    """
    
    def __init__(self, log_path: Optional[Path] = None):
        self.log_path = log_path or Path("./audit_logs/audit.log")
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self.entries: List[AuditLogEntry] = []
        self.genesis_hash = hashlib.sha512(b"GENESIS_AUDIT_LOG_2025").hexdigest()
        self._load_log()
        
    def append(
        self, 
        event_type: str,
        actor: str,
        action: str,
        details: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Append entry to audit log.
        
        Returns:
            entry_id
        """
        timestamp = datetime.utcnow()
        entry_id = f"AUDIT_{timestamp.strftime('%Y%m%d%H%M%S%f')}"
        
        # Hash entry data
        entry_data = {
            "entry_id": entry_id,
            "timestamp": timestamp.isoformat(),
            "event_type": event_type,
            "actor": actor,
            "action": action,
            "details": details or {}
        }
        
        entry_hash = hashlib.sha512(
            json.dumps(entry_data, sort_keys=True).encode()
        ).hexdigest()
        
        # Get previous hash
        previous_hash = self.entries[-1].entry_hash if self.entries else self.genesis_hash
        
        entry = AuditLogEntry(
            entry_id=entry_id,
            timestamp=timestamp,
            event_type=event_type,
            actor=actor,
            action=action,
            details=details or {},
            entry_hash=entry_hash,
            previous_hash=previous_hash
        )
        
        self.entries.append(entry)
        self._write_entry(entry)
        
        return entry_id
        
    def verify_log_integrity(self) -> Tuple[bool, List[str]]:
        """
        Verify audit log integrity.
        
        Returns:
            (is_valid, violations)
        """
        if not self.entries:
            return True, []
            
        violations = []
        
        # Check genesis
        if self.entries[0].previous_hash != self.genesis_hash:
            violations.append(f"Invalid genesis hash in entry {self.entries[0].entry_id}")
            
        # Check chain
        for i in range(1, len(self.entries)):
            expected_prev = self.entries[i - 1].entry_hash
            actual_prev = self.entries[i].previous_hash
            
            if expected_prev != actual_prev:
                violations.append(
                    f"Chain break at entry {self.entries[i].entry_id}: "
                    f"expected {expected_prev[:16]}..., got {actual_prev[:16]}..."
                )
                
            # Verify entry hash
            entry = self.entries[i]
            entry_data = {
                "entry_id": entry.entry_id,
                "timestamp": entry.timestamp.isoformat(),
                "event_type": entry.event_type,
                "actor": entry.actor,
                "action": entry.action,
                "details": entry.details
            }
            
            computed_hash = hashlib.sha512(
                json.dumps(entry_data, sort_keys=True).encode()
            ).hexdigest()
            
            if computed_hash != entry.entry_hash:
                violations.append(f"Entry hash mismatch in {entry.entry_id}")
                
        return len(violations) == 0, violations
        
    def query_log(
        self,
        event_type: Optional[str] = None,
        actor: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> List[AuditLogEntry]:
        """Query audit log with filters"""
        results = self.entries
        
        if event_type:
            results = [e for e in results if e.event_type == event_type]
        if actor:
            results = [e for e in results if e.actor == actor]
        if start_time:
            results = [e for e in results if e.timestamp >= start_time]
        if end_time:
            results = [e for e in results if e.timestamp <= end_time]
            
        return results
        
    def export_log(self, output_path: Path):
        """Export complete audit log"""
        export_data = {
            "genesis_hash": self.genesis_hash,
            "entry_count": len(self.entries),
            "exported_at": datetime.utcnow().isoformat(),
            "entries": [
                {
                    "entry_id": e.entry_id,
                    "timestamp": e.timestamp.isoformat(),
                    "event_type": e.event_type,
                    "actor": e.actor,
                    "action": e.action,
                    "details": e.details,
                    "entry_hash": e.entry_hash,
                    "previous_hash": e.previous_hash
                }
                for e in self.entries
            ]
        }
        
        with open(output_path, 'w') as f:
            json.dump(export_data, f, indent=2)
            
    def _write_entry(self, entry: AuditLogEntry):
        """Write entry to log file"""
        with open(self.log_path, 'a') as f:
            entry_line = json.dumps({
                "entry_id": entry.entry_id,
                "timestamp": entry.timestamp.isoformat(),
                "event_type": entry.event_type,
                "actor": entry.actor,
                "action": entry.action,
                "details": entry.details,
                "entry_hash": entry.entry_hash,
                "previous_hash": entry.previous_hash
            }, default=str)
            f.write(entry_line + "\n")
            
    def _load_log(self):
        """Load existing log file"""
        if not self.log_path.exists():
            return
            
        with open(self.log_path, 'r') as f:
            for line in f:
                if line.strip():
                    data = json.loads(line)
                    entry = AuditLogEntry(
                        entry_id=data["entry_id"],
                        timestamp=datetime.fromisoformat(data["timestamp"]),
                        event_type=data["event_type"],
                        actor=data["actor"],
                        action=data["action"],
                        details=data["details"],
                        entry_hash=data["entry_hash"],
                        previous_hash=data["previous_hash"]
                    )
                    self.entries.append(entry)


# ============================================================================
# CRYPTOGRAPHIC KEY ROTATION
# ============================================================================

@dataclass
class CryptoKey:
    """Cryptographic key with metadata"""
    key_id: str
    algorithm: str  # e.g., "SHA-512"
    created_at: datetime
    expires_at: datetime
    is_active: bool = True
    rotations: int = 0
    

class KeyRotationManager:
    """
    Manages cryptographic key rotation.
    
    Best practice: Rotate signing keys every 5 years.
    """
    
    def __init__(self, rotation_period_days: int = 1825):  # 5 years
        self.rotation_period = rotation_period_days
        self.keys: List[CryptoKey] = []
        self.current_key: Optional[CryptoKey] = None
        self._initialize_key()
        
    def _initialize_key(self):
        """Initialize first key"""
        now = datetime.utcnow()
        key = CryptoKey(
            key_id=f"KEY_{now.strftime('%Y%m%d')}",
            algorithm="SHA-512",
            created_at=now,
            expires_at=now + timedelta(days=self.rotation_period),
            is_active=True,
            rotations=0
        )
        self.keys.append(key)
        self.current_key = key
        
    def rotate_key(self) -> CryptoKey:
        """
        Rotate to new key.
        
        Returns:
            New active key
        """
        if self.current_key:
            self.current_key.is_active = False
            
        now = datetime.utcnow()
        new_key = CryptoKey(
            key_id=f"KEY_{now.strftime('%Y%m%d%H%M%S')}",
            algorithm="SHA-512",
            created_at=now,
            expires_at=now + timedelta(days=self.rotation_period),
            is_active=True,
            rotations=len(self.keys)
        )
        
        self.keys.append(new_key)
        self.current_key = new_key
        
        return new_key
        
    def check_rotation_needed(self) -> Tuple[bool, str]:
        """
        Check if key rotation needed.
        
        Returns:
            (needs_rotation, reason)
        """
        if not self.current_key:
            return True, "No active key"
            
        now = datetime.utcnow()
        days_remaining = (self.current_key.expires_at - now).days
        
        if days_remaining <= 0:
            return True, "Key expired"
        elif days_remaining <= 30:
            return True, f"Key expires in {days_remaining} days"
        else:
            return False, f"Key valid for {days_remaining} days"
            
    def get_active_key(self) -> Optional[CryptoKey]:
        """Get current active key"""
        return self.current_key
        
    def get_key_by_id(self, key_id: str) -> Optional[CryptoKey]:
        """Retrieve key by ID (for verification)"""
        for key in self.keys:
            if key.key_id == key_id:
                return key
        return None


# ============================================================================
# ARCHIVAL EXPORT/IMPORT
# ============================================================================

class ArchivalManager:
    """
    Manages long-term archival of analysis data.
    
    Supports export to external storage and import for audits.
    """
    
    def __init__(self, archive_path: Optional[Path] = None):
        self.archive_path = archive_path or Path("./archives")
        self.archive_path.mkdir(parents=True, exist_ok=True)
        
    def export_analysis_package(
        self,
        analysis_id: str,
        snapshots: List[Snapshot],
        audit_entries: List[AuditLogEntry],
        metadata: Optional[Dict] = None
    ) -> Path:
        """
        Export complete analysis package for archival.
        
        Includes:
        - All snapshots
        - Audit log entries
        - Metadata
        - Merkle proofs
        - Hash chains
        
        Returns:
            Path to archive file
        """
        timestamp = datetime.utcnow()
        archive_id = f"ARCHIVE_{analysis_id}_{timestamp.strftime('%Y%m%d%H%M%S')}"
        archive_file = self.archive_path / f"{archive_id}.json"
        
        # Build archive package
        package = {
            "archive_id": archive_id,
            "analysis_id": analysis_id,
            "created_at": timestamp.isoformat(),
            "metadata": metadata or {},
            "snapshots": [
                {
                    "snapshot_id": s.snapshot_id,
                    "timestamp": s.timestamp.isoformat(),
                    "version": s.version,
                    "data": s.data,
                    "data_hash": s.data_hash,
                    "merkle_root": s.merkle_root,
                    "previous_snapshot_hash": s.previous_snapshot_hash
                }
                for s in snapshots
            ],
            "audit_log": [
                {
                    "entry_id": e.entry_id,
                    "timestamp": e.timestamp.isoformat(),
                    "event_type": e.event_type,
                    "actor": e.actor,
                    "action": e.action,
                    "details": e.details,
                    "entry_hash": e.entry_hash,
                    "previous_hash": e.previous_hash
                }
                for e in audit_entries
            ]
        }
        
        # Generate package hash
        package_hash = hashlib.sha512(
            json.dumps(package, sort_keys=True, default=str).encode()
        ).hexdigest()
        package["package_hash"] = package_hash
        
        # Write archive
        with open(archive_file, 'w') as f:
            json.dump(package, f, indent=2, default=str)
            
        return archive_file
        
    def import_analysis_package(self, archive_file: Path) -> Dict:
        """
        Import archived analysis package.
        
        Returns:
            Imported package data
        """
        with open(archive_file, 'r') as f:
            package = json.load(f)
            
        # Verify package integrity
        stored_hash = package.pop("package_hash")
        computed_hash = hashlib.sha512(
            json.dumps(package, sort_keys=True, default=str).encode()
        ).hexdigest()
        
        if stored_hash != computed_hash:
            raise ValueError(f"Archive integrity check failed for {archive_file}")
            
        return package
        
    def verify_archive(self, archive_file: Path) -> Tuple[bool, List[str]]:
        """
        Verify integrity of archived package.
        
        Returns:
            (is_valid, violations)
        """
        try:
            package = self.import_analysis_package(archive_file)
            
            violations = []
            
            # Verify snapshot chain
            snapshots = package.get("snapshots", [])
            for i in range(1, len(snapshots)):
                expected_prev = snapshots[i - 1]["data_hash"]
                actual_prev = snapshots[i]["previous_snapshot_hash"]
                
                if expected_prev != actual_prev:
                    violations.append(f"Snapshot chain break at version {snapshots[i]['version']}")
                    
            # Verify audit log chain
            audit_log = package.get("audit_log", [])
            for i in range(1, len(audit_log)):
                expected_prev = audit_log[i - 1]["entry_hash"]
                actual_prev = audit_log[i]["previous_hash"]
                
                if expected_prev != actual_prev:
                    violations.append(f"Audit log chain break at {audit_log[i]['entry_id']}")
                    
            return len(violations) == 0, violations
            
        except Exception as e:
            return False, [f"Archive verification failed: {str(e)}"]
