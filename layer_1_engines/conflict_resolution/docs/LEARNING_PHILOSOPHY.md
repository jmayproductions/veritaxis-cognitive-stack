# Truth-Preserving Learning Hook System

## Philosophy

> **"We remember outcomes without lying, improve reliability without drifting, and learn from mistakes without rewriting history."**

This system implements **learning without hallucination** - a principled approach to observing outcomes and generating improvement suggestions while maintaining absolute data integrity.

---

## Core Principles

### 1. Observation ≠ Explanation

```
✅ CORRECT: "Resolution R1 was followed by outcome O1"
❌ WRONG:   "Resolution R1 caused outcome O1"

✅ CORRECT: "Confidence 0.8 deviated from accuracy 0.6 by 0.2"
❌ WRONG:   "The agent was overconfident because of bias"
```

**Principle**: We record WHAT happened, not WHY it happened.

**Rationale**: Causality requires controlled experiments and counterfactual reasoning. We don't have either. Recording causal explanations would be hallucination.

### 2. Memory ≠ Intelligence

```
✅ CORRECT: Store raw observations in append-only ledger
❌ WRONG:   Compress observations into learned models

✅ CORRECT: Query historical data on demand
❌ WRONG:   Pre-compute aggregate statistics that hide variability
```

**Principle**: Storage is separate from reasoning.

**Rationale**: Memory systems that "learn" by collapsing data into statistics lose information and introduce bias. We keep ALL observations.

### 3. Correlation ≠ Causation

```
✅ CORRECT: "Strategy S was used in 10 cases. 8 succeeded."
❌ WRONG:   "Strategy S has an 80% success rate and should be preferred"

✅ CORRECT: "When confidence > 0.8, accuracy was 0.6 in 50 cases"
❌ WRONG:   "High confidence leads to overconfidence"
```

**Principle**: We note patterns, we don't claim causality.

**Rationale**: Correlation can be driven by confounders, selection bias, or chance. We report associations without causal claims.

### 4. Learning Must Be Reversible

```
✅ CORRECT: All changes are versioned with rollback capability
❌ WRONG:   Update values in place without history

✅ CORRECT: Suggestions are approved/rejected with audit trail
❌ WRONG:   Apply learning automatically
```

**Principle**: Every learning operation must be undoable.

**Rationale**: If learning goes wrong, we need to revert to a known-good state. Irreversible learning is dangerous.

### 5. Past Decisions Remain Immutable

```
✅ CORRECT: Flag old decisions for reconsideration
❌ WRONG:   Retroactively change old decisions

✅ CORRECT: "This decision should be reconsidered"
❌ WRONG:   "This decision was wrong and has been fixed"
```

**Principle**: History cannot be rewritten.

**Rationale**: Changing past decisions destroys reproducibility and creates false consensus about what happened.

---

## What This System REFUSES To Do

### 1. Predict Future Outcomes

**We Do NOT**:
- Train ML models on historical data
- Extrapolate trends
- Forecast probabilities
- Build predictive functions

**Why**: Prediction requires assumptions about stationarity, independence, and causal structure. We can't validate these assumptions.

**Instead**: We provide descriptive statistics (e.g., "In the past 100 cases, outcome X occurred 30 times").

### 2. Infer Causality

**We Do NOT**:
- Claim X caused Y
- Build causal graphs
- Run counterfactual reasoning
- Perform causal inference

**Why**: Causality requires controlled experiments or strong assumptions. We have neither.

**Instead**: We report associations (e.g., "When X happened, Y followed in 80% of cases").

### 3. Apply Changes Automatically

**We Do NOT**:
- Auto-update confidence values
- Auto-adjust weights
- Auto-disable strategies
- Auto-modify rules

**Why**: Automatic updates can drift without oversight, creating runaway feedback loops.

**Instead**: We generate SUGGESTIONS that require explicit approval.

### 4. Generalize Beyond Evidence

**We Do NOT**:
- Smooth data to reduce noise
- Collapse edge cases into averages
- Extrapolate to unseen contexts
- Assume similarity without evidence

**Why**: Generalization loses information and introduces bias. Edge cases are often the most important.

**Instead**: We keep all observations and query by context similarity.

### 5. Rewrite History

**We Do NOT**:
- Modify past observations
- Delete contradictory outcomes
- Retroactively change decisions
- Update old records

**Why**: History must be immutable for reproducibility and trust.

**Instead**: We append new observations and flag old decisions for reconsideration.

---

## Learning Hook Types

### Hook 1: OUTCOME_RECORD

**Purpose**: Record what actually happened.

**Generates**: `ObservedOutcome`

**Example**:
```python
# Resolution R1 completed
outcome = OutcomeRecordHook.record_outcome(
    resolution_id="R1",
    outcome_type=OutcomeType.SUCCESS,
    outcome_data={"metric": "latency", "value": 120},
    observer_id="system",
    verified=True
)
```

**What It Does**:
- Records outcome type (SUCCESS, FAILURE, PARTIAL, UNKNOWN, CONTRADICTORY)
- Records outcome data (metrics, logs, evidence)
- Records observer (who/what observed this)
- Records timestamp

**What It Does NOT**:
- ❌ Analyze why outcome occurred
- ❌ Compare to expectations
- ❌ Generate suggestions

**Safety Guarantees**:
- Append-only (never modifies existing records)
- Immutable once recorded
- Cryptographically auditable

---

### Hook 2: EXPECTATION_COMPARISON

**Purpose**: Compute delta between expected and observed outcomes.

**Generates**: `OutcomeComparison`, `LearningEvent`

**Example**:
```python
# Compare expected vs observed
comparison = ExpectationComparisonHook.compare_outcomes(
    expected=ExpectedOutcome(...),
    observed=ObservedOutcome(...)
)

# Deviation score: 0.0 = perfect match, 1.0 = total mismatch
assert 0.0 <= comparison.deviation_score <= 1.0
```

**What It Does**:
- Computes deviation score (magnitude only)
- Checks if outcome types matched
- Records deviation direction (over/under predicted)

**What It Does NOT**:
- ❌ Explain why deviation occurred
- ❌ Suggest how to fix it
- ❌ Update any values

**Safety Guarantees**:
- Deterministic (same inputs → same deviation)
- Bounded (deviation ∈ [0, 1])
- No side effects

---

### Hook 3: CONFIDENCE_ADJUSTMENT_SUGGESTION

**Purpose**: Suggest confidence adjustments based on historical accuracy.

**Generates**: `LearningSuggestion` (NOT an automatic change)

**Example**:
```python
# Agent A has confidence 0.8 but accuracy 0.6
suggestion = ConfidenceAdjustmentHook.generate_confidence_adjustment(
    entity_id="agent_A",
    current_confidence=0.8,
    memory=outcome_memory,
    time_window=timedelta(days=30)
)

# Suggestion proposes adjustment, does NOT apply it
assert suggestion.current_value == 0.8
assert suggestion.suggested_value == 0.7  # Adjusted toward accuracy
assert suggestion.change_magnitude == 0.1
```

**Algorithm**:
1. Compute historical accuracy for entity
2. Compare accuracy to current confidence
3. If gap > threshold, suggest adjustment
4. Bound adjustment to max_confidence_adjustment

**What It Does**:
- Generates bounded suggestions
- Provides justification with evidence
- Requires explicit approval

**What It Does NOT**:
- ❌ Apply changes automatically
- ❌ Assume causality
- ❌ Extrapolate beyond observed data

**Safety Guarantees**:
- Bounded (adjustment ≤ max_confidence_adjustment)
- Explainable (provides evidence chain)
- Reversible (suggestions can be rejected)
- Requires approval (no auto-application)

---

### Hook 4: RELIABILITY_UPDATE

**Purpose**: Track descriptive statistics on entity reliability.

**Generates**: `EntityReliabilityRecord`

**Example**:
```python
# Track agent reliability over 30 days
record = ReliabilityUpdateHook.compute_reliability_record(
    entity_id="agent_A",
    entity_type="agent",
    memory=outcome_memory,
    time_window=timedelta(days=30)
)

# Record contains DESCRIPTIVE statistics only
assert record.observation_count == 100
assert record.correct_predictions == 80
assert record.accuracy_rate == 0.80
```

**Metrics Computed**:
- **accuracy_rate**: correct / total
- **mean_deviation**: average absolute error
- **median_deviation**: median absolute error
- **deviation_std**: standard deviation of errors
- **calibration_error**: |accuracy - predicted_confidence|

**What It Does**:
- Counts observations (correct, incorrect, total)
- Computes descriptive statistics
- Records time window for context

**What It Does NOT**:
- ❌ Predict future reliability
- ❌ Build reliability models
- ❌ Adjust any values

**Safety Guarantees**:
- Pure statistics (no inference)
- Time-windowed (contextual)
- Read-only (no side effects)

---

### Hook 5: ESCALATION_FEEDBACK

**Purpose**: Record correlation between escalation and outcomes (NOT causation).

**Generates**: `EscalationFeedbackRecord`

**Example**:
```python
# Escalation E1 was followed by success
feedback = EscalationFeedbackHook.record_escalation_feedback(
    escalation_decision_id="E1",
    escalation_class="ManagerReview",
    resolution_id="R1",
    outcome_after_escalation="SUCCESS",
    outcome_before_escalation="STALLED"
)

# We note correlation, NOT causation
assert feedback.outcome_after_escalation == "SUCCESS"
# BUT we DO NOT claim escalation caused success
```

**What It Does**:
- Records outcome before escalation (if known)
- Records outcome after escalation
- Computes improvement score (if before/after known)

**What It Does NOT**:
- ❌ Claim escalation caused outcome
- ❌ Recommend escalation strategies
- ❌ Build escalation models

**Safety Guarantees**:
- Correlation only (no causal claims)
- Descriptive (not prescriptive)
- Append-only (immutable)

---

### Hook 6: REVERSAL_SIGNAL

**Purpose**: FLAG decisions for reconsideration (NOT reversal).

**Generates**: `ReversalSignal`

**Example**:
```python
# Resolution R1 led to failure → flag for review
signal = ReversalSignalHook.generate_reversal_signal(
    resolution_id="R1",
    strategy="PrioritizeSpeed",
    observed_outcome=failure_outcome,
    severity=0.8
)

# Signal is a FLAG, not a reversal
assert signal.original_resolution_id == "R1"
assert signal.applies_to_similar_cases == True
# BUT the original decision remains unchanged
```

**When Signals Are Generated**:
- Outcome type = FAILURE or CONTRADICTORY
- Severe deviations from expectations
- Repeated failures of same strategy

**What It Does**:
- Flags decisions for human review
- Records severity score
- Marks whether signal applies to similar cases

**What It Does NOT**:
- ❌ Reverse the decision automatically
- ❌ Change past records
- ❌ Block future use of strategy

**Safety Guarantees**:
- Non-invasive (doesn't change anything)
- Advisory (humans decide)
- Contextual (similarity-aware)

---

## Suggestion-Approval Mechanism

### Workflow

```
1. OBSERVE
   ↓
2. GENERATE SUGGESTION (not applied)
   ↓
3. HUMAN REVIEW (with evidence)
   ↓
4. APPROVE or REJECT
   ↓
5. IF APPROVED: Apply with versioning
   ↓
6. ROLLBACK available at any time
```

### Suggestion Properties

Every `LearningSuggestion` has:

- **suggestion_id**: Unique identifier
- **current_value**: What value is now
- **suggested_value**: What we propose
- **change_magnitude**: How big is the change
- **justification**: Why are we proposing this
- **supporting_evidence**: Which observations support this
- **bounded**: Is this adjustment bounded?
- **min_value / max_value**: Safe bounds
- **explainability_score**: How explainable is this? (0-1)

### Approval States

- **PENDING**: Awaiting review
- **APPROVED**: Approved and applied
- **REJECTED**: Rejected, no action taken
- **EXPIRED**: Time window passed, suggestion stale

### Versioning

When a suggestion is approved:

```python
applied = AppliedLearning(
    applied_id="applied_123",
    source_suggestion_id="suggestion_456",
    change_type="confidence_adjustment",
    target_entity_id="agent_A",
    old_value=0.8,
    new_value=0.7,
    change_magnitude=0.1,
    version=1,  # Incremental version
    rollback_available=True
)
```

**Rollback**:
```python
# To rollback, we create a NEW suggestion (inverse operation)
rollback_suggestion = LearningSuggestion(
    change_type="confidence_adjustment",
    target_entity_id="agent_A",
    current_value=0.7,
    suggested_value=0.8,  # Revert to old value
    justification="Rollback of applied_123"
)
```

---

## Edge Cases and Failure Modes

### Edge Case 1: Outcome Never Observed

**Scenario**: We expected outcome by time T, but T has passed and no outcome.

**Handling**:
```python
# Do NOT assume failure
# Record as UNKNOWN
outcome = ObservedOutcome(
    outcome_type=OutcomeType.UNKNOWN,
    outcome_data={"reason": "timeout", "expected_by": T},
    ...
)
```

**Principle**: Absence of evidence ≠ evidence of absence.

---

### Edge Case 2: Conflicting Outcomes

**Scenario**: Same resolution observed with contradictory outcomes.

**Example**:
- Observer 1: "Resolution R1 succeeded"
- Observer 2: "Resolution R1 failed"

**Handling**:
```python
# Do NOT collapse into average
# Keep BOTH observations
outcome_1 = ObservedOutcome(outcome_type=OutcomeType.SUCCESS, ...)
outcome_2 = ObservedOutcome(outcome_type=OutcomeType.FAILURE, ...)

# Mark as contradictory
outcome_merged = ObservedOutcome(
    outcome_type=OutcomeType.CONTRADICTORY,
    outcome_data={
        "observer_1": outcome_1,
        "observer_2": outcome_2
    },
    ...
)
```

**Principle**: Contradictions are data, not errors. Keep all perspectives.

---

### Edge Case 3: Long-Delayed Outcomes

**Scenario**: Resolution completed at T1, outcome observed at T2 >> T1.

**Handling**:
```python
# Link outcome to resolution with delay metadata
outcome = ObservedOutcome(
    outcome_data={
        "resolution_time": T1,
        "observation_time": T2,
        "delay_seconds": (T2 - T1).total_seconds()
    },
    ...
)
```

**Principle**: Late observations are still valuable. Record delay as context.

---

### Edge Case 4: Partial Observability

**Scenario**: We can only observe some aspects of outcome, not all.

**Handling**:
```python
# Mark what is observed vs unobserved
outcome = ObservedOutcome(
    outcome_type=OutcomeType.PARTIAL,
    outcome_data={
        "observed": {"latency": 120, "errors": 0},
        "unobserved": ["user_satisfaction", "downstream_impact"]
    },
    ...
)
```

**Principle**: Acknowledge limits of observability. Don't hallucinate missing data.

---

### Edge Case 5: Feedback Poisoning

**Scenario**: Malicious or buggy observer provides false outcomes.

**Detection**:
```python
validator = OutcomeMemoryValidator(memory)
issues = validator.detect_feedback_poisoning()

if issues:
    # Outcomes from observer_X are all failures
    # Flag for investigation
    pass
```

**Handling**:
- Flag suspicious patterns (all outcomes from one observer are failures)
- Require verification for high-stakes observations
- Do NOT auto-filter (false positives are possible)

---

### Edge Case 6: Learning Loops

**Scenario**: Suggestion A → Applied → Observation → Suggestion B → Applied → ... → Suggestion A (cycle).

**Detection**:
```python
validator = OutcomeMemoryValidator(memory)
loops = validator.detect_learning_loops()

if loops:
    # Suggestions are cycling
    # Flag for human review
    pass
```

**Handling**:
- Detect cycles in suggestion → application → suggestion chains
- Flag for human review
- Do NOT auto-break (might be legitimate oscillation)

---

## Usage Examples

### Example 1: Record Outcome After Resolution

```python
from learning_hooks import LearningHookEngine, OutcomeType

# Initialize
engine = LearningHookEngine()

# Resolution R1 completed → observe outcome
outcome = engine.record_outcome(
    resolution_id="R1",
    outcome_type=OutcomeType.SUCCESS,
    outcome_data={
        "latency": 150,  # ms
        "error_rate": 0.01,
        "user_satisfaction": 4.5
    },
    observer_id="monitoring_system"
)

# Outcome is now in memory
assert outcome.observation_id in [o.observation_id for o in engine.memory.observed_outcomes]
```

---

### Example 2: Compare Expected vs Observed

```python
# We expected low latency
expected = ExpectedOutcome(
    expected_outcome_type=OutcomeType.SUCCESS,
    expected_metrics={"latency": 100, "error_rate": 0.0},
    ...
)

# But we observed higher latency
observed = ObservedOutcome(
    outcome_type=OutcomeType.SUCCESS,
    outcome_data={"latency": 150, "error_rate": 0.01},
    ...
)

# Compare
comparison = engine.compare_with_expectation(
    resolution_id="R1",
    expected_outcome=expected,
    observed_outcome=observed,
    affected_entities=["agent_A", "agent_B"]
)

# Deviation = |150-100|/100 = 0.5
assert comparison.deviation_score > 0
```

---

### Example 3: Generate Confidence Adjustment

```python
# Agent A has been correct 60% of the time, but has confidence 0.8
suggestions = engine.generate_confidence_suggestions(
    entity_ids=["agent_A"],
    current_confidences={"agent_A": 0.8},
    time_window=timedelta(days=30)
)

# Suggestion generated (not applied)
assert len(suggestions) == 1
suggestion = suggestions[0]

assert suggestion.target_entity_id == "agent_A"
assert suggestion.current_value == 0.8
assert suggestion.suggested_value < 0.8  # Adjustment downward
assert suggestion.approval_status == ApprovalStatus.PENDING

# Human reviews and approves
engine.memory.approve_suggestion(suggestion.suggestion_id, approver_id="human_reviewer")

# Now applied
approved = engine.memory.get_suggestions_by_status(ApprovalStatus.APPROVED)
assert suggestion.suggestion_id in [s.suggestion_id for s in approved]
```

---

### Example 4: Track Reliability

```python
# Compute reliability for agent A over past 30 days
records = engine.update_reliability_records(
    entity_ids=["agent_A"],
    entity_types={"agent_A": "agent"},
    time_window=timedelta(days=30)
)

record = records[0]

# Descriptive statistics only
print(f"Observed {record.observation_count} outcomes")
print(f"Accuracy: {record.accuracy_rate:.2%}")
print(f"Mean deviation: {record.mean_deviation:.2f}")
print(f"Calibration error: {record.calibration_error:.2f}")
```

---

### Example 5: Record Escalation Feedback

```python
# Escalation E1 occurred, then success
feedback = engine.record_escalation_feedback(
    escalation_decision_id="E1",
    escalation_class="ManagerReview",
    resolution_id="R1",
    outcome="SUCCESS"
)

# We note correlation, NOT causation
assert feedback.outcome_after_escalation == "SUCCESS"
# But we don't claim escalation caused success
```

---

### Example 6: Flag Decision for Reversal

```python
# Resolution R1 failed badly
observed_outcome = ObservedOutcome(
    outcome_type=OutcomeType.FAILURE,
    outcome_data={"error": "critical_system_failure"},
    ...
)

# Generate reversal signal
signal = engine.generate_reversal_signals(
    resolution_id="R1",
    strategy="PrioritizeSpeed",
    observed_outcome=observed_outcome
)

# Signal flags decision for review (does NOT reverse it)
assert signal.original_resolution_id == "R1"
assert signal.severity > 0.5

# Humans can now review and decide whether to:
# - Avoid this strategy in future
# - Reconsider similar past decisions
# - Investigate why it failed
```

---

## Configuration

Three learning profiles are provided:

### CONSERVATIVE_LEARNING

**Philosophy**: Be very cautious with learning.

**Settings**:
- `enabled_hook_types`: OUTCOME_RECORD, EXPECTATION_COMPARISON only
- `min_observation_count`: 100
- `max_confidence_adjustment`: 0.05
- `suggestion_expiry_days`: 7

**Use When**: High-stakes domains, safety-critical systems.

---

### BALANCED_LEARNING

**Philosophy**: Moderate learning pace.

**Settings**:
- `enabled_hook_types`: All except REVERSAL_SIGNAL
- `min_observation_count`: 20
- `max_confidence_adjustment`: 0.1
- `suggestion_expiry_days`: 30

**Use When**: General-purpose applications.

---

### AGGRESSIVE_LEARNING

**Philosophy**: Learn quickly from limited data.

**Settings**:
- `enabled_hook_types`: All types enabled
- `min_observation_count`: 5
- `max_confidence_adjustment`: 0.2
- `suggestion_expiry_days`: 90

**Use When**: Rapid iteration, low-stakes domains.

---

## Integration with Resolution System

The learning system integrates with prior layers:

```
Layer 1: Conflict Detection
   ↓
Layer 2: Weight Calculation
   ↓
Layer 3: Deadlock Detection
   ↓
Layer 4: Escalation Pathways
   ↓
Layer 5: Resolution & Audit Trail
   ↓
Layer 6: Learning Hooks ← YOU ARE HERE
```

**Integration Points**:

1. **After Resolution**: Record observed outcome
2. **Weight Calculation**: Use reliability records to inform weights
3. **Escalation**: Use escalation feedback to refine pathways
4. **Strategy Selection**: Check reversal signals before choosing strategy

**Example**:
```python
# After resolution completes
resolution_result = resolve_conflict(conflict)

# Record outcome (Layer 6)
outcome = learning_engine.record_outcome(
    resolution_id=resolution_result.resolution_id,
    outcome_type=OutcomeType.SUCCESS,
    outcome_data={"metrics": ...}
)

# Compare to expectations
comparison = learning_engine.compare_with_expectation(
    resolution_id=resolution_result.resolution_id,
    expected_outcome=resolution_result.expected_outcome,
    observed_outcome=outcome,
    affected_entities=resolution_result.entities_involved
)

# Generate learning suggestions (if warranted)
if comparison.deviation_score > 0.3:
    suggestions = learning_engine.generate_confidence_suggestions(
        entity_ids=resolution_result.entities_involved,
        current_confidences={...}
    )
    
    # Present suggestions to human for approval
    for suggestion in suggestions:
        print(f"Suggestion: {suggestion.justification}")
        print(f"Change: {suggestion.current_value} → {suggestion.suggested_value}")
        approve = input("Approve? [y/n]: ")
        if approve == 'y':
            learning_engine.memory.approve_suggestion(
                suggestion.suggestion_id,
                approver_id="human"
            )
```

---

## Guarantees and Limitations

### Guarantees

✅ **Immutability**: Past observations never change
✅ **Auditability**: All changes are versioned with audit trail
✅ **Reversibility**: All learning can be rolled back
✅ **No Hallucination**: System never invents data
✅ **No Drift**: Changes require explicit approval
✅ **Determinism**: Same inputs → same outputs
✅ **Explainability**: All suggestions have evidence chain

### Limitations

❌ **No Prediction**: Cannot forecast future outcomes
❌ **No Causality**: Cannot claim X caused Y
❌ **No Generalization**: Cannot extrapolate to unseen contexts
❌ **No Automatic Fixes**: All changes require approval
❌ **Data-Hungry**: Needs observations to generate suggestions
❌ **Not Real-Time**: Suggestion generation may be slow

---

## Failure Mode Prevention

### Prevented Failure Modes

1. **Feedback Loops**: Validator detects suggestion cycles
2. **Runaway Learning**: All adjustments bounded
3. **Data Poisoning**: Validator detects suspicious patterns
4. **Retroactive Changes**: Past records immutable
5. **Silent Drift**: All changes require approval
6. **Loss of History**: Append-only storage, no deletions
7. **False Causality**: System never claims causation
8. **Overconfidence**: Calibration error tracked

### Unpreventable Failure Modes

1. **Biased Observations**: If observers are systematically biased, we record biased data
2. **Unobservable Outcomes**: If outcomes can't be observed, we can't learn
3. **Context Shift**: If environment changes, historical data may not apply
4. **Adversarial Inputs**: If observers deliberately provide false data, detection is hard

---

## Summary

**The Learning Hook System**:
- ✅ Records what happened (observation)
- ✅ Computes deviations (delta)
- ✅ Generates suggestions (not actions)
- ✅ Requires approval (no auto-apply)
- ✅ Versions changes (reversible)
- ✅ Validates integrity (safety)

**The Learning Hook System Does NOT**:
- ❌ Predict outcomes
- ❌ Infer causality
- ❌ Apply changes automatically
- ❌ Generalize beyond evidence
- ❌ Rewrite history

**Result**: A learning system that improves over time WITHOUT hallucination, drift, or false generalization.

---

**End of Philosophy Document**
