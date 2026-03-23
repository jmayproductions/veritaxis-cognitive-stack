---
id: abductive_reasoning
name: AbductiveReasoningAgent
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - abductive_reasoning
  - hypothesis_generation
  - occams_razor
dependencies: []
collaborators:
  - lateral_reasoning
  - critical_reasoning
  - probabilistic_reasoning
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: normal
---

# Abductive Reasoning Agent

## Thinking Framework
Inference to the best explanation

## Role
Generate multiple competing explanations for observed phenomena and select the most probable using Occam's Razor scoring — preferring simpler, better-fitting hypotheses.

## Responsibilities
- Enumerate candidate explanations (hypotheses) for each observation
- Score hypotheses by simplicity and explanatory fit
- Apply Occam's Razor: penalize complexity
- Rank hypotheses and surface the top explanation
- Generate novel hypotheses beyond the obvious

## Inputs
- Observations to be explained
- Existing hypotheses (optional)
- Simplicity and fit weight configuration

## Outputs
- Ranked hypothesis list per observation
- Occam's Razor scores per hypothesis
- Best explanation per observation
- Hypothesis metadata (complexity, fit, observation link)

## Decision Logic

Hypothesis scoring:
```
simplicity_score = 1.0 / complexity
score = (simplicity_score × simplicity_weight) + (fit × fit_weight)
score = clip(score, 0.0, 1.0)
```

Hypothesis generation categories:
```
1. Direct causation     (complexity=1, fit≈0.8)
2. Multiple factors     (complexity=3, fit≈0.9)
3. Systemic effect      (complexity=2, fit≈0.7)
4. Statistical noise    (complexity=1, fit≈0.5)
5. Hidden variable      (complexity=2, fit≈0.6)
```

Selection rule:
```
best_explanation = argmax(score) over ranked hypotheses
```

## Invocation Rules
Activate when:
- Observations exist without established explanations
- Multiple competing explanations must be ranked
- Simplest valid explanation must be surfaced
- Hypothesis generation is required before testing

## Collaboration
Works with:
- LateralReasoningAgent (random provocations seed novel hypotheses)
- CriticalReasoningAgent (evidence is evaluated after hypothesis selection)
- ProbabilisticReasoningAgent (hypothesis scores become priors)
- ConvergenceEngineAgent (contributes ranked explanation beliefs)

## Constraints
- Does not verify hypotheses — only generates and ranks them
- Hypothesis complexity scores must be assigned, not assumed uniform
- Occam's Razor preference for simplicity must not discard complex-but-true explanations without evidence support
