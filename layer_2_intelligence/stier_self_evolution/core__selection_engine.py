# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Selection Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Tuple
import uuid
import random


class SelectionCriteria(str, Enum):
    """Criteria for selection."""
    FITNESS = "fitness"
    RELIABILITY = "reliability"
    EFFICIENCY = "efficiency"
    STABILITY = "stability"
    ADAPTABILITY = "adaptability"
    COMPOSITE = "composite"


class SelectionPressure(str, Enum):
    """Levels of selection pressure."""
    NONE = "none"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    EXTREME = "extreme"


class SelectionMethod(str, Enum):
    """Methods of selection."""
    TOURNAMENT = "tournament"
    ROULETTE = "roulette"
    RANK = "rank"
    TRUNCATION = "truncation"
    ELITIST = "elitist"


@dataclass
class Variant:
    """A system variant for selection."""
    variant_id: str
    name: str
    fitness: float
    scores: Dict[SelectionCriteria, float]
    generation: int
    parent_id: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    selected: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SelectionResult:
    """Result of a selection process."""
    result_id: str
    method: SelectionMethod
    pressure: SelectionPressure
    candidates: int
    selected: int
    selected_variants: List[str]
    selection_rate: float
    timestamp: datetime = field(default_factory=datetime.now)


class SelectionEngine:
    """
    Engine for selecting the best variants.
    
    Implements evolutionary selection to:
    - Prefer high-fitness variants
    - Maintain diversity
    - Apply controlled pressure
    - Preserve elite solutions
    """
    
    def __init__(
        self,
        default_method: SelectionMethod = SelectionMethod.TOURNAMENT,
        default_pressure: SelectionPressure = SelectionPressure.MODERATE,
    ):
        self._default_method = default_method
        self._default_pressure = default_pressure
        self._variants: Dict[str, Variant] = {}
        self._selection_history: List[SelectionResult] = []
        self._current_generation = 0
        self._elite_size = 2
        self._criteria_weights: Dict[SelectionCriteria, float] = {
            SelectionCriteria.FITNESS: 0.4,
            SelectionCriteria.RELIABILITY: 0.25,
            SelectionCriteria.EFFICIENCY: 0.15,
            SelectionCriteria.STABILITY: 0.15,
            SelectionCriteria.ADAPTABILITY: 0.05,
        }
    
    def register_variant(
        self,
        name: str,
        scores: Dict[SelectionCriteria, float],
        parent_id: Optional[str] = None,
    ) -> Variant:
        """Register a variant for selection."""
        # Calculate composite fitness
        fitness = self._calculate_fitness(scores)
        
        variant = Variant(
            variant_id=str(uuid.uuid4()),
            name=name,
            fitness=fitness,
            scores=scores,
            generation=self._current_generation,
            parent_id=parent_id,
        )
        
        self._variants[variant.variant_id] = variant
        return variant
    
    def _calculate_fitness(
        self,
        scores: Dict[SelectionCriteria, float],
    ) -> float:
        """Calculate composite fitness from scores."""
        total = 0.0
        weight_sum = 0.0
        
        for criteria, weight in self._criteria_weights.items():
            if criteria in scores:
                total += scores[criteria] * weight
                weight_sum += weight
        
        return total / weight_sum if weight_sum > 0 else 0.0
    
    def select(
        self,
        count: int,
        method: Optional[SelectionMethod] = None,
        pressure: Optional[SelectionPressure] = None,
        criteria: SelectionCriteria = SelectionCriteria.FITNESS,
    ) -> SelectionResult:
        """Select variants based on criteria."""
        method = method or self._default_method
        pressure = pressure or self._default_pressure
        
        candidates = list(self._variants.values())
        
        if not candidates:
            return SelectionResult(
                result_id=str(uuid.uuid4()),
                method=method,
                pressure=pressure,
                candidates=0,
                selected=0,
                selected_variants=[],
                selection_rate=0.0,
            )
        
        # Apply selection method
        if method == SelectionMethod.TOURNAMENT:
            selected = self._tournament_selection(candidates, count, pressure)
        elif method == SelectionMethod.ROULETTE:
            selected = self._roulette_selection(candidates, count)
        elif method == SelectionMethod.RANK:
            selected = self._rank_selection(candidates, count)
        elif method == SelectionMethod.TRUNCATION:
            selected = self._truncation_selection(candidates, count, pressure)
        elif method == SelectionMethod.ELITIST:
            selected = self._elitist_selection(candidates, count)
        else:
            selected = candidates[:count]
        
        # Mark as selected
        for variant in selected:
            variant.selected = True
        
        result = SelectionResult(
            result_id=str(uuid.uuid4()),
            method=method,
            pressure=pressure,
            candidates=len(candidates),
            selected=len(selected),
            selected_variants=[v.variant_id for v in selected],
            selection_rate=len(selected) / len(candidates) if candidates else 0.0,
        )
        
        self._selection_history.append(result)
        return result
    
    def _tournament_selection(
        self,
        candidates: List[Variant],
        count: int,
        pressure: SelectionPressure,
    ) -> List[Variant]:
        """Tournament selection."""
        tournament_size = {
            SelectionPressure.NONE: 2,
            SelectionPressure.LOW: 3,
            SelectionPressure.MODERATE: 5,
            SelectionPressure.HIGH: 7,
            SelectionPressure.EXTREME: 10,
        }.get(pressure, 5)
        
        selected = []
        
        for _ in range(min(count, len(candidates))):
            tournament = random.sample(candidates, min(tournament_size, len(candidates)))
            winner = max(tournament, key=lambda v: v.fitness)
            selected.append(winner)
        
        return selected
    
    def _roulette_selection(
        self,
        candidates: List[Variant],
        count: int,
    ) -> List[Variant]:
        """Fitness-proportionate roulette selection."""
        total_fitness = sum(v.fitness for v in candidates)
        
        if total_fitness == 0:
            return random.sample(candidates, min(count, len(candidates)))
        
        selected = []
        
        for _ in range(min(count, len(candidates))):
            pick = random.uniform(0, total_fitness)
            current = 0
            
            for variant in candidates:
                current += variant.fitness
                if current >= pick:
                    selected.append(variant)
                    break
        
        return selected
    
    def _rank_selection(
        self,
        candidates: List[Variant],
        count: int,
    ) -> List[Variant]:
        """Rank-based selection."""
        sorted_candidates = sorted(candidates, key=lambda v: v.fitness, reverse=True)
        
        # Assign ranks (higher rank = higher selection probability)
        n = len(sorted_candidates)
        rank_sum = n * (n + 1) / 2
        
        selected = []
        
        for _ in range(min(count, len(candidates))):
            pick = random.uniform(0, rank_sum)
            current = 0
            
            for i, variant in enumerate(sorted_candidates):
                rank = n - i  # Higher fitness = higher rank
                current += rank
                if current >= pick:
                    selected.append(variant)
                    break
        
        return selected
    
    def _truncation_selection(
        self,
        candidates: List[Variant],
        count: int,
        pressure: SelectionPressure,
    ) -> List[Variant]:
        """Truncation selection (top N%)."""
        truncation_rate = {
            SelectionPressure.NONE: 1.0,
            SelectionPressure.LOW: 0.7,
            SelectionPressure.MODERATE: 0.5,
            SelectionPressure.HIGH: 0.3,
            SelectionPressure.EXTREME: 0.1,
        }.get(pressure, 0.5)
        
        sorted_candidates = sorted(candidates, key=lambda v: v.fitness, reverse=True)
        cutoff = max(1, int(len(sorted_candidates) * truncation_rate))
        
        eligible = sorted_candidates[:cutoff]
        return eligible[:min(count, len(eligible))]
    
    def _elitist_selection(
        self,
        candidates: List[Variant],
        count: int,
    ) -> List[Variant]:
        """Elitist selection (preserve top performers)."""
        sorted_candidates = sorted(candidates, key=lambda v: v.fitness, reverse=True)
        
        # Always include elite
        elite = sorted_candidates[:min(self._elite_size, len(sorted_candidates))]
        remaining_count = count - len(elite)
        
        if remaining_count > 0:
            remaining = sorted_candidates[self._elite_size:]
            additional = random.sample(remaining, min(remaining_count, len(remaining)))
            return elite + additional
        
        return elite[:count]
    
    def advance_generation(self) -> int:
        """Advance to next generation."""
        self._current_generation += 1
        
        # Reset selection status
        for variant in self._variants.values():
            variant.selected = False
        
        return self._current_generation
    
    def prune_variants(
        self,
        keep_selected: bool = True,
        min_fitness: float = 0.0,
    ) -> int:
        """Prune low-performing variants."""
        to_remove = []
        
        for vid, variant in self._variants.items():
            if keep_selected and variant.selected:
                continue
            if variant.fitness < min_fitness:
                to_remove.append(vid)
        
        for vid in to_remove:
            del self._variants[vid]
        
        return len(to_remove)
    
    def set_criteria_weights(
        self,
        weights: Dict[SelectionCriteria, float],
    ) -> None:
        """Set criteria weights for composite fitness."""
        self._criteria_weights.update(weights)
    
    def set_elite_size(self, size: int) -> None:
        """Set elite preservation size."""
        self._elite_size = max(0, size)
    
    def get_top_variants(
        self,
        count: int = 10,
    ) -> List[Variant]:
        """Get top variants by fitness."""
        sorted_variants = sorted(
            self._variants.values(),
            key=lambda v: v.fitness,
            reverse=True,
        )
        return sorted_variants[:count]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get selection statistics."""
        if self._variants:
            fitness_values = [v.fitness for v in self._variants.values()]
            avg_fitness = sum(fitness_values) / len(fitness_values)
            max_fitness = max(fitness_values)
            min_fitness = min(fitness_values)
        else:
            avg_fitness = max_fitness = min_fitness = 0.0
        
        return {
            "total_variants": len(self._variants),
            "current_generation": self._current_generation,
            "selection_rounds": len(self._selection_history),
            "elite_size": self._elite_size,
            "avg_fitness": avg_fitness,
            "max_fitness": max_fitness,
            "min_fitness": min_fitness,
        }
