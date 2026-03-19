"""
Tests for advanced routing strategies
"""

import pytest
from mayskull.routing.advanced_strategies import (
    AdvancedRouter,
    ModelEndpoint,
    RoutingStrategy,
    ABTestConfig,
    CanaryConfig,
    get_router
)


class TestAdvancedRouter:
    """Test advanced routing"""
    
    def setup_method(self):
        """Setup test router with endpoints"""
        self.router = AdvancedRouter()
        
        # Register test endpoints
        self.router.register_endpoint(ModelEndpoint(
            model_id="gpt-4",
            provider="openai",
            cost_per_1k_tokens=0.03,
            avg_latency_ms=1500,
            quality_score=0.95,
            current_load=10
        ))
        
        self.router.register_endpoint(ModelEndpoint(
            model_id="claude-3",
            provider="anthropic",
            cost_per_1k_tokens=0.015,
            avg_latency_ms=1200,
            quality_score=0.92,
            current_load=5
        ))
        
        self.router.register_endpoint(ModelEndpoint(
            model_id="llama-3",
            provider="meta",
            cost_per_1k_tokens=0.005,
            avg_latency_ms=800,
            quality_score=0.85,
            current_load=20
        ))
    
    def test_cost_optimized_routing(self):
        """Test cost-optimized routing"""
        self.router.strategy = RoutingStrategy.COST_OPTIMIZED
        
        selected = self.router.select_model("test prompt")
        
        # Should select cheapest model
        assert selected == "llama-3"
    
    def test_quality_first_routing(self):
        """Test quality-first routing"""
        self.router.strategy = RoutingStrategy.QUALITY_FIRST
        
        selected = self.router.select_model("test prompt")
        
        # Should select highest quality model
        assert selected == "gpt-4"
    
    def test_latency_optimized_routing(self):
        """Test latency-optimized routing"""
        self.router.strategy = RoutingStrategy.LATENCY_OPTIMIZED
        
        selected = self.router.select_model("test prompt")
        
        # Should select lowest latency model
        assert selected == "llama-3"
    
    def test_least_loaded_routing(self):
        """Test least-loaded routing"""
        self.router.strategy = RoutingStrategy.LEAST_LOADED
        
        selected = self.router.select_model("test prompt")
        
        # Should select model with lowest load
        assert selected == "claude-3"
    
    def test_weighted_round_robin(self):
        """Test weighted round-robin routing"""
        self.router.strategy = RoutingStrategy.WEIGHTED_ROUND_ROBIN
        
        # Make multiple selections
        selections = []
        for _ in range(10):
            selected = self.router.select_model("test prompt")
            selections.append(selected)
        
        # Should distribute across models
        assert len(set(selections)) > 1
    
    def test_ab_testing(self):
        """Test A/B testing"""
        config = ABTestConfig(
            test_id="test_ab",
            variant_a="gpt-4",
            variant_b="claude-3",
            split_percentage=0.5
        )
        
        self.router.ab_tests["test_ab"] = config
        
        # Make multiple selections with ab_test context
        selections = []
        for _ in range(100):
            selected = self.router.select_model("test prompt", context={'ab_test_id': 'test_ab'})
            selections.append(selected)
        
        # Should have both variants
        assert "gpt-4" in selections
        assert "claude-3" in selections
        
        # Should be roughly 50/50
        gpt4_count = selections.count("gpt-4")
        assert 30 < gpt4_count < 70  # Allow some variance
    
    def test_canary_deployment(self):
        """Test canary deployment"""
        config = CanaryConfig(
            stable_model="gpt-4",
            canary_model="claude-3",
            canary_percentage=0.2,
            success_threshold=0.9
        )
        
        self.router.canary_configs["test_canary"] = config
        
        # Make multiple selections with canary context
        selections = []
        for _ in range(100):
            selected = self.router.select_model("test prompt", context={'canary_group': 'test_canary'})
            selections.append(selected)
        
        # Should have mostly stable with some canary
        canary_count = selections.count("claude-3")
        assert 10 < canary_count < 30  # Around 20%
    
    def test_endpoint_load(self):
        """Test endpoint load tracking"""
        endpoint = self.router.endpoints["gpt-4"]
        
        # Check load percentage
        assert endpoint.load_percentage >= 0
        assert endpoint.load_percentage <= 100
    
    def test_endpoint_registration(self):
        """Test endpoint registration"""
        assert len(self.router.endpoints) == 3
        assert "gpt-4" in self.router.endpoints
        assert self.router.endpoints["gpt-4"].cost_per_1k_tokens == 0.03
    
    def test_global_router(self):
        """Test global router instance"""
        router1 = get_router()
        router2 = get_router()
        
        assert router1 is router2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
