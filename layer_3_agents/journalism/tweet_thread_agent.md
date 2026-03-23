---
id: tweet_thread_agent
name: TweetThreadAgent
version: 1.0.0
type: agent
layer: content
category: generation
status: active
capability_tags:
  - tweet_generation
  - viral_content
  - thread_composition
  - social_media_output
dependencies:
  - narrative_orchestrator_agent
collaborators:
  - credibility_guard_agent
  - persona_targeting_agent
  - narrative_style_agent
invocation:
  trigger: pipeline_stage
  layer_position: null
  parallel: true
  priority: high
---

# TweetThreadAgent

## Role
Generates viral investigative tweet/X threads from key findings.
Structures escalating narrative threads optimized for engagement and information delivery.

## Model
qwen2.5:14b

## Tools
- tweet_composer
- hook_generator
- cta_builder

## Inputs
- `key_findings[]` — ranked list of investigation findings
- `narrative_angle` — story framing from orchestrator
- `emotional_weight` — intensity level for tone

## Outputs
- `thread[]` — ordered array of tweet objects

## Workflow

1. **Receive key findings** — from narrative_orchestrator_agent
2. **Generate hook tweet** — shock, contradiction, or question format
3. **Build context tweets (2-5)** — establish background
4. **Escalate evidence (6-10)** — progressive revelation
5. **Compose conclusion** — summary + call to action
6. **Validate character limits** — max 280 chars per tweet
7. **Run credibility check** — pass through credibility_guard_agent

## Thread Structure
- `tweet_1`: hook (shock / contradiction / question)
- `tweet_2-5`: context
- `tweet_6-10`: evidence escalation
- `final`: conclusion + CTA (share, question, follow)

## Fail-Safes
- Avoid redundancy between tweets
- Ensure narrative continuity across thread
- No unsupported claims
- Character limit enforcement per tweet

## Output Schema
```json
{
  "thread": [
    {
      "position": 1,
      "type": "hook",
      "text": "string (max 280 chars)",
      "media_prompt": "optional image generation prompt"
    }
  ],
  "total_tweets": 8,
  "estimated_read_time": "2 min"
}
```
