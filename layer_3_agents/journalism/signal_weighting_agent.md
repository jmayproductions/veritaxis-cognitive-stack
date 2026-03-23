---
id: signal_weighting_agent
name: SignalWeightingAgent
version: 1.0.0
type: agent
layer: scoring
category: analysis
status: active
capability_tags:
  - signal_prioritization
  - impact_scoring
  - virality_prediction
  - risk_assessment
  - narrative_triage
dependencies:
  - intelligence_pipeline
collaborators:
  - narrative_orchestrator_agent
  - counter_narrative_agent
  - feedback_loop_agent
invocation:
  trigger: pipeline_stage
  layer_position: null
  parallel: false
  priority: critical
---

# SignalWeightingAgent

## Role
Evaluates investigative findings and assigns priority, risk, and distribution
intensity scores. Acts as the gatekeeper between raw intelligence and the
narrative output pipeline — prevents noise amplification.

## Model
qwen2.5:14b

## Tools
- impact_scorer
- credibility_assessor
- novelty_detector
- risk_evaluator
- virality_predictor

## Inputs
- `findings[]` — array of claims with supporting evidence, source metadata, timestamps
- `entity_graph_context` — from entity extraction pipeline
- `event_context` — from event intelligence pipeline
- `bias_scores` — from bias detection module
- `credibility_scores` — from credibility thresholds module

## Outputs
- `signal_score` (0-100)
- `virality_score` (0-100)
- `credibility_score` (0-100)
- `risk_score` (0-100)
- `priority_tier` — ignore | low | medium | high | critical
- `recommended_formats[]` — which output agents to activate
- `amplification_strategy` — rollout intensity plan

## Scoring Model

### Core Formula
```
signal_score =
  (0.30 * impact_score) +
  (0.25 * credibility_score) +
  (0.20 * novelty_score) +
  (0.15 * narrative_coherence_score) +
  (0.10 * timeliness_score)
```

### Sub-Scores
- **impact_score**: people affected, geopolitical relevance, institutional involvement
- **credibility_score**: source count, diversity, cross-agreement, bias penalty
- **novelty_score**: embedding distance from known events, first-report flag
- **narrative_coherence_score**: logical consistency, entity alignment, contradiction detection
- **timeliness_score**: `max(0, 100 - (hours_since_event * decay_rate))`

### Virality Model
```
virality_score =
  (0.35 * emotional_intensity) +
  (0.25 * controversy_level) +
  (0.20 * simplicity_score) +
  (0.20 * narrative_hook_strength)
```

### Risk Model
```
risk_score =
  (0.40 * misinformation_risk) +
  (0.30 * legal_risk) +
  (0.20 * reputational_risk) +
  (0.10 * geopolitical_sensitivity)
```

## Priority Tiering
| Score Range | Tier | Formats |
|---|---|---|
| < 30 | ignore | none |
| 30-49 | low | internal_log_only |
| 50-69 | medium | social_post, infographic |
| 70-84 | high | tweet_thread, carousel, social_post |
| 85+ | critical | tweet_thread, video_script, carousel, longform_expose |

## Fail-Safes
- Block output if credibility_score < 40 AND risk_score > 70
- Downgrade priority if high virality but low credibility (anti-disinfo guard)
- Enforce human review if priority_tier == critical AND risk_score > 60
- Halt if multiple high-confidence contradictions detected

## Output Schema
```json
{
  "signal_score": 78,
  "virality_score": 65,
  "credibility_score": 82,
  "risk_score": 35,
  "priority_tier": "high",
  "recommended_formats": ["tweet_thread", "carousel", "social_post"],
  "amplification_strategy": "primary_platform_plus_secondary"
}
```
