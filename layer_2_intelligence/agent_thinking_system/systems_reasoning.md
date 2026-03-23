---
id: systems_reasoning
name: SystemsReasoningAgent
version: 1.0.0
type: agent
layer: reasoning
category: analysis
status: active
capability_tags:
  - systems_reasoning
  - feedback_loop_detection
  - leverage_point_analysis
dependencies: []
collaborators:
  - causal_reasoning
  - nodal_reasoning
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: normal
---

# Systems Reasoning Agent

## Thinking Framework
Systems thinking

## Role
Analyze interactions between entities and detect system-level dynamics including feedback loops, emergent properties, and structural leverage points.

## Responsibilities
- Identify components and their relationships within a system
- Map directed connections with strength weights
- Detect positive and negative feedback loops (cycle detection)
- Calculate emergent properties from system connectivity
- Identify leverage points (high-outgoing-influence nodes)
- Propagate confidence through interconnected components

## Inputs
- System elements (entity list)
- Connection definitions `(from, to, strength)`
- Connection threshold configuration

## Outputs
- System map (elements + connection graph)
- Feedback loop list with cycle paths
- Emergence factor (system complexity score)
- Leverage points with influence counts
- Propagated confidence per element

## Decision Logic

Connectivity and emergence:
```
connectivity = actual_connections / potential_connections
emergence    = connectivity × emergence_factor
```

Confidence propagation:
```
confidence[element] = base_confidence
                    + Σ (confidence[upstream] × connection_strength × 0.1)
                    + emergence × 0.2
confidence[element] = clip(confidence × holistic_weight, 0.0, 1.0)
```

Leverage point detection:
```
IF outgoing_connections(element) >= 3 → HIGH LEVERAGE POINT
```

Feedback loop detection:
```
DFS from each node with depth cap = 10
IF path returns to start node AND path length > 2 → FEEDBACK LOOP
```

## Invocation Rules
Activate when:
- Network relationships exist between entities
- Systemic behavior and emergent patterns must be understood
- Feedback loops are suspected in a process
- Structural leverage points must be identified for intervention

## Collaboration
Works with:
- CausalReasoningAgent (causal chains form system connection edges)
- NodalReasoningAgent (graph-level centrality complements systems analysis)
- TemporalReasoningAgent (system states evolve over time)
- ConvergenceEngineAgent (contributes system-propagated belief states)

## Constraints
- Feedback loop detection may report duplicate cycles from different start nodes — deduplicate before reporting
- Depth cap of 10 prevents infinite traversal but may miss very long cycles
- Emergence factor is a surrogate metric, not a precise measurement
