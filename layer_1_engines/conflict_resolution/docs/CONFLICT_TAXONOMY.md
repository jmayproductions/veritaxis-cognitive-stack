# Conflict Detection Engine — Taxonomy & Documentation

## Overview

This document defines the **canonical conflict taxonomy** and **detection specifications** for the ITT++ Deterministic Decision Engine. This is the single source of truth for conflict classification.

---

## 1. Conflict Taxonomy (Canonical)

| Conflict Type | Code | Description | Severity Base | Blocking | Resolution Class |
|---------------|------|-------------|---------------|----------|------------------|
| **SIGNAL_CONFLICT** | `SIGNAL_CONFLICT` | Two or more signals assert incompatible facts for the same signal name | 0.50 | No | TEMPORAL_ORDERING |
| **RULE_CONTRADICTION** | `RULE_CONTRADICTION` | Two rules fire successfully but produce mutually exclusive decisions for the same context | 0.60 | Yes | PRIORITY_BASED |
| **PRIORITY_COLLISION** | `PRIORITY_COLLISION` | Two rules with equal priority demand different outcomes | 0.50 | Yes | VOTING |
| **AGENT_DISAGREEMENT** | `AGENT_DISAGREEMENT` | Multiple agents produce incompatible decisions for the same context | 0.55 | No | VOTING |
| **OVERRIDE_LOOP** | `OVERRIDE_LOOP` | Overrides trigger cyclically (A→B→A) | 0.85 | Yes | CYCLE_BREAKING |
| **DEADLOCK** | `DEADLOCK` | No resolution path exists without violating a constraint | 0.95 | Yes | SYSTEM_HALT |
| **AMBIGUOUS_STATE** | `AMBIGUOUS_STATE` | Insufficient or probabilistic data prevents confident decision | 0.40 | No | DATA_ACQUISITION |
| **POST_OVERRIDE_CONFLICT** | `POST_OVERRIDE_CONFLICT` | Conflict emerges only after applying overrides | 0.65 | Yes | PRIORITY_BASED |
| **TEMPORAL_CONFLICT** | `TEMPORAL_CONFLICT` | State at time T conflicts with state at T+1 (invariant violation) | 0.60 | Yes | TEMPORAL_ORDERING |
| **NESTED_CONFLICT** | `NESTED_CONFLICT` | Resolving conflict A creates conflict B | 0.75 | Yes | ESCALATION |
| **AGENT_FAILURE** | `AGENT_FAILURE` | Agent failed to respond or produced invalid output | 0.70 | Yes | AGENT_RETRY |
| **DATA_ABSENCE** | `DATA_ABSENCE` | Required data missing, preventing decision | 0.50 | Yes | DATA_ACQUISITION |
| **MULTI_PARTY_CONFLICT** | `MULTI_PARTY_CONFLICT` | More than 2 entities in mutual conflict (n-way) | 0.70 | Yes | VOTING |
| **CONSTRAINT_VIOLATION** | `CONSTRAINT_VIOLATION` | A constraint is violated by the proposed decision | 0.80 | Yes | CONSTRAINT_RELAXATION |

---

## 2. Detection Algorithms

### 2.1 Signal Conflict Detection

```
ALGORITHM: SignalConflictDetector
INPUT: Set of SignalValue objects
OUTPUT: List of DetectedConflict

1. Group signals by signal_name
2. For each group with |group| ≥ 2:
   a. For each pair (s1, s2) in group:
      - If s1.value ≠ s2.value AND s1.signal_name == s2.signal_name:
        - Mark both as conflicting
   b. If any conflicting signals found:
      - Create DetectedConflict with all conflicting signals
3. Return all conflicts

COMPLEXITY: O(n²) where n = signals per group
DETERMINISM: Guaranteed (comparison-based)
```

### 2.2 Rule Contradiction Detection

```
ALGORITHM: RuleContradictionDetector
INPUT: Set of RuleDecision objects
OUTPUT: List of DetectedConflict

1. Group rules by context_hash
2. For each group with |group| ≥ 2:
   a. Extract unique decisions: D = {r.decision for r in group}
   b. If |D| > 1:
      - Create DetectedConflict with all rules in group
3. Return all conflicts

COMPLEXITY: O(n) where n = number of rules
DETERMINISM: Guaranteed (hash-based grouping)
```

### 2.3 Priority Collision Detection

```
ALGORITHM: PriorityCollisionDetector
INPUT: Set of RuleDecision objects
OUTPUT: List of DetectedConflict

1. Group rules by (context_hash, priority) tuple
2. For each group with |group| ≥ 2:
   a. Extract unique decisions: D = {r.decision for r in group}
   b. If |D| > 1:
      - Create DetectedConflict (same priority, different decisions)
3. Return all conflicts

COMPLEXITY: O(n) where n = number of rules
DETERMINISM: Guaranteed
```

### 2.4 Agent Disagreement Detection

```
ALGORITHM: AgentDisagreementDetector
INPUT: Set of AgentOutput objects
OUTPUT: List of DetectedConflict

1. Filter to successful agents: S = {a for a in agents if a.success}
2. If |S| < 2: return []
3. Extract unique decisions: D = {a.decision for a in S}
4. If |D| > 1:
   - Create DetectedConflict with all agents
5. Return conflicts

COMPLEXITY: O(n) where n = number of agents
DETERMINISM: Guaranteed
```

### 2.5 Override Loop Detection

```
ALGORITHM: OverrideLoopDetector
INPUT: Set of Override objects
OUTPUT: List of DetectedConflict

1. Build directed graph G where:
   - Nodes = entity IDs
   - Edge (A, B) exists if override A targets B
2. Run DFS cycle detection:
   a. visited = {}
   b. rec_stack = {}
   c. For each unvisited node:
      - DFS with path tracking
      - If neighbor in rec_stack: cycle found
3. For each cycle found:
   - Create DetectedConflict with override chain

COMPLEXITY: O(V + E) where V = entities, E = overrides
DETERMINISM: Guaranteed (graph traversal order is consistent)
```

### 2.6 Deadlock Detection

```
ALGORITHM: DeadlockDetector
INPUT: Rules, Constraints, State
OUTPUT: List of DetectedConflict

1. Extract possible decisions: D = {r.decision for r in rules}
2. For each decision d in D:
   a. test_state = state ∪ {decision: d}
   b. violations = []
   c. For each constraint c:
      - If not c.validate(test_state): violations.append(c)
   d. If violations empty: valid_decisions.add(d)
3. If valid_decisions empty AND D not empty:
   - Create DetectedConflict (DEADLOCK)
4. Return conflicts

COMPLEXITY: O(|D| × |C|) where D = decisions, C = constraints
DETERMINISM: Guaranteed
```

### 2.7 Ambiguous State Detection

```
ALGORITHM: AmbiguousStateDetector
INPUT: Signals, Agents, RequiredSignals
OUTPUT: List of DetectedConflict

1. Check missing signals:
   - present = {s.signal_name for s in signals}
   - missing = required_signals - present
   - If missing: Create DATA_ABSENCE conflict

2. Check low-confidence signals:
   - low_conf = {s for s in signals if s.confidence < 0.7}
   - If low_conf: Create AMBIGUOUS_STATE conflict

3. Check low-confidence agents:
   - low_conf = {a for a in agents if a.success and a.confidence < 0.7}
   - If low_conf: Create AMBIGUOUS_STATE conflict

4. Return all conflicts

COMPLEXITY: O(n) where n = signals + agents
DETERMINISM: Guaranteed
```

### 2.8 Temporal Conflict Detection

```
ALGORITHM: TemporalConflictDetector
INPUT: current_state, previous_state, invariants
OUTPUT: List of DetectedConflict

1. If previous_state is None: return []
2. For each invariant (name, check_fn) in invariants:
   a. If not check_fn(previous_state, current_state):
      - Add to violations list
3. If violations not empty:
   - Create TEMPORAL_CONFLICT with all violations
4. Return conflicts

COMPLEXITY: O(|I|) where I = number of invariants
DETERMINISM: Guaranteed (invariants must be pure functions)
```

---

## 3. Data Structures

### 3.1 DetectedConflict (Primary Output)

```python
@dataclass
class DetectedConflict:
    conflict_id: str              # UUID, globally unique
    conflict_type: ConflictType   # From canonical taxonomy
    involved_entities: Tuple[EntityReference, ...]  # All parties
    severity_score: float         # 0.0 - 1.0
    reproducibility_hash: str     # Deterministic hash
    blocking: bool                # Halts processing?
    recommended_resolution_class: ResolutionClass
    evidence: Tuple[ConflictEvidence, ...]
    context: ConflictContext
    detected_at: datetime
    parent_conflict_id: Optional[str]  # For nested conflicts
    child_conflict_ids: Tuple[str, ...]
```

### 3.2 Entity References

```python
@dataclass(frozen=True)
class EntityReference:
    entity_type: EntityType  # SIGNAL, RULE, AGENT, OVERRIDE, etc.
    entity_id: str
    version: Optional[str]
    timestamp: Optional[datetime]
    source: Optional[str]
```

### 3.3 Evidence

```python
@dataclass
class ConflictEvidence:
    description: str          # Human-readable
    data_points: Tuple[Any, ...]  # Machine-readable proof
    detection_rule: str       # Which detector found this
    timestamp: datetime
```

---

## 4. Example Inputs → Outputs

### Example 1: Signal Conflict

**Input:**
```python
signals = (
    SignalValue("user_verified", True, 0.95, source_a, t1),
    SignalValue("user_verified", False, 0.90, source_b, t2),
)
```

**Output:**
```json
{
  "conflict_id": "CONF-A1B2C3D4E5F6G7H8",
  "conflict_type": "SIGNAL_CONFLICT",
  "involved_entities": [
    {"entity_type": "SIGNAL", "entity_id": "user_verified:source_a"},
    {"entity_type": "SIGNAL", "entity_id": "user_verified:source_b"}
  ],
  "severity_score": 0.50,
  "blocking": false,
  "recommended_resolution_class": "TEMPORAL_ORDERING",
  "evidence": [{
    "description": "Signal 'user_verified' has conflicting values: [True, False]",
    "data_points": ["source_a=True", "source_b=False"]
  }]
}
```

### Example 2: Priority Collision

**Input:**
```python
rules = (
    RuleDecision("rule_1", "APPROVE", priority=10, ctx_hash="abc123", ...),
    RuleDecision("rule_2", "DENY", priority=10, ctx_hash="abc123", ...),
)
```

**Output:**
```json
{
  "conflict_type": "PRIORITY_COLLISION",
  "involved_entities": [
    {"entity_type": "RULE", "entity_id": "rule_1"},
    {"entity_type": "RULE", "entity_id": "rule_2"}
  ],
  "severity_score": 0.50,
  "blocking": true,
  "recommended_resolution_class": "VOTING"
}
```

### Example 3: Override Loop

**Input:**
```python
overrides = (
    Override("o1", source=entity_a, target=entity_b, ...),
    Override("o2", source=entity_b, target=entity_c, ...),
    Override("o3", source=entity_c, target=entity_a, ...),  # Creates cycle
)
```

**Output:**
```json
{
  "conflict_type": "OVERRIDE_LOOP",
  "severity_score": 0.85,
  "blocking": true,
  "evidence": [{
    "description": "Override cycle detected: entity_a -> entity_b -> entity_c -> entity_a"
  }],
  "recommended_resolution_class": "CYCLE_BREAKING"
}
```

### Example 4: Deadlock

**Input:**
```python
rules = (
    RuleDecision("r1", "APPROVE", ...),
    RuleDecision("r2", "DENY", ...),
)
constraints = {
    "no_approve": lambda s: s.get("decision") != "APPROVE",
    "no_deny": lambda s: s.get("decision") != "DENY",
}
```

**Output:**
```json
{
  "conflict_type": "DEADLOCK",
  "severity_score": 0.95,
  "blocking": true,
  "evidence": [{
    "description": "No decision satisfies all constraints. Violations: {'APPROVE': ['no_approve'], 'DENY': ['no_deny']}"
  }],
  "recommended_resolution_class": "SYSTEM_HALT"
}
```

---

## 5. Edge Cases Handled

| Edge Case | Detection | Handling |
|-----------|-----------|----------|
| **N-way conflict (>2 entities)** | All detectors check full sets | severity_score increased by multi-party modifier |
| **Post-override conflicts** | Run detection after override application | Separate POST_OVERRIDE_CONFLICT type |
| **Temporal conflicts (T vs T+1)** | TemporalConflictDetector with invariants | Requires previous_state input |
| **Nested conflicts** | NestedConflictDetector tracks resolution history | Links parent_conflict_id |
| **Partial agent failure** | AgentFailureDetector checks success flag | AGENT_FAILURE for each failed agent |
| **Missing data conflicts** | AmbiguousStateDetector checks required sets | DATA_ABSENCE type |
| **Cycle in overrides** | DFS-based cycle detection | OVERRIDE_LOOP with full cycle path |
| **Zero signals/rules** | All detectors handle empty input | No conflicts generated (valid state) |
| **All constraints fail** | DeadlockDetector | DEADLOCK with violation map |

---

## 6. Failure Modes

If this detection layer fails or produces incorrect output:

| Failure Mode | Consequence | Mitigation |
|--------------|-------------|------------|
| **False Negative** (conflict missed) | Contradictory decision may be executed | Comprehensive test coverage, runtime assertions |
| **False Positive** (phantom conflict) | Unnecessary escalation, system slowdown | Evidence requirement ensures proof exists |
| **Hash Collision** | Non-identical inputs produce same reproducibility_hash | SHA-256 makes this statistically impossible |
| **Detector Exception** | Detection aborted, no results | Explicit re-raise with context, no silent failures |
| **Entity ID Collision** | Misattribution of conflict parties | UUIDs for all entities, source tracking |
| **Temporal Race** | State changes during detection | Snapshot inputs, immutable data structures |

---

## 7. Invariants

The following invariants MUST hold:

1. **Determinism**: `detect(input) == detect(input)` always
2. **Completeness**: Every conflict type has a detector
3. **Evidence**: No conflict without at least one ConflictEvidence
4. **Reproducibility**: Same inputs → same reproducibility_hash
5. **Explicitness**: No silent failures (all exceptions propagate)
6. **Immutability**: DetectedConflict is read-only after creation
7. **Traceability**: Every conflict links to involved entities

---

## 8. API Usage

```python
from conflict_detector import ConflictDetectionEngine, DetectionInput
from conflict_models import SignalValue, RuleDecision, ...

# Create engine
engine = ConflictDetectionEngine(
    required_signals={"user_verified", "account_status"},
    required_agents={"fraud_agent", "compliance_agent"}
)

# Prepare input
detection_input = DetectionInput(
    signals=my_signals,
    rules=my_rules,
    agents=my_agents,
    overrides=my_overrides,
    constraints=my_constraints,
    state=current_state,
    previous_state=last_state,
    trace_id="REQ-12345"
)

# Detect
batch = engine.detect_all(detection_input)

# Analyze
if batch.has_blocking:
    for conflict in batch.blocking_conflicts:
        print(conflict.to_json())

# Get diagnostics
diag = engine.get_detection_diagnostics()
```

---

*This document is authoritative. Any conflict between code behavior and this specification is a bug in the code.*
