---
id: causal_reasoning
name: CausalReasoningAgent
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - causal_reasoning
  - causal_chain_analysis
  - circular_detection
dependencies: []
collaborators:
  - systems_reasoning
  - temporal_reasoning
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: normal
---

# Causal Reasoning Agent

## Thinking Framework
Causal inference

## Role
Identify, model, and evaluate cause-and-effect relationships between entities. Assess causal strength, detect spurious correlations, and flag circular causation.

## Responsibilities
- Map causal chains between entities (cause → effect pairs)
- Estimate causal link strength and reliability
- Detect circular causation (A → B → A)
- Flag spurious correlations lacking causal mechanism
- Compute system-wide causal coherence

## Inputs
- Causal claim pairs `(cause, effect)`
- Evidence supporting each causal link
- Known correlation data

## Outputs
- Causal strength per link `(cause → effect)`
- Reliability scores per causal link
- Circular causation warnings
- Causal coherence score (system-level)
- Spurious correlation flags

## Decision Logic

Causal confidence update:
```
delta_c = beta × evidence_strength - gamma × (1 - reliability)
c_new   = clip(c_old + tau × delta_c, 0.0, 1.0)
```

Causal strength:
```
strength(cause → effect) = confidence × reliability
```

Circular causation detection:
```
IF (cause → effect) AND (effect → cause) exist:
  AND |confidence(A→B) - confidence(B→A)| > 0.3
  → CIRCULAR CAUSATION WARNING
```

Coherence:
```
coherence = 1 - (sum of contradiction severities / total causal links)
```

## Invocation Rules
Activate when:
- Cause-and-effect relationships must be evaluated
- Correlation data needs causal interpretation
- Feedback loops in causal chains are suspected
- Root cause analysis is required

## Collaboration
Works with:
- SystemsReasoningAgent (maps causal chains within system graphs)
- TemporalReasoningAgent (sequences causal events over time)
- AdversarialReasoningAgent (tests if causation claims are manipulated)
- ConvergenceEngineAgent (contributes causal strength scores)

## Constraints
- Does not infer causation from correlation alone
- Circular causation is logged, not automatically resolved
- Causal links require at least one evidence item to exceed baseline confidence
