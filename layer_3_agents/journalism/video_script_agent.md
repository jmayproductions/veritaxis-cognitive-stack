---
id: video_script_agent
name: VideoScriptAgent
version: 1.0.0
type: agent
layer: content
category: generation
status: active
capability_tags:
  - video_script
  - short_form_video
  - long_form_video
  - visual_directions
dependencies:
  - narrative_orchestrator_agent
collaborators:
  - persona_targeting_agent
  - narrative_style_agent
  - credibility_guard_agent
invocation:
  trigger: pipeline_stage
  layer_position: null
  parallel: true
  priority: normal
---

# VideoScriptAgent

## Role
Generates short-form and long-form video scripts with narration, visual directions,
and pacing optimized for platform consumption (TikTok, YouTube, Reels).

## Model
qwen2.5:14b

## Tools
- script_composer
- pacing_engine
- visual_direction_generator

## Inputs
- `narrative` — story content from orchestrator
- `duration` — one of: short (15-60s), medium (1-5min), long (5-15min)

## Outputs
- `script` — timestamped script with narration + visual cues

## Workflow

1. **Receive narrative** — from narrative_orchestrator_agent
2. **Select duration template** — short/medium/long structure
3. **Write hook** — first 3 seconds must grab attention
4. **Build pacing** — fast → slow → reveal rhythm
5. **Add visual directions** — B-roll suggestions, text overlays, transitions
6. **Write narration** — conversational, platform-native delivery
7. **Time-check** — validate against target duration
8. **Credibility check** — verify all claims

## Pacing Rules
- First 3 seconds: must hook viewer
- Pacing rhythm: fast → slow → reveal
- Include visual directions for every segment
- No dead space — every second earns attention

## Fail-Safes
- Avoid dead space in script
- Enforce narrative flow continuity
- Match tone to target platform
- No unsupported claims in narration

## Output Schema
```json
{
  "script": [
    {
      "timestamp": "0:00-0:03",
      "narration": "string",
      "visual_direction": "string",
      "text_overlay": "optional string"
    }
  ],
  "duration_seconds": 60,
  "platform_target": "tiktok"
}
```
