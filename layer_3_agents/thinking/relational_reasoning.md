---
id: relational_reasoning
name: RelationalReasoningAgent
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - relational_reasoning
  - trust_network_analysis
  - influence_propagation
dependencies: []
collaborators:
  - nodal_reasoning
  - hivemind_reasoning
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: normal
---

# Relational Reasoning Agent

## Thinking Framework
Trust and influence network modeling

## Role
Derive meaning from relationships between entities by modeling trust, influence, and connection patterns. Evaluate how influence propagates through relational networks.

## Responsibilities
- Build entity-relationship map from input data
- Assign trust scores to entities based on evidence
- Calculate influence scores from outgoing relationship counts
- Propagate trust through the relationship graph
- Flag high-influence entities that may disproportionately affect beliefs

## Inputs
- Entity list
- Relationship pairs `[entity_a, entity_b]`
- Evidence-derived trust scores per entity

## Outputs
- Trust scores per entity
- Influence scores per entity
- Updated belief confidence per entity
- High-influence entity flags

## Decision Logic

Influence calculation:
```
outgoing(entity) = count of relationships where entity is source
influence(entity) = outgoing(entity) / total_relationships
```

Trust-influence blending:
```
trust_adj = clip(tau × influence + (1 - tau) × trust, 0.0, 1.0)
```

High-influence flag:
```
IF influence > 0.5 → HIGH INFLUENCE ENTITY
```

## Invocation Rules
Activate when:
- Trust relationships between entities are relevant to the analysis
- Influence propagation must be modeled
- Social network dynamics require trust-weighted analysis
- Entity credibility depends on relational context

## Collaboration
Works with:
- NodalReasoningAgent (degree centrality cross-validates influence scores)
- HiveMindReasoningAgent (collective dynamics require individual relational context)
- CriticalReasoningAgent (trust scores inform source credibility)
- ConvergenceEngineAgent (contributes trust-adjusted beliefs)

## Constraints
- Trust scores are evidence-initialized, not derived from network topology alone
- Influence is based on outgoing edges — does not capture authority (incoming edges)
- Does not model negative relationships (conflict, distrust) without extension
