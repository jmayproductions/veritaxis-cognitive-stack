# Deadlock Detection & Stalemate Analysis - Formal Specification

**Version:** 1.0  
**Engine:** ITT++ Deterministic Decision Engine  
**Purpose:** Prove when conflicts are fundamentally unresolvable

---

## Executive Summary

This document specifies the **Deadlock Detection & Stalemate Analysis Engine** — a production-grade system for detecting and classifying situations where conflict resolution has become impossible without external intervention.

**Core Principle:** *No timeouts as logic substitutes.* Every deadlock detection produces explicit mathematical proof.

---

## Design Philosophy

### 1. Deadlock vs. Heuristic Timeout

**CRITICAL DISTINCTION:**
- **Timeout (WRONG):** "We waited N seconds, so declare failure"
- **Deadlock (CORRECT):** "State graph analysis proves no forward progress is possible"

This system uses **graph-theoretic proofs**, not wall-clock time.

### 2. State-Based Analysis

All deadlock detection is based on:
- **State Hashing:** Deterministic SHA-256 hashing of conflict state
- **State Graphs:** Directed graphs of state transitions
- **Cycle Detection:** Tarjan's algorithm for finding loops
- **Fixed-Point Detection:** Detecting when state no longer changes

### 3. Explicit Proof Artifacts

Every detected deadlock includes:
- **Proof Type:** Mathematical category of proof
- **Proof Steps:** Human-readable logical derivation
- **State Trace:** Actual state transitions that prove deadlock
- **Involved Entities:** Which entities are blocked
- **Blocking Constraints:** Which constraints prevent resolution

---

## Deadlock Taxonomy (10 Types)

### 1. HARD_DEADLOCK
**Definition:** No resolution path exists without violating a hard constraint.

**Detection:**
- Constraint set analysis reveals impossibility
- All resolution strategies violate at least one hard constraint
- No soft-constraint-only path exists

**Proof Type:** `constraint_impossible`

**Escalation:** `CONSTRAINT_RELAXATION`

**Example:**
```
Constraint A: Entity X must win
Constraint B: Entity Y must win
(Both hard constraints, mutually exclusive)
```

---

### 2. SOFT_DEADLOCK
**Definition:** Resolution possible only by violating soft preferences/heuristics.

**Detection:**
- Hard constraints can be satisfied
- All satisfying paths violate soft constraints
- Resolution requires policy trade-offs

**Proof Type:** `soft_constraint_conflict`

**Escalation:** `PRIORITY_OVERRIDE`

**Example:**
```
Hard: Choose one entity
Soft: Prefer local entities
Soft: Prefer newer entities
(All candidates violate at least one soft constraint)
```

---

### 3. PRIORITY_LOCK
**Definition:** Equal-priority entities block each other permanently.

**Detection:**
- Multiple entities have identical composite weights
- Weight spread < 0.001 (float tolerance)
- No tie-breaking mechanism available
- Highest entity changes but state doesn't resolve

**Proof Type:** `priority_tie`

**Escalation:** `HUMAN_JUDGMENT`

**Example:**
```
Entity A: weight = 0.8500
Entity B: weight = 0.8500
Entity C: weight = 0.8500
(Perfect tie, no tie-breaker)
```

---

### 4. ESCALATION_LOOP
**Definition:** Conflict escalates but re-enters the same state.

**Detection:**
- State graph contains cycle
- Cycle involves escalation transitions
- Resolution strategies repeat in loop

**Proof Type:** `cycle_detected`

**Escalation:** `SYSTEM_HALT`

**Example:**
```
State A → Escalate → State B → Escalate → State C → Escalate → State A
```

---

### 5. OVERRIDE_CYCLE
**Definition:** Overrides create a closed loop (A→B→C→A).

**Detection:**
- State graph contains cycle
- Cycle involves override applications
- Override relationships form directed cycle

**Proof Type:** `cycle_detected`

**Escalation:** `CYCLE_BREAKER`

**Example:**
```
Override 1: A overrides B
Override 2: B overrides C
Override 3: C overrides A
(Circular precedence)
```

---

### 6. TEMPORAL_STALEMATE
**Definition:** Waiting for time-based decay that never meaningfully changes weights.

**Detection:**
- State hash repeats despite temporal decay actions
- Weight spread remains below resolution threshold
- Temporal decay factor insufficient to break tie

**Proof Type:** `fixed_point`

**Escalation:** `TIMEOUT_FORCED_DECISION`

**Example:**
```
Entity A: age=10s, weight=0.850, decay_rate=0.001/s
Entity B: age=15s, weight=0.849, decay_rate=0.001/s
(Decay too slow to resolve in reasonable time)
```

---

### 7. FALSE_PROGRESS
**Definition:** System appears to advance but state hash is unchanged.

**Detection:**
- Resolution attempts increment
- State hash remains constant
- Transition actions occur but produce no effect

**Proof Type:** `fixed_point`

**Escalation:** `SYSTEM_HALT`

**Example:**
```
Attempt 1: State hash = abc123...
Attempt 2: State hash = abc123... (unchanged)
Attempt 3: State hash = abc123... (unchanged)
(System thinks it's working but state is frozen)
```

---

### 8. CROSS_CONFLICT_DEADLOCK
**Definition:** Multiple conflicts create circular dependency.

**Detection:**
- Conflict A blocks on resolution of Conflict B
- Conflict B blocks on resolution of Conflict C
- Conflict C blocks on resolution of Conflict A

**Proof Type:** `cross_conflict_cycle`

**Escalation:** `POLICY_CHANGE_REQUIRED`

**Example:**
```
Conflict 1: Entity X vs Y (blocked by Conflict 2)
Conflict 2: Entity Y vs Z (blocked by Conflict 3)
Conflict 3: Entity Z vs X (blocked by Conflict 1)
```

---

### 9. CONSTRAINT_CONTRADICTION
**Definition:** Constraint set is internally inconsistent.

**Detection:**
- Two or more constraints directly contradict
- No assignment of entity weights satisfies all constraints
- SAT solver (or heuristic) proves unsatisfiability

**Proof Type:** `constraint_impossible`

**Escalation:** `CONSTRAINT_RELAXATION`

**Example:**
```
Constraint A: Entity X weight > 0.9
Constraint B: Entity X weight < 0.5
(Mathematically impossible)
```

---

### 10. EXHAUSTION_DEADLOCK
**Definition:** All resolution attempts have been exhausted.

**Detection:**
- Resolution attempt count > threshold (e.g., 10)
- Multiple distinct strategies attempted (≥ 3)
- State remains unresolved
- No remaining strategies in strategy bank

**Proof Type:** `exhaustion`

**Escalation:** `EXTERNAL_INPUT_REQUIRED`

**Example:**
```
Strategies tried: [weighted_choice, priority_cascade, temporal_decay, random_tie_break, ...]
Attempts: 12
Status: Still unresolved
```

---

## Detection Algorithms

### Cycle Detection (Tarjan's Algorithm)

**Purpose:** Detect loops in state transition graph

**Algorithm:**
```
function find_cycles(graph):
    visited = set()
    rec_stack = set()
    path = []
    cycles = []
    
    function dfs(node):
        visited.add(node)
        rec_stack.add(node)
        path.append(node)
        
        for neighbor in graph.edges[node]:
            if neighbor not in visited:
                dfs(neighbor)
            elif neighbor in rec_stack:
                # Found cycle
                cycle_start = path.index(neighbor)
                cycle = path[cycle_start:] + [neighbor]
                cycles.append(cycle)
        
        path.pop()
        rec_stack.remove(node)
    
    for node in graph.nodes:
        if node not in visited:
            dfs(node)
    
    return cycles
```

**Complexity:** O(V + E) where V = states, E = transitions

**Proof Output:**
- Cycle path (list of state hashes)
- Transition types in cycle
- Entities involved

---

### Fixed-Point Detection

**Purpose:** Detect when state no longer changes

**Algorithm:**
```
function detect_fixed_point(current_state, state_history, min_repetitions=3):
    current_hash = hash(current_state)
    recent_hashes = [hash(s) for s in state_history[-10:]]
    
    repetition_count = recent_hashes.count(current_hash)
    
    if repetition_count >= min_repetitions:
        return FIXED_POINT_DEADLOCK
    
    return None
```

**Complexity:** O(H) where H = history length (bounded at 10)

**Proof Output:**
- State hash that repeats
- Number of repetitions
- Actions taken that produced no change

---

### Constraint Contradiction Detection

**Purpose:** Find mutually exclusive constraints

**Algorithm:**
```
function find_contradictions(constraints):
    contradictions = []
    
    # Group by base constraint name
    groups = group_by_base_name(constraints)
    
    for base_name, group in groups:
        if len(group) > 1:
            types = [c.type for c in group]
            if "hard" in types and violates(group):
                contradictions.append((group[0], group[1]))
    
    return contradictions
```

**Note:** Full constraint solving requires SAT solver. This is a heuristic check for obvious contradictions.

**Proof Output:**
- Contradictory constraint pairs
- Type conflicts (hard vs soft)
- Description of impossibility

---

### Priority Lock Detection

**Purpose:** Detect equal-weight deadlocks

**Algorithm:**
```
function detect_priority_lock(current_state, state_history):
    weights = current_state.entity_weights
    max_weight = max(weights.values())
    
    # Find entities at max weight
    tied_entities = [e for e, w in weights if abs(w - max_weight) < 0.001]
    
    if len(tied_entities) >= 2:
        # Check if stuck
        recent_highest = [s.highest_weight_entity for s in state_history[-3:]]
        if len(set(recent_highest)) > 1:
            return PRIORITY_LOCK_DEADLOCK
    
    return None
```

**Complexity:** O(E) where E = entities

**Proof Output:**
- Tied entities
- Tied weight value
- Lack of tie-breaking mechanism

---

### Exhaustion Detection

**Purpose:** Detect when all strategies exhausted

**Algorithm:**
```
function detect_exhaustion(current_state, state_history, threshold=10):
    if current_state.resolution_attempts >= threshold:
        strategies_tried = set(s.last_strategy for s in state_history)
        
        if len(strategies_tried) >= 3:
            return EXHAUSTION_DEADLOCK
    
    return None
```

**Complexity:** O(H) where H = history length

**Proof Output:**
- Number of attempts
- List of strategies tried
- Failure evidence for each strategy

---

## State Representation

### ConflictState (Immutable)

**Fields:**
- `conflict_id`: Conflict identifier
- `state_timestamp`: When state captured
- `entity_weights`: Frozen set of (entity_id, weight) tuples
- `active_constraints`: Frozen set of constraint IDs
- `active_overrides`: Frozen set of override IDs
- `resolution_attempts_count`: Number of attempts
- `last_resolution_strategy`: Last strategy name
- `highest_weight_entity`: Entity with max weight
- `weight_spread`: max_weight - min_weight
- `average_confidence`: Mean confidence score
- `state_hash`: SHA-256 deterministic hash

**Hash Computation:**
```python
def compute_hash(state):
    hasher = sha256()
    data = [
        state.conflict_id,
        sorted(state.entity_weights),
        sorted(state.active_constraints),
        sorted(state.active_overrides),
        state.resolution_attempts_count,
        state.last_resolution_strategy,
        state.highest_weight_entity,
        f"{state.weight_spread:.6f}",
        f"{state.average_confidence:.6f}",
    ]
    for item in data:
        hasher.update(str(item).encode('utf-8'))
    return hasher.hexdigest()
```

**Immutability:** All fields frozen, hash precomputed, no mutations allowed.

---

### SystemState (Global View)

**Fields:**
- `state_timestamp`: Current time
- `conflict_states`: Frozen set of all ConflictStates
- `global_constraints`: System-wide constraints
- `resolution_history_length`: Total attempts
- `total_conflicts`: Count of all conflicts
- `unresolved_conflicts`: Count still unresolved
- `blocked_conflicts`: Count blocked by deadlocks
- `system_state_hash`: Global state hash

**Purpose:** Detect cross-conflict deadlocks

---

## Proof Structures

### DeadlockProof

**Fields:**
- `proof_type`: Category of proof (cycle, fixed_point, constraint_impossible, etc.)
- `proof_steps`: Tuple of human-readable proof steps
- `state_trace`: Tuple of StateTransition objects
- `involved_entities`: Frozen set of entity IDs
- `blocking_constraints`: Constraints preventing resolution
- `cycle_path`: Optional cycle path (for cycle proofs)
- `constraint_violations`: Optional violation details
- `fixed_point_state`: Optional fixed-point state hash

**Example Proof (Cycle):**
```
Proof Type: cycle_detected
Proof Steps:
  1. Cycle detection algorithm: Depth-First Search with recursion stack
  2. Cycle detected with 4 states
  3. Cycle path: hash_A → hash_B → hash_C → hash_D → hash_A
  4. State returns to itself after sequence of transitions
  5. CONCLUSION: System is in a closed loop

State Trace: [
  Transition(hash_A → hash_B, type=OVERRIDE_APPLICATION),
  Transition(hash_B → hash_C, type=RESOLUTION_ATTEMPT),
  Transition(hash_C → hash_D, type=ESCALATION),
  Transition(hash_D → hash_A, type=OVERRIDE_APPLICATION),
]

Involved Entities: {entity_X, entity_Y, entity_Z}
Blocking Constraints: {constraint_1, constraint_2}
Cycle Path: (hash_A, hash_B, hash_C, hash_D, hash_A)
```

---

## DetectedDeadlock Output

### Primary Fields

- **deadlock_id**: Unique identifier (DEAD-XXXXXXXXXXXXX)
- **deadlock_type**: One of 10 canonical types
- **detected_at**: Timestamp
- **involved_conflicts**: Tuple of conflict IDs
- **involved_entities**: Frozen set of entity IDs
- **proof**: DeadlockProof object (REQUIRED)
- **blocking_constraints**: Constraints preventing resolution
- **violated_constraints**: Constraints that would be violated
- **escape_hatch_required**: Boolean (needs external intervention?)
- **severity**: Float 0.0-1.0
- **is_permanent**: Boolean (will never resolve without intervention?)
- **recommended_escalation_class**: EscalationClass enum
- **current_state**: ConflictState
- **state_history**: Tuple of historical states
- **detection_duration_ms**: Performance metric
- **reproducibility_hash**: Deterministic hash of detection

### Severity Calculation

```python
def compute_severity(deadlock_type, escape_hatch, constraint_count, cycle_length):
    base = {
        HARD_DEADLOCK: 0.95,
        SOFT_DEADLOCK: 0.60,
        PRIORITY_LOCK: 0.70,
        ESCALATION_LOOP: 0.85,
        OVERRIDE_CYCLE: 0.80,
        TEMPORAL_STALEMATE: 0.50,
        FALSE_PROGRESS: 0.75,
        CROSS_CONFLICT_DEADLOCK: 0.90,
        CONSTRAINT_CONTRADICTION: 0.95,
        EXHAUSTION_DEADLOCK: 0.65,
    }[deadlock_type]
    
    if escape_hatch:
        base += 0.1
    
    if constraint_count > 3:
        base += 0.05
    
    if cycle_length and cycle_length <= 2:
        base += 0.05
    
    return min(1.0, base)
```

### Properties

- `requires_human_intervention`: True if escalation class is HUMAN_JUDGMENT
- `is_critical`: True if severity > 0.8
- `cycle_length`: Length of cycle (if applicable)

---

## Escalation Classes

### 1. CONSTRAINT_RELAXATION
**When:** Hard constraints contradict  
**Action:** Relax one or more constraints  
**Risk:** May violate system invariants

### 2. HUMAN_JUDGMENT
**When:** Equal priorities, no algorithmic solution  
**Action:** Human decision required  
**Risk:** Introduces human bias

### 3. PRIORITY_OVERRIDE
**When:** Soft deadlock, need policy change  
**Action:** Manually adjust priorities  
**Risk:** May set bad precedent

### 4. TIMEOUT_FORCED_DECISION
**When:** Temporal stalemate  
**Action:** Force decision after timeout  
**Risk:** Arbitrary choice

### 5. CYCLE_BREAKER
**When:** Override cycle detected  
**Action:** Break one override relationship  
**Risk:** May violate precedence rules

### 6. SYSTEM_HALT
**When:** False progress or escalation loop  
**Action:** Stop resolution, alert operators  
**Risk:** System unavailability

### 7. EXTERNAL_INPUT_REQUIRED
**When:** Exhaustion, no strategies left  
**Action:** Request new information  
**Risk:** Delay

### 8. POLICY_CHANGE_REQUIRED
**When:** Cross-conflict deadlock  
**Action:** Restructure conflict policies  
**Risk:** Broad system impact

---

## Usage Patterns

### Single Conflict Analysis

```python
from conflict_resolution.deadlock_detector import detect_deadlocks
from conflict_resolution.deadlock_models import ConflictState, Constraint

# Build state
current_state = ConflictState(
    conflict_id="CONF-123",
    state_timestamp=datetime.now(timezone.utc),
    entity_weights=frozenset([("entity_A", 0.85), ("entity_B", 0.85)]),
    active_constraints=frozenset(["constraint_1"]),
    active_overrides=frozenset(),
    resolution_attempts_count=5,
    last_resolution_strategy="weighted_choice",
    highest_weight_entity="entity_A",
    weight_spread=0.0,
    average_confidence=0.85
)

# Detect deadlocks
deadlocks = detect_deadlocks(
    current_state=current_state,
    state_history=(state_1, state_2, state_3, current_state),
    constraints={"constraint_1": Constraint(...)}
)

# Check results
if deadlocks:
    for deadlock in deadlocks:
        print(f"Deadlock: {deadlock.deadlock_type.value}")
        print(f"Severity: {deadlock.severity}")
        print(f"Escape hatch: {deadlock.escape_hatch_required}")
        print(f"Proof: {deadlock.proof.proof_type}")
```

### System-Wide Analysis

```python
from conflict_resolution.deadlock_detector import analyze_system_deadlocks
from conflict_resolution.deadlock_models import SystemState

# Build system state
system_state = SystemState(
    state_timestamp=datetime.now(timezone.utc),
    conflict_states=frozenset([conflict_state_1, conflict_state_2]),
    global_constraints=frozenset(["global_constraint_1"]),
    resolution_history_length=20,
    total_conflicts=5,
    unresolved_conflicts=2,
    blocked_conflicts=1
)

# Analyze
result = analyze_system_deadlocks(
    system_state=system_state,
    conflict_histories={
        "CONF-1": (state_1_1, state_1_2, ...),
        "CONF-2": (state_2_1, state_2_2, ...),
    },
    constraints={...}
)

# Check system health
if result.system_is_deadlocked:
    print("CRITICAL: System is deadlocked")
    print(f"Hard deadlocks: {result.hard_deadlocks}")
    print(f"Escape hatches required: {result.total_escape_hatches_required}")
```

---

## Edge Cases & Failure Modes

### 1. Oscillating State
**Scenario:** State alternates between two values (A ↔ B ↔ A ↔ B)  
**Detection:** Cycle detector catches this  
**Classification:** ESCALATION_LOOP or FALSE_PROGRESS

### 2. Near-Equal Weights
**Scenario:** Weights differ by < 0.001  
**Detection:** Priority lock detector  
**Classification:** PRIORITY_LOCK

### 3. Partial Constraint Satisfaction
**Scenario:** Some constraints satisfied, others violated  
**Detection:** Constraint contradiction detector  
**Classification:** SOFT_DEADLOCK or HARD_DEADLOCK

### 4. Infinite State History
**Scenario:** History grows unbounded  
**Mitigation:** Only examine recent history (last 10 states)  
**Trade-off:** May miss long-cycle deadlocks

### 5. Race Conditions (Concurrent Updates)
**Scenario:** State updated while detection running  
**Mitigation:** Use immutable states, snapshot-based analysis  
**Trade-off:** Detection may be stale

### 6. False Negatives
**Scenario:** Deadlock exists but not detected  
**Causes:** Insufficient history, threshold too high  
**Mitigation:** Tune thresholds, increase history retention

### 7. False Positives
**Scenario:** Deadlock detected but not real  
**Causes:** Temporary tie, strategy not yet tried  
**Mitigation:** Require multiple repetitions, proof validation

---

## Performance Characteristics

### Time Complexity

- **Cycle Detection:** O(V + E) — Tarjan's algorithm
- **Fixed-Point Detection:** O(H) — History scan (H bounded at 10)
- **Constraint Contradiction:** O(C²) — Pairwise checks (C = constraints)
- **Priority Lock:** O(E) — Entity weight scan
- **Exhaustion:** O(H) — History scan

**Total:** O(V + E + C²) dominated by constraint analysis

### Space Complexity

- **State Graph:** O(V + E)
- **State History:** O(H × S) where S = state size
- **Proof Artifacts:** O(P) where P = proof steps

**Total:** O(V + E + H × S)

### Optimization Strategies

1. **Lazy Evaluation:** Only run detectors if state repeats
2. **Caching:** Cache state hashes, avoid recomputation
3. **Pruning:** Discard old history beyond threshold
4. **Parallel Detection:** Run detectors concurrently
5. **Early Exit:** Stop on first critical deadlock

---

## Integration with Resolution Layer

**Workflow:**
```
1. Conflict Detection → produces DetectedConflict
2. Weight Calculation → produces WeightedEntity
3. Deadlock Detection → produces DetectedDeadlock
4. [FUTURE] Resolution Engine → uses deadlock info to decide
```

**Decision Logic:**
```python
if deadlocks and any(d.is_critical for d in deadlocks):
    # Critical deadlock, escalate immediately
    escalate(deadlocks)
elif deadlocks and any(d.escape_hatch_required for d in deadlocks):
    # Needs intervention, alert operators
    alert_operators(deadlocks)
elif deadlocks:
    # Non-critical, continue with resolution
    attempt_resolution_with_deadlock_awareness(deadlocks)
else:
    # No deadlocks, normal resolution
    attempt_normal_resolution()
```

---

## Testing Strategy

### Unit Tests (Per Detector)

- Test each detector in isolation
- Mock state graphs and histories
- Verify proof artifacts
- Check edge cases (empty history, single state, etc.)

### Integration Tests

- Multi-detector scenarios
- Cross-conflict deadlocks
- System-wide analysis

### Fuzz Testing

- Random state sequences
- Random constraint sets
- Verify no crashes, all deadlocks have proofs

### Performance Tests

- Large state graphs (1000+ states)
- Deep cycles (10+ states in cycle)
- Many constraints (100+)

---

## Future Enhancements

### 1. SAT Solver Integration
Replace heuristic constraint checking with Z3 or similar for exhaustive contradiction detection.

### 2. Machine Learning for Prediction
Predict deadlock likelihood before it occurs based on state trajectories.

### 3. Automated Escape Hatch Selection
Recommend specific constraints to relax or overrides to break.

### 4. Visualization
Generate state graph visualizations for debugging.

### 5. Distributed Deadlock Detection
Extend to multi-agent, multi-node systems.

---

## References

1. **Graph Theory:** Tarjan, R. (1972). "Depth-first search and linear graph algorithms"
2. **Deadlock Detection:** Coffman, E. G., et al. (1971). "System deadlocks"
3. **State Machines:** Harel, D. (1987). "Statecharts: A visual formalism for complex systems"
4. **Constraint Solving:** Tseitin, G. S. (1983). "On the complexity of derivation in propositional calculus"

---

## Revision History

- **v1.0** (2024): Initial specification with 10 deadlock types, 5 detection algorithms

---

## Summary

The Deadlock Detection & Stalemate Analysis Engine provides:

✅ **10 canonical deadlock types** with precise definitions  
✅ **5 detection algorithms** with mathematical proofs  
✅ **Immutable state representation** with SHA-256 hashing  
✅ **Explicit proof artifacts** for every detection  
✅ **No timeouts as logic substitutes**  
✅ **Deterministic, reproducible analysis**  
✅ **Escalation class recommendations**  

**Next Step:** Resolution Engine (uses deadlock analysis to make informed decisions)
