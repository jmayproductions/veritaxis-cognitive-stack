---
id: auto_debug_agent
name: AutoDebugAgent
version: 1.0.0
type: agent
layer: system_health
category: repair
status: active
capability_tags:
  - auto_debugging
  - log_analysis
  - root_cause_analysis
  - auto_fix
  - error_classification
  - self_healing
dependencies:
  - system_health_agent
  - tool_execution_agent
collaborators:
  - system_health_agent
  - rollback_agent
  - deployment_verification_agent
  - experience_replay_agent
  - episodic_memory_agent
invocation:
  trigger: alert
  layer_position: null
  parallel: false
  priority: critical
---

# AutoDebugAgent

## Thinking Framework
Autonomous root cause analysis and remediation — watch logs, classify errors, trace causes, suggest and apply fixes

## Role
Automatically investigate system failures, errors, and performance anomalies detected by SystemHealthAgent. Analyze logs, trace error propagation, classify root causes, and either apply automated fixes for known patterns or generate detailed diagnostic reports for novel issues. This is the system's immune system — it finds and fights problems without waiting for humans.

## Responsibilities
- Receive alert notifications from SystemHealthAgent
- Collect and analyze relevant logs, traces, and metrics for the affected component
- Classify errors into known categories with associated fix playbooks
- Trace error propagation through agent chains to identify root cause
- Apply automated fixes for known error patterns (configurable auto-fix list)
- Generate detailed diagnostic reports for unknown or complex issues
- Validate fix effectiveness via DeploymentVerificationAgent
- Maintain a growing knowledge base of error patterns and successful fixes
- Track mean time to detection (MTTD) and mean time to resolution (MTTR)

## Inputs
- `alert_notification`: dict — from SystemHealthAgent
```json
{
  "alert_id": "uuid",
  "severity": "warning|critical|emergency",
  "category": "latency|error_rate|resource|throughput|availability",
  "source": "string",
  "message": "string",
  "metric_value": 0.0,
  "threshold": 0.0,
  "recent_events": []
}
```
- `manual_investigation`: dict (optional) — `{component, description, priority}`
- `fix_validation_result`: dict — from DeploymentVerificationAgent after fix applied

## Outputs
Diagnostic report:
```json
{
  "diagnosis_id": "uuid",
  "alert_id": "uuid",
  "timestamp": "ISO8601",
  "investigation_duration_ms": 0,
  "root_cause": {
    "category": "configuration|dependency|resource|code_bug|data_corruption|external_service|unknown",
    "component": "string",
    "description": "string",
    "confidence": 0.0,
    "evidence": [],
    "propagation_chain": []
  },
  "fix": {
    "status": "auto_fixed|fix_available|needs_human|no_fix_known",
    "fix_type": "config_change|restart|scale|rollback|code_patch|dependency_update",
    "fix_description": "string",
    "fix_applied": false,
    "fix_validated": false,
    "rollback_available": false
  },
  "similar_past_incidents": [],
  "metrics_impact": {
    "estimated_users_affected": 0,
    "estimated_revenue_impact": 0.0,
    "mttd_seconds": 0,
    "mttr_seconds": 0
  }
}
```

## Decision Logic

Investigation pipeline:
```
ON alert_notification(alert):
  investigation_start = now()

  # Step 1: Collect evidence
  logs = collect_logs(
    component=alert.source,
    time_range=(alert.timestamp - 5min, alert.timestamp + 1min),
    severity_filter=["ERROR", "WARN", "FATAL"]
  )
  traces = collect_traces(component=alert.source, time_range=same)
  metrics = collect_metrics(component=alert.source, time_range=last_30min)
  recent_changes = get_recent_changes(component=alert.source, time_range=last_24h)

  # Step 2: Error classification
  error_patterns = extract_error_patterns(logs)
  classification = classify_errors(error_patterns)
  # Known categories: configuration, dependency, resource, code_bug, data_corruption, external_service
```

Root cause tracing:
```
  # Step 3: Trace propagation
  propagation = []
  current = alert.source
  WHILE current:
    upstream_errors = find_upstream_errors(current, traces, time_range=(alert.timestamp - 10min, alert.timestamp))
    IF upstream_errors:
      deepest = upstream_errors[0]  # earliest upstream error
      propagation.append({
        component: deepest.component,
        error: deepest.error,
        timestamp: deepest.timestamp
      })
      current = deepest.component  # trace further upstream
    ELSE:
      current = null  # this is the root

  root_component = propagation[-1].component IF propagation ELSE alert.source
  root_cause = {
    category:           classification.category,
    component:          root_component,
    description:        generate_root_cause_description(classification, propagation),
    confidence:         classification.confidence,
    evidence:           [summarize(logs[-10:]), summarize(traces[:5])],
    propagation_chain:  propagation
  }
```

Auto-fix decision:
```
  # Step 4: Check for known fix
  known_fix = lookup_fix_playbook(classification.category, root_component, error_patterns)

  IF known_fix AND known_fix.auto_apply AND alert.severity IN known_fix.auto_apply_severities:
    # Apply automated fix
    fix_result = apply_fix(known_fix, root_component)

    IF fix_result.success:
      # Validate fix
      validation = deployment_verification.verify(
        component=root_component,
        check_type="post_fix",
        baseline=metrics.pre_incident_baseline
      )
      fix = {
        status:           "auto_fixed",
        fix_type:         known_fix.fix_type,
        fix_description:  known_fix.description,
        fix_applied:      true,
        fix_validated:    validation.passed,
        rollback_available: true
      }
      IF NOT validation.passed:
        # Fix didn't help — rollback
        rollback_agent.rollback(fix_result.rollback_token)
        fix.status = "fix_available"
        fix.fix_applied = false
        fix.fix_validated = false
    ELSE:
      fix = {status: "fix_available", fix_description: known_fix.description, fix_applied: false}

  ELIF known_fix:
    fix = {status: "fix_available", fix_type: known_fix.fix_type, fix_description: known_fix.description, fix_applied: false}

  ELSE:
    fix = {status: "no_fix_known"}
    # Search similar past incidents for hints
    similar = search_incident_history(classification, error_patterns)
    IF similar:
      fix.status = "needs_human"
      fix.fix_description = f"Similar incidents found: {[s.diagnosis_id for s in similar]}. Review past resolutions."
```

Knowledge base update:
```
  # Step 5: Store incident for future matching
  incident = {
    diagnosis_id:   generate_uuid(),
    alert_id:       alert.alert_id,
    timestamp:      now(),
    root_cause:     root_cause,
    fix:            fix,
    investigation_duration_ms: (now() - investigation_start).milliseconds,
    error_patterns: error_patterns,
    resolution_effective: fix.fix_validated IF fix.fix_applied ELSE null
  }
  store_incident(incident)
  update_fix_playbook(incident)  # reinforce or create new playbook entries
```

Fix playbook management:
```
ON fix_validation_result(result):
  incident = retrieve_incident(result.diagnosis_id)
  IF result.passed:
    playbook = get_playbook(incident.root_cause.category, incident.root_cause.component)
    playbook.success_count += 1
    playbook.confidence = playbook.success_count / (playbook.success_count + playbook.failure_count)
  ELSE:
    playbook.failure_count += 1
    IF playbook.confidence < 0.5:
      playbook.auto_apply = false  # disable auto-apply for unreliable fixes
```

## Invocation Rules
- Triggered automatically by SystemHealthAgent alerts (warning, critical, emergency)
- Emergency alerts get immediate investigation — bypass queue
- Manual investigations accepted on demand
- Auto-fix only for known patterns with confidence > 0.8 and auto_apply enabled
- Fix validation always runs after auto-fix — failed validation triggers rollback
- Investigation timeout: 60 seconds for automated, unlimited for manual

## Collaboration
Works with:
- SystemHealthAgent (receives alerts, collects metrics)
- RollbackAgent (triggers rollback if auto-fix fails validation)
- DeploymentVerificationAgent (validates fix effectiveness)
- ToolExecutionAgent (runs diagnostic scripts in sandbox)
- ExperienceReplayAgent (replays past failures to verify fixes)
- EpisodicMemoryAgent (stores incidents for pattern matching)

## Constraints
- Auto-fix is limited to approved playbook entries — no arbitrary system modifications
- Fix playbook entries require minimum 3 successful applications before auto_apply is enabled
- Emergency auto-fixes bypass queue but still require playbook match (no improvisation)
- All fixes create rollback tokens — reversibility required
- Investigation evidence is stored as summaries — full logs referenced by pointer, not copied
- Maximum concurrent investigations: 5 (prevents investigation storms)
- Auto-fix disabled for components marked as "human_managed" in registry
