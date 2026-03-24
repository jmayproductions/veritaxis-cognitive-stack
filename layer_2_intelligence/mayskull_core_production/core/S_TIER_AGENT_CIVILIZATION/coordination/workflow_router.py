# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Workflow Router
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class RoutingStrategy(str, Enum):
    """Workflow routing strategies."""
    DIRECT = "direct"
    PATTERN = "pattern"
    CAPABILITY = "capability"
    PRIORITY = "priority"
    CONTENT = "content"
    FALLBACK_CHAIN = "fallback_chain"


@dataclass
class Route:
    """A routing rule."""
    route_id: str
    name: str
    pattern: str
    target_id: str
    strategy: RoutingStrategy
    priority: int = 50
    conditions: Dict[str, Any] = field(default_factory=dict)
    enabled: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RoutingDecision:
    """Result of routing decision."""
    decision_id: str
    source: str
    target: str
    route_used: str
    strategy: RoutingStrategy
    decided_at: datetime
    fallbacks: List[str] = field(default_factory=list)


class WorkflowRouter:
    """
    Routes workflows to appropriate handlers.
    
    Provides:
    - Pattern matching
    - Capability routing
    - Fallback chains
    """
    
    def __init__(self, default_target: Optional[str] = None):
        self._routes: Dict[str, Route] = {}
        self._by_pattern: Dict[str, List[str]] = {}
        self._handlers: Dict[str, str] = {}  # target -> handler_id
        self._fallbacks: Dict[str, List[str]] = {}
        self._default_target = default_target
        self._decision_history: List[RoutingDecision] = []
        self._content_routers: Dict[str, Callable] = {}
    
    def add_route(self, route: Route) -> None:
        """Add a routing rule."""
        self._routes[route.route_id] = route
        
        if route.pattern not in self._by_pattern:
            self._by_pattern[route.pattern] = []
        self._by_pattern[route.pattern].append(route.route_id)
    
    def create_route(
        self,
        name: str,
        pattern: str,
        target_id: str,
        strategy: RoutingStrategy = RoutingStrategy.PATTERN,
        priority: int = 50,
    ) -> Route:
        """Create and add a route."""
        route = Route(
            route_id=str(uuid.uuid4()),
            name=name,
            pattern=pattern,
            target_id=target_id,
            strategy=strategy,
            priority=priority,
        )
        self.add_route(route)
        return route
    
    def set_fallback_chain(
        self,
        primary: str,
        fallbacks: List[str],
    ) -> None:
        """Set fallback chain for a target."""
        self._fallbacks[primary] = fallbacks
    
    def register_content_router(
        self,
        name: str,
        router: Callable[[Dict[str, Any]], Optional[str]],
    ) -> None:
        """Register content-based router."""
        self._content_routers[name] = router
    
    def route(
        self,
        source: str,
        context: Dict[str, Any],
        strategy: Optional[RoutingStrategy] = None,
    ) -> RoutingDecision:
        """Route a workflow."""
        # Try different strategies
        target = None
        route_used = None
        fallbacks = []
        
        # Check direct mapping
        if strategy == RoutingStrategy.DIRECT or not strategy:
            if source in self._handlers:
                target = self._handlers[source]
                route_used = "direct"
        
        # Pattern matching
        if not target:
            for pattern, route_ids in self._by_pattern.items():
                if self._matches_pattern(source, pattern):
                    for rid in route_ids:
                        route = self._routes.get(rid)
                        if route and route.enabled:
                            if self._check_conditions(route.conditions, context):
                                target = route.target_id
                                route_used = route.route_id
                                break
                    if target:
                        break
        
        # Content-based routing
        if not target and strategy == RoutingStrategy.CONTENT:
            for name, router in self._content_routers.items():
                try:
                    result = router(context)
                    if result:
                        target = result
                        route_used = f"content:{name}"
                        break
                except Exception:
                    pass
        
        # Fallback to default
        if not target and self._default_target:
            target = self._default_target
            route_used = "default"
        
        # Get fallbacks
        if target and target in self._fallbacks:
            fallbacks = self._fallbacks[target]
        
        decision = RoutingDecision(
            decision_id=str(uuid.uuid4()),
            source=source,
            target=target or "unrouted",
            route_used=route_used or "none",
            strategy=strategy or RoutingStrategy.PATTERN,
            decided_at=datetime.now(),
            fallbacks=fallbacks,
        )
        
        self._decision_history.append(decision)
        
        return decision
    
    def _matches_pattern(self, source: str, pattern: str) -> bool:
        """Check if source matches pattern."""
        if pattern == "*":
            return True
        if pattern.endswith("*"):
            return source.startswith(pattern[:-1])
        if pattern.startswith("*"):
            return source.endswith(pattern[1:])
        return source == pattern
    
    def _check_conditions(
        self,
        conditions: Dict[str, Any],
        context: Dict[str, Any],
    ) -> bool:
        """Check if conditions are met."""
        for key, expected in conditions.items():
            actual = context.get(key)
            if actual != expected:
                return False
        return True
    
    def try_fallback(
        self,
        decision: RoutingDecision,
        failed_target: str,
    ) -> Optional[str]:
        """Try next fallback target."""
        if failed_target in decision.fallbacks:
            idx = decision.fallbacks.index(failed_target)
            if idx + 1 < len(decision.fallbacks):
                return decision.fallbacks[idx + 1]
        
        if decision.target == failed_target and decision.fallbacks:
            return decision.fallbacks[0]
        
        return None
    
    def get_routes_for_target(self, target_id: str) -> List[Route]:
        """Get all routes to a target."""
        return [r for r in self._routes.values() if r.target_id == target_id]
    
    def disable_route(self, route_id: str) -> bool:
        """Disable a route."""
        if route_id in self._routes:
            self._routes[route_id].enabled = False
            return True
        return False
    
    def enable_route(self, route_id: str) -> bool:
        """Enable a route."""
        if route_id in self._routes:
            self._routes[route_id].enabled = True
            return True
        return False
    
    def get_routing_stats(self) -> Dict[str, Any]:
        """Get routing statistics."""
        by_target = {}
        for d in self._decision_history:
            by_target[d.target] = by_target.get(d.target, 0) + 1
        
        return {
            "total_routes": len(self._routes),
            "enabled_routes": sum(1 for r in self._routes.values() if r.enabled),
            "total_decisions": len(self._decision_history),
            "by_target": by_target,
            "fallback_chains": len(self._fallbacks),
        }
