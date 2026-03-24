"""
Algebraic Topology
==================

Algebraic topology: homotopy, homology, cohomology.
"""

from .core import (
    AlgebraicTopologyModule,
    HomotopyClass,
    HomotopyEquivalence,
    Homotopic,
    NullHomotopic,
    Contractible
)

from .fundamental_group import (
    FundamentalGroup,
    Loop,
    LoopComposition,
    BasepointPreserving,
    FundamentalGroupoid,
    VanKampenTheorem
)

from .homology import (
    ChainComplex,
    ChainMap,
    Cycle,
    Boundary,
    HomologyGroup,
    SimplicialHomology
)

from .cohomology import (
    CochainComplex,
    Cocycle,
    Coboundary,
    CohomologyGroup,
    CupProduct,
    CohomologyRing
)

from .cw_complex import (
    CWComplex,
    Cell,
    AttachingMap,
    CellularChainComplex,
    EulerCharacteristic,
    CWApproximation
)

from .spectral_sequences import (
    SpectralSequence,
    Filtration,
    SpectralPage,
    Differential,
    Convergence,
    LeraySpectralSequence
)

__all__ = [
    # Core
    'AlgebraicTopologyModule', 'HomotopyClass', 'HomotopyEquivalence',
    'Homotopic', 'NullHomotopic', 'Contractible',
    # Fundamental Group
    'FundamentalGroup', 'Loop', 'LoopComposition',
    'BasepointPreserving', 'FundamentalGroupoid', 'VanKampenTheorem',
    # Homology
    'ChainComplex', 'ChainMap', 'Cycle',
    'Boundary', 'HomologyGroup', 'SimplicialHomology',
    # Cohomology
    'CochainComplex', 'Cocycle', 'Coboundary',
    'CohomologyGroup', 'CupProduct', 'CohomologyRing',
    # CW Complex
    'CWComplex', 'Cell', 'AttachingMap',
    'CellularChainComplex', 'EulerCharacteristic', 'CWApproximation',
    # Spectral Sequences
    'SpectralSequence', 'Filtration', 'SpectralPage',
    'Differential', 'Convergence', 'LeraySpectralSequence'
]
