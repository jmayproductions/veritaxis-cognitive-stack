# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Trust Propagation
# ═══════════════════════════════════════════════════════════════════════════════

"""
Trust propagation.

Propagates trust through the network.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple


class PropagationStrategy(Enum):
    """Trust propagation strategies."""
    DIRECT = "direct"
    TRANSITIVE = "transitive"
    WEIGHTED = "weighted"
    CONSENSUS = "consensus"


class PropagationDirection(Enum):
    """Propagation direction."""
    FORWARD = "forward"
    BACKWARD = "backward"
    BIDIRECTIONAL = "bidirectional"


@dataclass
class PropagationEvent:
    """Trust propagation event."""
    id: str
    source: str
    target: str
    trust_score: float
    strategy: PropagationStrategy
    hops: int
    path: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


class TrustPropagation:
    """
    Trust propagation engine.
    
    Propagates trust through network.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._events: List[PropagationEvent] = []
        self._propagated: Dict[str, float] = {}
        
        # Propagation settings
        self._decay_factor = 0.8
        self._max_hops = 3
        self._min_trust_threshold = 0.1
        
        # Statistics
        self._stats = {
            "propagations": 0,
            "hops_total": 0,
            "trust_updates": 0,
        }
    
    def propagate(
        self,
        trust_graph: Dict[Tuple[str, str], float],
        source: str,
        strategy: PropagationStrategy = PropagationStrategy.TRANSITIVE,
    ) -> List[PropagationEvent]:
        """Propagate trust from source."""
        events = []
        
        # Get adjacency from graph
        adjacency: Dict[str, Set[str]] = {}
        for (src, tgt), _ in trust_graph.items():
            if src not in adjacency:
                adjacency[src] = set()
            adjacency[src].add(tgt)
        
        # BFS propagation
        visited = {source}
        queue = [(source, 1.0, [source], 0)]
        
        while queue:
            current, trust, path, hops = queue.pop(0)
            
            if hops >= self._max_hops:
                continue
            
            for neighbor in adjacency.get(current, set()):
                if neighbor in visited:
                    continue
                
                # Get edge trust
                edge_trust = trust_graph.get((current, neighbor), 0.0)
                
                # Apply decay
                propagated_trust = trust * edge_trust * self._decay_factor
                
                if propagated_trust < self._min_trust_threshold:
                    continue
                
                visited.add(neighbor)
                new_path = path + [neighbor]
                
                event = PropagationEvent(
                    id=f"PROP-{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                    source=source,
                    target=neighbor,
                    trust_score=propagated_trust,
                    strategy=strategy,
                    hops=hops + 1,
                    path=new_path,
                )
                
                events.append(event)
                self._propagated[neighbor] = max(
                    self._propagated.get(neighbor, 0.0),
                    propagated_trust,
                )
                
                queue.append((neighbor, propagated_trust, new_path, hops + 1))
        
        self._events.extend(events)
        self._stats["propagations"] += 1
        self._stats["hops_total"] += sum(e.hops for e in events)
        self._stats["trust_updates"] += len(events)
        
        return events
    
    def get_propagated_trust(
        self,
        target: str,
    ) -> float:
        """Get propagated trust for target."""
        return self._propagated.get(target, 0.0)
    
    def get_all_propagated(self) -> Dict[str, float]:
        """Get all propagated trust scores."""
        return self._propagated.copy()
    
    def compute_consensus(
        self,
        trust_scores: List[float],
        weights: Optional[List[float]] = None,
    ) -> float:
        """Compute consensus trust from multiple sources."""
        if not trust_scores:
            return 0.0
        
        if weights:
            total = sum(t * w for t, w in zip(trust_scores, weights))
            return total / sum(weights)
        else:
            return sum(trust_scores) / len(trust_scores)
    
    def decay_trust(
        self,
        factor: Optional[float] = None,
    ) -> int:
        """Apply decay to all propagated trust."""
        factor = factor or self._decay_factor
        decayed = 0
        
        for target in list(self._propagated.keys()):
            old = self._propagated[target]
            self._propagated[target] *= factor
            
            if self._propagated[target] < self._min_trust_threshold:
                del self._propagated[target]
            
            if self._propagated.get(target, 0) < old:
                decayed += 1
        
        return decayed
    
    def reset_propagated(
        self,
        target: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Reset propagated trust."""
        if target:
            if target in self._propagated:
                del self._propagated[target]
                return {"reset": True, "target": target}
            return {"reset": False, "reason": "not_found"}
        else:
            count = len(self._propagated)
            self._propagated.clear()
            return {"reset": True, "cleared": count}
    
    def get_propagation_path(
        self,
        target: str,
    ) -> Optional[List[str]]:
        """Get propagation path to target."""
        for event in reversed(self._events):
            if event.target == target:
                return event.path
        return None
    
    def get_events(
        self,
        target: Optional[str] = None,
        limit: int = 100,
    ) -> List[PropagationEvent]:
        """Get propagation events."""
        events = self._events
        
        if target:
            events = [e for e in events if e.target == target]
        
        return events[-limit:]
    
    def set_decay_factor(self, factor: float) -> None:
        """Set decay factor."""
        self._decay_factor = max(0.0, min(1.0, factor))
    
    def set_max_hops(self, hops: int) -> None:
        """Set max propagation hops."""
        self._max_hops = max(1, hops)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get propagation statistics."""
        return {
            "node_id": self._node_id,
            "propagated_count": len(self._propagated),
            "events_count": len(self._events),
            "decay_factor": self._decay_factor,
            **self._stats,
        }
