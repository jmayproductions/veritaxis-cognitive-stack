"""
Sequent Calculus
================

Structures for Gentzen-style sequent reasoning.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Iterable, List, Optional, Sequence, Tuple


@dataclass
class Sequent:
    """Representation Γ ⊢ Δ of formulas on each side."""

    antecedent: Tuple[str, ...] = field(default_factory=tuple)
    succedent: Tuple[str, ...] = field(default_factory=tuple)

    def is_axiom(self) -> bool:
        """Check identity axiom Γ, A ⊢ A, Δ."""
        return any(formula in self.succedent for formula in self.antecedent)

    def weaken_left(self, formula: str) -> "Sequent":
        """Add a formula to the antecedent."""
        return Sequent(self.antecedent + (formula,), self.succedent)

    def weaken_right(self, formula: str) -> "Sequent":
        """Add a formula to the succedent."""
        return Sequent(self.antecedent, self.succedent + (formula,))

    def contract_left(self) -> "Sequent":
        """Remove duplicates on the left."""
        return Sequent(tuple(dict.fromkeys(self.antecedent)), self.succedent)

    def contract_right(self) -> "Sequent":
        """Remove duplicates on the right."""
        return Sequent(self.antecedent, tuple(dict.fromkeys(self.succedent)))


@dataclass
class SequentRule:
    """Base inference rule Γ ⊢ Δ ← premises."""

    name: str
    premises: int
    apply: Callable[[Sequence[Sequent]], Sequent]

    def derive(self, sequents: Sequence[Sequent]) -> Optional[Sequent]:
        """Run the rule if arity matches."""
        if len(sequents) != self.premises:
            return None
        return self.apply(sequents)


@dataclass
class StructuralRule(SequentRule):
    """Structural rule with classification."""

    kind: str = "structural"


@dataclass
class LogicalRule(SequentRule):
    """Logical connective rule."""

    connective: str = ""


class CutEliminationProcedure:
    """Simplified cut elimination transformation."""

    def rewrite(self, proof: List[Sequent]) -> List[Sequent]:
        """Remove duplicate intermediate sequents."""
        seen = set()
        optimized: List[Sequent] = []
        for sequent in proof:
            key = (sequent.antecedent, sequent.succedent)
            if key not in seen:
                optimized.append(sequent)
                seen.add(key)
        return optimized

    def eliminate_cut(self, left: Sequent, right: Sequent, cut_formula: str) -> Tuple[Sequent, Sequent]:
        """Perform a schematic cut elimination step."""
        new_left = Sequent(tuple(f for f in left.antecedent if f != cut_formula), left.succedent)
        new_right = Sequent(right.antecedent, tuple(f for f in right.succedent if f != cut_formula))
        return new_left, new_right


class SequentProofSearch:
    """Depth-limited backward proof search."""

    def __init__(self, rules: Iterable[SequentRule]):
        self.rules = list(rules)

    def prove(self, goal: Sequent, max_depth: int = 3) -> Optional[List[Sequent]]:
        """Search for derivation returning list of sequents if successful."""
        agenda = [(goal, [], 0)]
        while agenda:
            current, history, depth = agenda.pop()
            if current.is_axiom():
                return history + [current]
            if depth >= max_depth:
                continue
            for rule in self.rules:
                premises = self._guess_premises(current, rule)
                if premises is None:
                    continue
                agenda.append((premises[-1], history + premises[:-1], depth + 1))
        return None

    def _guess_premises(self, goal: Sequent, rule: SequentRule) -> Optional[List[Sequent]]:
        """Generate schematic premises for simple rules."""
        if rule.premises == 1 and isinstance(rule, StructuralRule):
            weakened = goal.weaken_left("⊤") if rule.name == "weakening" else goal.contract_left()
            return [weakened, goal]
        if rule.premises == 2 and isinstance(rule, LogicalRule) and rule.connective == "∧":
            left = Sequent(goal.antecedent, goal.succedent + ("A",))
            right = Sequent(goal.antecedent, goal.succedent + ("B",))
            return [left, right, goal]
        return None
