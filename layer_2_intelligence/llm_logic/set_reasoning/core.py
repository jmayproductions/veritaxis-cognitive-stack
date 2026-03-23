"""
Core Set Reasoning
==================

Base structures for set-based reasoning.
"""

from typing import Dict, List, Optional, Any, Set as PySet
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import uuid


class ProofStrategy(Enum):
    """Proof strategies"""
    DIRECT = "direct"
    CONTRAPOSITIVE = "contrapositive"
    CONTRADICTION = "contradiction"
    INDUCTION = "induction"
    CASES = "cases"
    CONSTRUCTION = "construction"


class InferenceRule(Enum):
    """Set inference rules"""
    SUBSET_TRANSITIVITY = "subset_transitivity"  # A⊆B, B⊆C ⊢ A⊆C
    SUBSET_ANTISYMMETRY = "subset_antisymmetry"  # A⊆B, B⊆A ⊢ A=B
    ELEMENT_OF_UNION = "element_of_union"  # x∈A∪B ⊢ x∈A ∨ x∈B
    ELEMENT_OF_INTERSECTION = "element_of_intersection"  # x∈A∩B ⊢ x∈A ∧ x∈B
    DE_MORGAN = "de_morgan"  # (A∪B)' = A'∩B'
    DISTRIBUTIVE = "distributive"  # A∩(B∪C) = (A∩B)∪(A∩C)
    COMPLEMENT_LAW = "complement_law"  # A∪A' = U, A∩A' = ∅


@dataclass
class SetStatement:
    """Statement about sets"""
    statement_id: str
    
    # Statement content
    statement: str
    
    # Type of statement
    statement_type: str  # "subset", "equality", "membership", etc.
    
    # Involved sets
    sets: List[str] = field(default_factory=list)
    
    # Truth value
    is_true: Optional[bool] = None
    
    # Justification
    justification: str = ""


@dataclass
class ProofStep:
    """Single step in proof"""
    step_id: str
    step_number: int
    
    # Statement at this step
    statement: str
    
    # Justification
    justification: str
    
    # Rule used
    rule: Optional[InferenceRule] = None
    
    # Previous steps referenced
    from_steps: List[int] = field(default_factory=list)


@dataclass
class SetProof:
    """Proof involving sets"""
    proof_id: str
    
    # Claim being proved
    claim: str
    
    # Proof strategy
    strategy: ProofStrategy
    
    # Assumptions/hypotheses
    assumptions: List[str] = field(default_factory=list)
    
    # Proof steps
    steps: List[ProofStep] = field(default_factory=list)
    
    # Conclusion
    conclusion: str = ""
    
    # Validity
    is_valid: bool = False
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    
    def add_step(
        self,
        statement: str,
        justification: str,
        rule: Optional[InferenceRule] = None,
        from_steps: Optional[List[int]] = None
    ) -> ProofStep:
        """Add proof step"""
        step_number = len(self.steps) + 1
        
        step = ProofStep(
            step_id=f"step_{uuid.uuid4().hex[:8]}",
            step_number=step_number,
            statement=statement,
            justification=justification,
            rule=rule,
            from_steps=from_steps or []
        )
        
        self.steps.append(step)
        return step
    
    def conclude(self, conclusion: str):
        """Set conclusion"""
        self.conclusion = conclusion
        
        # Check if conclusion matches claim
        if conclusion == self.claim:
            self.is_valid = True


@dataclass
class SetClaim:
    """Claim about sets to be proved"""
    claim_id: str
    
    # Claim statement
    claim: str
    
    # Type
    claim_type: str  # "inclusion", "equality", "membership", etc.
    
    # Involved sets
    sets: List[str] = field(default_factory=list)
    
    # Proof (if proved)
    proof: Optional[SetProof] = None
    
    # Status
    is_proved: bool = False
    is_disproved: bool = False
    
    # Counterexample (if disproved)
    counterexample: Optional[str] = None


class SetReasoningModule:
    """
    Main set reasoning module
    
    Performs logical reasoning with sets
    """
    
    def __init__(self):
        # Statements
        self.statements: Dict[str, SetStatement] = {}
        
        # Claims
        self.claims: Dict[str, SetClaim] = {}
        
        # Proofs
        self.proofs: Dict[str, SetProof] = {}
        
        # Known facts
        self.facts: List[SetStatement] = []
        
        # Statistics
        self.stats = {
            'total_statements': 0,
            'total_claims': 0,
            'total_proofs': 0,
            'proved_claims': 0
        }
    
    def add_statement(
        self,
        statement: str,
        statement_type: str,
        sets: Optional[List[str]] = None,
        is_true: Optional[bool] = None
    ) -> SetStatement:
        """Add statement about sets"""
        stmt = SetStatement(
            statement_id=f"stmt_{uuid.uuid4().hex[:8]}",
            statement=statement,
            statement_type=statement_type,
            sets=sets or [],
            is_true=is_true
        )
        
        self.statements[stmt.statement_id] = stmt
        
        if is_true:
            self.facts.append(stmt)
        
        self.stats['total_statements'] += 1
        
        return stmt
    
    def add_claim(
        self,
        claim: str,
        claim_type: str,
        sets: Optional[List[str]] = None
    ) -> SetClaim:
        """Add claim to be proved"""
        claim_obj = SetClaim(
            claim_id=f"claim_{uuid.uuid4().hex[:8]}",
            claim=claim,
            claim_type=claim_type,
            sets=sets or []
        )
        
        self.claims[claim_obj.claim_id] = claim_obj
        self.stats['total_claims'] += 1
        
        return claim_obj
    
    def create_proof(
        self,
        claim: str,
        strategy: ProofStrategy = ProofStrategy.DIRECT
    ) -> SetProof:
        """Create new proof"""
        proof = SetProof(
            proof_id=f"proof_{uuid.uuid4().hex[:8]}",
            claim=claim,
            strategy=strategy
        )
        
        self.proofs[proof.proof_id] = proof
        self.stats['total_proofs'] += 1
        
        return proof
    
    def verify_inference(
        self,
        premises: List[SetStatement],
        conclusion: SetStatement,
        rule: InferenceRule
    ) -> bool:
        """Verify inference rule application"""
        if rule == InferenceRule.SUBSET_TRANSITIVITY:
            # A⊆B, B⊆C ⊢ A⊆C
            if len(premises) == 2:
                # Check pattern
                return True  # Placeholder
        
        elif rule == InferenceRule.SUBSET_ANTISYMMETRY:
            # A⊆B, B⊆A ⊢ A=B
            if len(premises) == 2:
                return True  # Placeholder
        
        return False
    
    def apply_inference_rule(
        self,
        rule: InferenceRule,
        premises: List[SetStatement]
    ) -> Optional[SetStatement]:
        """Apply inference rule to premises"""
        if rule == InferenceRule.SUBSET_TRANSITIVITY:
            if len(premises) >= 2:
                # Create conclusion
                conclusion = SetStatement(
                    statement_id=f"stmt_{uuid.uuid4().hex[:8]}",
                    statement="Transitive conclusion",
                    statement_type="subset",
                    is_true=True,
                    justification=f"By {rule.value}"
                )
                return conclusion
        
        return None
    
    def prove_by_direct(
        self,
        claim: SetClaim,
        assumptions: Optional[List[str]] = None
    ) -> Optional[SetProof]:
        """Attempt direct proof"""
        proof = self.create_proof(claim.claim, ProofStrategy.DIRECT)
        
        if assumptions:
            proof.assumptions = assumptions
        
        # Add steps (placeholder logic)
        proof.add_step(
            "Let x be arbitrary",
            "Assumption"
        )
        
        proof.add_step(
            "By definition...",
            "Definition"
        )
        
        proof.conclude(claim.claim)
        
        if proof.is_valid:
            claim.proof = proof
            claim.is_proved = True
            self.stats['proved_claims'] += 1
        
        return proof
    
    def prove_by_contrapositive(
        self,
        claim: SetClaim
    ) -> Optional[SetProof]:
        """Attempt contrapositive proof"""
        proof = self.create_proof(claim.claim, ProofStrategy.CONTRAPOSITIVE)
        
        proof.add_step(
            "Assume the negation of the conclusion",
            "Contrapositive"
        )
        
        proof.add_step(
            "Derive negation of hypothesis",
            "Logical inference"
        )
        
        proof.conclude(claim.claim)
        
        if proof.is_valid:
            claim.proof = proof
            claim.is_proved = True
            self.stats['proved_claims'] += 1
        
        return proof
    
    def find_counterexample(
        self,
        claim: SetClaim
    ) -> Optional[str]:
        """Try to find counterexample"""
        # Placeholder - would search for counterexample
        counterexample = None
        
        if counterexample:
            claim.counterexample = counterexample
            claim.is_disproved = True
        
        return counterexample
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get module statistics"""
        return self.stats.copy()
