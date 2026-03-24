# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Mesh Routing
# ═══════════════════════════════════════════════════════════════════════════════

"""
Mesh routing for distributed intelligence.

Routes messages through the mesh network.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class RoutingAlgorithm(Enum):
    """Routing algorithms."""
    SHORTEST_PATH = "shortest_path"
    TRUST_WEIGHTED = "trust_weighted"
    LOAD_BALANCED = "load_balanced"
    FLOOD = "flood"
    GOSSIP = "gossip"


class RouteQuality(Enum):
    """Route quality levels."""
    OPTIMAL = "optimal"
    SUBOPTIMAL = "suboptimal"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"


@dataclass
class MeshRoute:
    """Route through mesh."""
    id: str
    source: str
    destination: str
    path: List[str]
    algorithm: RoutingAlgorithm
    quality: RouteQuality
    hops: int
    latency_estimate_ms: float = 0.0
    created_at: datetime = field(default_factory=datetime.now)


class MeshRouting:
    """
    Mesh routing manager.
    
    Handles routing through mesh network.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._routing_table: Dict[str, MeshRoute] = {}
        self._neighbor_metrics: Dict[str, Dict[str, float]] = {}
        self._algorithm = RoutingAlgorithm.SHORTEST_PATH
        
        # Routing settings
        self._max_hops = 10
        self._route_ttl_seconds = 300
        
        # Statistics
        self._stats = {
            "routes_calculated": 0,
            "routes_cached": 0,
            "route_failures": 0,
        }
    
    def set_algorithm(self, algorithm: RoutingAlgorithm) -> None:
        """Set routing algorithm."""
        self._algorithm = algorithm
    
    def update_neighbor_metrics(
        self,
        neighbor: str,
        metrics: Dict[str, float],
    ) -> None:
        """Update metrics for neighbor."""
        self._neighbor_metrics[neighbor] = metrics
    
    def calculate_route(
        self,
        destination: str,
        topology: Dict[str, Set[str]],
        algorithm: Optional[RoutingAlgorithm] = None,
    ) -> Optional[MeshRoute]:
        """Calculate route to destination."""
        self._stats["routes_calculated"] += 1
        
        algorithm = algorithm or self._algorithm
        
        # Find path
        path = self._find_path(
            self._node_id,
            destination,
            topology,
            algorithm,
        )
        
        if not path:
            self._stats["route_failures"] += 1
            return None
        
        # Assess quality
        quality = RouteQuality.OPTIMAL if len(path) <= 3 else RouteQuality.SUBOPTIMAL
        
        route = MeshRoute(
            id=f"RT-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            source=self._node_id,
            destination=destination,
            path=path,
            algorithm=algorithm,
            quality=quality,
            hops=len(path) - 1,
            latency_estimate_ms=self._estimate_latency(path),
        )
        
        # Cache route
        self._routing_table[destination] = route
        self._stats["routes_cached"] += 1
        
        return route
    
    def _find_path(
        self,
        source: str,
        destination: str,
        topology: Dict[str, Set[str]],
        algorithm: RoutingAlgorithm,
    ) -> List[str]:
        """Find path using algorithm."""
        if source not in topology or destination not in topology:
            return []
        
        if algorithm == RoutingAlgorithm.SHORTEST_PATH:
            return self._bfs_path(source, destination, topology)
        elif algorithm == RoutingAlgorithm.TRUST_WEIGHTED:
            return self._trust_weighted_path(source, destination, topology)
        else:
            return self._bfs_path(source, destination, topology)
    
    def _bfs_path(
        self,
        source: str,
        destination: str,
        topology: Dict[str, Set[str]],
    ) -> List[str]:
        """BFS shortest path."""
        if source == destination:
            return [source]
        
        visited = {source}
        queue = [(source, [source])]
        
        while queue:
            current, path = queue.pop(0)
            
            if len(path) > self._max_hops:
                continue
            
            for neighbor in topology.get(current, set()):
                if neighbor == destination:
                    return path + [neighbor]
                
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        
        return []
    
    def _trust_weighted_path(
        self,
        source: str,
        destination: str,
        topology: Dict[str, Set[str]],
    ) -> List[str]:
        """Trust-weighted path (Dijkstra variant)."""
        # Simplified - in production use full Dijkstra
        return self._bfs_path(source, destination, topology)
    
    def _estimate_latency(self, path: List[str]) -> float:
        """Estimate path latency."""
        total = 0.0
        
        for i in range(len(path) - 1):
            metrics = self._neighbor_metrics.get(path[i], {})
            total += metrics.get("latency_ms", 10.0)
        
        return total
    
    def get_route(
        self,
        destination: str,
    ) -> Optional[MeshRoute]:
        """Get cached route."""
        route = self._routing_table.get(destination)
        
        if route:
            # Check TTL
            age = (datetime.now() - route.created_at).total_seconds()
            if age > self._route_ttl_seconds:
                del self._routing_table[destination]
                return None
        
        return route
    
    def get_next_hop(
        self,
        destination: str,
    ) -> Optional[str]:
        """Get next hop for destination."""
        route = self.get_route(destination)
        
        if route and len(route.path) > 1:
            return route.path[1]
        
        return None
    
    def invalidate_route(
        self,
        destination: str,
    ) -> Dict[str, Any]:
        """Invalidate cached route."""
        if destination in self._routing_table:
            del self._routing_table[destination]
            return {"invalidated": True}
        return {"invalidated": False}
    
    def invalidate_routes_through(
        self,
        node_id: str,
    ) -> int:
        """Invalidate routes passing through node."""
        to_remove = [
            dest for dest, route in self._routing_table.items()
            if node_id in route.path
        ]
        
        for dest in to_remove:
            del self._routing_table[dest]
        
        return len(to_remove)
    
    def get_all_routes(self) -> List[MeshRoute]:
        """Get all cached routes."""
        return list(self._routing_table.values())
    
    def get_stats(self) -> Dict[str, Any]:
        """Get routing statistics."""
        return {
            "node_id": self._node_id,
            "algorithm": self._algorithm.value,
            "cached_routes": len(self._routing_table),
            "neighbors_tracked": len(self._neighbor_metrics),
            **self._stats,
        }
