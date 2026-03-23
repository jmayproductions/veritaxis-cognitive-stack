# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - State Hasher
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Set
import uuid
import hashlib
import json


@dataclass
class StateHash:
    """Hash of a state."""
    hash_id: str
    state_id: str
    algorithm: str
    hash_value: str
    created_at: datetime
    field_hashes: Dict[str, str]
    version: int = 0


class StateHasher:
    """
    Hashes state for determinism verification.
    
    Supports:
    - Full state hashing
    - Incremental hashing
    - Field-level hashing
    """
    
    def __init__(self, algorithm: str = "sha256"):
        self._algorithm = algorithm
        self._hashes: Dict[str, StateHash] = {}
        self._excluded_fields: Set[str] = set()
    
    def hash_state(
        self,
        state_id: str,
        state: Dict[str, Any],
        version: int = 0,
    ) -> StateHash:
        """Hash a state."""
        # Hash individual fields
        field_hashes = {}
        for key, value in state.items():
            if key not in self._excluded_fields:
                field_hashes[key] = self._hash_value(value)
        
        # Compute overall hash
        combined = ":".join(
            f"{k}={v}" for k, v in sorted(field_hashes.items())
        )
        overall_hash = self._hash_string(combined)
        
        state_hash = StateHash(
            hash_id=str(uuid.uuid4()),
            state_id=state_id,
            algorithm=self._algorithm,
            hash_value=overall_hash,
            created_at=datetime.now(),
            field_hashes=field_hashes,
            version=version,
        )
        
        self._hashes[state_id] = state_hash
        return state_hash
    
    def _hash_value(self, value: Any) -> str:
        """Hash a single value."""
        json_str = json.dumps(value, sort_keys=True, default=str)
        return self._hash_string(json_str)
    
    def _hash_string(self, data: str) -> str:
        """Hash a string."""
        hasher = hashlib.new(self._algorithm)
        hasher.update(data.encode())
        return hasher.hexdigest()
    
    def verify(
        self,
        state_id: str,
        state: Dict[str, Any],
    ) -> bool:
        """Verify a state matches its stored hash."""
        if state_id not in self._hashes:
            return False
        
        stored = self._hashes[state_id]
        
        for key, value in state.items():
            if key in self._excluded_fields:
                continue
            current_hash = self._hash_value(value)
            if stored.field_hashes.get(key) != current_hash:
                return False
        
        return True
    
    def diff(
        self,
        state_id: str,
        state: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Find differences between state and stored hash."""
        if state_id not in self._hashes:
            return {"error": "State not found"}
        
        stored = self._hashes[state_id]
        differences = {
            "changed": [],
            "added": [],
            "removed": [],
        }
        
        stored_keys = set(stored.field_hashes.keys())
        current_keys = set(k for k in state.keys() if k not in self._excluded_fields)
        
        for key in current_keys - stored_keys:
            differences["added"].append(key)
        
        for key in stored_keys - current_keys:
            differences["removed"].append(key)
        
        for key in stored_keys & current_keys:
            current_hash = self._hash_value(state[key])
            if stored.field_hashes[key] != current_hash:
                differences["changed"].append(key)
        
        return differences
    
    def hash_incremental(
        self,
        state_id: str,
        changes: Dict[str, Any],
    ) -> Optional[StateHash]:
        """Update hash incrementally with changes."""
        if state_id not in self._hashes:
            return None
        
        stored = self._hashes[state_id]
        new_field_hashes = stored.field_hashes.copy()
        
        for key, value in changes.items():
            if key not in self._excluded_fields:
                new_field_hashes[key] = self._hash_value(value)
        
        # Compute new overall hash
        combined = ":".join(
            f"{k}={v}" for k, v in sorted(new_field_hashes.items())
        )
        overall_hash = self._hash_string(combined)
        
        new_hash = StateHash(
            hash_id=str(uuid.uuid4()),
            state_id=state_id,
            algorithm=self._algorithm,
            hash_value=overall_hash,
            created_at=datetime.now(),
            field_hashes=new_field_hashes,
            version=stored.version + 1,
        )
        
        self._hashes[state_id] = new_hash
        return new_hash
    
    def exclude_field(self, field: str) -> None:
        """Exclude a field from hashing."""
        self._excluded_fields.add(field)
    
    def include_field(self, field: str) -> None:
        """Include a field in hashing."""
        self._excluded_fields.discard(field)
    
    def get_hash(self, state_id: str) -> Optional[StateHash]:
        """Get hash for a state."""
        return self._hashes.get(state_id)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get hasher statistics."""
        return {
            "algorithm": self._algorithm,
            "total_hashes": len(self._hashes),
            "excluded_fields": len(self._excluded_fields),
        }
