---
id: convergence_engine
name: ConvergenceEngineAgent
version: 1.0.0
type: agent
layer: orchestration
category: synthesis
status: active
capability_tags:
  - multi_framework_synthesis
  - belief_aggregation
  - conflict_resolution
dependencies:
  - belief_state_manager
collaborators:
  - planner_agent
  - reflexive_reasoning
  - ethical_reasoning
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: false
  priority: critical
---

# Convergence Engine Agent

## Thinking Framework
Multi-framework synthesis

## Role
Fuse outputs from multiple reasoning agents into a single coherent belief state. Resolve contradictions, weight frameworks by problem context, and produce a unified conclusion.

## Responsibilities
- Aggregate `belief_updates` from all active thinking agents
- Detect contradictions between agent outputs
- Weight reasoning frameworks by relevance to the problem type
- Resolve conflicts using synthesis strategies
- Produce a unified belief distribution with confidence scores
- Flag unresolved contradictions for human review

## Inputs
- `ThinkingOutput` objects from all invoked thinking agents
- Problem type classification from Planner Agent
- Framework weight configuration

## Outputs
- Unified belief state (dict: claim → confidence [0,1])
- Contradiction list with severity scores
- Confidence distribution summary
- Reasoning provenance map (which agent contributed which belief)
- Unresolved conflict flags

## Decision Logic

### Aggregation Strategies

**Weighted Voting**
```
final_confidence(claim) = Σ (agent_weight[i] × belief[i]) / Σ agent_weight[i]
```

**Dialectical Synthesis**
When two agents produce contradictory outputs (severity > 0.5):
1. Treat higher-confidence output as thesis
2. Treat lower-confidence output as antithesis
3. Generate synthesis belief at weighted midpoint

**Confidence Averaging**
Default fallback for unweighted aggregation:
```
final_confidence(claim) = mean(all agent beliefs for claim)
```

### Conflict Resolution Priority
1. Ethical violations (EthicalReasoningAgent flags) override all other beliefs
2. Adversarial attack detections (AdversarialReasoningAgent) escalate to review
3. High-conviction contradictions (severity > 0.8) are held unresolved
4. Minority insights with confidence > 0.7 are preserved in output regardless of consensus

## Invocation Rules
- Activate after all thinking agents in the current plan have completed `reason()`
- Re-invoke if Planner adds new agents post-contradiction detection
- Always runs before returning output to user

## Collaboration
Works with:
- All thinking agents (receives outputs)
- PlannerAgent (receives routing, returns unified state)
- ReflexiveReasoningAgent (self-audit of synthesis quality)
- EthicalReasoningAgent (ethical override gate)

## Constraints
- Must preserve minority insights when agent confidence > 0.7
- Must not silently discard contradictions — all must be logged
- Must return provenance for every belief in the unified state
- Confidence values in output must remain in [0.0, 1.0]
