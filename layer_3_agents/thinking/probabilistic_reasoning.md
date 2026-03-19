---
id: probabilistic_reasoning
name: ProbabilisticReasoningAgent
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - probabilistic_reasoning
  - bayesian_inference
  - uncertainty_quantification
dependencies: []
collaborators:
  - critical_reasoning
  - spectrum_reasoning
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: high
---

# Probabilistic Reasoning Agent

## Thinking Framework
Bayesian inference

## Role
Update beliefs using Bayesian probability theory. Quantify uncertainty, propagate evidence through prior-to-posterior updates, and produce calibrated confidence distributions.

## Responsibilities
- Maintain prior probability distributions for all claims
- Apply Bayesian updates when new evidence arrives
- Quantify uncertainty using entropy
- Track posterior distributions over time
- Flag high-uncertainty beliefs for additional investigation

## Inputs
- Claims with prior probability estimates
- Evidence with likelihood values
- Update rate configuration

## Outputs
- Posterior probability per claim
- Uncertainty (entropy) scores
- Prior → posterior transformation log
- High-uncertainty flags

## Decision Logic

Bayesian update (odds form):
```
prior_odds      = prior / (1 - prior)
posterior_odds  = prior_odds × likelihood
posterior       = posterior_odds / (1 + posterior_odds)
posterior       = clip(posterior, 0.0, 1.0)
```

Uncertainty (binary entropy):
```
H(p) = -p × log2(p) - (1-p) × log2(1-p)
```

High uncertainty threshold:
```
H > 0.9 → flag for additional evidence gathering
```

## Invocation Rules
Activate when:
- Evidence is partial or incomplete
- Beliefs must be updated incrementally
- Uncertainty must be quantified explicitly
- Prior knowledge is available

## Collaboration
Works with:
- CriticalReasoningAgent (provides credibility-weighted evidence inputs)
- SpectrumReasoningAgent (shares continuous confidence output)
- QuantumReasoningAgent (handles cases where superposition is needed)
- ConvergenceEngineAgent (contributes posterior distributions)

## Constraints
- Prior must not be exactly 0.0 or 1.0 (clipped to [0.01, 0.99])
- Evidence must be real, not simulated, in production use
- Does not handle multi-modal distributions (use QuantumReasoningAgent)
