"""
Homotopy Type Theory
====================

Homotopy type theory and univalent foundations.
"""

from .core import (
    HomotopyTypeTheoryModule,
    HomotopyType,
    HomotopyLevel,
    hLevel,
    isContr,
    isProp
)

from .paths import (
    Path,
    PathSpace,
    PathComposition,
    InversePath,
    Transport,
    Apd
)

from .higher_paths import (
    HigherPath,
    TwoPath,
    Homotopy,
    HigherHomotopy,
    Contractible,
    Truncation
)

from .univalence import (
    UnivalenceAxiom,
    Equivalence,
    IsEquiv,
    QInv,
    UA,
    IdToEquiv
)

from .hit import (
    HigherInductiveType,
    Circle,
    Suspension,
    Pushout,
    Quotient
)

from .fibrations import (
    Fibration,
    FiberType,
    TotalSpace,
    FiberProduct,
    Pullback,
    ContractibleFiber
)

__all__ = [
    # Core
    'HomotopyTypeTheoryModule', 'HomotopyType', 'HomotopyLevel',
    'hLevel', 'isContr', 'isProp',
    # Paths
    'Path', 'PathSpace', 'PathComposition',
    'InversePath', 'Transport', 'Apd',
    # Higher Paths
    'HigherPath', 'TwoPath', 'Homotopy',
    'HigherHomotopy', 'Contractible', 'Truncation',
    # Univalence
    'UnivalenceAxiom', 'Equivalence', 'IsEquiv',
    'QInv', 'UA', 'IdToEquiv',
    # Higher Inductive Types
    'HigherInductiveType', 'Circle', 'Suspension',
    'Pushout', 'Quotient',
    # Fibrations
    'Fibration', 'FiberType', 'TotalSpace',
    'FiberProduct', 'Pullback', 'ContractibleFiber'
]
