

# Weight & Confidence Engine — Philosophy & Specifications

## Overview

This document defines the **deterministic weight assignment and confidence scoring framework** for the ITT++ Deterministic Decision Engine. This layer scores competing entities WITHOUT resolving conflicts.

---

## 1. Weighting Philosophy

### Core Principles

| Principle | Meaning | Enforcement |
|-----------|---------|-------------|
| **Scores Are NOT Interchangeable** | Authority ≠ Confidence ≠ Reliability | Each component measures distinct dimension |
| **Explainable Composition** | Composite weight MUST be decomposable | Full breakdown required for every score |
| **Missing Data Reduces Confidence** | Absence is NOT neutral | Penalties applied for incomplete data |
| **Bias Detection & Mitigation** | Gaming attempts MUST be detected | Circular refs, source correlation penalized |
| **Deterministic Math Only** | No randomness, no ML | Same inputs → same outputs, always |

### Fundamental Rule

**NO SINGLE SCORE MAY DECIDE AN OUTCOME ALONE**

Even a 1.0 authority weight cannot override a 0.0 confidence score. All components contribute to the composite weight.

---

## 2. Weight Component Taxonomy

### 2.1 AUTHORITY_WEIGHT

**Definition**: Structural importance based on entity source/type.

**What it measures**: WHERE the entity comes from, not HOW CERTAIN it is.

**Calculation**:
```
1. Map source type to base authority:
   - system: 1.0
   - verified: 0.9
   - policy: 0.85
   - user_expert: 0.7
   - computed: 0.6
   - user: 0.5
   - heuristic: 0.4
   - external: 0.3
   - inferred: 0.2
   - unknown: 0.1

2. If authority_level provided (0-10):
   authority = 0.6 × source_authority + 0.4 × (level/10)

3. Apply missing data penalty
```

**Range**: 0.0 (no authority) to 1.0 (maximum authority)

**Example**: System rule (1.0) vs User input (0.5) vs Heuristic (0.4)

---

### 2.2 CONFIDENCE_SCORE

**Definition**: Certainty of the assertion given available evidence.

**What it measures**: HOW CERTAIN we are, not how important it is.

**Calculation**:
```
1. Collect confidence indicators:
   - declared_confidence (self-reported)
   - evidence_count → log10(count+1)/log10(11)
   - data_completeness

2. Mean of available indicators

3. If no indicators: default to 0.3 (low confidence, NOT 0.5)

4. Apply missing data penalty
```

**Range**: 0.0 (no confidence) to 1.0 (absolute certainty)

**Example**: 10 evidence points (0.9) vs 1 evidence (0.3) vs self-report only (varies)

---

### 2.3 RELIABILITY_SCORE

**Definition**: Historical accuracy of the entity.

**What it measures**: PAST PERFORMANCE, not current state.

**Calculation**:
```
1. If no historical_accuracy: default to 0.5 (neutral)

2. If sample_size provided:
   Apply Wilson score interval (conservative lower bound):
   
   wilson = (p + z²/2n - z√(p(1-p)/n + z²/4n²)) / (1 + z²/n)
   where p = accuracy, n = sample_size, z = 1.96 (95% CI)

3. Apply missing data penalty
```

**Range**: 0.0 (always wrong) to 1.0 (always right)

**Example**: 95% accuracy over 1000 samples (0.94) vs 95% over 10 samples (0.78)

---

### 2.4 CONTEXT_FIT_SCORE

**Definition**: How well the entity applies to current context.

**What it measures**: APPLICABILITY, not quality.

**Calculation**:
```
1. If context_match_score provided: use directly

2. Else if context_tags and entity_contexts available:
   Jaccard similarity = |intersection| / |union|

3. Else: default to 0.5 (unknown applicability)

4. Apply missing data penalty
```

**Range**: 0.0 (not applicable) to 1.0 (perfectly applicable)

**Example**: "payment" entity in payment context (1.0) vs in user_profile context (0.2)

---

### 2.5 TEMPORAL_DECAY_FACTOR

**Definition**: Relevance degradation over time.

**What it measures**: AGE, not quality.

**Calculation**:
```
1. If no timestamps: 1.0 (no decay)

2. age_seconds = context_timestamp - entity_timestamp

3. Exponential decay:
   decay = 0.5^(age / half_life)
   
   Default half_life = 3600 seconds (1 hour)

4. If age < 0 (future): 1.0
```

**Range**: 0.0 (infinitely old) to 1.0 (current)

**Example**: 
- Current: 1.0
- 1 hour old (1 half-life): 0.5
- 2 hours old: 0.25
- 10 hours old: 0.001

---

### 2.6 DIVERSITY_SCORE

**Definition**: Penalty for lack of source diversity.

**What it measures**: Source independence.

**Principle**: Consensus from correlated sources is weaker than from diverse sources.

**Calculation**:
```
1. If no source_id: 1.0 (assume diverse)

2. Count entities from same source
3. source_concentration = same_source_count / total_entities
4. diversity = 1.0 - source_concentration

5. If overall diversity < threshold (0.3):
   Apply penalty (up to 30% reduction)
```

**Range**: 0.0 (all same source) to 1.0 (all unique sources)

**Example**: 5 entities, 4 from same source → diversity = 0.2 (penalized)

---

## 3. Composite Weight Calculation

### Combination Strategies

| Strategy | Formula | Behavior | Use Case |
|----------|---------|----------|----------|
| **WEIGHTED_MEAN** | Σ(w_i × s_i) | Balanced, linear | Default, most cases |
| **GEOMETRIC_MEAN** | Π(s_i^w_i) | Penalizes low outliers | Conservative, quality-focused |
| **HARMONIC_MEAN** | Σw_i / Σ(w_i/s_i) | Dominated by lowest | Very conservative |
| **MIN** | min(s_i) | Worst-case | Safety-critical systems |

### Default Component Weights

```python
{
    AUTHORITY: 0.25,        # Structural importance
    CONFIDENCE: 0.25,       # Evidence certainty
    RELIABILITY: 0.20,      # Historical performance
    CONTEXT_FIT: 0.15,      # Applicability
    TEMPORAL_DECAY: 0.10,   # Recency
    DIVERSITY_PENALTY: 0.05 # Source independence
}
```

**INVARIANT**: Component weights MUST sum to 1.0

### Example Calculation (WEIGHTED_MEAN)

```
Entity: rule_42
Components:
  authority:       0.8 × 0.25 = 0.200
  confidence:      0.9 × 0.25 = 0.225
  reliability:     0.7 × 0.20 = 0.140
  context_fit:     1.0 × 0.15 = 0.150
  temporal_decay:  0.6 × 0.10 = 0.060
  diversity:       0.8 × 0.05 = 0.040
                              -------
composite_weight:              0.815
```

---

## 4. Bias Detection & Penalties

### SOURCE_CORRELATION

**Detection**: >60% of entities from same source

**Penalty**: Warning issued, diversity score reduced

**Example**: 5 agents, 4 from "fraud_service_v1" → biased

---

### CIRCULAR_REINFORCEMENT

**Detection**: Entity A references B, B references A

**Penalty**: 50% weight reduction (configurable)

**Example**: 
- signal_x derived from rule_y
- rule_y uses signal_x as input
- **Result**: Both weights × 0.5

---

### MISSING_DATA_NEUTRALITY

**Detection**: Essential fields are None

**Penalty**: 20% reduction per missing component

**Principle**: Missing data reduces confidence, NOT assumes neutral

**Example**: No historical_accuracy, no sample_size → reliability × 0.6

---

## 5. Uncertainty Quantification

### Uncertainty Margin Calculation

```python
1. Calculate variance across component raw scores
2. std_dev = sqrt(variance)
3. uncertainty = min(0.3, std_dev)
```

### Effective Weight

```python
effective_weight = composite_weight - uncertainty_margin
```

**Purpose**: Conservative estimate for decision-making

**Example**:
- composite_weight = 0.75
- uncertainty = 0.10
- effective_weight = 0.65 (use this for comparisons)

---

## 6. Edge Cases

### All Entities Have Low Confidence

**Scenario**: Every entity has confidence < 0.3

**Handling**: 
- Scores calculated normally
- Conflict marked as `all_low_confidence = true`
- Recommended escalation to human

**NOT**: Do not artificially boost scores

---

### High Authority, Low Confidence

**Scenario**: System rule (authority=1.0) but confidence=0.2

**Handling**:
- Both components contribute to composite
- Result: Moderate weight (not high, not low)
- Breakdown shows the tension

**Example**:
```
authority:  1.0 × 0.25 = 0.250
confidence: 0.2 × 0.25 = 0.050
...other components...
composite: ~0.45 (moderate, not high)
```

---

### Many Weak vs One Strong

**Scenario**: 10 entities @ 0.3 weight vs 1 entity @ 0.9 weight

**Handling**:
- Each scored independently
- No "voting" at this layer
- Resolution layer decides how to use weights

**Philosophy**: Quantity does NOT override quality at weight stage

---

### Temporally Stale But Reliable

**Scenario**: Entity is 10 hours old but has 99% historical accuracy

**Handling**:
```
temporal_decay: 0.001 × 0.10 = 0.0001
reliability:    0.99  × 0.20 = 0.198
...
composite: ~0.50 (temporal decay reduces overall)
```

**Philosophy**: Age matters, even for reliable entities

---

### Identical Scores

**Scenario**: All entities have composite_weight = 0.75

**Handling**:
- Conflict marked as `is_deadlocked = true`
- weight_spread = 0.0
- Escalate to tiebreaker logic (not in this layer)

---

### Manipulated Confidence

**Scenario**: Entity declares confidence=1.0 but has no evidence

**Handling**:
```
confidence calculation:
  declared: 1.0
  evidence_count: 0 → 0.0
  mean = 0.5
  
data_completeness: 2/3 (declared + evidence, no data_completeness)
penalty: 0.5 × (1 - 2/3 × 0.2) ≈ 0.47

Result: Reduced to ~0.47, not 1.0
```

**Philosophy**: Multiple indicators required, no single source trusted

---

## 7. Scoring Algorithms (Formal)

### Normalization

```python
def normalize(value, min_val, max_val):
    if max_val == min_val:
        return 0.5
    return clamp((value - min_val) / (max_val - min_val), 0.0, 1.0)
```

### Missing Data Penalty

```python
def apply_penalty(score, completeness, rate=0.2):
    missing_fraction = 1.0 - completeness
    penalty = missing_fraction * rate
    return score * (1.0 - penalty)
```

### Exponential Decay

```python
def temporal_decay(age_seconds, half_life_seconds):
    if age_seconds <= 0:
        return 1.0
    return 0.5 ** (age_seconds / half_life_seconds)
```

### Wilson Score Interval

```python
def wilson_lower_bound(p, n, z=1.96):
    denominator = 1 + (z**2 / n)
    numerator = p + (z**2 / (2*n)) - z * sqrt((p*(1-p) + z**2/(4*n)) / n)
    return numerator / denominator
```

### Jaccard Similarity

```python
def jaccard(set_a, set_b):
    intersection = len(set_a & set_b)
    union = len(set_a | set_b)
    return intersection / union if union > 0 else 0.0
```

---

## 8. Example: Full Calculation

### Input

```python
entity_input = EntityInputData(
    entity_id="rule_42",
    entity_type="rule",
    conflict_id="CONF-123",
    authority_level=8,
    entity_source_type="policy",
    declared_confidence=0.85,
    evidence_count=5,
    data_completeness=0.9,
    historical_accuracy=0.92,
    sample_size=150,
    context_match_score=0.95,
    entity_timestamp=datetime(2026, 1, 5, 10, 0, 0),
    context_timestamp=datetime(2026, 1, 5, 11, 30, 0),  # 1.5 hours later
    source_id="policy_engine",
)

config = ScoringConfig.default()
```

### Component Calculations

```
AUTHORITY:
  base (policy) = 0.85
  level = 8/10 = 0.8
  score = 0.6×0.85 + 0.4×0.8 = 0.83
  completeness = 2/2 = 1.0
  final = 0.83

CONFIDENCE:
  declared = 0.85
  evidence = log10(6)/log10(11) = 0.747
  data_compl = 0.9
  mean = 0.832
  completeness = 3/3 = 1.0
  final = 0.832

RELIABILITY:
  accuracy = 0.92, n = 150
  wilson = 0.88 (slightly lower due to CI)
  completeness = 2/2 = 1.0
  final = 0.88

CONTEXT_FIT:
  match_score = 0.95
  completeness = 1.0
  final = 0.95

TEMPORAL_DECAY:
  age = 5400 seconds (1.5 hours)
  half_life = 3600 seconds
  decay = 0.5^(5400/3600) = 0.35
  final = 0.35

DIVERSITY:
  (assume 3 entities, 2 from policy_engine)
  concentration = 2/3 = 0.67
  diversity = 1 - 0.67 = 0.33
  final = 0.33
```

### Composite Weight (WEIGHTED_MEAN)

```
authority:       0.83 × 0.25 = 0.2075
confidence:      0.832× 0.25 = 0.2080
reliability:     0.88 × 0.20 = 0.1760
context_fit:     0.95 × 0.15 = 0.1425
temporal_decay:  0.35 × 0.10 = 0.0350
diversity:       0.33 × 0.05 = 0.0165
                              --------
composite_weight:              0.7855
```

### Uncertainty

```
scores = [0.83, 0.832, 0.88, 0.95, 0.35, 0.33]
mean = 0.645
variance = 0.067
std_dev = 0.259
uncertainty = min(0.3, 0.259) = 0.259
```

### Output

```json
{
  "entity_id": "rule_42",
  "composite_weight": 0.7855,
  "uncertainty_margin": 0.259,
  "effective_weight": 0.5265,
  "component_breakdown": {
    "authority": 0.83,
    "confidence": 0.832,
    "reliability": 0.88,
    "context_fit": 0.95,
    "temporal_decay": 0.35,
    "diversity": 0.33
  }
}
```

**Interpretation**: Strong rule with good confidence, but temporal decay and low diversity reduce final weight.

---

## 9. Known Failure Modes

| Failure Mode | Consequence | Mitigation |
|--------------|-------------|------------|
| **All components equally weighted** | Authority-driven entities undervalued | Use authority_driven config |
| **Stale data dominates** | Old but reliable entities ignored | Adjust temporal half-life |
| **Source correlation undetected** | False consensus | Enable diversity penalty |
| **Missing data assumed neutral** | Confidence inflated | Enforce missing data penalty |
| **Single magic number** | No explainability | Require full breakdown |
| **Circular refs undetected** | Artificial reinforcement | Enable circular detection |

---

## 10. Configuration Presets

### Default (Balanced)

```python
ScoringConfig.default()
# Equal weight to authority and confidence
# Moderate reliability/context importance
# Strategy: WEIGHTED_MEAN
```

### Conservative

```python
ScoringConfig.conservative()
# Higher confidence weight
# Strategy: HARMONIC_MEAN (penalizes low scores)
# Use for safety-critical decisions
```

### Authority-Driven

```python
ScoringConfig.authority_driven()
# 50% weight to authority
# Strategy: WEIGHTED_MEAN
# Use when structural hierarchy is paramount
```

---

## 11. API Usage

```python
from weight_calculator import WeightCalculationEngine, calculate_weights
from weight_models import EntityInputData, ScoringConfig

# Create inputs
entities = [
    EntityInputData(
        entity_id="rule_1",
        entity_type="rule",
        conflict_id="CONF-123",
        authority_level=9,
        declared_confidence=0.9,
        # ...
    ),
    EntityInputData(
        entity_id="agent_fraud",
        entity_type="agent",
        conflict_id="CONF-123",
        authority_level=6,
        declared_confidence=0.75,
        # ...
    ),
]

# Calculate weights
weighted_conflict = calculate_weights(
    conflict_id="CONF-123",
    conflict_type="RULE_CONTRADICTION",
    entities=tuple(entities)
)

# Analyze results
print(f"Clear leader: {weighted_conflict.has_clear_leader}")
print(f"Weight spread: {weighted_conflict.weight_spread}")

for entity in weighted_conflict.entities_by_weight():
    print(f"{entity.entity_id}: {entity.composite_weight:.3f}")
    print(f"  Effective: {entity.effective_weight:.3f}")
    print(f"  Breakdown: {entity.weight_breakdown.to_dict()}")
```

---

*This document defines the scoring layer. It does NOT resolve conflicts — that is handled separately.*
