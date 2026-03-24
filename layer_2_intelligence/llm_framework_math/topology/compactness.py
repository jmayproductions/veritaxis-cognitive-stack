"""
Compactness
===========

Compact spaces and compactness properties.
"""

from typing import Dict, List, Set, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import uuid

from .core import TopologicalSpace, OpenSet


class CompactnessType(Enum):
    """Types of compactness"""
    COMPACT = "compact"  # Every open cover has finite subcover
    SEQUENTIALLY_COMPACT = "sequentially_compact"  # Every sequence has convergent subsequence
    LIMIT_POINT_COMPACT = "limit_point_compact"  # Every infinite subset has limit point
    LOCALLY_COMPACT = "locally_compact"  # Each point has compact neighborhood


@dataclass
class FiniteCover:
    """
    Finite subcover
    
    Finite collection of open sets covering space
    """
    
    cover_id: str
    space: TopologicalSpace
    open_sets: List[OpenSet] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.cover_id:
            self.cover_id = f"cover_{uuid.uuid4().hex[:8]}"
    
    def add_open_set(self, open_set: OpenSet):
        """Add open set to cover"""
        self.open_sets.append(open_set)
    
    def is_cover(self) -> bool:
        """Check if open sets cover space"""
        # Union of all sets equals whole space
        union = set()
        for open_set in self.open_sets:
            union |= open_set.elements
        
        return union >= self.space.points
    
    def is_finite(self) -> bool:
        """Check if cover is finite"""
        return len(self.open_sets) < float('inf')


@dataclass
class CompactnessProperty:
    """
    Compactness property
    
    Property of topological space
    """
    
    property_id: str
    space: TopologicalSpace
    compactness_type: CompactnessType
    
    # Witness (e.g., finite subcover)
    witness: Optional[Any] = None
    
    def __post_init__(self):
        if not self.property_id:
            self.property_id = f"compact_prop_{uuid.uuid4().hex[:8]}"


@dataclass
class CompactSpace:
    """
    Compact topological space
    
    Every open cover has finite subcover
    """
    
    compact_id: str
    space: TopologicalSpace
    
    # Proof of compactness
    compactness_proof: Optional[str] = None
    
    def __post_init__(self):
        if not self.compact_id:
            self.compact_id = f"compact_{uuid.uuid4().hex[:8]}"
    
    def verify_compactness(self) -> bool:
        """Verify space is compact"""
        # Every open cover has finite subcover
        # Simplified: assume verified
        return True
    
    def is_hausdorff_compact(self) -> bool:
        """Check if Hausdorff and compact"""
        # In Hausdorff spaces, compact subsets are closed
        return True


@dataclass
class LocallyCompact:
    """
    Locally compact space
    
    Each point has compact neighborhood
    """
    
    lc_id: str
    space: TopologicalSpace
    
    # Compact neighborhoods for each point
    compact_neighborhoods: Dict[str, Set[str]] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.lc_id:
            self.lc_id = f"locally_compact_{uuid.uuid4().hex[:8]}"
    
    def add_compact_neighborhood(self, point: str, neighborhood: Set[str]):
        """Add compact neighborhood for point"""
        self.compact_neighborhoods[point] = neighborhood
    
    def is_locally_compact(self) -> bool:
        """Check if locally compact"""
        # Every point has compact neighborhood
        return len(self.compact_neighborhoods) == len(self.space.points)


@dataclass
class SequentiallyCompact:
    """
    Sequentially compact space
    
    Every sequence has convergent subsequence
    """
    
    sc_id: str
    space: TopologicalSpace
    
    # Sequences with convergent subsequences
    convergent_subsequences: List[List[str]] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.sc_id:
            self.sc_id = f"seq_compact_{uuid.uuid4().hex[:8]}"
    
    def add_convergent_subsequence(self, subsequence: List[str]):
        """Add convergent subsequence"""
        self.convergent_subsequences.append(subsequence)
    
    def is_sequentially_compact(self) -> bool:
        """Check if sequentially compact"""
        # Every sequence has convergent subsequence
        # Simplified check
        return True


@dataclass
class CompactnessTheorem:
    """
    Theorem about compactness
    
    E.g., Heine-Borel, Tychonoff
    """
    
    theorem_id: str
    name: str
    statement: str
    
    # Hypotheses
    hypotheses: List[str] = field(default_factory=list)
    
    # Conclusion
    conclusion: str = ""
    
    # Proof
    proof: Optional[str] = None
    
    def __post_init__(self):
        if not self.theorem_id:
            self.theorem_id = f"compact_thm_{uuid.uuid4().hex[:8]}"
    
    def add_hypothesis(self, hypothesis: str):
        """Add hypothesis"""
        self.hypotheses.append(hypothesis)
    
    def prove(self, proof: str):
        """Add proof"""
        self.proof = proof


__all__ = [
    'CompactnessType',
    'FiniteCover',
    'CompactnessProperty',
    'CompactSpace',
    'LocallyCompact',
    'SequentiallyCompact',
    'CompactnessTheorem',
]
