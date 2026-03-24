# DecisionOS Architecture

**Version:** 1.0.0  
**Last Updated:** January 5, 2026  
**Status:** Production Ready

---

## Table of Contents

1. [Overview](#overview)
2. [Design Principles](#design-principles)
3. [System Architecture](#system-architecture)
4. [Module Boundaries](#module-boundaries)
5. [Data Flow](#data-flow)
6. [Failure Modes](#failure-modes)
7. [Extension Points](#extension-points)
8. [Performance Characteristics](#performance-characteristics)
9. [What DecisionOS Does NOT Do](#what-decisionos-does-not-do)

---

## Overview

DecisionOS is a production-grade deterministic decision engine designed for mission-critical applications where explainability, auditability, and adversarial resilience are non-negotiable requirements.

**Core Guarantee:** Given the same inputs, DecisionOS will ALWAYS produce the same outputs, including the same audit hash. This guarantee holds even after system restarts, across different machines, and years into the future.

### Use Cases

- **SaaS Platforms**: Multi-tenant decision systems with full audit trails
- **Government**: Regulatory compliance with explainability requirements
- **Finance**: Trading systems, fraud detection, risk assessment
- **Safety-Critical**: Medical devices, autonomous systems, infrastructure
- **AI Agent Orchestration**: Managing conflicts between multiple AI agents

### What Makes It Different

Most decision systems are either:
- **Deterministic but brittle** (rule engines)
- **Adaptive but non-deterministic** (ML systems)
- **Explainable but simplistic** (decision trees)

DecisionOS is **deterministic AND adaptive AND explainable**.

---

## Design Principles

### 1. Determinism Without Brittleness

**Problem:** Most deterministic systems cannot adapt to new information.  
**Solution:** Learning is deterministic but requires explicit approval. Same inputs + same approval history = same outputs.

**Implementation:**
```python
# Deterministic core
output = engine.decide(input_data, context)

# Learning produces suggestions (not applied automatically)
suggestions = learning_engine.learn_from(outcome)

# Human approval required to apply
decision = approval_engine.review(suggestion, reviewer)
```

### 2. No Hidden State

**Guarantee:** Everything needed for a decision is in `DecisionInput`. No global variables, no hidden configuration, no ambient context.

**Anti-Pattern (BLOCKED):**
```python
# ❌ FORBIDDEN
global last_decision
engine.configure_from_environment()
```

**Correct Pattern:**
```python
# ✅ CORRECT
input_data = DecisionInput(signals={...}, rules={...}, state={...})
output = engine.decide(input_data)  # Everything explicit
```

### 3. Fail Explicitly, Never Silently

**Guarantee:** If something goes wrong, you will know. No swallowed exceptions, no "best effort" fallbacks, no silent data loss.

**Error Hierarchy:**
- `DecisionOSError` - Base (never raised directly)
  - `ConfigurationError` - Setup problems (FATAL)
  - `ValidationError` - Bad inputs (FATAL or RECOVERABLE)
  - `DeadlockError` - System stuck (ESCALATE)
  - `AuditError` - Integrity failure (CRITICAL)
  - `DeterminismViolationError` - Core guarantee broken (CRITICAL)

### 4. Audit Everything

**Guarantee:** Every decision has a complete, cryptographically verifiable audit trail.

**Implementation:**
- SHA-256 hashing of canonical JSON
- Append-only storage
- No mutation of historical records
- Replay capability with hash verification

### 5. Capability-Based Licensing (No Dark Patterns)

**Guarantee:** OSS features work fully. Enterprise features are gated by explicit capability checks, not runtime flags.

**Implementation:**
```python
# OSS: Basic conflict detection
engine = DecisionEngine(minimal_config())

# Enterprise: Full adversarial defense
engine = DecisionEngine(enterprise_config())
# Raises ConfigurationError if license not valid
```

**No:**
- Feature flags that randomly stop working
- Nag screens
- Degraded performance for OSS
- Hidden telemetry

---

## System Architecture

### Layer Architecture

DecisionOS uses a strict 8-layer architecture where each layer depends ONLY on layers below it:

```
┌─────────────────────────────────────────────────────────────┐
│  Layer 8: Governance (Human Approval, Versioning)           │  ← Enterprise
├─────────────────────────────────────────────────────────────┤
│  Layer 7: Adversarial Defense (Trust Scoring, Quarantine)   │  ← Enterprise
├─────────────────────────────────────────────────────────────┤
│  Layer 6: Learning (Outcome Memory, Suggestions)            │  ← Enterprise
├─────────────────────────────────────────────────────────────┤
│  Layer 5: Resolution & Audit Trail                          │  ← OSS
├─────────────────────────────────────────────────────────────┤
│  Layer 4: Escalation Pathways                               │  ← OSS
├─────────────────────────────────────────────────────────────┤
│  Layer 3: Deadlock Detection                                │  ← OSS
├─────────────────────────────────────────────────────────────┤
│  Layer 2: Weight Calculation                                │  ← OSS
├─────────────────────────────────────────────────────────────┤
│  Layer 1: Conflict Detection                                │  ← OSS
├─────────────────────────────────────────────────────────────┤
│  Layer 0: Core (Contracts, Errors, Config, Engine)          │  ← OSS
└─────────────────────────────────────────────────────────────┘
```

### Directory Structure

```
decisionos/
├── core/                   # Core abstractions (Layer 0)
│   ├── __init__.py
│   ├── errors.py           # Typed error hierarchy
│   ├── contracts.py        # Input/output contracts
│   ├── config.py           # Configuration system
│   └── engine.py           # Main orchestrator
│
├── conflict_detection/     # Layer 1
│   ├── __init__.py
│   ├── models.py           # Conflict types
│   ├── detectors.py        # Detection algorithms
│   └── validators.py       # Input validation
│
├── weighting/              # Layer 2
│   ├── __init__.py
│   ├── models.py           # Weight structures
│   ├── calculators.py      # Component calculators
│   └── bias_detection.py   # Bias detection
│
├── deadlock/               # Layer 3
│   ├── __init__.py
│   ├── models.py           # Deadlock types
│   ├── detectors.py        # Detection algorithms
│   └── proofs.py           # Formal proofs
│
├── escalation/             # Layer 4
│   ├── __init__.py
│   ├── models.py           # Escalation structures
│   ├── triggers.py         # Trigger evaluation
│   └── authority.py        # Authority transfer
│
├── resolution/             # Layer 5
│   ├── __init__.py
│   ├── models.py           # Resolution structures
│   ├── strategies.py       # Resolution strategies
│   └── selector.py         # Strategy selection
│
├── audit/                  # Layer 5 (part of resolution)
│   ├── __init__.py
│   ├── trail.py            # Audit trail recording
│   └── verification.py     # Cryptographic verification
│
├── learning/               # Layer 6 (Enterprise)
│   ├── __init__.py
│   ├── models.py           # Learning structures
│   ├── hooks.py            # Learning hooks
│   ├── memory.py           # Outcome memory
│   └── suggestions.py      # Suggestion generation
│
├── adversarial/            # Layer 7 (Enterprise)
│   ├── __init__.py
│   ├── models.py           # Threat taxonomy
│   ├── analyzers.py        # Feedback analysis
│   ├── trust.py            # Trust scoring
│   └── mitigation.py       # Attack mitigation
│
├── governance/             # Layer 8 (Enterprise)
│   ├── __init__.py
│   ├── models.py           # Approval structures
│   ├── approval.py         # Approval workflow
│   ├── versioning.py       # Version management
│   └── diffs.py            # Explainability diffs
│
├── utils/                  # Shared utilities
│   ├── __init__.py
│   ├── hashing.py          # Cryptographic utilities
│   ├── serialization.py    # JSON/dict conversion
│   └── validation.py       # Common validators
│
└── types/                  # Shared type definitions
    ├── __init__.py
    └── common.py           # Common type aliases
```

### Dependency Rules

**ENFORCED:**
- Layer N can only import from Layer N-1 or below
- `core` can be imported by anyone
- `utils` and `types` can be imported by anyone
- NO circular imports between modules
- NO module can import from a higher layer

**Violation Detection:**
```bash
# Run on every commit
python -m decisionos.tools.check_dependencies
```

---

## Module Boundaries

### Core Module

**Responsibility:** Provide abstractions that all other modules depend on.

**Exports:**
- `DecisionEngine` - Main orchestrator
- `Config` - Configuration system
- `DecisionInput/Output` - Public contracts
- Error hierarchy
- Extension points

**Dependencies:** None (this is Layer 0)

**Guarantees:**
- No breaking changes within major version
- All interfaces are versioned
- Backward compatibility for 2 major versions

### Conflict Detection Module

**Responsibility:** Detect and classify conflicts in input data.

**Exports:**
- `ConflictDetector` - Main detector
- `ConflictType` enum (14 types)
- `DetectedConflict` structure

**Dependencies:** `core`

**Input Contract:**
```python
def detect(input_data: DecisionInput) -> List[DetectedConflict]:
    """
    Detect conflicts in input data.
    
    GUARANTEE: Deterministic - same inputs produce same conflicts.
    GUARANTEE: Complete - all conflict types are checked.
    """
```

**Failure Modes:**
- `ValidationError` - Invalid input format
- Never fails silently - either returns conflicts or raises exception

### Weighting Module

**Responsibility:** Calculate transparent, defensible weights for entities.

**Exports:**
- `WeightCalculator` - Main calculator
- `WeightComponent` enum (6 components)
- `WeightedEntity` structure

**Dependencies:** `core`, `conflict_detection`

**Input Contract:**
```python
def calculate(
    conflicts: List[DetectedConflict],
    entity_data: Dict[str, EntityInputData]
) -> List[WeightedConflict]:
    """
    Calculate weights for all entities in conflicts.
    
    GUARANTEE: Transparent - weight breakdown included.
    GUARANTEE: Bounded - all weights in [0.0, 1.0].
    """
```

**Failure Modes:**
- `WeightValidationError` - Entity data invalid
- `BiasDetectedError` - Unacceptable bias detected (if enabled)

### Resolution Module

**Responsibility:** Apply resolution strategies and create audit trails.

**Exports:**
- `ResolutionEngine` - Main engine
- `ResolutionStrategy` enum (7 strategies)
- `ResolutionOutcome` structure

**Dependencies:** `core`, `weighting`, `audit`

**Input Contract:**
```python
def resolve(
    conflict: WeightedConflict,
    context: ResolutionContext,
    policy: ResolutionPolicy
) -> ResolutionOutcome:
    """
    Resolve conflict using configured strategies.
    
    GUARANTEE: Auditable - full audit trail included.
    GUARANTEE: Justified - explicit reasoning for choice.
    """
```

**Failure Modes:**
- `ResolutionError` - No strategy can resolve
- `AuditError` - Audit trail creation failed

---

## Data Flow

### Decision Pipeline

```
[DecisionInput]
      ↓
[Validate Input] → ValidationError (if invalid)
      ↓
[Detect Conflicts] → ConflictBatch
      ↓
[Calculate Weights] → WeightedConflicts
      ↓
[Check Deadlocks] → DeadlockError (if stuck)
      ↓
[Evaluate Escalation] → EscalationDecision (if needed)
      ↓
[Resolve Conflict] → ResolutionOutcome
      ↓
[Record Audit Trail] → AuditTrail
      ↓
[Generate Suggestions] → LearningSuggestions (if enabled)
      ↓
[Analyze Adversarial] → ThrustAnalysis (if enabled)
      ↓
[Check Approval Required] → ApprovalRequest (if needed)
      ↓
[DecisionOutput]
```

### Replay Flow

```
[ReplayInput (original input + audit hash)]
      ↓
[Execute Normal Pipeline]
      ↓
[Compare Audit Hashes]
      ↓
[Hash Match?]
   ↓        ↓
  YES      NO
   ↓        ↓
[Success] [DeterminismViolationError]
```

---

## Failure Modes

### Recoverable Failures

These allow the system to continue (possibly with degraded functionality):

1. **Learning Failures** (`LearningError`)
   - Suggestion generation failed
   - System continues without learning
   - Logged but not propagated

2. **Adversarial Detection Failures** (`AdversarialError`)
   - Trust scoring failed
   - System continues with default trust
   - Logged for investigation

3. **Validation Warnings** (`ValidationError` with `recoverable=True`)
   - Missing optional data
   - System continues with defaults
   - Logged for audit

### Fatal Failures

These stop the decision process:

1. **Configuration Errors** (`ConfigurationError`)
   - Invalid config detected
   - Must fix config and restart
   - Cannot proceed

2. **Deadlock** (`DeadlockError`)
   - System cannot make progress
   - Escalation required
   - Human intervention needed

3. **Audit Failures** (`AuditError`)
   - Audit trail integrity compromised
   - Cannot proceed (legal requirement)
   - Immediate investigation required

4. **Determinism Violations** (`DeterminismViolationError`)
   - Replay produced different result
   - CRITICAL - core guarantee broken
   - System should be shut down

### Error Propagation

```python
try:
    output = engine.decide(input_data)
except DeterminismViolationError:
    # CRITICAL - shut down system
    logger.critical("Determinism violation detected")
    engine.shutdown()
    raise
except DeadlockError as e:
    # Escalate to human
    escalation_system.escalate(e)
except ConfigurationError:
    # Fix config and retry
    raise
except DecisionOSError as e:
    if e.recoverable:
        # Log and continue with fallback
        logger.warning(f"Recoverable error: {e}")
    else:
        # Fatal - propagate
        raise
```

---

## Extension Points

### Custom Resolution Strategies

```python
from decisionos.core.contracts import ModuleInterface
from decisionos.resolution import ResolutionStrategy

class CustomStrategy(ModuleInterface):
    @property
    def name(self) -> str:
        return "custom_risk_weighted"
    
    def execute(self, input_data, context):
        # Custom logic
        return resolution_outcome
```

### Custom Storage Backend

```python
from decisionos.core.contracts import StorageBackend

class PostgresBackend(StorageBackend):
    def store_decision(self, output):
        # Store in PostgreSQL
        return decision_id
    
    def verify_audit_chain(self, decision_id):
        # Verify integrity
        return True
```

### Custom Learning Hooks

```python
from decisionos.learning import LearningHook

class CustomHook(LearningHook):
    def process_outcome(self, outcome):
        # Custom learning logic
        return suggestions
```

---

## Performance Characteristics

### Time Complexity

| Layer | Best Case | Average Case | Worst Case |
|-------|-----------|--------------|------------|
| Conflict Detection | O(n) | O(n²) | O(n²) |
| Weight Calculation | O(n) | O(n) | O(n) |
| Deadlock Detection | O(1) | O(n²) | O(n³) |
| Resolution | O(k) | O(k) | O(k) |
| Learning | O(m) | O(m) | O(m) |

Where:
- n = number of entities/conflicts
- k = number of strategies
- m = number of outcomes in memory

### Space Complexity

| Component | Space Usage |
|-----------|-------------|
| Audit Trail | O(d) per decision |
| Outcome Memory | O(m) outcomes |
| Version Graph | O(v) versions |
| Trust Scores | O(s) sources |

### Throughput

**Single-threaded (baseline):**
- Simple decisions: ~1000/sec
- Complex decisions (with learning): ~100/sec
- With adversarial defense: ~50/sec

**Multi-threaded (with proper isolation):**
- Scales linearly up to 8 cores
- Conflict detection is parallelizable
- Resolution is sequential per conflict

---

## What DecisionOS Does NOT Do

### 1. AI/ML Training

**DecisionOS does NOT train ML models.**

It can:
- Accept ML model outputs as inputs
- Learn from outcomes to adjust weights
- Detect adversarial manipulation of model outputs

It cannot:
- Train neural networks
- Perform backpropagation
- Replace your ML infrastructure

### 2. Data Storage

**DecisionOS does NOT provide persistent storage.**

It can:
- Generate audit trails
- Integrate with your storage backend
- Verify audit integrity

It cannot:
- Store decisions permanently (you must provide storage)
- Act as a database
- Replace your data infrastructure

### 3. UI/Visualization

**DecisionOS does NOT provide dashboards or UIs.**

It can:
- Export data in JSON format
- Provide explainability diffs
- Generate human-readable reports

It cannot:
- Render web interfaces
- Create visualizations
- Replace your UI framework

### 4. Distributed Consensus

**DecisionOS OSS does NOT do distributed consensus.**

OSS version:
- Single-node deterministic decisions
- Can be deployed in multiple locations independently

Enterprise version:
- Distributed consensus protocol (via Capability.DISTRIBUTED_CONSENSUS)
- Multi-region deployments
- Byzantine fault tolerance

### 5. Real-Time Guarantees

**DecisionOS does NOT guarantee real-time response.**

It can:
- Respect timeout configurations
- Provide performance metrics
- Be deployed in real-time systems

It cannot:
- Guarantee microsecond latency
- Provide hard real-time guarantees
- Replace RTOS scheduling

---

## Anti-Patterns Explicitly Prevented

### 1. Global State

```python
# ❌ BLOCKED by architecture
global current_user
def decide():
    user = current_user  # Not allowed
```

### 2. Hidden Randomness

```python
# ❌ BLOCKED by configuration
import random
random.choice([...])  # Not allowed without injected seed
```

### 3. Silent Fallbacks

```python
# ❌ BLOCKED by error handling
try:
    result = risky_operation()
except:
    pass  # Not allowed - must handle explicitly
```

### 4. Circular Dependencies

```python
# ❌ BLOCKED by import checker
from decisionos.resolution import X
from decisionos.weighting import Y  # Where Y imports resolution
```

### 5. Mutation of History

```python
# ❌ BLOCKED by frozen dataclasses
outcome.decision = "changed"  # Raises error - frozen
```

---

## Conclusion

DecisionOS is architected for **high-stakes production environments** where failure is not acceptable. Every design decision prioritizes correctness, auditability, and maintainability over convenience.

**If you're building a system where:**
- Regulators will audit your decisions
- Lawyers will scrutinize your reasoning
- Adversaries will try to manipulate your system
- Lives or livelihoods depend on correctness

**Then DecisionOS is designed for you.**

---

**Next:** Read [SECURITY.md](SECURITY.md) for threat model and defenses.
