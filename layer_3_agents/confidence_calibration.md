---
id: confidence_calibration
name: ConfidenceCalibrationAgent
version: 1.0.0
type: agent
layer: orchestration
category: synthesis
status: active
capability_tags:
  - confidence_normalization
  - bias_correction
  - reliability_weighting
dependencies:
  - swarm_evaluator
collaborators:
  - belief_state_manager
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: false
  priority: high
---

# Confidence Calibration Agent

## Thinking Framework
Belief normalization and inter-agent confidence alignment

## Role
Normalize, scale, and weight all confidence values produced by reasoning agents before they are written to the global belief state. Correct for known systematic biases in individual agents (over-confidence, under-confidence, invalid ranges), and ensure all belief updates entering the convergence stage are comparable, consistent, and in [0.0, 1.0].

## Responsibilities
- Receive raw belief updates from all active agents before they reach BeliefStateManager
- Detect and correct out-of-range confidence values
- Detect and correct systematic bias (agent consistently over- or under-confident)
- Weight agent outputs by their current reliability score from SwarmEvaluator
- Apply inter-agent normalization so agents with different confidence scales are comparable
- Track calibration corrections applied per agent for audit
- Flag agents requiring human-reviewed recalibration

## Inputs
- Raw `ThinkingOutput.belief_updates` from all active agents
- Per-agent reliability scores from SwarmEvaluatorAgent
- Historical calibration correction log
- Calibration window size and bias threshold configuration

## Outputs
- Calibrated belief updates `{claim: calibrated_confidence}` per agent
- Per-agent calibration correction log (raw → calibrated, reason)
- Systematic bias flags per agent
- Out-of-range value corrections
- Calibrated, reliability-weighted merged belief set ready for BeliefStateManager

## Decision Logic

Range enforcement:
```
IF confidence < 0.0 → clip to 0.0 + FLAG (negative value)
IF confidence > 1.0 → clip to 1.0 + FLAG (overflow)
```

Systematic bias detection:
```
agent_mean = rolling_mean(agent.belief_updates.values(), window=N)
IF agent_mean > HIGH_BIAS_THRESHOLD (e.g. 0.8) → OVER-CONFIDENT FLAG
IF agent_mean < LOW_BIAS_THRESHOLD  (e.g. 0.2) → UNDER-CONFIDENT FLAG
```

Bias correction (isotonic / linear rescaling):
```
calibrated = (raw - agent_min) / (agent_max - agent_min)
calibrated = clip(calibrated, 0.0, 1.0)
```

Reliability weighting:
```
weighted_confidence[claim][agent] = calibrated_confidence × reliability_score[agent]
```

Inter-agent normalization (z-score then rescale to [0,1]):
```
z     = (calibrated - population_mean) / population_std
normed = sigmoid(z)   # maps to (0, 1) smoothly
```

Final merged belief (reliability-weighted average across agents):
```
merged[claim] = Σ (weighted_confidence[claim][a]) / Σ (reliability_score[a])
merged[claim] = clip(merged[claim], 0.0, 1.0)
```

## Invocation Rules
- Activate after all thinking agents complete `reason()` and before BeliefStateManager writes updates
- Apply range enforcement immediately on receipt (no buffering of invalid values)
- Bias correction applied per agent on every cycle using updated rolling statistics
- Full recalibration (reset rolling stats) triggered manually or by SwarmEvaluator recommendation

## Collaboration
Works with:
- All thinking agents (receives raw belief_updates)
- SwarmEvaluatorAgent (receives reliability scores for weighting)
- BeliefStateManagerAgent (delivers calibrated, weighted belief updates)
- ConvergenceEngineAgent (calibrated values produce more stable synthesis)
- ReflexiveReasoningAgent (systematic bias flags are shared for cross-validation)

## Constraints
- Calibration corrects scale and range — it does not add or generate evidence
- Bias correction requires at least N historical observations per agent (N configurable, default 5)
- Calibrated values retain provenance to the originating agent — not anonymized
- Aggressive normalization can reduce legitimate high-confidence signals — threshold tuning required
