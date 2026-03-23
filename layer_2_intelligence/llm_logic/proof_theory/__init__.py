"""
Module 89: Proof Theory
=======================

Formal proof systems, transformations, and ordinal analysis.
"""

from .core import (
    ProofTheoryModule,
    ProofSystem,
    AxiomSchema,
    InferenceRule,
    Derivation,
    ProofValidator,
)

from .sequent_calculus import (
    Sequent,
    SequentRule,
    StructuralRule,
    LogicalRule,
    CutEliminationProcedure,
    SequentProofSearch,
)

from .natural_deduction import (
    NaturalDeductionSystem,
    IntroductionRule,
    EliminationRule,
    NaturalDeductionProof,
    AssumptionDischarge,
    NormalizationStrategy,
)

from .proof_transformations import (
    CutElimination,
    NormalizationTheorem,
    SubformulaProperty,
    ProofCompression,
    ProofEquivalence,
    ProofMetric,
)

from .ordinal_analysis import (
    OrdinalNotation,
    ProofOrdinal,
    EpsilonZeroOrdinal,
    VeblenHierarchy,
    ConsistencyProof,
    OrdinalMeasure,
)

from .automated_reasoning import (
    ResolutionCalculus,
    Clause,
    UnificationEngine,
    TableauMethod,
    SatisfiabilityProcedure,
    ProofCertificate,
)

__all__ = [
    "ProofTheoryModule",
    "ProofSystem",
    "AxiomSchema",
    "InferenceRule",
    "Derivation",
    "ProofValidator",
    "Sequent",
    "SequentRule",
    "StructuralRule",
    "LogicalRule",
    "CutEliminationProcedure",
    "SequentProofSearch",
    "NaturalDeductionSystem",
    "IntroductionRule",
    "EliminationRule",
    "NaturalDeductionProof",
    "AssumptionDischarge",
    "NormalizationStrategy",
    "CutElimination",
    "NormalizationTheorem",
    "SubformulaProperty",
    "ProofCompression",
    "ProofEquivalence",
    "ProofMetric",
    "OrdinalNotation",
    "ProofOrdinal",
    "EpsilonZeroOrdinal",
    "VeblenHierarchy",
    "ConsistencyProof",
    "OrdinalMeasure",
    "ResolutionCalculus",
    "Clause",
    "UnificationEngine",
    "TableauMethod",
    "SatisfiabilityProcedure",
    "ProofCertificate",
]
