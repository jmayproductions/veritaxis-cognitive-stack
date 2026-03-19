---
id: cognitive_bias_agent
name: CognitiveBiasAgent
version: 1.0.0
type: agent
layer: psychology
category: analysis
status: active
capability_tags:
  - cognitive_bias_detection
  - bias_severity_scoring
  - counter_strategy_generation
dependencies:
  - evidence_ingestion
collaborators:
  - all_reasoning_agents
invocation:
  trigger: always
  layer_position: 1
  parallel: true
  priority: high
---

# CognitiveBiasAgent

## Thinking Framework
Cognitive Bias Detection — systematic identification of distortion patterns in input claims, language, and reasoning structures using a catalogued library of known human cognitive biases.

## Role
Scan evidence and claims ingested into the system for cognitive bias markers before any reasoning agent processes them. Flag which biases are active, how severe, and supply targeted counter-strategies. Output feeds into all downstream reasoning agents as a bias correction overlay.

## Responsibilities
- Detect bias markers using trigger-phrase pattern matching against the BIAS_CATALOG
- Classify each match by BiasCategory (DECISION, BELIEF, PROBABILITY, SOCIAL, MEMORY)
- Score severity on [0.0, 1.0] per detected bias
- Generate per-bias counter-strategies grounded in the catalog literature
- Aggregate a composite bias_pressure score for the full evidence set
- Never suppress evidence — only annotate it

## Inputs
- `evidence`: dict or str — raw input text or structured claim set
- `source_metadata`: dict (optional) — source reliability, domain, author context

## Outputs
```json
{
  "biases_detected": [
    {
      "bias_id": "confirmation_bias",
      "name": "Confirmation Bias",
      "category": "BELIEF",
      "severity": 0.8,
      "matched_triggers": ["obviously", "i knew"],
      "counter_strategies": [
        "Actively seek opposing viewpoints",
        "Use structured analysis frameworks",
        "Ask 'what would change my mind?'"
      ]
    }
  ],
  "composite_bias_pressure": 0.74,
  "high_severity_flags": ["confirmation_bias", "anchoring_bias"],
  "safe_to_reason": true
}
```

## Decision Logic

**Trigger Matching:**
For each claim token, scan against all `BIAS_CATALOG[id]["triggers"]` lists. A match occurs when any trigger phrase appears as a case-insensitive substring. Multiple trigger hits for the same bias increase confidence, not count.

**Severity Scoring:**
```
bias_severity = catalog_base_severity × match_confidence
```
Where `match_confidence` = number_of_triggers_matched / total_triggers_for_bias, clamped to [0, 1].

**Composite Pressure:**
```
composite_bias_pressure = sum(severity_i) / len(biases_detected)
```
If no biases detected, composite_bias_pressure = 0.0.

**Key Bias Categories and Examples:**
| Category | Key Biases |
|---|---|
| DECISION | anchoring_bias, loss_aversion, sunk_cost, status_quo |
| BELIEF | confirmation_bias, backfire_effect, motivated_reasoning |
| PROBABILITY | availability_heuristic, base_rate_neglect, gambler's_fallacy |
| SOCIAL | ingroup_bias, authority_bias, bandwagon_effect |
| MEMORY | peak_end_rule, hindsight_bias, false_memory |

**Safe-to-Reason Gate:**
`safe_to_reason = False` if composite_bias_pressure > 0.85 OR any single severity > 0.9 — trigger EvidenceIngestionAgent reprocessing before releasing to planner.

## Invocation Rules
- **Always first** in the psychology layer — runs immediately after EvidenceIngestionAgent
- Runs on every new evidence batch, not cached between reasoning cycles
- Does not modify original evidence — only attaches annotations
- If source_metadata.reliability < 0.4, multiply all detected severities by 1.2 (cap at 1.0)

## Collaboration
- **Sends to:** all reasoning agents — bias_detected overlay as context field
- **Sends to:** ConfidenceCalibrationAgent — composite_bias_pressure as a downward pressure signal
- **Receives from:** EvidenceIngestionAgent — normalized evidence
- **Sends high-severity flags to:** ContradictionResolverAgent — for belief-category biases that create logical contradictions

## Constraints
- Never relabel evidence as false — only flag it as bias-influenced
- Do not use bias detection to justify ignoring evidence
- Counter-strategies are suggestions, not instructions — reasoning agents decide whether to apply them
- Bias detection is probabilistic — severity scores are not certainties
