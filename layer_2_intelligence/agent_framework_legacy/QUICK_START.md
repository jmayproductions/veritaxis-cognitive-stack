# Agent Framework - Quick Start Guide

**Version**: 1.0.0  
**Status**: Production Ready  
**Framework Type**: AI/Agent-Specific Drop-Ins

---

## 🎯 What This Framework Does

The Agent Framework provides **production-ready tools** for managing AI agents and controlling costs:

### 1️⃣ Agent Role & Boundary Framework
- **Define** what an agent can and cannot do
- **Enforce** hard boundaries automatically
- **Escalate** when limits are reached
- **Audit** all agent actions
- **Coordinate** multi-agent systems

### 2️⃣ Model Switching & Cost Governor
- **Auto-select** the cheapest model for each task
- **Escalate** to premium models only when needed
- **Track** all costs in real-time
- **Cap** monthly spending automatically
- **Optimize** model usage over time

---

## 🚀 Quick Start (60 seconds)

### Installation

```bash
# Navigate to agent_framework directory
cd agent_framework

# Import in your Python code
from agent_framework import (
    AgentRoleBoundary,
    AgentCapability,
    ActionType,
    ModelCostGovernor,
    ModelTier,
    AgentFrameworkOrchestrator
)
```

### Basic Usage

```python
# 1. Define Agent Capabilities
from agent_framework import *

agent = AgentRoleBoundary(
    role="customer_support",
    capabilities=[
        AgentCapability(
            name="answer_questions",
            description="Answer customer questions",
            actions=[ActionType.READ, ActionType.EXECUTE]
        ),
        AgentCapability(
            name="create_ticket",
            description="Create support tickets",
            actions=[ActionType.WRITE]
        )
    ],
    restrictions=[
        AgentRestriction(
            name="no_refunds",
            description="Cannot process refunds",
            blocked_actions=[ActionType.WRITE],
            severity=EscalationLevel.CRITICAL
        )
    ]
)

# 2. Set Up Cost Governance
governor = ModelCostGovernor(
    monthly_budget_usd=500.0,
    default_tier=ModelTier.STANDARD
)

# Register models
from agent_framework.model_cost_governor import get_openai_models
for model in get_openai_models():
    governor.register_model(model)

# 3. Execute Tasks with Orchestration
orchestrator = AgentFrameworkOrchestrator(
    agent=agent,
    governor=governor
)

result = orchestrator.execute_task(
    capability="answer_questions",
    task_type="qa",
    complexity=ComplexityLevel.SIMPLE,
    context={"question": "What is your return policy?"}
)

print(f"Model used: {result['model']['selected']}")
print(f"Cost: ${result['model']['estimated_cost']:.4f}")
```

---

## 📋 Core Concepts

### Agent Capabilities

**What an agent CAN do:**

```python
capability = AgentCapability(
    name="process_payments",
    description="Process customer payments",
    actions=[ActionType.WRITE, ActionType.EXECUTE],
    requires_approval=True,  # Require approval
    max_frequency=100  # Max 100 times per period
)
```

### Agent Restrictions

**What an agent CANNOT do:**

```python
restriction = AgentRestriction(
    name="no_account_deletion",
    description="Cannot delete customer accounts",
    blocked_actions=[ActionType.DELETE],
    severity=EscalationLevel.EMERGENCY
)
```

### Escalation Rules

**When to escalate to higher authority:**

```python
rule = EscalationRule(
    trigger="boundary_violation",
    level=EscalationLevel.CRITICAL,
    target_role="supervisor_agent",
    auto_escalate=True
)
```

### Disagreement Protocols

**How an agent can disagree:**

```python
disagreement = DisagreementProtocol(
    disagreement_type=DisagreementType.SAFETY_ISSUE,
    reason="Requested action may violate safety policy",
    alternative_suggestion="Use safer alternative method",
    requires_override=True
)

agent.register_disagreement(disagreement)
```

### Model Selection

**Automatic model selection based on task complexity:**

```python
# Simple task → cheap model (gpt-3.5-turbo)
decision = governor.select_model(
    complexity=ComplexityLevel.SIMPLE,
    estimated_input_tokens=100
)

# Complex task → premium model (gpt-4)
decision = governor.select_model(
    complexity=ComplexityLevel.EXPERT,
    estimated_input_tokens=5000
)
```

---

## 🎛️ CLI Usage

The framework includes a command-line interface:

```bash
# Initialize new agent configuration
python -m agent_framework.cli init --budget 500.0

# Test task execution
python -m agent_framework.cli test --dry-run

# Generate cost report
python -m agent_framework.cli cost-report --days 30

# Generate audit report
python -m agent_framework.cli audit
```

---

## 📊 Cost Governance Examples

### Track Spending

```python
# Get current month spending
current_spend = governor.cost_tracker.get_current_month_spend()
print(f"Current spend: ${current_spend:.2f}")

# Get remaining budget
remaining = governor.cost_tracker.get_remaining_budget()
print(f"Remaining: ${remaining:.2f}")

# Get budget utilization
utilization = governor.cost_tracker.get_budget_utilization()
print(f"Budget utilization: {utilization:.1f}%")
```

### Cost Summary Report

```python
summary = governor.get_cost_summary(days=30)
print(f"Total requests: {summary['total_requests']}")
print(f"Total cost: ${summary['total_cost_usd']:.2f}")
print(f"Avg cost per request: ${summary['avg_cost_per_request']:.4f}")
print(f"Success rate: {summary['success_rate']*100:.1f}%")
```

### Model Performance Report

```python
report = governor.get_model_performance_report()
for model_name, stats in report.items():
    print(f"{model_name}:")
    print(f"  Usage: {stats['usage_count']} times")
    print(f"  Success rate: {stats['success_rate']*100:.1f}%")
    print(f"  Avg latency: {stats['avg_latency_ms']:.0f}ms")
```

---

## 🔒 Multi-Agent Systems

### Parent-Child Hierarchy

```python
# Create supervisor agent
supervisor = AgentRoleBoundary(
    role="supervisor",
    capabilities=[...],
    child_agents=["worker_1", "worker_2"]
)

# Create worker agent with supervisor
worker = AgentRoleBoundary(
    role="worker_1",
    capabilities=[...],
    parent_agent="supervisor"
)

# Violations automatically escalate to supervisor
```

### Agent Coordination

```python
# Worker agent encounters boundary violation
try:
    worker.execute_action("restricted_action", ActionType.DELETE)
except BoundaryViolationError as e:
    # Auto-escalates to supervisor
    print(f"Escalated to: {worker.parent_agent}")
```

---

## 🧪 Testing

Run the comprehensive test suite:

```bash
# Run all tests
pytest agent_framework/test_agent_framework.py -v

# Run specific test class
pytest agent_framework/test_agent_framework.py::TestAgentRoleBoundary -v

# Run with coverage
pytest agent_framework/test_agent_framework.py --cov=agent_framework
```

---

## 📝 Audit & Reporting

### Agent Audit Report

```python
report = agent.get_audit_report()
print(f"Total actions: {report['statistics']['total_actions']}")
print(f"Disagreements: {report['statistics']['total_disagreements']}")
print(f"Escalations: {report['statistics']['total_escalations']}")
print(f"Violations: {report['statistics']['violation_attempts']}")
```

### Comprehensive System Report

```python
report = orchestrator.get_comprehensive_report()

# Includes:
# - Agent audit data
# - Cost governance metrics
# - Model performance stats
# - Orchestration summary

# Export to file
orchestrator.export_report("./reports/system_report.json")
```

---

## 💡 Real-World Examples

### Example 1: Customer Support Agent

```python
support_agent = AgentRoleBoundary(
    role="customer_support",
    capabilities=[
        AgentCapability("answer_questions", "Answer FAQs", [ActionType.READ]),
        AgentCapability("create_ticket", "Create support ticket", [ActionType.WRITE]),
        AgentCapability("lookup_order", "Look up orders", [ActionType.READ], max_frequency=100)
    ],
    restrictions=[
        AgentRestriction("no_refunds", "Cannot process refunds", [ActionType.WRITE]),
        AgentRestriction("no_account_deletion", "Cannot delete accounts", [ActionType.DELETE])
    ]
)
```

### Example 2: Code Review Agent

```python
code_reviewer = AgentRoleBoundary(
    role="code_reviewer",
    capabilities=[
        AgentCapability("analyze_code", "Analyze code quality", [ActionType.READ]),
        AgentCapability("suggest_improvements", "Suggest improvements", [ActionType.WRITE]),
        AgentCapability("approve_pr", "Approve pull requests", [ActionType.APPROVE])
    ],
    restrictions=[
        AgentRestriction("no_merge", "Cannot merge PRs", [ActionType.EXECUTE]),
        AgentRestriction("no_deploy", "Cannot deploy to production", [ActionType.EXECUTE])
    ]
)
```

### Example 3: Cost-Optimized Research Agent

```python
# Use cheap models for initial research
# Escalate to premium models for complex analysis

governor = ModelCostGovernor(monthly_budget_usd=200.0)

# Register model tiers
for model in get_openai_models():
    governor.register_model(model)

# Simple queries use gpt-3.5-turbo (~$0.002 per request)
decision = governor.select_model(
    task_type="simple_search",
    complexity=ComplexityLevel.SIMPLE
)

# Complex analysis uses gpt-4 (~$0.30 per request)
decision = governor.select_model(
    task_type="deep_analysis",
    complexity=ComplexityLevel.EXPERT
)
```

---

## 🎯 Best Practices

### 1. Define Clear Boundaries

```python
# ✅ Good: Specific, actionable boundaries
AgentCapability("send_email", "Send customer emails", [ActionType.WRITE])
AgentRestriction("no_spam", "Cannot send >10 emails/day", [ActionType.WRITE])

# ❌ Bad: Vague, unenforceable
AgentCapability("help_customers", "Help customers", [ActionType.EXECUTE])
```

### 2. Use Appropriate Model Tiers

```python
# ✅ Good: Match complexity to model tier
ComplexityLevel.SIMPLE → ModelTier.MICRO (cheap)
ComplexityLevel.EXPERT → ModelTier.PREMIUM (expensive)

# ❌ Bad: Always use expensive models
# This wastes budget on simple tasks
```

### 3. Monitor Budget Regularly

```python
# Set up budget warnings
governor = ModelCostGovernor(
    monthly_budget_usd=500.0,
    warning_threshold=0.8  # Warn at 80%
)

# Check utilization regularly
if governor.cost_tracker.get_budget_utilization() > 80:
    # Take action: reduce usage, increase budget, etc.
    pass
```

### 4. Log Disagreements

```python
# Always log disagreements for audit trail
disagreement = DisagreementProtocol(
    disagreement_type=DisagreementType.SAFETY_ISSUE,
    reason="...",
    logged=True  # ✅ Enable logging
)
```

---

## 🔧 Configuration Files

### Export Agent Configuration

```python
agent.export_config("./config/agent_config.json")
```

### Sample Configuration

```json
{
  "role": "customer_support",
  "description": "Customer support agent",
  "capabilities": [
    {
      "name": "answer_questions",
      "description": "Answer customer questions",
      "actions": ["read", "execute"],
      "requires_approval": false
    }
  ],
  "restrictions": [
    {
      "name": "no_refunds",
      "description": "Cannot process refunds",
      "blocked_actions": ["write"],
      "severity": "critical"
    }
  ]
}
```

---

## 📚 API Reference

### Key Classes

- **`AgentRoleBoundary`**: Main agent management class
- **`ModelCostGovernor`**: Cost governance and model selection
- **`AgentFrameworkOrchestrator`**: Unified orchestration layer
- **`CostTracker`**: Real-time cost tracking
- **`AgentCapability`**: Define agent capabilities
- **`AgentRestriction`**: Define agent restrictions

### Key Methods

- `agent.execute_action()`: Execute an action with boundary checks
- `governor.select_model()`: Select optimal model for task
- `governor.record_usage()`: Record actual model usage
- `orchestrator.execute_task()`: Execute task with full governance
- `agent.register_disagreement()`: Register agent disagreement
- `agent.get_audit_report()`: Generate audit report

---

## 🚨 Error Handling

```python
from agent_framework import BoundaryViolationError, BudgetExceededError

try:
    result = orchestrator.execute_task(...)
except BoundaryViolationError as e:
    print(f"Boundary violation: {e.violation_type}")
    print(f"Attempted: {e.attempted_action}")
except BudgetExceededError as e:
    print(f"Budget exceeded: ${e.current_spend} / ${e.budget_limit}")
```

---

## 📞 Support & Documentation

- **Full Documentation**: See `AGENT_FRAMEWORK_DOCS.md`
- **Examples**: See `examples/` directory
- **Tests**: See `test_agent_framework.py`
- **CLI Help**: `python -m agent_framework.cli --help`

---

## ✅ Quick Checklist

- [ ] Define agent role and capabilities
- [ ] Set agent restrictions and boundaries
- [ ] Configure cost governor with budget
- [ ] Register available models
- [ ] Set up orchestrator
- [ ] Execute test task
- [ ] Monitor costs and audit logs
- [ ] Export configuration for production

---

**Ready to go!** Start with the basic usage example above, then explore the full API reference.
