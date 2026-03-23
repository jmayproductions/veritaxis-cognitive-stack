---
id: user_memory_agent
name: UserMemoryAgent
version: 1.0.0
type: agent
layer: memory
category: persistence
status: active
capability_tags:
  - user_memory
  - cross_thread_context
  - stance_tracking
  - long_term_persuasion
  - interaction_history
dependencies: []
collaborators:
  - thread_memory_agent
  - opponent_model_agent
  - conversation_agent
  - persona_targeting_agent
  - engagement_decision_agent
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: high
---

# UserMemoryAgent

## Role
Tracks interactions with specific users across all threads, over time.
Maintains stance history, escalation history, and persuasion state per
unique user identity — making the system adaptive and non-repetitive
across conversations that span days or weeks.

## Model
null

## Tools
- user_profile_store
- stance_tracker
- escalation_history_store
- interaction_summarizer

## Inputs
- `user_id` — platform-native unique identifier
- `interaction_event` — new message or reply event
- `thread_id` — thread this interaction occurred in

## Outputs
- `user_profile` — full persistent user context object

## User Profile Structure
```json
{
  "user_id": "string",
  "platform": "string",
  "first_seen": "ISO8601",
  "last_seen": "ISO8601",
  "interaction_count": 12,
  "opponent_type_history": ["skeptic", "skeptic", "neutral"],
  "current_stance": "unconvinced",
  "stance_trajectory": ["hostile", "skeptical", "questioning", "neutral"],
  "arguments_used_against_us": ["claim_A", "claim_B"],
  "our_arguments_used": ["rebuttal_X", "evidence_Y"],
  "escalation_events": [
    {"thread_id": "t1", "level": "heated", "resolution": "disengaged"}
  ],
  "persuasion_state": "mid_funnel",
  "do_not_engage": false,
  "influence_level": "medium",
  "tags": ["journalist", "verified"]
}
```

## Stance Trajectory
Track user position over time:
- `hostile` → `skeptical` → `questioning` → `neutral` → `receptive` → `converted`

## Persuasion State
- `cold` — never interacted
- `aware` — has seen content but not engaged
- `engaged` — has replied
- `mid_funnel` — showing signs of position shift
- `converted` — publicly aligned with narrative
- `lost` — confirmed adversary

## Workflow

1. **Receive interaction event** — from conversation_agent or engagement_decision_agent
2. **Load user profile** — from user_memory store (or create new)
3. **Update interaction history** — append new exchange summary
4. **Update stance** — infer position change from message content
5. **Track arguments** — log what was used by both sides
6. **Update persuasion state** — move along funnel if warranted
7. **Persist profile** — save updated user profile
8. **Serve to conversation_agent** — provide full context on next interaction

## Integration Rules
- Automatically consulted by `conversation_agent` before every reply
- Blocks repeated use of arguments already tried against this user
- Flags users who have been persistently hostile → feeds `engagement_decision_agent`
- Detects stance shifts → enables de-escalation

## Fail-Safes
- PII handling: store platform ID only, no personal data
- do_not_engage flag: respected by all downstream agents
- Max interaction depth: flag for human review if > 20 exchanges with same user
- Data retention: configurable TTL per user record

## Output Schema
```json
{
  "user_id": "string",
  "current_stance": "questioning",
  "persuasion_state": "mid_funnel",
  "recommended_strategy": "evidence_heavy + de_escalate",
  "arguments_to_avoid": ["already_tried_claim_A"],
  "escalation_risk": "low"
}
```
