"""
Comprehensive Tests for Agent Framework
========================================

Tests for Agent Role Boundaries, Model Cost Governance, and Orchestration.

Author: JMAY Framework
Version: 1.0.0
"""

import pytest
from datetime import datetime
from pathlib import Path
import tempfile
import json

from agent_framework import (
    AgentRoleBoundary,
    AgentCapability,
    AgentRestriction,
    EscalationRule,
    DisagreementProtocol,
    BoundaryViolationError,
    ActionType,
    EscalationLevel,
    DisagreementType,
    ModelCostGovernor,
    ModelConfig,
    ModelTier,
    ComplexityLevel,
    CostTracker,
    BudgetExceededError,
    UsageRecord,
    AgentFrameworkOrchestrator,
)


# ============================================================================
# Agent Role Boundary Tests
# ============================================================================

class TestAgentCapability:
    """Test AgentCapability class."""
    
    def test_create_valid_capability(self):
        """Test creating a valid capability."""
        cap = AgentCapability(
            name="read_data",
            description="Read from database",
            actions=[ActionType.READ]
        )
        assert cap.name == "read_data"
        assert ActionType.READ in cap.actions
    
    def test_capability_requires_name(self):
        """Test that capability requires a name."""
        with pytest.raises(ValueError):
            AgentCapability(
                name="",
                description="Test",
                actions=[ActionType.READ]
            )
    
    def test_capability_requires_actions(self):
        """Test that capability requires at least one action."""
        with pytest.raises(ValueError):
            AgentCapability(
                name="test",
                description="Test",
                actions=[]
            )


class TestAgentRestriction:
    """Test AgentRestriction class."""
    
    def test_create_valid_restriction(self):
        """Test creating a valid restriction."""
        res = AgentRestriction(
            name="no_delete",
            description="Cannot delete data",
            blocked_actions=[ActionType.DELETE],
            severity=EscalationLevel.CRITICAL
        )
        assert res.name == "no_delete"
        assert ActionType.DELETE in res.blocked_actions
    
    def test_restriction_requires_blocks(self):
        """Test that restriction requires blocked actions or patterns."""
        with pytest.raises(ValueError):
            AgentRestriction(
                name="test",
                description="Test",
                blocked_actions=[],
                blocked_patterns=[]
            )


class TestAgentRoleBoundary:
    """Test AgentRoleBoundary class."""
    
    @pytest.fixture
    def sample_agent(self):
        """Create a sample agent for testing."""
        return AgentRoleBoundary(
            role="test_agent",
            description="Test agent",
            capabilities=[
                AgentCapability(
                    name="read_data",
                    description="Read data",
                    actions=[ActionType.READ]
                ),
                AgentCapability(
                    name="write_data",
                    description="Write data",
                    actions=[ActionType.WRITE],
                    requires_approval=True
                )
            ],
            restrictions=[
                AgentRestriction(
                    name="no_delete",
                    description="Cannot delete",
                    blocked_actions=[ActionType.DELETE]
                )
            ]
        )
    
    def test_agent_initialization(self, sample_agent):
        """Test agent initialization."""
        assert sample_agent.role == "test_agent"
        assert len(sample_agent.capabilities) == 2
        assert len(sample_agent.restrictions) == 1
    
    def test_can_perform_allowed_action(self, sample_agent):
        """Test checking allowed action."""
        assert sample_agent.can_perform_action("read_data", ActionType.READ)
    
    def test_cannot_perform_disallowed_action(self, sample_agent):
        """Test checking disallowed action."""
        assert not sample_agent.can_perform_action("read_data", ActionType.WRITE)
    
    def test_cannot_perform_blocked_action(self, sample_agent):
        """Test that blocked actions are rejected."""
        sample_agent.add_capability(
            AgentCapability(
                name="delete_data",
                description="Delete data",
                actions=[ActionType.DELETE]
            )
        )
        # Even though capability exists, restriction blocks it
        assert not sample_agent.can_perform_action("delete_data", ActionType.DELETE)
    
    def test_execute_valid_action(self, sample_agent):
        """Test executing a valid action."""
        result = sample_agent.execute_action(
            capability_name="read_data",
            action=ActionType.READ,
            context={"file": "test.txt"}
        )
        assert result["status"] == "success"
        assert result["capability"] == "read_data"
    
    def test_execute_action_requiring_approval(self, sample_agent):
        """Test executing action that requires approval."""
        result = sample_agent.execute_action(
            capability_name="write_data",
            action=ActionType.WRITE
        )
        assert result["status"] == "pending_approval"
    
    def test_execute_invalid_action_raises_error(self, sample_agent):
        """Test that invalid action raises error."""
        with pytest.raises(BoundaryViolationError):
            sample_agent.execute_action(
                capability_name="read_data",
                action=ActionType.DELETE
            )
    
    def test_register_disagreement(self, sample_agent):
        """Test registering a disagreement."""
        disagreement = DisagreementProtocol(
            disagreement_type=DisagreementType.SAFETY_ISSUE,
            reason="Unsafe operation detected",
            alternative_suggestion="Use safer method"
        )
        result = sample_agent.register_disagreement(disagreement)
        assert result["blocked"] == True
        assert len(sample_agent.disagreement_history) == 1
    
    def test_add_remove_capability(self, sample_agent):
        """Test dynamically adding and removing capabilities."""
        new_cap = AgentCapability(
            name="new_feature",
            description="New feature",
            actions=[ActionType.EXECUTE]
        )
        sample_agent.add_capability(new_cap)
        assert "new_feature" in sample_agent.capabilities
        
        sample_agent.remove_capability("new_feature")
        assert "new_feature" not in sample_agent.capabilities
    
    def test_get_audit_report(self, sample_agent):
        """Test generating audit report."""
        # Execute some actions first
        sample_agent.execute_action("read_data", ActionType.READ)
        
        report = sample_agent.get_audit_report()
        assert report["role"] == "test_agent"
        assert "statistics" in report
        assert report["statistics"]["total_actions"] >= 1
    
    def test_export_config(self, sample_agent):
        """Test exporting configuration."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            filepath = f.name
        
        try:
            sample_agent.export_config(filepath)
            
            with open(filepath, 'r') as f:
                config = json.load(f)
            
            assert config["role"] == "test_agent"
            assert len(config["capabilities"]) == 2
        finally:
            Path(filepath).unlink()


# ============================================================================
# Model Cost Governor Tests
# ============================================================================

class TestModelConfig:
    """Test ModelConfig class."""
    
    def test_create_model_config(self):
        """Test creating model configuration."""
        model = ModelConfig(
            name="gpt-3.5-turbo",
            tier=ModelTier.STANDARD,
            cost_per_1k_tokens=0.0015,
            cost_per_1k_output_tokens=0.002
        )
        assert model.name == "gpt-3.5-turbo"
        assert model.tier == ModelTier.STANDARD
    
    def test_calculate_cost(self):
        """Test cost calculation."""
        model = ModelConfig(
            name="test-model",
            tier=ModelTier.STANDARD,
            cost_per_1k_tokens=0.001,
            cost_per_1k_output_tokens=0.002
        )
        cost = model.calculate_cost(1000, 500)
        assert cost == 0.001 + 0.001  # (1000/1000)*0.001 + (500/1000)*0.002


class TestCostTracker:
    """Test CostTracker class."""
    
    @pytest.fixture
    def tracker(self):
        """Create a cost tracker for testing."""
        return CostTracker(monthly_budget_usd=100.0)
    
    def test_tracker_initialization(self, tracker):
        """Test tracker initialization."""
        assert tracker.monthly_budget == 100.0
        assert tracker.get_current_month_spend() == 0.0
    
    def test_record_usage(self, tracker):
        """Test recording usage."""
        record = UsageRecord(
            timestamp=datetime.utcnow(),
            model_name="test-model",
            input_tokens=1000,
            output_tokens=500,
            cost_usd=0.05
        )
        tracker.record_usage(record)
        assert tracker.get_current_month_spend() == 0.05
    
    def test_budget_exceeded_error(self, tracker):
        """Test that budget exceeded raises error."""
        record = UsageRecord(
            timestamp=datetime.utcnow(),
            model_name="expensive-model",
            input_tokens=10000,
            output_tokens=5000,
            cost_usd=150.0  # Exceeds budget
        )
        with pytest.raises(BudgetExceededError):
            tracker.record_usage(record)
    
    def test_remaining_budget(self, tracker):
        """Test calculating remaining budget."""
        record = UsageRecord(
            timestamp=datetime.utcnow(),
            model_name="test-model",
            input_tokens=1000,
            output_tokens=500,
            cost_usd=25.0
        )
        tracker.record_usage(record)
        assert tracker.get_remaining_budget() == 75.0
    
    def test_budget_utilization(self, tracker):
        """Test calculating budget utilization."""
        record = UsageRecord(
            timestamp=datetime.utcnow(),
            model_name="test-model",
            input_tokens=1000,
            output_tokens=500,
            cost_usd=50.0
        )
        tracker.record_usage(record)
        assert tracker.get_budget_utilization() == 50.0


class TestModelCostGovernor:
    """Test ModelCostGovernor class."""
    
    @pytest.fixture
    def governor(self):
        """Create a governor for testing."""
        gov = ModelCostGovernor(
            monthly_budget_usd=100.0,
            default_tier=ModelTier.STANDARD
        )
        
        # Register test models
        gov.register_model(ModelConfig(
            name="cheap-model",
            tier=ModelTier.MICRO,
            cost_per_1k_tokens=0.0001,
            cost_per_1k_output_tokens=0.0002
        ))
        gov.register_model(ModelConfig(
            name="standard-model",
            tier=ModelTier.STANDARD,
            cost_per_1k_tokens=0.001,
            cost_per_1k_output_tokens=0.002
        ))
        gov.register_model(ModelConfig(
            name="premium-model",
            tier=ModelTier.PREMIUM,
            cost_per_1k_tokens=0.01,
            cost_per_1k_output_tokens=0.02
        ))
        
        return gov
    
    def test_governor_initialization(self, governor):
        """Test governor initialization."""
        assert governor.monthly_budget == 100.0
        assert len(governor.models) == 3
    
    def test_register_model(self, governor):
        """Test registering a model."""
        assert "cheap-model" in governor.models
        assert "standard-model" in governor.models
    
    def test_select_model_for_simple_task(self, governor):
        """Test selecting model for simple task."""
        decision = governor.select_model(
            task_type="simple_qa",
            complexity=ComplexityLevel.SIMPLE,
            estimated_input_tokens=100,
            estimated_output_tokens=50
        )
        # Should select cheaper model
        assert decision.selected_tier in [ModelTier.MICRO, ModelTier.NANO]
    
    def test_select_model_for_complex_task(self, governor):
        """Test selecting model for complex task."""
        decision = governor.select_model(
            task_type="complex_reasoning",
            complexity=ComplexityLevel.COMPLEX,
            estimated_input_tokens=1000,
            estimated_output_tokens=500
        )
        # Should select premium model
        assert decision.selected_tier == ModelTier.PREMIUM
    
    def test_record_usage(self, governor):
        """Test recording model usage."""
        governor.record_usage(
            model_name="standard-model",
            input_tokens=1000,
            output_tokens=500,
            success=True
        )
        assert governor.cost_tracker.get_current_month_spend() > 0
    
    def test_get_cost_summary(self, governor):
        """Test getting cost summary."""
        # Record some usage
        governor.record_usage(
            model_name="standard-model",
            input_tokens=1000,
            output_tokens=500
        )
        
        summary = governor.get_cost_summary()
        assert "total_cost_usd" in summary
        assert "remaining_budget" in summary
    
    def test_model_performance_report(self, governor):
        """Test getting model performance report."""
        governor.record_usage(
            model_name="standard-model",
            input_tokens=1000,
            output_tokens=500,
            success=True
        )
        
        report = governor.get_model_performance_report()
        assert "standard-model" in report
        assert report["standard-model"]["success_rate"] == 1.0


# ============================================================================
# Orchestrator Tests
# ============================================================================

class TestAgentFrameworkOrchestrator:
    """Test AgentFrameworkOrchestrator class."""
    
    @pytest.fixture
    def orchestrator(self):
        """Create an orchestrator for testing."""
        # Create agent
        agent = AgentRoleBoundary(
            role="test_agent",
            capabilities=[
                AgentCapability(
                    name="process_data",
                    description="Process data",
                    actions=[ActionType.EXECUTE]
                )
            ]
        )
        
        # Create governor
        governor = ModelCostGovernor(
            monthly_budget_usd=100.0
        )
        governor.register_model(ModelConfig(
            name="test-model",
            tier=ModelTier.STANDARD,
            cost_per_1k_tokens=0.001,
            cost_per_1k_output_tokens=0.002
        ))
        
        return AgentFrameworkOrchestrator(
            agent=agent,
            governor=governor
        )
    
    def test_orchestrator_initialization(self, orchestrator):
        """Test orchestrator initialization."""
        assert orchestrator.agent is not None
        assert orchestrator.governor is not None
    
    def test_execute_task(self, orchestrator):
        """Test executing a task through orchestrator."""
        result = orchestrator.execute_task(
            capability="process_data",
            task_type="processing",
            complexity=ComplexityLevel.MODERATE,
            estimated_input_tokens=500,
            estimated_output_tokens=250
        )
        assert result["status"] == "success"
        assert "agent" in result
        assert "model" in result
        assert "budget" in result
    
    def test_execute_task_dry_run(self, orchestrator):
        """Test dry run execution."""
        result = orchestrator.execute_task(
            capability="process_data",
            complexity=ComplexityLevel.SIMPLE,
            dry_run=True
        )
        assert result["status"] == "validated"
    
    def test_record_actual_usage(self, orchestrator):
        """Test recording actual usage."""
        orchestrator.record_actual_usage(
            model_name="test-model",
            input_tokens=500,
            output_tokens=250,
            success=True
        )
        assert orchestrator.governor.cost_tracker.get_current_month_spend() > 0
    
    def test_comprehensive_report(self, orchestrator):
        """Test generating comprehensive report."""
        # Execute a task first
        orchestrator.execute_task(
            capability="process_data",
            complexity=ComplexityLevel.SIMPLE
        )
        
        report = orchestrator.get_comprehensive_report()
        assert "agent" in report
        assert "cost_governance" in report
        assert "model_performance" in report
        assert "orchestration" in report


# ============================================================================
# Integration Tests
# ============================================================================

class TestIntegration:
    """Integration tests for the full framework."""
    
    def test_full_workflow(self):
        """Test complete workflow from agent creation to execution."""
        # Step 1: Create agent with capabilities
        agent = AgentRoleBoundary(
            role="customer_support",
            capabilities=[
                AgentCapability(
                    name="answer_question",
                    description="Answer customer questions",
                    actions=[ActionType.READ, ActionType.EXECUTE]
                )
            ],
            restrictions=[
                AgentRestriction(
                    name="no_refunds",
                    description="Cannot process refunds",
                    blocked_actions=[ActionType.WRITE]
                )
            ]
        )
        
        # Step 2: Create cost governor
        governor = ModelCostGovernor(monthly_budget_usd=50.0)
        governor.register_model(ModelConfig(
            name="fast-model",
            tier=ModelTier.STANDARD,
            cost_per_1k_tokens=0.001,
            cost_per_1k_output_tokens=0.002
        ))
        
        # Step 3: Create orchestrator
        orchestrator = AgentFrameworkOrchestrator(
            agent=agent,
            governor=governor
        )
        
        # Step 4: Execute task
        result = orchestrator.execute_task(
            capability="answer_question",
            task_type="qa",
            complexity=ComplexityLevel.SIMPLE,
            context={"question": "What is your return policy?"}
        )
        
        assert result["status"] == "success"
        assert result["model"]["selected"] == "fast-model"
        
        # Step 5: Record actual usage
        orchestrator.record_actual_usage(
            model_name="fast-model",
            input_tokens=100,
            output_tokens=200,
            success=True
        )
        
        # Step 6: Get report
        report = orchestrator.get_comprehensive_report()
        assert report["orchestration"]["total_executions"] >= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
