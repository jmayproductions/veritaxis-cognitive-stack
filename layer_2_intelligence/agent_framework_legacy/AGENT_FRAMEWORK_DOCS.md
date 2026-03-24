# Agent Framework - Complete Documentation

**Version**: 1.0.0  
**Status**: Production Ready  
**License**: See LICENSE file

---

## Table of Contents

1. [Introduction](#introduction)
2. [Architecture](#architecture)
3. [Installation](#installation)
4. [Core Concepts](#core-concepts)
5. [Agent Role & Boundary Framework](#agent-role--boundary-framework)
6. [Model Switching & Cost Governor](#model-switching--cost-governor)
7. [Orchestration](#orchestration)
8. [Multi-Agent Systems](#multi-agent-systems)
9. [API Reference](#api-reference)
10. [Advanced Usage](#advanced-usage)
11. [Production Deployment](#production-deployment)
12. [Troubleshooting](#troubleshooting)

---

## Introduction

The **Agent Framework** is a production-ready system for managing AI agents with automated cost control. It provides two main capabilities:

### 1. Agent Role & Boundary Framework
Defines and enforces what an agent can and cannot do, with built-in escalation and disagreement mechanisms.

### 2. Model Switching & Cost Governor
Automatically selects the most cost-effective model for each task while maintaining quality and respecting budget constraints.

### Key Features
- ✅ Declarative capability and restriction definitions
- ✅ Hard boundary enforcement with automatic violation detection
- ✅ Intelligent model selection based on task complexity
- ✅ Real-time cost tracking with budget caps
- ✅ Multi-agent coordination support
- ✅ Comprehensive audit trails
- ✅ CLI for management and reporting

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│              AgentFrameworkOrchestrator                 │
│  (Unified coordination layer)                           │
└──────────────────┬──────────────────┬───────────────────┘
                   │                  │
         ┌─────────▼────────┐ ┌──────▼──────────────┐
         │ AgentRoleBoundary│ │ ModelCostGovernor   │
         │                  │ │                     │
         │ • Capabilities   │ │ • Model Selection   │
         │ • Restrictions   │ │ • Cost Tracking     │
         │ • Escalations    │ │ • Budget Enforcement│
         │ • Disagreements  │ │ • Performance Stats │
         └──────────────────┘ └─────────────────────┘
```

### Component Relationships

1. **AgentRoleBoundary**: Manages agent capabilities, restrictions, and boundaries
2. **ModelCostGovernor**: Selects models and tracks costs
3. **AgentFrameworkOrchestrator**: Coordinates both systems seamlessly

---

## Installation

### Requirements
- Python 3.8+
- No external dependencies required (self-contained)

### Setup

```bash
# Navigate to frameworks directory
cd "S:\Stack Template\frameworks"

# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# The agent_framework is ready to use
from agent_framework import *
```

---

## Core Concepts

### Action Types

Actions represent what an agent can do:

```python
from agent_framework import ActionType

ActionType.READ       # Read data
ActionType.WRITE      # Write/modify data
ActionType.DELETE     # Delete data
ActionType.EXECUTE    # Execute operations
ActionType.ESCALATE   # Escalate to higher authority
ActionType.DELEGATE   # Delegate to another agent
ActionType.APPROVE    # Approve requests
ActionType.REJECT     # Reject requests
```

### Capability Definition

Capabilities define **what an agent CAN do**:

```python
from agent_framework import AgentCapability, ActionType

capability = AgentCapability(
    name="answer_questions",
    description="Answer customer questions from knowledge base",
    actions=[ActionType.READ, ActionType.EXECUTE],
    parameters={"max_results": 10},
    requires_approval=False,
    max_frequency=1000,  # Max 1000 times per period
    context_requirements=["user_id", "session_id"]
)
```

### Restriction Definition

Restrictions define **what an agent CANNOT do**:

```python
from agent_framework import AgentRestriction, EscalationLevel

restriction = AgentRestriction(
    name="no_financial_transactions",
    description="Cannot process payments or refunds",
    blocked_actions=[ActionType.WRITE, ActionType.DELETE],
    blocked_patterns=[r".*refund.*", r".*payment.*"],
    severity=EscalationLevel.CRITICAL,
    exception_handler=custom_handler_function
)
```

### Escalation Levels

```python
from agent_framework import EscalationLevel

EscalationLevel.INFO       # Informational
EscalationLevel.WARNING    # Warning level
EscalationLevel.CRITICAL   # Critical - immediate attention
EscalationLevel.EMERGENCY  # Emergency - highest priority
```

### Model Tiers

```python
from agent_framework import ModelTier

ModelTier.NANO      # Cheapest, simplest tasks
ModelTier.MICRO     # Very cheap, simple tasks
ModelTier.STANDARD  # Default tier, balanced
ModelTier.PREMIUM   # Expensive, complex tasks
ModelTier.ULTRA     # Most expensive, highest capability
```

### Complexity Levels

```python
from agent_framework import ComplexityLevel

ComplexityLevel.TRIVIAL   # Trivial tasks → NANO tier
ComplexityLevel.SIMPLE    # Simple tasks → MICRO tier
ComplexityLevel.MODERATE  # Moderate tasks → STANDARD tier
ComplexityLevel.COMPLEX   # Complex tasks → PREMIUM tier
ComplexityLevel.EXPERT    # Expert tasks → ULTRA tier
```

---

## Agent Role & Boundary Framework

### Creating an Agent

```python
from agent_framework import (
    AgentRoleBoundary,
    AgentCapability,
    AgentRestriction,
    ActionType,
    EscalationLevel
)

agent = AgentRoleBoundary(
    role="customer_support_agent",
    description="Handles customer inquiries and support requests",
    capabilities=[
        AgentCapability(
            name="answer_questions",
            description="Answer questions from knowledge base",
            actions=[ActionType.READ, ActionType.EXECUTE]
        ),
        AgentCapability(
            name="create_ticket",
            description="Create support ticket",
            actions=[ActionType.WRITE],
            requires_approval=False
        ),
        AgentCapability(
            name="escalate_to_human",
            description="Escalate complex issues to human agent",
            actions=[ActionType.ESCALATE],
            requires_approval=True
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
            name="no_account_modifications",
            description="Cannot modify customer accounts",
            blocked_actions=[ActionType.WRITE, ActionType.DELETE],
            severity=EscalationLevel.EMERGENCY
        )
    ]
)
```

### Checking Permissions

```python
# Check if action is allowed
can_read = agent.can_perform_action(
    capability_name="answer_questions",
    action=ActionType.READ,
    context={"user_id": "123"}
)

if can_read:
    print("Action allowed")
else:
    print("Action denied")
```

### Executing Actions

```python
# Execute an allowed action
try:
    result = agent.execute_action(
        capability_name="answer_questions",
        action=ActionType.EXECUTE,
        context={
            "user_id": "123",
            "question": "What is your return policy?"
        }
    )
    print(f"Status: {result['status']}")
    
except BoundaryViolationError as e:
    print(f"Violation: {e.violation_type}")
    print(f"Attempted: {e.attempted_action}")
```

### Dry Run Validation

```python
# Validate without executing
result = agent.execute_action(
    capability_name="create_ticket",
    action=ActionType.WRITE,
    context={"issue": "Payment failed"},
    dry_run=True
)

if result['status'] == 'validated':
    # Action would succeed
    pass
```

### Dynamic Capability Management

```python
# Add new capability at runtime
new_capability = AgentCapability(
    name="send_email",
    description="Send email to customer",
    actions=[ActionType.WRITE],
    max_frequency=50
)
agent.add_capability(new_capability)

# Remove capability
agent.remove_capability("send_email")

# Add restriction
new_restriction = AgentRestriction(
    name="no_spam",
    description="Cannot send spam emails",
    blocked_patterns=[r".*spam.*", r".*urgent.*"]
)
agent.add_restriction(new_restriction)
```

### Disagreement Protocols

```python
from agent_framework import DisagreementProtocol, DisagreementType

# Agent disagrees with a request
disagreement = DisagreementProtocol(
    disagreement_type=DisagreementType.SAFETY_ISSUE,
    reason="Requested action may violate data privacy policy",
    alternative_suggestion="Use anonymized data instead",
    evidence={"policy_section": "3.2", "regulation": "GDPR Article 5"},
    requires_override=True,
    logged=True
)

result = agent.register_disagreement(disagreement, block_action=True)
print(f"Disagreement ID: {result['disagreement_id']}")
print(f"Action blocked: {result['blocked']}")
```

### Audit Reports

```python
# Generate comprehensive audit report
report = agent.get_audit_report()

print(f"Role: {report['role']}")
print(f"Total actions: {report['statistics']['total_actions']}")
print(f"Disagreements: {report['statistics']['total_disagreements']}")
print(f"Escalations: {report['statistics']['total_escalations']}")
print(f"Violations: {report['statistics']['violation_attempts']}")

# Recent actions
for action in report['recent_actions']:
    print(f"  - {action['capability']} at {action['timestamp']}")
```

### Configuration Export

```python
# Export agent configuration to JSON
agent.export_config("./configs/agent_config.json")
```

---

## Model Switching & Cost Governor

### Setting Up Cost Governance

```python
from agent_framework import ModelCostGovernor, ModelTier, ModelConfig

governor = ModelCostGovernor(
    monthly_budget_usd=500.0,
    default_tier=ModelTier.STANDARD,
    auto_escalate=True,
    storage_path="./data/cost_tracking.json"
)
```

### Registering Models

```python
# Register individual model
model = ModelConfig(
    name="gpt-3.5-turbo",
    tier=ModelTier.STANDARD,
    cost_per_1k_tokens=0.0015,
    cost_per_1k_output_tokens=0.002,
    max_tokens=4096,
    capabilities=["chat", "completion", "function_calling"],
    recommended_for=["general", "chat", "simple_coding"]
)
governor.register_model(model)

# Or use pre-configured model sets
from agent_framework.model_cost_governor import get_openai_models, get_anthropic_models

for model in get_openai_models():
    governor.register_model(model)

for model in get_anthropic_models():
    governor.register_model(model)
```

### Automatic Model Selection

```python
from agent_framework import ComplexityLevel

# Simple task - selects cheap model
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

# Complex task - selects premium model
decision = governor.select_model(
    task_type="complex_reasoning",
    complexity=ComplexityLevel.EXPERT,
    estimated_input_tokens=5000,
    estimated_output_tokens=2000,
    required_capabilities=["reasoning", "function_calling"]
)
```

### Recording Usage

```python
# Record actual model usage
governor.record_usage(
    model_name="gpt-3.5-turbo",
    input_tokens=1523,
    output_tokens=487,
    task_type="qa",
    complexity=ComplexityLevel.SIMPLE,
    success=True,
    latency_ms=1250.5
)
```

### Budget Monitoring

```python
# Check current spending
current_spend = governor.cost_tracker.get_current_month_spend()
print(f"Current spend: ${current_spend:.2f}")

# Check remaining budget
remaining = governor.cost_tracker.get_remaining_budget()
print(f"Remaining: ${remaining:.2f}")

# Check budget utilization
utilization = governor.cost_tracker.get_budget_utilization()
print(f"Budget utilization: {utilization:.1f}%")

# Handle budget exceeded
from agent_framework import BudgetExceededError

try:
    decision = governor.select_model(...)
except BudgetExceededError as e:
    print(f"Budget exceeded: ${e.current_spend} / ${e.budget_limit}")
    # Take corrective action
```

### Cost Analytics

```python
# Get usage statistics
stats = governor.cost_tracker.get_usage_stats(days=30)

print(f"Total requests: {stats['total_requests']}")
print(f"Total cost: ${stats['total_cost_usd']:.2f}")
print(f"Average cost per request: ${stats['avg_cost_per_request']:.4f}")
print(f"Success rate: {stats['success_rate']*100:.1f}%")

# Model breakdown
for model, data in stats['model_breakdown'].items():
    print(f"\n{model}:")
    print(f"  Cost: ${data['cost_usd']:.2f}")
    print(f"  Tokens: {data['tokens']:,}")
    print(f"  Requests: {data['requests']}")
```

### Model Performance Report

```python
report = governor.get_model_performance_report()

for model_name, perf in report.items():
    print(f"{model_name}:")
    print(f"  Tier: {perf['tier']}")
    print(f"  Usage count: {perf['usage_count']}")
    print(f"  Success rate: {perf['success_rate']*100:.1f}%")
    print(f"  Avg latency: {perf['avg_latency_ms']:.0f}ms")
```

### Cost Summary Report

```python
summary = governor.get_cost_summary(days=30)

print(f"Period: {summary['period_days']} days")
print(f"Total cost: ${summary['total_cost_usd']:.2f}")
print(f"Current month spend: ${summary['current_month_spend']:.2f}")
print(f"Remaining budget: ${summary['remaining_budget']:.2f}")
print(f"Budget utilization: {summary['budget_utilization_pct']:.1f}%")

# Recommendations
print("\nRecommendations:")
for rec in summary['recommendations']:
    print(f"  - {rec}")
```

---

## Orchestration

### Creating an Orchestrator

```python
from agent_framework import AgentFrameworkOrchestrator

orchestrator = AgentFrameworkOrchestrator(
    agent=my_agent,
    governor=my_governor,
    enable_auto_escalation=True,
    enable_cost_warnings=True
)
```

### Executing Tasks

```python
# Execute task with full governance
result = orchestrator.execute_task(
    capability="answer_questions",
    task_type="qa",
    complexity=ComplexityLevel.MODERATE,
    context={
        "user_id": "123",
        "question": "How do I reset my password?"
    },
    estimated_input_tokens=500,
    estimated_output_tokens=250
)

# Result includes everything
print(f"Status: {result['status']}")
print(f"Model used: {result['model']['selected']}")
print(f"Estimated cost: ${result['model']['estimated_cost']:.4f}")
print(f"Budget utilization: {result['budget']['utilization_pct']:.1f}%")
```

### Recording Actual Usage

```python
# After task completion, record actual usage
orchestrator.record_actual_usage(
    model_name="gpt-3.5-turbo",
    input_tokens=487,
    output_tokens=213,
    success=True,
    latency_ms=1150.3
)
```

### Comprehensive Reporting

```python
# Get full system report
report = orchestrator.get_comprehensive_report()

# Report includes:
# - Agent audit data
# - Cost governance metrics
# - Model performance stats
# - Orchestration summary

# Export to file
orchestrator.export_report("./reports/full_report.json")
```

---

## Multi-Agent Systems

### Parent-Child Hierarchy

```python
# Create supervisor agent
supervisor = AgentRoleBoundary(
    role="supervisor_agent",
    description="Supervises worker agents",
    capabilities=[...],
    child_agents=["worker_1", "worker_2", "worker_3"]
)

# Create worker agents
worker_1 = AgentRoleBoundary(
    role="worker_1",
    description="Worker agent 1",
    capabilities=[...],
    restrictions=[...],
    parent_agent="supervisor_agent"  # Link to supervisor
)

worker_2 = AgentRoleBoundary(
    role="worker_2",
    description="Worker agent 2",
    parent_agent="supervisor_agent"
)
```

### Automatic Escalation

```python
# Worker encounters boundary violation
try:
    worker_1.execute_action("restricted_capability", ActionType.DELETE)
except BoundaryViolationError as e:
    # Automatically escalates to supervisor
    print(f"Escalated to: {worker_1.parent_agent}")
```

### Escalation Rules

```python
from agent_framework import EscalationRule, EscalationLevel

rule = EscalationRule(
    trigger="boundary_violation",
    level=EscalationLevel.CRITICAL,
    target_role="supervisor_agent",
    context={"priority": "high"},
    auto_escalate=True,
    timeout_seconds=300
)

agent.escalation_rules.append(rule)
```

---

## API Reference

### AgentRoleBoundary

```python
class AgentRoleBoundary:
    def __init__(
        self,
        role: str,
        description: str = "",
        capabilities: Optional[List[AgentCapability]] = None,
        restrictions: Optional[List[AgentRestriction]] = None,
        escalation_rules: Optional[List[EscalationRule]] = None,
        parent_agent: Optional[str] = None,
        child_agents: Optional[List[str]] = None
    )
    
    def can_perform_action(
        self,
        capability_name: str,
        action: ActionType,
        context: Optional[Dict[str, Any]] = None
    ) -> bool
    
    def execute_action(
        self,
        capability_name: str,
        action: ActionType,
        context: Optional[Dict[str, Any]] = None,
        dry_run: bool = False
    ) -> Dict[str, Any]
    
    def register_disagreement(
        self,
        disagreement: DisagreementProtocol,
        block_action: bool = True
    ) -> Dict[str, Any]
    
    def add_capability(self, capability: AgentCapability)
    def remove_capability(self, capability_name: str)
    def add_restriction(self, restriction: AgentRestriction)
    def get_audit_report(self) -> Dict[str, Any]
    def export_config(self, filepath: str)
```

### ModelCostGovernor

```python
class ModelCostGovernor:
    def __init__(
        self,
        monthly_budget_usd: float,
        default_tier: ModelTier = ModelTier.STANDARD,
        cost_tracker: Optional[CostTracker] = None,
        auto_escalate: bool = True,
        storage_path: Optional[str] = None
    )
    
    def register_model(self, model_config: ModelConfig)
    
    def select_model(
        self,
        task_type: str = "general",
        complexity: ComplexityLevel = ComplexityLevel.MODERATE,
        estimated_input_tokens: int = 1000,
        estimated_output_tokens: int = 500,
        required_capabilities: Optional[List[str]] = None,
        max_cost_usd: Optional[float] = None
    ) -> ModelSwitchDecision
    
    def record_usage(
        self,
        model_name: str,
        input_tokens: int,
        output_tokens: int,
        task_type: str = "general",
        complexity: ComplexityLevel = ComplexityLevel.MODERATE,
        success: bool = True,
        latency_ms: Optional[float] = None
    )
    
    def get_cost_summary(self, days: int = 30) -> Dict[str, Any]
    def get_model_performance_report(self) -> Dict[str, Any]
```

### AgentFrameworkOrchestrator

```python
class AgentFrameworkOrchestrator:
    def __init__(
        self,
        agent: AgentRoleBoundary,
        governor: ModelCostGovernor,
        enable_auto_escalation: bool = True,
        enable_cost_warnings: bool = True
    )
    
    def execute_task(
        self,
        capability: str,
        task_type: str = "general",
        complexity: ComplexityLevel = ComplexityLevel.MODERATE,
        context: Optional[Dict[str, Any]] = None,
        estimated_input_tokens: int = 1000,
        estimated_output_tokens: int = 500,
        dry_run: bool = False
    ) -> Dict[str, Any]
    
    def record_actual_usage(
        self,
        model_name: str,
        input_tokens: int,
        output_tokens: int,
        success: bool = True,
        latency_ms: Optional[float] = None
    )
    
    def get_comprehensive_report(self) -> Dict[str, Any]
    def export_report(self, filepath: str)
```

---

## Advanced Usage

### Custom Capability Validation

```python
def custom_validator(context: Dict[str, Any]) -> bool:
    # Custom validation logic
    return context.get("user_verified", False)

capability = AgentCapability(
    name="sensitive_operation",
    description="Sensitive operation requiring verification",
    actions=[ActionType.WRITE],
    context_requirements=["user_verified"]
)
```

### Custom Restriction Handlers

```python
def handle_violation(violation: BoundaryViolationError):
    # Custom handling logic
    log_to_security_system(violation)
    send_alert(violation)

restriction = AgentRestriction(
    name="security_critical",
    description="Security critical operation",
    blocked_actions=[ActionType.DELETE],
    exception_handler=handle_violation
)
```

### Dynamic Budget Adjustment

```python
# Increase budget mid-month if needed
governor.cost_tracker.monthly_budget = 750.0

# Adjust warning threshold
governor.cost_tracker.warning_threshold = 0.9
```

### Model Tier Override

```python
# Force specific model regardless of complexity
decision = governor.select_model(
    complexity=ComplexityLevel.SIMPLE
)
# Override with premium model
decision.selected_model = "gpt-4"
decision.selected_tier = ModelTier.PREMIUM
```

---

## Production Deployment

### Persistent Storage

```python
# Enable persistent storage for cost tracking
governor = ModelCostGovernor(
    monthly_budget_usd=500.0,
    storage_path="./data/production/cost_tracking.json"
)

# Data is automatically saved on each usage record
# and loaded on initialization
```

### Monitoring Integration

```python
# Export reports for monitoring systems
report = orchestrator.get_comprehensive_report()

# Send to monitoring service
send_to_datadog(report)
send_to_prometheus(report)
```

### Production Configuration

```python
# Production agent configuration
production_agent = AgentRoleBoundary(
    role="production_customer_support",
    capabilities=[...],
    restrictions=[...],
    escalation_rules=[
        EscalationRule(
            trigger="boundary_violation",
            level=EscalationLevel.CRITICAL,
            target_role="human_supervisor",
            auto_escalate=True
        )
    ]
)

# Export for version control
production_agent.export_config("./configs/production_agent.json")
```

### Health Checks

```python
def health_check() -> bool:
    """Check system health."""
    # Check budget
    if governor.cost_tracker.get_budget_utilization() > 95:
        return False
    
    # Check violation rate
    report = agent.get_audit_report()
    violation_rate = (
        report['statistics']['violation_attempts'] /
        max(report['statistics']['total_actions'], 1)
    )
    if violation_rate > 0.1:  # More than 10% violations
        return False
    
    return True
```

---

## Troubleshooting

### Common Issues

#### 1. Budget Exceeded Error

```python
try:
    result = orchestrator.execute_task(...)
except BudgetExceededError as e:
    print(f"Budget exceeded: ${e.current_spend} / ${e.budget_limit}")
    
    # Solutions:
    # 1. Increase budget
    governor.cost_tracker.monthly_budget = 1000.0
    
    # 2. Wait for next billing period
    # 3. Use cheaper models
    # 4. Reduce usage
```

#### 2. Boundary Violation

```python
try:
    agent.execute_action("restricted_action", ActionType.DELETE)
except BoundaryViolationError as e:
    print(f"Violation: {e.violation_type}")
    
    # Solutions:
    # 1. Add capability if appropriate
    agent.add_capability(new_capability)
    
    # 2. Remove restriction if appropriate
    # 3. Use different capability
    # 4. Escalate to parent agent
```

#### 3. No Suitable Model Found

```python
try:
    decision = governor.select_model(
        complexity=ComplexityLevel.EXPERT,
        required_capabilities=["vision", "reasoning"]
    )
except ValueError as e:
    print("No model matches requirements")
    
    # Solutions:
    # 1. Register more models
    # 2. Relax capability requirements
    # 3. Increase budget
```

### Debug Mode

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Now all operations will log detailed information
```

---

## Performance Optimization

### Reduce Token Usage

```python
# Use more accurate token estimates
decision = governor.select_model(
    estimated_input_tokens=precise_count,  # Use actual count
    estimated_output_tokens=precise_estimate
)
```

### Cache Agent Configurations

```python
# Cache agent config to avoid recreation
agent_cache = {}

def get_agent(role: str) -> AgentRoleBoundary:
    if role not in agent_cache:
        agent_cache[role] = create_agent(role)
    return agent_cache[role]
```

### Batch Operations

```python
# Process multiple tasks in batch
tasks = [...]
results = []

for task in tasks:
    result = orchestrator.execute_task(**task)
    results.append(result)
```

---

## Appendix

### Predefined Model Configurations

#### OpenAI Models
- `gpt-3.5-turbo`: Standard tier, balanced cost/performance
- `gpt-4`: Premium tier, complex reasoning
- `gpt-4-turbo`: Premium tier, long context

#### Anthropic Models
- `claude-instant-1.2`: Standard tier, long context
- `claude-3-sonnet`: Premium tier, complex reasoning

### Example Configurations

See `examples/` directory for:
- Customer support agent
- Code review agent
- Research agent
- Multi-agent system

---

**End of Documentation**

For support, see [QUICK_START.md](QUICK_START.md) or contact the development team.
