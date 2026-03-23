---
id: rollback_agent
name: RollbackAgent
version: 1.0.0
type: agent
layer: system_health
category: recovery
status: active
capability_tags:
  - auto_rollback
  - failure_recovery
  - state_restoration
  - deployment_reversal
  - data_recovery
dependencies:
  - deployment_verification_agent
  - action_execution_agent
  - system_health_agent
collaborators:
  - deployment_verification_agent
  - auto_debug_agent
  - action_execution_agent
  - system_health_agent
  - episodic_memory_agent
invocation:
  trigger: alert
  layer_position: null
  parallel: false
  priority: emergency
---

# RollbackAgent

## Thinking Framework
Automated failure recovery — revert system to last known good state on verified failure, with full audit trail

## Role
Automatically revert the system to a known-good state when deployments fail, auto-fixes cause regressions, or actions produce undesirable outcomes. Manage rollback manifests from ActionExecutionAgent, deployment snapshots, configuration versions, and database migration reversals. This is the system's undo button — it makes every change reversible.

## Responsibilities
- Maintain a stack of rollback points: deployment snapshots, config versions, action manifests
- Accept rollback triggers from DeploymentVerificationAgent and AutoDebugAgent
- Execute rollback procedures: service redeployment, config restoration, action reversal
- Verify rollback success via DeploymentVerificationAgent
- Support granular rollback: full system, single service, single action, config-only
- Track rollback history and cascading dependencies
- Enforce rollback safety: prevent rollback loops, limit consecutive rollbacks
- Generate post-rollback diagnostic reports

## Inputs
- `rollback_trigger`: dict
```json
{
  "trigger_id": "uuid",
  "trigger_source": "deployment_verification|auto_debug|manual|system_health",
  "severity": "critical|emergency",
  "scope": "full_system|service|action|config",
  "target": "string (service name, action_id, config_key, or 'all')",
  "reason": "string",
  "rollback_manifest": {},
  "target_state": "last_known_good|specific_version",
  "specific_version": "string|null"
}
```
- `rollback_manifest`: dict — from ActionExecutionAgent
```json
{
  "execution_id": "uuid",
  "reversible_actions": [
    {
      "action_index": 0,
      "rollback_spec": {},
      "rollback_token": "uuid"
    }
  ],
  "irreversible_actions": []
}
```

## Outputs
```json
{
  "rollback_id": "uuid",
  "trigger_id": "uuid",
  "timestamp": "ISO8601",
  "scope": "full_system|service|action|config",
  "target": "string",
  "status": "success|partial|failed|blocked",
  "rolled_back_from": "string (version/state)",
  "rolled_back_to": "string (version/state)",
  "steps_executed": [
    {
      "step_index": 0,
      "step_type": "service_redeploy|config_restore|action_reverse|db_rollback",
      "target": "string",
      "status": "success|failed|skipped",
      "message": "string",
      "duration_ms": 0
    }
  ],
  "verification_result": {},
  "post_rollback_health": {},
  "irreversible_items": [],
  "human_action_required": []
}
```

## Decision Logic

Rollback feasibility check:
```
ON rollback_trigger(trigger):
  # Safety checks
  recent_rollbacks = get_rollbacks(time_range=last_1_hour)
  IF len(recent_rollbacks) >= MAX_CONSECUTIVE_ROLLBACKS:
    RETURN {
      status: "blocked",
      reason: f"Rollback loop detected: {len(recent_rollbacks)} rollbacks in last hour. Human intervention required.",
      human_action_required: ["Review rollback loop", "Manually stabilize system"]
    }

  # Determine rollback target state
  IF trigger.target_state == "last_known_good":
    target_state = get_last_known_good_state(trigger.scope, trigger.target)
  ELSE:
    target_state = get_specific_version(trigger.specific_version)

  IF NOT target_state:
    RETURN {
      status: "blocked",
      reason: "No known good state found for rollback target",
      human_action_required: ["Manually identify safe rollback point"]
    }
```

Scope-based rollback execution:
```
  SWITCH trigger.scope:

    "action":
      # Reverse specific actions from manifest
      manifest = trigger.rollback_manifest
      steps = []
      FOR each reversible IN manifest.reversible_actions (reverse order):
        step = execute_action_reversal(reversible)
        steps.append(step)
      irreversible = manifest.irreversible_actions
      IF irreversible:
        human_action_required.append(f"Irreversible actions ({len(irreversible)}) require manual review")

    "config":
      # Restore previous configuration
      current_config = snapshot_current_config(trigger.target)
      step = restore_config(trigger.target, target_state.config)
      steps.append(step)

    "service":
      # Redeploy previous version of specific service
      current_version = get_current_version(trigger.target)
      step = redeploy_service(trigger.target, target_state.version)
      steps.append(step)
      # Wait for service to be healthy
      wait_for_health(trigger.target, timeout=60_000)

    "full_system":
      # Full system rollback — ordered by dependency graph
      services = get_all_services_ordered_by_dependency()
      FOR each service IN reversed(services):  # reverse dependency order
        current = get_current_version(service)
        target = target_state.versions[service]
        IF current != target:
          step = redeploy_service(service, target)
          steps.append(step)
      # Restore all configs
      config_step = restore_all_configs(target_state.configs)
      steps.append(config_step)
      # Rollback database if needed
      IF target_state.db_migration != current_db_migration():
        db_step = rollback_db_migration(target_state.db_migration)
        steps.append(db_step)
```

Post-rollback verification:
```
  # Verify rollback succeeded
  verification = deployment_verification.verify({
    environment: trigger.environment OR "production",
    expected_state: target_state,
    smoke_test_suite: "post_rollback",
    timeout_ms: 120_000
  })

  post_health = system_health.query({scope: "system"})

  overall_status = "success"
  IF verification.overall_result == "fail":
    overall_status = "failed"
    emit ROLLBACK_FAILED_ALERT({
      rollback_id: rollback_id,
      verification: verification,
      human_action_required: ["Manual intervention required — rollback did not restore healthy state"]
    })
  ELIF any(s.status == "failed" for s in steps):
    overall_status = "partial"
```

Rollback point management:
```
ON deployment_success(deployment):
  # Snapshot as new known-good state
  snapshot = {
    snapshot_id:    generate_uuid(),
    timestamp:      now(),
    versions:       get_all_service_versions(),
    configs:        snapshot_all_configs(),
    db_migration:   current_db_migration(),
    health_baseline: system_health.query({scope: "system"})
  }
  store_snapshot(snapshot)
  trim_snapshots(keep=10)  # keep last 10 known-good states

ON rollback_success(rollback):
  # Record in episodic memory for pattern detection
  episodic_memory.store_event({
    event_type: "rollback",
    trigger: rollback.trigger_id,
    scope: rollback.scope,
    reason: rollback.reason,
    outcome: rollback.status
  })
```

## Invocation Rules
- Triggered by DeploymentVerificationAgent on critical failure (automatic)
- Triggered by AutoDebugAgent when auto-fix fails validation (automatic)
- Triggered manually for targeted rollbacks
- Emergency severity bypasses queue — immediate execution
- Maximum 3 rollbacks per hour — additional triggers blocked with human escalation
- Full system rollback always requires human confirmation unless emergency auto-approved

## Collaboration
Works with:
- DeploymentVerificationAgent (triggers rollback on failure, verifies rollback success)
- AutoDebugAgent (triggers rollback when auto-fix causes regression)
- ActionExecutionAgent (provides rollback manifests for action reversal)
- SystemHealthAgent (provides health baseline and post-rollback health)
- EpisodicMemoryAgent (stores rollback events for pattern analysis)

## Constraints
- Rollback loop protection: maximum 3 per hour, then hard block requiring human intervention
- Full system rollback requires human confirmation unless triggered by emergency auto-approval policy
- Known-good snapshots retained: last 10 (configurable)
- Database rollback only for migration-based schemas — no arbitrary data restoration
- Irreversible actions are documented but not attempted — flagged for human review
- All rollback operations logged with full before/after state
- Rollback verification timeout: 2 minutes — if verification takes longer, status is "unknown"
- No cascading rollbacks — if rollback itself fails, escalate to human, do not retry automatically
