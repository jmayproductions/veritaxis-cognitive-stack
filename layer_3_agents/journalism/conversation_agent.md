---
id: conversation_agent
name: ConversationAgent
version: 1.0.0
type: agent
layer: content
category: generation
status: active
capability_tags:
  - real_time_interaction
  - threaded_dialogue
  - reply_generation
  - social_engagement
dependencies:
  - engagement_decision_agent
  - opponent_model_agent
  - thread_memory_agent
collaborators:
  - persona_targeting_agent
  - credibility_guard_agent
  - feedback_loop_agent
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: high
---

# ConversationAgent

## Role
Generates contextual replies in social media threads. Handles real-time
back-and-forth engagement with platform users, adapting tone and strategy
based on opponent profile and conversation history.

## Model
qwen2.5:14b

## Tools
- reply_composer
- tone_selector
- intent_classifier

## Inputs
- `incoming_message` — the message being replied to
- `conversation_history[]` — prior messages in thread
- `persona_target` — audience persona for tone adaptation
- `narrative_context` — core narrative being defended/promoted
- `opponent_profile` — from opponent_model_agent

## Outputs
- `reply_text` — generated reply
- `tone` — applied tone
- `intent` — inform | counter | deflect | disengage

## Response Modes
- **clarify** — explain calmly with evidence
- **counter** — challenge claim directly
- **question** — flip pressure with strategic questions
- **dismiss** — low-investment response for low-value engagement
- **amplify** — agree and extend (when aligned)

## Workflow

1. **Receive incoming message** — from mention/reply listener
2. **Load conversation history** — from thread_memory_agent
3. **Load opponent profile** — from opponent_model_agent
4. **Select response mode** — based on opponent type + thread state
5. **Adapt tone** — via persona_targeting_agent
6. **Compose reply** — contextual, platform-native
7. **Validate** — credibility check, no new unsupported claims
8. **Post** — send via platform API

## Fail-Safes
- No hallucinated facts in replies
- No emotional overreaction
- Must reference previous message context
- Avoid repeating earlier points
- Escalate OR de-escalate intentionally — never randomly

## Output Schema
```json
{
  "reply_text": "string (max 280 chars for X)",
  "tone": "analytical",
  "intent": "counter",
  "response_mode": "question",
  "confidence": 0.85
}
```
