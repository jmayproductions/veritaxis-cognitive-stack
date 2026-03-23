"""
Proof Transformations
=====================

Normalization, cut elimination, and proof analytics.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional


@dataclass
class ProofRecord:
    """Light-weight proof representation for transformations."""

    steps: List[str]
    dependencies: Dict[int, List[int]] = field(default_factory=dict)

    def size(self) -> int:
        return len(self.steps)


class CutElimination:
    """Eliminate cut occurrences using a user-supplied strategy."""

    def __init__(self, reducer: Optional[Callable[[ProofRecord], ProofRecord]] = None) -> None:
        self.reducer = reducer or (lambda record: record)

    def remove_cuts(self, record: ProofRecord) -> ProofRecord:
        """Apply reducer and drop explicit cut markers."""
        optimized = self.reducer(record)
        filtered_steps = [step for step in optimized.steps if "cut" not in step.lower()]
        return ProofRecord(steps=filtered_steps, dependencies=optimized.dependencies)


class NormalizationTheorem:
    """Check normalization termination heuristically."""

    def __init__(self, max_iterations: int = 64) -> None:
        self.max_iterations = max_iterations

    def normalize(self, record: ProofRecord) -> ProofRecord:
        """Repeatedly rewrite until fixed point or bound exceeded."""
        current = record
        for _ in range(self.max_iterations):
            rewritten = self._beta_reduce(current)
            if rewritten.steps == current.steps:
                return current
            current = rewritten
        return current

    def _beta_reduce(self, record: ProofRecord) -> ProofRecord:
        rewritten = [step.replace("β", "") for step in record.steps]
        return ProofRecord(steps=rewritten, dependencies=record.dependencies)


class SubformulaProperty:
    """Verify the subformula property on a simple basis."""

    def holds(self, premise_formulas: List[str], conclusion: str) -> bool:
        """Check that conclusion only uses symbols present in premises."""
        symbols = {symbol for formula in premise_formulas for symbol in formula if symbol.isalpha()}
        return all(character in symbols or not character.isalpha() for character in conclusion)


class ProofCompression:
    """Compress proofs by merging identical sub-derivations."""

    def compress(self, record: ProofRecord) -> ProofRecord:
        seen: Dict[str, int] = {}
        new_steps: List[str] = []
        for step in record.steps:
            if step not in seen:
                seen[step] = len(new_steps)
                new_steps.append(step)
        remap = {index: seen.get(record.steps[index], index) for index in range(len(record.steps))}
        remapped_dependencies: Dict[int, List[int]] = {}
        for index, deps in record.dependencies.items():
            remapped_dependencies[remap.get(index, index)] = [remap.get(dep, dep) for dep in deps]
        return ProofRecord(steps=new_steps, dependencies=remapped_dependencies)


class ProofEquivalence:
    """Compare proof objects up to permutation of independent steps."""

    def equivalent(self, first: ProofRecord, second: ProofRecord) -> bool:
        return sorted(first.steps) == sorted(second.steps)


class ProofMetric:
    """Collect quantitative metrics of a proof."""

    def analyze(self, record: ProofRecord) -> Dict[str, int]:
        applications = sum(1 for step in record.steps if "→" in step)
        depth = max((len(deps) for deps in record.dependencies.values()), default=0)
        return {
            "length": record.size(),
            "implications": applications,
            "dependency_depth": depth,
        }
