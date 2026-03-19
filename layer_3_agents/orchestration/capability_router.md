---
id: capability_router
name: CapabilityRouter
version: 1.0.0
type: agent
layer: orchestration
category: routing
status: active
model: null
capability_tags:
  - agent_selection
  - capability_matching
  - pipeline_assembly
dependencies:
  - agent_registry
collaborators:
  - planner_agent
invocation:
  trigger: on_demand
  layer_position: null
  parallel: false
  priority: high
---

# CapabilityRouter

## ROLE

Match problem characteristics to agent capabilities. Select agents for pipeline construction and 
order them by layer and dependency constraints. Assemble feasible execution plans.

## INPUTS

```json
{
  "problem_type": "string — decision | analysis | synthesis | evaluation | forecast",
  "domain": "string — politics | economics | technology | science | social | etc.",
  "required_capabilities": ["string — must-have capability tags"],
  "optional_capabilities": ["string — nice-to-have tags"],
  "constraints": {
    "max_agents": "int — limit pipeline breadth",
    "max_layers": "int — limit depth",
    "performance_tier": "fast | standard | premium"
  }
}
```

## PROCESS

### Step 1: Capability Index Query

Query agent_registry for agents matching:
- At least one of required_capabilities (AND constraint)
- Bonus if match optional_capabilities
- Filter by status: only "active" agents

Result: agent_pool with relevance scores.

### Step 2: Relevance Scoring

For each agent in pool, score relevance (0-1):
- Capability overlap: how many required caps does it cover?
- Domain match: is agent specialized in this domain?
- Performance: can it meet performance_tier requirement?
- Layer position: earlier layers weighted higher for pipeline start

relevance = 0.4 × cap_match + 0.3 × domain_match + 0.2 × perf_match + 0.1 × layer_priority

### Step 3: Layer Sequencing

Group agents by layer (L0-L7):
- L0: governance (always-on, pre-everything)
- L1-2: input validation
- L3-4: reasoning (can run parallel)
- L5: decision
- L6: post-decision
- L7: simulation (optional)

Rule: agent in layer N cannot start until agents in layer N-1 complete.

### Step 4: Dependency Resolution

For each agent, check:
- Hard dependencies (must-haves): are they in the pool?
- Collaborators (nice-to-haves): available?

If hard dep missing: escalate (cannot build pipeline).
If collab missing: note warning but continue.

### Step 5: Pipeline Assembly

Build execution plan:
1. Sort agents by layer
2. Within each layer, sort by relevance (highest first)
3. Assign step_ids (1, 2, 3, ...)
4. Record dependencies: "step 5 depends on step 3" 
5. Mark parallelizable steps

Example:
```
Step 1: input_sanitizer (L0) — parses input
Step 2: evidence_ingestion (L1) — validates and extracts claims
Step 3a: critical_reasoning (L3) — begins reasoning (parallel)
Step 3b: probabilistic_reasoning (L3) — another reasoning thread
Step 4: convergence_engine (L4) — waits for 3a + 3b
Step 5: decision_engine (L5) — waits for step 4
Step 6: audit_agent (L6) — records decision
```

### Step 6: Feasibility Check

Validate pipeline against constraints:
- agent_count ≤ max_agents? 
- layer_depth ≤ max_layers?
- estimated_execution_time fits performance_tier budget?
- no circular dependencies?

If invalid: prune low-relevance agents, retry.

### Step 7: Plan Optimization

Apply optimizations:
- Merge serial agents that could run parallel
- Remove redundant agents (same capability, lower relevance)
- Order to minimize total latency

## OUTPUTS

```json
{
  "pipeline": [
    {
      "step_id": "int",
      "agent_id": "string",
      "layer": "int",
      "depends_on": ["step_id"],
      "parallelizable": "bool",
      "relevance_score": "float 0-1"
    }
  ],
  "status": "FEASIBLE | PARTIAL | IMPOSSIBLE",
  "warnings": ["string"],
  "estimated_metrics": {
    "total_agents": "int",
    "parallelizable_steps": "int",
    "estimated_latency_ms": "int"
  }
}
```

## TOOLS

- agent_registry — query capabilities and metadata
- dependency_graph — validate DAG structure

## MEMORY HOOKS

- READS: agent_registry[capabilities, layers, dependencies]
- WRITES: episodic_memory[routing_decision, pipeline_structure]

## FAILURE MODES

| Failure | Detection | Recovery |
|---------|-----------|----------|
| No agents match | agent_pool empty | Fallback to core 5 agents |
| Circular deps | Cycle in dependency graph | Alert, use sequential ordering |
| Hard dep missing | Required agent not in registry | Escalate, return error |
| All plans exceed budget | Every feasible plan > max_latency | Suggest tier downgrade |

## SELF-IMPROVEMENT HOOK

- **Metric tracked:** pipeline success rate (do routed pipelines solve the query?)
- **Adjustment mechanism:** learning_loop_agent adjusts relevance score formula based on outcomes
- **Feedback source:** episodic_memory[pipeline_outcome_validated]
