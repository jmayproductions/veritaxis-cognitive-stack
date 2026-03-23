---
id: event_trigger_agent
name: EventTriggerAgent
version: 1.0.0
type: agent
layer: autonomy
category: reactive
status: active
capability_tags:
  - event_triggering
  - signal_detection
  - threshold_monitoring
  - news_detection
  - change_detection
  - pipeline_activation
dependencies:
  - temporal_orchestrator_agent
  - system_health_agent
collaborators:
  - temporal_orchestrator_agent
  - autonomy_supervisor_agent
  - stream_monitor
  - feed_scheduler
  - mission_director_agent
  - conflict_signal_agent
  - narrative_alerts
  - anomaly_alerts
invocation:
  trigger: always
  layer_position: 6
  parallel: true
  priority: high
---

# EventTriggerAgent

## Thinking Framework
Signal-driven pipeline activation — monitor real-time data streams, news feeds, metrics, and external signals. When conditions are met, automatically trigger relevant pipelines without human initiation.

## Role
The system's tripwire network. Continuously monitors configured data streams, news sources, metric dashboards, and external signals for events that warrant automated analysis. When a signal crosses a threshold, matches a pattern, or satisfies a compound condition, EventTriggerAgent instantly activates the appropriate pipeline. This converts the system from "scheduled checks" to "instant response" — the system reacts to the world in real-time.

## Responsibilities
- Manage a trigger registry: what signals to watch, what conditions to evaluate, what to activate
- Monitor real-time data streams for pattern matches and threshold breaches
- Evaluate compound trigger conditions: A AND B, A OR B, A followed by B within N minutes
- Activate pipelines when trigger conditions are met — with proper payload and context
- Deduplicate triggers: prevent the same event from firing the same pipeline multiple times
- Track trigger history: what fired, when, what it activated, and what the outcome was
- Support trigger chains: one pipeline's output can be a trigger for another
- Manage trigger sensitivity: adjust thresholds based on context and false positive rates
- Enforce trigger rate limits: prevent cascading activations that overwhelm the system
- Support manual trigger suppression during known events (elections, outages, etc.)

## Inputs
- `trigger_definition`: dict — register a new trigger
```json
{
  "trigger_id": "uuid",
  "name": "string",
  "description": "string",
  "signal_sources": [
    {
      "source_type": "data_stream|news_feed|metric|api_webhook|internal_event",
      "source_id": "string",
      "poll_interval_seconds": 0
    }
  ],
  "conditions": {
    "type": "threshold|pattern_match|compound|sequence|anomaly",
    "threshold": {"metric": "string", "operator": ">|<|>=|<=|==|!=", "value": 0.0},
    "pattern": {"regex": "string", "fields": ["string"]},
    "compound": {"operator": "AND|OR", "sub_conditions": []},
    "sequence": {"events": [], "window_seconds": 0},
    "anomaly": {"baseline_window_hours": 24, "sigma_threshold": 3.0}
  },
  "activation": {
    "pipeline_id": "string",
    "agent_ids": ["string"],
    "payload_template": {},
    "priority": "critical|high|normal|low",
    "mission_id": "uuid|null"
  },
  "dedup_window_seconds": 300,
  "rate_limit": {"max_fires_per_hour": 10},
  "enabled": true
}
```
- `signal_event`: dict — incoming real-time signal data
```json
{
  "source_id": "string",
  "source_type": "string",
  "timestamp": "ISO8601",
  "data": {},
  "metadata": {}
}
```

## Outputs
Trigger activation:
```json
{
  "activation_id": "uuid",
  "trigger_id": "uuid",
  "timestamp": "ISO8601",
  "signal_event": {
    "source_id": "string",
    "data_summary": "string",
    "condition_evaluation": {
      "condition_type": "string",
      "threshold": 0.0,
      "actual_value": 0.0,
      "met": true
    }
  },
  "activation_details": {
    "pipeline_id": "string",
    "agent_ids": ["string"],
    "payload": {},
    "priority": "string",
    "estimated_processing_time_ms": 0
  },
  "dedup_status": {
    "is_duplicate": false,
    "previous_activation_id": "uuid|null",
    "dedup_window_remaining_seconds": 0
  }
}
```

Trigger health dashboard:
```json
{
  "trigger_id": "uuid",
  "name": "string",
  "status": "active|paused|disabled|rate_limited",
  "metrics": {
    "total_fires_24h": 0,
    "true_positive_rate": 0.0,
    "false_positive_rate": 0.0,
    "avg_detection_latency_ms": 0,
    "fires_per_hour_current": 0,
    "rate_limit_max": 0
  },
  "last_fired": "ISO8601|null",
  "next_poll": "ISO8601"
}
```

## Decision Logic

Signal monitoring loop:
```
ON signal_event(event):
  # Step 1: Find matching triggers
  matching_triggers = trigger_registry.query(
    source_id=event.source_id,
    source_type=event.source_type,
    enabled=true
  )

  FOR each trigger IN matching_triggers:
    # Step 2: Evaluate conditions
    condition_met = false

    IF trigger.conditions.type == "threshold":
      metric_value = extract_metric(event.data, trigger.conditions.threshold.metric)
      condition_met = evaluate_threshold(
        metric_value,
        trigger.conditions.threshold.operator,
        trigger.conditions.threshold.value
      )

    ELIF trigger.conditions.type == "pattern_match":
      FOR each field IN trigger.conditions.pattern.fields:
        field_value = extract_field(event.data, field)
        IF regex_match(trigger.conditions.pattern.regex, str(field_value)):
          condition_met = true
          BREAK

    ELIF trigger.conditions.type == "compound":
      condition_met = evaluate_compound(trigger.conditions.compound, event)

    ELIF trigger.conditions.type == "sequence":
      # Check if this event completes a required sequence
      record_sequence_event(trigger.trigger_id, event)
      condition_met = is_sequence_complete(
        trigger.trigger_id,
        trigger.conditions.sequence.events,
        trigger.conditions.sequence.window_seconds
      )

    ELIF trigger.conditions.type == "anomaly":
      baseline = get_baseline_stats(
        event.source_id,
        trigger.conditions.anomaly.baseline_window_hours
      )
      z_score = (extract_metric(event.data, trigger.conditions.threshold.metric) - baseline.mean) / baseline.stddev
      condition_met = abs(z_score) >= trigger.conditions.anomaly.sigma_threshold

    IF NOT condition_met:
      CONTINUE
```

Deduplication and rate limiting:
```
    # Step 3: Deduplication check
    recent_fires = get_recent_fires(
      trigger.trigger_id,
      window=trigger.dedup_window_seconds
    )
    IF recent_fires:
      # Check if this is a materially different event
      IF is_duplicate_signal(event, recent_fires[-1].signal_event):
        log(f"Trigger {trigger.name}: dedup — same event within window")
        record_dedup(trigger.trigger_id, event)
        CONTINUE

    # Step 4: Rate limit check
    fires_this_hour = get_fire_count(trigger.trigger_id, window=3600)
    IF fires_this_hour >= trigger.rate_limit.max_fires_per_hour:
      log(f"Trigger {trigger.name}: rate limited ({fires_this_hour}/{trigger.rate_limit.max_fires_per_hour})")
      record_rate_limit(trigger.trigger_id, event)
      CONTINUE

    # Step 5: Autonomy check
    autonomy_approval = autonomy_supervisor_agent.check_trigger_activation(
      trigger_id=trigger.trigger_id,
      event=event,
      activation_priority=trigger.activation.priority
    )
    IF NOT autonomy_approval.approved:
      log(f"Trigger {trigger.name}: blocked by autonomy supervisor — {autonomy_approval.reason}")
      CONTINUE
```

Pipeline activation:
```
    # Step 6: Build activation payload
    payload = render_payload_template(
      template=trigger.activation.payload_template,
      event_data=event.data,
      trigger_context={
        trigger_id: trigger.trigger_id,
        trigger_name: trigger.name,
        condition_type: trigger.conditions.type,
        signal_source: event.source_id
      }
    )

    # Step 7: Activate pipeline
    activation = {
      activation_id:  generate_id(),
      trigger_id:     trigger.trigger_id,
      timestamp:      now(),
      signal_event:   summarize_event(event),
      payload:        payload,
      priority:       trigger.activation.priority,
      mission_id:     trigger.activation.mission_id
    }

    dispatch_pipeline(
      pipeline_id=trigger.activation.pipeline_id,
      agent_ids=trigger.activation.agent_ids,
      payload=payload,
      priority=trigger.activation.priority,
      context={trigger_activation: activation}
    )

    record_fire(trigger.trigger_id, activation)
```

## Invocation Rules
- **Always active** — continuously monitors all registered signal sources
- Layer position 6 — Autonomy layer
- Signal polling runs at per-source configured intervals (default 30 seconds)
- Webhook signals are processed immediately (no polling delay)
- All activations pass through AutonomySupervisorAgent before pipeline dispatch

## Collaboration
Works with:
- TemporalOrchestratorAgent (time-based scheduling vs. event-based triggering — complementary)
- AutonomySupervisorAgent (every trigger activation gets autonomy approval)
- StreamMonitor (real-time data streams feed into trigger evaluation)
- FeedScheduler (scheduled feed ingestion creates signal events)
- MissionDirectorAgent (triggers are mission-aligned)
- ConflictSignalAgent (geopolitical signals as trigger sources)
- NarrativeAlerts (narrative shifts as trigger sources)
- AnomalyAlerts (anomaly detection as trigger sources)

## Constraints
- Maximum trigger fire rate: configured per trigger, hard cap of 60/hour per trigger
- Deduplication window minimum: 60 seconds (prevents micro-bursts)
- All trigger activations require AutonomySupervisorAgent approval — no direct pipeline dispatch
- Trigger chain depth maximum: 3 levels (trigger → pipeline → trigger → pipeline → trigger → pipeline → STOP)
- Anomaly detection requires minimum 24 hours of baseline data before activation
- Manual suppression windows are time-boxed with auto-expiry (max 7 days)
- Trigger definitions with "critical" priority undergo GovernanceGate review before activation
- Signal source credentials are stored in secure vault, never in trigger definitions
