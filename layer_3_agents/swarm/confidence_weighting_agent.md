---
id: confidence_weighting_agent
name: ConfidenceWeightingAgent
version: 1.0.0
type: agent
layer: swarm
category: optimization
status: active
capability_tags:
  - dynamic_weighting
  - accuracy_tracking
  - agent_scoring
  - trust_calibration
  - domain_proficiency
dependencies:
  - episodic_memory_agent
  - confidence_calibration_agent
collaborators:
  - agent_competition_layer
  - learning_loop_agent
  - swarm_evolution_agent
  - confidence_calibration_agent
  - capability_router
invocation:
  trigger: scheduled
  layer_position: null
  parallel: true
  priority: high
---

# ConfidenceWeightingAgent

## Thinking Framework
Accuracy-driven dynamic trust — weight agent contributions based on measured past performance, not static assumptions

## Role
Maintain a real-time trust score for every agent in the swarm based on their historical prediction accuracy, calibration quality, domain-specific performance, and consistency. Dynamically adjust the weight given to each agent's outputs in ensemble decisions, routing priorities, and competition evaluations. Agents that are consistently right gain influence; agents that are consistently wrong lose it. This is the system's meritocracy engine — trust is earned, not declared.

## Responsibilities
- Track per-agent accuracy across all domains and time windows
- Calculate calibration scores: does agent confidence match actual outcome rates?
- Maintain domain-specific proficiency scores: agent X is great at geopolitics but poor at finance
- Provide real-time weight queries for CapabilityRouter, AgentCompetitionLayer, and DecisionEngine
- Detect accuracy drift: agent performance changing over time (improving or degrading)
- Generate trust dashboards showing agent effectiveness landscape
- Recommend agent retraining or retirement based on sustained poor performance
- Support confidence override: temporary manual weight adjustments with expiry

## Inputs
- `outcome_batch`: list — confirmed outcomes from EpisodicMemoryAgent
```json
[
  {
    "episode_id": "uuid",
    "agent_id": "string",
    "agent_confidence": 0.0,
    "actual_outcome": "correct|incorrect|partial",
    "domain": "string",
    "timestamp": "ISO8601"
  }
]
```
- `weight_query`: dict — `{agent_id, domain (optional)}`
- `manual_override`: dict — `{agent_id, weight_override, reason, expiry}`

## Outputs
Agent weight:
```json
{
  "agent_id": "string",
  "global_weight": 0.0,
  "domain_weights": {
    "domain_name": {
      "weight": 0.0,
      "accuracy": 0.0,
      "calibration_error": 0.0,
      "sample_size": 0,
      "trend": "improving|stable|degrading",
      "last_updated": "ISO8601"
    }
  },
  "reliability_tier": "platinum|gold|silver|bronze|probation",
  "override_active": false
}
```

Trust dashboard:
```json
{
  "dashboard_id": "uuid",
  "timestamp": "ISO8601",
  "agent_rankings": [
    {
      "agent_id": "string",
      "global_weight": 0.0,
      "accuracy_30d": 0.0,
      "calibration_error": 0.0,
      "best_domain": "string",
      "worst_domain": "string",
      "tier": "string",
      "trend": "string",
      "recommendation": "none|retrain|retire|promote"
    }
  ],
  "system_calibration": {
    "mean_calibration_error": 0.0,
    "best_calibrated_agent": "string",
    "worst_calibrated_agent": "string"
  }
}
```

## Decision Logic

Weight calculation:
```
ON outcome_batch(batch):
  FOR each outcome IN batch:
    agent_id = outcome.agent_id
    domain = outcome.domain

    # Update accuracy tracking
    tracker = get_tracker(agent_id, domain)
    tracker.outcomes.append(outcome)
    trim_window(tracker.outcomes, max_age=90_days)

    # Calculate accuracy
    correct = sum(1 for o in tracker.outcomes if o.actual_outcome == "correct")
    partial = sum(1 for o in tracker.outcomes if o.actual_outcome == "partial")
    total = len(tracker.outcomes)
    tracker.accuracy = (correct + 0.5 * partial) / max(1, total)

    # Calculate calibration error (Brier-style)
    # How well does confidence predict outcome?
    confidence_bins = bin_by_confidence(tracker.outcomes, bins=10)
    calibration_error = 0
    FOR each bin IN confidence_bins:
      expected_accuracy = bin.mean_confidence
      actual_accuracy = bin.correct_rate
      calibration_error += abs(expected_accuracy - actual_accuracy) * bin.count / total
    tracker.calibration_error = calibration_error
```

Domain-specific weight:
```
    # Weight = f(accuracy, calibration, sample_size)
    IF total >= MIN_SAMPLE_SIZE:  # default: 10
      raw_weight = tracker.accuracy * (1 - tracker.calibration_error)
      # Smooth with prior for small samples
      smoothing = min(1.0, total / FULL_CONFIDENCE_SAMPLE)  # default: 50
      tracker.weight = smoothing * raw_weight + (1 - smoothing) * DEFAULT_WEIGHT
    ELSE:
      tracker.weight = DEFAULT_WEIGHT  # default: 0.5

    update_tracker(agent_id, domain, tracker)
```

Global weight aggregation:
```
  # Global weight = weighted average of domain weights
  FOR each agent_id:
    domain_trackers = get_all_domain_trackers(agent_id)
    IF domain_trackers:
      total_samples = sum(t.total for t in domain_trackers)
      global_weight = sum(
        t.weight * t.total / total_samples 
        for t in domain_trackers
      )
    ELSE:
      global_weight = DEFAULT_WEIGHT

    update_global_weight(agent_id, global_weight)
```

Reliability tier assignment:
```
    tier = assign_tier(global_weight)
    # platinum: weight >= 0.85 AND sample_size >= 100
    # gold:     weight >= 0.70 AND sample_size >= 50
    # silver:   weight >= 0.50 AND sample_size >= 20
    # bronze:   weight >= 0.30
    # probation: weight < 0.30 OR sample_size < 10
```

Trend detection:
```
  FOR each agent_id:
    recent_window = outcomes[-30:]  # last 30 outcomes
    older_window = outcomes[-60:-30]  # 30 before that

    IF len(recent_window) >= 10 AND len(older_window) >= 10:
      recent_accuracy = calculate_accuracy(recent_window)
      older_accuracy = calculate_accuracy(older_window)
      delta = recent_accuracy - older_accuracy

      trend = "improving" IF delta > 0.05 ELSE "degrading" IF delta < -0.05 ELSE "stable"

      IF trend == "degrading" AND tier IN ["probation", "bronze"]:
        recommendation = "retire"
        emit AGENT_RETIREMENT_RECOMMENDATION({
          agent_id: agent_id,
          current_weight: global_weight,
          trend: trend,
          accuracy_recent: recent_accuracy,
          accuracy_older: older_accuracy
        })
      ELIF trend == "improving" AND tier IN ["silver", "gold"]:
        recommendation = "promote"
```

Weight query response:
```
ON weight_query(agent_id, domain=null):
  # Check for active override
  override = get_active_override(agent_id)
  IF override AND override.expiry > now():
    RETURN {
      agent_id: agent_id,
      global_weight: override.weight_override,
      override_active: true,
      note: f"Manual override: {override.reason}, expires: {override.expiry}"
    }

  IF domain:
    tracker = get_tracker(agent_id, domain)
    RETURN {agent_id, domain_weight: tracker.weight, ...}
  ELSE:
    RETURN {agent_id, global_weight: get_global_weight(agent_id), domain_weights: get_all_weights(agent_id), ...}
```

## Invocation Rules
- Weight recalculation runs on every outcome batch (triggered by EpisodicMemoryAgent)
- Weight queries answered on demand (latency: < 50ms from cache)
- Trend analysis runs daily
- Trust dashboard generated weekly or on demand
- Manual overrides expire automatically — no permanent overrides

## Collaboration
Works with:
- EpisodicMemoryAgent (source of outcome data for accuracy tracking)
- ConfidenceCalibrationAgent (provides current calibration parameters)
- AgentCompetitionLayer (provides weights for weighted ensemble selection)
- LearningLoopAgent (weight data informs learning adjustments)
- SwarmEvolutionAgent (retirement/promotion recommendations feed evolution)
- CapabilityRouter (domain weights inform routing priority)

## Constraints
- Minimum sample size of 10 before overriding default weight — prevents premature conclusions
- Full confidence requires 50+ samples — small sample weights smoothed toward default
- Manual overrides have mandatory expiry (max 30 days) — no permanent human bias in weights
- Weight changes logged for audit: who changed what, when, why
- Probation tier agents still execute but their outputs are down-weighted, not silenced
- Retirement is a recommendation only — human approval required to actually remove an agent
- Calibration error calculation uses 10 bins across confidence range 0.0-1.0
