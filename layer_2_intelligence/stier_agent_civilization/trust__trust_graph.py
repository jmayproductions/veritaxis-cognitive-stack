# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Trust Graph
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Set
import uuid


@dataclass
class TrustEdge:
    """An edge in the trust graph."""
    edge_id: str
    source_id: str
    target_id: str
    trust_value: float  # 0.0 to 1.0
    confidence: float  # How confident in this trust assessment
    relationship_type: str = "general"
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    evidence: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TrustPath:
    """A path through the trust graph."""
    path_id: str
    source_id: str
    target_id: str
    edges: List[TrustEdge]
    aggregate_trust: float
    path_length: int


class TrustGraph:
    """
    Graph-based trust relationships between agents.
    
    Provides:
    - Trust edges
    - Trust paths
    - Transitive trust
    """
    
    def __init__(self, decay_rate: float = 0.01):
        self._edges: Dict[str, TrustEdge] = {}
        self._outgoing: Dict[str, List[str]] = {}  # source -> edge_ids
        self._incoming: Dict[str, List[str]] = {}  # target -> edge_ids
        self._decay_rate = decay_rate
    
    def add_edge(
        self,
        source_id: str,
        target_id: str,
        trust_value: float,
        confidence: float = 1.0,
        relationship_type: str = "general",
    ) -> TrustEdge:
        """Add or update a trust edge."""
        # Check for existing edge
        existing = self.get_edge(source_id, target_id)
        if existing:
            existing.trust_value = trust_value
            existing.confidence = confidence
            existing.updated_at = datetime.now()
            return existing
        
        edge = TrustEdge(
            edge_id=str(uuid.uuid4()),
            source_id=source_id,
            target_id=target_id,
            trust_value=max(0.0, min(1.0, trust_value)),
            confidence=max(0.0, min(1.0, confidence)),
            relationship_type=relationship_type,
        )
        
        self._edges[edge.edge_id] = edge
        
        if source_id not in self._outgoing:
            self._outgoing[source_id] = []
        self._outgoing[source_id].append(edge.edge_id)
        
        if target_id not in self._incoming:
            self._incoming[target_id] = []
        self._incoming[target_id].append(edge.edge_id)
        
        return edge
    
    def get_edge(
        self,
        source_id: str,
        target_id: str,
    ) -> Optional[TrustEdge]:
        """Get edge between two nodes."""
        edge_ids = self._outgoing.get(source_id, [])
        for eid in edge_ids:
            edge = self._edges.get(eid)
            if edge and edge.target_id == target_id:
                return edge
        return None
    
    def remove_edge(self, source_id: str, target_id: str) -> bool:
        """Remove a trust edge."""
        edge = self.get_edge(source_id, target_id)
        if not edge:
            return False
        
        del self._edges[edge.edge_id]
        self._outgoing[source_id].remove(edge.edge_id)
        self._incoming[target_id].remove(edge.edge_id)
        
        return True
    
    def get_direct_trust(
        self,
        source_id: str,
        target_id: str,
    ) -> Optional[float]:
        """Get direct trust value."""
        edge = self.get_edge(source_id, target_id)
        return edge.trust_value if edge else None
    
    def get_trustees(self, source_id: str) -> List[tuple[str, float]]:
        """Get all agents trusted by source."""
        edge_ids = self._outgoing.get(source_id, [])
        result = []
        for eid in edge_ids:
            edge = self._edges.get(eid)
            if edge:
                result.append((edge.target_id, edge.trust_value))
        return result
    
    def get_trustors(self, target_id: str) -> List[tuple[str, float]]:
        """Get all agents that trust target."""
        edge_ids = self._incoming.get(target_id, [])
        result = []
        for eid in edge_ids:
            edge = self._edges.get(eid)
            if edge:
                result.append((edge.source_id, edge.trust_value))
        return result
    
    def find_path(
        self,
        source_id: str,
        target_id: str,
        max_depth: int = 5,
    ) -> Optional[TrustPath]:
        """Find a trust path between two nodes."""
        if source_id == target_id:
            return None
        
        # BFS for shortest path
        queue = [(source_id, [])]
        visited = {source_id}
        
        while queue:
            current, path = queue.pop(0)
            
            if len(path) >= max_depth:
                continue
            
            for edge_id in self._outgoing.get(current, []):
                edge = self._edges.get(edge_id)
                if not edge:
                    continue
                
                new_path = path + [edge]
                
                if edge.target_id == target_id:
                    return TrustPath(
                        path_id=str(uuid.uuid4()),
                        source_id=source_id,
                        target_id=target_id,
                        edges=new_path,
                        aggregate_trust=self._calculate_path_trust(new_path),
                        path_length=len(new_path),
                    )
                
                if edge.target_id not in visited:
                    visited.add(edge.target_id)
                    queue.append((edge.target_id, new_path))
        
        return None
    
    def _calculate_path_trust(self, edges: List[TrustEdge]) -> float:
        """Calculate aggregate trust for a path."""
        if not edges:
            return 0.0
        
        # Multiply trust values with decay
        trust = 1.0
        for i, edge in enumerate(edges):
            decay = (1 - self._decay_rate) ** i
            trust *= edge.trust_value * decay
        
        return trust
    
    def get_transitive_trust(
        self,
        source_id: str,
        target_id: str,
        max_depth: int = 3,
    ) -> float:
        """Get transitive trust between two nodes."""
        # Direct trust
        direct = self.get_direct_trust(source_id, target_id)
        if direct is not None:
            return direct
        
        # Find path
        path = self.find_path(source_id, target_id, max_depth)
        if path:
            return path.aggregate_trust
        
        return 0.0
    
    def get_aggregate_incoming_trust(self, agent_id: str) -> float:
        """Get aggregate trust from all trustors."""
        trustors = self.get_trustors(agent_id)
        if not trustors:
            return 0.0
        
        total = sum(trust for _, trust in trustors)
        return total / len(trustors)
    
    def get_mutual_trust(
        self,
        agent_a: str,
        agent_b: str,
    ) -> float:
        """Get mutual trust between two agents."""
        trust_ab = self.get_direct_trust(agent_a, agent_b) or 0.0
        trust_ba = self.get_direct_trust(agent_b, agent_a) or 0.0
        return (trust_ab + trust_ba) / 2
    
    def apply_decay(self) -> int:
        """Apply decay to all edges."""
        count = 0
        for edge in self._edges.values():
            old_value = edge.trust_value
            edge.trust_value = max(0.0, old_value * (1 - self._decay_rate))
            if edge.trust_value != old_value:
                count += 1
        return count
    
    def get_clusters(self, min_trust: float = 0.5) -> List[Set[str]]:
        """Get trust clusters (high mutual trust groups)."""
        clusters = []
        all_nodes = set(self._outgoing.keys()) | set(self._incoming.keys())
        visited = set()
        
        for node in all_nodes:
            if node in visited:
                continue
            
            cluster = self._expand_cluster(node, min_trust, visited)
            if len(cluster) > 1:
                clusters.append(cluster)
        
        return clusters
    
    def _expand_cluster(
        self,
        start: str,
        min_trust: float,
        visited: Set[str],
    ) -> Set[str]:
        """Expand a cluster from a starting node."""
        cluster = {start}
        queue = [start]
        visited.add(start)
        
        while queue:
            current = queue.pop(0)
            
            for target, trust in self.get_trustees(current):
                if target in visited:
                    continue
                if trust >= min_trust:
                    mutual = self.get_mutual_trust(current, target)
                    if mutual >= min_trust:
                        cluster.add(target)
                        queue.append(target)
                        visited.add(target)
        
        return cluster
    
    def get_stats(self) -> Dict[str, Any]:
        """Get trust graph statistics."""
        nodes = set(self._outgoing.keys()) | set(self._incoming.keys())
        
        trust_values = [e.trust_value for e in self._edges.values()]
        avg_trust = sum(trust_values) / len(trust_values) if trust_values else 0.0
        
        return {
            "nodes": len(nodes),
            "edges": len(self._edges),
            "avg_trust": avg_trust,
            "clusters": len(self.get_clusters()),
            "decay_rate": self._decay_rate,
        }
