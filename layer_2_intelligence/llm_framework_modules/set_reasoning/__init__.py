"""
Set-Based Reasoning Module
===========================

Reasoning and inference using set theory.

This module provides:
- Set-based logical inference
- Venn diagram reasoning
- Set inclusion proofs
- Set identity verification
- Membership reasoning
- Quantifier reasoning over sets
"""

from .core import (
    SetReasoningModule,
    SetStatement,
    SetClaim,
    SetProof,
    ProofStep,
    ProofStrategy,
    InferenceRule
)

from .venn_reasoning import (
    VennDiagram,
    VennRegion,
    VennReasoner,
    RegionMembership,
    DiagramSolver,
    VisualProof
)

from .inclusion_proofs import (
    InclusionProof,
    SubsetProver,
    EqualityProver,
    ProofTechnique,
    ElementArgument,
    ContrapositiveProof
)

from .membership import (
    MembershipReasoner,
    MembershipClaim,
    MembershipProof,
    ElementWitness,
    NonMembershipProof,
    ExistentialClaim
)

from .quantifiers import (
    QuantifierReasoner,
    Quantifier,
    UniversalStatement,
    ExistentialStatement,
    QuantifierNegation,
    SkolemFunction
)

from .set_identities import (
    IdentityVerifier,
    SetIdentity,
    IdentityType,
    AlgebraicProof,
    IdentityLibrary,
    SimplificationRule
)

__all__ = [
    # Core
    'SetReasoningModule',
    'SetStatement',
    'SetClaim',
    'SetProof',
    'ProofStep',
    'ProofStrategy',
    'InferenceRule',
    
    # Venn Reasoning
    'VennDiagram',
    'VennRegion',
    'VennReasoner',
    'RegionMembership',
    'DiagramSolver',
    'VisualProof',
    
    # Inclusion Proofs
    'InclusionProof',
    'SubsetProver',
    'EqualityProver',
    'ProofTechnique',
    'ElementArgument',
    'ContrapositiveProof',
    
    # Membership
    'MembershipReasoner',
    'MembershipClaim',
    'MembershipProof',
    'ElementWitness',
    'NonMembershipProof',
    'ExistentialClaim',
    
    # Quantifiers
    'QuantifierReasoner',
    'Quantifier',
    'UniversalStatement',
    'ExistentialStatement',
    'QuantifierNegation',
    'SkolemFunction',
    
    # Set Identities
    'IdentityVerifier',
    'SetIdentity',
    'IdentityType',
    'AlgebraicProof',
    'IdentityLibrary',
    'SimplificationRule'
]
