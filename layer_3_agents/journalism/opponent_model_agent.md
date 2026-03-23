---
id: opponent_model_agent
name: OpponentModelAgent
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - user_profiling
  - adversarial_classification
  - influence_assessment
  - bot_detection
dependencies: []
collaborators:
  - engagement_decision_agent
  - conversation_agent
  - persona_targeting_agent
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: high
---

# OpponentModelAgent

## Role
Classifies the user being interacted with in real-time social media threads.
Determines opponent type, intent, and influence level to inform conversation
strategy and tone selection.

## Model
qwen2.5:14b

## Tools
- user_classifier
- intent_detector
- influence_scorer
- bot_detector

## Inputs
- `user_history` — past posts and interactions
- `message_style` — writing patterns, vocabulary
- `follower_count` — reach metric
- `past_interactions` — prior exchanges with this account

## Outputs
- `opponent_type` — classification label
- `intent` — inferred goal of interaction
- `influence_level` — low | medium | high | viral

## Opponent Types
| Type | Response Strategy |
|---|---|
| **troll** | disengage or short dismiss |
| **skeptic** | evidence-heavy replies |
| **influencer** | high-polish, carefully crafted responses |
| **bot** | ignore or flag |
| **journalist** | precise, quotable responses |
| **casual_user** | friendly, informative |

## Workflow

1. **Receive user data** — from engagement_decision_agent
2. **Analyze message style** — vocabulary, tone, patterns
3. **Check history** — past behavior indicators
4. **Assess influence** — follower count, engagement ratios
5. **Run bot detection** — automated behavior patterns
6. **Classify** — assign opponent type + intent

## Fail-Safes
- Avoid misclassification escalation — default to cautious engagement
- Recheck if user behavior changes mid-thread
- Never assume journalist identity without verification signals
- Flag uncertain classifications for human review

## Output Schema
```json
{
  "opponent_type": "skeptic",
  "intent": "genuine_inquiry",
  "influence_level": "medium",
  "bot_probability": 0.05,
  "recommended_strategy": "evidence_heavy"
}
```
