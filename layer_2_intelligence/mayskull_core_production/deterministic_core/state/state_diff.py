# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - State Diff
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from enum import Enum


class DiffOperation(str, Enum):
    """Diff operation types."""
    ADD = "add"
    REMOVE = "remove"
    MODIFY = "modify"
    UNCHANGED = "unchanged"


@dataclass
class DiffEntry:
    """Single diff entry."""
    path: str
    operation: DiffOperation
    old_value: Any = None
    new_value: Any = None


@dataclass
class StateDiff:
    """
    Difference between two states.
    
    Provides:
    - Detailed change tracking
    - Path-based access
    - Patch generation
    """
    
    diff_id: str
    source_hash: str
    target_hash: str
    entries: List[DiffEntry] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    
    @property
    def has_changes(self) -> bool:
        """Check if there are any changes."""
        return any(e.operation != DiffOperation.UNCHANGED for e in self.entries)
    
    @property
    def additions(self) -> List[DiffEntry]:
        """Get all additions."""
        return [e for e in self.entries if e.operation == DiffOperation.ADD]
    
    @property
    def removals(self) -> List[DiffEntry]:
        """Get all removals."""
        return [e for e in self.entries if e.operation == DiffOperation.REMOVE]
    
    @property
    def modifications(self) -> List[DiffEntry]:
        """Get all modifications."""
        return [e for e in self.entries if e.operation == DiffOperation.MODIFY]
    
    def get_changes_at_path(self, path_prefix: str) -> List[DiffEntry]:
        """Get changes at a path prefix."""
        return [e for e in self.entries if e.path.startswith(path_prefix)]
    
    def to_patch(self) -> List[Dict[str, Any]]:
        """Convert to JSON Patch format."""
        patch = []
        
        for entry in self.entries:
            if entry.operation == DiffOperation.ADD:
                patch.append({
                    "op": "add",
                    "path": self._to_json_path(entry.path),
                    "value": entry.new_value,
                })
            elif entry.operation == DiffOperation.REMOVE:
                patch.append({
                    "op": "remove",
                    "path": self._to_json_path(entry.path),
                })
            elif entry.operation == DiffOperation.MODIFY:
                patch.append({
                    "op": "replace",
                    "path": self._to_json_path(entry.path),
                    "value": entry.new_value,
                })
        
        return patch
    
    def _to_json_path(self, path: str) -> str:
        """Convert path to JSON Pointer format."""
        return "/" + path.replace(".", "/")
    
    def summary(self) -> Dict[str, int]:
        """Get summary of changes."""
        return {
            "additions": len(self.additions),
            "removals": len(self.removals),
            "modifications": len(self.modifications),
            "total": len([e for e in self.entries if e.operation != DiffOperation.UNCHANGED]),
        }


class StateDiffCalculator:
    """
    Calculates differences between states.
    """
    
    def __init__(self):
        self._diff_count = 0
    
    def diff(
        self,
        source: Dict[str, Any],
        target: Dict[str, Any],
        source_hash: str = "",
        target_hash: str = "",
    ) -> StateDiff:
        """
        Calculate diff between two states.
        
        Args:
            source: Source state
            target: Target state
            source_hash: Optional source hash
            target_hash: Optional target hash
            
        Returns:
            StateDiff object
        """
        import uuid
        import hashlib
        import json
        
        self._diff_count += 1
        
        # Compute hashes if not provided
        if not source_hash:
            raw = json.dumps(source, sort_keys=True, default=str).encode()
            source_hash = hashlib.sha256(raw).hexdigest()[:16]
        
        if not target_hash:
            raw = json.dumps(target, sort_keys=True, default=str).encode()
            target_hash = hashlib.sha256(raw).hexdigest()[:16]
        
        entries = []
        self._compare(source, target, "", entries)
        
        return StateDiff(
            diff_id=str(uuid.uuid4()),
            source_hash=source_hash,
            target_hash=target_hash,
            entries=entries,
        )
    
    def _compare(
        self,
        source: Any,
        target: Any,
        path: str,
        entries: List[DiffEntry],
    ) -> None:
        """Recursively compare values."""
        if isinstance(source, dict) and isinstance(target, dict):
            self._compare_dicts(source, target, path, entries)
        elif isinstance(source, list) and isinstance(target, list):
            self._compare_lists(source, target, path, entries)
        elif source != target:
            entries.append(DiffEntry(
                path=path,
                operation=DiffOperation.MODIFY,
                old_value=source,
                new_value=target,
            ))
    
    def _compare_dicts(
        self,
        source: Dict[str, Any],
        target: Dict[str, Any],
        path: str,
        entries: List[DiffEntry],
    ) -> None:
        """Compare two dictionaries."""
        all_keys = set(source.keys()) | set(target.keys())
        
        for key in all_keys:
            key_path = f"{path}.{key}" if path else key
            
            if key not in source:
                entries.append(DiffEntry(
                    path=key_path,
                    operation=DiffOperation.ADD,
                    new_value=target[key],
                ))
            elif key not in target:
                entries.append(DiffEntry(
                    path=key_path,
                    operation=DiffOperation.REMOVE,
                    old_value=source[key],
                ))
            else:
                self._compare(source[key], target[key], key_path, entries)
    
    def _compare_lists(
        self,
        source: List[Any],
        target: List[Any],
        path: str,
        entries: List[DiffEntry],
    ) -> None:
        """Compare two lists."""
        max_len = max(len(source), len(target))
        
        for i in range(max_len):
            item_path = f"{path}[{i}]"
            
            if i >= len(source):
                entries.append(DiffEntry(
                    path=item_path,
                    operation=DiffOperation.ADD,
                    new_value=target[i],
                ))
            elif i >= len(target):
                entries.append(DiffEntry(
                    path=item_path,
                    operation=DiffOperation.REMOVE,
                    old_value=source[i],
                ))
            else:
                self._compare(source[i], target[i], item_path, entries)
    
    def apply_patch(
        self,
        state: Dict[str, Any],
        diff: StateDiff,
    ) -> Dict[str, Any]:
        """Apply a diff to a state."""
        import copy
        result = copy.deepcopy(state)
        
        for entry in diff.entries:
            if entry.operation == DiffOperation.ADD:
                self._set_path(result, entry.path, entry.new_value)
            elif entry.operation == DiffOperation.REMOVE:
                self._delete_path(result, entry.path)
            elif entry.operation == DiffOperation.MODIFY:
                self._set_path(result, entry.path, entry.new_value)
        
        return result
    
    def _set_path(self, data: Dict[str, Any], path: str, value: Any) -> None:
        """Set value at path."""
        parts = path.split(".")
        current = data
        
        for i, part in enumerate(parts[:-1]):
            if part not in current:
                current[part] = {}
            current = current[part]
        
        if parts:
            current[parts[-1]] = value
    
    def _delete_path(self, data: Dict[str, Any], path: str) -> None:
        """Delete value at path."""
        parts = path.split(".")
        current = data
        
        for part in parts[:-1]:
            if part not in current:
                return
            current = current[part]
        
        if parts and parts[-1] in current:
            del current[parts[-1]]
    
    @property
    def diff_count(self) -> int:
        """Total diffs calculated."""
        return self._diff_count
