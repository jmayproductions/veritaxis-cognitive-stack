# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - State Store
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from pathlib import Path


@dataclass
class StoredState:
    """A stored state entry."""
    state_id: str
    state_type: str
    data: Dict[str, Any]
    hash: str
    created_at: datetime
    updated_at: datetime
    version: int = 1
    metadata: Dict[str, Any] = field(default_factory=dict)


class StateStore:
    """
    Persistent state storage.
    
    Provides:
    - Content-addressable storage
    - Version tracking
    - State retrieval by ID or hash
    - Persistence to disk
    """
    
    def __init__(self, storage_path: Optional[str] = None):
        self._storage_path = Path(storage_path) if storage_path else None
        self._states: Dict[str, StoredState] = {}
        self._hash_index: Dict[str, str] = {}  # hash -> state_id
        self._type_index: Dict[str, List[str]] = {}  # type -> [state_ids]
        
        if self._storage_path:
            self._load_from_disk()
    
    def _load_from_disk(self) -> None:
        """Load states from disk."""
        if not self._storage_path or not self._storage_path.exists():
            return
        
        index_file = self._storage_path / "index.json"
        if not index_file.exists():
            return
        
        try:
            with open(index_file) as f:
                index_data = json.load(f)
            
            for state_id in index_data.get("states", []):
                state_file = self._storage_path / f"{state_id}.json"
                if state_file.exists():
                    with open(state_file) as f:
                        state_data = json.load(f)
                    
                    state = StoredState(
                        state_id=state_data["state_id"],
                        state_type=state_data["state_type"],
                        data=state_data["data"],
                        hash=state_data["hash"],
                        created_at=datetime.fromisoformat(state_data["created_at"]),
                        updated_at=datetime.fromisoformat(state_data["updated_at"]),
                        version=state_data.get("version", 1),
                        metadata=state_data.get("metadata", {}),
                    )
                    
                    self._states[state_id] = state
                    self._hash_index[state.hash] = state_id
                    
                    if state.state_type not in self._type_index:
                        self._type_index[state.state_type] = []
                    self._type_index[state.state_type].append(state_id)
        
        except Exception:
            pass  # Graceful degradation
    
    def _save_to_disk(self) -> None:
        """Save states to disk."""
        if not self._storage_path:
            return
        
        self._storage_path.mkdir(parents=True, exist_ok=True)
        
        # Save index
        index_data = {"states": list(self._states.keys())}
        with open(self._storage_path / "index.json", "w") as f:
            json.dump(index_data, f, indent=2)
        
        # Save individual states
        for state_id, state in self._states.items():
            state_data = {
                "state_id": state.state_id,
                "state_type": state.state_type,
                "data": state.data,
                "hash": state.hash,
                "created_at": state.created_at.isoformat(),
                "updated_at": state.updated_at.isoformat(),
                "version": state.version,
                "metadata": state.metadata,
            }
            with open(self._storage_path / f"{state_id}.json", "w") as f:
                json.dump(state_data, f, indent=2, default=str)
    
    def store(
        self,
        state_id: str,
        state_type: str,
        data: Dict[str, Any],
        metadata: Optional[Dict[str, Any]] = None,
    ) -> StoredState:
        """Store a state."""
        import hashlib
        
        # Compute hash
        raw = json.dumps(data, sort_keys=True, default=str).encode()
        data_hash = hashlib.sha256(raw).hexdigest()
        
        now = datetime.now()
        
        # Check if updating existing
        version = 1
        created_at = now
        if state_id in self._states:
            existing = self._states[state_id]
            version = existing.version + 1
            created_at = existing.created_at
            # Remove old hash index
            if existing.hash in self._hash_index:
                del self._hash_index[existing.hash]
        
        state = StoredState(
            state_id=state_id,
            state_type=state_type,
            data=data,
            hash=data_hash,
            created_at=created_at,
            updated_at=now,
            version=version,
            metadata=metadata or {},
        )
        
        self._states[state_id] = state
        self._hash_index[data_hash] = state_id
        
        if state_type not in self._type_index:
            self._type_index[state_type] = []
        if state_id not in self._type_index[state_type]:
            self._type_index[state_type].append(state_id)
        
        if self._storage_path:
            self._save_to_disk()
        
        return state
    
    def get(self, state_id: str) -> Optional[StoredState]:
        """Get state by ID."""
        return self._states.get(state_id)
    
    def get_by_hash(self, data_hash: str) -> Optional[StoredState]:
        """Get state by hash."""
        state_id = self._hash_index.get(data_hash)
        if state_id:
            return self._states.get(state_id)
        return None
    
    def get_by_type(self, state_type: str) -> List[StoredState]:
        """Get all states of a type."""
        state_ids = self._type_index.get(state_type, [])
        return [self._states[sid] for sid in state_ids if sid in self._states]
    
    def exists(self, state_id: str) -> bool:
        """Check if state exists."""
        return state_id in self._states
    
    def exists_hash(self, data_hash: str) -> bool:
        """Check if hash exists."""
        return data_hash in self._hash_index
    
    def delete(self, state_id: str) -> bool:
        """Delete a state."""
        if state_id not in self._states:
            return False
        
        state = self._states[state_id]
        
        # Remove from indices
        if state.hash in self._hash_index:
            del self._hash_index[state.hash]
        
        if state.state_type in self._type_index:
            self._type_index[state.state_type] = [
                sid for sid in self._type_index[state.state_type]
                if sid != state_id
            ]
        
        del self._states[state_id]
        
        if self._storage_path:
            state_file = self._storage_path / f"{state_id}.json"
            if state_file.exists():
                state_file.unlink()
            self._save_to_disk()
        
        return True
    
    def list_all(self, limit: int = 100) -> List[StoredState]:
        """List all states."""
        states = sorted(
            self._states.values(),
            key=lambda s: s.updated_at,
            reverse=True,
        )
        return states[:limit]
    
    def search(
        self,
        state_type: Optional[str] = None,
        after: Optional[datetime] = None,
        before: Optional[datetime] = None,
        limit: int = 100,
    ) -> List[StoredState]:
        """Search states with filters."""
        results = []
        
        for state in self._states.values():
            if state_type and state.state_type != state_type:
                continue
            if after and state.updated_at < after:
                continue
            if before and state.updated_at > before:
                continue
            results.append(state)
        
        results.sort(key=lambda s: s.updated_at, reverse=True)
        return results[:limit]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get store statistics."""
        type_counts = {t: len(ids) for t, ids in self._type_index.items()}
        
        return {
            "total_states": len(self._states),
            "unique_hashes": len(self._hash_index),
            "types": type_counts,
            "persistent": self._storage_path is not None,
        }
    
    def clear(self) -> None:
        """Clear all states."""
        self._states.clear()
        self._hash_index.clear()
        self._type_index.clear()
        
        if self._storage_path:
            self._save_to_disk()
