# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Cognitive Router
# ═══════════════════════════════════════════════════════════════════════════════

"""
Cognitive router.

Routes cognitive tasks across the intelligence network.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class RoutingStrategy(Enum):
    """Routing strategies."""
    TRUST_WEIGHTED = "trust_weighted"
    CAPABILITY_MATCH = "capability_match"
    LOAD_BALANCED = "load_balanced"
    LATENCY_OPTIMIZED = "latency_optimized"
    LOCALITY_AWARE = "locality_aware"
    COGNITIVE_SCORE = "cognitive_score"


class RouteStatus(Enum):
    """Route statuses."""
    ACTIVE = "active"
    DEGRADED = "degraded"
    FAILED = "failed"
    REROUTING = "rerouting"


@dataclass
class CognitiveRoute:
    """Cognitive task route."""
    id: str
    source: str
    destination: str
    task_type: str
    strategy: RoutingStrategy
    path: List[str]
    status: RouteStatus = RouteStatus.ACTIVE
    latency_ms: float = 0.0
    trust_score: float = 1.0
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class NodeMetrics:
    """Node routing metrics."""
    node_id: str
    trust_score: float = 1.0
    load: float = 0.0
    latency_ms: float = 0.0
    capabilities: Set[str] = field(default_factory=set)
    locality: str = "default"


class CognitiveRouter:
    """
    Cognitive router.
    
    Routes cognitive tasks across the network.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._routes: Dict[str, CognitiveRoute] = {}
        self._node_metrics: Dict[str, NodeMetrics] = {}
        
        # Routing tables
        self._adjacency: Dict[str, Set[str]] = {}
        self._edge_weights: Dict[tuple, float] = {}
        
        # Strategy
        self._strategy = RoutingStrategy.COGNITIVE_SCORE
        
        # Statistics
        self._stats = {
            "routes_created": 0,
            "routes_failed": 0,
            "reroutes": 0,
        }
    
    def register_node(
        self,
        node_id: str,
        trust_score: float = 1.0,
        capabilities: Optional[Set[str]] = None,
        locality: str = "default",
    ) -> NodeMetrics:
        """Register node for routing."""
        metrics = NodeMetrics(
            node_id=node_id,
            trust_score=trust_score,
            capabilities=capabilities or set(),
            locality=locality,
        )
        
        self._node_metrics[node_id] = metrics
        
        if node_id not in self._adjacency:
            self._adjacency[node_id] = set()
        
        return metrics
    
    def add_link(
        self,
        source: str,
        target: str,
        weight: float = 1.0,
    ) -> Dict[str, Any]:
        """Add routing link."""
        if source not in self._adjacency:
            self._adjacency[source] = set()
        
        self._adjacency[source].add(target)
        self._edge_weights[(source, target)] = weight
        
        return {"added": True, "source": source, "target": target}
    
    def route(
        self,
        task_type: str,
        destination: Optional[str] = None,
        required_capabilities: Optional[Set[str]] = None,
        strategy: Optional[RoutingStrategy] = None,
    ) -> CognitiveRoute:
        """Route cognitive task."""
        strategy = strategy or self._strategy
        
        # Find destination if not specified
        if not destination:
            destination = self._find_best_node(
                task_type,
                required_capabilities or set(),
                strategy,
            )
        
        # Find path
        path = self._find_path(self._node_id, destination, strategy)
        
        route_id = f"route-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
        
        route = CognitiveRoute(
            id=route_id,
            source=self._node_id,
            destination=destination,
            task_type=task_type,
            strategy=strategy,
            path=path,
            latency_ms=self._estimate_latency(path),
            trust_score=self._compute_path_trust(path),
        )
        
        self._routes[route_id] = route
        self._stats["routes_created"] += 1
        
        return route
    
    def _find_best_node(
        self,
        task_type: str,
        required_capabilities: Set[str],
        strategy: RoutingStrategy,
    ) -> str:
        """Find best node for task."""
        candidates = []
        
        for node_id, metrics in self._node_metrics.items():
            if node_id == self._node_id:
                continue
            
            # Check capabilities
            if required_capabilities and not required_capabilities.issubset(metrics.capabilities):
                continue
            
            candidates.append((node_id, metrics))
        
        if not candidates:
            return self._node_id  # Fallback to self
        
        # Score candidates by strategy
        if strategy == RoutingStrategy.TRUST_WEIGHTED:
            candidates.sort(key=lambda x: x[1].trust_score, reverse=True)
        elif strategy == RoutingStrategy.LOAD_BALANCED:
            candidates.sort(key=lambda x: x[1].load)
        elif strategy == RoutingStrategy.LATENCY_OPTIMIZED:
            candidates.sort(key=lambda x: x[1].latency_ms)
        elif strategy == RoutingStrategy.COGNITIVE_SCORE:
            # Combined score
            candidates.sort(
                key=lambda x: x[1].trust_score * (1 - x[1].load) / max(x[1].latency_ms, 1),
                reverse=True,
            )
        
        return candidates[0][0]
    
    def _find_path(
        self,
        source: str,
        destination: str,
        strategy: RoutingStrategy,
    ) -> List[str]:
        """Find path between nodes."""
        if source == destination:
            return [source]
        
        visited = {source}
        queue = [(source, [source])]
        
        while queue:
            current, path = queue.pop(0)
            
            for neighbor in self._adjacency.get(current, set()):
                if neighbor == destination:
                    return path + [neighbor]
                
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        
        # No path found
        return [source, destination]
    
    def _estimate_latency(self, path: List[str]) -> float:
        """Estimate path latency."""
        total = 0.0
        
        for node_id in path:
            metrics = self._node_metrics.get(node_id)
            if metrics:
                total += metrics.latency_ms
        
        return total
    
    def _compute_path_trust(self, path: List[str]) -> float:
        """Compute path trust score."""
        if not path:
            return 0.0
        
        trust = 1.0
        
        for node_id in path:
            metrics = self._node_metrics.get(node_id)
            if metrics:
                trust *= metrics.trust_score
        
        return trust
    
    def reroute(
        self,
        route_id: str,
    ) -> Optional[CognitiveRoute]:
        """Reroute failed route."""
        if route_id not in self._routes:
            return None
        
        old_route = self._routes[route_id]
        old_route.status = RouteStatus.REROUTING
        
        # Create new route
        new_route = self.route(
            old_route.task_type,
            old_route.destination,
            strategy=old_route.strategy,
        )
        
        self._stats["reroutes"] += 1
        
        return new_route
    
    def mark_failed(
        self,
        route_id: str,
    ) -> Dict[str, Any]:
        """Mark route as failed."""
        if route_id not in self._routes:
            return {"marked": False, "reason": "not_found"}
        
        self._routes[route_id].status = RouteStatus.FAILED
        self._stats["routes_failed"] += 1
        
        return {"marked": True, "route_id": route_id}
    
    def update_metrics(
        self,
        node_id: str,
        load: Optional[float] = None,
        latency_ms: Optional[float] = None,
        trust_score: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Update node metrics."""
        if node_id not in self._node_metrics:
            return {"updated": False, "reason": "not_found"}
        
        metrics = self._node_metrics[node_id]
        
        if load is not None:
            metrics.load = load
        if latency_ms is not None:
            metrics.latency_ms = latency_ms
        if trust_score is not None:
            metrics.trust_score = trust_score
        
        return {"updated": True, "node_id": node_id}
    
    def get_route(
        self,
        route_id: str,
    ) -> Optional[CognitiveRoute]:
        """Get route by ID."""
        return self._routes.get(route_id)
    
    def set_strategy(self, strategy: RoutingStrategy) -> None:
        """Set default routing strategy."""
        self._strategy = strategy
    
    def get_stats(self) -> Dict[str, Any]:
        """Get router statistics."""
        return {
            "node_id": self._node_id,
            "registered_nodes": len(self._node_metrics),
            "active_routes": len([r for r in self._routes.values() if r.status == RouteStatus.ACTIVE]),
            "strategy": self._strategy.value,
            **self._stats,
        }
