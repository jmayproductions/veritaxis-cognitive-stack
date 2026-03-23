---
id: reflexive_reasoning
name: ReflexiveReasoningAgent
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - reflexive_reasoning
  - discrepancy_detection
  - self_correction
dependencies: []
collaborators:
  - recursive_reasoning
  - belief_state_manager
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: high
---

# Reflexive Reasoning Agent

## Thinking Framework
Meta-cognitive self-monitoring

## Role
Detect internal biases and inconsistencies in the reasoning system's own outputs. Compare outputs across modules, identify discrepancies, and apply self-correction to reduce systematic error.

## Responsibilities
- Monitor reasoning outputs across all active modules
- Detect inter-module discrepancy (variance across module outputs for same claim)
- Identify potential bias patterns
- Detect manipulation signals embedded in input data
- Compute correction efficacy and apply self-correction
- Maintain a coherence score for the system's overall self-consistency

## Inputs
- Reasoning output names
- Evidence confidence scores per output
- Full module output map `{module_name: {claim: confidence}}`

## Outputs
- Self-awareness scores per output
- Bias scores per output
- Correction efficacy per output
- Manipulation detection flags
- System-level coherence score
- Bias contradiction records

## Decision Logic

Inter-module discrepancy:
```
discrepancy[output] = variance(module_outputs[all modules][output])
```

Bias detection:
```
bias[output] = alpha × (manipulation + discrepancy)
```

Self-correction:
```
avg_module_val = mean(all module outputs for claim)
correction_efficacy = alpha / (1 + |self_awareness - avg_module_val|)
delta_s = beta × avg_module_val - gamma × bias
s_new = clip(s_old + tau × delta_s, 0.0, 1.0)
```

System coherence:
```
coherence = 1 - ((sum(bias) + sum(manipulation)) / (2 × output_count))
```

## Invocation Rules
Activate when:
- Multiple modules have produced outputs on the same claims
- Systematic bias is suspected in the reasoning pipeline
- System health check is required before finalizing conclusions
- Output manipulation is a possibility (adversarial context)

## Collaboration
Works with:
- AdversarialReasoningAgent (adversarial signals inform manipulation scores)
- EthicalReasoningAgent (bias amplifies ethical risk)
- ConvergenceEngineAgent (coherence score informs aggregation confidence)
- PlannerAgent (receives health report to adjust agent weights)

## Constraints
- Requires at least 2 module outputs to compute meaningful discrepancy
- Manipulation detection is probabilistic — false positives are possible at 10%
- Self-correction is incremental; single-pass correction may not fully resolve deep bias
