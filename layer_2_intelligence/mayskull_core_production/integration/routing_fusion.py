"""
MaySkull Routing Fusion v1.0.0

Single routing brain unifying cognitive, economic,
and governance routing into a unified decision fabric.
"""

from datetime import datetime
from typing import Dict, List, Optional, Any, Callable, Tuple
from uuid import UUID, uuid4
from dataclasses import dataclass, field
import threading
import asyncio
from collections import defaultdict
import heapq

from .schemas import (
    RoutingRule, RoutingDecision, FusionState, FusionResult,
    NodeType, EdgeType
)


@dataclass
class RouteCandidate:
    """Candidate route with scores"""
    route_id: UUID
    path: List[UUID]
    cognitive_score: float = 0.0
    economic_score: float = 0.0
    governance_score: float = 0.0
    latency_score: float = 0.0
    reliability_score: float = 0.0
    total_score: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RoutingContext:
    """Context for routing decisions"""
    request_id: UUID
    source: UUID
    destination: Optional[UUID] = None
    intent: str = ""
    priority: int = 0
    constraints: Dict[str, Any] = field(default_factory=dict)
    preferences: Dict[str, float] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


class RoutingFusionEngine:
    """
    MaySkull Routing Fusion Engine
    
    Provides:
    - Single routing brain
    - Cognitive routing integration
    - Economic routing integration
    - Governance routing integration
    - Unified decision fabric
    """
    
    DEFAULT_WEIGHTS = {
        "cognitive": 0.35,
        "economic": 0.25,
        "governance": 0.20,
        "latency": 0.10,
        "reliability": 0.10
    }
    
    def __init__(self, weights: Optional[Dict[str, float]] = None):
        self._rules: Dict[UUID, RoutingRule] = {}
        self._decisions: Dict[UUID, RoutingDecision] = {}
        self._routes: Dict[str, List[UUID]] = {}  # intent -> routes
        self._weights = weights or self.DEFAULT_WEIGHTS
        self._lock = threading.RLock()
        self._async_lock = asyncio.Lock()
        
        # Scoring functions
        self._cognitive_scorer: Optional[Callable] = None
        self._economic_scorer: Optional[Callable] = None
        self._governance_scorer: Optional[Callable] = None
        
        # Route cache
        self._route_cache: Dict[str, RouteCandidate] = {}
        self._cache_ttl_seconds = 300
        self._cache_timestamps: Dict[str, datetime] = {}
        
        # Metrics
        self._decision_count = 0
        self._total_latency_ms = 0.0
    
    # =========================================================================
    # RULE MANAGEMENT
    # =========================================================================
    
    def register_rule(
        self,
        name: str,
        priority: int,
        conditions: Dict[str, Any],
        actions: List[Dict[str, Any]],
        fallback: Optional[UUID] = None,
        cognitive_weight: float = 0.0,
        economic_weight: float = 0.0,
        governance_weight: float = 0.0,
        metadata: Optional[Dict[str, Any]] = None
    ) -> RoutingRule:
        """Register a routing rule"""
        with self._lock:
            rule = RoutingRule(
                rule_id=uuid4(),
                name=name,
                priority=priority,
                conditions=conditions,
                actions=actions,
                fallback=fallback,
                cognitive_weight=cognitive_weight,
                economic_weight=economic_weight,
                governance_weight=governance_weight,
                metadata=metadata or {}
            )
            
            self._rules[rule.rule_id] = rule
            return rule
    
    def get_rule(self, rule_id: UUID) -> Optional[RoutingRule]:
        """Get rule by ID"""
        return self._rules.get(rule_id)
    
    def update_rule(
        self,
        rule_id: UUID,
        conditions: Optional[Dict[str, Any]] = None,
        actions: Optional[List[Dict[str, Any]]] = None,
        priority: Optional[int] = None
    ) -> Optional[RoutingRule]:
        """Update a routing rule"""
        with self._lock:
            rule = self._rules.get(rule_id)
            if not rule:
                return None
            
            if conditions is not None:
                rule.conditions = conditions
            if actions is not None:
                rule.actions = actions
            if priority is not None:
                rule.priority = priority
            
            self._invalidate_cache()
            return rule
    
    def delete_rule(self, rule_id: UUID) -> bool:
        """Delete a routing rule"""
        with self._lock:
            if rule_id not in self._rules:
                return False
            del self._rules[rule_id]
            self._invalidate_cache()
            return True
    
    def list_rules(self, sorted_by_priority: bool = True) -> List[RoutingRule]:
        """List all rules"""
        rules = list(self._rules.values())
        if sorted_by_priority:
            rules.sort(key=lambda r: r.priority, reverse=True)
        return rules
    
    # =========================================================================
    # SCORER REGISTRATION
    # =========================================================================
    
    def set_cognitive_scorer(self, scorer: Callable[[RoutingContext, List[UUID]], float]) -> None:
        """Set cognitive scoring function"""
        self._cognitive_scorer = scorer
    
    def set_economic_scorer(self, scorer: Callable[[RoutingContext, List[UUID]], float]) -> None:
        """Set economic scoring function"""
        self._economic_scorer = scorer
    
    def set_governance_scorer(self, scorer: Callable[[RoutingContext, List[UUID]], float]) -> None:
        """Set governance scoring function"""
        self._governance_scorer = scorer
    
    # =========================================================================
    # ROUTING DECISIONS
    # =========================================================================
    
    def route(self, context: RoutingContext) -> RoutingDecision:
        """Make a routing decision"""
        import time
        start_time = time.time()
        
        # Check cache
        cache_key = self._get_cache_key(context)
        cached = self._get_cached_route(cache_key)
        if cached:
            return self._create_decision(context, cached)
        
        # Find matching rules
        matching_rules = self._find_matching_rules(context)
        if not matching_rules:
            # Use default route
            return self._create_default_decision(context)
        
        # Generate candidate routes
        candidates = self._generate_candidates(context, matching_rules)
        if not candidates:
            return self._create_default_decision(context)
        
        # Score candidates
        scored_candidates = self._score_candidates(context, candidates)
        
        # Select best route
        best_candidate = max(scored_candidates, key=lambda c: c.total_score)
        
        # Cache result
        self._cache_route(cache_key, best_candidate)
        
        # Create decision
        decision = self._create_decision(context, best_candidate)
        
        # Update metrics
        elapsed_ms = (time.time() - start_time) * 1000
        self._update_metrics(elapsed_ms)
        
        return decision
    
    async def route_async(self, context: RoutingContext) -> RoutingDecision:
        """Async routing decision"""
        async with self._async_lock:
            return self.route(context)
    
    def _find_matching_rules(self, context: RoutingContext) -> List[RoutingRule]:
        """Find rules matching the context"""
        matching = []
        
        for rule in sorted(self._rules.values(), key=lambda r: r.priority, reverse=True):
            if self._matches_conditions(context, rule.conditions):
                matching.append(rule)
        
        return matching
    
    def _matches_conditions(
        self,
        context: RoutingContext,
        conditions: Dict[str, Any]
    ) -> bool:
        """Check if context matches rule conditions"""
        for key, expected in conditions.items():
            if key == "intent":
                if context.intent != expected:
                    return False
            elif key == "priority_min":
                if context.priority < expected:
                    return False
            elif key == "priority_max":
                if context.priority > expected:
                    return False
            elif key == "has_constraint":
                if expected not in context.constraints:
                    return False
            elif key == "source":
                if str(context.source) != str(expected):
                    return False
            elif key.startswith("metadata."):
                meta_key = key[9:]
                if context.metadata.get(meta_key) != expected:
                    return False
        
        return True
    
    def _generate_candidates(
        self,
        context: RoutingContext,
        rules: List[RoutingRule]
    ) -> List[RouteCandidate]:
        """Generate candidate routes from matching rules"""
        candidates = []
        
        for rule in rules:
            for action in rule.actions:
                if action.get("type") == "route":
                    path = action.get("path", [])
                    if isinstance(path, list):
                        path_uuids = [UUID(p) if isinstance(p, str) else p for p in path]
                    else:
                        path_uuids = [path]
                    
                    candidates.append(RouteCandidate(
                        route_id=uuid4(),
                        path=path_uuids,
                        metadata={
                            "rule_id": str(rule.rule_id),
                            "rule_name": rule.name,
                            "priority": rule.priority
                        }
                    ))
        
        return candidates
    
    def _score_candidates(
        self,
        context: RoutingContext,
        candidates: List[RouteCandidate]
    ) -> List[RouteCandidate]:
        """Score candidate routes"""
        for candidate in candidates:
            # Cognitive score
            if self._cognitive_scorer:
                candidate.cognitive_score = self._cognitive_scorer(context, candidate.path)
            else:
                candidate.cognitive_score = self._default_cognitive_score(context, candidate)
            
            # Economic score
            if self._economic_scorer:
                candidate.economic_score = self._economic_scorer(context, candidate.path)
            else:
                candidate.economic_score = self._default_economic_score(context, candidate)
            
            # Governance score
            if self._governance_scorer:
                candidate.governance_score = self._governance_scorer(context, candidate.path)
            else:
                candidate.governance_score = self._default_governance_score(context, candidate)
            
            # Latency and reliability scores (heuristic)
            candidate.latency_score = 1.0 / (len(candidate.path) + 1)
            candidate.reliability_score = 0.9  # Default high reliability
            
            # Calculate weighted total
            candidate.total_score = (
                self._weights["cognitive"] * candidate.cognitive_score +
                self._weights["economic"] * candidate.economic_score +
                self._weights["governance"] * candidate.governance_score +
                self._weights["latency"] * candidate.latency_score +
                self._weights["reliability"] * candidate.reliability_score
            )
        
        return candidates
    
    def _default_cognitive_score(
        self,
        context: RoutingContext,
        candidate: RouteCandidate
    ) -> float:
        """Default cognitive scoring"""
        # Higher priority rules get higher scores
        priority = candidate.metadata.get("priority", 0)
        return min(priority / 100.0, 1.0)
    
    def _default_economic_score(
        self,
        context: RoutingContext,
        candidate: RouteCandidate
    ) -> float:
        """Default economic scoring"""
        # Shorter paths are more economical
        return 1.0 / (len(candidate.path) + 1)
    
    def _default_governance_score(
        self,
        context: RoutingContext,
        candidate: RouteCandidate
    ) -> float:
        """Default governance scoring"""
        # All routes are compliant by default
        return 0.9
    
    def _create_decision(
        self,
        context: RoutingContext,
        candidate: RouteCandidate
    ) -> RoutingDecision:
        """Create routing decision from candidate"""
        decision = RoutingDecision(
            decision_id=uuid4(),
            request_id=context.request_id,
            rule_id=UUID(candidate.metadata.get("rule_id", str(uuid4()))),
            route=candidate.path,
            scores={
                "cognitive": candidate.cognitive_score,
                "economic": candidate.economic_score,
                "governance": candidate.governance_score,
                "latency": candidate.latency_score,
                "reliability": candidate.reliability_score,
                "total": candidate.total_score
            },
            reasoning=f"Selected route via {candidate.metadata.get('rule_name', 'unknown')} with score {candidate.total_score:.3f}",
            metadata=candidate.metadata
        )
        
        self._decisions[decision.decision_id] = decision
        return decision
    
    def _create_default_decision(self, context: RoutingContext) -> RoutingDecision:
        """Create default decision when no routes match"""
        decision = RoutingDecision(
            decision_id=uuid4(),
            request_id=context.request_id,
            rule_id=uuid4(),
            route=[context.source],
            scores={"total": 0.0},
            reasoning="No matching routes found, using default",
            metadata={"default": True}
        )
        
        self._decisions[decision.decision_id] = decision
        return decision
    
    # =========================================================================
    # CACHING
    # =========================================================================
    
    def _get_cache_key(self, context: RoutingContext) -> str:
        """Generate cache key from context"""
        return f"{context.source}:{context.destination}:{context.intent}"
    
    def _get_cached_route(self, cache_key: str) -> Optional[RouteCandidate]:
        """Get cached route if valid"""
        if cache_key not in self._route_cache:
            return None
        
        timestamp = self._cache_timestamps.get(cache_key)
        if not timestamp:
            return None
        
        from datetime import timedelta
        if datetime.utcnow() > timestamp + timedelta(seconds=self._cache_ttl_seconds):
            del self._route_cache[cache_key]
            del self._cache_timestamps[cache_key]
            return None
        
        return self._route_cache[cache_key]
    
    def _cache_route(self, cache_key: str, candidate: RouteCandidate) -> None:
        """Cache a route"""
        self._route_cache[cache_key] = candidate
        self._cache_timestamps[cache_key] = datetime.utcnow()
    
    def _invalidate_cache(self) -> None:
        """Invalidate all cached routes"""
        self._route_cache.clear()
        self._cache_timestamps.clear()
    
    # =========================================================================
    # ROUTE REGISTRATION
    # =========================================================================
    
    def register_route(
        self,
        intent: str,
        path: List[UUID],
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Register a named route for an intent"""
        with self._lock:
            if intent not in self._routes:
                self._routes[intent] = []
            self._routes[intent].append(path[0] if path else uuid4())
    
    def get_routes_for_intent(self, intent: str) -> List[List[UUID]]:
        """Get all registered routes for an intent"""
        return [self._routes.get(intent, [])]
    
    # =========================================================================
    # FUSION
    # =========================================================================
    
    def fuse_routers(
        self,
        router_configs: List[Dict[str, Any]]
    ) -> FusionResult:
        """Fuse multiple router configurations"""
        fusion_id = uuid4()
        result = FusionResult(
            fusion_id=fusion_id,
            fusion_type="routing",
            state=FusionState.FUSING,
            source_systems=[c.get("name", "unknown") for c in router_configs],
            target_system="mayskull.routing"
        )
        
        try:
            with self._lock:
                for config in router_configs:
                    rules = config.get("rules", [])
                    for rule_config in rules:
                        self.register_rule(
                            name=rule_config.get("name", "imported_rule"),
                            priority=rule_config.get("priority", 0),
                            conditions=rule_config.get("conditions", {}),
                            actions=rule_config.get("actions", []),
                            cognitive_weight=rule_config.get("cognitive_weight", 0.0),
                            economic_weight=rule_config.get("economic_weight", 0.0),
                            governance_weight=rule_config.get("governance_weight", 0.0),
                            metadata={"source": config.get("name"), "fusion_id": str(fusion_id)}
                        )
                        result.nodes_fused += 1
                
                result.state = FusionState.ACTIVE
                result.completed_at = datetime.utcnow()
                
        except Exception as e:
            result.state = FusionState.FAILED
            result.errors.append(str(e))
        
        return result
    
    # =========================================================================
    # METRICS
    # =========================================================================
    
    def _update_metrics(self, latency_ms: float) -> None:
        """Update routing metrics"""
        self._decision_count += 1
        self._total_latency_ms += latency_ms
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get routing statistics"""
        return {
            "total_rules": len(self._rules),
            "total_decisions": self._decision_count,
            "cached_routes": len(self._route_cache),
            "average_latency_ms": self._total_latency_ms / max(self._decision_count, 1),
            "weights": self._weights
        }
    
    def get_decision_history(
        self,
        limit: int = 100
    ) -> List[RoutingDecision]:
        """Get recent routing decisions"""
        decisions = sorted(
            self._decisions.values(),
            key=lambda d: d.timestamp,
            reverse=True
        )
        return decisions[:limit]
