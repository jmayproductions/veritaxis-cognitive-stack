# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Routing Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Cognitive routing engine.

Routes tasks and requests through the distributed network.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Callable


class RoutingStrategy(Enum):
    """Routing strategies."""
    TRUST_BASED = "trust_based"
    CAPABILITY_BASED = "capability_based"
    LOAD_BALANCED = "load_balanced"
    LATENCY_OPTIMIZED = "latency_optimized"
    LOCALITY_AWARE = "locality_aware"
    COGNITIVE_SCORE = "cognitive_score"


class RouteStatus(Enum):
    """Route statuses."""
    ACTIVE = "active"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"


@dataclass
class Route:
    """Route definition."""
    id: str
    source: str
    destination: str
    path: List[str]
    strategy: RoutingStrategy
    status: RouteStatus = RouteStatus.ACTIVE
    latency_ms: float = 0.0
    trust_score: float = 1.0


class RoutingEngine:
    """
    Cognitive routing engine.
    
    Routes requests through the distributed network.
    """
    
    def __init__(self):
        self._routes: Dict[str, Route] = {}
        self._routing_table: Dict[str, Dict[str, Route]] = {}
        self._node_metrics: Dict[str, Dict[str, float]] = {}
        self._strategy = RoutingStrategy.TRUST_BASED
        
        # Custom routers
        self._custom_routers: Dict[str, Callable] = {}
        
        # Statistics
        self._stats = {
            "routes_calculated": 0,
            "routes_cached": 0,
            "route_failures": 0,
        }
    
    def set_strategy(self, strategy: RoutingStrategy) -> None:
        """Set default routing strategy."""
        self._strategy = strategy
    
    def register_node_metrics(
        self,
        node_id: str,
        metrics: Dict[str, float],
    ) -> None:
        """Register node metrics for routing decisions."""
        self._node_metrics[node_id] = metrics
    
    def calculate_route(
        self,
        source: str,
        destination: str,
        strategy: Optional[RoutingStrategy] = None,
    ) -> Optional[Route]:
        """Calculate route between nodes."""
        self._stats["routes_calculated"] += 1
        
        strategy = strategy or self._strategy
        
        # Check cache
        cache_key = f"{source}->{destination}"
        if cache_key in self._routing_table:
            cached = self._routing_table[cache_key].get(strategy.value)
            if cached and cached.status == RouteStatus.ACTIVE:
                return cached
        
        # Calculate new route
        path = self._find_path(source, destination, strategy)
        
        if not path:
            self._stats["route_failures"] += 1
            return None
        
        route = Route(
            id=f"RT-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            source=source,
            destination=destination,
            path=path,
            strategy=strategy,
            latency_ms=self._estimate_latency(path),
            trust_score=self._calculate_path_trust(path),
        )
        
        # Cache route
        if cache_key not in self._routing_table:
            self._routing_table[cache_key] = {}
        self._routing_table[cache_key][strategy.value] = route
        self._routes[route.id] = route
        self._stats["routes_cached"] += 1
        
        return route
    
    def _find_path(
        self,
        source: str,
        destination: str,
        strategy: RoutingStrategy,
    ) -> List[str]:
        """Find path using strategy."""
        if source == destination:
            return [source]
        
        # Simple direct path for now
        # In production, implement full pathfinding
        return [source, destination]
    
    def _estimate_latency(self, path: List[str]) -> float:
        """Estimate path latency."""
        total = 0.0
        
        for i in range(len(path) - 1):
            node = path[i]
            metrics = self._node_metrics.get(node, {})
            total += metrics.get("latency_ms", 10.0)
        
        return total
    
    def _calculate_path_trust(self, path: List[str]) -> float:
        """Calculate aggregate trust score for path."""
        if not path:
            return 0.0
        
        trust_scores = []
        
        for node in path:
            metrics = self._node_metrics.get(node, {})
            trust_scores.append(metrics.get("trust_score", 1.0))
        
        # Minimum trust in chain
        return min(trust_scores) if trust_scores else 0.0
    
    def route_request(
        self,
        request: Dict[str, Any],
        available_nodes: List[str],
    ) -> Optional[str]:
        """Route request to best node."""
        if not available_nodes:
            return None
        
        strategy = request.get("routing_strategy", self._strategy)
        
        if strategy == RoutingStrategy.TRUST_BASED:
            return self._route_by_trust(available_nodes)
        elif strategy == RoutingStrategy.CAPABILITY_BASED:
            return self._route_by_capability(request, available_nodes)
        elif strategy == RoutingStrategy.LOAD_BALANCED:
            return self._route_by_load(available_nodes)
        elif strategy == RoutingStrategy.COGNITIVE_SCORE:
            return self._route_by_cognitive(available_nodes)
        else:
            return available_nodes[0]
    
    def _route_by_trust(self, nodes: List[str]) -> Optional[str]:
        """Route to highest trust node."""
        scored = []
        
        for node in nodes:
            metrics = self._node_metrics.get(node, {})
            scored.append((node, metrics.get("trust_score", 0.5)))
        
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[0][0] if scored else None
    
    def _route_by_capability(
        self,
        request: Dict[str, Any],
        nodes: List[str],
    ) -> Optional[str]:
        """Route by capability match."""
        required = set(request.get("required_capabilities", []))
        
        for node in nodes:
            metrics = self._node_metrics.get(node, {})
            caps = set(metrics.get("capabilities", []))
            if required <= caps:
                return node
        
        return nodes[0] if nodes else None
    
    def _route_by_load(self, nodes: List[str]) -> Optional[str]:
        """Route to least loaded node."""
        scored = []
        
        for node in nodes:
            metrics = self._node_metrics.get(node, {})
            scored.append((node, metrics.get("load", 0.5)))
        
        scored.sort(key=lambda x: x[1])
        return scored[0][0] if scored else None
    
    def _route_by_cognitive(self, nodes: List[str]) -> Optional[str]:
        """Route by cognitive score."""
        scored = []
        
        for node in nodes:
            metrics = self._node_metrics.get(node, {})
            scored.append((node, metrics.get("cognitive_score", 0.5)))
        
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[0][0] if scored else None
    
    def register_custom_router(
        self,
        name: str,
        router: Callable,
    ) -> None:
        """Register custom router."""
        self._custom_routers[name] = router
    
    def invalidate_route(self, route_id: str) -> Dict[str, Any]:
        """Invalidate a route."""
        if route_id not in self._routes:
            return {"invalidated": False, "reason": "route_not_found"}
        
        route = self._routes[route_id]
        route.status = RouteStatus.UNAVAILABLE
        
        return {"invalidated": True, "route_id": route_id}
    
    def get_route(self, route_id: str) -> Optional[Route]:
        """Get route by ID."""
        return self._routes.get(route_id)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get routing statistics."""
        return {
            "strategy": self._strategy.value,
            "cached_routes": len(self._routes),
            "nodes_tracked": len(self._node_metrics),
            **self._stats,
        }
