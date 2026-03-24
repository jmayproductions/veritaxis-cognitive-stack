# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - State Manager
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Set
from enum import Enum
import copy
import uuid


class StateType(str, Enum):
    """Types of managed state."""
    GLOBAL = "global"
    SESSION = "session"
    EXECUTION = "execution"
    AGENT = "agent"
    MEMORY = "memory"
    PIPELINE = "pipeline"


@dataclass
class StateVersion:
    """Versioned state snapshot."""
    version_id: str
    state_type: StateType
    data: Dict[str, Any]
    timestamp: datetime
    parent_version: Optional[str] = None
    hash: str = ""


class StateManager:
    """
    Manages all execution state with versioning.
    
    Provides:
    - State isolation per scope
    - Version tracking
    - State diffing
    - Transaction support
    """
    
    def __init__(self):
        self._states: Dict[StateType, Dict[str, Any]] = {
            state_type: {} for state_type in StateType
        }
        self._versions: Dict[str, StateVersion] = {}
        self._current_versions: Dict[StateType, str] = {}
        self._transactions: List[Dict[str, Any]] = []
        self._in_transaction = False
        self._transaction_backup: Optional[Dict[StateType, Dict[str, Any]]] = None
    
    def get(
        self,
        key: str,
        state_type: StateType = StateType.EXECUTION,
        default: Any = None,
    ) -> Any:
        """Get a state value."""
        return self._states[state_type].get(key, default)
    
    def set(
        self,
        key: str,
        value: Any,
        state_type: StateType = StateType.EXECUTION,
    ) -> None:
        """Set a state value."""
        if self._in_transaction:
            self._transactions.append({
                "action": "set",
                "key": key,
                "value": value,
                "state_type": state_type,
            })
        
        self._states[state_type][key] = value
    
    def delete(
        self,
        key: str,
        state_type: StateType = StateType.EXECUTION,
    ) -> bool:
        """Delete a state value."""
        if key in self._states[state_type]:
            if self._in_transaction:
                self._transactions.append({
                    "action": "delete",
                    "key": key,
                    "state_type": state_type,
                })
            
            del self._states[state_type][key]
            return True
        return False
    
    def get_all(
        self,
        state_type: StateType = StateType.EXECUTION,
    ) -> Dict[str, Any]:
        """Get all state for a type."""
        return copy.deepcopy(self._states[state_type])
    
    def set_all(
        self,
        data: Dict[str, Any],
        state_type: StateType = StateType.EXECUTION,
    ) -> None:
        """Replace all state for a type."""
        self._states[state_type] = copy.deepcopy(data)
    
    def create_version(
        self,
        state_type: StateType = StateType.EXECUTION,
    ) -> StateVersion:
        """Create a versioned snapshot of current state."""
        import hashlib
        import json
        
        version_id = str(uuid.uuid4())
        data = copy.deepcopy(self._states[state_type])
        
        # Compute hash
        raw = json.dumps(data, sort_keys=True, default=str).encode()
        hash_value = hashlib.sha256(raw).hexdigest()
        
        # Get parent version
        parent = self._current_versions.get(state_type)
        
        version = StateVersion(
            version_id=version_id,
            state_type=state_type,
            data=data,
            timestamp=datetime.now(),
            parent_version=parent,
            hash=hash_value,
        )
        
        self._versions[version_id] = version
        self._current_versions[state_type] = version_id
        
        return version
    
    def restore_version(
        self,
        version_id: str,
    ) -> bool:
        """Restore state from a version."""
        version = self._versions.get(version_id)
        
        if not version:
            return False
        
        self._states[version.state_type] = copy.deepcopy(version.data)
        self._current_versions[version.state_type] = version_id
        
        return True
    
    def get_version(self, version_id: str) -> Optional[StateVersion]:
        """Get a specific version."""
        return self._versions.get(version_id)
    
    def get_version_history(
        self,
        state_type: StateType,
        limit: int = 100,
    ) -> List[StateVersion]:
        """Get version history for a state type."""
        versions = [
            v for v in self._versions.values()
            if v.state_type == state_type
        ]
        versions.sort(key=lambda v: v.timestamp, reverse=True)
        return versions[:limit]
    
    def begin_transaction(self) -> None:
        """Begin a transaction."""
        if self._in_transaction:
            raise RuntimeError("Already in a transaction")
        
        self._in_transaction = True
        self._transaction_backup = {
            state_type: copy.deepcopy(data)
            for state_type, data in self._states.items()
        }
        self._transactions = []
    
    def commit_transaction(self) -> int:
        """Commit the current transaction."""
        if not self._in_transaction:
            raise RuntimeError("Not in a transaction")
        
        count = len(self._transactions)
        self._in_transaction = False
        self._transaction_backup = None
        self._transactions = []
        
        return count
    
    def rollback_transaction(self) -> None:
        """Rollback the current transaction."""
        if not self._in_transaction:
            raise RuntimeError("Not in a transaction")
        
        if self._transaction_backup:
            self._states = self._transaction_backup
        
        self._in_transaction = False
        self._transaction_backup = None
        self._transactions = []
    
    def diff(
        self,
        version_a: str,
        version_b: str,
    ) -> Dict[str, Any]:
        """Compute diff between two versions."""
        va = self._versions.get(version_a)
        vb = self._versions.get(version_b)
        
        if not va or not vb:
            return {"error": "Version not found"}
        
        added = {}
        removed = {}
        modified = {}
        
        all_keys = set(va.data.keys()) | set(vb.data.keys())
        
        for key in all_keys:
            in_a = key in va.data
            in_b = key in vb.data
            
            if in_a and not in_b:
                removed[key] = va.data[key]
            elif in_b and not in_a:
                added[key] = vb.data[key]
            elif va.data[key] != vb.data[key]:
                modified[key] = {
                    "old": va.data[key],
                    "new": vb.data[key],
                }
        
        return {
            "added": added,
            "removed": removed,
            "modified": modified,
            "version_a": version_a,
            "version_b": version_b,
        }
    
    def clear(self, state_type: Optional[StateType] = None) -> None:
        """Clear state."""
        if state_type:
            self._states[state_type] = {}
        else:
            for st in StateType:
                self._states[st] = {}
    
    @property
    def in_transaction(self) -> bool:
        """Check if in a transaction."""
        return self._in_transaction
