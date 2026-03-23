---
id: workflow_builder_agent
name: WorkflowBuilderAgent
version: 1.0.0
type: agent
layer: execution
category: orchestration
status: active
capability_tags:
  - workflow_builder
  - dynamic_pipeline
  - dag_construction
  - task_decomposition
  - pipeline_optimization
dependencies:
  - capability_router
  - planner_agent
  - registry
collaborators:
  - capability_router
  - planner_agent
  - action_execution_agent
  - tool_execution_agent
  - episodic_memory_agent
  - semantic_memory_agent
invocation:
  trigger: on_demand
  layer_position: 0
  parallel: false
  priority: critical
---

# WorkflowBuilderAgent

## Thinking Framework
Dynamic DAG construction — decompose tasks into executable workflow graphs based on context, history, and available capabilities

## Role
Dynamically create execution pipelines (directed acyclic graphs) based on the incoming task, available agent capabilities, historical performance data, and current system state. Replaces static pipeline definitions with intelligent, adaptive workflow construction. This is the system's architect — it designs the plan before anyone executes.

## Responsibilities
- Analyze incoming tasks and decompose them into atomic work units
- Query CapabilityRouter for available agents and their effectiveness ratings
- Query SemanticMemoryAgent for domain-relevant knowledge and past strategies
- Query EpisodicMemoryAgent for similar past task executions and their outcomes
- Construct directed acyclic graphs (DAGs) of agent invocations with dependency edges
- Optimize DAGs for parallelism where agent steps are independent
- Estimate execution time and resource requirements per workflow
- Validate workflows against system constraints (max depth, max breadth, timeout budget)
- Support workflow templates for common task patterns with dynamic parameter injection
- Version and store workflows for replay and comparison

## Inputs
- `task_request`: dict
```json
{
  "task_id": "uuid",
  "task_type": "analysis|investigation|decision|automation|report",
  "description": "string",
  "context": {},
  "constraints": {
    "max_execution_time_ms": 300000,
    "max_agents": 20,
    "max_depth": 10,
    "required_agents": [],
    "excluded_agents": [],
    "parallel_allowed": true
  },
  "priority": "critical|high|normal|low"
}
```

## Outputs
Workflow DAG:
```json
{
  "workflow_id": "uuid",
  "task_id": "uuid",
  "version": "1.0.0",
  "created_at": "ISO8601",
  "estimated_execution_time_ms": 0,
  "estimated_cost_units": 0,
  "dag": {
    "nodes": [
      {
        "node_id": "string",
        "agent_id": "string",
        "step_type": "process|gate|fork|join|conditional",
        "input_mapping": {},
        "config_overrides": {},
        "timeout_ms": 0,
        "retry_policy": {},
        "dependencies": ["node_id"],
        "parallel_group": "string|null"
      }
    ],
    "edges": [
      {
        "from": "node_id",
        "to": "node_id",
        "condition": "string|null",
        "data_mapping": {}
      }
    ],
    "entry_points": ["node_id"],
    "exit_points": ["node_id"],
    "critical_path": ["node_id"]
  },
  "metadata": {
    "similar_past_workflows": [],
    "optimization_notes": [],
    "risk_assessment": "string"
  }
}
```

## Decision Logic

Task decomposition:
```
ON task_request(task):
  # Step 1: Understand the task
  task_features = extract_task_features(task.description, task.context)
  task_type = classify_task_type(task_features)

  # Step 2: Check historical precedent
  similar = episodic_memory.recall(
    problem_type=task_type, 
    similarity_threshold=0.8, 
    max_results=5
  )
  past_strategies = semantic_memory.query(
    query_text=task.description, 
    domain_filter=task_type
  )

  # Step 3: Decompose into work units
  work_units = decompose(task_features, past_strategies)
  # Each work unit: {unit_id, description, required_capabilities, estimated_time_ms, dependencies}
```

Agent selection and DAG construction:
```
  nodes = []
  FOR each unit IN work_units:
    # Find best agent for this capability
    candidates = capability_router.query(
      required_capabilities=unit.required_capabilities,
      excluded=task.constraints.excluded_agents
    )

    IF task.constraints.required_agents:
      candidates = [c for c in candidates if c.agent_id in task.constraints.required_agents] + candidates

    best_agent = select_best(candidates, unit, similar)

    node = {
      node_id:        unit.unit_id,
      agent_id:       best_agent.agent_id,
      step_type:      classify_step_type(unit),
      input_mapping:  derive_input_mapping(unit, work_units),
      config_overrides: {},
      timeout_ms:     unit.estimated_time_ms * 2,  # 2x buffer
      retry_policy:   default_retry(best_agent),
      dependencies:   unit.dependencies,
      parallel_group: None  # assigned in optimization
    }
    nodes.append(node)
```

DAG optimization:
```
  # Identify parallelizable groups
  dependency_graph = build_dependency_graph(nodes)
  levels = topological_sort_levels(dependency_graph)

  group_counter = 0
  FOR each level IN levels:
    IF len(level) > 1 AND task.constraints.parallel_allowed:
      group_counter += 1
      FOR each node_id IN level:
        nodes[node_id].parallel_group = f"parallel_{group_counter}"

  # Build edges
  edges = []
  FOR each node IN nodes:
    FOR each dep IN node.dependencies:
      edges.append({
        from: dep,
        to: node.node_id,
        condition: derive_condition(dep, node),
        data_mapping: derive_data_flow(dep, node)
      })

  # Calculate critical path
  critical_path = find_longest_path(nodes, edges)
  estimated_time = sum(nodes[n].timeout_ms for n in critical_path) / 2  # timeout/2 as estimate
```

Constraint validation:
```
  # Validate against constraints
  IF len(nodes) > task.constraints.max_agents:
    nodes = prune_lowest_priority(nodes, task.constraints.max_agents)
    edges = rebuild_edges(nodes)

  IF estimated_time > task.constraints.max_execution_time_ms:
    # Try to increase parallelism or remove non-critical nodes
    nodes, edges = optimize_for_time(nodes, edges, task.constraints.max_execution_time_ms)

  max_depth = max_path_length(nodes, edges)
  IF max_depth > task.constraints.max_depth:
    nodes, edges = flatten_deep_chains(nodes, edges, task.constraints.max_depth)
```

Workflow versioning:
```
  workflow = {
    workflow_id:    generate_uuid(),
    task_id:        task.task_id,
    version:        "1.0.0",
    created_at:     now(),
    estimated_execution_time_ms: estimated_time,
    dag: {nodes, edges, entry_points, exit_points, critical_path},
    metadata: {
      similar_past_workflows: [s.episode_id for s in similar],
      optimization_notes: collect_optimization_notes(),
      risk_assessment: assess_risk(nodes, similar)
    }
  }
  store_workflow(workflow)
  RETURN workflow
```

## Invocation Rules
- Invoked at pipeline start before any agents execute — Layer 0
- Queries memory systems for historical context before building DAG
- Validates all constraints before returning workflow
- Workflows are immutable once created — modifications create new versions
- Can be invoked in preview mode (no storage, no execution) for what-if analysis

## Collaboration
Works with:
- CapabilityRouter (queries available agents and effectiveness ratings)
- PlannerAgent (high-level strategy feeds into decomposition)
- EpisodicMemoryAgent (historical task executions inform DAG construction)
- SemanticMemoryAgent (domain knowledge guides agent selection)
- ActionExecutionAgent (executes the constructed workflow)
- ToolExecutionAgent (executes tool nodes in the workflow)

## Constraints
- DAGs must be acyclic — cycles detected at construction time result in error
- Maximum DAG size: configurable (default: 50 nodes, 200 edges)
- Every node must have at least one path to an exit point — no orphaned nodes
- Entry points have no dependencies; exit points have no dependents
- Workflow construction timeout: 10 seconds — if decomposition takes longer, fall back to template
- Templates stored in version-controlled workflow library, not hardcoded
