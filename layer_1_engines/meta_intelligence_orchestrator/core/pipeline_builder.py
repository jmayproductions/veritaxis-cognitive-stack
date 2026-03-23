"""
Pipeline Builder — Stage 5.

Constructs the multi-layer execution DAG using topological sort.
Respects declared inter-system dependencies (ASC depends on AME, AEE on ASC).
"""
from __future__ import annotations

from typing import Dict, List

from ..models import ResourceAllocation, SystemSelection

# Inter-system dependencies: key system needs its dependency to finish first
_DEPENDENCIES: Dict[str, List[str]] = {
    "ASC": ["AME"],   # ASC can consume AME extracted agent pool
    "AEE": ["ASC"],   # AEE needs ASC execution trace to evolve
}


class PipelineBuilder:
    """Build topologically-ordered execution batches from the system chain."""

    def build(
        self,
        selection: SystemSelection,
        allocation: ResourceAllocation,
    ) -> List[List[str]]:
        """
        Return execution batches — each inner list contains systems that
        can run concurrently at that depth level.
        """
        systems = selection.pipeline_chain

        # Build in-degree and adjacency for Kahn's algorithm
        in_degree: Dict[str, int] = {s: 0 for s in systems}
        edges:     Dict[str, List[str]] = {s: [] for s in systems}

        for s in systems:
            for dep in _DEPENDENCIES.get(s, []):
                if dep in systems:
                    in_degree[s] += 1
                    edges[dep].append(s)

        # Kahn's topological sort
        batches:   List[List[str]] = []
        ready:     List[str]       = sorted(s for s in systems if in_degree[s] == 0)

        while ready:
            batches.append(ready)
            next_ready: List[str] = []
            for s in ready:
                for successor in edges[s]:
                    in_degree[successor] -= 1
                    if in_degree[successor] == 0:
                        next_ready.append(successor)
            ready = sorted(next_ready)

        # Cycle fallback: append any unplaced systems
        placed = {s for batch in batches for s in batch}
        unplaced = [s for s in systems if s not in placed]
        if unplaced:
            batches.append(unplaced)

        return batches
