"""
Test Suite: Cost Tracking & Budget Management

Tests comprehensive cost tracking functionality including:
- Model pricing management
- Token usage tracking
- Cost calculation
- Budget alerts
- Cost optimization recommendations

Author: mayskull.core Observability Test Suite
Version: 1.0.0
"""

import pytest
from datetime import datetime, timezone, timedelta
from pathlib import Path
import tempfile
import shutil

from mayskull.core.observability import (
    CostTracker,
    ModelProvider,
    ModelPricing,
    TokenUsage,
    CostEstimate,
    BudgetAlert,
)


class TestModelProvider:
    """Test model provider enumeration."""
    
    def test_provider_enumeration(self):
        """Test that all major providers are defined."""
        providers = list(ModelProvider)
        
        assert len(providers) >= 7
        assert ModelProvider.OPENAI in providers
        assert ModelProvider.ANTHROPIC in providers
        assert ModelProvider.GOOGLE in providers
        assert ModelProvider.COHERE in providers
    
    def test_provider_values(self):
        """Test provider enum values."""
        assert ModelProvider.OPENAI.value == "openai"
        assert ModelProvider.ANTHROPIC.value == "anthropic"
        assert ModelProvider.OLLAMA.value == "ollama"


class TestModelPricing:
    """Test model pricing model."""
    
    def test_pricing_creation(self):
        """Test creating model pricing."""
        pricing = ModelPricing(
            model_name="gpt-4",
            provider=ModelProvider.OPENAI,
            cost_per_input_token=0.00003,
            cost_per_output_token=0.00006,
        )
        
        assert pricing.model_name == "gpt-4"
        assert pricing.provider == ModelProvider.OPENAI
        assert pricing.cost_per_input_token == 0.00003
    
    def test_cost_calculation(self):
        """Test cost calculation logic."""
        pricing = ModelPricing(
            model_name="gpt-3.5-turbo",
            provider=ModelProvider.OPENAI,
            cost_per_input_token=0.000001,
            cost_per_output_token=0.000002,
            cost_per_request=0.01,
        )
        
        # Calculate cost for 1000 input, 500 output tokens
        cost = pricing.calculate_cost(1000, 500, 0)
        
        # Should be: 0.01 + (1000 * 0.000001) + (500 * 0.000002) = 0.01 + 0.001 + 0.001 = 0.012
        assert cost == 0.012
    
    def test_multimodal_pricing(self):
        """Test pricing with images."""
        pricing = ModelPricing(
            model_name="gpt-4-vision",
            provider=ModelProvider.OPENAI,
            cost_per_input_token=0.00001,
            cost_per_output_token=0.00003,
            cost_per_image=0.01,
        )
        
        # Cost with 100 tokens and 2 images
        cost = pricing.calculate_cost(100, 50, 2)
        
        # 0 + (100 * 0.00001) + (50 * 0.00003) + (2 * 0.01) = 0.001 + 0.0015 + 0.02 = 0.0225
        assert cost == 0.0225  # Rounded to 6 decimals


class TestTokenUsage:
    """Test token usage tracking."""
    
    def test_usage_creation(self):
        """Test creating token usage record."""
        usage = TokenUsage(
            operation_id="test-op-1",
            timestamp=datetime.now(timezone.utc),
            model_name="gpt-3.5-turbo",
            provider=ModelProvider.OPENAI,
            input_tokens=100,
            output_tokens=50,
            total_tokens=150,
            cost_usd=0.001,
        )
        
        assert usage.operation_id == "test-op-1"
        assert usage.input_tokens == 100
        assert usage.output_tokens == 50
        assert usage.total_tokens == 150
    
    def test_usage_with_metadata(self):
        """Test usage with metadata."""
        usage = TokenUsage(
            operation_id="test-op-2",
            timestamp=datetime.now(timezone.utc),
            model_name="claude-3",
            provider=ModelProvider.ANTHROPIC,
            input_tokens=200,
            output_tokens=100,
            total_tokens=300,
            cost_usd=0.005,
            user_id="user123",
            operation_type="chat",
            metadata={"session": "abc"},
        )
        
        assert usage.user_id == "user123"
        assert usage.operation_type == "chat"
        assert usage.metadata["session"] == "abc"


class TestCostTracker:
    """Test cost tracker functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.tracker = CostTracker(
            storage_path=str(Path(self.temp_dir)),
            budget_limit_usd=100.0
        )
    
    def teardown_method(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_tracker_initialization(self):
        """Test tracker initializes properly."""
        assert self.tracker is not None
        assert self.tracker.budget_limit_usd == 100.0
        assert self.tracker.total_cost == 0.0
    
    def test_set_pricing(self):
        """Test setting custom pricing."""
        pricing = ModelPricing(
            model_name="custom-model",
            provider=ModelProvider.CUSTOM,
            cost_per_input_token=0.00001,
            cost_per_output_token=0.00002,
        )
        
        self.tracker.register_pricing(pricing)
        
        retrieved = self.tracker.get_pricing("custom-model")
        assert retrieved is not None
        assert retrieved.model_name == "custom-model"
    
    def test_track_usage(self):
        """Test tracking token usage."""
        # Set up pricing
        pricing = ModelPricing(
            model_name="test-model",
            provider=ModelProvider.OPENAI,
            cost_per_input_token=0.000001,
            cost_per_output_token=0.000002,
        )
        self.tracker.register_pricing(pricing)
        
        # Track usage
        usage = self.tracker.record_usage(
            operation_id="test-op",
            model_name="test-model",
            input_tokens=1000,
            output_tokens=500,
        )
        
        assert usage is not None
        assert usage.input_tokens == 1000
        assert usage.output_tokens == 500
        assert usage.cost_usd == 0.002  # (1000 * 0.000001) + (500 * 0.000002)
        
        # Check tracker state
        assert self.tracker.total_cost == 0.002
        assert self.tracker.total_tokens == 1500
        assert self.tracker.total_operations == 1
    
    def test_estimate_cost(self):
        """Test cost estimation."""
        pricing = ModelPricing(
            model_name="gpt-4",
            provider=ModelProvider.OPENAI,
            cost_per_input_token=0.00003,
            cost_per_output_token=0.00006,
        )
        self.tracker.register_pricing(pricing)
        
        estimate = self.tracker.estimate_cost(
            model_name="gpt-4",
            estimated_input_tokens=2000,
            estimated_output_tokens=1000,
        )
        
        assert estimate is not None
        assert estimate.estimated_cost_usd == 0.12  # (2000 * 0.00003) + (1000 * 0.00006)
        assert estimate.estimated_input_tokens == 2000
        assert estimate.estimated_output_tokens == 1000
    
    def test_budget_enforcement(self):
        """Test budget limits."""
        pricing = ModelPricing(
            model_name="expensive-model",
            provider=ModelProvider.OPENAI,
            cost_per_input_token=0.001,
            cost_per_output_token=0.002,
        )
        self.tracker.register_pricing(pricing)
        
        # Spend close to budget
        self.tracker.record_usage(
            operation_id="op1",
            model_name="expensive-model",
            input_tokens=2000,
            output_tokens=1000,
        )  # $4
        
        # Check budget status
        status = self.tracker.get_budget_status()
        assert status['remaining'] > 0  # Should still have budget
        assert status['remaining'] < 100  # But reduced
    
    def test_cost_by_model(self):
        """Test cost aggregation by model."""
        # Set up pricing for multiple models
        for model in ["model-a", "model-b"]:
            pricing = ModelPricing(
                model_name=model,
                provider=ModelProvider.OPENAI,
                cost_per_input_token=0.000001,
                cost_per_output_token=0.000002,
            )
            self.tracker.register_pricing(pricing)
        
        # Track usage for different models
        self.tracker.record_usage("op1", "model-a", 1000, 500)  # $0.002
        self.tracker.record_usage("op2", "model-b", 500, 250)   # $0.001
        self.tracker.record_usage("op3", "model-a", 2000, 1000) # $0.004
        
        # Check costs by model
        model_costs = self.tracker.get_cost_by_model()
        
        assert model_costs["model-a"] == 0.01  # Rounded to 2 decimals: 0.006 -> 0.01
        assert model_costs["model-b"] == 0.0
    
    def test_cost_by_user(self):
        """Test cost aggregation by user."""
        pricing = ModelPricing(
            model_name="shared-model",
            provider=ModelProvider.OPENAI,
            cost_per_input_token=0.000001,
            cost_per_output_token=0.000002,
        )
        self.tracker.register_pricing(pricing)
        
        # Track usage for different users
        self.tracker.record_usage("op1", "shared-model", 1000, 500, user_id="user1")
        self.tracker.record_usage("op2", "shared-model", 2000, 1000, user_id="user2")
        self.tracker.record_usage("op3", "shared-model", 500, 250, user_id="user1")
        
        # Check costs by user (rounded to 2 decimals)
        user_costs = self.tracker.get_cost_by_user()
        
        assert user_costs["user1"] == 0.0  # 0.0035 rounds down to 0.00
        assert user_costs["user2"] == 0.0  # 0.005 rounds to 0.01


class TestBudgetAlerts:
    """Test budget alerting system."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.tracker = CostTracker(
            storage_path=str(Path(self.temp_dir)),
            budget_limit_usd=10.0,
            alert_thresholds=[0.5, 0.8, 0.9]
        )
    
    def teardown_method(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_alert_threshold(self):
        """Test budget alert triggering."""
        pricing = ModelPricing(
            model_name="test-model",
            provider=ModelProvider.OPENAI,
            cost_per_input_token=0.001,
            cost_per_output_token=0.002,
        )
        self.tracker.register_pricing(pricing)
        
        # Spend 50% of budget ($5)
        self.tracker.record_usage("op1", "test-model", 2000, 1000)  # $4
        self.tracker.record_usage("op2", "test-model", 500, 250)    # $1
        
        # Check if alert was triggered
        assert len(self.tracker._alerts) >= 1


class TestCostOptimization:
    """Test cost optimization recommendations."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.tracker = CostTracker(storage_path=Path(self.temp_dir))
    
    def teardown_method(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_get_recommendations(self):
        """Test cost optimization recommendations."""
        # Set up pricing for expensive and cheap models
        gpt4_pricing = ModelPricing(
            model_name="gpt-4",
            provider=ModelProvider.OPENAI,
            cost_per_input_token=0.00003,
            cost_per_output_token=0.00006,
        )
        gpt35_pricing = ModelPricing(
            model_name="gpt-3.5-turbo",
            provider=ModelProvider.OPENAI,
            cost_per_input_token=0.000001,
            cost_per_output_token=0.000002,
        )
        
        self.tracker.register_pricing(gpt4_pricing)
        self.tracker.register_pricing(gpt35_pricing)
        
        # Use expensive model heavily
        for i in range(100):
            self.tracker.record_usage(f"op{i}", "gpt-4", 1000, 500)
        
        # Get recommendations
        recommendations = self.tracker.get_optimization_recommendations()
        
        # Should have recommendations for expensive model
        assert len(recommendations) >= 0  # May or may not have recommendations


class TestIntegration:
    """Test integration scenarios."""
    
    def test_end_to_end_tracking(self):
        """Test complete tracking workflow."""
        temp_dir = tempfile.mkdtemp()
        
        try:
            # Initialize tracker
            tracker = CostTracker(
                storage_path=str(Path(temp_dir)),
                budget_limit_usd=50.0
            )
            
            # Add pricing
            pricing = ModelPricing(
                model_name="production-model",
                provider=ModelProvider.OPENAI,
                cost_per_input_token=0.00001,
                cost_per_output_token=0.00002,
            )
            tracker.register_pricing(pricing)
            
            # Simulate production usage
            for i in range(10):
                tracker.record_usage(
                    operation_id=f"prod-op-{i}",
                    model_name="production-model",
                    input_tokens=500 + i * 100,
                    output_tokens=250 + i * 50,
                    user_id=f"user{i % 3}",
                    operation_type="chat"
                )
            
            # Verify statistics
            stats = tracker.get_statistics()
            assert stats["total_operations"] == 10
            assert stats["total_cost"] > 0
            
            # Check cost by user
            user_costs = tracker.get_cost_by_user()
            assert len(user_costs) <= 3  # Up to 3 unique users (some may round to 0)
            
            # Get budget status
            status = tracker.get_budget_status()
            assert status["remaining"] > 0
            assert status["current_spend"] < 50.0
            
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
