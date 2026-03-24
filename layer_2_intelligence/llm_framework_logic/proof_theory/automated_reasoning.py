"""
Automated Reasoning
===================

Basic proof search procedures and certificates.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple


@dataclass
class Clause:
    """Disjunctive clause for resolution."""

    literals: Set[str]

    def is_tautology(self) -> bool:
        return any(literal.startswith("¬") and literal[1:] in self.literals for literal in self.literals)

    def resolvents(self, other: "Clause") -> List["Clause"]:
        resolvents: List[Clause] = []
        for literal in self.literals:
            complement = literal[1:] if literal.startswith("¬") else f"¬{literal}"
            if complement in other.literals:
                new_literals = (self.literals | other.literals) - {literal, complement}
                resolvents.append(Clause(literals=new_literals))
        return resolvents


class ResolutionCalculus:
    """Resolution refutation engine."""

    def derive_empty(self, clauses: List[Clause], max_steps: int = 64) -> bool:
        agenda = clauses[:]
        for _ in range(max_steps):
            if any(not clause.literals for clause in agenda):
                return True
            new_resolvents: List[Clause] = []
            for i, first in enumerate(agenda):
                for second in agenda[i + 1 :]:
                    new_resolvents.extend(first.resolvents(second))
            new_resolvents = [clause for clause in new_resolvents if not clause.is_tautology()]
            if not new_resolvents:
                return False
            agenda.extend(new_resolvents)
        return False


class UnificationEngine:
    """First-order unification with a lightweight occurs check."""

    def unify(self, first: str, second: str, substitution: Optional[Dict[str, str]] = None) -> Optional[Dict[str, str]]:
        substitution = substitution or {}
        first = substitution.get(first, first)
        second = substitution.get(second, second)
        if first == second:
            return substitution
        if self._is_variable(first):
            return self._bind(first, second, substitution)
        if self._is_variable(second):
            return self._bind(second, first, substitution)

        symbol_first, args_first = self._decompose(first)
        symbol_second, args_second = self._decompose(second)
        if symbol_first != symbol_second or len(args_first) != len(args_second):
            return None

        for arg_first, arg_second in zip(args_first, args_second):
            substitution = self.unify(arg_first, arg_second, substitution)
            if substitution is None:
                return None
        return substitution

    def _is_variable(self, term: str) -> bool:
        return term.isalpha() and term.islower() and len(term) == 1

    def _bind(self, variable: str, term: str, substitution: Dict[str, str]) -> Optional[Dict[str, str]]:
        if variable in substitution:
            return self.unify(substitution[variable], term, substitution)
        if variable == term:
            return substitution
        if term.find(variable) != -1:
            return None
        substitution[variable] = term
        return substitution

    def _decompose(self, term: str) -> Tuple[str, List[str]]:
        if "(" not in term or not term.endswith(")"):
            return term, []
        symbol, args = term.split("(", 1)
        args = args[:-1]  # drop closing parenthesis
        return symbol, [arg.strip() for arg in args.split(",") if arg.strip()]


@dataclass
class TableauNode:
    formula: str
    children: List["TableauNode"] = field(default_factory=list)
    closed: bool = False


class TableauMethod:
    """Semantic tableau expansion for propositional logic."""

    def expand(self, node: TableauNode) -> None:
        if "∧" in node.formula:
            left, right = node.formula.split("∧", 1)
            node.children.append(TableauNode(left.strip()))
            node.children.append(TableauNode(right.strip()))
        elif "∨" in node.formula:
            left, right = node.formula.split("∨", 1)
            node.children.append(TableauNode(left.strip()))
            node.children.append(TableauNode(right.strip()))
        elif node.formula.startswith("¬¬"):
            node.children.append(TableauNode(node.formula[2:]))

    def close(self, node: TableauNode, assumptions: Set[str]) -> None:
        node.closed = node.formula in assumptions or f"¬{node.formula}" in assumptions


class SatisfiabilityProcedure:
    """DPLL-style satisfiability checking."""

    def dpll(self, clauses: List[Clause], assignment: Optional[Dict[str, bool]] = None) -> bool:
        assignment = assignment or {}
        if all(any((literal.startswith("¬") and not assignment.get(literal[1:], False)) or
                   (not literal.startswith("¬") and assignment.get(literal, False))
                   for literal in clause.literals) for clause in clauses):
            return True
        symbols = {literal.strip("¬") for clause in clauses for literal in clause.literals}
        unassigned = [symbol for symbol in symbols if symbol not in assignment]
        if not unassigned:
            return False
        symbol = unassigned[0]
        for value in (True, False):
            assignment[symbol] = value
            if self.dpll(clauses, assignment):
                return True
            assignment.pop(symbol)
        return False


@dataclass
class ProofCertificate:
    """Certificate summarizing automated reasoning run."""

    success: bool
    derived_clauses: int
    strategy: str
    annotations: Dict[str, str] = field(default_factory=dict)

    def explain(self) -> str:
        status = "success" if self.success else "failure"
        detail = ", ".join(f"{k}={v}" for k, v in self.annotations.items())
        return f"{self.strategy}: {status} after {self.derived_clauses} clauses ({detail})"
