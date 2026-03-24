"""
Agent Framework - AI/Agent-Specific Drop-Ins
===========================================

Production-ready framework for managing agent roles, boundaries, and cost governance.

Components:
-----------
1. Agent Role & Boundary Framework
   - Defines what an agent can/cannot do
   - Escalation protocols
   - Disagreement mechanisms
   - Multi-agent coordination

2. Model Switching & Cost Governor
   - Automatic model selection based on task complexity
   - Cost tracking and budget enforcement
   - Monthly burn rate caps
   - Model performance analytics

Usage:
------
    from agent_framework import AgentRoleBoundary, ModelCostGovernor
    
    # Define agent boundaries
    agent = AgentRoleBoundary(
        role="customer_support",
        capabilities=["answer_questions", "create_tickets"],
        restrictions=["no_refunds", "no_account_deletion"]
    )
    
    # Configure cost governance
    governor = ModelCostGovernor(
        default_model="gpt-3.5-turbo",
        premium_model="gpt-4",
        monthly_budget_usd=500.0
    )

Author: JMAY Framework
Version: 1.0.0
License: See LICENSE file
"""

__version__ = "1.0.0"
__author__ = "JMAY Framework"
__status__ = "Production"

from .agent_role_boundary import (
    AgentRoleBoundary,
    AgentCapability,
    AgentRestriction,
    EscalationRule,
    DisagreementProtocol,
    BoundaryViolationError,
    ActionType,
    EscalationLevel,
    DisagreementType,
)

from .model_cost_governor import (
    ModelCostGovernor,
    ModelTier,
    CostTracker,
    BudgetExceededError,
    ModelSwitchDecision,
    ComplexityLevel,
    ModelConfig,
    UsageRecord,
    get_openai_models,
    get_anthropic_models,
)

from .orchestrator import AgentFrameworkOrchestrator

__all__ = [
    # Agent Role & Boundary
    "AgentRoleBoundary",
    "AgentCapability",
    "AgentRestriction",
    "EscalationRule",
    "DisagreementProtocol",
    "BoundaryViolationError",
    "ActionType",
    "EscalationLevel",
    "DisagreementType",
    
    # Model & Cost Governance
    "ModelCostGovernor",
    "ModelTier",
    "CostTracker",
    "BudgetExceededError",
    "ModelSwitchDecision",
    "ComplexityLevel",
    "ModelConfig",
    "UsageRecord",
    "get_openai_models",
    "get_anthropic_models",
    
    # Orchestration
    "AgentFrameworkOrchestrator",
]
