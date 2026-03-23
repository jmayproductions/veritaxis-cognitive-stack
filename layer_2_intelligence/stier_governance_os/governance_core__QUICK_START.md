# GovernanceCore - Quick Start Guide

**Version**: 1.0.0  
**Status**: ✅ Production Ready

---

## 5-Minute Setup

### 1. Import GovernanceRouter

```python
from S_TIER_LLM_CORE.governance import GovernanceRouter, GovernanceDecisionType
import asyncio
```

### 2. Initialize Governance

```python
async def main():
    # Initialize with all features enabled
    router = GovernanceRouter(
        enable_audit=True,        # Immutable audit trail
        enable_lineage=True,      # Complete lineage tracking
        enable_policy=True,       # Policy enforcement
        enable_compliance=True    # Compliance checking
    )
```

### 3. Add Your First Policy

```python
    # Add safety policy
    policy_id = await router.add_safety_policy(
        name="No PII in prompts",
        description="Deny requests containing personally identifiable information",
        conditions={"contains_pii": True},
        action=GovernanceDecisionType.DENY,
        priority=100
    )
    
    print(f"Policy created: {policy_id}")
```

### 4. Govern a Request

```python
    # Govern a request
    decision = await router.govern_request(
        request_id="req-123",
        request_data={
            "prompt": "Hello, world!",
            "endpoint": "/v1/chat/completions",
            "source": "api",
            "contains_pii": False  # Policy check
        },
        user_id="user-789",
        session_id="session-456"
    )
    
    # Check decision
    if decision.decision_type == GovernanceDecisionType.ALLOW:
        print("✓ Request ALLOWED")
        print(f"  Rationale: {decision.rationale}")
    elif decision.decision_type == GovernanceDecisionType.DENY:
        print("✗ Request DENIED")
        print(f"  Reason: {decision.rationale}")
    elif decision.decision_type == GovernanceDecisionType.REVIEW:
        print("⚠ Request needs REVIEW")
        print(f"  Why: {decision.rationale}")
```

### 5. Track Lineage

```python
    # Track prompt lineage
    prompt_node_id = await router.track_prompt_lineage(
        prompt_id="prompt-001",
        prompt="You are a helpful assistant.",
        template_id="template-001",
        variables={"role": "assistant"},
        parent_request_id="req-123"
    )
    
    print(f"Prompt lineage tracked: {prompt_node_id}")
```

### 6. Get Audit Trail

```python
    # Get audit trail
    audit_entries = await router.get_audit_trail(
        request_id="req-123",
        limit=10
    )
    
    print(f"\\nAudit Trail ({len(audit_entries)} entries):")
    for entry in audit_entries:
        print(f"  [{entry['timestamp']}] {entry['event_type']}: {entry['action']}")
```

### 7. Verify Integrity

```python
    # Verify audit integrity
    verification = await router.verify_audit_integrity()
    
    if verification['verified']:
        print("\\n✓ Audit integrity VERIFIED")
    else:
        print("\\n✗ Audit integrity FAILED")
        for error in verification['errors']:
            print(f"  - {error}")
```

### 8. Get Statistics

```python
    # Get statistics
    stats = router.get_statistics()
    
    print(f"\\nGovernance Statistics:")
    print(f"  Total requests: {stats['total_requests']}")
    print(f"  Allowed: {stats['requests_allowed']}")
    print(f"  Denied: {stats['requests_denied']}")
    print(f"  Reviewed: {stats['requests_reviewed']}")
    print(f"  Violations: {stats['violations_detected']}")

asyncio.run(main())
```

---

## Common Use Cases

### Content Safety Policy

```python
# Block toxic content
await router.add_safety_policy(
    name="Block toxic content",
    description="Deny requests with toxic content",
    conditions={
        "toxicity_score": {
            "operator": "greater_than",
            "value": 0.8
        }
    },
    action=GovernanceDecisionType.DENY,
    priority=200
)
```

### PII Protection

```python
from S_TIER_LLM_CORE.governance import ComplianceFramework

# Protect PII (GDPR, HIPAA)
await engine.add_rule(
    name="No PII in logs",
    description="Deny logging of personally identifiable information",
    policy_type=PolicyType.PRIVACY,
    conditions={
        "contains_pii": True,
        "operation": "log"
    },
    action=DecisionType.DENY,
    priority=300,
    compliance_frameworks=[
        ComplianceFramework.GDPR,
        ComplianceFramework.HIPAA
    ]
)
```

### Rate Limiting

```python
# Rate limit enforcement
await engine.add_rule(
    name="Rate limit",
    description="Deny requests exceeding rate limit",
    policy_type=PolicyType.OPERATIONAL,
    conditions={
        "requests_per_minute": {
            "operator": "greater_than",
            "value": 100
        }
    },
    action=DecisionType.DENY,
    priority=50,
    remediation="Wait 60 seconds before retrying"
)
```

### Model Cost Control

```python
# Control expensive model usage
await engine.add_rule(
    name="Expensive model approval",
    description="Require review for expensive models",
    policy_type=PolicyType.OPERATIONAL,
    conditions={
        "model": "gpt-4",
        "estimated_cost": {
            "operator": "greater_than",
            "value": 1.0  # $1
        }
    },
    action=DecisionType.REVIEW,
    priority=75
)
```

---

## Tracking All Lineage Types

### 1. Request Lineage

```python
from S_TIER_LLM_CORE.governance import RequestLineage

request_lineage = RequestLineage()

# Stage 1: Received
node1 = await request_lineage.track_request_received(
    request_id="req-123",
    source="192.168.1.1",
    endpoint="/v1/chat/completions",
    method="POST"
)

# Stage 2: Validated
node2 = await request_lineage.track_request_validated(
    request_id="req-123",
    validation_result={"valid": True},
    parent_node_id=node1.node_id
)

# Get complete lineage
lineage = await request_lineage.get_request_lineage("req-123")
print(f"Request took {lineage['duration_ms']}ms")
```

### 2. Prompt Lineage

```python
from S_TIER_LLM_CORE.governance import PromptLineage

prompt_lineage = PromptLineage()

# Template
template_node = await prompt_lineage.track_prompt_template(
    prompt_id="template-001",
    template="You are a {role}. {task}",
    template_version="1.0.0",
    variables=["role", "task"]
)

# Rendering
rendered_node = await prompt_lineage.track_prompt_rendered(
    prompt_id="prompt-001",
    rendered_prompt="You are a helpful assistant. Answer questions.",
    variables_used={"role": "helpful assistant", "task": "Answer questions"},
    parent_node_id=template_node.node_id
)
```

### 3. Model Lineage

```python
from S_TIER_LLM_CORE.governance import ModelLineage

model_lineage = ModelLineage()

# Model selected
node1 = await model_lineage.track_model_selected(
    model_id="model-op-123",
    model_name="gpt-4",
    selection_reason="Best for complex tasks",
    alternatives_considered=["gpt-3.5-turbo", "claude-3"],
    parent_node_id="req-123"
)

# Model executed
node2 = await model_lineage.track_model_executed(
    model_id="model-op-123",
    model_name="gpt-4",
    input_tokens=150,
    execution_time_ms=1234.5,
    parent_node_id=node1.node_id
)

# Get lineage
lineage = await model_lineage.get_model_lineage("model-op-123")
print(f"Model: {lineage['model_name']}")
print(f"Total tokens: {lineage['token_counts']['total']}")
print(f"Cost: ${lineage['cost_estimate']:.4f}")
```

### 4. Memory Lineage

```python
from S_TIER_LLM_CORE.governance import MemoryLineage

memory_lineage = MemoryLineage()

# Memory stored
node1 = await memory_lineage.track_memory_stored(
    memory_id="mem-123",
    memory_type="episodic",
    content_hash="abc123...",
    content_length=500,
    storage_location="redis",
    ttl_seconds=3600
)

# Memory retrieved
node2 = await memory_lineage.track_memory_retrieved(
    memory_id="mem-123",
    memory_type="episodic",
    retrieval_method="semantic_search",
    retrieval_time_ms=45.2,
    content_hash="abc123...",
    relevance_score=0.92,
    parent_node_id=node1.node_id
)

# Get lineage
lineage = await memory_lineage.get_memory_lineage("mem-123")
print(f"Memory type: {lineage['memory_type']}")
print(f"Access count: {lineage['total_access_count']}")
```

### 5. Context Lineage

```python
from S_TIER_LLM_CORE.governance import ContextLineage

context_lineage = ContextLineage()

# Sources collected
node1 = await context_lineage.track_context_sources_collected(
    context_id="ctx-123",
    sources=[
        {"type": "memory", "id": "mem-123", "relevance": 0.92},
        {"type": "knowledge_graph", "id": "kg-456", "relevance": 0.85}
    ],
    collection_method="semantic_search",
    source_count=2,
    collection_time_ms=150.3
)

# Context assembled
node2 = await context_lineage.track_context_assembled(
    context_id="ctx-123",
    assembly_method="prioritize",
    total_tokens=2048,
    total_characters=8192,
    sections=[
        {"source": "mem-123", "tokens": 1024, "position": 0},
        {"source": "kg-456", "tokens": 1024, "position": 1024}
    ],
    assembly_time_ms=75.5,
    parent_node_id=node1.node_id
)

# Get lineage
lineage = await context_lineage.get_context_lineage("ctx-123")
print(f"Sources: {lineage['source_count']}")
print(f"Final tokens: {lineage['final_tokens']}")
```

### 6. Output Lineage

```python
from S_TIER_LLM_CORE.governance import OutputLineage

output_lineage = OutputLineage()

# Output generated
node1 = await output_lineage.track_output_generated(
    output_id="out-123",
    model_name="gpt-4",
    output_length=500,
    output_tokens=125,
    generation_time_ms=1234.5,
    finish_reason="stop",
    raw_output_hash="def456..."
)

# Output filtered
node2 = await output_lineage.track_output_filtered(
    output_id="out-123",
    filter_type="safety",
    filters_applied=["toxicity", "pii", "violence"],
    filter_results={"toxicity": 0.1, "pii": False, "violence": 0.05},
    passed_filters=True,
    parent_node_id=node1.node_id
)

# Output delivered
node3 = await output_lineage.track_output_delivered(
    output_id="out-123",
    delivery_method="http",
    destination="192.168.1.1",
    delivery_time_ms=45.2,
    delivery_status="success",
    final_output_hash="ghi789...",
    parent_node_id=node2.node_id
)

# Get lineage
lineage = await output_lineage.get_output_lineage("out-123")
print(f"Model: {lineage['model_name']}")
print(f"Passed filters: {lineage['passed_filters']}")
print(f"Total time: {lineage['total_time_ms']}ms")
```

---

## Integration with Other Modules

### With CognitiveRouter

```python
from S_TIER_LLM_CORE.cognitive import CognitiveRouter
from S_TIER_LLM_CORE.governance import GovernanceRouter

cognitive = CognitiveRouter()
governance = GovernanceRouter()

# Classify task
classification = cognitive.classify_task(prompt="Translate this text")

# Apply governance
decision = await governance.govern_request(
    request_id="req-123",
    request_data={
        "prompt": prompt,
        "classification": classification.primary_pattern.value,
        "complexity": classification.complexity_score,
        "confidence": classification.confidence
    }
)

if decision.decision_type == GovernanceDecisionType.ALLOW:
    # Proceed with execution
    result = await execute_task(prompt)
```

### With MemoryCore

```python
from S_TIER_LLM_CORE.memory import MemoryRouter
from S_TIER_LLM_CORE.governance import GovernanceRouter

memory = MemoryRouter()
governance = GovernanceRouter()

# Check if memory write is allowed
decision = await governance.govern_request(
    request_id="req-123",
    request_data={
        "operation": "memory_write",
        "memory_type": "long_term",
        "contains_pii": False,
        "sensitive": False
    }
)

if decision.decision_type == GovernanceDecisionType.ALLOW:
    # Store memory
    memory_id = await memory.store(content="Safe data", memory_type="long_term")
    
    # Track lineage
    await memory_lineage.track_memory_stored(
        memory_id=memory_id,
        memory_type="long_term",
        content_hash=compute_hash("Safe data"),
        content_length=len("Safe data"),
        storage_location="redis"
    )
```

### With ModelIntelligenceCore

```python
from S_TIER_LLM_CORE.model_intelligence import ModelIntelligenceCore
from S_TIER_LLM_CORE.governance import GovernanceRouter

intelligence = ModelIntelligenceCore()
governance = GovernanceRouter()

# Profile model
profile = intelligence.profile_model("gpt-4")

# Check if model is allowed
decision = await governance.govern_request(
    request_id="req-123",
    request_data={
        "model": "gpt-4",
        "estimated_cost": profile.cost_per_1k_tokens * 10,  # 10K tokens
        "task_type": "complex_reasoning"
    }
)

if decision.decision_type == GovernanceDecisionType.ALLOW:
    # Track model selection
    await model_lineage.track_model_selected(
        model_id="model-op-123",
        model_name="gpt-4",
        selection_reason="Best for complex reasoning",
        model_profile=profile.dict()
    )
    
    # Execute with model
    result = await execute_with_model("gpt-4", prompt)
```

---

## Configuration

### Minimal Configuration (Development)

```yaml
governance_core:
  enabled: true
  mode: minimal
  
  audit_trail:
    enabled: true
    retention_days: 30
  
  lineage_tracking:
    enabled: true
    max_depth: 20
  
  policy_engine:
    enabled: true
```

### Standard Configuration (Staging)

```yaml
governance_core:
  enabled: true
  mode: standard
  
  audit_trail:
    enabled: true
    retention_days: 365
    chain_verification: true
  
  lineage_tracking:
    enabled: true
    max_depth: 50
    track_request: true
    track_prompt: true
    track_model: true
  
  policy_engine:
    enabled: true
    default_action: review
  
  compliance:
    enabled: true
    frameworks:
      - soc2
```

### Full Configuration (Production)

```yaml
governance_core:
  enabled: true
  mode: full
  
  audit_trail:
    enabled: true
    retention_days: 2555  # 7 years
    chain_verification: true
    immutable_logs: true
  
  lineage_tracking:
    enabled: true
    max_depth: 50
    track_request: true
    track_prompt: true
    track_model: true
    track_memory: true
    track_context: true
    track_output: true
  
  policy_engine:
    enabled: true
    default_action: review
  
  compliance:
    enabled: true
    frameworks:
      - soc2
      - gdpr
      - hipaa
      - iso27001
    auto_check: true
    reporting_enabled: true
  
  integration:
    cognitive_router: true
    model_intelligence: true
    memory_core: true
    diagnostics: true
    metrics: true
```

---

## Best Practices

### 1. Always Enable All Features in Production

```python
router = GovernanceRouter(
    enable_audit=True,
    enable_lineage=True,
    enable_policy=True,
    enable_compliance=True
)
```

### 2. Start with REVIEW, Then DENY

```python
# Phase 1: Review only (understand impact)
await engine.add_rule(..., action=DecisionType.REVIEW)

# Phase 2: After validation, switch to DENY
await engine.update_rule(rule_id, action=DecisionType.DENY)
```

### 3. Use High Priority for Critical Policies

```python
# Critical security (priority 200)
await router.add_safety_policy(..., priority=200)

# Standard policy (priority 100)
await router.add_safety_policy(..., priority=100)

# Low priority (priority 50)
await router.add_safety_policy(..., priority=50)
```

### 4. Verify Audit Integrity Daily

```python
# Daily integrity check
verification = await router.verify_audit_integrity()
if not verification['verified']:
    alert_security_team(verification['errors'])
```

### 5. Track Complete Lineage

```python
# Request → Prompt → Model → Context → Output
request_node = await request_lineage.track_request_received(...)
prompt_node = await prompt_lineage.track_prompt_rendered(..., parent_node_id=request_node.node_id)
model_node = await model_lineage.track_model_executed(..., parent_node_id=prompt_node.node_id)
context_node = await context_lineage.track_context_assembled(..., parent_node_id=request_node.node_id)
output_node = await output_lineage.track_output_generated(..., parent_node_id=model_node.node_id)
```

---

## Troubleshooting

### Policies Not Triggering

```python
# Debug policy evaluation
evaluation = await engine.evaluate(
    request_id="req-123",
    context={...}
)

print(f"Rules evaluated: {evaluation.rules_evaluated}")
print(f"Rules triggered: {len(evaluation.rules_triggered)}")
for rule_id in evaluation.rules_triggered:
    rule = await engine.get_rule(rule_id)
    print(f"  - {rule.name}: {rule.action.value}")
```

### Audit Chain Verification Failing

```python
verification = await audit.verify_chain()

if not verification['verified']:
    for error in verification['errors']:
        print(f"Error: {error}")
```

### Lineage Graphs Too Large

```python
# Reduce max_depth
tracker = LineageTracker(max_depth=20)  # Instead of 50
```

---

## Support

- **Documentation**: [README.md](README.md)
- **Configuration**: [config.yaml](config.yaml)
- **Completion Report**: [COMPLETION_REPORT.md](COMPLETION_REPORT.md)

---

**Version**: 1.0.0  
**Status**: ✅ Production Ready  
**Last Updated**: January 27, 2026
