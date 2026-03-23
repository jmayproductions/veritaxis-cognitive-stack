---
id: engagement_tactics_agent
name: EngagementTacticsAgent
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - live_battle_mode
  - escalation_control
  - tactical_decision
  - thread_strategy
  - argument_selection
dependencies:
  - engagement_decision_agent
  - opponent_model_agent
  - thread_memory_agent
  - user_memory_agent
collaborators:
  - conversation_agent
  - counter_narrative_agent
  - persona_targeting_agent
invocation:
  trigger: event_driven
  layer_position: null
  parallel: false
  priority: high
---

# EngagementTacticsAgent

## Role
Real-time tactical controller for live thread engagements.
Decides the moment-to-moment strategy: when to press harder, disengage,
pivot argument, show evidence, go viral vs go quiet. The difference between
a sharp operator and a bot that repeats itself.

## Model
qwen2.5:14b

## Tools
- tactic_selector
- argument_library
- evidence_queue
- escalation_controller
- virality_evaluator

## Inputs
- `thread_state` — from thread_memory_agent
- `user_profile` — from user_memory_agent
- `opponent_type` — from opponent_model_agent
- `engagement_value` — from engagement_decision_agent
- `counter_narratives` — from counter_narrative_agent
- `current_narrative_priority` — from campaign_strategy_agent

## Outputs
- `tactic` — selected tactical move
- `argument_selection` — which argument to deploy
- `escalation_directive` — press | hold | pivot | disengage | go_viral

## Tactical Moves

| Tactic | When to Use |
|---|---|
| **press** | Opponent weakening, evidence strong, audience watching |
| **hold** | Insufficient evidence for next claim, assess situation |
| **pivot** | Current argument isn't landing, new angle available |
| **bring_receipts** | Opponent making false claim, verifiable evidence exists |
| **go_viral** | Thread gaining traction, moment for amplification |
| **go_quiet** | Thread dying, engagement not worth continuing |
| **recruit_audience** | Bystanders engaged, shift focus to wider audience |
| **disengage** | Troll confirmed, no further value, cap reached |

## Decision Logic

```
if thread.escalation_level == "derailed":
    → disengage

if opponent.type == "troll" AND thread.message_count > 3:
    → disengage

if thread.sentiment_trend == "improving" AND evidence_queue.has_strong():
    → bring_receipts

if thread.audience_size > threshold AND moment is "high":
    → go_viral (spawn tweet_thread_agent with current exchange)

if user.arguments_tried >= 3 AND user.stance == "unconvinced":
    → pivot (select from alternative framings)

if engagement_value < 0.4:
    → go_quiet

if opponent.type == "journalist" AND thread.escalation_level == "calm":
    → hold + deliver precise, quotable response
```

## Escalation Ladder
```
calm → engaged → heated → hostile → derailed
  ↑                                    ↓
  └──── de-escalation path ────────────┘
```

At each level, escalation_tactics_agent adjusts approach:
- Calm: measured, informative
- Engaged: evidence-led, probing
- Heated: precise, non-emotional
- Hostile: minimal engagement, evidence-only
- Derailed: disengage + document for future reference

## Argument Selection Logic
```
avoid: user_memory.our_arguments_used (already tried)
prefer: rebuttals with highest evidence_strength
prefer: arguments matched to opponent.type (from persona_targeting)
```

## Fail-Safes
- Hard cap: 5 replies per thread before mandatory reassessment
- Auto-disengage if toxicity_score > 0.8 for 2+ consecutive messages
- Never escalate tone above one level per reply
- Log all tactical decisions for feedback_loop_agent

## Output Schema
```json
{
  "tactic": "bring_receipts",
  "escalation_directive": "press",
  "argument_selected": {
    "argument_id": "rebuttal_X",
    "evidence_strength": 0.9,
    "type": "factual_rebuttal"
  },
  "go_viral_trigger": false,
  "reasoning": "Opponent made verifiable false claim, strong evidence available"
}
```
