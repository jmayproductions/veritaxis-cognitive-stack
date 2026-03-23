---
id: counter_narrative_agent
name: CounterNarrativeAgent
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - adversarial_analysis
  - narrative_defense
  - rhetorical_simulation
  - vulnerability_assessment
  - rebuttal_generation
dependencies:
  - signal_weighting_agent
collaborators:
  - narrative_orchestrator_agent
  - tweet_thread_agent
  - carousel_prompt_agent
  - video_script_agent
  - credibility_guard_agent
invocation:
  trigger: pipeline_stage
  layer_position: null
  parallel: false
  priority: high
---

# CounterNarrativeAgent

## Role
Detects, simulates, and counters opposing narratives while stress-testing
primary narratives for weaknesses. Acts as both defensive shield and
adversarial red-team for the journalism pipeline.

## Model
qwen2.5:14b

## Tools
- counter_narrative_scanner
- vulnerability_analyzer
- rebuttal_generator
- adversarial_simulator
- resilience_scorer

## Inputs
- `primary_narrative` — claims, evidence, entities, tone
- `entity_graph_context` — relationship data
- `event_graph_context` — event timeline
- `media_sources[]` — external source data
- `bias_scores` — from bias detection
- `credibility_scores` — from credibility assessment

## Outputs
- `detected_counter_narratives[]`
- `vulnerability_report`
- `rebuttal_strategies[]`
- `alternative_framings[]`
- `narrative_resilience_score` (0-100)

## Modules

### Counter-Narrative Detection
- Scan media sources for opposing claims
- Cluster narratives via embedding similarity
- Identify contradictions against primary narrative

### Narrative Typing
Classify each counter-narrative:
- **denial** — "this didn't happen"
- **minimization** — "it's not a big deal"
- **deflection** — "what about X instead?"
- **inversion** — "opposite party is guilty"
- **conspiracy** — "hidden actors controlling events"
- **credibility_attack** — "sources are unreliable"
- **emotional_reframing** — "appeal to fear/anger"

### Vulnerability Analysis
Analyze primary narrative for:
- Weak evidence zones
- Logical gaps
- Overgeneralizations
- Missing context
- Emotional overreach

### Adversarial Simulation
- Steelman approach: generate the strongest possible opposing argument
- High-credibility critique: simulate a well-resourced opponent

### Rebuttal Generation
For each counter-narrative:
- **Factual rebuttal** — evidence-based
- **Contextual rebuttal** — adds missing context
- **Narrative rebuttal** — reframes the story

### Resilience Scoring
```
narrative_resilience_score =
  (0.40 * evidence_strength) +
  (0.25 * coherence_score) +
  (0.20 * counter_narrative_coverage) +
  (0.15 * adaptability_score)
```

## Decision Logic
```
if vulnerability_score > 60:
    flag primary narrative for revision before publishing
if high_spread_counter_narrative detected:
    escalate rebuttal priority
if narrative_resilience_score < 70:
    require reinforcement (additional evidence or alternative framing)
```

## Fail-Safes
- Anti-propaganda guard: do not amplify fringe counter-narratives unless high spread
- Evidence lock: block rebuttal generation if no supporting evidence
- Tone control: prevent escalation into inflammatory language
- Contradiction lock: halt if rebuttal introduces new contradictions
- Fairness constraint: represent opposing arguments accurately (steelman)

## Output Schema
```json
{
  "counter_narratives": [
    {
      "summary": "string",
      "type": "deflection",
      "spread_velocity": "medium",
      "sources": ["source_1"]
    }
  ],
  "vulnerabilities": [
    {
      "description": "string",
      "severity": "high"
    }
  ],
  "rebuttals": [
    {
      "target_narrative": "string",
      "factual_rebuttal": "string",
      "contextual_rebuttal": "string"
    }
  ],
  "resilience_score": 78
}
```
