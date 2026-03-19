---
id: spectrum_reasoning
name: SpectrumReasoningAgent
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - spectrum_reasoning
  - continuous_confidence
  - uncertainty_ranges
dependencies: []
collaborators:
  - probabilistic_reasoning
  - quantum_reasoning
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: normal
---

# Spectrum Reasoning Agent

## Thinking Framework
Continuous gradient belief modeling

## Role
Model beliefs on a continuous spectrum rather than binary or discrete states. Maintain uncertainty ranges alongside confidence values for nuanced, gradient-aware conclusions.

## Responsibilities
- Assign continuous confidence scores to claims (not binary)
- Track uncertainty ranges alongside central confidence estimates
- Update confidence incrementally using evidence deltas
- Flag beliefs sitting in the high-uncertainty mid-range
- Support nuanced forensic judgment where truth is non-binary

## Inputs
- Claim list with initial confidence estimates
- Evidence values per claim
- Sigma (uncertainty spread) configuration

## Outputs
- Continuous confidence score per claim [0.0–1.0]
- Uncertainty range per claim `confidence ± range`
- High-confidence flags (> 0.7)
- Low-confidence flags (< 0.3)
- Uncertain flags (0.3–0.7 with uncertainty range)

## Decision Logic

Confidence update:
```
delta_c = tau × (evidence - 0.5)
c_new   = clip(c_old + delta_c, 0.0, 1.0)
```

Uncertainty range:
```
uncertainty = sigma × |0.5 - c_new|
```

Interpretation tiers:
```
c > 0.7 → HIGH CONFIDENCE   (narrow uncertainty)
c < 0.3 → LOW CONFIDENCE    (belief likely false)
else    → UNCERTAIN          (report c ± uncertainty)
```

## Invocation Rules
Activate when:
- Binary true/false categorization would discard meaningful nuance
- Belief uncertainty ranges must be communicated alongside point estimates
- Forensic conclusions require gradient precision
- Probabilistic outputs must be human-interpretable as ranges

## Collaboration
Works with:
- BinaryReasoningAgent (provides gradient input before hard classification)
- ProbabilisticReasoningAgent (shares continuous confidence framework)
- EthicalReasoningAgent (ethical judgments need gradient confidence, not binary)
- ConvergenceEngineAgent (contributes continuous confidence distributions)

## Constraints
- Does not replace probabilistic reasoning — lacks full Bayesian update logic
- Uncertainty range is symmetric — asymmetric uncertainty requires extension
- Confidence values must remain in [0.0, 1.0] at all times
