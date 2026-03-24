"""
Differential Geometry
=====================

Differential geometry: manifolds, tangent spaces, differential forms.
"""

from .core import (
    DifferentialGeometryModule,
    SmoothManifold,
    Chart,
    Atlas,
    SmoothMap,
    Diffeomorphism
)

from .tangent_spaces import (
    TangentVector,
    TangentSpace,
    Cotangent,
    CotangentSpace,
    TangentBundle,
    VectorField
)

from .differential_forms import (
    DifferentialForm,
    OneForm,
    ExteriorDerivative,
    ExteriorProduct,
    PullbackForm,
    DeRhamCohomology
)

from .riemannian_geometry import (
    RiemannianMetric,
    Geodesic,
    Curvature,
    RiemannCurvature,
    ChristoffelSymbols,
    MetricTensor
)

from .connections import (
    Connection,
    CovariantDerivative,
    ParallelTransport,
    Torsion,
    LeviCivitaConnection,
    CurvatureForm
)

from .lie_groups import (
    LieGroup,
    LieAlgebra,
    LieBracket,
    ExponentialMap,
    AdjointRepresentation,
    MaurerCartanForm
)

__all__ = [
    # Core
    'DifferentialGeometryModule', 'SmoothManifold', 'Chart',
    'Atlas', 'SmoothMap', 'Diffeomorphism',
    # Tangent Spaces
    'TangentVector', 'TangentSpace', 'Cotangent',
    'CotangentSpace', 'TangentBundle', 'VectorField',
    # Differential Forms
    'DifferentialForm', 'OneForm', 'ExteriorDerivative',
    'ExteriorProduct', 'PullbackForm', 'DeRhamCohomology',
    # Riemannian Geometry
    'RiemannianMetric', 'Geodesic', 'Curvature',
    'RiemannCurvature', 'ChristoffelSymbols', 'MetricTensor',
    # Connections
    'Connection', 'CovariantDerivative', 'ParallelTransport',
    'Torsion', 'LeviCivitaConnection', 'CurvatureForm',
    # Lie Groups
    'LieGroup', 'LieAlgebra', 'LieBracket',
    'ExponentialMap', 'AdjointRepresentation', 'MaurerCartanForm'
]
