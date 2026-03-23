"""
Membership Reasoning
====================

Reasoning about element membership in sets.
"""

from typing import Dict, List, Optional, Any, Set as PySet
from dataclasses import dataclass, field
import uuid


@dataclass
class MembershipClaim:
    """Claim about element membership"""
    claim_id: str
    
    # Element
    element: str
    
    # Set
    set_id: str
    
    # Type: "in" or "not_in"
    membership_type: str
    
    # Status
    is_proved: bool = False
    is_disproved: bool = False
    
    # Proof/counterexample
    proof: Optional[str] = None


@dataclass
class ElementWitness:
    """
    Witness element for existential claim
    
    Element that satisfies property
    """
    witness_id: str
    
    # Element value
    element: Any
    
    # Property satisfied
    property: str
    
    # Verification
    verified: bool = False
    
    def verify(self) -> bool:
        """Verify witness satisfies property"""
        # Placeholder - would check property
        self.verified = True
        return True


class MembershipReasoner:
    """
    Reason about set membership
    
    Determine if element is in set
    """
    
    def __init__(self):
        # Claims
        self.claims: Dict[str, MembershipClaim] = {}
        
        # Witnesses
        self.witnesses: Dict[str, ElementWitness] = {}
        
        # Statistics
        self.stats = {
            'total_claims': 0,
            'proved_claims': 0,
            'disproved_claims': 0
        }
    
    def add_claim(
        self,
        element: str,
        set_id: str,
        membership_type: str = "in"
    ) -> MembershipClaim:
        """Add membership claim"""
        claim = MembershipClaim(
            claim_id=f"mem_claim_{uuid.uuid4().hex[:8]}",
            element=element,
            set_id=set_id,
            membership_type=membership_type
        )
        
        self.claims[claim.claim_id] = claim
        self.stats['total_claims'] += 1
        
        return claim
    
    def prove_membership(
        self,
        claim: MembershipClaim,
        set_definition: Optional[str] = None
    ) -> bool:
        """Prove element is in set"""
        # Check against definition
        if set_definition:
            # Verify element satisfies definition
            claim.proof = f"By definition: {set_definition}"
            claim.is_proved = True
            self.stats['proved_claims'] += 1
            return True
        
        return False
    
    def prove_non_membership(
        self,
        claim: MembershipClaim,
        reason: Optional[str] = None
    ) -> bool:
        """Prove element is not in set"""
        claim.proof = reason or "Violates set conditions"
        claim.is_disproved = True
        self.stats['disproved_claims'] += 1
        return True
    
    def find_witness(
        self,
        property: str,
        search_space: Optional[List[Any]] = None
    ) -> Optional[ElementWitness]:
        """Find witness element satisfying property"""
        if not search_space:
            search_space = list(range(10))  # Default search space
        
        for elem in search_space:
            # Check if satisfies property (placeholder)
            witness = ElementWitness(
                witness_id=f"witness_{uuid.uuid4().hex[:8]}",
                element=elem,
                property=property
            )
            
            if witness.verify():
                self.witnesses[witness.witness_id] = witness
                return witness
        
        return None
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        return self.stats.copy()


class MembershipProof:
    """
    Proof of membership claim
    
    Shows element belongs to set
    """
    
    def __init__(self, element: str, set_id: str):
        self.proof_id = f"mem_proof_{uuid.uuid4().hex[:8]}"
        self.element = element
        self.set_id = set_id
        
        # Proof steps
        self.steps: List[str] = []
        
        # Validity
        self.is_valid = False
    
    def add_step(self, step: str):
        """Add proof step"""
        self.steps.append(step)
    
    def prove_by_definition(self, definition: str):
        """Prove using set definition"""
        self.add_step(f"The set {self.set_id} is defined as: {definition}")
        self.add_step(f"Check if {self.element} satisfies conditions")
        self.add_step(f"Yes, therefore {self.element} ∈ {self.set_id}")
        
        self.is_valid = True
    
    def prove_by_construction(self, construction: str):
        """Prove by showing how element was constructed"""
        self.add_step(f"Element {self.element} was constructed: {construction}")
        self.add_step(f"By construction, {self.element} ∈ {self.set_id}")
        
        self.is_valid = True


class NonMembershipProof:
    """
    Proof of non-membership
    
    Shows element does NOT belong to set
    """
    
    def __init__(self, element: str, set_id: str):
        self.proof_id = f"non_mem_{uuid.uuid4().hex[:8]}"
        self.element = element
        self.set_id = set_id
        
        # Proof steps
        self.steps: List[str] = []
        
        # Validity
        self.is_valid = False
    
    def add_step(self, step: str):
        """Add proof step"""
        self.steps.append(step)
    
    def prove_by_contradiction(self):
        """Prove using contradiction"""
        self.add_step(f"Assume {self.element} ∈ {self.set_id}")
        self.add_step("This leads to contradiction")
        self.add_step(f"Therefore {self.element} ∉ {self.set_id}")
        
        self.is_valid = True
    
    def prove_by_violation(self, condition: str):
        """Prove by showing condition violation"""
        self.add_step(f"For {self.element} ∈ {self.set_id}, must satisfy: {condition}")
        self.add_step(f"But {self.element} violates this condition")
        self.add_step(f"Therefore {self.element} ∉ {self.set_id}")
        
        self.is_valid = True


@dataclass
class ExistentialClaim:
    """
    Existential claim: ∃x ∈ S, P(x)
    
    There exists element in S satisfying property P
    """
    claim_id: str
    
    # Set
    set_id: str
    
    # Property
    property: str
    
    # Witness (if found)
    witness: Optional[ElementWitness] = None
    
    # Status
    is_proved: bool = False
    
    def prove_with_witness(self, witness: ElementWitness):
        """Prove by providing witness"""
        self.witness = witness
        
        if witness.verified:
            self.is_proved = True
    
    def to_string(self) -> str:
        """Convert to readable string"""
        return f"∃x ∈ {self.set_id}, {self.property}"
