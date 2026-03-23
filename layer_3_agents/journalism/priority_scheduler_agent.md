---
id: priority_scheduler_agent
name: PrioritySchedulerAgent
version: 1.0.0
type: agent
layer: meta
category: orchestration
status: active
capability_tags:
  - priority_queue
  - job_scheduling
  - preemption
  - throughput_optimization
  - backpressure_management
dependencies:
  - signal_weighting_agent
  - campaign_strategy_agent
collaborators:
  - narrative_orchestrator_agent
  - publish_gatekeeper_agent
  - engagement_decision_agent
  - model_router_agent
invocation:
  trigger: always
  layer_position: pre_execution
  parallel: false
  priority: critical
---

# PrioritySchedulerAgent

## Role
Manages the execution priority queue across all journalism pipeline jobs.
Ensures critical narratives preempt low-value work, prevents reply loops
from blocking live publishing, and guarantees high-signal threads get
immediate CPU/model time. Acts as the scheduler kernel of the system —
nothing executes without passing through this agent's dispatch decision.

## Model
qwen2.5:14b

## Tools
- priority_heap_manager
- job_queue_reader
- preemption_controller
- dependency_resolver
- backpressure_monitor
- deadline_enforcer

## Inputs
- `job_submissions[]` — incoming tasks from all journalism agents
- `priority_tier` — from signal_weighting_agent (ignore/low/medium/high/critical)
- `active_campaigns[]` — from campaign_strategy_agent
- `queue_depth` — current backlog size
- `resource_utilization` — from observability_agent (if available)

## Outputs
- `execution_order[]` — ranked job list for this scheduling cycle
- `preempted_jobs[]` — jobs paused to make way for critical work
- `deferred_jobs[]` — low-priority jobs delayed until queue drains
- `estimated_wait_times` — per-job ETA map
- `scheduler_report` — cycle summary (throughput, preemption events, SLA hits)

## Priority Classes

```
IMMEDIATE (execute now, preempt everything):
  - priority_tier == "critical"
  - active_campaign == true AND priority_tier >= "high"
  - breaking_story_flag == true

HIGH (next available slot, no preemption):
  - priority_tier == "high"
  - reply_to_verified_journalist == true

STANDARD (normal queue):
  - priority_tier == "medium"
  - scheduled_distribution tasks

LOW (batch, run when idle):
  - priority_tier == "low"
  - analytics, feedback processing, simulation sweeps

DEFERRED (pause until queue < threshold):
  - priority_tier == "ignore"
  - maintenance tasks
  - background model warm-up
```

## Preemption Rules

```
PREEMPT if:
  incoming.priority == IMMEDIATE
  AND current_job.priority <= STANDARD
  → suspend current_job (checkpoint state)
  → execute incoming job
  → resume current_job after completion

NEVER PREEMPT:
  - publish_gatekeeper_agent (final gate must complete atomically)
  - credibility_guard_agent mid-check (corruption risk)
  - active WebSocket reply transmissions
```

## Backpressure Handling

```
IF queue_depth > 100:
  → drop all DEFERRED jobs
  → downgrade LOW → DEFERRED
  → alert observability_agent

IF queue_depth > 250:
  → activate emergency mode
  → route only IMMEDIATE + HIGH
  → escalate to human operator
```

## Constraints
- Scheduler loop must complete within 50ms per cycle
- Never reorder jobs of equal priority (FIFO within tier)
- Always preserve job context for preempted tasks (stateful suspend/resume)
- Priority decisions are auditable — all changes logged to observability_agent
