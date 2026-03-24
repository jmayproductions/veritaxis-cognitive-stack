# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Snapshot Diff
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from enum import Enum

from .snapshot_store import StoredSnapshot


class DiffType(str, Enum):
    """Diff types."""
    ADDED = "added"
    REMOVED = "removed"
    MODIFIED = "modified"
    UNCHANGED = "unchanged"


@dataclass
class FieldDiff:
    """Diff for a single field."""
    field_name: str
    diff_type: DiffType
    old_value: Any = None
    new_value: Any = None


@dataclass
class SnapshotComparison:
    """Comparison between two snapshots."""
    comparison_id: str
    snapshot_a_id: str
    snapshot_b_id: str
    created_at: datetime
    field_diffs: List[FieldDiff] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def has_changes(self) -> bool:
        return any(d.diff_type != DiffType.UNCHANGED for d in self.field_diffs)
    
    @property
    def additions(self) -> List[FieldDiff]:
        return [d for d in self.field_diffs if d.diff_type == DiffType.ADDED]
    
    @property
    def removals(self) -> List[FieldDiff]:
        return [d for d in self.field_diffs if d.diff_type == DiffType.REMOVED]
    
    @property
    def modifications(self) -> List[FieldDiff]:
        return [d for d in self.field_diffs if d.diff_type == DiffType.MODIFIED]


class SnapshotDiff:
    """
    Compares snapshots to find differences.
    
    Provides:
    - Field-by-field comparison
    - Deep diff for nested structures
    - Change summary
    """
    
    def __init__(self):
        self._comparisons: List[SnapshotComparison] = []
    
    def compare(
        self,
        snapshot_a: StoredSnapshot,
        snapshot_b: StoredSnapshot,
    ) -> SnapshotComparison:
        """Compare two snapshots."""
        import uuid
        
        field_diffs = []
        
        # Get all fields from both snapshots
        all_fields = set(snapshot_a.data.keys()) | set(snapshot_b.data.keys())
        
        for field_name in all_fields:
            in_a = field_name in snapshot_a.data
            in_b = field_name in snapshot_b.data
            
            if in_a and not in_b:
                field_diffs.append(FieldDiff(
                    field_name=field_name,
                    diff_type=DiffType.REMOVED,
                    old_value=snapshot_a.data[field_name],
                ))
            elif in_b and not in_a:
                field_diffs.append(FieldDiff(
                    field_name=field_name,
                    diff_type=DiffType.ADDED,
                    new_value=snapshot_b.data[field_name],
                ))
            else:
                val_a = snapshot_a.data[field_name]
                val_b = snapshot_b.data[field_name]
                
                if val_a != val_b:
                    field_diffs.append(FieldDiff(
                        field_name=field_name,
                        diff_type=DiffType.MODIFIED,
                        old_value=val_a,
                        new_value=val_b,
                    ))
                else:
                    field_diffs.append(FieldDiff(
                        field_name=field_name,
                        diff_type=DiffType.UNCHANGED,
                        old_value=val_a,
                        new_value=val_b,
                    ))
        
        comparison = SnapshotComparison(
            comparison_id=str(uuid.uuid4()),
            snapshot_a_id=snapshot_a.snapshot_id,
            snapshot_b_id=snapshot_b.snapshot_id,
            created_at=datetime.now(),
            field_diffs=field_diffs,
            metadata={
                "hash_a": snapshot_a.hash,
                "hash_b": snapshot_b.hash,
            },
        )
        
        self._comparisons.append(comparison)
        return comparison
    
    def deep_compare(
        self,
        data_a: Dict[str, Any],
        data_b: Dict[str, Any],
        path: str = "",
    ) -> List[FieldDiff]:
        """Deep compare two data structures."""
        diffs = []
        
        all_keys = set(data_a.keys()) | set(data_b.keys())
        
        for key in all_keys:
            current_path = f"{path}.{key}" if path else key
            in_a = key in data_a
            in_b = key in data_b
            
            if in_a and not in_b:
                diffs.append(FieldDiff(
                    field_name=current_path,
                    diff_type=DiffType.REMOVED,
                    old_value=data_a[key],
                ))
            elif in_b and not in_a:
                diffs.append(FieldDiff(
                    field_name=current_path,
                    diff_type=DiffType.ADDED,
                    new_value=data_b[key],
                ))
            else:
                val_a = data_a[key]
                val_b = data_b[key]
                
                if isinstance(val_a, dict) and isinstance(val_b, dict):
                    diffs.extend(self.deep_compare(val_a, val_b, current_path))
                elif val_a != val_b:
                    diffs.append(FieldDiff(
                        field_name=current_path,
                        diff_type=DiffType.MODIFIED,
                        old_value=val_a,
                        new_value=val_b,
                    ))
        
        return diffs
    
    def summary(self, comparison: SnapshotComparison) -> Dict[str, Any]:
        """Get summary of a comparison."""
        return {
            "snapshot_a": comparison.snapshot_a_id,
            "snapshot_b": comparison.snapshot_b_id,
            "has_changes": comparison.has_changes,
            "additions": len(comparison.additions),
            "removals": len(comparison.removals),
            "modifications": len(comparison.modifications),
            "total_fields": len(comparison.field_diffs),
        }
    
    def get_comparisons(self, limit: int = 100) -> List[SnapshotComparison]:
        """Get comparison history."""
        return self._comparisons[-limit:]
