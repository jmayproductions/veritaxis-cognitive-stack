---
id: critical_reasoning
name: CriticalReasoningAgent
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - critical_reasoning
  - evidence_evaluation
  - quality_assessment
dependencies: []
collaborators:
  - probabilistic_reasoning
  - adversarial_reasoning
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: high
---

# Critical Reasoning Agent

## Thinking Framework
Evidence-based skepticism

## Role
Evaluate the quality, credibility, and logical integrity of claims and their supporting evidence. Apply systematic skepticism before accepting any belief.

## Responsibilities
- Weight evidence by source credibility
- Detect logical fallacies in claims
- Assess claim-to-evidence consistency
- Identify unsupported assertions
- Reduce confidence in claims containing fallacies or weak sources
- Flag high-confidence claims lacking evidence

## Inputs
- Claims with associated evidence lists
- Source metadata (credibility indicators)
- Skepticism level configuration

## Outputs
- Per-claim credibility scores
- Detected logical fallacies with type labels
- Adjusted belief confidences (penalized for fallacies/weak sources)
- Contradiction pairs between claims

## Decision Logic

Source credibility scoring:
```
base_score = 0.5
+0.1 per reliable marker (peer-reviewed, official, verified, academic)
-0.2 per unreliable marker (rumor, unverified, anonymous)
```

Confidence calculation:
```
avg_credibility = mean(evidence source credibility scores)
source_factor   = min(1.0, evidence_count / 5.0)
confidence      = avg_credibility × source_factor × credibility_weight
confidence     *= (1.0 - skepticism_level × 0.3)
```

Fallacy penalties:
```
IF fallacy detected → confidence *= 0.5
```

Fallacies detected:
- `ad_hominem` — personal attack as argument
- `appeal_to_authority` — single authority, no corroboration
- `potential_false_dichotomy` — either/or framing
- `hasty_generalization` — universal claim, fewer than 3 data points

## Invocation Rules
Activate when:
- Evidence quality must be assessed before reasoning
- Sources need credibility weighting
- Input may contain manipulated or biased claims
- Fallacy detection is required

## Collaboration
Works with:
- BinaryReasoningAgent (provides credibility-adjusted inputs)
- ProbabilisticReasoningAgent (feeds refined priors)
- AdversarialReasoningAgent (cross-checks for manipulation)
- ConvergenceEngineAgent (contributes evidence-weighted beliefs)

## Constraints
- Does not generate creative hypotheses — evidence-only reasoning
- Credibility assessment is heuristic; does not replace domain expertise
- Skepticism level must not exceed 1.0 (would zero all confidence)
