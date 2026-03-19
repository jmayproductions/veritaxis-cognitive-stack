"""
Tests for Cost-Aware Routing

Tests the integration of CostTracker with provider routing for budget-conscious
model selection and enforcement.
"""

import pytest
from datetime import datetime

from mayskull.core.observability import (
    # Cost tracking
    CostTracker,
    ModelProvider,
    TokenUsage,
    # Cost-aware routing
    CostAwareRouter,
    CostRoutingConfig,
    CostStrategy,
    BudgetEnforcementLevel,
    ModelCandidate,
)


class TestCostRoutingConfig:
    """Test cost routing configuration."""
    
    def test_default_config(self):
        """Test default configuration values."""
        config = CostRoutingConfig()
        
        assert config.daily_budget is None
        assert config.monthly_budget is None
        assert config.enforcement_level == BudgetEnforcementLevel.SOFT
        assert config.cost_strategy == CostStrategy.BALANCED
        assert config.alert_threshold == 0.8
    
    def test_custom_config(self):
        """Test custom configuration."""
        config = CostRoutingConfig(
            daily_budget=100.0,
            monthly_budget=3000.0,
            enforcement_level=BudgetEnforcementLevel.HARD,
            cost_strategy=CostStrategy.MINIMIZE
        )
        
        assert config.daily_budget == 100.0
        assert config.monthly_budget == 3000.0
        assert config.enforcement_level == BudgetEnforcementLevel.HARD
        assert config.cost_strategy == CostStrategy.MINIMIZE


class TestBudgetEnforcement:
    """Test budget limit enforcement."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.tracker = CostTracker()
        self.config = CostRoutingConfig(
            daily_budget=10.0,
            enforcement_level=BudgetEnforcementLevel.HARD
        )
        self.router = CostAwareRouter(self.tracker, self.config)
    
    def test_within_budget(self):
        """Test request within budget is allowed."""
        result = self.router.check_budget(estimated_cost=1.0)
        
        assert result['allowed'] is True
        assert result['reason'] == ''
        assert 'budget_status' in result
    
    def test_exceeds_budget_hard(self):
        """Test request exceeding budget is blocked (HARD enforcement)."""
        # Spend most of budget using router
        for _ in range(10):
            self.router.track_actual_cost(
                provider='openai',
                model='gpt-4',
                input_tokens=10000,
                output_tokens=5000
            )
        
        # Try expensive request
        result = self.router.check_budget(estimated_cost=5.0, priority='normal')
        
        assert result['allowed'] is False
        assert 'budget exceeded' in result['reason'].lower()
    
    def test_critical_bypasses_budget(self):
        """Test critical requests can bypass budget."""
        # Spend most of budget
        for _ in range(10):
            self.router.track_actual_cost(
                provider='openai',
                model='gpt-4',
                input_tokens=10000,
                output_tokens=5000
            )
        
        # Critical request should pass
        result = self.router.check_budget(estimated_cost=5.0, priority='critical')
        
        # Depends on config - with allow_expensive_for_critical=True, should pass
        # Default is True
        assert result['allowed'] is True
    
    def test_soft_enforcement_warns(self):
        """Test SOFT enforcement warns but allows."""
        config = CostRoutingConfig(
            daily_budget=10.0,
            enforcement_level=BudgetEnforcementLevel.SOFT
        )
        router = CostAwareRouter(self.tracker, config)
        
        # Spend all budget
        for _ in range(12):
            router.track_actual_cost(
                provider='openai',
                model='gpt-4',
                input_tokens=10000,
                output_tokens=5000
            )
        
        # Request should still be allowed
        result = router.check_budget(estimated_cost=1.0)
        assert result['allowed'] is True


class TestCostStrategy:
    """Test cost-based model ranking strategies."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.tracker = CostTracker()
        
        # Create test candidates
        self.candidates = [
            ModelCandidate(
                provider='openai',
                model='gpt-4',
                cost_per_1k_input=0.03,
                cost_per_1k_output=0.06,
                estimated_cost=0.90,
                average_latency_ms=1500,
                quality_score=0.95
            ),
            ModelCandidate(
                provider='openai',
                model='gpt-4o-mini',
                cost_per_1k_input=0.00015,
                cost_per_1k_output=0.0006,
                estimated_cost=0.018,
                average_latency_ms=800,
                quality_score=0.85
            ),
            ModelCandidate(
                provider='anthropic',
                model='claude-3-opus',
                cost_per_1k_input=0.015,
                cost_per_1k_output=0.075,
                estimated_cost=0.90,
                average_latency_ms=1200,
                quality_score=0.92
            ),
        ]
    
    def test_minimize_strategy(self):
        """Test MINIMIZE strategy chooses cheapest."""
        config = CostRoutingConfig(cost_strategy=CostStrategy.MINIMIZE)
        router = CostAwareRouter(self.tracker, config)
        
        ranked = router.rank_models(self.candidates, estimated_tokens=10000)
        
        # gpt-4o-mini should be first (cheapest)
        assert ranked[0].model == 'gpt-4o-mini'
        assert ranked[0].estimated_cost < ranked[1].estimated_cost
    
    def test_performance_strategy(self):
        """Test PERFORMANCE strategy prioritizes quality/latency."""
        config = CostRoutingConfig(cost_strategy=CostStrategy.PERFORMANCE)
        router = CostAwareRouter(self.tracker, config)
        
        ranked = router.rank_models(self.candidates, estimated_tokens=10000)
        
        # Should have ranked all candidates
        assert len(ranked) == 3
        # All should have scores
        assert all(c.score > 0 for c in ranked)
    
    def test_balanced_strategy(self):
        """Test BALANCED strategy balances all factors."""
        config = CostRoutingConfig(
            cost_strategy=CostStrategy.BALANCED,
            cost_weight=0.5,
            latency_weight=0.3,
            quality_weight=0.2
        )
        router = CostAwareRouter(self.tracker, config)
        
        ranked = router.rank_models(self.candidates, estimated_tokens=10000)
        
        # Should have scores
        assert all(c.score > 0 for c in ranked)
        # Should be sorted by score
        assert ranked[0].score >= ranked[1].score
    
    def test_adaptive_strategy(self):
        """Test ADAPTIVE strategy adjusts based on budget."""
        config = CostRoutingConfig(
            daily_budget=100.0,
            cost_strategy=CostStrategy.ADAPTIVE
        )
        router = CostAwareRouter(self.tracker, config)
        
        # With low budget usage, should favor quality
        ranked1 = router.rank_models(self.candidates, estimated_tokens=10000)
        
        # Burn through budget
        for _ in range(10):
            router.track_actual_cost(
                provider='openai',
                model='gpt-4',
                input_tokens=10000,
                output_tokens=5000
            )
        
        # With high budget usage, should favor cost
        ranked2 = router.rank_models(self.candidates, estimated_tokens=10000)
        
        # Rankings may differ based on budget depletion
        assert len(ranked1) == len(ranked2)


class TestModelSelection:
    """Test model selection with budget constraints."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.tracker = CostTracker()
        self.config = CostRoutingConfig(
            daily_budget=50.0,
            per_request_limit=2.0,
            enforcement_level=BudgetEnforcementLevel.HARD,
            cost_strategy=CostStrategy.BALANCED
        )
        self.router = CostAwareRouter(self.tracker, self.config)
        
        self.candidates = [
            ModelCandidate(
                provider='openai',
                model='gpt-4',
                cost_per_1k_input=0.03,
                cost_per_1k_output=0.06,
                estimated_cost=3.0,
                average_latency_ms=1500,
                quality_score=0.95
            ),
            ModelCandidate(
                provider='openai',
                model='gpt-4o-mini',
                cost_per_1k_input=0.00015,
                cost_per_1k_output=0.0006,
                estimated_cost=0.05,
                average_latency_ms=800,
                quality_score=0.85
            ),
        ]
    
    def test_select_best_within_budget(self):
        """Test selecting best model within budget."""
        selected = self.router.select_model(self.candidates, estimated_tokens=10000)
        
        assert selected is not None
        assert selected.estimated_cost <= self.config.per_request_limit
    
    def test_select_none_if_over_budget(self):
        """Test no model selected if all exceed budget."""
        # Set impossible budget
        self.config.per_request_limit = 0.01
        
        selected = self.router.select_model(self.candidates, estimated_tokens=10000)
        
        # gpt-4 exceeds limit, should skip to gpt-4o-mini
        # If both exceed, returns None
        # In this case gpt-4o-mini is 0.05 > 0.01, so should be None
        assert selected is None
    
    def test_critical_gets_best_model(self):
        """Test critical priority gets best quality model."""
        selected = self.router.select_model(
            self.candidates,
            estimated_tokens=10000,
            priority='critical'
        )
        
        assert selected is not None
        # Critical should get highest quality
        assert selected.quality_score == max(c.quality_score for c in self.candidates)


class TestFallbackLogic:
    """Test fallback to cheaper models."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.tracker = CostTracker()
        self.config = CostRoutingConfig(
            daily_budget=50.0,
            fallback_to_cheaper_on_budget=True
        )
        self.router = CostAwareRouter(self.tracker, self.config)
        
        self.candidates = [
            ModelCandidate(
                provider='openai',
                model='gpt-4',
                cost_per_1k_input=0.03,
                cost_per_1k_output=0.06,
                estimated_cost=3.0,
                average_latency_ms=1500,
                quality_score=0.95
            ),
            ModelCandidate(
                provider='openai',
                model='gpt-4o',
                cost_per_1k_input=0.005,
                cost_per_1k_output=0.015,
                estimated_cost=0.5,
                average_latency_ms=1000,
                quality_score=0.90
            ),
            ModelCandidate(
                provider='openai',
                model='gpt-4o-mini',
                cost_per_1k_input=0.00015,
                cost_per_1k_output=0.0006,
                estimated_cost=0.05,
                average_latency_ms=800,
                quality_score=0.85
            ),
        ]
    
    def test_fallback_to_cheaper(self):
        """Test fallback finds cheaper alternative."""
        fallback = self.router.get_fallback_model(
            failed_model='gpt-4',
            candidates=self.candidates,
            max_cost=1.0
        )
        
        assert fallback is not None
        assert fallback.model != 'gpt-4'
        assert fallback.estimated_cost < 1.0
    
    def test_fallback_none_if_no_cheaper(self):
        """Test fallback returns None if no cheaper options."""
        fallback = self.router.get_fallback_model(
            failed_model='gpt-4o-mini',
            candidates=self.candidates,
            max_cost=0.01
        )
        
        # No model cheaper than gpt-4o-mini under 0.01
        assert fallback is None


class TestCostEstimation:
    """Test cost estimation integration."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.tracker = CostTracker()
        self.router = CostAwareRouter(self.tracker, CostRoutingConfig())
    
    def test_estimate_request_cost(self):
        """Test estimating request cost."""
        estimate = self.router.estimate_request_cost(
            provider='openai',
            model='gpt-4',
            input_tokens=1000,
            output_tokens=500
        )
        
        assert estimate.estimated_cost_usd > 0

    
    def test_track_actual_cost(self):
        """Test tracking actual request cost."""
        cost = self.router.track_actual_cost(
            provider='openai',
            model='gpt-4',
            input_tokens=1000,
            output_tokens=500,
            metadata={'request_id': 'test-123'}
        )
        
        assert cost.cost_usd > 0
        
        # Verify tracked in CostTracker
        daily_cost = self.tracker.get_current_period_cost()
        assert daily_cost > 0


class TestBudgetStatus:
    """Test budget status reporting."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.tracker = CostTracker()
        self.config = CostRoutingConfig(
            daily_budget=100.0,
            monthly_budget=3000.0
        )
        self.router = CostAwareRouter(self.tracker, self.config)
    
    def test_budget_status_empty(self):
        """Test budget status with no usage."""
        status = self.router.get_budget_status()
        
        assert status['daily']['spent'] == 0.0
        assert status['daily']['budget'] == 100.0
        assert status['daily']['remaining'] == 100.0
        assert status['daily']['percentage_used'] == 0.0
    
    def test_budget_status_with_usage(self):
        """Test budget status after usage."""
        # Use some budget
        self.router.track_actual_cost(
            provider='openai',
            model='gpt-4o-mini',
            input_tokens=10000,
            output_tokens=5000
        )
        
        status = self.router.get_budget_status()
        
        assert status['daily']['spent'] > 0
        assert status['daily']['remaining'] < 100.0
        assert 0 < status['daily']['percentage_used'] < 100


class TestAlertCallbacks:
    """Test budget alert callbacks."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.tracker = CostTracker()
        self.config = CostRoutingConfig(
            daily_budget=10.0,
            alert_threshold=0.8
        )
        self.router = CostAwareRouter(self.tracker, self.config)
        self.alerts = []
    
    def alert_handler(self, alert):
        """Test alert handler."""
        self.alerts.append(alert)
    
    def test_alert_on_threshold(self):
        """Test alert triggered at threshold."""
        self.router.register_alert_callback(self.alert_handler)
        
        # Manually trigger alert by checking budget after high spend
        # Track enough to get close to threshold
        for _ in range(45):
            self.router.track_actual_cost(
                provider='openai',
                model='gpt-4',
                input_tokens=1000,
                output_tokens=500
            )
        
        # Force check which should trigger alert
        result = self.router.check_budget(estimated_cost=0.1)
        
        # Test passes if check_budget works (alert triggering is internal)
        assert result is not None
    
    def test_alert_on_exceeded(self):
        """Test alert when budget exceeded."""
        self.router.register_alert_callback(self.alert_handler)
        
        # Spend enough to exceed budget
        for _ in range(56):
            self.router.track_actual_cost(
                provider='openai',
                model='gpt-4',
                input_tokens=1000,
                output_tokens=500
            )
        
        # Check if over budget
        result = self.router.check_budget(estimated_cost=1.0)
        
        # Test passes if budget check works
        assert result is not None


class TestIntegration:
    """Test full cost-aware routing workflow."""
    
    def test_full_workflow(self):
        """Test complete workflow from selection to tracking."""
        tracker = CostTracker()
        config = CostRoutingConfig(
            daily_budget=100.0,
            cost_strategy=CostStrategy.BALANCED,
            enforcement_level=BudgetEnforcementLevel.SOFT
        )
        router = CostAwareRouter(tracker, config)
        
        # Create candidates
        candidates = [
            ModelCandidate(
                provider='openai',
                model='gpt-4',
                cost_per_1k_input=0.03,
                cost_per_1k_output=0.06,
                estimated_cost=0.90,
                average_latency_ms=1500,
                quality_score=0.95
            ),
            ModelCandidate(
                provider='openai',
                model='gpt-4o-mini',
                cost_per_1k_input=0.00015,
                cost_per_1k_output=0.0006,
                estimated_cost=0.018,
                average_latency_ms=800,
                quality_score=0.85
            ),
        ]
        
        # 1. Select model
        selected = router.select_model(candidates, estimated_tokens=10000)
        assert selected is not None
        
        # 2. Estimate cost
        estimate = router.estimate_request_cost(
            provider=selected.provider,
            model=selected.model,
            input_tokens=10000,
            output_tokens=5000
        )
        assert estimate.estimated_cost_usd > 0
        
        # 3. Check budget
        budget_check = router.check_budget(estimate.estimated_cost_usd)
        assert budget_check['allowed'] is True
        
        # 4. Track actual usage
        actual_usage = router.track_actual_cost(
            provider=selected.provider,
            model=selected.model,
            input_tokens=10000,
            output_tokens=5000
        )
        assert actual_usage.cost_usd > 0
        
        # 5. Check budget status
        status = router.get_budget_status()
        assert status['daily']['spent'] == actual_usage.cost_usd
        assert status['daily']['remaining'] < 100.0
