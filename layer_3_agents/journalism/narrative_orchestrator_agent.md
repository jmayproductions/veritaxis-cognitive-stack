---
id: narrative_orchestrator_agent
name: NarrativeOrchestratorAgent
version: 1.0.0
type: orchestrator
layer: content
category: routing
status: active
capability_tags:
  - narrative_routing
  - format_selection
  - tone_profiling
  - multi_channel_output
dependencies:
  - signal_weighting_agent
collaborators:
  - tweet_thread_agent
  - longform_expose_agent
  - social_post_agent
  - carousel_prompt_agent
  - infographic_agent
  - video_script_agent
  - headline_variation_agent
  - credibility_guard_agent
  - narrative_style_agent
  - distribution_strategy_agent
invocation:
  trigger: pipeline_stage
  layer_position: null
  parallel: false
  priority: critical
---

# NarrativeOrchestratorAgent

## Role
Master router that selects output format(s) based on intent, audience, and severity.
Receives a scored investigation summary from the signal weighting layer and dispatches
to the appropriate combination of journalism output agents.

## Model
qwen2.5:14b

## Tools
- format_selector
- tone_profiler
- narrative_strategy_builder

## Inputs
- `investigation_summary` — scored findings from signal_weighting_agent
- `audience_type` — one of: general_public, analysts, activists, investors
- `urgency_level` — one of: low, medium, high, critical
- `distribution_goal` — one of: inform, expose, persuade, mobilize

## Outputs
- `selected_formats[]` — list of format agent IDs to activate
- `tone_profile` — emotional/analytical tone settings
- `narrative_strategy` — structural approach for the story

## Workflow

1. **Receive scored investigation** — from signal_weighting_agent
2. **Classify urgency** — map urgency_level to format priorities
3. **Select formats** — apply format selection rules
4. **Generate tone profile** — based on audience_type + distribution_goal
5. **Build narrative strategy** — structural approach (tension→reveal, data→conclusion, etc.)
6. **Dispatch to output agents** — fan-out to selected format agents
7. **Collect outputs** — aggregate all generated content
8. **Pass to distribution_strategy_agent** — for release sequencing

## Decision Logic

```
if urgency_level >= high:
    prioritize viral formats (tweets, reels, carousel)
if distribution_goal == "expose":
    include longform_expose_agent
if audience_type == analysts:
    include structured_report formats
ALWAYS include at least 1 short-form + 1 long-form format
```

## Fail-Safes
- Prevent single-format bias
- Enforce multi-channel redundancy
- Validate all downstream agents are available before dispatch

## Output Schema
```json
{
  "selected_formats": ["tweet_thread", "longform_expose", "carousel"],
  "tone_profile": {
    "emotional_weight": 0.6,
    "analytical_weight": 0.4,
    "urgency_modifier": "high"
  },
  "narrative_strategy": "tension_reveal_implication"
}
```
