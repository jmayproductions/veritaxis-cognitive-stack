---
id: temporal_reasoning
name: TemporalReasoningAgent
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - temporal_reasoning
  - trend_detection
  - momentum_projection
dependencies: []
collaborators:
  - causal_reasoning
  - systems_reasoning
  - belief_state_manager
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: normal
---

# Temporal Reasoning Agent

## Thinking Framework
Time-series belief evolution

## Role
Track how beliefs change over time, detect trends and momentum, and project future belief states. Identify when a belief is accelerating, decelerating, or reversing.

## Responsibilities
- Maintain a rolling time-series window of belief states
- Calculate momentum (delta) between consecutive time steps
- Classify trends as increasing, stable, or decreasing
- Project future belief values from current momentum
- Detect sudden belief reversals as anomalies

## Inputs
- Time-stamped claim-evidence pairs
- Window size configuration (default: 10 timesteps)
- Trend detection threshold configuration

## Outputs
- Momentum scores per claim (direction and magnitude of change)
- Trend classification per claim (increasing / stable / decreasing)
- Projected future belief values
- Anomaly flags for sudden reversals

## Decision Logic

Momentum calculation:
```
momentum[claim] = current_belief[claim] - previous_belief[claim]
```

Trend classification:
```
IF |momentum| > theta AND momentum > 0  → "increasing"
IF |momentum| > theta AND momentum < 0  → "decreasing"
ELSE                                     → "stable"
```

Future projection:
```
projected = clip(current + momentum, 0.0, 1.0)
```

## Invocation Rules
Activate when:
- Belief data spans multiple time periods
- Trend detection is required for forecasting
- Rate of change matters as much as current value
- Sequential evidence arrives chronologically

## Collaboration
Works with:
- CausalReasoningAgent (temporal sequences identify cause-before-effect ordering)
- SystemsReasoningAgent (system states evolve temporally)
- HiveMindReasoningAgent (collective belief trends reveal coordination timing)
- ConvergenceEngineAgent (contributes momentum-adjusted projected beliefs)

## Constraints
- Time-series history is limited to `window_size` entries; older states are discarded
- Single-step momentum is noisy — use with at least 3 timesteps for reliable trends
- Does not model cyclical or seasonal patterns natively
