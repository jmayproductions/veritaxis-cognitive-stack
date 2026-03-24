# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Snapshot Hasher
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid
import hashlib
import json


@dataclass
class SnapshotHash:
    """Hash of a snapshot."""
    hash_id: str
    snapshot_id: str
    algorithm: str
    hash_value: str
    created_at: datetime
    component_hashes: Dict[str, str]
    merkle_root: Optional[str] = None


class SnapshotHasher:
    """
    Hashes snapshots for determinism verification.
    
    Supports:
    - Full snapshot hashing
    - Component-level hashing
    - Merkle tree hashing
    """
    
    def __init__(self, algorithm: str = "sha256"):
        self._algorithm = algorithm
        self._hashes: Dict[str, SnapshotHash] = {}
    
    def hash_snapshot(
        self,
        snapshot_id: str,
        snapshot: Dict[str, Any],
        use_merkle: bool = True,
    ) -> SnapshotHash:
        """Hash a snapshot."""
        # Hash individual components
        component_hashes = {}
        for key, value in snapshot.items():
            component_hashes[key] = self._hash_value(value)
        
        # Compute Merkle root if requested
        merkle_root = None
        if use_merkle and component_hashes:
            merkle_root = self._compute_merkle_root(list(component_hashes.values()))
        
        # Compute overall hash
        if merkle_root:
            overall_hash = merkle_root
        else:
            combined = ":".join(
                f"{k}={v}" for k, v in sorted(component_hashes.items())
            )
            overall_hash = self._hash_string(combined)
        
        snap_hash = SnapshotHash(
            hash_id=str(uuid.uuid4()),
            snapshot_id=snapshot_id,
            algorithm=self._algorithm,
            hash_value=overall_hash,
            created_at=datetime.now(),
            component_hashes=component_hashes,
            merkle_root=merkle_root,
        )
        
        self._hashes[snapshot_id] = snap_hash
        return snap_hash
    
    def _hash_value(self, value: Any) -> str:
        """Hash a single value."""
        json_str = json.dumps(value, sort_keys=True, default=str)
        return self._hash_string(json_str)
    
    def _hash_string(self, data: str) -> str:
        """Hash a string."""
        hasher = hashlib.new(self._algorithm)
        hasher.update(data.encode())
        return hasher.hexdigest()
    
    def _compute_merkle_root(self, hashes: List[str]) -> str:
        """Compute Merkle root from hashes."""
        if not hashes:
            return self._hash_string("")
        
        if len(hashes) == 1:
            return hashes[0]
        
        # Ensure even number of hashes
        if len(hashes) % 2 != 0:
            hashes.append(hashes[-1])
        
        # Build next level
        next_level = []
        for i in range(0, len(hashes), 2):
            combined = hashes[i] + hashes[i + 1]
            next_level.append(self._hash_string(combined))
        
        return self._compute_merkle_root(next_level)
    
    def verify(
        self,
        snapshot_id: str,
        snapshot: Dict[str, Any],
    ) -> bool:
        """Verify a snapshot matches its stored hash."""
        if snapshot_id not in self._hashes:
            return False
        
        stored = self._hashes[snapshot_id]
        
        for key, value in snapshot.items():
            current_hash = self._hash_value(value)
            if stored.component_hashes.get(key) != current_hash:
                return False
        
        return True
    
    def verify_component(
        self,
        snapshot_id: str,
        component: str,
        value: Any,
    ) -> bool:
        """Verify a single component."""
        if snapshot_id not in self._hashes:
            return False
        
        stored = self._hashes[snapshot_id]
        current_hash = self._hash_value(value)
        
        return stored.component_hashes.get(component) == current_hash
    
    def get_merkle_proof(
        self,
        snapshot_id: str,
        component: str,
    ) -> Optional[List[str]]:
        """Get Merkle proof for a component."""
        if snapshot_id not in self._hashes:
            return None
        
        stored = self._hashes[snapshot_id]
        if component not in stored.component_hashes:
            return None
        
        # Simplified: return path to root
        # Full implementation would include sibling hashes
        return [stored.component_hashes[component], stored.merkle_root or ""]
    
    def compare_snapshots(
        self,
        snapshot_id_1: str,
        snapshot_id_2: str,
    ) -> Dict[str, Any]:
        """Compare two snapshot hashes."""
        hash1 = self._hashes.get(snapshot_id_1)
        hash2 = self._hashes.get(snapshot_id_2)
        
        if not hash1 or not hash2:
            return {"error": "Snapshot not found"}
        
        result = {
            "overall_match": hash1.hash_value == hash2.hash_value,
            "component_differences": [],
        }
        
        all_components = set(hash1.component_hashes) | set(hash2.component_hashes)
        for comp in all_components:
            h1 = hash1.component_hashes.get(comp)
            h2 = hash2.component_hashes.get(comp)
            if h1 != h2:
                result["component_differences"].append({
                    "component": comp,
                    "hash1": h1,
                    "hash2": h2,
                })
        
        return result
    
    def get_hash(self, snapshot_id: str) -> Optional[SnapshotHash]:
        """Get hash for a snapshot."""
        return self._hashes.get(snapshot_id)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get hasher statistics."""
        return {
            "algorithm": self._algorithm,
            "total_hashes": len(self._hashes),
        }
