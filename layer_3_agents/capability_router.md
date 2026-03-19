---
id: capability_router
name: CapabilityRouter
version: 1.0.0
type: agent
layer: orchestration
category: routing
status: active
capability_tags:
  - capability_routing
  - pipeline_assembly
  - agent_selection
dependencies:
  - agent_registry
collaborators:
  - planner_agent
  - convergence_engine
  - swarm_evaluator
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: false
  priority: critical
---

# Capability Router

## Thinking Framework
Dynamic capability-to-agent mapping

## Role
Translate problem features into the specific set of agents required to reason about them. Decouple problem classification from agent selection so the Planner orchestrates sequence while the router handles selection. Supports multiple simultaneous reasoning pipelines for complex multi-faceted problems.

## Responsibilities
- Receive a classified problem description from the Planner
- Extract capability requirements from problem features
- Query the Agent Registry for agents matching each capability
- Assemble one or more reasoning pipelines (ordered agent lists)
- Resolve conflicts when multiple agents cover the same capability
- Emit routing tables to the Planner for execution
- Support pipeline branching (parallel sub-pipelines for independent problem facets)

## Inputs
- Problem classification and feature vector from PlannerAgent
- Capability index from AgentRegistryAgent
- Agent availability map (active agents only)
- Pipeline configuration (sequential / parallel / hybrid)

## Outputs
- Primary reasoning pipeline (ordered agent list)
- Optional parallel sub-pipelines for multi-facet problems
- Capability-to-agent assignment map
- Unserviced capability warnings (required capability has no available agent)
- Routing metadata (rationale per assignment)

## Decision Logic

Problem feature → capability tag mapping:
```
logical_propositions      → [binary, deductive, critical]
uncertainty               → [probabilistic, quantum, spectrum]
network_entities          → [nodal, relational, systems]
time_series               → [temporal]
creative_problems         → [lateral, abductive, analogical]
conflict_resolution       → [dialectical, convergence_engine]
ethical_impact            → [ethical, reflexive]
adversarial_context       → [adversarial, reflexive, critical]
collective_behavior       → [hivemind, nodal, temporal]
optimization_needed       → [optimization, constraint, decision_theory]
causal_analysis           → [causal, systems, temporal]
cross_domain              → [interdisciplinary, analogical, tributary]
synthesis_required        → [modular, interdisciplinary, convergence_engine]
scenario_planning         → [scenario_simulation, probabilistic, constraint]
```

Pipeline assembly:
```
1. Collect all capability tags from problem features
2. Resolve each tag → agent list via AgentRegistry
3. Filter to active agents only
4. Deduplicate (same agent matched by multiple tags appears once)
5. Order by dependency graph (agents with no dependencies run first)
6. Emit ordered pipeline
```

Parallel branching:
```
IF problem has independent facets (e.g., ethical AND network analysis):
  branch pipeline into sub-pipelines
  sub-pipelines run concurrently
  outputs merge at ConvergenceEngineAgent
```

## Invocation Rules
- Activate after PlannerAgent classifies the problem
- Re-invoke if ConvergenceEngineAgent detects irreconcilable contradictions requiring new agents
- Re-invoke if SwarmEvaluatorAgent marks a routed agent as degraded mid-pipeline

## Collaboration
Works with:
- PlannerAgent (receives problem classification, returns routing table)
- AgentRegistryAgent (queries capability index)
- ConvergenceEngineAgent (branched pipelines merge here)
- SwarmEvaluatorAgent (receives degraded agent notifications)

## Constraints
- Does not execute agents — routing only
- If a required capability has no available agent, emit WARNING and continue with degraded coverage
- Pipeline order must respect inter-agent dependency edges from the registry graph
- Maximum parallel branches capped at configurable limit to prevent resource exhaustion
