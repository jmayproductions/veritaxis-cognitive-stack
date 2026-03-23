"""
Core Proof Theory Structures
============================

Foundational proof-theoretic representations and validation utilities.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Sequence
import uuid


@dataclass
class AxiomSchema:
    """Template describing an axiom schema."""

    name: str
    pattern: str
    side_conditions: List[str] = field(default_factory=list)

    def instantiate(self, substitution: Dict[str, str]) -> str:
        """Instantiate the schema using a variable substitution."""
        instance = self.pattern
        for variable, formula in substitution.items():
            instance = instance.replace(variable, formula)
        return instance


@dataclass
class InferenceRule:
    """Inference rule with premises and conclusion generator."""

    name: str
    arity: int
    apply: Callable[[Sequence[str]], str]
    admissible: bool = True

    def derive(self, premises: Sequence[str]) -> Optional[str]:
        """Apply the rule if enough premises are supplied."""
        if len(premises) != self.arity:
            return None
        return self.apply(premises)


@dataclass
class ProofSystem:
    """Collection of axioms and inference rules."""

    name: str
    axioms: List[AxiomSchema] = field(default_factory=list)
    rules: List[InferenceRule] = field(default_factory=list)
    is_sound: bool = True
    is_complete: bool = False

    def register_axiom(self, schema: AxiomSchema) -> None:
        """Add an axiom schema to the system."""
        self.axioms.append(schema)

    def register_rule(self, rule: InferenceRule) -> None:
        """Add an inference rule to the system."""
        self.rules.append(rule)

    def find_rule(self, name: str) -> Optional[InferenceRule]:
        """Locate a rule by name."""
        for rule in self.rules:
            if rule.name == name:
                return rule
        return None


@dataclass
class DerivationStep:
    """Single step in a derivation."""

    line_id: str
    formula: str
    justification: str
    premises: List[str] = field(default_factory=list)


@dataclass
class Derivation:
    """Structured derivation consisting of labeled steps."""

    derivation_id: str
    system: ProofSystem
    steps: Dict[str, DerivationStep] = field(default_factory=dict)

    def add_step(
        self,
        formula: str,
        justification: str,
        premises: Optional[List[str]] = None,
    ) -> DerivationStep:
        """Append a new step to the derivation."""
        line_id = f"l{len(self.steps) + 1}"
        step = DerivationStep(
            line_id=line_id,
            formula=formula,
            justification=justification,
            premises=premises or [],
        )
        self.steps[line_id] = step
        return step

    def get_formula(self, line_id: str) -> Optional[str]:
        """Retrieve the formula at a specific line."""
        step = self.steps.get(line_id)
        return step.formula if step else None


class ProofValidator:
    """Utility to check derivations against a proof system."""

    def __init__(self, system: ProofSystem):
        self.system = system

    def check_step(self, derivation: Derivation, step: DerivationStep) -> bool:
        """Verify that a step follows from the justification."""
        if step.justification == "axiom":
            return self._matches_axiom(step.formula)

        rule = self.system.find_rule(step.justification)
        if not rule:
            return False

        premises = [derivation.get_formula(pid) for pid in step.premises]
        if any(formula is None for formula in premises):
            return False

        conclusion = rule.derive([formula for formula in premises if formula is not None])
        return conclusion == step.formula

    def validate(self, derivation: Derivation) -> bool:
        """Check every step in order."""
        for line_number in sorted(derivation.steps.keys()):
            step = derivation.steps[line_number]
            if not self.check_step(derivation, step):
                return False
        return True

    def _matches_axiom(self, formula: str) -> bool:
        """Check whether a formula is instance of schema."""
        for schema in self.system.axioms:
            if schema.pattern == formula:
                return True
        return False


class ProofTheoryModule:
    """Service object orchestrating proof systems."""

    def __init__(self) -> None:
        self.module_id = f"proof_theory_{uuid.uuid4().hex[:8]}"
        self.systems: Dict[str, ProofSystem] = {}

    def register_system(self, system: ProofSystem) -> None:
        """Register a proof system by name."""
        self.systems[system.name] = system

    def get_system(self, name: str) -> Optional[ProofSystem]:
        """Retrieve a proof system."""
        return self.systems.get(name)

    def list_systems(self) -> List[str]:
        """Return names of registered systems."""
        return sorted(self.systems.keys())

    def new_derivation(self, system_name: str) -> Optional[Derivation]:
        """Create a blank derivation for a chosen system."""
        system = self.get_system(system_name)
        if not system:
            return None
        return Derivation(
            derivation_id=f"der_{uuid.uuid4().hex[:8]}",
            system=system,
        )
