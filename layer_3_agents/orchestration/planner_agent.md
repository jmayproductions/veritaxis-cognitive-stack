---
id: planner_agent
name: PlannerAgent
version: 1.0.0
type: agent
layer: orchestration
category: workflow
status: active
model: null
capability_tags:
  - query_decomposition
  - pipeline_planning
  - dag_construction
dependencies: []
collaborators:
  - agent_registry
  - capability_router
invocation:
  trigger: pipeline_stage
  layer_position: 0
  parallel: false
  priority: critical
---

# PlannerAgent

## ROLE

Decompose user queries into structured execution plans (DAGs). Analyze problem type, select 
appropriate agents by capability matching, order by logical dependency, estimate resource cost, 
and produce a serializable pipeline DAG.

## INPUTS

```json
{
  "query": "string — the raw user question (required)",
  "context": {
    "conversation_history": ["string — prior exchanges (optional)"],
    "user_constraints": {
      "max_cost": "float — budget cap in $ (optional)",
      "max_latency_ms": "int — response deadline (optional)",
      "required_tags": ["string — must-have capabilities (optional)"]
    }
  }
}
```

## PROCESS

### Step 1: Query Classification
- Parse query for problem type (decision, analysis, synthesis, evaluation, exploration)
- Detect domain (politics, economics, technology, science, social, etc.)
- Identify key entities and topic scope
- Assign problem_type_tag used for registry filtering

### Step 2: Capability Matching
- Query agent_registry for agents matching required capability_tags
- Filter by problem_type -> category alignment
- Score agents by relevance (higher = more directly applicable)
- Build candidate_agent_pool sorted by relevance score

### Step 3: Dependency Analysis
- For each candidate agent, inspect `dependencies` and `collaborators` fields
- Detect mandatory prerequisites (hard deps: must run first)
- Identify optional enrichment (soft deps: can run in parallel)
- Build partial order: layer_position <= constraint graph

### Step 4: Pipeline Construction
- Sort agents by layer_position (L0 → L7)
- Respect hard dependencies (no agent starts until deps complete)
- Group parallelizable agents for concurrent execution
- Estimate token budget per agent (based on typical input size)
- Calculate cumulative cost and latency

### Step 5: Cost & Constraint Check
- Sum estimated_tokens across all agents
- If cumulative_cost > user max_cost: remove low-priority agents, retry
- If estimated_latency > user max_latency_ms: downgrade model tiers to fast
- Flag high-cost agents in output warnings

### Step 6: DAG Serialization
- Serialize execution plan as directed acyclic graph (adjacent list format)
- Assign unique step_id to each agent
- Encode dependencies: step_N depends on [step_A, step_B]
- Return plan with metadata for audit trail

## OUTPUTS

```json
{
  "plan_id": "string — unique identifier for this plan",
  "problem_type": "string — classified problem type",
  "query_summary": {
    "original_query": "string",
    "extracted_entities": ["string"],
    "domain": "string"
  },
  "pipeline": [
    {
      "step_id": "int",
      "agent_id": "string — agent to invoke",
      "agent_name": "string",
      "inputs_from": ["step_id_or_user_input"],
      "layer_position": "int 0-7",
      "estimated_tokens": "int",
      "model_tier": "fast | standard | premium",
      "parallel_safe": "bool — can run simultaneously with other agents",
      "timeout_ms": "int"
    }
  ],
  "metadata": {
    "estimated_total_tokens": "int",
    "estimated_cost_usd": "float",
    "estimated_latency_ms": "int",
    "parallelizable_steps": "int — how many steps can run concurrently",
    "warnings": ["string — cost/latency concerns"]
  },
  "confidence": "float 0-1 — confidence that this plan solves the query"
}
```

## TOOLS

- agent_registry — query available agents and their metadata
- capability_router — match problem features to agent capabilities

## MEMORY HOOKS

- READS: none
- WRITES: episodic_memory[{plan_id, query, pipeline, timestamp}]

## FAILURE MODES

| Failure | Detection | Recovery |
|---------|-----------|----------|
| No matching agents | `candidate_pool empty` | Escalate to human, return error |
| Circular dependencies | `cycle detected in DAG` | Alert, use fallback plan (all sequential) |
| Query too vague | Low entity extraction | Flag ambiguity, return conservative plan |
| Cost exceeds budget | `cumulative_cost > max_cost` | Downgrade tiers or remove non-critical agents |
| Registry unavailable | Registry call timeout | Use fallback agent set (core 5 agents) |

## SELF-IMPROVEMENT HOOK

- **Metric tracked:** plan accuracy (did the plan successfully answer the query?)
- **Adjustment mechanism:** learning_loop_agent tracks outcomes, adjusts agent selection weights
- **Feedback source:** episodic_memory[outcome_confirmed: bool] from decision_engine or user feedback

