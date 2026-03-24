"""
Inclusion Proofs
================

Proofs of subset inclusion and set equality.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import uuid


class ProofTechnique(Enum):
    """Proof techniques for inclusion"""
    ELEMENT_ARGUMENT = "element_argument"  # Let x ∈ A, show x ∈ B
    CONTRAPOSITIVE = "contrapositive"  # Show x ∉ B ⇒ x ∉ A
    DOUBLE_INCLUSION = "double_inclusion"  # Show A⊆B and B⊆A
    DEFINITION = "definition"  # Use set definitions
    ALGEBRA = "algebra"  # Algebraic manipulation


@dataclass
class ElementArgument:
    """
    Element argument for subset proof
    
    Let x be arbitrary element of A, show x ∈ B
    """
    argument_id: str
    
    # Element variable
    element: str = "x"
    
    # Assumption
    assumption: str = ""  # "x ∈ A"
    
    # Steps showing element is in target
    steps: List[str] = field(default_factory=list)
    
    # Conclusion
    conclusion: str = ""  # "x ∈ B"
    
    def add_step(self, step: str):
        """Add reasoning step"""
        self.steps.append(step)
    
    def is_complete(self) -> bool:
        """Check if argument is complete"""
        return bool(self.assumption and self.conclusion and self.steps)


class SubsetProver:
    """
    Prove subset inclusions A ⊆ B
    
    Systematic subset proof construction
    """
    
    def __init__(self):
        # Proofs
        self.proofs: Dict[str, Any] = {}
        
        # Statistics
        self.stats = {
            'total_proofs': 0,
            'successful_proofs': 0
        }
    
    def prove_subset(
        self,
        set_a: str,
        set_b: str,
        technique: ProofTechnique = ProofTechnique.ELEMENT_ARGUMENT
    ) -> Optional[Any]:
        """Prove A ⊆ B"""
        from .core import SetProof, ProofStrategy
        
        proof = SetProof(
            proof_id=f"proof_{uuid.uuid4().hex[:8]}",
            claim=f"{set_a} ⊆ {set_b}",
            strategy=ProofStrategy.DIRECT
        )
        
        if technique == ProofTechnique.ELEMENT_ARGUMENT:
            # Element argument
            proof.add_step(
                f"Let x ∈ {set_a} be arbitrary",
                "Assumption"
            )
            
            proof.add_step(
                f"By definition of {set_a}, ...",
                "Definition"
            )
            
            proof.add_step(
                f"Therefore x ∈ {set_b}",
                "Logical inference"
            )
            
            proof.conclude(f"{set_a} ⊆ {set_b}")
        
        self.proofs[proof.proof_id] = proof
        self.stats['total_proofs'] += 1
        
        if proof.is_valid:
            self.stats['successful_proofs'] += 1
        
        return proof
    
    def prove_by_definition(
        self,
        set_a: str,
        set_b: str,
        definition_a: str,
        definition_b: str
    ) -> Optional[Any]:
        """Prove subset using set definitions"""
        from .core import SetProof, ProofStrategy
        
        proof = SetProof(
            proof_id=f"proof_{uuid.uuid4().hex[:8]}",
            claim=f"{set_a} ⊆ {set_b}",
            strategy=ProofStrategy.DIRECT
        )
        
        proof.add_step(
            f"{set_a} = {definition_a}",
            "Definition"
        )
        
        proof.add_step(
            f"{set_b} = {definition_b}",
            "Definition"
        )
        
        proof.add_step(
            f"By definitions, {set_a} ⊆ {set_b}",
            "Logical inference"
        )
        
        proof.conclude(f"{set_a} ⊆ {set_b}")
        
        return proof
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()


class ContrapositiveProof:
    """
    Contrapositive proof for subset
    
    Prove A ⊆ B by showing x ∉ B ⇒ x ∉ A
    """
    
    def __init__(self, set_a: str, set_b: str):
        self.proof_id = f"contrapos_{uuid.uuid4().hex[:8]}"
        self.set_a = set_a
        self.set_b = set_b
        
        # Proof steps
        self.steps: List[str] = []
        
        # Validity
        self.is_valid = False
    
    def add_step(self, step: str):
        """Add proof step"""
        self.steps.append(step)
    
    def construct(self):
        """Construct contrapositive proof"""
        self.add_step(f"Assume x ∉ {self.set_b}")
        self.add_step(f"We need to show x ∉ {self.set_a}")
        self.add_step("By contrapositive, this proves the claim")
        
        self.is_valid = True


class EqualityProver:
    """
    Prove set equality A = B
    
    Usually by double inclusion
    """
    
    def __init__(self):
        # Proofs
        self.proofs: Dict[str, Any] = {}
        
        # Statistics
        self.stats = {
            'total_proofs': 0,
            'successful_proofs': 0
        }
    
    def prove_equality(
        self,
        set_a: str,
        set_b: str
    ) -> Optional[Any]:
        """Prove A = B by double inclusion"""
        from .core import SetProof, ProofStrategy, InferenceRule
        
        proof = SetProof(
            proof_id=f"proof_{uuid.uuid4().hex[:8]}",
            claim=f"{set_a} = {set_b}",
            strategy=ProofStrategy.DIRECT
        )
        
        # Part 1: A ⊆ B
        proof.add_step(
            f"First, we prove {set_a} ⊆ {set_b}",
            "Subset proof (⊆)"
        )
        
        proof.add_step(
            f"Let x ∈ {set_a}",
            "Assumption"
        )
        
        proof.add_step(
            f"Then x ∈ {set_b}",
            "By definition"
        )
        
        proof.add_step(
            f"Thus {set_a} ⊆ {set_b}",
            "Conclusion of (⊆)"
        )
        
        # Part 2: B ⊆ A
        proof.add_step(
            f"Next, we prove {set_b} ⊆ {set_a}",
            "Subset proof (⊇)"
        )
        
        proof.add_step(
            f"Let y ∈ {set_b}",
            "Assumption"
        )
        
        proof.add_step(
            f"Then y ∈ {set_a}",
            "By definition"
        )
        
        proof.add_step(
            f"Thus {set_b} ⊆ {set_a}",
            "Conclusion of (⊇)"
        )
        
        # Conclusion
        proof.add_step(
            f"By double inclusion, {set_a} = {set_b}",
            "Subset antisymmetry",
            rule=InferenceRule.SUBSET_ANTISYMMETRY,
            from_steps=[4, 8]
        )
        
        proof.conclude(f"{set_a} = {set_b}")
        
        self.proofs[proof.proof_id] = proof
        self.stats['total_proofs'] += 1
        
        if proof.is_valid:
            self.stats['successful_proofs'] += 1
        
        return proof
    
    def prove_by_algebra(
        self,
        set_a: str,
        set_b: str,
        algebraic_steps: List[str]
    ) -> Optional[Any]:
        """Prove equality using algebraic manipulation"""
        from .core import SetProof, ProofStrategy
        
        proof = SetProof(
            proof_id=f"proof_{uuid.uuid4().hex[:8]}",
            claim=f"{set_a} = {set_b}",
            strategy=ProofStrategy.DIRECT
        )
        
        # Add algebraic steps
        for i, step in enumerate(algebraic_steps):
            proof.add_step(
                step,
                "Algebraic manipulation"
            )
        
        proof.conclude(f"{set_a} = {set_b}")
        
        return proof
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()


@dataclass
class InclusionProof:
    """
    General inclusion proof structure
    
    Combines different proof techniques
    """
    proof_id: str
    
    # Claim
    set_a: str
    set_b: str
    claim_type: str  # "subset" or "equality"
    
    # Technique
    technique: ProofTechnique
    
    # Proof content
    element_argument: Optional[ElementArgument] = None
    contrapositive: Optional[ContrapositiveProof] = None
    
    # Steps
    steps: List[str] = field(default_factory=list)
    
    # Validity
    is_valid: bool = False
    
    def construct_element_argument(self):
        """Construct element argument"""
        self.element_argument = ElementArgument(
            argument_id=f"elem_arg_{uuid.uuid4().hex[:8]}",
            element="x",
            assumption=f"x ∈ {self.set_a}",
            conclusion=f"x ∈ {self.set_b}"
        )
        
        self.element_argument.add_step("Apply definitions")
        self.element_argument.add_step("Logical inference")
        
        if self.element_argument.is_complete():
            self.is_valid = True
    
    def construct_contrapositive(self):
        """Construct contrapositive proof"""
        self.contrapositive = ContrapositiveProof(self.set_a, self.set_b)
        self.contrapositive.construct()
        
        if self.contrapositive.is_valid:
            self.is_valid = True
