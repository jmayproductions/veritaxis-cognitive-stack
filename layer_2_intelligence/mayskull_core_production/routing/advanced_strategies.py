"""
MaySkull Routing - Advanced Routing Strategies
Cost optimization, A/B testing, canary deployments, and quality-based routing.
"""

import random
from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class RoutingStrategy(str, Enum):
    """Routing strategy types"""
    COST_OPTIMIZED = "cost_optimized"
    QUALITY_FIRST = "quality_first"
    LATENCY_OPTIMIZED = "latency_optimized"
    AB_TEST = "ab_test"
    CANARY = "canary"
    WEIGHTED_ROUND_ROBIN = "weighted_round_robin"
    LEAST_LOADED = "least_loaded"


@dataclass
class ModelEndpoint:
    """Model endpoint configuration"""
    model_id: str
    provider: str
    cost_per_1k_tokens: float
    avg_latency_ms: float
    quality_score: float  # 0-1
    current_load: int = 0
    max_capacity: int = 1000
    weight: float = 1.0
    
    @property
    def load_percentage(self) -> float:
        """Current load as percentage of capacity"""
        return (self.current_load / self.max_capacity * 100) if self.max_capacity > 0 else 0
    
    @property
    def is_overloaded(self) -> bool:
        """Check if endpoint is overloaded"""
        return self.load_percentage > 90


@dataclass
class ABTestConfig:
    """A/B test configuration"""
    test_id: str
    variant_a: str  # model_id
    variant_b: str  # model_id
    split_percentage: float = 0.5  # % traffic to variant_b
    metric_to_optimize: str = "quality"


@dataclass
class CanaryConfig:
    """Canary deployment configuration"""
    stable_model: str
    canary_model: str
    canary_percentage: float = 0.1  # 10% to canary
    success_threshold: float = 0.95  # 95% success rate required


class AdvancedRouter:
    """
    Advanced routing with multiple strategies.
    
    Strategies:
    - Cost-optimized: Minimize cost while maintaining quality threshold
    - Quality-first: Route to highest quality model
    - Latency-optimized: Route to fastest model
    - A/B testing: Split traffic for experimentation
    - Canary: Gradual rollout with automatic rollback
    - Weighted round-robin: Distribute based on weights
    - Least-loaded: Route to endpoint with most capacity
    """
    
    def __init__(self):
        self.endpoints: Dict[str, ModelEndpoint] = {}
        self.strategy = RoutingStrategy.COST_OPTIMIZED
        self.quality_threshold = 0.7
        self.ab_tests: Dict[str, ABTestConfig] = {}
        self.canary_configs: Dict[str, CanaryConfig] = {}
        self.request_count = 0
    
    def register_endpoint(self, endpoint: ModelEndpoint):
        """Register a model endpoint"""
        self.endpoints[endpoint.model_id] = endpoint
        logger.info(f"Registered endpoint: {endpoint.model_id} ({endpoint.provider})")
    
    def select_model(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None,
        strategy: Optional[RoutingStrategy] = None
    ) -> str:
        """
        Select best model based on routing strategy.
        
        Args:
            prompt: The prompt text
            context: Additional routing context
            strategy: Override default strategy
        
        Returns:
            Selected model_id
        """
        if not self.endpoints:
            raise ValueError("No endpoints registered")
        
        context = context or {}
        strategy = strategy or self.strategy
        
        self.request_count += 1
        
        # Check for active A/B test
        if 'ab_test_id' in context:
            model = self._select_ab_test(context['ab_test_id'])
            if model:
                return model
        
        # Check for canary deployment
        if 'canary_group' in context:
            model = self._select_canary(context['canary_group'])
            if model:
                return model
        
        # Apply strategy
        if strategy == RoutingStrategy.COST_OPTIMIZED:
            return self._select_cost_optimized()
        elif strategy == RoutingStrategy.QUALITY_FIRST:
            return self._select_quality_first()
        elif strategy == RoutingStrategy.LATENCY_OPTIMIZED:
            return self._select_latency_optimized()
        elif strategy == RoutingStrategy.WEIGHTED_ROUND_ROBIN:
            return self._select_weighted_round_robin()
        elif strategy == RoutingStrategy.LEAST_LOADED:
            return self._select_least_loaded()
        else:
            # Default to cost optimized
            return self._select_cost_optimized()
    
    def _select_cost_optimized(self) -> str:
        """Select cheapest model meeting quality threshold"""
        eligible = [
            ep for ep in self.endpoints.values()
            if ep.quality_score >= self.quality_threshold and not ep.is_overloaded
        ]
        
        if not eligible:
            # Fallback to highest quality if none meet threshold
            eligible = [
                ep for ep in self.endpoints.values()
                if not ep.is_overloaded
            ]
        
        if not eligible:
            # All overloaded, pick any
            eligible = list(self.endpoints.values())
        
        # Sort by cost
        eligible.sort(key=lambda e: e.cost_per_1k_tokens)
        
        selected = eligible[0]
        logger.debug(f"Cost-optimized selection: {selected.model_id} (${selected.cost_per_1k_tokens:.4f}/1k)")
        
        return selected.model_id
    
    def _select_quality_first(self) -> str:
        """Select highest quality model"""
        eligible = [ep for ep in self.endpoints.values() if not ep.is_overloaded]
        
        if not eligible:
            eligible = list(self.endpoints.values())
        
        eligible.sort(key=lambda e: e.quality_score, reverse=True)
        
        selected = eligible[0]
        logger.debug(f"Quality-first selection: {selected.model_id} (score={selected.quality_score:.2f})")
        
        return selected.model_id
    
    def _select_latency_optimized(self) -> str:
        """Select fastest model"""
        eligible = [ep for ep in self.endpoints.values() if not ep.is_overloaded]
        
        if not eligible:
            eligible = list(self.endpoints.values())
        
        eligible.sort(key=lambda e: e.avg_latency_ms)
        
        selected = eligible[0]
        logger.debug(f"Latency-optimized selection: {selected.model_id} ({selected.avg_latency_ms:.0f}ms)")
        
        return selected.model_id
    
    def _select_weighted_round_robin(self) -> str:
        """Select based on weights"""
        eligible = [ep for ep in self.endpoints.values() if not ep.is_overloaded]
        
        if not eligible:
            eligible = list(self.endpoints.values())
        
        # Calculate cumulative weights
        total_weight = sum(ep.weight for ep in eligible)
        
        if total_weight == 0:
            return random.choice(eligible).model_id
        
        # Random selection weighted by endpoint weights
        rand = random.uniform(0, total_weight)
        cumulative = 0
        
        for ep in eligible:
            cumulative += ep.weight
            if rand <= cumulative:
                logger.debug(f"Weighted selection: {ep.model_id} (weight={ep.weight})")
                return ep.model_id
        
        return eligible[-1].model_id
    
    def _select_least_loaded(self) -> str:
        """Select endpoint with most available capacity"""
        eligible = list(self.endpoints.values())
        eligible.sort(key=lambda e: e.load_percentage)
        
        selected = eligible[0]
        logger.debug(f"Least-loaded selection: {selected.model_id} (load={selected.load_percentage:.1f}%)")
        
        return selected.model_id
    
    def _select_ab_test(self, test_id: str) -> Optional[str]:
        """Select model for A/B test"""
        if test_id not in self.ab_tests:
            return None
        
        config = self.ab_tests[test_id]
        
        # Random split
        if random.random() < config.split_percentage:
            logger.debug(f"A/B test {test_id}: selected variant B ({config.variant_b})")
            return config.variant_b
        else:
            logger.debug(f"A/B test {test_id}: selected variant A ({config.variant_a})")
            return config.variant_a
    
    def _select_canary(self, group: str) -> Optional[str]:
        """Select model for canary deployment"""
        if group not in self.canary_configs:
            return None
        
        config = self.canary_configs[group]
        
        # Canary percentage of traffic
        if random.random() < config.canary_percentage:
            logger.debug(f"Canary {group}: selected canary ({config.canary_model})")
            return config.canary_model
        else:
            logger.debug(f"Canary {group}: selected stable ({config.stable_model})")
            return config.stable_model
    
    def start_ab_test(self, config: ABTestConfig):
        """Start an A/B test"""
        self.ab_tests[config.test_id] = config
        logger.info(f"Started A/B test: {config.test_id} ({config.split_percentage*100:.0f}% to B)")
    
    def stop_ab_test(self, test_id: str):
        """Stop an A/B test"""
        if test_id in self.ab_tests:
            del self.ab_tests[test_id]
            logger.info(f"Stopped A/B test: {test_id}")
    
    def start_canary(self, config: CanaryConfig):
        """Start canary deployment"""
        self.canary_configs[config.stable_model] = config
        logger.info(f"Started canary: {config.canary_model} ({config.canary_percentage*100:.0f}%)")
    
    def promote_canary(self, stable_model: str):
        """Promote canary to stable"""
        if stable_model in self.canary_configs:
            config = self.canary_configs[stable_model]
            logger.info(f"Promoting canary {config.canary_model} to stable")
            # In production, would update primary routing
            del self.canary_configs[stable_model]
    
    def rollback_canary(self, stable_model: str):
        """Rollback canary deployment"""
        if stable_model in self.canary_configs:
            config = self.canary_configs[stable_model]
            logger.warning(f"Rolling back canary {config.canary_model}")
            del self.canary_configs[stable_model]
    
    def update_endpoint_load(self, model_id: str, load: int):
        """Update endpoint current load"""
        if model_id in self.endpoints:
            self.endpoints[model_id].current_load = load
    
    def get_routing_stats(self) -> Dict[str, Any]:
        """Get routing statistics"""
        return {
            'total_requests': self.request_count,
            'active_endpoints': len(self.endpoints),
            'active_ab_tests': len(self.ab_tests),
            'active_canaries': len(self.canary_configs),
            'strategy': self.strategy,
            'endpoints': {
                model_id: {
                    'load': ep.load_percentage,
                    'quality': ep.quality_score,
                    'cost': ep.cost_per_1k_tokens,
                    'latency': ep.avg_latency_ms
                }
                for model_id, ep in self.endpoints.items()
            }
        }


# Global router instance
_global_router: Optional[AdvancedRouter] = None


def get_router() -> AdvancedRouter:
    """Get or create global router"""
    global _global_router
    if _global_router is None:
        _global_router = AdvancedRouter()
    return _global_router
