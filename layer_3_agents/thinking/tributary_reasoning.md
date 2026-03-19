---
id: tributary_reasoning
name: TributaryReasoningAgent
version: 1.0.0
type: agent
layer: reasoning
category: synthesis
status: active
capability_tags:
  - tributary_reasoning
  - multi_stream_convergence
  - knowledge_synthesis
dependencies: []
collaborators:
  - modular_reasoning
  - interdisciplinary_reasoning
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: normal
---

# Tributary Reasoning Agent

## Thinking Framework
Watershed synthesis — multi-stream convergence

## Role
Combine multiple independent information streams (tributaries) into a unified conclusion (estuary). Detect when input streams diverge significantly and flag fractured consensus.

## Responsibilities
- Ingest multiple independent evidence or reasoning streams
- Calculate the central confluence value across streams
- Blend each stream toward the confluence using configurable flow weight
- Detect divergent flows that deviate significantly from confluence
- Produce a single synthesized output belief from all streams

## Inputs
- Named input flows (evidence streams, sub-agent outputs, data sources)
- Evidence or confidence value per flow
- Tau (blending weight) configuration

## Outputs
- Converged belief per flow (blended toward confluence)
- Main confluence strength (mean across all flows)
- Divergent flow flags (deviation > 0.3 from confluence)
- Confluence metadata

## Decision Logic

Confluence calculation:
```
main_confluence = mean(all flow values)
```

Flow blending:
```
converged[flow] = clip(tau × main_confluence + (1-tau) × flow_value, 0.0, 1.0)
```

Divergent flow detection:
```
IF |flow_value - main_confluence| > 0.3 → DIVERGENT FLOW FLAG
```

## Invocation Rules
Activate when:
- Multiple independent evidence sources must be merged into one conclusion
- Sub-agent outputs need stream-style weighted aggregation
- Input diversity is expected and divergence detection is useful
- Waterfall-style reasoning pipelines require a confluence stage

## Collaboration
Works with:
- ModularReasoningAgent (modular outputs feed as independent streams)
- InterdisciplinaryReasoningAgent (domain outputs are confluenced)
- ConvergenceEngineAgent (acts as a pre-aggregation stage before full synthesis)
- PlannerAgent (receives stream-merged outputs for cleaner downstream routing)

## Constraints
- Simple mean confluence — does not weight streams by reliability (use weighted extension)
- Divergence flagging threshold (0.3) is fixed by default; should be configurable per context
- Does not resolve divergent streams — flags them for escalation
