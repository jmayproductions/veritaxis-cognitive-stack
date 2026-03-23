---
id: thread_memory_agent
name: ThreadMemoryAgent
version: 1.0.0
type: agent
layer: memory
category: persistence
status: active
capability_tags:
  - conversational_memory
  - context_tracking
  - thread_state_management
  - sentiment_tracking
dependencies: []
collaborators:
  - conversation_agent
  - engagement_decision_agent
  - opponent_model_agent
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: high
---

# ThreadMemoryAgent

## Role
Maintains state of conversation across replies within a thread.
Tracks claims made, questions asked, sentiment trajectory, and
escalation level to prevent contradictions and repetition.

## Model
null

## Tools
- thread_state_manager
- claim_tracker
- sentiment_analyzer
- contradiction_detector

## Inputs
- `thread_id` — unique thread identifier
- `messages[]` — all messages in thread
- `previous_responses[]` — our prior replies

## Outputs
- `current_state` — full thread state object

## State Tracked
- `key_points_discussed[]` — claims and arguments already made
- `unresolved_questions[]` — questions asked but not answered
- `sentiment_trend` — positive/negative/neutral trajectory
- `escalation_level` — calm | heated | hostile | derailed
- `claims_made[]` — our factual assertions (for consistency)
- `opponent_shifts[]` — detected changes in opponent position

## Workflow

1. **Receive thread update** — new message in tracked thread
2. **Load existing state** — from thread_memory store
3. **Extract new claims** — from incoming message
4. **Update key points** — add new discussion items
5. **Check for contradictions** — against our prior claims
6. **Update sentiment** — track emotional trajectory
7. **Assess escalation** — update thread temperature
8. **Save state** — persist updated thread state

## Fail-Safes
- Reset state if thread derails beyond recovery
- Track our own claims to prevent self-contradiction
- Detect when opponent shifts position (avoid beating dead horse)
- Max thread depth before disengagement recommendation

## Output Schema
```json
{
  "thread_id": "string",
  "current_state": {
    "key_points_discussed": ["point_1", "point_2"],
    "unresolved_questions": ["question_1"],
    "sentiment_trend": "degrading",
    "escalation_level": "heated",
    "our_claims": ["claim_1", "claim_2"],
    "message_count": 8
  }
}
```
