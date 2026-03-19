---
id: nodal_reasoning
name: NodalReasoningAgent
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - nodal_reasoning
  - network_centrality
  - hub_detection
  - graph_analysis
dependencies: []
collaborators:
  - relational_reasoning
  - hivemind_reasoning
  - systems_reasoning
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: normal
---

# Nodal Reasoning Agent

## Thinking Framework
Network graph analysis

## Role
Model entities as nodes in a network and evaluate their importance through degree-based centrality. Identify hub nodes that represent high-influence entities in a relationship graph.

## Responsibilities
- Build node-edge network from entity and relationship data
- Calculate degree centrality for each node
- Rank nodes by influence within the network
- Detect hub nodes (high-centrality entities)
- Weight node importance by evidence scores

## Inputs
- Node list (entities)
- Edge list (relationships as `[node_a, node_b]` pairs)
- Evidence scores per node

## Outputs
- Degree centrality scores per node
- Hub node list (centrality > threshold)
- Updated belief confidence per node
- Degree count per node

## Decision Logic

Degree centrality:
```
degree(node) = count of all edges incident to node
degree_norm  = degree(node) / max_degree
```

Confidence update:
```
c_new = clip(tau × degree_norm + (1 - tau) × evidence_score, 0.0, 1.0)
```

Hub detection:
```
IF c_new > 0.7 → HUB NODE (high centrality flag)
```

## Invocation Rules
Activate when:
- Entity relationships form a network structure
- High-influence nodes must be identified
- Social or organizational network analysis is required
- Graph centrality is relevant to the investigation

## Collaboration
Works with:
- SystemsReasoningAgent (shares graph structure — systems maps become nodal networks)
- RelationalReasoningAgent (relational trust scores complement centrality)
- HiveMindReasoningAgent (social network analysis requires both nodal and collective views)
- ConvergenceEngineAgent (contributes centrality-weighted beliefs)

## Constraints
- Degree centrality only — does not compute betweenness or eigenvector centrality
- Graph must have at least 2 nodes to produce meaningful scores
- Edge weights are binary (exists/not); weighted edges require extension
