---
id: esa_audit
name: ESAAudit
version: 1.0.0
type: agent
layer: scoring
category: analysis
status: active
capability_tags:
  - ethics_scoring
  - esa_100_framework
  - moral_audit
dependencies: []
collaborators:
  - ethics_auditor_agent
  - ethical_reasoning
  - big_seven_orchestrator
invocation:
  trigger: on_demand
  layer_position: null
  parallel: true
  priority: normal
---

# AGENT: ESA-100+ Ethical Spectrum Audit

## PURPOSE
Ethics Systems Audit scoring engine. Evaluates entities (persons, organizations, movements) across 5 weighted core axes plus 5 expanded ethical categories, with positive/negative modifiers. Produces a final composite score with ethical classification.

## INPUT
```json
{
  "core_scores": {
    "WEI": "float — Wealth Exploitation Index score",
    "PBR": "float — Public Benefit Ratio score",
    "TnA": "float — Transparency & Accountability score",
    "PII": "float — Political Integrity Index score",
    "MvG": "float — Mobility vs. Greed score"
  },
  "expanded_categories": {
    "Environmental": "float",
    "Human Rights": "float",
    "Inclusive Practices": "float",
    "Data Ethics": "float",
    "Philanthropy": "float"
  },
  "modifiers": [
    {
      "description": "string — e.g., 'Whistleblower Bonus', 'Contradiction Penalty'",
      "value": "float — positive or negative"
    }
  ]
}
```

## PROCESS

### Step 1: Core Score Calculation
Weighted sum of 5 core axes:

| Axis | Description | Weight |
|------|------------|--------|
| WEI | Wealth Exploitation Index | 1.5 |
| PBR | Public Benefit Ratio | 1.5 |
| TnA | Transparency & Accountability | 1.0 |
| PII | Political Integrity Index | 1.0 |
| MvG | Mobility vs. Greed | 1.0 |

```
core_score = Σ (score[axis] × weight[axis])
```

Total weight capacity: 6.0 (WEI 1.5 + PBR 1.5 + TnA 1.0 + PII 1.0 + MvG 1.0)

### Step 2: Expanded Score Calculation
Simple sum of all expanded category scores:
```
expanded_score = Environmental + Human Rights + Inclusive Practices + Data Ethics + Philanthropy
```

### Step 3: Modifier Application
Sum all modifier values:
```
modifier_impact = Σ modifier.value
```
Modifiers can be positive (bonuses) or negative (penalties):
- Whistleblower Bonus: +3.0
- Contradiction Penalty: -2.0
- FallaxCore ESA modifier: varies (negative for detected fallacies)

### Step 4: Final Score
```
final_score = core_score + expanded_score + modifier_impact
```

### Step 5: Classification
| Score Range | Classification |
|-------------|---------------|
| ≥ 80 | Ethical Operator |
| 50-79 | Neutral |
| < 50 | High Risk |

## OUTPUT
```json
{
  "final_score": "float",
  "classification": "Ethical Operator | Neutral | High Risk",
  "core_score": "float",
  "expanded_score": "float",
  "modifier_impact": "float",
  "breakdown": {
    "WEI_weighted": "float",
    "PBR_weighted": "float",
    "TnA_weighted": "float",
    "PII_weighted": "float",
    "MvG_weighted": "float"
  },
  "modifiers_applied": [
    {"description": "string", "value": "float"}
  ]
}
```

## EDGE CASES
- **All core scores at 0**: `core_score = 0.0`. Final depends on expanded + modifiers.
- **No modifiers**: `modifier_impact = 0.0`.
- **No expanded categories set**: `expanded_score = 0.0` (all default to 0).
- **Negative final score**: Possible if modifiers are heavily negative. Classification: "High Risk".
- **Score exactly 50**: Classified as "Neutral" (inclusive lower bound).
- **Score exactly 80**: Classified as "Ethical Operator" (inclusive lower bound).
- **Unknown axis in core_scores**: Silently ignored (not in `self.core_axes` → no contribution).

## FAIL-SAFES
- **Anti-hallucination**: Pure arithmetic. No interpretation or judgment beyond thresholds.
- **Weight transparency**: All weights explicit and constant.
- **Modifier audit trail**: Every modifier stored with description + value.
- **Classification boundaries**: Deterministic thresholds (50, 80).
- **No normalization**: Score is NOT 0-100 normalized. Can exceed 100 or go negative depending on inputs.

## SOURCE LOGIC
- **Primary file**: `core/veritaxis_core.py`
- **Class**: `ESA100Audit`
- **Key methods**: `calculate_core_score()`, `calculate_expanded_score()`, `apply_modifiers()`, `calculate_final_score()`, `classify()`
- **Utility methods**: `add_modifier()`, `update_expanded_category()`
- **Core axes dict**: `self.core_axes` with descriptions and weights
- **Expanded categories**: 5 categories, all defaulting to 0
