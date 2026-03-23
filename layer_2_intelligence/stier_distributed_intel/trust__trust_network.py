# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Trust Network
# ═══════════════════════════════════════════════════════════════════════════════

"""
Trust network graph.

Manages trust relationships in the network.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Set, Tuple


@dataclass
class TrustEdge:
    """Edge in trust graph."""
    source: str
    target: str
    trust_score: float
    confidence: float = 1.0
    evidence: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)


class TrustNetwork:
    """
    Trust network graph.
    
    Manages trust relationships between nodes.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._graph: Dict[Tuple[str, str], TrustEdge] = {}
        self._outgoing: Dict[str, Set[str]] = {}
        self._incoming: Dict[str, Set[str]] = {}
        
        # Trust settings
        self._default_trust = 0.5
        self._min_trust = 0.0
        self._max_trust = 1.0
        
        # Statistics
        self._stats = {
            "edges_created": 0,
            "edges_updated": 0,
            "queries": 0,
        }
    
    def update(
        self,
        source: str,
        target: str,
        trust_score: float,
        confidence: float = 1.0,
        evidence: Optional[List[str]] = None,
    ) -> TrustEdge:
        """Update trust between nodes."""
        key = (source, target)
        trust_score = max(self._min_trust, min(self._max_trust, trust_score))
        
        if key in self._graph:
            edge = self._graph[key]
            edge.trust_score = trust_score
            edge.confidence = confidence
            if evidence:
                edge.evidence.extend(evidence)
            edge.updated_at = datetime.now()
            self._stats["edges_updated"] += 1
        else:
            edge = TrustEdge(
                source=source,
                target=target,
                trust_score=trust_score,
                confidence=confidence,
                evidence=evidence or [],
            )
            self._graph[key] = edge
            
            # Update adjacency
            if source not in self._outgoing:
                self._outgoing[source] = set()
            self._outgoing[source].add(target)
            
            if target not in self._incoming:
                self._incoming[target] = set()
            self._incoming[target].add(source)
            
            self._stats["edges_created"] += 1
        
        return edge
    
    def get_trust(
        self,
        source: str,
        target: str,
    ) -> Optional[float]:
        """Get trust score between nodes."""
        self._stats["queries"] += 1
        
        edge = self._graph.get((source, target))
        return edge.trust_score if edge else None
    
    def get_edge(
        self,
        source: str,
        target: str,
    ) -> Optional[TrustEdge]:
        """Get trust edge."""
        return self._graph.get((source, target))
    
    def remove_edge(
        self,
        source: str,
        target: str,
    ) -> Dict[str, Any]:
        """Remove trust edge."""
        key = (source, target)
        
        if key not in self._graph:
            return {"removed": False, "reason": "not_found"}
        
        del self._graph[key]
        
        if source in self._outgoing:
            self._outgoing[source].discard(target)
        if target in self._incoming:
            self._incoming[target].discard(source)
        
        return {"removed": True}
    
    def get_trustees(
        self,
        node: str,
        min_trust: float = 0.0,
    ) -> List[Tuple[str, float]]:
        """Get nodes that this node trusts."""
        targets = self._outgoing.get(node, set())
        
        result = []
        for target in targets:
            edge = self._graph.get((node, target))
            if edge and edge.trust_score >= min_trust:
                result.append((target, edge.trust_score))
        
        return sorted(result, key=lambda x: x[1], reverse=True)
    
    def get_trustors(
        self,
        node: str,
        min_trust: float = 0.0,
    ) -> List[Tuple[str, float]]:
        """Get nodes that trust this node."""
        sources = self._incoming.get(node, set())
        
        result = []
        for source in sources:
            edge = self._graph.get((source, node))
            if edge and edge.trust_score >= min_trust:
                result.append((source, edge.trust_score))
        
        return sorted(result, key=lambda x: x[1], reverse=True)
    
    def compute_reputation(
        self,
        node: str,
    ) -> float:
        """Compute node reputation from incoming trust."""
        trustors = self.get_trustors(node)
        
        if not trustors:
            return self._default_trust
        
        total = sum(score for _, score in trustors)
        return total / len(trustors)
    
    def find_trust_path(
        self,
        source: str,
        target: str,
        max_hops: int = 3,
    ) -> List[str]:
        """Find path of trust between nodes."""
        if source == target:
            return [source]
        
        visited = {source}
        queue = [(source, [source])]
        
        while queue:
            current, path = queue.pop(0)
            
            if len(path) > max_hops:
                continue
            
            for neighbor in self._outgoing.get(current, set()):
                if neighbor == target:
                    return path + [neighbor]
                
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        
        return []
    
    def compute_transitive_trust(
        self,
        source: str,
        target: str,
        decay: float = 0.8,
    ) -> float:
        """Compute transitive trust through path."""
        path = self.find_trust_path(source, target)
        
        if not path or len(path) < 2:
            return 0.0
        
        trust = 1.0
        
        for i in range(len(path) - 1):
            edge = self._graph.get((path[i], path[i + 1]))
            if edge:
                trust *= edge.trust_score * decay
            else:
                return 0.0
        
        return trust
    
    def get_all_nodes(self) -> Set[str]:
        """Get all nodes in network."""
        nodes = set()
        nodes.update(self._outgoing.keys())
        nodes.update(self._incoming.keys())
        return nodes
    
    def get_graph_summary(self) -> Dict[str, Any]:
        """Get graph summary."""
        return {
            "nodes": len(self.get_all_nodes()),
            "edges": len(self._graph),
            "avg_trust": sum(e.trust_score for e in self._graph.values()) / len(self._graph) if self._graph else 0,
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get trust network statistics."""
        return {
            "node_id": self._node_id,
            **self.get_graph_summary(),
            **self._stats,
        }
