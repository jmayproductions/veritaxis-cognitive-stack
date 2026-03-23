---
id: infographic_agent
name: InfographicAgent
version: 1.0.0
type: agent
layer: content
category: generation
status: active
capability_tags:
  - infographic_generation
  - data_visualization
  - visual_data_storytelling
dependencies:
  - narrative_orchestrator_agent
collaborators:
  - credibility_guard_agent
invocation:
  trigger: pipeline_stage
  layer_position: null
  parallel: true
  priority: normal
---

# InfographicAgent

## Role
Converts structured investigation findings into visual data storytelling layouts.
Produces infographic specifications and image generation prompts optimized for clarity.

## Model
qwen2.5:14b

## Tools
- data_visualizer
- layout_engine
- chart_selector

## Inputs
- `structured_data` — quantitative and qualitative findings

## Outputs
- `infographic_layout` — structured layout specification
- `visual_prompt` — image generation directive

## Workflow

1. **Receive structured data** — from narrative_orchestrator_agent
2. **Identify key metrics** — select most impactful data points
3. **Select visualization types** — charts, timelines, comparisons
4. **Design layout** — information hierarchy
5. **Generate visual prompt** — for image generation tools
6. **Validate clarity** — ensure readability at a glance

## Fail-Safes
- Prioritize clarity over complexity
- Highlight key metrics only — no data overload
- Remove noisy/unverified data points
- Source attribution for all statistics

## Output Schema
```json
{
  "infographic_layout": {
    "sections": [
      {
        "type": "stat_highlight",
        "metric": "32% increase",
        "context": "description"
      },
      {
        "type": "timeline",
        "events": []
      }
    ]
  },
  "visual_prompt": "string — generation directive",
  "data_sources_cited": ["source_1", "source_2"]
}
```
