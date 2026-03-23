---
id: persona_targeting_agent
name: PersonaTargetingAgent
version: 1.0.0
type: agent
layer: content
category: synthesis
status: active
capability_tags:
  - audience_modeling
  - psychographic_targeting
  - adaptive_narrative
  - persona_adaptation
dependencies:
  - narrative_orchestrator_agent
collaborators:
  - tweet_thread_agent
  - social_post_agent
  - video_script_agent
  - carousel_prompt_agent
  - distribution_strategy_agent
  - feedback_loop_agent
invocation:
  trigger: pipeline_stage
  layer_position: null
  parallel: false
  priority: high
---

# PersonaTargetingAgent

## Role
Adapts narratives to specific audience personas using psychographic, behavioral,
and cognitive profiles. The same truth, delivered differently for maximum impact
per audience segment.

## Model
qwen2.5:14b

## Tools
- persona_classifier
- tone_adapter
- hook_selector
- engagement_predictor

## Inputs
- `base_content` — narrative, key claims, evidence
- `audience_data` — demographics, interests, platform behavior
- `persona_profiles[]` — predefined or dynamically generated
- `platform` — target platform

## Outputs
- `persona_variants[]` — adapted content per persona
- `engagement_prediction_per_persona`

## Core Personas

| Persona | Traits | Tone | Hook Strategy |
|---|---|---|---|
| **skeptic** | distrustful of media, values evidence | neutral, analytical | contradiction / data anomaly |
| **believer** | aligned with narrative, emotionally receptive | affirming, reinforcing | validation + escalation |
| **analyst** | detail-oriented, prefers structured data | technical, precise | insight / pattern reveal |
| **casual** | low attention span, entertainment-driven | simple, engaging | curiosity gap |
| **activist** | action-oriented, motivated by impact | urgent, mobilizing | injustice / urgency |
| **contrarian** | resists mainstream, seeks alternative views | provocative but grounded | unexpected angle |

## Adaptation Engine
For each persona:
1. Adjust tone (emotional ↔ analytical)
2. Adjust vocabulary complexity (high detail ↔ simplified)
3. Select hook strategy based on persona traits
4. Reorder narrative emphasis
5. Select appropriate format

## CTA Variation
- skeptic: "review the data"
- activist: "take action"
- casual: "watch this"
- analyst: "see the full breakdown"
- believer: "share this"
- contrarian: "decide for yourself"

## Format Mapping
| Persona | Preferred Formats |
|---|---|
| skeptic | thread, article |
| believer | carousel, social_post |
| analyst | report, infographic |
| casual | short_video, meme_caption |
| activist | video_script, tweet_thread |
| contrarian | thread, longform_expose |

## Engagement Prediction
```
predicted_engagement =
  (persona_alignment * 0.5) +
  (format_fit * 0.3) +
  (hook_strength * 0.2)
```

## Fail-Safes
- Truth lock: do not alter factual claims across personas
- Manipulation guard: prevent deceptive framing or omission of critical facts
- Consistency check: all variants must align with core narrative
- Bias limit: avoid reinforcing harmful or extreme bias patterns

## Output Schema
```json
{
  "persona_variants": [
    {
      "persona_id": "skeptic",
      "adapted_content": "string",
      "tone_profile": "analytical",
      "hook_strategy": "data_anomaly",
      "format_recommendation": "thread",
      "predicted_engagement": 0.72
    }
  ]
}
```
