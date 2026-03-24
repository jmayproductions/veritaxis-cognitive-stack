"""
🔀 Conditional Routing System
Production-grade dynamic routing with multiple strategies, conditions, and fallback handling

Based on: Oshin M. Learning LangChain 2025 (Conditional routing and dynamic workflow patterns)
Function #6 from LangChain/LangGraph 2025
"""

import asyncio
import logging
import re
from typing import Dict, List, Any, Optional, Callable, Union, Pattern
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class RoutingStrategy(Enum):
    """Routing strategy types"""
    CONDITION = "condition"          # Route based on conditions
    SEMANTIC = "semantic"            # Route based on content similarity
    PRIORITY = "priority"            # Route based on priority/ranking
    ROUND_ROBIN = "round_robin"      # Distribute evenly
    RANDOM = "random"                # Random selection
    LOAD_BALANCED = "load_balanced"  # Balance by load metrics


class RouteType(Enum):
    """Types of routes"""
    SINGLE = "single"          # Single destination
    MULTIPLE = "multiple"      # Multiple destinations (parallel)
    SEQUENTIAL = "sequential"  # Chain of destinations
    CONDITIONAL = "conditional"# Conditional branching


class MatchMode(Enum):
    """Condition matching modes"""
    ALL = "all"      # All conditions must match (AND)
    ANY = "any"      # Any condition can match (OR)
    NONE = "none"    # No conditions should match (NOT)
    CUSTOM = "custom"# Custom logic


@dataclass
class Condition:
    """A routing condition"""
    field: str
    operator: str  # eq, ne, gt, lt, gte, lte, in, not_in, contains, regex, exists
    value: Any
    description: Optional[str] = None
    
    def evaluate(self, data: Dict[str, Any]) -> bool:
        """
        Evaluate condition against data
        
        Returns:
            True if condition matches, False otherwise
        """
        # Get field value (support nested fields with dot notation)
        field_value = self._get_nested_value(data, self.field)
        
        # Handle operators
        if self.operator == "eq":
            return field_value == self.value
        elif self.operator == "ne":
            return field_value != self.value
        elif self.operator == "gt":
            return field_value > self.value if field_value is not None else False
        elif self.operator == "lt":
            return field_value < self.value if field_value is not None else False
        elif self.operator == "gte":
            return field_value >= self.value if field_value is not None else False
        elif self.operator == "lte":
            return field_value <= self.value if field_value is not None else False
        elif self.operator == "in":
            return field_value in self.value if isinstance(self.value, (list, set, tuple)) else False
        elif self.operator == "not_in":
            return field_value not in self.value if isinstance(self.value, (list, set, tuple)) else False
        elif self.operator == "contains":
            return self.value in field_value if hasattr(field_value, '__contains__') else False
        elif self.operator == "regex":
            if isinstance(field_value, str) and isinstance(self.value, (str, Pattern)):
                pattern = re.compile(self.value) if isinstance(self.value, str) else self.value
                return pattern.search(field_value) is not None
            return False
        elif self.operator == "exists":
            return field_value is not None
        else:
            logger.warning(f"Unknown operator: {self.operator}")
            return False
    
    def _get_nested_value(self, data: Dict[str, Any], field_path: str) -> Any:
        """Get value from nested dictionary using dot notation"""
        keys = field_path.split('.')
        value = data
        
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
            else:
                return None
        
        return value


@dataclass
class Route:
    """A routing destination"""
    name: str
    destination: str
    conditions: List[Condition] = field(default_factory=list)
    match_mode: MatchMode = MatchMode.ALL
    priority: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def matches(self, data: Dict[str, Any]) -> bool:
        """
        Check if route matches data
        
        Returns:
            True if route should be taken
        """
        if not self.conditions:
            return True  # No conditions = always match
        
        results = [cond.evaluate(data) for cond in self.conditions]
        
        if self.match_mode == MatchMode.ALL:
            return all(results)
        elif self.match_mode == MatchMode.ANY:
            return any(results)
        elif self.match_mode == MatchMode.NONE:
            return not any(results)
        else:
            return False


@dataclass
class RoutingResult:
    """Result of routing decision"""
    selected_routes: List[str]
    route_type: RouteType
    matched_conditions: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "selected_routes": self.selected_routes,
            "route_type": self.route_type.value,
            "matched_conditions": self.matched_conditions,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata
        }


class Router(ABC):
    """Abstract base class for routers"""
    
    @abstractmethod
    async def route(self, data: Dict[str, Any]) -> RoutingResult:
        """
        Determine routing for given data
        
        Returns:
            RoutingResult containing selected routes
        """
        pass


class ConditionalRouter(Router):
    """
    Router based on conditions
    
    Features:
    - Multiple route definitions
    - Flexible condition matching
    - Priority-based selection
    - Fallback routing
    """
    
    def __init__(
        self,
        routes: Optional[List[Route]] = None,
        default_route: Optional[str] = None,
        allow_multiple: bool = False
    ):
        self.routes = routes or []
        self.default_route = default_route
        self.allow_multiple = allow_multiple
        
        # Sort routes by priority (higher first)
        self.routes.sort(key=lambda r: r.priority, reverse=True)
        
        # Statistics
        self.total_routes = 0
        self.route_counts: Dict[str, int] = {}
    
    def add_route(self, route: Route) -> None:
        """Add a route definition"""
        self.routes.append(route)
        # Re-sort by priority
        self.routes.sort(key=lambda r: r.priority, reverse=True)
        logger.info(f"Added route: {route.name} -> {route.destination} "
                   f"(priority: {route.priority})")
    
    async def route(self, data: Dict[str, Any]) -> RoutingResult:
        """Route based on conditions"""
        matched_routes = []
        matched_conditions = []
        
        # Evaluate routes
        for route in self.routes:
            if route.matches(data):
                matched_routes.append(route.destination)
                matched_conditions.append(route.name)
                
                if not self.allow_multiple:
                    # Take first match (highest priority)
                    break
        
        # Use default if no matches
        if not matched_routes and self.default_route:
            matched_routes = [self.default_route]
            matched_conditions = ["default"]
        
        # Update statistics
        self.total_routes += 1
        for route in matched_routes:
            self.route_counts[route] = self.route_counts.get(route, 0) + 1
        
        # Determine route type
        route_type = RouteType.SINGLE if len(matched_routes) == 1 else RouteType.MULTIPLE
        
        result = RoutingResult(
            selected_routes=matched_routes,
            route_type=route_type,
            matched_conditions=matched_conditions
        )
        
        logger.info(f"Routed to: {matched_routes} (conditions: {matched_conditions})")
        
        return result
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get routing statistics"""
        return {
            "total_routes": self.total_routes,
            "route_counts": self.route_counts,
            "defined_routes": len(self.routes),
            "has_default": self.default_route is not None
        }


class SemanticRouter(Router):
    """
    Router based on semantic similarity
    
    Routes based on content similarity to predefined examples
    (Simplified version - production would use embeddings)
    """
    
    def __init__(
        self,
        route_examples: Dict[str, List[str]],
        threshold: float = 0.5
    ):
        self.route_examples = route_examples
        self.threshold = threshold
        self.total_routes = 0
        self.route_counts: Dict[str, int] = {}
    
    async def route(self, data: Dict[str, Any]) -> RoutingResult:
        """Route based on semantic similarity"""
        # Extract text content
        content = self._extract_content(data)
        
        # Calculate similarity to each route's examples
        # (Simplified: keyword matching instead of embeddings)
        best_route = None
        best_score = 0.0
        
        for route_name, examples in self.route_examples.items():
            score = self._calculate_similarity(content, examples)
            if score > best_score and score >= self.threshold:
                best_score = score
                best_route = route_name
        
        # Update statistics
        self.total_routes += 1
        if best_route:
            self.route_counts[best_route] = self.route_counts.get(best_route, 0) + 1
        
        result = RoutingResult(
            selected_routes=[best_route] if best_route else [],
            route_type=RouteType.SINGLE,
            metadata={"similarity_score": best_score}
        )
        
        return result
    
    def _extract_content(self, data: Dict[str, Any]) -> str:
        """Extract text content from data"""
        # Try common fields
        for field in ["query", "question", "text", "content", "message"]:
            if field in data and isinstance(data[field], str):
                return data[field].lower()
        
        # Fallback to string representation
        return str(data).lower()
    
    def _calculate_similarity(self, content: str, examples: List[str]) -> float:
        """Calculate similarity score (simplified keyword matching)"""
        content_words = set(content.split())
        
        max_similarity = 0.0
        for example in examples:
            example_words = set(example.lower().split())
            if not example_words:
                continue
            
            # Jaccard similarity
            intersection = len(content_words & example_words)
            union = len(content_words | example_words)
            similarity = intersection / union if union > 0 else 0.0
            
            max_similarity = max(max_similarity, similarity)
        
        return max_similarity


class RoundRobinRouter(Router):
    """
    Round-robin router for load distribution
    
    Distributes requests evenly across destinations
    """
    
    def __init__(self, destinations: List[str]):
        self.destinations = destinations
        self.current_index = 0
        self.total_routes = 0
        self.route_counts: Dict[str, int] = {dest: 0 for dest in destinations}
    
    async def route(self, data: Dict[str, Any]) -> RoutingResult:
        """Route using round-robin"""
        if not self.destinations:
            return RoutingResult(selected_routes=[], route_type=RouteType.SINGLE)
        
        selected = self.destinations[self.current_index]
        
        # Update index
        self.current_index = (self.current_index + 1) % len(self.destinations)
        
        # Update statistics
        self.total_routes += 1
        self.route_counts[selected] += 1
        
        return RoutingResult(
            selected_routes=[selected],
            route_type=RouteType.SINGLE
        )


class RouterChain:
    """
    Chain multiple routers together
    
    Features:
    - Sequential routing
    - Conditional chaining
    - Fallback handling
    """
    
    def __init__(self, routers: List[Router]):
        self.routers = routers
    
    async def route(self, data: Dict[str, Any]) -> RoutingResult:
        """
        Route through chain of routers
        
        First router to return a result wins
        """
        for router in self.routers:
            result = await router.route(data)
            if result.selected_routes:
                return result
        
        # No routes found
        return RoutingResult(selected_routes=[], route_type=RouteType.SINGLE)


class DynamicRouter:
    """
    High-level dynamic router with multiple strategies
    
    Features:
    - Strategy selection
    - Fallback handling
    - Route validation
    - Performance tracking
    """
    
    def __init__(
        self,
        primary_router: Router,
        fallback_router: Optional[Router] = None,
        validate_routes: bool = True
    ):
        self.primary_router = primary_router
        self.fallback_router = fallback_router
        self.validate_routes = validate_routes
        
        # Statistics
        self.total_routed = 0
        self.fallback_used = 0
        self.validation_failures = 0
    
    async def route(
        self,
        data: Dict[str, Any],
        valid_destinations: Optional[List[str]] = None
    ) -> RoutingResult:
        """
        Route with primary strategy and fallback
        
        Args:
            data: Data to route
            valid_destinations: Optional list of valid destinations
            
        Returns:
            RoutingResult
        """
        self.total_routed += 1
        
        # Try primary router
        result = await self.primary_router.route(data)
        
        # Validate if requested
        if self.validate_routes and valid_destinations:
            result.selected_routes = [
                r for r in result.selected_routes 
                if r in valid_destinations
            ]
            
            if not result.selected_routes:
                self.validation_failures += 1
                logger.warning("No valid routes after validation")
        
        # Use fallback if no routes
        if not result.selected_routes and self.fallback_router:
            logger.info("Using fallback router")
            self.fallback_used += 1
            result = await self.fallback_router.route(data)
        
        return result
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get routing statistics"""
        stats = {
            "total_routed": self.total_routed,
            "fallback_used": self.fallback_used,
            "validation_failures": self.validation_failures
        }
        
        # Add router-specific stats if available
        if hasattr(self.primary_router, 'get_statistics'):
            stats["primary_router"] = self.primary_router.get_statistics()
        
        if self.fallback_router and hasattr(self.fallback_router, 'get_statistics'):
            stats["fallback_router"] = self.fallback_router.get_statistics()
        
        return stats


# Helper functions

def create_condition_route(
    name: str,
    destination: str,
    field: str,
    operator: str,
    value: Any,
    priority: int = 0
) -> Route:
    """Helper to create a simple condition-based route"""
    return Route(
        name=name,
        destination=destination,
        conditions=[Condition(field, operator, value)],
        priority=priority
    )


def create_priority_router(routes: List[Route], default: Optional[str] = None) -> ConditionalRouter:
    """Create a priority-based conditional router"""
    return ConditionalRouter(routes=routes, default_route=default, allow_multiple=False)


def create_multicast_router(routes: List[Route]) -> ConditionalRouter:
    """Create a router that can select multiple destinations"""
    return ConditionalRouter(routes=routes, allow_multiple=True)


if __name__ == "__main__":
    # Example usage
    async def main():
        print("=" * 80)
        print("CONDITIONAL ROUTING SYSTEM - EXAMPLES")
        print("=" * 80)
        
        # Example 1: Simple conditional routing
        print("\n1. Conditional Routing...")
        
        router = ConditionalRouter(default_route="general")
        
        # Add routes
        router.add_route(Route(
            name="high_priority",
            destination="priority_queue",
            conditions=[
                Condition("priority", "gte", 8)
            ],
            priority=10
        ))
        
        router.add_route(Route(
            name="technical",
            destination="technical_team",
            conditions=[
                Condition("category", "eq", "technical")
            ],
            priority=5
        ))
        
        # Test routing
        data1 = {"priority": 9, "category": "technical"}
        result1 = await router.route(data1)
        print(f"   Data: {data1}")
        print(f"   Routed to: {result1.selected_routes[0]} (condition: {result1.matched_conditions[0]})")
        
        data2 = {"priority": 3, "category": "billing"}
        result2 = await router.route(data2)
        print(f"   Data: {data2}")
        print(f"   Routed to: {result2.selected_routes[0]} (condition: {result2.matched_conditions[0]})")
        
        # Example 2: Semantic routing
        print("\n2. Semantic Routing...")
        
        semantic_router = SemanticRouter({
            "technical": ["error", "bug", "crash", "issue", "problem"],
            "billing": ["payment", "invoice", "charge", "refund", "subscription"],
            "general": ["help", "question", "support", "information"]
        })
        
        query1 = {"query": "I found a bug in the system"}
        result = await semantic_router.route(query1)
        print(f"   Query: '{query1['query']}'")
        print(f"   Routed to: {result.selected_routes[0] if result.selected_routes else 'none'}")
        
        # Example 3: Round-robin
        print("\n3. Round-Robin Routing...")
        
        rr_router = RoundRobinRouter(["server1", "server2", "server3"])
        
        print("   Distributing 5 requests:")
        for i in range(5):
            result = await rr_router.route({})
            print(f"   Request {i+1} -> {result.selected_routes[0]}")
        
        # Example 4: Dynamic router with fallback
        print("\n4. Dynamic Router with Fallback...")
        
        primary = ConditionalRouter(
            routes=[
                create_condition_route("urgent", "fast_lane", "urgent", "eq", True, priority=10)
            ]
        )
        
        fallback = RoundRobinRouter(["default1", "default2"])
        
        dynamic = DynamicRouter(primary, fallback)
        
        urgent_data = {"urgent": True}
        result = await dynamic.route(urgent_data)
        print(f"   Urgent: {urgent_data} -> {result.selected_routes[0]}")
        
        normal_data = {"urgent": False}
        result = await dynamic.route(normal_data)
        print(f"   Normal: {normal_data} -> {result.selected_routes[0]}")
        
        # Example 5: Statistics
        print("\n5. Routing Statistics:")
        stats = router.get_statistics()
        for key, value in stats.items():
            print(f"   {key}: {value}")
        
        print("\n✅ Conditional routing examples completed!")
    
    asyncio.run(main())
