---
id: feedback_loop_agent
name: FeedbackLoopAgent
version: 1.0.0
type: agent
layer: scoring
category: monitoring
status: active
capability_tags:
  - performance_tracking
  - adaptive_learning
  - model_adjustment
  - engagement_analysis
dependencies:
  - distribution_strategy_agent
collaborators:
  - signal_weighting_agent
  - narrative_orchestrator_agent
  - persona_targeting_agent
invocation:
  trigger: event_driven
  layer_position: null
  parallel: false
  priority: high
---

# FeedbackLoopAgent

## Role
Tracks real-world performance of published content and updates scoring,
weighting, and strategy models. Turns the journalism pipeline from static
to adaptive by learning what actually resonates.

## Model
qwen2.5:14b

## Tools
- engagement_tracker
- prediction_comparator
- weight_adjuster
- anomaly_detector

## Inputs
- `published_content[]` — content with predicted scores (signal, virality, credibility)
- `engagement_metrics[]` — views, likes, shares, comments, saves, watch_time, CTR
- `audience_data` — demographics, location, active times
- `platform_algorithms` — known platform behavior patterns

## Outputs
- `performance_score` (0-100)
- `prediction_accuracy_score` (0-100)
- `adjustment_recommendations[]`
- `updated_weights` — new scoring model weights
- `strategy_updates` — format and timing recommendations

## Performance Model
```
engagement_score =
  (0.25 * normalized_views) +
  (0.20 * normalized_likes) +
  (0.20 * normalized_shares) +
  (0.15 * normalized_comments) +
  (0.10 * normalized_saves) +
  (0.10 * retention_score)
```

## Prediction Accuracy
```
prediction_accuracy = 100 - abs(predicted_virality - actual_engagement)
```
- < 60: poor prediction → trigger weight adjustment
- 60-80: moderate
- > 80: strong alignment

## Learning Mechanisms
- **Weight adjustment**: shift weights toward high-performing features (max ±0.05 per cycle)
- **Reinforcement signal**: `(engagement * 0.7) + (credibility * 0.3)` — balances virality with truth
- **Format tracking**: per-format average scores → dynamically adjust recommended_formats
- **Audience adaptation**: detect resonant topics, optimal posting times, preferred formats

## Anomaly Detection
- Sudden engagement spikes (possible virality vs. bot activity)
- Sudden drops (shadowban or audience mismatch)
- Bot-like engagement patterns → exclude from learning data

## Fail-Safes
- Limit weight changes per cycle (max ±0.05) — prevent overfitting
- Credibility weight floor: never below 0.20
- Exclude anomalous engagement from learning data
- Drift detection: if performance declines over 3 cycles → revert to stable weights
- Human review trigger: if model shifts >20% in behavior

## Integration Points
Updates flow to:
- `signal_weighting_agent` — scoring weights
- `narrative_orchestrator_agent` — format preferences
- `distribution_strategy_agent` — timing + platform strategy

## Output Schema
```json
{
  "performance_score": 74,
  "prediction_accuracy": 68,
  "adjustments": [
    {
      "parameter": "emotional_intensity_weight",
      "change": "+0.03",
      "reason": "strong correlation with shares"
    }
  ],
  "format_rankings": {
    "tweet_thread": 82,
    "carousel": 75,
    "video": 71,
    "article": 65
  }
}
```
