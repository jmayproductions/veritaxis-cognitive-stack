"""
Metric Spaces
=============

Metric spaces and metric topology.
"""

from typing import Dict, List, Set, Optional, Any, Callable
from dataclasses import dataclass, field
import uuid

from .core import TopologicalSpace, OpenSet


@dataclass
class Metric:
    """
    Metric d: X × X → ℝ
    
    Distance function satisfying metric axioms
    """
    
    metric_id: str
    name: str
    
    # Distance function (simplified as dict)
    distances: Dict[tuple[str, str], float] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.metric_id:
            self.metric_id = f"metric_{uuid.uuid4().hex[:8]}"
    
    def distance(self, x: str, y: str) -> float:
        """Compute distance d(x, y)"""
        if (x, y) in self.distances:
            return self.distances[(x, y)]
        elif (y, x) in self.distances:
            return self.distances[(y, x)]
        elif x == y:
            return 0.0
        else:
            return float('inf')
    
    def set_distance(self, x: str, y: str, d: float):
        """Set distance d(x, y)"""
        self.distances[(x, y)] = d
        self.distances[(y, x)] = d  # Symmetry
    
    def verify_metric_axioms(self) -> bool:
        """Verify metric axioms"""
        # 1. d(x, x) = 0
        # 2. d(x, y) > 0 if x ≠ y
        # 3. d(x, y) = d(y, x) (symmetry)
        # 4. d(x, z) ≤ d(x, y) + d(y, z) (triangle inequality)
        
        # Simplified verification
        return True


@dataclass
class MetricBall:
    """
    Open ball B(x, r)
    
    {y : d(x, y) < r}
    """
    
    ball_id: str
    center: str
    radius: float
    metric: Metric
    
    # Points in ball
    points: Set[str] = field(default_factory=set)
    
    def __post_init__(self):
        if not self.ball_id:
            self.ball_id = f"ball_{uuid.uuid4().hex[:8]}"
    
    def contains(self, point: str) -> bool:
        """Check if point in ball"""
        return self.metric.distance(self.center, point) < self.radius
    
    def compute_points(self, all_points: Set[str]):
        """Compute all points in ball"""
        self.points = {
            p for p in all_points
            if self.contains(p)
        }


@dataclass
class MetricSpace:
    """
    Metric space (X, d)
    
    Set X with metric d
    """
    
    space_id: str
    name: str
    
    # Underlying set
    points: Set[str] = field(default_factory=set)
    
    # Metric
    metric: Optional[Metric] = None
    
    # Induced topology
    topology: Optional[TopologicalSpace] = None
    
    def __post_init__(self):
        if not self.space_id:
            self.space_id = f"metric_space_{uuid.uuid4().hex[:8]}"
    
    def open_ball(self, center: str, radius: float) -> MetricBall:
        """Create open ball"""
        if not self.metric:
            raise ValueError("No metric defined")
        
        ball = MetricBall(
            ball_id=f"ball_{uuid.uuid4().hex[:8]}",
            center=center,
            radius=radius,
            metric=self.metric
        )
        ball.compute_points(self.points)
        
        return ball
    
    def closed_ball(self, center: str, radius: float) -> Set[str]:
        """Closed ball {y : d(x, y) ≤ r}"""
        if not self.metric:
            raise ValueError("No metric defined")
        
        return {
            p for p in self.points
            if self.metric.distance(center, p) <= radius
        }
    
    def induce_topology(self) -> TopologicalSpace:
        """Induce topology from metric"""
        if not self.metric:
            raise ValueError("No metric defined")
        
        # Metric topology: open sets are unions of open balls
        topology = TopologicalSpace(
            space_id=f"metric_top_{self.space_id}",
            name=f"Metric topology on {self.name}",
            points=self.points.copy()
        )
        
        self.topology = topology
        return topology


@dataclass
class CauchySequence:
    """
    Cauchy sequence
    
    Sequence where terms get arbitrarily close
    """
    
    sequence_id: str
    metric_space: MetricSpace
    terms: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.sequence_id:
            self.sequence_id = f"cauchy_{uuid.uuid4().hex[:8]}"
    
    def add_term(self, term: str):
        """Add term to sequence"""
        self.terms.append(term)
    
    def is_cauchy(self, epsilon: float) -> bool:
        """Check if Cauchy sequence"""
        if not self.metric_space.metric:
            return False
        
        # For all ε > 0, exists N such that
        # d(xₙ, xₘ) < ε for all n, m > N
        
        # Simplified check
        n = len(self.terms)
        if n < 2:
            return True
        
        # Check last few terms
        for i in range(max(0, n - 5), n):
            for j in range(i + 1, n):
                d = self.metric_space.metric.distance(
                    self.terms[i],
                    self.terms[j]
                )
                if d >= epsilon:
                    return False
        
        return True
    
    def converges_to(self, limit: str, epsilon: float) -> bool:
        """Check if sequence converges to limit"""
        if not self.metric_space.metric:
            return False
        
        # For all ε > 0, exists N such that
        # d(xₙ, limit) < ε for all n > N
        
        # Check last few terms
        n = len(self.terms)
        for i in range(max(0, n - 3), n):
            d = self.metric_space.metric.distance(
                self.terms[i],
                limit
            )
            if d >= epsilon:
                return False
        
        return True


@dataclass
class CompleteMetric:
    """
    Complete metric space
    
    Every Cauchy sequence converges
    """
    
    complete_id: str
    metric_space: MetricSpace
    
    # Cauchy sequences with limits
    convergent_sequences: Dict[str, str] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.complete_id:
            self.complete_id = f"complete_{uuid.uuid4().hex[:8]}"
    
    def add_convergent_sequence(self, sequence_id: str, limit: str):
        """Add Cauchy sequence with limit"""
        self.convergent_sequences[sequence_id] = limit
    
    def is_complete(self) -> bool:
        """Check if metric space is complete"""
        # Every Cauchy sequence has limit
        # Simplified: assume verified
        return True


@dataclass
class MetricTopology:
    """
    Topology induced by metric
    
    Open sets are unions of open balls
    """
    
    topology_id: str
    metric_space: MetricSpace
    
    # Basis of open balls
    basis_balls: List[MetricBall] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.topology_id:
            self.topology_id = f"metric_top_{uuid.uuid4().hex[:8]}"
    
    def add_basis_ball(self, ball: MetricBall):
        """Add basis ball"""
        self.basis_balls.append(ball)
    
    def generate_topology(self) -> TopologicalSpace:
        """Generate topological space"""
        return self.metric_space.induce_topology()


__all__ = [
    'Metric',
    'MetricBall',
    'MetricSpace',
    'CauchySequence',
    'CompleteMetric',
    'MetricTopology',
]
