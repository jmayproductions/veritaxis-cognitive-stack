# DecisionOS ML Sandbox Layer Specification

## Overview

The ML Sandbox is a **one-way observation layer** that allows ML analysis of decision artifacts without influencing production decisions. It implements a strict containment architecture where ML is treated as **explicitly untrusted**.

## Core Principles

### 1. Read-Only Access
ML can only read immutable snapshots of production data. It cannot access live execution paths or modify any production state.

### 2. Non-Authoritative Outputs
All ML outputs are labeled as hypotheses, not facts. They carry mandatory warnings about correlation vs causation.

### 3. No Auto-Apply
ML outputs cannot be automatically applied to the system. Human review is required for any action.

### 4. Containment Labels
Every ML output includes explicit containment labels:
- `is_actionable = False`
- `requires_human_validation = True`
- `auto_apply_blocked = True`

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      PRODUCTION SYSTEM                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐              │
│  │ Audit Trail │  │   Outcome   │  │  Conflict   │              │
│  │   Records   │  │   Memory    │  │   Graphs    │              │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘              │
│         │                │                │                      │
│         └────────────────┼────────────────┘                      │
│                          │                                       │
│                          ▼                                       │
│              ┌───────────────────────┐                          │
│              │  ReadOnlyAuditSource  │  ← Abstract interface    │
│              └───────────────────────┘                          │
└──────────────────────────┬──────────────────────────────────────┘
                           │
           ════════════════╪════════════════  SANDBOX BOUNDARY
                           │
┌──────────────────────────┼──────────────────────────────────────┐
│                          ▼                                       │
│              ┌───────────────────────┐                          │
│              │   SandboxBoundary     │                          │
│              │  create_snapshot() ✓  │                          │
│              │  submit_report()   ✓  │                          │
│              │  write_to_prod()   ✗  │  ← BLOCKED               │
│              │  trigger_action()  ✗  │  ← BLOCKED               │
│              │  modify_weights()  ✗  │  ← BLOCKED               │
│              └───────────┬───────────┘                          │
│                          │                                       │
│         ┌────────────────┼────────────────┐                      │
│         ▼                ▼                ▼                      │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐              │
│  │   Pattern   │  │   Anomaly   │  │   Drift     │              │
│  │  Detector   │  │  Detector   │  │  Detector   │              │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘              │
│         │                │                │                      │
│         └────────────────┼────────────────┘                      │
│                          ▼                                       │
│              ┌───────────────────────┐                          │
│              │    MLReportStore      │  ← Immutable storage     │
│              └───────────────────────┘                          │
│                          │                                       │
│                          ▼                                       │
│              ┌───────────────────────┐                          │
│              │  HypothesisRegistry   │  ← Human review queue    │
│              └───────────────────────┘                          │
│                                                                  │
│                     ML SANDBOX                                   │
└──────────────────────────────────────────────────────────────────┘
```

## Components

### 1. ml_observer_models.py

Core data models with built-in containment:

- **TrustLevel**: UNTRUSTED, REVIEWED, VALIDATED, REJECTED, QUARANTINED
- **AnalysisType**: Pattern detection, anomaly detection, drift analysis, etc.
- **DataScope**: Audit trails, outcomes, conflicts, etc.
- **ConfidenceBounds**: Point estimates with uncertainty intervals
- **BlindspotDeclaration**: Known limitations of analysis
- **MLReport**: Core report structure with mandatory warnings
- **PatternFinding, AnomalyFinding, DriftFinding**: Specific finding types
- **Hypothesis**: Speculative conclusions (always non-actionable)
- **CorrelationFinding**: With explicit causal disclaimers
- **RetrospectiveAnalysis**: Historical analysis (labeled as speculation)

### 2. sandbox_interface.py

The one-way membrane:

- **ReadOnlyAuditSource**: Abstract interface with only get_* methods
- **ImmutableSnapshot**: Frozen copy of production data
- **SandboxBoundary**: The containment barrier
  - `create_snapshot()` - Only way to access production data
  - `submit_report()` - Only way to write (to report store only)
  - `write_to_production()` - BLOCKED (raises PermissionError)
  - `trigger_action()` - BLOCKED
  - `modify_weights()` - BLOCKED
  - `influence_decision()` - BLOCKED

- **MLObserver**: Abstract base for ML analyzers
- **PatternDetector, AnomalyDetector, DriftDetector, HypothesisGenerator**: Implementations

### 3. ml_report_store.py

Immutable storage for ML outputs:

- **ReportIndexEntry**: Lightweight index for queries
- **ReviewRecord**: Human review documentation
- **MLReportStore**: Write-once, read-many storage
  - Reports cannot be modified
  - Reports cannot be deleted (only quarantined)
  - All access is logged

### 4. hypothesis_registry.py

Human review workflow:

- **HypothesisStatus**: PENDING → UNDER_INVESTIGATION → VALIDATED/REJECTED
- **HypothesisRecord**: Immutable hypothesis with containment labels
- **HypothesisReviewEvent**: Audit trail of reviews
- **HypothesisRegistry**: Query and status management

## Data Access Boundaries

### ML CAN Access (via snapshots)
- Audit trail records
- Outcome memory
- Conflict graphs
- Policy version history

### ML CANNOT Access
- Live execution paths
- Private human approvals
- Secret constraints
- Identity-mapped decision authority

## Allowed vs Forbidden Operations

### ALLOWED
| Operation | Description |
|-----------|-------------|
| Detect correlations | Find statistical relationships |
| Identify patterns | Surface recurring structures |
| Flag anomalies | Highlight unusual resolutions |
| Surface drift | Detect distribution changes |
| Propose hypotheses | Generate speculative insights |
| Retrospective analysis | Analyze historical data |

### FORBIDDEN
| Operation | Description |
|-----------|-------------|
| Recommend actions | Cannot suggest specific actions |
| Modify confidence | Cannot change system scores |
| Influence escalation | Cannot affect routing |
| Trigger learning | Cannot update learning hooks |
| Affect resolution | Cannot influence live decisions |

## Required Output Fields

Every ML analysis MUST include:

1. **ml_report_id**: Unique identifier
2. **data_scope**: What data was analyzed
3. **analysis_type**: Type of analysis performed
4. **confidence_bounds**: Point estimate + uncertainty interval
5. **known_blindspots**: Declared limitations
6. **correlation_not_causation_warning**: Mandatory warning
7. **prohibited_use_notice**: What the output cannot be used for
8. **audit_reference**: Link to source data

## Edge Cases

### 1. ML Discovers True but Dangerous Pattern
- Report is stored with standard containment
- Flagged for priority human review
- Can be quarantined if reviewer deems it dangerous

### 2. ML Outputs Contradict Policy
- Contradiction is noted in the report
- Human review required before any consideration
- Policy always takes precedence

### 3. ML Outputs Are Wrong but Persuasive
- Confidence bounds should reflect uncertainty
- Blindspots should be declared
- Human reviewer must evaluate critically

### 4. Data Leakage Attempts
- SandboxBoundary blocks all write operations
- Snapshots are immutable copies
- No path from sandbox to production

### 5. ML Model Drift Over Time
- Drift detector can monitor other detectors
- Reports include data recency
- Expired hypotheses are marked

### 6. Humans Over-Trusting ML
- All outputs labeled as non-authoritative
- Mandatory warnings on every output
- Review workflow enforces deliberation

## Usage Example

```python
from ml_sandbox import (
    create_sandbox_boundary,
    create_report_store,
    create_hypothesis_registry,
    MockAuditSource,
    PatternDetector,
    TrustLevel,
    HypothesisStatus,
)

# Setup
audit_source = MockAuditSource()
sandbox = create_sandbox_boundary(audit_source)
store = create_report_store()
registry = create_hypothesis_registry()

# Add some data to analyze
audit_source.add_record({"conflict_id": "c1", "outcome": "merged"})
audit_source.add_record({"conflict_id": "c2", "outcome": "merged"})

# Create detector and analyze
detector = PatternDetector(sandbox)
snapshot = sandbox.create_snapshot(limit=100)
report = detector.analyze(snapshot)

# Store report
report_id = store.store_report(report)

# Register hypotheses for human review
for hyp in report.findings.get("hypotheses", []):
    registry.register_hypothesis(
        hypothesis_id=hyp.hypothesis_id,
        source_report_id=report_id,
        hypothesis_text=hyp.statement,
        supporting_evidence=list(hyp.supporting_evidence),
        confidence_point=hyp.confidence.point_estimate,
        confidence_lower=hyp.confidence.lower_bound,
        confidence_upper=hyp.confidence.upper_bound,
        data_scope=report.metadata.data_scope.name,
        analysis_type=report.metadata.analysis_type.name,
    )

# Human reviews
pending = registry.list_pending()
for hyp in pending:
    # Human decides...
    registry.validate_hypothesis(
        hypothesis_id=hyp.hypothesis_id,
        validator_id="human-reviewer-1",
        notes="Pattern confirmed through manual analysis",
    )
```

## Schema Version

Current: `ML_SANDBOX_SCHEMA_VERSION = "1.0.0"`

## Files

| File | Purpose |
|------|---------|
| `ml_observer_models.py` | Data models with containment |
| `sandbox_interface.py` | One-way membrane |
| `ml_report_store.py` | Immutable report storage |
| `hypothesis_registry.py` | Human review workflow |
| `__init__.py` | Module exports |

## Containment Verification

The following invariants are enforced:

1. ✓ All ML outputs have `is_actionable = False`
2. ✓ All ML outputs have `requires_human_validation = True`
3. ✓ All ML outputs have `auto_apply_blocked = True`
4. ✓ All correlation findings have `is_causal = False`
5. ✓ SandboxBoundary blocks write operations
6. ✓ Reports are immutable after storage
7. ✓ Hypotheses require explicit status transitions
8. ✓ All access is audit-logged
