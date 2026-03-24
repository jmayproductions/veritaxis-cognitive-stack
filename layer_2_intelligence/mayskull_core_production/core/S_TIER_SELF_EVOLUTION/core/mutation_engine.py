# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Mutation Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid
import random


class MutationType(str, Enum):
    """Types of mutations."""
    PARAMETER = "parameter"        # Change configuration parameters
    STRUCTURAL = "structural"      # Change component structure
    BEHAVIORAL = "behavioral"      # Change behavior logic
    COMPOSITIONAL = "compositional"  # Change component composition
    ALGORITHMIC = "algorithmic"    # Change algorithms


class MutationScope(str, Enum):
    """Scope of mutations."""
    LOCAL = "local"        # Single component
    MODULE = "module"      # Module level
    SUBSYSTEM = "subsystem"  # Subsystem level
    SYSTEM = "system"      # System-wide


class MutationOutcome(str, Enum):
    """Possible mutation outcomes."""
    BENEFICIAL = "beneficial"
    NEUTRAL = "neutral"
    DETRIMENTAL = "detrimental"
    LETHAL = "lethal"


@dataclass
class Mutation:
    """A mutation to the system."""
    mutation_id: str
    mutation_type: MutationType
    scope: MutationScope
    target: str
    original_value: Any
    mutated_value: Any
    magnitude: float
    created_at: datetime = field(default_factory=datetime.now)
    applied_at: Optional[datetime] = None
    outcome: Optional[MutationOutcome] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MutationCandidate:
    """A candidate for mutation."""
    candidate_id: str
    target: str
    mutation_type: MutationType
    scope: MutationScope
    fitness_before: float
    expected_fitness: float
    probability: float
    metadata: Dict[str, Any] = field(default_factory=dict)


class MutationEngine:
    """
    Engine for controlled system mutations.
    
    Mutations are:
    - Bounded by governance policies
    - Evaluated before application
    - Reversible when possible
    - Tracked and monitored
    """
    
    def __init__(
        self,
        mutation_rate: float = 0.1,
        max_magnitude: float = 0.5,
    ):
        self._mutation_rate = min(max(mutation_rate, 0.0), 1.0)
        self._max_magnitude = min(max(max_magnitude, 0.0), 1.0)
        self._mutations: Dict[str, Mutation] = {}
        self._candidates: Dict[str, MutationCandidate] = {}
        self._mutation_history: List[Mutation] = []
        self._blocked_targets: set = set()
        self._mutation_count = 0
        self._beneficial_count = 0
    
    def generate_candidate(
        self,
        target: str,
        mutation_type: MutationType,
        scope: MutationScope,
        current_fitness: float,
    ) -> MutationCandidate:
        """Generate a mutation candidate."""
        # Estimate expected fitness change
        expected_change = random.uniform(-0.2, 0.3) * self._max_magnitude
        expected_fitness = current_fitness + expected_change
        
        candidate = MutationCandidate(
            candidate_id=str(uuid.uuid4()),
            target=target,
            mutation_type=mutation_type,
            scope=scope,
            fitness_before=current_fitness,
            expected_fitness=min(max(expected_fitness, 0.0), 1.0),
            probability=self._calculate_probability(mutation_type, scope),
        )
        
        self._candidates[candidate.candidate_id] = candidate
        return candidate
    
    def _calculate_probability(
        self,
        mutation_type: MutationType,
        scope: MutationScope,
    ) -> float:
        """Calculate mutation probability."""
        # Base probability from mutation rate
        prob = self._mutation_rate
        
        # Adjust by type (structural/behavioral more risky)
        type_factor = {
            MutationType.PARAMETER: 1.0,
            MutationType.STRUCTURAL: 0.5,
            MutationType.BEHAVIORAL: 0.6,
            MutationType.COMPOSITIONAL: 0.4,
            MutationType.ALGORITHMIC: 0.3,
        }.get(mutation_type, 0.5)
        
        # Adjust by scope (larger scope = lower probability)
        scope_factor = {
            MutationScope.LOCAL: 1.0,
            MutationScope.MODULE: 0.7,
            MutationScope.SUBSYSTEM: 0.4,
            MutationScope.SYSTEM: 0.2,
        }.get(scope, 0.5)
        
        return prob * type_factor * scope_factor
    
    def create_mutation(
        self,
        candidate_id: str,
        original_value: Any,
        mutated_value: Any,
    ) -> Optional[Mutation]:
        """Create a mutation from a candidate."""
        if candidate_id not in self._candidates:
            return None
        
        candidate = self._candidates[candidate_id]
        
        # Check if target is blocked
        if candidate.target in self._blocked_targets:
            return None
        
        # Calculate magnitude
        if isinstance(original_value, (int, float)) and isinstance(mutated_value, (int, float)):
            if original_value != 0:
                magnitude = abs(mutated_value - original_value) / abs(original_value)
            else:
                magnitude = abs(mutated_value)
        else:
            magnitude = 0.5
        
        # Enforce max magnitude
        magnitude = min(magnitude, self._max_magnitude)
        
        mutation = Mutation(
            mutation_id=str(uuid.uuid4()),
            mutation_type=candidate.mutation_type,
            scope=candidate.scope,
            target=candidate.target,
            original_value=original_value,
            mutated_value=mutated_value,
            magnitude=magnitude,
        )
        
        self._mutations[mutation.mutation_id] = mutation
        return mutation
    
    def apply_mutation(
        self,
        mutation_id: str,
        apply_func: Optional[Callable[[Any], bool]] = None,
    ) -> bool:
        """Apply a mutation to the system."""
        if mutation_id not in self._mutations:
            return False
        
        mutation = self._mutations[mutation_id]
        
        if apply_func:
            success = apply_func(mutation.mutated_value)
        else:
            success = True
        
        if success:
            mutation.applied_at = datetime.now()
            self._mutation_history.append(mutation)
            self._mutation_count += 1
        
        return success
    
    def evaluate_mutation(
        self,
        mutation_id: str,
        fitness_after: float,
    ) -> MutationOutcome:
        """Evaluate a mutation's outcome."""
        if mutation_id not in self._mutations:
            return MutationOutcome.NEUTRAL
        
        mutation = self._mutations[mutation_id]
        
        # Get candidate to compare fitness
        candidate = None
        for c in self._candidates.values():
            if c.target == mutation.target:
                candidate = c
                break
        
        if not candidate:
            mutation.outcome = MutationOutcome.NEUTRAL
            return MutationOutcome.NEUTRAL
        
        fitness_change = fitness_after - candidate.fitness_before
        
        if fitness_change > 0.1:
            outcome = MutationOutcome.BENEFICIAL
            self._beneficial_count += 1
        elif fitness_change > -0.05:
            outcome = MutationOutcome.NEUTRAL
        elif fitness_change > -0.3:
            outcome = MutationOutcome.DETRIMENTAL
        else:
            outcome = MutationOutcome.LETHAL
        
        mutation.outcome = outcome
        return outcome
    
    def revert_mutation(
        self,
        mutation_id: str,
        revert_func: Optional[Callable[[Any], bool]] = None,
    ) -> bool:
        """Revert a mutation."""
        if mutation_id not in self._mutations:
            return False
        
        mutation = self._mutations[mutation_id]
        
        if revert_func:
            success = revert_func(mutation.original_value)
        else:
            success = True
        
        if success:
            mutation.metadata["reverted"] = True
            mutation.metadata["reverted_at"] = datetime.now().isoformat()
        
        return success
    
    def block_target(self, target: str) -> None:
        """Block a target from mutation."""
        self._blocked_targets.add(target)
    
    def unblock_target(self, target: str) -> None:
        """Unblock a target for mutation."""
        self._blocked_targets.discard(target)
    
    def set_mutation_rate(self, rate: float) -> None:
        """Set the mutation rate."""
        self._mutation_rate = min(max(rate, 0.0), 1.0)
    
    def set_max_magnitude(self, magnitude: float) -> None:
        """Set maximum mutation magnitude."""
        self._max_magnitude = min(max(magnitude, 0.0), 1.0)
    
    def get_mutation_history(
        self,
        outcome: Optional[MutationOutcome] = None,
    ) -> List[Mutation]:
        """Get mutation history."""
        if outcome:
            return [m for m in self._mutation_history if m.outcome == outcome]
        return list(self._mutation_history)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get mutation statistics."""
        by_type = {}
        by_outcome = {}
        
        for m in self._mutation_history:
            by_type[m.mutation_type.value] = by_type.get(m.mutation_type.value, 0) + 1
            if m.outcome:
                by_outcome[m.outcome.value] = by_outcome.get(m.outcome.value, 0) + 1
        
        return {
            "total_candidates": len(self._candidates),
            "total_mutations": len(self._mutations),
            "applied_mutations": self._mutation_count,
            "beneficial_mutations": self._beneficial_count,
            "mutation_rate": self._mutation_rate,
            "max_magnitude": self._max_magnitude,
            "blocked_targets": len(self._blocked_targets),
            "by_type": by_type,
            "by_outcome": by_outcome,
        }
