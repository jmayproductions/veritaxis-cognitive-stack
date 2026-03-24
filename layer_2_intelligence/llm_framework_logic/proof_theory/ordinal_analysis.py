"""
Ordinal Analysis
================

Measure proof-theoretic strength using ordinal assignments.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class OrdinalNotation:
    """Tree-based ordinal notation."""

    symbol: str
    components: List["OrdinalNotation"] = field(default_factory=list)

    def to_string(self) -> str:
        if not self.components:
            return self.symbol
        inner = ", ".join(component.to_string() for component in self.components)
        return f"{self.symbol}({inner})"


class ProofOrdinal:
    """Assign ordinals to proof figures."""

    def __init__(self) -> None:
        self.assignments: Dict[str, OrdinalNotation] = {}

    def assign(self, proof_id: str, notation: OrdinalNotation) -> None:
        self.assignments[proof_id] = notation

    def compare(self, first_id: str, second_id: str) -> int:
        """Lexicographically compare two ordinal assignments."""
        first = self.assignments.get(first_id)
        second = self.assignments.get(second_id)
        if not first or not second:
            return 0
        return (first.to_string() > second.to_string()) - (first.to_string() < second.to_string())


class EpsilonZeroOrdinal:
    """Canonical representation of ε₀."""

    def notation(self) -> OrdinalNotation:
        return OrdinalNotation("ε", [OrdinalNotation("0")])

    def fundamental_sequence(self, index: int) -> OrdinalNotation:
        components = [OrdinalNotation("ω", [OrdinalNotation(str(i))]) for i in range(index + 1)]
        return OrdinalNotation("ψ", components)


class VeblenHierarchy:
    """Simple Veblen hierarchy builder."""

    def phi(self, alpha: int, beta: int) -> OrdinalNotation:
        alpha_notation = OrdinalNotation("α", [OrdinalNotation(str(alpha))])
        beta_notation = OrdinalNotation("β", [OrdinalNotation(str(beta))])
        return OrdinalNotation("φ", [alpha_notation, beta_notation])


class ConsistencyProof:
    """Sketch of ordinal-indexed consistency proofs."""

    def __init__(self, base_ordinal: OrdinalNotation) -> None:
        self.base_ordinal = base_ordinal
        self.reduction_steps: List[str] = []

    def add_step(self, description: str) -> None:
        self.reduction_steps.append(description)

    def is_monotone(self) -> bool:
        """Check monotonic decrease assumption heuristically."""
        return all(
            self.reduction_steps[i] >= self.reduction_steps[i + 1]
            for i in range(len(self.reduction_steps) - 1)
        )


class OrdinalMeasure:
    """Compute ordinal-based measures from derivations."""

    def measure(self, notations: List[OrdinalNotation]) -> int:
        return sum(len(notation.to_string()) for notation in notations)
