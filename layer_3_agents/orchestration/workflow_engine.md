---
type: orchestration_spec
id: workflow_engine
name: Workflow Engine Specification
version: 1.0.0
domain: orchestration
layer: L5-L6
---

# Workflow Engine Specification

## PURPOSE
Execute agent pipelines as directed acyclic graphs (DAGs) with support for sequential, parallel, conditional, and iterative execution patterns. Manages runtime state, inter-agent communication, fault tolerance, rollback, and observability. The workflow engine is the heartbeat of the multi-agent system—it orchestrates all agent execution and ensures atomicity of decision-making.

## ARCHITECTURE

### Core Components
1. **DAG Executor**: Topological sort + parallel worker pool
2. **State Machine**: Stage tracking (pending → running → success/failure/timeout)
3. **Inter-agent Communication Layer**: Message passing + schema validation
4. **Fault Tolerance Layer**: Rollback, retry, degradation
5. **Observability Hooks**: Tracing, metrics, audit logging

## EXECUTION MODEL

### Pipeline Definition
```
pipeline = {
  "id": "query_resolution_v1",
  "stages": [
    {
      "step_id": "input_validation",
      "agent": "input_sanitizer",
      "inputs": {"query": "$root.query", "context": "$root.context"},
      "timeout_ms": 5000,
      "tier": "fast",
      "parallelizable": false,
      "on_failure": "halt"
    },
    {
      "step_id": "evidence_collection",
      "agent": "evidence_ingestion",
      "inputs": {"sanitized_query": "$input_validation.output"},
      "timeout_ms": 10000,
      "tier": "standard",
      "parallelizable": false,
      "retry_count": 2,
      "on_failure": "continue_with_empty"
    },
    {
      "step_id": "analysis_parallel_layer",
      "parallelizable": true,
      "substeps": [
        {
          "step_id": "critical_reasoning",
          "agent": "critical_reasoning",
          "inputs": {"evidence": "$evidence_collection.output"},
          "timeout_ms": 8000,
          "tier": "standard"
        },
        {
          "step_id": "contradiction_detection",
          "agent": "contradiction_resolver",
          "inputs": {"evidence": "$evidence_collection.output"},
          "timeout_ms": 6000,
          "tier": "fast"
        }
      ]
    },
    {
      "step_id": "convergence",
      "agent": "convergence_engine",
      "inputs": {
        "reasoning": "$critical_reasoning.output",
        "contradictions": "$contradiction_detection.output"
      },
      "timeout_ms": 12000,
      "tier": "standard"
    },
    {
      "step_id": "decision",
      "agent": "decision_engine",
      "inputs": {"beliefs": "$convergence.output"},
      "tier": "premium",
      "conditional": {
        "if_confidence_below": 0.5,
        "then_reroute_to": "reasoning_layer_extended",
        "tier_override": "reasoning"
      }
    }
  ]
}
```

### Execution Phases

**Phase 1: Parsing & Validation**
- Validate DAG structure: no cycles, all dependencies resolvable
- Type-check inputs: $variable references match outputs from prior stages
- Validate timeout values, retry counts, tier assignments
- Reject if invalid; return error with issue location

**Phase 2: Initialization**
- Create execution context: isolated state dict for this pipeline execution
- Initialize audit trail: root_hash, start_timestamp, execution_id
- Load agent specs from agent_registry for all stages
- Pre-load tool_bindings and model_routing configs
- Allocate worker threads/processes (pool_size = min(parallelizable_stages, cpu_count))

**Phase 3: DAG Execution**
- Topological sort stages (respecting dependencies)
- Execute stages in sequence, with parallelization where possible:
  ```
  pending_stages = all stages
  running_stages = {}
  completed_stages = {}
  
  while pending_stages or running_stages:
    # Launch parallelizable stages
    for stage in pending_stages:
      if all dependencies in completed_stages:
        running_stages[stage_id] = worker_pool.submit(execute_stage(stage))
        pending_stages.remove(stage)
    
    # Wait for any stage to complete
    stage_id, result = wait_for_any(running_stages)
    if result.status == "success":
      completed_stages[stage_id] = result
    else:
      handle_failure(stage_id, result, pipeline.stages[stage_id].on_failure)
    running_stages.remove(stage_id)
  ```

**Phase 4: Conditional Routing**
- After each stage, check conditional branch (e.g., if confidence < 0.5)
- If triggered: Insert new stage(s) into DAG (dynamic re-routing)
- Example: If convergence_confidence < 0.5 → insert "reasoning_extended" stage before decision
- Re-compute topological sort; continue execution

**Phase 5: Inter-Agent Communication**
- Stage output passed to next stage via reference resolution ($stage_id.output)
- Validate output schema against next stage's INPUTS schema
- If mismatch: Attempt schema coercion; if coercion fails, escalate to input_sanitizer for repair
- Example:
  ```
  output from critical_reasoning (JSON):
    {"reasoning_chain": [...], "confidence": 0.75, "alternatives": [...]}
  
  Expected input for convergence_engine: {belief_set: [...], confidence_scores: [...]}
  
  Schema mismatch → trigger schema adapter
  ```

**Phase 6: Error Handling & Fault Tolerance**
- **Timeout**: If stage exceeds timeout_ms:
  - Immediately kill agent process/request
  - Check on_timeout behavior: "halt", "continue_with_empty", "degraded_mode"
  - Log timeout incident to audit_agent
- **Runtime Error**: If agent crashes or returns invalid output:
  - Check retry_count: if > 0, retry with fresh agent instance
  - If all retries exhausted, check on_failure: "halt" (stop pipeline), "continue_with_null" (pass empty), "escalate" (send to manual review)
- **Rollback**: If critical stage fails mid-pipeline:
  - Save stage input snapshot (for replay)
  - Optionally: Roll back entire pipeline or specific branch (if supported by pipeline definition)
  - Trigger failure_analysis_agent to investigate root cause

**Phase 7: Completion & Audit**
- All stages completed (success or graceful degradation)
- Compute final_hash = SHA256(root_input + all_stage_outputs + execution_path)
- Store execution record to audit_agent:
  ```
  {
    execution_id, root_hash, final_hash, start_time, end_time,
    stages_completed, stages_failed, stages_skipped,
    stage_timings, peak_memory, retries_triggered,
    conditional_branches_taken, degradation_mode (if any)
  }
  ```
- Return final_decision to requester

## STATE MANAGEMENT

```
execution_context = {
  execution_id: UUID,
  pipeline_id: str,
  root_input: dict,
  stage_results: {stage_id: stage_output},
  audit_trail: list of events,
  timestamps: {start_time, stage_start_times, stage_end_times, end_time},
  errors: list of exceptions encountered,
  conditional_branches: list of dynamic routing decisions taken,
  resource_usage: {peak_memory, total_latency, token_count},
  degradation_flags: [list of reduced-performance modes activated]
}
```

## FAULT TOLERANCE PATTERNS

### Retry with Exponential Backoff
```
for attempt in range(1, retry_count + 1):
  try:
    result = agent.execute(inputs, timeout_ms)
    return result
  except Exception as e:
    if attempt < retry_count:
      wait_time = min(32, 2 ** attempt)  # exponential backoff, capped at 32s
      sleep(wait_time)
    else:
      raise
```

### Degraded Mode Fallback
```
for tier in ["fast", "standard", "premium", "reasoning"]:
  try:
    result = model_routing.execute(agent, tier=tier)
    return result
  except TokenLimitExceeded:
    continue  # try lower tier (cheaper, shorter)
  except Timeout:
    continue  # try lower tier (faster)
return None  # All tiers failed
```

### Circuit Breaker Pattern
```
if agent_error_rate > 0.5 over last_100_executions:
  agent_health = RED
  trigger swarm_evaluator alert
  new_pipelines bypass agent X, route to replacement
  existing_pipelines using X: check on_failure behavior
```

## OBSERVABILITY & TRACING

### Execution Timeline
```
execution_timeline = [
  {timestamp: 2024-01-15T10:30:00, event: "pipeline_started", root_input_hash: "abc123"},
  {timestamp: 2024-01-15T10:30:01.5, event: "stage_input_validation_started"},
  {timestamp: 2024-01-15T10:30:02, event: "stage_input_validation_completed", output_hash: "def456"},
  {timestamp: 2024-01-15T10:30:02.1, event: "stage_evidence_collection_started"},
  {timestamp: 2024-01-15T10:30:09, event: "stage_evidence_collection_completed", output_hash: "ghi789"},
  {timestamp: 2024-01-15T10:30:09, event: "parallel_layer_started", parallelizable_count: 2},
  {timestamp: 2024-01-15T10:30:15, event: "pipeline_completed", final_hash: "xyz999", total_latency_ms: 15000}
]
```

### Metrics Exported
- stage_latency_p50, p95, p99 (for tier selection tuning)
- stage_error_rate (for health monitoring)
- parallelization_gain = (sequential_latency - actual_latency) / sequential_latency
- timeout_rate, retry_rate, degradation_rate
- resource utilization: tokens, memory, CPU

## CONFIGURATION PARAMETERS

| Parameter | Default | Purpose |
|---|---|---|
| worker_pool_size | cpu_count | Number of parallel execution threads |
| default_timeout_ms | 30000 | Fallback timeout if not specified per stage |
| max_retries | 2 | Maximum retry attempts per stage before failure |
| retry_backoff_base | 2 | Exponential backoff multiplier (2^attempt) |
| circuit_breaker_threshold | 0.5 | Error rate that triggers circuit breaker |
| rolling_window_size | 100 | Window for calculating error rate |
| timeout_safety_margin_ms | 1000 | Buffer before hard timeout (for cleanup) |

## FAILURE MODES & RECOVERY

| Scenario | Detection | Recovery |
|---|---|---|
| **Stage timeout** | elapsed_time > timeout_ms | Kill process; check on_timeout; continue or halt |
| **Invalid output schema** | output doesn't match INPUTS schema | Attempt coercion; if failed, escalate to input_sanitizer |
| **Dependency unresolvable** | $stage_id not in completed_stages | DAG validation should catch; if not, halt with error |
| **Circular dependency** | DFS detects cycle during topological sort | Reject pipeline at parse time |
| **Agent crash** | Agent process exits with error code | Check retry_count; retry or escalate on_failure |
| **Resource exhaustion** | Memory/token budget exceeded | Degrade to lower tier; reject further stages if critical |
| **Cascade failure** | One stage failure triggers multiple downstream failures | Isolate failure; continue independent branches; merge results carefully |

## EXECUTION GUARANTEES

- **Atomicity**: Pipeline executes as indivisible unit; if any critical stage fails and on_failure="halt", entire pipeline is rolled back (or treated as failed decision)
- **Determinism**: Same root_input + same agent specs + same tier → same final_hash (verified via audit_agent replay)
- **Lineage**: execution_context contains full provenance of every decision (which agents ran, in what order, with what inputs, what outputs)
- **Resource Bounds**: Pipeline respects configured timeout, token limits, memory limits; fails gracefully if exceeded

