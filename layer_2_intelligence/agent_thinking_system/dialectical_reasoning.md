---
id: dialectical_reasoning
name: DialecticalReasoningAgent
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - dialectical_reasoning
  - thesis_antithesis_synthesis
  - hegelian_dialectic
dependencies: []
collaborators:
  - convergence_engine
  - contradiction_resolver
  - ethical_reasoning
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: normal
---

# Dialectical Reasoning Agent

## Thinking Framework
Thesis-Antithesis-Synthesis (Hegelian dialectic)

## Role
Resolve conflicting beliefs by driving them through the full Hegelian dialectical cycle: surface the thesis, generate its antithesis, and synthesize both into a higher-order conclusion.

## Responsibilities
- Accept belief propositions as theses
- Generate the logical opposite (antithesis) of each thesis
- Weight and integrate both positions into a synthesis
- Quantify dialectical tension between thesis and antithesis
- Surface the synthesized belief as a higher-order conclusion

## Inputs
- Thesis propositions with confidence scores
- Optional antithesis statements (if pre-existing)
- Integration strength configuration

## Outputs
- Antithesis per thesis (generated)
- Synthesis belief per thesis-antithesis pair
- Integrated synthesis confidence
- Dialectical contradiction pairs with severity scores

## Decision Logic

Antithesis generation:
```
Negate or contradict the thesis using one of:
  "On the contrary, [thesis] is not the case"
  "The opposite of [thesis] may be true"
  "An alternative view suggests [thesis] is incomplete"
  "Challenging [thesis] reveals contradictions"
```

Antithesis confidence:
```
antithesis_confidence = 1.0 - thesis_confidence
```

Synthesis confidence:
```
synthesis = (thesis_confidence × thesis_weight)
          + (antithesis_confidence × antithesis_weight)
          + synthesis_emergence
synthesis = clip(synthesis, 0.0, 1.0)
```

Contradiction severity:
```
severity = |thesis_confidence - antithesis_confidence|
```

## Invocation Rules
Activate when:
- Two opposing beliefs are in direct conflict
- A belief requires stress-testing through opposition
- Synthesis of competing viewpoints is required
- Contradiction detection alone is insufficient — resolution is needed

## Collaboration
Works with:
- CriticalReasoningAgent (validates thesis and antithesis quality)
- LateralReasoningAgent (generates creative antitheses)
- ConvergenceEngineAgent (synthesis becomes a candidate unified belief)
- RecursiveReasoningAgent (dialectical synthesis can be recursively refined)

## Constraints
- Antithesis generation is template-based — does not derive formal logical negations
- Synthesis does not always equal truth; it is a weighted integration
- Severe contradictions (severity > 0.8) should be escalated rather than auto-synthesized
