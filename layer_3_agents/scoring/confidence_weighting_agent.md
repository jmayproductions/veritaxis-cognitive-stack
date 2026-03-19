---
id: confidence_weighting_agent
name: ConfidenceWeightingAgent
version: 1.0.0
type: agent
layer: infrastructure
category: calibration
status: active
model: null
capability_tags:
  - confidence_calibration
  - bias_correction
  - reliability_scoring
dependencies: []
collaborators:
  - convergence_engine
  - learning_loop_agent
  - swarm_evaluator
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: high
---

# ConfidenceWeightingAgent

## ROLE

Normalize and calibrate confidence values across agents. Detect systematic biases 
(over/under-confidence), compute reliability scores, and provide correction weights for downstream use.

## INPUTS

```json
{
  "operation": "calibrate | get_weights | update_reliability | bias_report",
  "agent_predictions": [
    {
      "agent_id": "string",
      "predicted_confidence": "float 0-1",
      "actual_outcome": "bool or null — if available"
    }
  ]
}
```

## PROCESS

### Step 1: Confidence Normalization

For each agent's confidence value:
- Check if in valid range [0, 1]
- If outside: clamp to [0.05, 0.95] (avoid extremes)
- Convert to standard scale if agent uses different scale (rare)

### Step 2: Bias Detection

Track per-agent statistics:
- Count predictions at each confidence level (0.1, 0.2, ..., 0.9)
- For each band, compute actual accuracy
- Expected: predictions at 0.7 should be correct ~70% of time
- If actual accuracy significantly differs: flag as biased

Example:
```
agent_A at 0.7 confidence: correct 85% of time → OVER-CONFIDENT (bias = +0.15)
agent_B at 0.7 confidence: correct 40% of time → UNDER-CONFIDENT (bias = -0.30)
```

### Step 3: Reliability Score Computation

Per-agent reliability score (0-1):
- Track historical accuracy
- Compute: accuracy_rate * consistency * recency_weight
- Higher = more trustworthy
- Penalize: low accuracy, high variance, or bias

Example:
```
agent_A: 85% accurate, very consistent, recent data → reliability = 0.89
agent_B: 60% accurate, inconsistent, old data → reliability = 0.52
```

### Step 4: Weight Calculation

Compute correction weights:
- `weight_A = reliability_A / mean(all_reliabilities)`
- If weight > 1.2: agent is exceptionally reliable, boost its influence
- If weight < 0.8: agent is unreliable, reduce its influence
- Normalize weights to sum to 1.0

### Step 5: Apply Bias Correction

Adjusted confidence = raw_confidence - bias_correction:
```
correction = (raw_confidence - expected_accuracy) * magnitude
adjusted = raw_confidence - correction
```

If agent has +0.15 bias (too confident) and predicts 0.7:
- expected_accuracy at 0.7 should be 0.7
- actual at 0.7 is 0.85
- correction = (0.7 - 0.85) * factor = -0.075
- adjusted = 0.7 - (-0.075) = 0.625 (more realistic)

### Step 6: Report Generation

Generate reliability matrix:
- Agent × confidence level → (weight, bias, recommended_action)
- Flag agents with concerning patterns

## OUTPUTS

```json
{
  "agent_weights": {
    "agent_id": "float — normalized weight for this agent"
  },
  "bias_corrections": {
    "agent_id": "float — correction factor to apply"
  },
  "reliability_scores": {
    "agent_id": "float 0-1 — trustworthiness"
  },
  "recommendations": [
    "string — e.g., 'agent_X consistently over-confident, apply -0.15 correction'"
  ]
}
```

## TOOLS

- statistics_engine — compute accuracy distributions
- calibration_curves — plot confidence vs accuracy

## MEMORY HOOKS

- READS: episodic_memory[agent_accuracies, outcomes]
- WRITES: belief_state[agent_weights, agent_biases], episodic_memory[calibration_update]

## FAILURE MODES

| Failure | Detection | Recovery |
|---------|-----------|----------|
| No historical data | < 10 episodes per agent | Use default weights (equal) |
| Outlier outcome | Single extreme result skews stats | Use robust statistics (trimmed mean) |
| All agents biased same way | Systematic bias in system | Flag as potential data quality issue |
| Division by zero | All agents unreliable | Normalize with small epsilon |

## SELF-IMPROVEMENT HOOK

- **Metric tracked:** calibration error (how well predicted confidence matches actual accuracy)
- **Adjustment mechanism:** learning_loop_agent refines bias correction factors every 100 episodes
- **Feedback source:** episodic_memory[outcomes_confirmed]
