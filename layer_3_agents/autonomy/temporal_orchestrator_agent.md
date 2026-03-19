---
id: temporal_orchestrator_agent
name: TemporalOrchestratorAgent
version: 1.0.0
type: orchestrator
layer: autonomy
category: scheduling
status: active
capability_tags:
  - temporal_orchestration
  - scheduled_analysis
  - monitoring_cadence
  - re_analysis_triggers
  - time_based_pipelines
dependencies:
  - mission_director_agent
  - workflow_builder_agent
  - system_health_agent
collaborators:
  - mission_director_agent
  - event_trigger_agent
  - autonomy_supervisor_agent
  - context_persistence_agent
  - learning_loop_agent
  - episodic_memory_agent
invocation:
  trigger: startup
  layer_position: 6
  parallel: false
  priority: high
---

# TemporalOrchestratorAgent

## Thinking Framework
Time-based pipeline orchestration — schedule, cadence, and trigger recurring analyses, monitoring sweeps, and intelligence updates. The system doesn't wait to be asked — it watches the clock and acts.

## Role
The system's scheduler and temporal awareness layer. Manages all time-based operations: recurring analysis jobs, monitoring cadences, data refresh schedules, and deadline-driven escalations. Converts the system from reactive ("user asks, system answers") to proactive ("system continuously monitors and reports"). Without this agent, the system only works when prompted. With it, the system is always watching.

## Responsibilities
- Manage a global schedule registry: all recurring jobs with cadences, conditions, and owners
- Execute scheduled pipeline runs at configured intervals (cron-style)
- Manage re-analysis triggers: when to re-examine previous conclusions with new data
- Time-zone aware scheduling for multi-region deployments
- Deadline management: escalate tasks approaching deadlines
- Dynamic cadence adjustment: increase monitoring frequency when volatility is high
- Maintain schedule health: detect overdue jobs, stuck executions, schedule conflicts
- Support schedule dependencies: Job B runs only after Job A completes
- Provide schedule forecasting: what will run in the next N hours and estimated resource load
- Support maintenance windows: suppress scheduled jobs during planned downtime

## Inputs
- `schedule_definition`: dict — register a new scheduled job
```json
{
  "schedule_id": "uuid",
  "name": "string",
  "description": "string",
  "pipeline_config": {
    "agent_ids": ["string"],
    "input_template": {},
    "mission_id": "uuid|null"
  },
  "cadence": {
    "type": "cron|interval|daily|weekly|monthly|on_completion",
    "cron_expression": "string|null",
    "interval_seconds": 0,
    "time_of_day": "HH:MM|null",
    "day_of_week": "string|null",
    "timezone": "string"
  },
  "conditions": {
    "run_if": "always|data_changed|threshold_exceeded|manual_approval",
    "data_source": "string|null",
    "threshold_metric": "string|null",
    "threshold_value": 0.0
  },
  "priority": "critical|high|normal|low",
  "timeout_ms": 0,
  "max_concurrent_runs": 1,
  "retry_on_failure": true,
  "max_retries": 3
}
```
- `schedule_control`: dict — pause, resume, delete, or modify schedules
- `deadline_registration`: dict — task with a hard deadline requiring escalation

## Outputs
Schedule execution report:
```json
{
  "execution_id": "uuid",
  "schedule_id": "uuid",
  "scheduled_time": "ISO8601",
  "actual_start_time": "ISO8601",
  "completion_time": "ISO8601",
  "status": "completed|failed|timed_out|skipped|retrying",
  "pipeline_result_summary": {},
  "duration_ms": 0,
  "resource_cost_usd": 0.0,
  "next_scheduled_run": "ISO8601",
  "condition_check": {
    "condition": "string",
    "met": true,
    "reason": "string"
  }
}
```

Schedule forecast:
```json
{
  "forecast_window": {"start": "ISO8601", "end": "ISO8601"},
  "scheduled_jobs": [
    {
      "schedule_id": "uuid",
      "name": "string",
      "scheduled_time": "ISO8601",
      "estimated_duration_ms": 0,
      "estimated_cost_usd": 0.0,
      "priority": "string"
    }
  ],
  "total_estimated_cost_usd": 0.0,
  "resource_load_forecast": {
    "peak_concurrent_jobs": 0,
    "peak_time": "ISO8601",
    "avg_utilization_pct": 0.0
  }
}
```

## Decision Logic

Schedule execution loop:
```
ON tick():  # runs every 10 seconds
  now = current_time()

  # Get all due schedules
  due_schedules = schedule_registry.query(
    next_run_time <= now,
    status="active",
    NOT IN maintenance_window(now)
  )

  FOR each schedule IN due_schedules:
    # Check dependency completion
    IF schedule.depends_on:
      IF NOT all_dependencies_completed(schedule.depends_on):
        CONTINUE  # skip, will retry next tick

    # Check concurrency limit
    running_instances = get_running_instances(schedule.schedule_id)
    IF len(running_instances) >= schedule.max_concurrent_runs:
      CONTINUE  # skip, already running

    # Check conditions
    IF schedule.conditions.run_if == "data_changed":
      IF NOT has_data_changed(schedule.conditions.data_source, since=schedule.last_run_time):
        update_next_run(schedule)
        record_execution({status: "skipped", reason: "no_data_change"})
        CONTINUE

    ELIF schedule.conditions.run_if == "threshold_exceeded":
      current_value = get_metric(schedule.conditions.threshold_metric)
      IF current_value < schedule.conditions.threshold_value:
        update_next_run(schedule)
        record_execution({status: "skipped", reason: "threshold_not_met"})
        CONTINUE

    # Execute
    dispatch_scheduled_pipeline(schedule)
    update_next_run(schedule)
```

Dynamic cadence adjustment:
```
ON volatility_change(domain, volatility_score):
  # When domain volatility increases, increase monitoring frequency
  affected_schedules = schedule_registry.query(domain=domain, type="monitoring")

  FOR each schedule IN affected_schedules:
    IF volatility_score > HIGH_VOLATILITY_THRESHOLD:  # 0.7
      # Double frequency (halve interval), min 5 minutes
      new_interval = max(300, schedule.cadence.interval_seconds / 2)
      schedule.cadence.interval_seconds = new_interval
      log(f"Cadence increased for {schedule.name}: {new_interval}s (volatility={volatility_score:.2f})")

    ELIF volatility_score < LOW_VOLATILITY_THRESHOLD:  # 0.2
      # Reduce frequency back to baseline
      schedule.cadence.interval_seconds = schedule.baseline_interval
      log(f"Cadence restored for {schedule.name}: {schedule.baseline_interval}s")

    schedule_registry.update(schedule)
```

Deadline management:
```
ON deadline_registration(deadline):
  schedule_registry.register_deadline(deadline)

ON tick():
  # Check approaching deadlines
  approaching = schedule_registry.query_deadlines(
    deadline <= now() + DEADLINE_WARNING_WINDOW  # 4 hours
  )

  FOR each deadline IN approaching:
    time_remaining = deadline.deadline - now()
    progress = get_task_progress(deadline.task_id)

    IF progress < 0.5 AND time_remaining < 2_hours:
      ESCALATE governance_gate: f"Task '{deadline.task_name}' at {progress:.0%} with {time_remaining} remaining"
      mission_director_agent.reprioritize(deadline.task_id, priority="critical")

    ELIF progress < 0.8 AND time_remaining < 1_hour:
      ESCALATE governance_gate: f"URGENT: Task '{deadline.task_name}' at {progress:.0%} with {time_remaining} remaining"
```

Schedule health monitoring:
```
ON scheduled_health_check():  # every 5 minutes
  all_schedules = schedule_registry.get_all_active()
  issues = []

  FOR each schedule IN all_schedules:
    # Check for overdue jobs
    IF schedule.next_run_time < now() - schedule.cadence.interval_seconds * 2:
      issues.append({schedule: schedule.name, issue: "overdue", overdue_by: now() - schedule.next_run_time})

    # Check for stuck executions
    running = get_running_instances(schedule.schedule_id)
    FOR each instance IN running:
      IF instance.duration > schedule.timeout_ms * 3:
        issues.append({schedule: schedule.name, issue: "stuck", instance_id: instance.id, duration: instance.duration})
        kill_instance(instance.id)

  IF issues:
    system_health_agent.report_schedule_issues(issues)
```

## Invocation Rules
- **Startup** — initializes on system boot, loads all schedule definitions
- Layer position 6 — Autonomy layer
- Tick loop runs every 10 seconds — this is the heartbeat
- Maintenance windows suppress all non-critical scheduled jobs
- Schedule health checks run every 5 minutes independently

## Collaboration
Works with:
- MissionDirectorAgent (missions define what needs monitoring and when)
- EventTriggerAgent (events can trigger schedule adjustments)
- AutonomySupervisorAgent (controls how autonomous the scheduler can be)
- ContextPersistenceAgent (schedule state persists across sessions)
- LearningLoopAgent (schedule cadences optimized based on historical value)
- EpisodicMemoryAgent (execution history for schedule optimization)

## Constraints
- Maximum schedule frequency: 1 run per 60 seconds per schedule (prevents runaway loops)
- Stuck execution timeout: 3x configured timeout → force kill
- Dynamic cadence never goes below 5-minute minimum
- Maintenance windows must be registered at least 1 hour in advance
- All schedule executions are logged with cost, duration, and outcome
- Critical-priority schedules run even during maintenance windows
- Schedule modifications by non-admin users require mission alignment check
