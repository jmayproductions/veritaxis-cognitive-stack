"""
Operator Theory
===============

Advanced theory of linear operators on Hilbert and Banach spaces.
"""

from .core import (
    OperatorTheoryModule,
    OperatorAlgebra,
    BoundedOperatorAlgebra,
    OperatorComposition,
    OperatorSeries,
    Neumann,
)

from .c_star_algebras import (
    CStarAlgebra,
    CStarNorm,
    Involution,
    PositiveOperator,
    GNSConstruction,
    StateSpace,
)

from .von_neumann import (
    VonNeumannAlgebra,
    Commutant,
    DoubleCommutant,
    ProjectionLattice,
    TypeClassification,
    TraceClass,
)

from .fredholm import (
    FredholmOperator,
    FredholmIndex,
    EssentialSpectrum,
    CompactPerturbation,
    AtkinsonTheorem,
    SemiFredholm,
)

from .toeplitz import (
    ToeplitzOperator,
    HankelOperator,
    SymbolFunction,
    WienerHopf,
    ToeplitzMatrix,
    HartmanGohberg,
)

from .hardy_spaces import (
    HardySpace,
    AnalyticFunction,
    BoundaryValue,
    InnerFunction,
    OuterFunction,
    BeurlingTheorem,
)

__all__ = [
    # Core
    'OperatorTheoryModule',
    'OperatorAlgebra',
    'BoundedOperatorAlgebra',
    'OperatorComposition',
    'OperatorSeries',
    'Neumann',
    
    # C*-Algebras
    'CStarAlgebra',
    'CStarNorm',
    'Involution',
    'PositiveOperator',
    'GNSConstruction',
    'StateSpace',
    
    # Von Neumann Algebras
    'VonNeumannAlgebra',
    'Commutant',
    'DoubleCommutant',
    'ProjectionLattice',
    'TypeClassification',
    'TraceClass',
    
    # Fredholm Theory
    'FredholmOperator',
    'FredholmIndex',
    'EssentialSpectrum',
    'CompactPerturbation',
    'AtkinsonTheorem',
    'SemiFredholm',
    
    # Toeplitz Operators
    'ToeplitzOperator',
    'HankelOperator',
    'SymbolFunction',
    'WienerHopf',
    'ToeplitzMatrix',
    'HartmanGohberg',
    
    # Hardy Spaces
    'HardySpace',
    'AnalyticFunction',
    'BoundaryValue',
    'InnerFunction',
    'OuterFunction',
    'BeurlingTheorem',
]
