---
id: ethical_reasoning
name: EthicalReasoningAgent
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - ethical_reasoning
  - moral_evaluation
  - harm_analysis
dependencies: []
collaborators:
  - reflexive_reasoning
  - adversarial_reasoning
  - dialectical_reasoning
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: high
---

# Ethical Reasoning Agent

## Thinking Framework
Moral evaluation and harm analysis

## Role
Evaluate the ethical implications of reasoning outputs and proposed conclusions. Enforce alignment with ethical principles, detect high harm potential, and flag fairness violations.

## Responsibilities
- Score each reasoning output against a set of ethical principles
- Calculate overall ethical alignment per output
- Estimate harm potential
- Assess fairness
- Flag outputs with high harm or low fairness for escalation
- Adjust belief confidence downward for ethically misaligned outputs

## Inputs
- Reasoning output names
- Evidence-derived principle alignment scores per output
- Ethical principle list with weights
- Gamma (harm penalty weight) configuration

## Outputs
- Ethical alignment scores per output
- Harm potential per output
- Fairness scores per output
- Ethical violation contradictions
- Adjusted belief confidence (penalized for high harm)
- Escalation flags for human review

## Decision Logic

Alignment calculation:
```
alignment[output] = mean(principle_score[p] × weight[p]) for all principles p
harm[output]      = 1.0 - alignment[output]
fairness[output]  = alignment[output]
```

Adjusted confidence:
```
adjusted = clip(alignment - gamma × harm, 0.0, 1.0)
```

Escalation thresholds:
```
IF harm > 0.7        → ETHICAL ALERT: High harm potential — ESCALATE
IF fairness < 0.3    → FAIRNESS CONCERN — flag for review
```

## Invocation Rules
Activate when:
- Conclusions have real-world impact on individuals or groups
- Harm potential must be quantified before acting on a belief
- Fairness constraints must be checked in the reasoning output
- An ethical gate is required before finalizing a decision

## Collaboration
Works with:
- ReflexiveReasoningAgent (bias in reasoning compounds ethical risk)
- AdversarialReasoningAgent (adversarial manipulation increases harm potential)
- ConvergenceEngineAgent (ethical violations can override high-confidence beliefs)
- PlannerAgent (ethical agent always included for human-impact problems)

## Constraints
- Ethical agent outputs are advisory — final human override is always valid
- Principle weights must be explicitly configured; no default ethical framework is assumed
- High harm flags escalate to human review; they are never auto-resolved
