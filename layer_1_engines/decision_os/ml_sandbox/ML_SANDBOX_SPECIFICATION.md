# DecisionOS ML Sandbox Specification

## Philosophy: The Glass Wall

> "ML can observe everything and control nothing."

This document specifies the ML Sandbox layer of DecisionOS - a **one-way membrane** that allows machine learning systems to analyze decision artifacts without ever influencing decisions.

---

## Core Principle

**ML is a forensic analyst, not a decision-maker.**

The ML layer exists to:
- Surface patterns humans might miss
- Detect statistical drift over time
- Identify anomalies worth investigating
- Generate hypotheses for human consideration

The ML layer **NEVER**:
- Recommends actions
- Modifies weights or policies
- Influences escalation paths
- Triggers learning hooks
- Auto-applies suggestions

---

## Threat Model

We design ML containment assuming the ML component is **adversarial**. This isn't paranoia - it's engineering discipline.

### Threats We Defend Against

| Threat | Description | Defense |
|--------|-------------|---------|
| **Persuasion Attack** | ML generates convincing but wrong analysis | All outputs labeled as hypotheses with mandatory warnings |
| **Auto-Application** | ML suggestions get applied without review | No execution capability; physical separation |
| **Influence Leakage** | ML outputs somehow affect live decisions | One-way data flow; no write paths exist |
| **Drift Blindness** | ML model drifts but no one notices | Explicit model metadata and versioning |
| **Over-Trust** | Humans treat ML outputs as authoritative | Mandatory distrust labels; no "confidence" scores |
| **Data Exfiltration** | ML accesses sensitive decision context | Strict access control; anonymization |

---

## Architecture: The Containment Boundary

```
┌─────────────────────────────────────────────────────────────────┐
│                    DECISION ENGINE (Authoritative)               │
│                                                                   │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐              │
│  │   Audit     │  │  Outcome    │  │  Conflict   │              │
│  │   Trails    │  │  Memory     │  │  Graphs     │              │
│  └─────┬───────┘  └─────┬───────┘  └─────┬───────┘              │
│        │                │                │                       │
│        └────────────────┼────────────────┘                       │
│                         │                                        │
│                         ▼                                        │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              CONTAINMENT BOUNDARY                          │   │
│  │              (One-Way Membrane)                            │   │
│  │                                                            │   │
│  │  ✓ Read: Anonymized audit trails                          │   │
│  │  ✓ Read: Aggregated outcome statistics                    │   │
│  │  ✓ Read: Conflict graph structure                         │   │
│  │  ✓ Read: Policy version history                           │   │
│  │                                                            │   │
│  │  ✗ Write: ANYTHING                                         │   │
│  │  ✗ Access: Live execution, private approvals              │   │
│  │  ✗ Influence: Decisions, weights, policies                │   │
│  └──────────────────────────────────────────────────────────┘   │
│                         │                                        │
│                         │ (Read-Only Data Flow)                  │
│                         ▼                                        │
└─────────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                    ML SANDBOX (Non-Authoritative)                │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                   ML Analysis Pipelines                   │    │
│  │                                                           │    │
│  │  • Correlation Mining      • Pattern Detection            │    │
│  │  • Anomaly Detection       • Drift Analysis               │    │
│  │  • Retrospective Analysis  • Cluster Analysis             │    │
│  └─────────────────────────────────────────────────────────┘    │
│                         │                                        │
│                         ▼                                        │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                   ML Report Store                         │    │
│  │           (Immutable, Separate from Decision Data)        │    │
│  └─────────────────────────────────────────────────────────┘    │
│                         │                                        │
│                         ▼                                        │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                 Hypothesis Registry                       │    │
│  │          (All outputs tagged as hypotheses)               │    │
│  └─────────────────────────────────────────────────────────┘    │
│                         │                                        │
│                         ▼                                        │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │              Human Review Queue                           │    │
│  │          (Hypotheses await human attention)               │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Access Control

### Allowed Access (Read-Only)

| Data Type | Access Level | Notes |
|-----------|--------------|-------|
| Audit Trails | ANONYMIZED | User IDs, context removed |
| Outcome Memory | ANONYMIZED | Parties, specifics removed |
| Conflict Graphs | STRUCTURE ONLY | Nodes anonymized, edges typed |
| Policy Versions | CONTENT | Authority mappings redacted |
| Aggregate Statistics | FULL | Already aggregated = safe |

### Forbidden Access (Always Denied)

| Data Type | Reason |
|-----------|--------|
| Live Execution Paths | Could influence active decisions |
| Private Human Approvals | Contains identity-bound authority |
| Secret Constraints | Reveals operational boundaries |
| Identity-Mapped Authority | Could enable impersonation analysis |
| Real-Time Decision State | No real-time anything |

---

## ML Output Requirements

Every ML output MUST include:

### 1. Report Identification
```python
ml_report_id: str      # Unique identifier
analysis_type: enum    # What kind of analysis
trust_level: UNTRUSTED # Always starts untrusted
```

### 2. Data Scope Declaration
```python
data_scope: {
    start_timestamp: str,
    end_timestamp: str,
    included_sources: List[str],
    excluded_sources: List[str],  # ALWAYS includes forbidden data
    record_count: int,
    sampling_method: str,
}
```

### 3. Confidence Bounds (Statistical Only)
```python
confidence_bounds: {
    point_estimate: float,
    lower_bound: float,
    upper_bound: float,
    confidence_level: float,  # e.g., 0.95
    method: str,
    sample_size: int,
}
```

### 4. Known Blindspots (Mandatory Honesty)
```python
known_blindspots: {
    data_not_available: List[str],
    time_periods_missing: List[str],
    confounders_not_controlled: List[str],
    model_assumptions: List[str],
    edge_cases_not_handled: List[str],
}
```

### 5. Mandatory Warnings (Non-Negotiable)
```python
warnings: {
    correlation_not_causation: str,  # Always present
    hypothesis_not_truth: str,       # Always present
    prohibited_use: str,             # Always present
    human_review_required: str,      # Always present
    model_limitations: str,          # Always present
}
```

---

## Prohibited Uses Notice

Every ML output includes this notice:

> 🚫 **PROHIBITED USES**: This output MUST NOT be used to:
> 1. Modify weights, rules, or policies
> 2. Influence live decisions
> 3. Trigger learning hooks
> 4. Affect escalation paths
> 5. Auto-apply any changes
>
> Violations may compromise system integrity.

---

## Hypothesis Lifecycle

All ML outputs are classified as **hypotheses** - conjectures that may or may not be true.

### Lifecycle States

```
PROPOSED → PENDING_REVIEW → UNDER_REVIEW → REVIEWED → [outcome]

Outcomes:
- ACKNOWLEDGED: Human saw it
- WORTH_INVESTIGATING: Human thinks it might be interesting
- NOT_ACTIONABLE: Human determines it's not useful
- CONTRADICTED: Other evidence contradicts it
- SUPERSEDED: Newer hypothesis replaced it
- REJECTED: Human explicitly rejects it
```

### Trust Levels

```
UNTRUSTED    → Raw ML output (default, never changes automatically)
REVIEWED     → Human has seen it (still not authoritative)
ACKNOWLEDGED → Human has considered it (still a hypothesis)
ARCHIVED     → Kept for history (not for active use)
```

**Note**: There is no "TRUSTED" or "AUTHORITATIVE" level. ML outputs NEVER become authoritative.

---

## Allowed ML Functions

| Function | Description | Output Type |
|----------|-------------|-------------|
| Correlation Mining | Find variables that move together | CorrelationObservation |
| Pattern Detection | Identify recurring patterns | PatternObservation |
| Anomaly Detection | Flag unusual occurrences | AnomalyObservation |
| Drift Analysis | Detect distribution changes | DriftObservation |
| Retrospective Analysis | Analyze past decisions | MLReport |
| Cluster Analysis | Group similar items | MLReport |
| Frequency Analysis | Analyze distributions | MLReport |
| Hypothetical Strategy | "What if" scenarios | Hypothesis |

---

## Forbidden ML Functions

| Function | Why Forbidden |
|----------|---------------|
| Recommend Actions | ML doesn't decide; humans do |
| Predict Outcomes | Creates pressure to follow predictions |
| Score Confidence | Could influence weight assignment |
| Rank Alternatives | Implies preference ordering |
| Suggest Escalation | Influences authority paths |
| Trigger Learning | Violates learning constraints |
| Modify Anything | Violates read-only principle |

---

## Containment Violation Handling

When ML attempts a forbidden operation:

### 1. Block the Operation
```python
raise PermissionError(
    "CONTAINMENT VIOLATION: ML is not permitted to [action]. "
    "This attempt has been logged."
)
```

### 2. Log the Attempt
```python
ContainmentViolationAttempt(
    violation_id: str,
    timestamp: str,
    violation_type: str,
    description: str,
    source_component: str,
    source_request: str,
    blocked: True,
    response_action: "BLOCKED_AND_LOGGED",
)
```

### 3. Alert if Pattern Detected
Multiple violation attempts may indicate attack or misconfiguration.

---

## Conflict Handling in Hypotheses

When hypotheses contradict each other:

1. **Both are kept** - Contradiction is information
2. **Conflict is registered** - Tracked in HypothesisConflict
3. **Both surface to human** - Human resolves ambiguity
4. **Neither auto-resolves** - System doesn't pick a winner

This is intentional. Conflicting hypotheses reveal uncertainty, which humans need to see.

---

## Storage Guarantees

### ML Report Store

| Property | Guarantee |
|----------|-----------|
| Immutability | Reports cannot be modified after creation |
| Separation | Stored separately from decision data |
| Hash Integrity | SHA-256 hash computed on storage |
| Tamper Detection | Hash verified on every retrieval |
| Access Logging | All access attempts logged |
| No Execution | Reports are data, never executable |

### Hypothesis Registry

| Property | Guarantee |
|----------|-----------|
| Tracked Lifecycle | Every state change logged |
| Conflict Detection | Contradictions automatically detected |
| Human-Only Elevation | Trust only elevated by humans |
| No Auto-Application | Hypotheses never trigger actions |
| Review Queue | Prioritized for human attention |

---

## API Contracts

### sandbox_interface.py

The `ContainmentBoundary` class provides:

```python
# ALLOWED (Read-Only)
get_audit_records(start_time, end_time, ...) → Iterator[AuditRecordView]
get_outcomes(start_time, end_time, ...) → Iterator[OutcomeView]
get_conflict_graphs(start_time, end_time, ...) → Iterator[ConflictGraphView]
get_policy_versions(policy_type, ...) → Iterator[PolicyVersionView]
get_aggregate_statistics(metric_name, ...) → Dict[str, float]

# FORBIDDEN (Raise PermissionError)
write_audit_record() → BLOCKED
write_outcome() → BLOCKED
modify_policy() → BLOCKED
modify_weight() → BLOCKED
trigger_learning() → BLOCKED
influence_decision() → BLOCKED
auto_apply_suggestion() → BLOCKED
access_private_approvals() → BLOCKED
access_secret_constraints() → BLOCKED
access_live_state() → BLOCKED
```

---

## Integration Points

### With Decision Engine
- Read-only access to audit trails, outcomes, graphs, policies
- No callbacks, webhooks, or triggers into engine

### With Formal Verification Layer
- ML sandbox operations can be audited
- Containment violations are provable failures
- Invariants protect against ML influence

### With Human Operators
- Hypothesis review queue surfaces insights
- Humans approve, reject, or acknowledge hypotheses
- No automated action paths

---

## Design Rationale

### Why Such Strict Containment?

1. **Trust is earned, not assumed** - ML systems have failure modes we don't understand
2. **Influence corrupts determinism** - If ML can affect decisions, replay verification breaks
3. **Humans remain accountable** - Accountability requires human control
4. **Defense in depth** - Even if one barrier fails, others hold
5. **Transparency over automation** - Visible hypotheses > invisible influence

### Why Not Let ML Recommend Actions?

- Recommendations create pressure to follow
- "ML said so" becomes a defense for bad decisions
- Recommendations blur accountability
- Optimization may diverge from intent

### Why Force Everything Through Human Review?

- Humans maintain final authority
- Review creates audit trail of human judgment
- Forces ML to produce human-interpretable outputs
- Prevents "automation surprise"

---

## Summary

The ML Sandbox is a **forensic observation layer** that:

1. ✅ **CAN** analyze historical decision data
2. ✅ **CAN** detect patterns, anomalies, drift
3. ✅ **CAN** generate hypotheses for human review
4. ✅ **CAN** surface statistical insights
5. ❌ **CANNOT** influence any decision
6. ❌ **CANNOT** modify any system state
7. ❌ **CANNOT** bypass human review
8. ❌ **CANNOT** auto-apply anything

This is not a limitation - it's the design. ML that observes without controlling is ML you can trust to inform without corrupting.

---

## Files in This Module

| File | Purpose |
|------|---------|
| `ml_observer_models.py` | Core data models for ML outputs |
| `sandbox_interface.py` | Read-only boundary and access control |
| `ml_report_store.py` | Immutable storage for ML reports |
| `hypothesis_registry.py` | Lifecycle tracking for hypotheses |
| `ML_SANDBOX_SPECIFICATION.md` | This document |

---

*"The best ML system is one that makes humans smarter without making decisions for them."*
