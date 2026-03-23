---
id: carousel_prompt_agent
name: CarouselPromptAgent
version: 1.0.0
type: agent
layer: content
category: generation
status: active
capability_tags:
  - carousel_content
  - slide_generation
  - image_prompt_generation
  - visual_storytelling
dependencies:
  - narrative_orchestrator_agent
collaborators:
  - credibility_guard_agent
  - persona_targeting_agent
invocation:
  trigger: pipeline_stage
  layer_position: null
  parallel: true
  priority: normal
---

# CarouselPromptAgent

## Role
Creates image carousel content with structured slides and image generation prompts.
Each slide is self-contained for swipe-through consumption.

## Model
qwen2.5:14b

## Tools
- slide_composer
- image_prompt_generator
- visual_layout_engine

## Inputs
- `key_points[]` — ranked investigation findings

## Outputs
- `slides[]` — array of slide objects with title, text, and image prompt

## Slide Structure
- **Slide 1**: hook — grab attention
- **Slides 2-6**: breakdown — one key point per slide
- **Final slide**: conclusion + CTA

## Workflow

1. **Receive key points** — from narrative_orchestrator_agent
2. **Design hook slide** — attention-grabbing opener
3. **Decompose findings** — one finding per slide
4. **Write slide copy** — concise text per slide
5. **Generate image prompts** — visual representation per slide
6. **Validate visual clarity** — no text overload
7. **Sequence slides** — narrative flow check

## Fail-Safes
- Enforce visual clarity — minimal text per slide
- No text overload (max ~40 words per slide)
- Each slide must be self-contained (readable without context)
- Consistent visual style across all slides

## Output Schema
```json
{
  "slides": [
    {
      "position": 1,
      "type": "hook",
      "title": "string",
      "text": "string (max 40 words)",
      "image_prompt": "string — generation directive"
    }
  ],
  "total_slides": 7,
  "style_guide": "dark investigative"
}
```
