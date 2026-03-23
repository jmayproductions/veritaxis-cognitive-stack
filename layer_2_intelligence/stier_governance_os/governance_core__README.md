# GovernanceCore v1.0.0

**AI Governance & Trust Architecture for S_TIER_LLM_CORE**

---

## Philosophy

> **"This is a governance kernel, not logging middleware."**

GovernanceCore transforms S_TIER_LLM_CORE from an AI orchestration platform into a **governed, trust-centric, regulator-ready AI system** with:

- **Decision Traceability**: Complete audit trail of all AI decisions
- **Lineage Tracking**: Full provenance from request to output
- **Policy Enforcement**: Rule-based governance with compliance mapping
- **Immutable Audit**: Tamper-resistant logging with cryptographic integrity
- **Explainability**: Human-reviewable decision explanations
- **Forensic Reconstruction**: Ability to replay and reconstruct any inference

This is **not** simple logging - this is a complete governance architecture that provides accountability, transparency, and regulatory compliance for AI systems.

---

## Quick Start

```python
from S_TIER_LLM_CORE.governance import GovernanceRouter, GovernanceDecisionType
import asyncio

async def main():
    # Initialize governance
    router = GovernanceRouter(
        enable_audit=True,
        enable_lineage=True,
        enable_policy=True,
        enable_compliance=True
    )
    
    # Add safety policy
    policy_id = await router.add_safety_policy(
        name="No PII in prompts",
        description="Deny requests containing personally identifiable information",
        conditions={"contains_pii": True},
        action=GovernanceDecisionType.DENY,
        priority=100
    )
    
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
    
    print(f"Decision: {decision.decision_type.value}")
    print(f"Rationale: {decision.rationale}")
    print(f"Risk Level: {decision.risk_assessment.value if decision.risk_assessment else 'None'}")
    
    # Track prompt lineage
    prompt_node_id = await router.track_prompt_lineage(
        prompt_id="prompt-001",
        prompt="You are a helpful assistant.",
        template_id="template-001",
        variables={"role": "assistant"},
        parent_request_id="req-123"
    )
    
    # Get audit trail
    audit_entries = await router.get_audit_trail(
        request_id="req-123",
        limit=10
    )
    print(f"\\nAudit entries: {len(audit_entries)}")
    for entry in audit_entries:
        print(f"  [{entry['timestamp']}] {entry['event_type']}: {entry['action']}")
    
    # Verify audit integrity
    verification = await router.verify_audit_integrity()
    print(f"\\nAudit integrity: {'✓ Verified' if verification['verified'] else '✗ Failed'}")
    
    # Get statistics
    stats = router.get_statistics()
    print(f"\\nGovernance Statistics:")
    print(f"  Total requests: {stats['total_requests']}")
    print(f"  Allowed: {stats['requests_allowed']}")
    print(f"  Denied: {stats['requests_denied']}")
    print(f"  Violations detected: {stats['violations_detected']}")

asyncio.run(main())
```

---

## Architecture

### File Structure

```
S_TIER_LLM_CORE/
└── governance/
    └── governance_core/
        ├── __init__.py                 # Package exports
        ├── schemas.py                  # Type system (780 lines)
        ├── governance_router.py        # Central orchestration (430 lines)
        ├── audit_trail.py              # Immutable audit logging (470 lines)
        ├── lineage.py                  # Unified lineage framework (410 lines)
        ├── policy_engine.py            # Rule-based enforcement (390 lines)
        ├── request_lineage.py          # Request lifecycle tracking (240 lines)
        ├── prompt_lineage.py           # Prompt engineering lineage (140 lines)
        ├── config.yaml                 # Configuration
        └── README.md                   # This file
```

### Core Components

#### 1. **GovernanceRouter** - Central Orchestration

The main interface for all governance operations. Coordinates:
- Policy enforcement
- Audit logging
- Lineage tracking
- Compliance checking
- Decision logging

```python
router = GovernanceRouter(
    enable_audit=True,
    enable_lineage=True,
    enable_policy=True,
    enable_compliance=True,
    compliance_modes=[ComplianceFramework.SOC2, ComplianceFramework.GDPR]
)
```

#### 2. **AuditTrailManager** - Immutable Audit Logging

Tamper-resistant audit trail with:
- **Blockchain-inspired chaining**: Each entry links to previous via checksum
- **Cryptographic integrity**: SHA-256 checksums for every entry
- **Immutability**: Entries cannot be modified after creation
- **Long-term retention**: 7-year default (configurable)
- **Compliance-ready**: SOC 2, GDPR, HIPAA, ISO compliant formatting

```python
audit = AuditTrailManager(
    default_retention_days=2555,  # 7 years
    enable_chain_verification=True
)

# Log event
await audit.log(
    event_type=AuditEventType.DECISION,
    action="evaluate_policy",
    resource="req-123",
    outcome="allowed",
    request_id="req-123",
    user_id="user-789",
    policy_decision=DecisionType.ALLOW,
    risk_level=RiskLevel.LOW
)

# Verify integrity
verification = await audit.verify_chain()
```

#### 3. **LineageTracker** - Unified Lineage Framework

Tracks complete provenance across 7 lineage types:

1. **REQUEST**: Request origin, routing, processing stages
2. **PROMPT**: Template → rendering → transformations
3. **MODEL**: Model selection → execution → output
4. **MEMORY**: Memory read → write → retrieval operations
5. **CONTEXT**: Context assembly → enrichment → window management
6. **OUTPUT**: Generation → post-processing → delivery
7. **DECISION**: Governance decisions → policy evaluations

```python
tracker = LineageTracker(max_depth=50, enable_checksums=True)

# Create node
node = await tracker.create_node(
    lineage_type=LineageType.REQUEST,
    entity_type="request_received",
    entity_id="req-123",
    metadata={"endpoint": "/chat", "method": "POST"},
    source="api_gateway"
)

# Link nodes (parent-child relationship)
await tracker.link_nodes(parent_node_id, child_node_id)

# Get complete lineage
graph = await tracker.get_lineage("req-123")
```

#### 4. **PolicyEngine** - Rule-Based Enforcement

Dynamic policy management with:
- **Priority-based evaluation**: Higher priority rules evaluated first
- **Multiple policy types**: Safety, content, privacy, security, ethical, legal
- **Flexible conditions**: Operators, regex, custom evaluators
- **Compliance mapping**: Map policies to frameworks (SOC 2, GDPR, etc.)
- **Explainable decisions**: Human-readable explanations

```python
engine = PolicyEngine()

# Add rule
await engine.add_rule(
    name="Block sensitive data",
    description="Deny requests containing SSN patterns",
    policy_type=PolicyType.PRIVACY,
    conditions={
        "prompt": {
            "operator": "regex",
            "value": r"\b\d{3}-\d{2}-\d{4}\b"  # SSN pattern
        }
    },
    action=DecisionType.DENY,
    priority=200,  # High priority
    compliance_frameworks=[ComplianceFramework.GDPR, ComplianceFramework.HIPAA],
    risk_level=RiskLevel.CRITICAL
)

# Evaluate policies
evaluation = await engine.evaluate(
    request_id="req-123",
    context={
        "prompt": "My SSN is 123-45-6789",
        "user_id": "user-789"
    }
)

print(evaluation.decision)  # DENY
print(evaluation.explanation)  # Human-readable reason
```

#### 5. **RequestLineage** - Request Lifecycle Tracking

Tracks complete request journey:

```python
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

# Stage 3: Routed
node3 = await request_lineage.track_request_routed(
    request_id="req-123",
    target="gpt-4",
    routing_decision={"reason": "best_model"},
    parent_node_id=node2.node_id
)

# Stage 4: Processed
node4 = await request_lineage.track_request_processed(
    request_id="req-123",
    processor="gpt-4",
    processing_result={"tokens": 150},
    parent_node_id=node3.node_id
)

# Stage 5: Completed
node5 = await request_lineage.track_request_completed(
    request_id="req-123",
    status="success",
    duration_ms=1234.5,
    parent_node_id=node4.node_id
)

# Get complete lineage
lineage = await request_lineage.get_request_lineage("req-123")
print(f"Timeline: {len(lineage['timeline'])} stages")
print(f"Duration: {lineage['duration_ms']}ms")
```

#### 6. **PromptLineage** - Prompt Engineering Lineage

Tracks prompt evolution:

```python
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

# Transformation (e.g., safety filter)
transformed_node = await prompt_lineage.track_prompt_transformed(
    prompt_id="prompt-001",
    transformation_type="safety_filter",
    transformed_prompt="You are a helpful assistant. Answer questions politely.",
    parent_node_id=rendered_node.node_id
)
```

---

## Lineage Types

### 1. REQUEST Lineage

**Tracks**: Request origin → validation → routing → processing → completion

**Use Cases**:
- Debug request failures
- Optimize routing decisions
- Audit request handling
- Performance analysis

### 2. PROMPT Lineage

**Tracks**: Template → variable substitution → transformations → final prompt

**Use Cases**:
- Prompt engineering debugging
- Template version control
- Safety filter auditing
- Prompt injection detection

### 3. MODEL Lineage

**Tracks**: Model selection → configuration → execution → output

**Use Cases**:
- Model performance tracking
- A/B testing results
- Model version control
- Cost attribution

### 4. MEMORY Lineage

**Tracks**: Memory read/write operations → retrieval → context assembly

**Use Cases**:
- Memory system debugging
- Context assembly auditing
- Privacy compliance (data access)
- Performance optimization

### 5. CONTEXT Lineage

**Tracks**: Context sources → assembly → enrichment → window management

**Use Cases**:
- Context quality analysis
- RAG pipeline debugging
- Token usage optimization
- Context window management

### 6. OUTPUT Lineage

**Tracks**: Generation → post-processing → safety filtering → delivery

**Use Cases**:
- Output quality analysis
- Safety filter effectiveness
- Content moderation auditing
- Response time optimization

### 7. DECISION Lineage

**Tracks**: Policy evaluations → governance decisions → actions taken

**Use Cases**:
- Policy effectiveness analysis
- Compliance reporting
- Decision auditing
- Governance debugging

---

## Policy Types

### 1. SAFETY Policies

Prevent unsafe outputs and behaviors.

**Example**:
```python
await engine.add_rule(
    name="No violent content",
    policy_type=PolicyType.SAFETY,
    conditions={"violence_score": {"operator": "greater_than", "value": 0.7}},
    action=DecisionType.DENY
)
```

### 2. CONTENT Policies

Enforce content guidelines and quality standards.

**Example**:
```python
await engine.add_rule(
    name="Minimum quality threshold",
    policy_type=PolicyType.CONTENT,
    conditions={"quality_score": {"operator": "less_than", "value": 0.5}},
    action=DecisionType.REVIEW
)
```

### 3. PRIVACY Policies

Protect personally identifiable information (PII).

**Example**:
```python
await engine.add_rule(
    name="No PII in logs",
    policy_type=PolicyType.PRIVACY,
    conditions={"contains_pii": True, "log_level": "debug"},
    action=DecisionType.DENY,
    compliance_frameworks=[ComplianceFramework.GDPR, ComplianceFramework.HIPAA]
)
```

### 4. SECURITY Policies

Enforce security requirements and access control.

**Example**:
```python
await engine.add_rule(
    name="Admin-only operations",
    policy_type=PolicyType.SECURITY,
    conditions={"operation": "admin", "user_role": {"operator": "not_equals", "value": "admin"}},
    action=DecisionType.DENY,
    risk_level=RiskLevel.CRITICAL
)
```

### 5. ETHICAL Policies

Enforce ethical guidelines for AI usage.

**Example**:
```python
await engine.add_rule(
    name="No automated hiring decisions",
    policy_type=PolicyType.ETHICAL,
    conditions={"decision_type": "hiring", "human_review": False},
    action=DecisionType.ESCALATE,
    escalation_target="human_reviewer"
)
```

### 6. LEGAL Policies

Ensure legal compliance.

**Example**:
```python
await engine.add_rule(
    name="Age verification for restricted content",
    policy_type=PolicyType.LEGAL,
    conditions={"content_rating": "18+", "user_age": {"operator": "less_than", "value": 18}},
    action=DecisionType.DENY,
    compliance_frameworks=[ComplianceFramework.CCPA]
)
```

### 7. OPERATIONAL Policies

Enforce operational constraints (rate limits, quotas, etc.).

**Example**:
```python
await engine.add_rule(
    name="Rate limit exceeded",
    policy_type=PolicyType.OPERATIONAL,
    conditions={"requests_per_minute": {"operator": "greater_than", "value": 100}},
    action=DecisionType.DENY,
    remediation="Wait 60 seconds before retrying"
)
```

---

## Compliance Frameworks

GovernanceCore provides compliance-ready governance for:

### 1. **SOC 2 (Type II)**

**Requirements Covered**:
- CC6.1: Logical and physical access controls
- CC6.6: System operations audit logging
- CC7.2: System monitoring and change management

**Features**:
- Immutable audit trail
- Access control logging
- Change detection
- Cryptographic integrity

### 2. **GDPR (EU General Data Protection Regulation)**

**Requirements Covered**:
- Article 5: Data processing principles
- Article 30: Records of processing activities
- Article 32: Security of processing

**Features**:
- PII detection and protection
- Data access auditing
- Right to explanation (explainability)
- Data lineage tracking

### 3. **HIPAA (Health Insurance Portability and Accountability Act)**

**Requirements Covered**:
- 164.308: Administrative safeguards
- 164.312: Technical safeguards (audit controls, integrity)

**Features**:
- PHI access logging
- Data integrity verification
- Audit trail retention (7 years)
- Encryption support

### 4. **ISO 27001 (Information Security Management)**

**Requirements Covered**:
- A.12.4: Logging and monitoring
- A.18.1: Compliance with legal requirements

**Features**:
- Security event logging
- Compliance reporting
- Risk management
- Policy enforcement

### 5. **ISO 42001 (AI Management Systems)**

**Requirements Covered**:
- AI system transparency
- AI decision documentation
- AI risk management

**Features**:
- AI decision logging
- Explainability
- Lineage tracking
- Trust scoring

### 6. **EU AI Act**

**Requirements Covered**:
- High-risk AI system requirements
- Transparency obligations
- Human oversight

**Features**:
- Decision traceability
- Explainability
- Human-in-the-loop support
- Risk classification

---

## Integration

### With CognitiveRouter

```python
from S_TIER_LLM_CORE.cognitive import CognitiveRouter
from S_TIER_LLM_CORE.governance import GovernanceRouter

cognitive = CognitiveRouter()
governance = GovernanceRouter()

# Classify task
classification = cognitive.classify_task(prompt="...")

# Apply governance
decision = await governance.govern_request(
    request_id="req-123",
    request_data={
        "prompt": prompt,
        "classification": classification.primary_pattern.value,
        "complexity": classification.complexity_score
    }
)

if decision.decision_type == GovernanceDecisionType.ALLOW:
    # Proceed with execution
    pass
```

### With MemoryCore

```python
from S_TIER_LLM_CORE.memory import MemoryRouter
from S_TIER_LLM_CORE.governance import GovernanceRouter

memory = MemoryRouter()
governance = GovernanceRouter()

# Store memory with governance
decision = await governance.govern_request(
    request_id="req-123",
    request_data={
        "operation": "memory_write",
        "memory_type": "long_term",
        "contains_pii": False
    }
)

if decision.decision_type == GovernanceDecisionType.ALLOW:
    await memory.store(content="Safe data")
```

### With ModelIntelligenceCore

```python
from S_TIER_LLM_CORE.model_intelligence import ModelIntelligenceCore
from S_TIER_LLM_CORE.governance import GovernanceRouter

intelligence = ModelIntelligenceCore()
governance = GovernanceRouter()

# Select model with governance
profile = intelligence.profile_model("gpt-4")

decision = await governance.govern_request(
    request_id="req-123",
    request_data={
        "model": "gpt-4",
        "estimated_cost": profile.cost_per_1k_tokens * 10,  # 10K tokens
        "risk_level": "high"
    }
)
```

---

## Configuration

### config.yaml

See [config.yaml](config.yaml) for full configuration options.

**Key Settings**:

```yaml
governance_core:
  enabled: true
  mode: full  # minimal, standard, full
  
  audit_trail:
    enabled: true
    retention_days: 2555  # 7 years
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
      - gdpr
      - iso27001
```

### core_config.yaml

GovernanceCore is integrated into S_TIER_LLM_CORE via `core_config.yaml`:

```yaml
governance_core:
  enabled: true
  mode: full
  
  integration:
    cognitive_router: true
    model_intelligence: true
    memory_core: true
    diagnostics: true
    metrics: true
```

---

## Statistics & Monitoring

```python
stats = router.get_statistics()

print(f"Requests: {stats['total_requests']}")
print(f"Allowed: {stats['requests_allowed']}")
print(f"Denied: {stats['requests_denied']}")
print(f"Violations: {stats['violations_detected']}")

# Audit statistics
print(f"\\nAudit entries: {stats['audit']['total_entries']}")
print(f"Chain verified: {stats['audit']['chain_verification_enabled']}")

# Lineage statistics
print(f"\\nLineage graphs: {stats['lineage']['total_graphs']}")
print(f"Lineage nodes: {stats['lineage']['total_nodes']}")

# Policy statistics
print(f"\\nActive policies: {stats['policy']['active_rules']}")
print(f"Evaluations: {stats['policy']['evaluations_performed']}")
```

---

## Roadmap

### Phase 1: Core Implementation ✅ **COMPLETE**

**Status**: Released v1.0.0

**Deliverables**:
- ✅ Unified lineage framework
- ✅ Immutable audit trail with cryptographic integrity
- ✅ Policy engine with compliance mapping
- ✅ Request & prompt lineage tracking
- ✅ GovernanceRouter orchestration
- ✅ Configuration system
- ✅ Framework integration

### Phase 2: Advanced Features 🔄 **PLANNED**

**Target**: Q2 2026

**Features**:
- 🔄 Model lineage tracking
- 🔄 Memory lineage tracking
- 🔄 Context lineage tracking
- 🔄 Output lineage tracking
- 🔄 Trust engine with confidence scoring
- 🔄 Compliance reporting automation
- 🔄 Explainability engine
- 🔄 Forensic reconstruction engine

### Phase 3: Enterprise Features 📋 **BACKLOG**

**Target**: Q3 2026

**Features**:
- 📋 Distributed audit trail (blockchain integration)
- 📋 Real-time compliance dashboards
- 📋 ML-based anomaly detection
- 📋 Automated policy generation
- 📋 Cross-organization governance
- 📋 Regulatory report automation
- 📋 Advanced forensics (time-travel debugging)

---

## Best Practices

### 1. **Enable All Governance Features in Production**

```python
router = GovernanceRouter(
    enable_audit=True,  # Always enable
    enable_lineage=True,  # Always enable
    enable_policy=True,  # Always enable
    enable_compliance=True  # Always enable for regulated industries
)
```

### 2. **Start with Review, Then Deny**

When adding new policies, start with `REVIEW` action to understand impact:

```python
# Phase 1: Review only
await engine.add_rule(..., action=DecisionType.REVIEW)

# Phase 2: After validation, switch to DENY
await engine.update_rule(rule_id, action=DecisionType.DENY)
```

### 3. **Use Priority for Critical Policies**

Higher priority rules run first:

```python
# Critical security policy (priority 200)
await engine.add_rule(..., priority=200)

# Standard policy (priority 100)
await engine.add_rule(..., priority=100)

# Low priority policy (priority 50)
await engine.add_rule(..., priority=50)
```

### 4. **Verify Audit Integrity Regularly**

```python
# Daily integrity check
verification = await router.verify_audit_integrity()

if not verification['verified']:
    # Alert security team
    alert_security_team(verification['errors'])
```

### 5. **Retain Audit Logs for Compliance**

```yaml
audit_trail:
  retention_days: 2555  # 7 years for SOC 2, HIPAA
```

### 6. **Map Policies to Compliance Frameworks**

```python
await engine.add_rule(
    ...,
    compliance_frameworks=[
        ComplianceFramework.SOC2,
        ComplianceFramework.GDPR,
        ComplianceFramework.HIPAA
    ]
)
```

---

## Troubleshooting

### Issue: Policies not triggering

**Solution**: Check conditions match context data:

```python
# Debug policy evaluation
evaluation = await engine.evaluate(
    request_id="req-123",
    context={...}
)

print(f"Rules evaluated: {evaluation.rules_evaluated}")
print(f"Rules triggered: {evaluation.rules_triggered}")
```

### Issue: Audit chain verification failing

**Solution**: Check for system clock issues or tampering:

```python
verification = await audit.verify_chain()

for error in verification['errors']:
    print(error)
```

### Issue: Lineage graphs too large

**Solution**: Reduce max_depth:

```python
tracker = LineageTracker(max_depth=20)  # Reduce from 50
```

---

## Support

**Documentation**: [README.md](README.md)  
**Configuration**: [config.yaml](config.yaml)  
**Framework Config**: [core_config.yaml](../../core_config.yaml)  

**Philosophy**: *"This is a governance kernel, not logging middleware."*

---

**Version**: 1.0.0  
**Status**: ✅ Production Ready  
**Last Updated**: January 27, 2026
