"""
Command-Line Interface for Agent Framework
===========================================

Provides CLI commands for managing agents, models, and costs.

Author: JMAY Framework
Version: 1.0.0
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

from agent_framework import (
    AgentRoleBoundary,
    AgentCapability,
    AgentRestriction,
    ActionType,
    EscalationLevel,
    ModelCostGovernor,
    ModelTier,
    ComplexityLevel,
    AgentFrameworkOrchestrator,
    get_openai_models,
    get_anthropic_models
)


def create_sample_agent() -> AgentRoleBoundary:
    """Create a sample customer support agent."""
    return AgentRoleBoundary(
        role="customer_support",
        description="AI customer support agent with defined boundaries",
        capabilities=[
            AgentCapability(
                name="answer_questions",
                description="Answer customer questions from knowledge base",
                actions=[ActionType.READ, ActionType.EXECUTE]
            ),
            AgentCapability(
                name="create_ticket",
                description="Create support ticket for unresolved issues",
                actions=[ActionType.WRITE, ActionType.EXECUTE],
                requires_approval=False
            ),
            AgentCapability(
                name="lookup_order",
                description="Look up customer order information",
                actions=[ActionType.READ],
                max_frequency=100
            )
        ],
        restrictions=[
            AgentRestriction(
                name="no_refunds",
                description="Cannot process refunds",
                blocked_actions=[ActionType.WRITE, ActionType.EXECUTE],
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


def create_sample_governor(budget: float) -> ModelCostGovernor:
    """Create a sample cost governor with common models."""
    governor = ModelCostGovernor(
        monthly_budget_usd=budget,
        default_tier=ModelTier.STANDARD,
        auto_escalate=True
    )
    
    # Register OpenAI models
    for model in get_openai_models():
        governor.register_model(model)
    
    # Register Anthropic models
    for model in get_anthropic_models():
        governor.register_model(model)
    
    return governor


def cmd_init(args):
    """Initialize a new agent framework configuration."""
    print("[INFO] Initializing agent framework...")
    
    # Validate budget
    if not isinstance(args.budget, (int, float)) or args.budget <= 0:
        raise ValueError(f"Budget must be positive number, got: {args.budget}")
    if args.budget > 1_000_000:
        raise ValueError(f"Budget exceeds maximum ($1M): ${args.budget}")
    
    # Validate output path
    if not isinstance(args.output, str) or len(args.output) == 0:
        raise ValueError("Output directory must be non-empty string")
    if len(args.output) > 260:  # Windows max path
        raise ValueError(f"Output path too long (max 260): {len(args.output)}")
    
    # Create sample agent
    agent = create_sample_agent()
    
    # Create governor
    governor = create_sample_governor(args.budget)
    
    # Save configs
    output_dir = Path(args.output)
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        raise ValueError(f"Cannot create output directory: {e}")
    
    agent.export_config(str(output_dir / "agent_config.json"))
    
    print(f"[OK] Agent framework initialized in: {output_dir}")
    print(f"[INFO] Agent role: {agent.role}")
    print(f"[INFO] Capabilities: {len(agent.capabilities)}")
    print(f"[INFO] Monthly budget: ${args.budget:.2f}")


def cmd_test_task(args):
    """Test a task execution."""
    print("[INFO] Testing task execution...")
    
    # Create agent and governor
    agent = create_sample_agent()
    governor = create_sample_governor(args.budget)
    
    # Create orchestrator
    orchestrator = AgentFrameworkOrchestrator(
        agent=agent,
        governor=governor
    )
    
    # Execute test task
    result = orchestrator.execute_task(
        capability="answer_questions",
        task_type="qa",
        complexity=ComplexityLevel.SIMPLE,
        context={"question": "What is your return policy?"},
        estimated_input_tokens=100,
        estimated_output_tokens=200,
        dry_run=args.dry_run
    )
    
    print(f"[OK] Task execution completed")
    print(json.dumps(result, indent=2))


def cmd_cost_report(args):
    """Generate cost report."""
    print("[INFO] Generating cost report...")
    
    # Validate budget
    if not isinstance(args.budget, (int, float)) or args.budget <= 0:
        raise ValueError(f"Budget must be positive number, got: {args.budget}")
    if args.budget > 1_000_000:
        raise ValueError(f"Budget exceeds maximum ($1M): ${args.budget}")
    
    # Validate days
    if not isinstance(args.days, int) or args.days <= 0:
        raise ValueError(f"Days must be positive integer, got: {args.days}")
    if args.days > 365:
        raise ValueError(f"Days exceeds maximum (365): {args.days}")
    
    governor = create_sample_governor(args.budget)
    
    # Note: In real usage, this would load from persisted storage
    summary = governor.get_cost_summary(days=args.days)
    
    print("[OK] Cost Summary:")
    print(json.dumps(summary, indent=2))


def cmd_agent_audit(args):
    """Generate agent audit report."""
    print("[INFO] Generating agent audit report...")
    
    agent = create_sample_agent()
    report = agent.get_audit_report()
    
    print("[OK] Agent Audit Report:")
    print(json.dumps(report, indent=2))


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Agent Framework - AI/Agent management with cost governance"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Init command
    init_parser = subparsers.add_parser("init", help="Initialize agent framework")
    init_parser.add_argument(
        "--budget",
        type=float,
        default=500.0,
        help="Monthly budget in USD (default: 500.0)"
    )
    init_parser.add_argument(
        "--output",
        type=str,
        default="./agent_config",
        help="Output directory for configs"
    )
    
    # Test task command
    test_parser = subparsers.add_parser("test", help="Test task execution")
    test_parser.add_argument(
        "--budget",
        type=float,
        default=500.0,
        help="Monthly budget in USD"
    )
    test_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate only, don't execute"
    )
    
    # Cost report command
    cost_parser = subparsers.add_parser("cost-report", help="Generate cost report")
    cost_parser.add_argument(
        "--budget",
        type=float,
        default=500.0,
        help="Monthly budget in USD"
    )
    cost_parser.add_argument(
        "--days",
        type=int,
        default=30,
        help="Number of days to analyze"
    )
    
    # Agent audit command
    audit_parser = subparsers.add_parser("audit", help="Generate agent audit report")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Execute command
    commands = {
        "init": cmd_init,
        "test": cmd_test_task,
        "cost-report": cmd_cost_report,
        "audit": cmd_agent_audit
    }
    
    try:
        commands[args.command](args)
    except Exception as e:
        print(f"[ERROR] {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
