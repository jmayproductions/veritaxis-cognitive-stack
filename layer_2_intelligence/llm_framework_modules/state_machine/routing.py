"""
Routing

Conditional routing and dynamic path selection.
"""

from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum


class RoutingCondition(Enum):
    """Standard routing conditions"""
    ALWAYS = "always"
    NEVER = "never"
    IF_TRUE = "if_true"
    IF_FALSE = "if_false"
    IF_EQUALS = "if_equals"
    IF_CONTAINS = "if_contains"


@dataclass
class Router:
    """
    Base router for conditional edge selection.
    
    Routes execution to different nodes based on conditions.
    """
    router_id: str
    routes: Dict[str, Callable] = field(default_factory=dict)
    default_route: Optional[str] = None
    
    def add_route(
        self,
        route_name: str,
        condition: Callable[[Dict[str, Any]], bool]
    ) -> None:
        """Add conditional route"""
        self.routes[route_name] = condition
    
    def select_route(self, state: Dict[str, Any]) -> Optional[str]:
        """Select route based on state"""
        # Check routes in order
        for route_name, condition in self.routes.items():
            try:
                if condition(state):
                    return route_name
            except Exception:
                continue
        
        # Return default if no match
        return self.default_route


class ConditionalRouter:
    """
    Router with predefined conditions.
    
    Simplifies common routing patterns.
    """
    
    def __init__(self, router_id: str):
        self.router_id = router_id
        self.routes: List[tuple] = []  # (target_node, condition_type, field, value)
    
    def add_condition(
        self,
        target_node: str,
        condition_type: RoutingCondition,
        field: Optional[str] = None,
        value: Any = None
    ) -> None:
        """Add condition for routing"""
        self.routes.append((target_node, condition_type, field, value))
    
    def route(self, state: Dict[str, Any]) -> Optional[str]:
        """Determine route based on conditions"""
        for target_node, condition_type, field, value in self.routes:
            if condition_type == RoutingCondition.ALWAYS:
                return target_node
            
            elif condition_type == RoutingCondition.IF_TRUE and field:
                if state.get(field) is True:
                    return target_node
            
            elif condition_type == RoutingCondition.IF_FALSE and field:
                if state.get(field) is False:
                    return target_node
            
            elif condition_type == RoutingCondition.IF_EQUALS and field:
                if state.get(field) == value:
                    return target_node
            
            elif condition_type == RoutingCondition.IF_CONTAINS and field:
                field_value = state.get(field)
                if field_value and value in field_value:
                    return target_node
        
        return None


class DynamicRouter:
    """
    Router with dynamic route selection.
    
    Uses custom logic to determine routes at runtime.
    """
    
    def __init__(
        self,
        router_id: str,
        routing_function: Callable[[Dict[str, Any]], str]
    ):
        self.router_id = router_id
        self.routing_function = routing_function
        
        # Tracking
        self.route_counts: Dict[str, int] = {}
    
    def route(self, state: Dict[str, Any]) -> str:
        """Determine route dynamically"""
        selected_route = self.routing_function(state)
        
        # Track route usage
        if selected_route not in self.route_counts:
            self.route_counts[selected_route] = 0
        self.route_counts[selected_route] += 1
        
        return selected_route
    
    def get_route_stats(self) -> Dict[str, Any]:
        """Get routing statistics"""
        total_routes = sum(self.route_counts.values())
        
        return {
            'router_id': self.router_id,
            'total_routings': total_routes,
            'route_counts': self.route_counts,
            'route_distribution': {
                route: count / total_routes
                for route, count in self.route_counts.items()
            } if total_routes > 0 else {}
        }
