"""
Natural Deduction
=================

Rule schemas and normalization procedures for natural deduction.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class IntroductionRule:
    """Introduction rule for a connective."""

    name: str
    connective: str
    discharged_assumptions: int


@dataclass
class EliminationRule:
    """Elimination rule for a connective."""

    name: str
    connective: str
    requires_major: bool = True


@dataclass
class NaturalDeductionSystem:
    """Natural deduction system capturing rule schemata."""

    name: str
    introduction_rules: List[IntroductionRule] = field(default_factory=list)
    elimination_rules: List[EliminationRule] = field(default_factory=list)

    def add_introduction(self, rule: IntroductionRule) -> None:
        """Register an introduction rule."""
        self.introduction_rules.append(rule)

    def add_elimination(self, rule: EliminationRule) -> None:
        """Register an elimination rule."""
        self.elimination_rules.append(rule)

    def find_introduction(self, connective: str) -> List[IntroductionRule]:
        """Return introduction rules for the connective."""
        return [rule for rule in self.introduction_rules if rule.connective == connective]

    def find_elimination(self, connective: str) -> List[EliminationRule]:
        """Return elimination rules for the connective."""
        return [rule for rule in self.elimination_rules if rule.connective == connective]


@dataclass
class ProofLine:
    """Line in a natural deduction proof."""

    label: str
    formula: str
    justification: str
    dependencies: List[str] = field(default_factory=list)


@dataclass
class NaturalDeductionProof:
    """Proof with dependency bookkeeping."""

    system: NaturalDeductionSystem
    lines: Dict[str, ProofLine] = field(default_factory=dict)

    def introduce_assumption(self, formula: str) -> ProofLine:
        """Add an assumption line."""
        label = self._new_label()
        line = ProofLine(label=label, formula=formula, justification="assumption")
        self.lines[label] = line
        return line

    def add_line(
        self,
        formula: str,
        justification: str,
        dependencies: Optional[List[str]] = None,
    ) -> ProofLine:
        """Add a derived line."""
        label = self._new_label()
        line = ProofLine(
            label=label,
            formula=formula,
            justification=justification,
            dependencies=dependencies or [],
        )
        self.lines[label] = line
        return line

    def discharge(self, target_label: str) -> None:
        """Mark an assumption as discharged."""
        line = self.lines.get(target_label)
        if line:
            line.justification = "discharged"

    def _new_label(self) -> str:
        return f"n{len(self.lines) + 1}"


class AssumptionDischarge:
    """Utility tracking open assumptions."""

    def __init__(self) -> None:
        self.open_assumptions: List[str] = []

    def push(self, label: str) -> None:
        self.open_assumptions.append(label)

    def pop(self, count: int = 1) -> List[str]:
        discharged = self.open_assumptions[-count:]
        self.open_assumptions = self.open_assumptions[:-count]
        return discharged

    def current(self) -> List[str]:
        return list(self.open_assumptions)


class NormalizationStrategy:
    """Normal form conversion using Prawitz reduction patterns."""

    def __init__(self, proof: NaturalDeductionProof) -> None:
        self.proof = proof

    def eliminate_detours(self) -> None:
        """Replace introduction followed immediately by elimination."""
        for line in list(self.proof.lines.values()):
            if line.justification == "elim" and line.dependencies:
                major = self.proof.lines.get(line.dependencies[0])
                if major and major.justification == "intro":
                    line.justification = "normalized"

    def normalize(self) -> None:
        """Apply normalization routine."""
        self.eliminate_detours()
        for line in self.proof.lines.values():
            if line.justification == "assumption":
                line.dependencies = []
