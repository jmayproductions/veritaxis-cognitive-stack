# DecisionOS Module Boundaries & Responsibilities

**Version:** 1.0.0  
**Purpose:** Define clear responsibilities and contracts for each module

---

## Module Table

| Layer | Module | Responsibility | OSS/Enterprise | Dependencies |
|-------|--------|----------------|----------------|--------------|
| 0 | `core` | Engine, contracts, config, errors | OSS | None |
| 1 | `conflict_detection` | Detect 14 conflict types | OSS | core |
| 2 | `weighting` | Calculate 6-component weights | OSS | core, conflict_detection |
| 3 | `deadlock` | Detect 10 deadlock types with proofs | OSS | core, weighting |
| 4 | `escalation` | Manage 6 escalation classes | OSS | core, deadlock |
| 5 | `resolution` | Apply 7 resolution strategies | OSS | core, weighting |
| 5 | `audit` | Cryptographic audit trails | OSS | core |
| 6 | `learning` | Truth-preserving learning | Enterprise | core, resolution, audit |
| 7 | `adversarial` | Defend against 7 threat types | Enterprise | core, learning |
| 8 | `governance` | Human approval & versioning | Enterprise | core, learning |
| - | `utils` | Shared utilities | OSS | None |
| - | `types` | Type definitions | OSS | None |

---

## Core Module (`decisionos.core`)

### Files
- `errors.py` - Typed error hierarchy
- `contracts.py` - Input/output contracts
- `config.py` - Configuration system
- `engine.py` - Main orchestrator

### Public API
```python
from decisionos.core import (
    DecisionEngine,
    Config,
    ConfigBuilder,
    DecisionInput,
    DecisionOutput,
    DecisionContext,
    DecisionOSError,
    ConfigurationError,
    ValidationError,
)
```

### Responsibilities
- Orchestrate decision pipeline
- Validate inputs/outputs
- Manage configuration
- Handle errors
- Provide extension points

### Guarantees
- Deterministic execution
- No hidden state
- Explicit failure modes
- Versioned interfaces

---

## Conflict Detection Module (`decisionos.conflict_detection`)

### Conflict Types (14)
1. SIGNAL_CONFLICT
2. RULE_CONTRADICTION
3. AGENT_DISAGREEMENT
4. PRIORITY_COLLISION
5. TEMPORAL_CONFLICT
6. OVERRIDE_LOOP
7. NESTED_CONFLICT
8. AMBIGUOUS_STATE
9. MISSING_REQUIRED_SIGNAL
10. AGENT_FAILURE
11. RULE_COVERAGE_GAP
12. SIGNAL_STALENESS
13. MULTIPLE_OVERRIDES
14. DEADLOCK

### Input Contract
```python
def detect(input_data: DecisionInput) -> List[DetectedConflict]
```

### Output Contract
```python
@dataclass
class DetectedConflict:
    conflict_id: str
    conflict_type: ConflictType
    severity: float  # 0.0-1.0
    evidence: Dict[str, Any]
    entities: List[EntityReference]
```

### Guarantees
- Deterministic detection
- Complete type coverage
- Full evidence chain

---

## Weighting Module (`decisionos.weighting`)

### Components (6)
1. Authority (credentials, role)
2. Confidence (self-reported certainty)
3. Reliability (historical accuracy)
4. Context Fit (relevance)
5. Temporal Decay (recency)
6. Diversity (redundancy penalty)

### Input Contract
```python
def calculate(
    conflicts: List[DetectedConflict],
    entity_data: Dict[str, EntityInputData]
) -> List[WeightedConflict]
```

### Output Contract
```python
@dataclass
class WeightedEntity:
    entity_id: str
    final_weight: float  # 0.0-1.0
    breakdown: WeightBreakdown  # Component scores
```

### Guarantees
- Transparent scoring
- Bounded weights [0.0, 1.0]
- Bias detection
- Component breakdown

---

## Deadlock Module (`decisionos.deadlock`)

### Deadlock Types (10)
1. CYCLIC_DEPENDENCY
2. FIXED_POINT
3. CONSTRAINT_CONTRADICTION
4. PRIORITY_LOCK
5. RESOURCE_EXHAUSTION
6. TEMPORAL_DEADLOCK
7. MUTUAL_EXCLUSION
8. INFINITE_LOOP
9. AUTHORIZATION_DEADLOCK
10. POLICY_CONFLICT

### Input Contract
```python
def detect(
    conflicts: List[WeightedConflict],
    state_history: List[SystemState]
) -> List[DetectedDeadlock]
```

### Output Contract
```python
@dataclass
class DetectedDeadlock:
    deadlock_id: str
    deadlock_type: DeadlockType
    proof: DeadlockProof  # Formal proof
    escalation_class: EscalationClass
```

### Guarantees
- Formal proofs
- No false positives
- Deterministic detection

---

## Escalation Module (`decisionos.escalation`)

### Escalation Classes (6)
1. ROUTINE (automated)
2. ELEVATED (human review)
3. URGENT (time-sensitive)
4. EXECUTIVE (senior leadership)
5. BOARD_LEVEL (board of directors)
6. JUDICIAL (legal/regulatory)

### Input Contract
```python
def evaluate(
    conflict: WeightedConflict,
    policy: EscalationPolicy,
    system_state: Dict[str, Any]
) -> Optional[EscalationDecision]
```

### Output Contract
```python
@dataclass
class EscalationDecision:
    escalation_id: str
    escalation_class: EscalationClass
    authority_transfer: AuthorityTransfer
    reversibility: ReversibilityStatus
    reentry_conditions: List[ReentryCondition]
```

### Guarantees
- Explicit authority transfer
- Reversibility tracking
- Reentry conditions

---

## Resolution Module (`decisionos.resolution`)

### Strategies (7)
1. WEIGHTED_DOMINANCE
2. MAJORITY_CONSENSUS
3. AUTHORITY_OVERRIDE
4. POLICY_PRECEDENCE
5. RISK_MINIMIZATION
6. DEFERRAL
7. HYBRID

### Input Contract
```python
def resolve(
    conflict: WeightedConflict,
    context: ResolutionContext,
    policy: ResolutionPolicy
) -> ResolutionOutcome
```

### Output Contract
```python
@dataclass
class ResolutionOutcome:
    resolution_id: str
    chosen_strategy: ResolutionStrategy
    winning_entity_id: str
    decision: str
    confidence: float
    audit_trail: AuditTrail
```

### Guarantees
- Strategy justification
- Full audit trail
- Cryptographic verification

---

## Audit Module (`decisionos.audit`)

### Responsibilities
- Record all decision steps
- Generate cryptographic hashes
- Enable replay verification

### Functions
```python
def create_audit_entry(...)
def verify_audit_chain(audit_trail: AuditTrail) -> bool
def replay_decision(replay_input: ReplayInput) -> DecisionOutput
```

### Guarantees
- SHA-256 integrity
- Immutable chains
- Replay capability

---

## Learning Module (`decisionos.learning`) [Enterprise]

### Hook Types (6)
1. RECORD_OUTCOME
2. COMPARE_EXPECTATIONS
3. ADJUST_CONFIDENCE
4. UPDATE_RELIABILITY
5. ESCALATION_FEEDBACK
6. REVERSAL_SIGNAL

### Capabilities
- Outcome memory (append-only)
- Suggestion generation (not auto-applied)
- Bounded adjustments
- Approval-gated application

### Guarantees
- No hallucination
- No drift
- Full auditability

---

## Adversarial Module (`decisionos.adversarial`) [Enterprise]

### Threat Types (7)
1. FEEDBACK_POISONING
2. SYBIL_FEEDBACK
3. DELAY_ATTACK
4. SELECTIVE_REPORTING
5. COLLUSIVE_CONFIRMATION
6. REWARD_HACKING
7. DATA_STARVATION

### Defense Mechanisms
- Dynamic trust scoring
- Anomaly detection
- Correlation analysis
- Quarantine system
- Influence capping

### Guarantees
- Transparent trust scores
- Time-limited quarantine
- No data deletion

---

## Governance Module (`decisionos.governance`) [Enterprise]

### Approval Actions (5 ONLY)
1. APPROVE_SUGGESTION
2. REJECT_SUGGESTION
3. REQUEST_MORE_EVIDENCE
4. DEFER_DECISION
5. ROLLBACK_TO_VERSION

### Capabilities
- Human approval workflow
- Immutable versioning
- Explainability diffs
- Risk-based authorization

### Guarantees
- History never mutates
- Rollback creates new version
- Audit hash verification

---

## Anti-Patterns Blocked

### 1. Circular Imports
```python
# ❌ BLOCKED by dependency checker
from decisionos.resolution import X
from decisionos.weighting import Y  # Where Y imports resolution
```

### 2. Layer Violation
```python
# ❌ BLOCKED: Layer 2 cannot import Layer 5
from decisionos.resolution import ResolutionEngine  # In weighting module
```

### 3. Hidden State
```python
# ❌ BLOCKED: No global state
global last_decision
```

### 4. Mutation
```python
# ❌ BLOCKED: All dataclasses frozen
outcome.decision = "changed"  # Raises AttributeError
```

---

## Extension Points

### 1. Custom Resolution Strategy
Implement: `decisionos.core.contracts.ModuleInterface`

### 2. Custom Storage Backend
Implement: `decisionos.core.contracts.StorageBackend`

### 3. Custom Learning Hook
Implement: `decisionos.learning.LearningHook` (Enterprise)

### 4. Custom Extension
Use: `Config.extensions` dict

---

## Testing Requirements

| Module | Coverage | Special Tests |
|--------|----------|---------------|
| core | 95%+ | Determinism, replay |
| conflict_detection | 90%+ | All 14 types |
| weighting | 90%+ | Bias detection |
| deadlock | 90%+ | Formal proofs |
| escalation | 85%+ | Authority transfer |
| resolution | 90%+ | All 7 strategies |
| audit | 95%+ | Hash verification |
| learning | 85%+ | Outcome memory |
| adversarial | 85%+ | All 7 threats |
| governance | 90%+ | Version integrity |

---

**Status:** Production Ready ✅  
**Next:** Integrate existing conflict_resolution code into module structure
