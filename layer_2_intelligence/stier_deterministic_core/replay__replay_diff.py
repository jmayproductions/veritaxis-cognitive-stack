# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Replay Diff
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from enum import Enum
import uuid


class DifferenceType(str, Enum):
    """Types of differences."""
    HASH_MISMATCH = "hash_mismatch"
    MISSING_STEP = "missing_step"
    EXTRA_STEP = "extra_step"
    DATA_MISMATCH = "data_mismatch"
    ORDER_MISMATCH = "order_mismatch"


@dataclass
class Difference:
    """Single difference between replays."""
    diff_type: DifferenceType
    step: int
    field: str
    original: Any = None
    replay: Any = None
    description: str = ""


@dataclass
class DiffResult:
    """Result of replay diff."""
    diff_id: str
    execution_id: str
    created_at: datetime
    differences: List[Difference] = field(default_factory=list)
    identical: bool = True
    divergence_step: Optional[int] = None


class ReplayDiff:
    """
    Computes differences between original and replay.
    
    Identifies:
    - Hash mismatches
    - Missing/extra steps
    - Data differences
    - Divergence points
    """
    
    def __init__(self):
        self._diffs: Dict[str, DiffResult] = {}
    
    def diff(
        self,
        original_trace: List[Dict[str, Any]],
        replay_trace: List[Dict[str, Any]],
        execution_id: str = "",
    ) -> DiffResult:
        """Compute diff between original and replay."""
        diff_id = str(uuid.uuid4())
        differences = []
        divergence_step = None
        
        # Handle length differences
        orig_len = len(original_trace)
        replay_len = len(replay_trace)
        
        if orig_len > replay_len:
            for i in range(replay_len, orig_len):
                differences.append(Difference(
                    diff_type=DifferenceType.MISSING_STEP,
                    step=i + 1,
                    field="step",
                    original=original_trace[i],
                    description=f"Step {i + 1} missing from replay",
                ))
        elif replay_len > orig_len:
            for i in range(orig_len, replay_len):
                differences.append(Difference(
                    diff_type=DifferenceType.EXTRA_STEP,
                    step=i + 1,
                    field="step",
                    replay=replay_trace[i],
                    description=f"Extra step {i + 1} in replay",
                ))
        
        # Compare common steps
        min_len = min(orig_len, replay_len)
        for i in range(min_len):
            step_diffs = self._diff_step(i + 1, original_trace[i], replay_trace[i])
            
            if step_diffs and divergence_step is None:
                divergence_step = i + 1
            
            differences.extend(step_diffs)
        
        result = DiffResult(
            diff_id=diff_id,
            execution_id=execution_id,
            created_at=datetime.now(),
            differences=differences,
            identical=len(differences) == 0,
            divergence_step=divergence_step,
        )
        
        self._diffs[diff_id] = result
        return result
    
    def _diff_step(
        self,
        step_num: int,
        original: Dict[str, Any],
        replay: Dict[str, Any],
    ) -> List[Difference]:
        """Diff a single step."""
        differences = []
        
        # Compare output hashes
        orig_hash = original.get("output_hash", "")
        replay_hash = replay.get("output_hash", "")
        
        if orig_hash != replay_hash:
            differences.append(Difference(
                diff_type=DifferenceType.HASH_MISMATCH,
                step=step_num,
                field="output_hash",
                original=orig_hash,
                replay=replay_hash,
                description=f"Output hash mismatch at step {step_num}",
            ))
        
        # Compare all fields
        all_fields = set(original.keys()) | set(replay.keys())
        
        for field in all_fields:
            orig_val = original.get(field)
            replay_val = replay.get(field)
            
            if orig_val != replay_val:
                differences.append(Difference(
                    diff_type=DifferenceType.DATA_MISMATCH,
                    step=step_num,
                    field=field,
                    original=orig_val,
                    replay=replay_val,
                    description=f"Field '{field}' differs at step {step_num}",
                ))
        
        return differences
    
    def summarize(self, result: DiffResult) -> Dict[str, Any]:
        """Summarize a diff result."""
        type_counts = {}
        for diff in result.differences:
            t = diff.diff_type.value
            type_counts[t] = type_counts.get(t, 0) + 1
        
        return {
            "diff_id": result.diff_id,
            "identical": result.identical,
            "total_differences": len(result.differences),
            "divergence_step": result.divergence_step,
            "type_counts": type_counts,
        }
    
    def get_diff(self, diff_id: str) -> Optional[DiffResult]:
        """Get a diff result."""
        return self._diffs.get(diff_id)
    
    def get_diffs(self, limit: int = 100) -> List[DiffResult]:
        """Get diff history."""
        results = sorted(
            self._diffs.values(),
            key=lambda r: r.created_at,
            reverse=True,
        )
        return results[:limit]
