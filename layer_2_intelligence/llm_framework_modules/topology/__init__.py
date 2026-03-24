"""
Topology
========

Topological spaces and continuous functions.
"""

from .core import (
    TopologyModule,
    TopologicalSpace,
    OpenSet,
    ClosedSet,
    Neighborhood,
    Basis
)

from .continuity import (
    ContinuousFunction,
    Homeomorphism,
    OpenMap,
    ClosedMap,
    Embedding,
    Quotient
)

from .compactness import (
    CompactnessProperty,
    CompactSpace,
    LocallyCompact,
    SequentiallyCompact,
    FiniteCover,
    CompactnessTheorem
)

from .connectedness import (
    ConnectednessProperty,
    ConnectedSpace,
    PathConnected,
    ComponentAnalysis,
    SeparationAxiom,
    ConnectedComponent
)

from .metric_spaces import (
    MetricSpace,
    Metric,
    MetricBall,
    CauchySequence,
    CompleteMetric,
    MetricTopology
)

from .constructions import (
    ProductTopology,
    SubspaceTopology,
    QuotientTopology,
    DisjointUnion,
    Wedge,
    Cone
)

__all__ = [
    # Core
    'TopologyModule', 'TopologicalSpace', 'OpenSet',
    'ClosedSet', 'Neighborhood', 'Basis',
    # Continuity
    'ContinuousFunction', 'Homeomorphism', 'OpenMap',
    'ClosedMap', 'Embedding', 'Quotient',
    # Compactness
    'CompactnessProperty', 'CompactSpace', 'LocallyCompact',
    'SequentiallyCompact', 'FiniteCover', 'CompactnessTheorem',
    # Connectedness
    'ConnectednessProperty', 'ConnectedSpace', 'PathConnected',
    'ComponentAnalysis', 'SeparationAxiom', 'ConnectedComponent',
    # Metric Spaces
    'MetricSpace', 'Metric', 'MetricBall',
    'CauchySequence', 'CompleteMetric', 'MetricTopology',
    # Constructions
    'ProductTopology', 'SubspaceTopology', 'QuotientTopology',
    'DisjointUnion', 'Wedge', 'Cone'
]
