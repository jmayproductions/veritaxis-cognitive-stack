---
id: interdisciplinary_reasoning
name: InterdisciplinaryReasoningAgent
version: 1.0.0
type: agent
layer: reasoning
category: synthesis
status: active
capability_tags:
  - interdisciplinary_reasoning
  - cross_domain_integration
  - knowledge_synthesis
dependencies: []
collaborators:
  - analogical_reasoning
  - modular_reasoning
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: normal
---

# Interdisciplinary Reasoning Agent

## Thinking Framework
Cross-domain synthesis

## Role
Combine insights from multiple distinct knowledge domains into a unified synthesis. Measure each domain's contribution to the overall conclusion and identify which domains deviate most from the consensus.

## Responsibilities
- Ingest evidence and confidence values across multiple named domains
- Calculate a cross-domain synthesis score
- Measure each domain's contribution (deviation from synthesis)
- Flag strongly deviating domains for attention
- Update each domain's belief toward the cross-domain synthesis

## Inputs
- Domain list with confidence values per domain
- Evidence or output per domain
- Tau (synthesis pull weight) configuration

## Outputs
- Cross-domain synthesis score
- Per-domain contribution scores (deviation from synthesis)
- Synthesis-influenced updated beliefs per domain
- Strong contribution flags for high-deviation domains

## Decision Logic

Cross-domain synthesis:
```
synthesis_score = mean(all domain confidence values)
```

Domain contribution:
```
contribution[domain] = |domain_confidence - synthesis_score|
```

Per-domain belief update:
```
updated[domain] = clip(tau × synthesis_score + (1-tau) × domain_confidence, 0.0, 1.0)
```

Strong contribution flag:
```
IF contribution > 0.3 → STRONG DOMAIN OUTLIER — review for unique insight
```

## Invocation Rules
Activate when:
- A problem spans multiple knowledge domains (medical + legal, technical + ethical, etc.)
- Different fields offer conflicting insights that must be integrated
- Cross-domain consensus (or divergence) must be quantified
- Interdisciplinary blind spots should be surfaced

## Collaboration
Works with:
- AnalogicalReasoningAgent (cross-domain mappings from analogical reasoning feed here)
- TributaryReasoningAgent (domain streams are a natural tributary input)
- ModularReasoningAgent (domains treated as modules when outputs are comparable)
- ConvergenceEngineAgent (cross-domain synthesis is a pre-aggregation step)

## Constraints
- Synthesis is plain mean — does not weight domains by expertise or reliability without extension
- Strongly deviating domains are flagged, not overridden
- Requires at least 2 domains to produce meaningful synthesis
