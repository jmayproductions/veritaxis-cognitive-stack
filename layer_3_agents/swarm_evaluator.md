---
id: swarm_evaluator
name: SwarmEvaluator
version: 1.0.0
type: agent
layer: orchestration
category: monitoring
status: active
capability_tags:
  - agent_health_monitoring
  - reliability_scoring
  - coherence_measurement
  - routing_adjustment
dependencies:
  - agent_registry
collaborators:
  - planner_agent
  - capability_router
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: null
  parallel: false
  priority: high
---

# Swarm Evaluator

## Thinking Framework
System health monitoring and meta-evaluation

## Role
Monitor the reasoning consistency, reliability, and health of every active agent in the swarm. Detect degraded, failing, or biased agents. Report health status to the Agent Registry and Planner so the system can adapt routing in response to agent quality decay.

## Responsibilities
- Measure output consistency per agent across reasoning cycles
- Track per-agent reliability score over time (rolling window)
- Detect agents producing out-of-range, contradictory, or static outputs
- Flag agents whose outputs never contribute to converged beliefs (low-influence agents)
- Detect inter-agent output divergence that exceeds expected variance
- Report health status (healthy / degraded / failing) to AgentRegistryAgent
- Recommend agent exclusion or weight reduction to PlannerAgent
- Generate per-cycle swarm health reports

## Inputs
- `ThinkingOutput` objects from all active agents per cycle
- Converged belief state from ConvergenceEngineAgent
- Global belief snapshot from BeliefStateManagerAgent
- Agent manifest from AgentRegistryAgent
- Rolling window size configuration

## Outputs
- Per-agent health status (healthy / degraded / failing)
- Per-agent reliability score (rolling mean of contribution quality)
- System-wide coherence score
- Divergence alerts (agents whose outputs diverge significantly from consensus)
- Low-influence agent flags (outputs never survive convergence)
- Swarm health report (cycle-level summary)
- Routing adjustment recommendations to PlannerAgent

## Decision Logic

Per-agent reliability scoring:
```
FOR each reasoning cycle:
  contribution_quality[agent][cycle] = overlap(agent.belief_updates, converged_beliefs)
reliability[agent] = rolling_mean(contribution_quality[agent], window=N)
```

Output validity checks:
```
IF any belief_update value outside [0.0, 1.0]              → INVALID OUTPUT FLAG
IF agent produces identical outputs for K consecutive cycles → STATIC OUTPUT FLAG (frozen agent)
IF agent processing_time > MAX_PROCESSING_TIME              → SLOW AGENT FLAG
IF agent contradictions count / belief_updates count > 0.5  → HIGH CONTRADICTION RATE FLAG
```

Health status thresholds:
```
reliability >= 0.7  AND no flags  → HEALTHY
reliability >= 0.4  OR minor flag → DEGRADED
reliability <  0.4  OR critical flag → FAILING
```

System-wide coherence:
```
coherence = mean(reliability scores for all active agents)
```

Low-influence detection:
```
IF agent belief_updates never match converged beliefs over N cycles → LOW INFLUENCE FLAG
```

## Invocation Rules
- Activate at the end of every reasoning cycle after ConvergenceEngineAgent completes
- Push health status updates to AgentRegistryAgent immediately on status change
- Send routing adjustment recommendations to PlannerAgent when an agent transitions to DEGRADED or FAILING
- Generate full swarm health report every K cycles (configurable)

## Collaboration
Works with:
- AgentRegistryAgent (writes health status updates to registry availability map)
- PlannerAgent (sends routing adjustment recommendations)
- CapabilityRouterAgent (informs re-routing when agents degrade mid-pipeline)
- ConvergenceEngineAgent (receives converged beliefs for contribution quality calculation)
- BeliefStateManagerAgent (accesses belief history for trend-based reliability scoring)
- ReflexiveReasoningAgent (complements bias detection with system-level health view)

## Constraints
- Does not modify agent behavior directly — reporting and recommendation only
- Health status changes are communicated; PlannerAgent decides whether to act
- Failing agents are flagged, not automatically removed — human confirmation required for exclusion
- Evaluation requires at least 3 historical cycles per agent to produce stable reliability scores
