"""
Agent Framework - Example Usage
================================

Demonstrates the key features of the Agent Framework.

Run: python examples/basic_usage.py
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent_framework import (
    AgentRoleBoundary,
    AgentCapability,
    AgentRestriction,
    ActionType,
    EscalationLevel,
    DisagreementProtocol,
    DisagreementType,
    ModelCostGovernor,
    ModelTier,
    ComplexityLevel,
    AgentFrameworkOrchestrator,
    BoundaryViolationError,
    BudgetExceededError
)
from agent_framework.model_cost_governor import get_openai_models


def demo_agent_boundaries():
    """Demonstrate agent role and boundary framework."""
    print("=" * 60)
    print("DEMO 1: Agent Role & Boundary Framework")
    print("=" * 60)
    
    # Create agent with capabilities and restrictions
    agent = AgentRoleBoundary(
        role="customer_support",
        description="AI customer support agent",
        capabilities=[
            AgentCapability(
                name="answer_questions",
                description="Answer customer questions",
                actions=[ActionType.READ, ActionType.EXECUTE]
            ),
            AgentCapability(
                name="create_ticket",
                description="Create support ticket",
                actions=[ActionType.WRITE],
                max_frequency=50
            )
        ],
        restrictions=[
            AgentRestriction(
                name="no_refunds",
                description="Cannot process refunds",
                blocked_actions=[ActionType.WRITE],
                severity=EscalationLevel.CRITICAL
            ),
            AgentRestriction(
                name="no_account_deletion",
                description="Cannot delete customer accounts",
                blocked_actions=[ActionType.DELETE],
                severity=EscalationLevel.EMERGENCY
            )
        ]
    )
    
    print(f"\nAgent Role: {agent.role}")
    print(f"Capabilities: {list(agent.capabilities.keys())}")
    print(f"Restrictions: {list(agent.restrictions.keys())}")
    
    # Test 1: Execute allowed action
    print("\n--- Test 1: Execute Allowed Action ---")
    result = agent.execute_action(
        capability_name="answer_questions",
        action=ActionType.EXECUTE,
        context={"question": "What is your return policy?"}
    )
    print(f"Result: {result['status']}")
    
    # Test 2: Try restricted action
    print("\n--- Test 2: Try Restricted Action ---")
    try:
        agent.execute_action(
            capability_name="answer_questions",
            action=ActionType.DELETE
        )
    except BoundaryViolationError as e:
        print(f"Violation caught: {e.violation_type}")
        print(f"Attempted: {e.attempted_action}")
    
    # Test 3: Register disagreement
    print("\n--- Test 3: Register Disagreement ---")
    disagreement = DisagreementProtocol(
        disagreement_type=DisagreementType.SAFETY_ISSUE,
        reason="Requested action may expose sensitive data",
        alternative_suggestion="Use anonymized data instead"
    )
    result = agent.register_disagreement(disagreement)
    print(f"Disagreement registered: ID {result['disagreement_id']}")
    print(f"Action blocked: {result['blocked']}")
    
    # Test 4: Get audit report
    print("\n--- Test 4: Audit Report ---")
    report = agent.get_audit_report()
    print(f"Total actions: {report['statistics']['total_actions']}")
    print(f"Disagreements: {report['statistics']['total_disagreements']}")
    print(f"Violations: {report['statistics']['violation_attempts']}")
    
    print("\n[OK] Agent boundary demo complete\n")


def demo_cost_governance():
    """Demonstrate model cost governance."""
    print("=" * 60)
    print("DEMO 2: Model Switching & Cost Governor")
    print("=" * 60)
    
    # Create cost governor
    governor = ModelCostGovernor(
        monthly_budget_usd=100.0,
        default_tier=ModelTier.STANDARD
    )
    
    # Register models
    for model in get_openai_models():
        governor.register_model(model)
    
    print(f"\nMonthly Budget: ${governor.monthly_budget}")
    print(f"Registered Models: {len(governor.models)}")
    print(f"Models: {list(governor.models.keys())}")
    
    # Test 1: Select model for simple task
    print("\n--- Test 1: Simple Task (should use cheap model) ---")
    decision = governor.select_model(
        task_type="simple_qa",
        complexity=ComplexityLevel.SIMPLE,
        estimated_input_tokens=100,
        estimated_output_tokens=50
    )
    print(f"Selected: {decision.selected_model}")
    print(f"Tier: {decision.selected_tier.value}")
    print(f"Estimated cost: ${decision.estimated_cost:.4f}")
    print(f"Reason: {decision.reason}")
    
    # Test 2: Select model for complex task
    print("\n--- Test 2: Complex Task (should use premium model) ---")
    decision = governor.select_model(
        task_type="complex_reasoning",
        complexity=ComplexityLevel.COMPLEX,
        estimated_input_tokens=2000,
        estimated_output_tokens=1000
    )
    print(f"Selected: {decision.selected_model}")
    print(f"Tier: {decision.selected_tier.value}")
    print(f"Estimated cost: ${decision.estimated_cost:.4f}")
    
    # Test 3: Record usage
    print("\n--- Test 3: Record Usage ---")
    governor.record_usage(
        model_name="gpt-3.5-turbo",
        input_tokens=500,
        output_tokens=250,
        success=True,
        latency_ms=1200.5
    )
    
    current_spend = governor.cost_tracker.get_current_month_spend()
    remaining = governor.cost_tracker.get_remaining_budget()
    utilization = governor.cost_tracker.get_budget_utilization()
    
    print(f"Current spend: ${current_spend:.4f}")
    print(f"Remaining budget: ${remaining:.4f}")
    print(f"Budget utilization: {utilization:.2f}%")
    
    # Test 4: Get cost summary
    print("\n--- Test 4: Cost Summary ---")
    summary = governor.get_cost_summary(days=1)
    print(f"Total requests: {summary['total_requests']}")
    print(f"Total cost: ${summary['total_cost_usd']:.4f}")
    if summary['total_requests'] > 0:
        print(f"Avg per request: ${summary['avg_cost_per_request']:.4f}")
    
    print("\n[OK] Cost governance demo complete\n")


def demo_orchestration():
    """Demonstrate unified orchestration."""
    print("=" * 60)
    print("DEMO 3: Agent Framework Orchestration")
    print("=" * 60)
    
    # Create agent
    agent = AgentRoleBoundary(
        role="data_analyst",
        capabilities=[
            AgentCapability(
                name="analyze_data",
                description="Analyze data sets",
                actions=[ActionType.READ, ActionType.EXECUTE]
            )
        ]
    )
    
    # Create governor
    governor = ModelCostGovernor(monthly_budget_usd=50.0)
    for model in get_openai_models():
        governor.register_model(model)
    
    # Create orchestrator
    orchestrator = AgentFrameworkOrchestrator(
        agent=agent,
        governor=governor
    )
    
    print(f"\nAgent: {agent.role}")
    print(f"Budget: ${governor.monthly_budget}")
    
    # Execute task
    print("\n--- Execute Task ---")
    result = orchestrator.execute_task(
        capability="analyze_data",
        task_type="analysis",
        complexity=ComplexityLevel.MODERATE,
        context={"dataset": "sales_2024.csv"},
        estimated_input_tokens=1000,
        estimated_output_tokens=500
    )
    
    print(f"Status: {result['status']}")
    print(f"Model selected: {result['model']['selected']}")
    print(f"Estimated cost: ${result['model']['estimated_cost']:.4f}")
    print(f"Budget utilization: {result['budget']['utilization_pct']:.2f}%")
    print(f"Execution time: {result['execution_time_ms']:.1f}ms")
    
    # Record actual usage
    print("\n--- Record Actual Usage ---")
    orchestrator.record_actual_usage(
        model_name=result['model']['selected'],
        input_tokens=987,
        output_tokens=456,
        success=True,
        latency_ms=1345.2
    )
    print("[OK] Usage recorded")
    
    # Get comprehensive report
    print("\n--- Comprehensive Report ---")
    report = orchestrator.get_comprehensive_report()
    print(f"Total executions: {report['orchestration']['total_executions']}")
    print(f"Agent actions: {report['agent']['statistics']['total_actions']}")
    print(f"Current spend: ${report['cost_governance']['current_month_spend']:.4f}")
    
    print("\n[OK] Orchestration demo complete\n")


def main():
    """Run all demos."""
    print("\n")
    print("*" * 60)
    print("*" + " " * 58 + "*")
    print("*" + " " * 10 + "AGENT FRAMEWORK - DEMO" + " " * 26 + "*")
    print("*" + " " * 58 + "*")
    print("*" * 60)
    print("\n")
    
    # Run demos
    demo_agent_boundaries()
    demo_cost_governance()
    demo_orchestration()
    
    print("=" * 60)
    print("ALL DEMOS COMPLETE")
    print("=" * 60)
    print("\nKey Takeaways:")
    print("1. Agent boundaries enforce what agents can/cannot do")
    print("2. Cost governor auto-selects models based on complexity")
    print("3. Orchestrator provides unified management")
    print("4. Full audit trails and cost tracking included")
    print("\nSee QUICK_START.md for more examples!")
    print()


if __name__ == "__main__":
    main()
