---
id: headline_variation_agent
name: HeadlineVariationAgent
version: 1.0.0
type: agent
layer: content
category: generation
status: active
capability_tags:
  - headline_generation
  - ab_testing
  - title_optimization
dependencies:
  - narrative_orchestrator_agent
collaborators:
  - longform_expose_agent
  - credibility_guard_agent
invocation:
  trigger: pipeline_stage
  layer_position: null
  parallel: true
  priority: normal
---

# HeadlineVariationAgent

## Role
Generates multiple headline options across emotional, neutral, and provocative
registers for A/B testing and platform optimization.

## Model
qwen2.5:14b

## Tools
- headline_composer
- tone_classifier
- click_predictor

## Inputs
- `story_core` — central finding/thesis of the investigation

## Outputs
- `headlines[]` — array of headline variants with tone tags

## Workflow

1. **Receive story core** — central thesis
2. **Generate emotional variant** — urgency/impact framing
3. **Generate neutral variant** — factual/objective framing
4. **Generate provocative variant** — curiosity/controversy framing
5. **Generate data-driven variant** — stat-led framing
6. **Score each variant** — predicted engagement
7. **Validate accuracy** — no misinformation framing allowed

## Fail-Safes
- Avoid misinformation framing
- No clickbait that contradicts the story
- Each variant must be factually defensible
- Include at least 3 distinct tonal variants

## Output Schema
```json
{
  "headlines": [
    {
      "text": "string",
      "tone": "emotional | neutral | provocative | data_driven",
      "predicted_engagement": 0.82,
      "word_count": 8
    }
  ]
}
```
