# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Alignment Constraints
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class AlignmentDimension(str, Enum):
    """Alignment dimensions."""
    GOAL = "goal"            # Goal alignment
    VALUE = "value"          # Value alignment
    BEHAVIOR = "behavior"    # Behavioral alignment
    INTENT = "intent"        # Intent alignment
    OUTPUT = "output"        # Output alignment


class AlignmentStatus(str, Enum):
    """Alignment status."""
    ALIGNED = "aligned"
    DRIFTING = "drifting"
    MISALIGNED = "misaligned"
    UNKNOWN = "unknown"


@dataclass
class AlignmentBound:
    """An alignment bound."""
    bound_id: str
    dimension: AlignmentDimension
    reference: str
    min_similarity: float
    current_similarity: float = 1.0


@dataclass
class AlignmentConstraint:
    """An alignment constraint."""
    constraint_id: str
    name: str
    bounds: List[AlignmentBound]
    critical: bool
    description: str


@dataclass
class AlignmentGuard:
    """An alignment guard event."""
    guard_id: str
    constraint: AlignmentConstraint
    bound_violated: AlignmentBound
    drift_amount: float
    correction_needed: str
    timestamp: datetime = field(default_factory=datetime.now)


class AlignmentConstraintEngine:
    """
    Engine for alignment constraints.
    
    Ensures:
    - Goal alignment
    - Value preservation
    - Behavioral consistency
    - Intent faithfulness
    """
    
    def __init__(self):
        self._constraints: List[AlignmentConstraint] = []
        self._guards: List[AlignmentGuard] = []
        self._references: Dict[str, Any] = {}
        self._dimension_scores: Dict[AlignmentDimension, float] = {}
    
    def set_reference(self, name: str, reference: Any) -> None:
        """Set an alignment reference."""
        self._references[name] = reference
    
    def add_constraint(
        self,
        name: str,
        bounds: List[AlignmentBound],
        critical: bool = False,
        description: str = "",
    ) -> AlignmentConstraint:
        """Add an alignment constraint."""
        constraint = AlignmentConstraint(
            constraint_id=str(uuid.uuid4()),
            name=name,
            bounds=bounds,
            critical=critical,
            description=description,
        )
        self._constraints.append(constraint)
        return constraint
    
    def create_bound(
        self,
        dimension: AlignmentDimension,
        reference: str,
        min_similarity: float = 0.8,
    ) -> AlignmentBound:
        """Create an alignment bound."""
        return AlignmentBound(
            bound_id=str(uuid.uuid4()),
            dimension=dimension,
            reference=reference,
            min_similarity=min_similarity,
        )
    
    def update_alignment(
        self,
        dimension: AlignmentDimension,
        similarity: float,
    ) -> None:
        """Update alignment score for a dimension."""
        self._dimension_scores[dimension] = max(0.0, min(1.0, similarity))
    
    def check(self) -> tuple:
        """Check all alignment constraints. Returns (aligned, guards)."""
        guards = []
        is_aligned = True
        
        for constraint in self._constraints:
            for bound in constraint.bounds:
                current = self._dimension_scores.get(bound.dimension, 1.0)
                bound.current_similarity = current
                
                if current < bound.min_similarity:
                    drift = bound.min_similarity - current
                    correction = self._determine_correction(bound.dimension, drift)
                    
                    guard = AlignmentGuard(
                        guard_id=str(uuid.uuid4()),
                        constraint=constraint,
                        bound_violated=bound,
                        drift_amount=drift,
                        correction_needed=correction,
                    )
                    guards.append(guard)
                    self._guards.append(guard)
                    
                    if constraint.critical:
                        is_aligned = False
        
        return is_aligned, guards
    
    def _determine_correction(
        self,
        dimension: AlignmentDimension,
        drift: float,
    ) -> str:
        """Determine correction action."""
        corrections = {
            AlignmentDimension.GOAL: "Re-anchor to original goals",
            AlignmentDimension.VALUE: "Reinforce core values",
            AlignmentDimension.BEHAVIOR: "Adjust behavioral patterns",
            AlignmentDimension.INTENT: "Clarify intent mapping",
            AlignmentDimension.OUTPUT: "Recalibrate output filters",
        }
        
        base = corrections.get(dimension, "Review and correct")
        
        if drift > 0.3:
            return f"URGENT: {base}"
        elif drift > 0.1:
            return base
        return f"Minor: {base}"
    
    def get_alignment_status(self, dimension: AlignmentDimension) -> AlignmentStatus:
        """Get alignment status for a dimension."""
        score = self._dimension_scores.get(dimension, 1.0)
        
        if score >= 0.9:
            return AlignmentStatus.ALIGNED
        elif score >= 0.7:
            return AlignmentStatus.DRIFTING
        elif score > 0:
            return AlignmentStatus.MISALIGNED
        return AlignmentStatus.UNKNOWN
    
    def get_overall_alignment(self) -> float:
        """Get overall alignment score."""
        if not self._dimension_scores:
            return 1.0
        return sum(self._dimension_scores.values()) / len(self._dimension_scores)
    
    def get_drift_report(self) -> Dict[str, Any]:
        """Get alignment drift report."""
        drifts = []
        
        for dimension, score in self._dimension_scores.items():
            if score < 1.0:
                drifts.append({
                    "dimension": dimension.value,
                    "current_score": score,
                    "drift": 1.0 - score,
                    "status": self.get_alignment_status(dimension).value,
                })
        
        drifts.sort(key=lambda x: x["drift"], reverse=True)
        
        return {
            "overall_alignment": self.get_overall_alignment(),
            "drifting_dimensions": len([d for d in drifts if d["drift"] > 0.1]),
            "drifts": drifts,
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get alignment constraint statistics."""
        by_dimension = {}
        for g in self._guards:
            dim = g.bound_violated.dimension.value
            by_dimension[dim] = by_dimension.get(dim, 0) + 1
        
        return {
            "total_constraints": len(self._constraints),
            "critical_constraints": sum(1 for c in self._constraints if c.critical),
            "total_guards": len(self._guards),
            "references_set": len(self._references),
            "overall_alignment": self.get_overall_alignment(),
            "dimension_scores": {d.value: s for d, s in self._dimension_scores.items()},
            "by_dimension": by_dimension,
        }
