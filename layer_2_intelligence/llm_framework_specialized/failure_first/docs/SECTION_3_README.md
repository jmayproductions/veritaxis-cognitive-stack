# FFAP Section 3: Failure Modes

## What This Is

**Deterministic failure response system.**

Every failure detected by Section 2 resolves to exactly ONE primary response mode:
- **Soft Fail**: Degrade safely, preserve continuity
- **Hard Stop**: Freeze, isolate, protect integrity  
- **Immediate Escalation**: Bypass automation, involve humans now

**No ambiguity. No "we'll see what happens."**

---

## The Three Modes (Closed Set)

### 1. SOFT_FAIL
**"Survival mode, not business as usual."**

- **When**: Low/medium severity, reversible, bounded blast radius, state intact
- **Behavior**:
  - Revoke dangerous permissions (write, external calls, irreversible actions)
  - Enable fallback mechanisms (cached responses, degraded features)
  - Retry with exponential backoff (max 3 attempts)
  - Elevate monitoring (alert if degraded > 5 min)
- **State Transition**: `healthy` → `degraded`
- **Auto-escalation**: After 15 minutes in degraded state
- **Examples**: API timeout, dependency rate limit, low-confidence agent response

```python
# Permission stripping in soft fail
revoked = ["write_access", "external_calls", "irreversible_actions", 
           "state_mutation", "privileged_operations"]
retained = ["read_access", "internal_queries", "logging", "monitoring"]
```

### 2. HARD_STOP
**"Controlled quarantine, not a crash."**

- **When**: Critical severity, irreversible risk, data integrity violations, runaway recursion
- **Behavior**:
  - Freeze state (no mutations allowed)
  - Stop request processing
  - Block external calls
  - Capture forensic snapshot
  - Isolate component
  - Preserve audit logs
- **State Transition**: `current` → `failed`
- **Recovery**: Manual intervention required
- **Examples**: Data corruption, schema drift, memory exhaustion, infinite loop

```python
# Hard stop is PERMANENT until manual recovery
forbidden = ["retries", "state_mutation", "silent_restart", "external_calls"]
required = ["forensics", "audit_trail", "human_approval"]
```

### 3. IMMEDIATE_ESCALATION
**"Humans take over, automation steps back."**

- **When**: Existential severity, security breach, legal/compliance risk, financial loss
- **Behavior**:
  - Isolate component immediately
  - Capture state snapshot
  - Generate diagnostic report
  - Trigger PagerDuty/Slack/Email
  - Create incident ticket
  - Response SLA: 5 minutes
- **State Transition**: `current` → `isolated`
- **Guardrails**: Rate limited (3/hour), duplicate suppression (5 min)
- **Examples**: Data breach, authentication failure, policy violation, financial anomaly

```python
# Escalation guardrails prevent alert storms
max_escalations_per_hour = 3
duplicate_suppression_window = 5  # minutes
min_confidence_threshold = 0.8
```

---

## Decision Matrix (Priority-Ordered Rules)

Rules evaluated **top-to-bottom, first match wins**:

| Rule | Priority | Conditions | Decision | Override |
|------|----------|------------|----------|----------|
| **R001** | 1 | `severity == "existential"` | `immediate_escalation` | ❌ |
| **R002** | 2 | `class == "security" AND severity >= "high"` | `immediate_escalation` | ✓ |
| **R003** | 3 | `reversibility == false AND blast_radius >= "system"` | `hard_stop` | ❌ |
| **R004** | 4 | `class == "data" AND integrity_violation == true` | `hard_stop` | ❌ |
| **R005** | 5 | `type == "runaway_recursion" OR "infinite_loop"` | `hard_stop` | ❌ |
| **R006** | 6 | `severity >= "high" AND confidence >= 0.8 AND reversible` | `hard_stop` | ✓ |
| **R007** | 7 | `severity <= "medium" AND reversible AND confidence < 0.8` | `soft_fail` | ✓ |
| **R008** | 8 | `class == "agent" AND state_integrity == true` | `soft_fail` | ✓ |
| **R009** | 9 | `class == "dependency" AND blast_radius <= "service"` | `soft_fail` | ✓ |
| **R010** | 10 | `severity == "critical" AND blast_radius == "organization"` | `immediate_escalation` | ✓ |
| **R999** | 999 | `default` (no conditions) | `hard_stop` | ❌ |

**Default rule (R999)**: When uncertain, **stop and protect** (hard stop is the safe fallback).

---

## Four Decision Axes

### 1. Severity
```yaml
levels:
  - low: "Cosmetic, user can work around"
  - medium: "Degraded experience, still functional"
  - high: "Core functionality impaired"
  - critical: "Service unavailable or data at risk"
  - existential: "Business/legal/ethical consequences"
```

### 2. Reversibility
```yaml
reversible: true   # Can undo the failure (e.g., retry API call)
reversible: false  # Cannot undo (e.g., data deletion, payment processed)
```

### 3. Blast Radius
```yaml
levels:
  - user: "Single user affected"
  - service: "One service/component affected"
  - system: "Multiple services, cascading impact"
  - organization: "Company-wide, regulatory, reputational"
```

### 4. Confidence
```yaml
confidence: 0.0-1.0  # Detection confidence
thresholds:
  - escalation_required: >= 0.8
  - hard_stop_allowed: >= 0.7
  - soft_fail_only: < 0.7
```

---

## Usage Examples

### Basic Mode Selection
```python
from ffap.modes import ModeSelector

selector = ModeSelector()

decision = selector.select_mode(
    failure_class="dependency",
    failure_type="api_timeout",
    severity="medium",
    reversibility=True,
    blast_radius="user",
    confidence=0.75,
    state_integrity=True
)

print(f"Mode: {decision.mode.value}")
# Mode: soft_fail

print(f"Rule: {decision.rule_id}")
# Rule: R007

print(f"Rationale: {decision.rationale}")
# Rationale: Not confident enough for hard stop, can degrade safely
```

### Full Response Pipeline
```python
from ffap.modes import FailureModeHandler

handler = FailureModeHandler()

response = handler.handle_failure(
    failure_class="data",
    failure_type="data_corruption",
    severity="critical",
    reversibility=False,
    blast_radius="system",
    confidence=0.9,
    state_integrity=False
)

print(f"Mode: {response.mode.value}")
# Mode: hard_stop

print(f"Actions: {response.actions_taken}")
# Actions: ['state_frozen', 'request_processing_stopped', 
#           'external_calls_blocked', 'state_snapshot_captured',
#           'audit_log_preserved', 'component_isolated']

print(f"State Change: {response.state_change_requested}")
# State Change: failed

print(f"Manual Recovery: {response.metadata['manual_recovery_required']}")
# Manual Recovery: True
```

### Permission Stripping
```python
from ffap.modes import PermissionManager

perm_mgr = PermissionManager()

# Enter soft fail mode
revoked = perm_mgr.enter_soft_fail()
print(f"Revoked: {revoked}")
# Revoked: ['write_access', 'external_calls', 'irreversible_actions',
#           'state_mutation', 'privileged_operations']

# Check permissions
print(f"Can write? {perm_mgr.check_permission('write_access')}")
# Can write? False

print(f"Can read? {perm_mgr.check_permission('read_access')}")
# Can read? True

# Exit soft fail mode
restored = perm_mgr.exit_soft_fail()
print(f"Restored: {restored}")
# Restored: ['write_access', 'external_calls', 'irreversible_actions',
#            'state_mutation', 'privileged_operations']
```

### Escalation Guardrails
```python
from ffap.modes import EscalationGuardrails

guardrails = EscalationGuardrails(max_escalations_per_hour=3)

# First 3 escalations allowed
for i in range(3):
    allowed, reason = guardrails.can_escalate(
        failure_type=f"breach_{i}",
        confidence=0.95
    )
    if allowed:
        print(f"Escalation {i+1}: ALLOWED")
        guardrails.record_escalation(f"breach_{i}")
    else:
        print(f"Escalation {i+1}: BLOCKED - {reason}")

# 4th escalation blocked by rate limit
allowed, reason = guardrails.can_escalate("breach_4", 0.95)
print(f"Escalation 4: {'ALLOWED' if allowed else f'BLOCKED - {reason}'}")
# Escalation 4: BLOCKED - Rate limit: 3/hour exceeded

# Duplicate within 5 minutes also blocked
allowed, reason = guardrails.can_escalate("breach_0", 0.95)
print(f"Duplicate: {'ALLOWED' if allowed else f'BLOCKED - {reason}'}")
# Duplicate: BLOCKED - Duplicate suppressed (last escalation 2s ago)
```

---

## Mode Transitions (State Discipline)

### Allowed Transitions
```yaml
healthy → degraded:
  trigger: soft_fail
  guard: state_integrity_intact
  action: enable_degraded_mode

degraded → failed:
  trigger: hard_stop OR timeout (15 min)
  guard: degradation_timeout_exceeded
  action: freeze_state

any → isolated:
  trigger: immediate_escalation
  guard: escalation_guardrails_passed
  action: isolate_and_alert
```

### Forbidden Transitions
```yaml
isolated → degraded:
  reason: "Cannot auto-recover from isolation"
  required: manual_inspection + integrity_verified + approval_obtained

failed → degraded:
  reason: "Must verify integrity first"
  required: integrity_verified + state_restored + stability_proven

failed → healthy:
  reason: "Must pass through recovery state"
  required: integrity_verified + manual_approval + monitoring_window
```

---

## Response Matrix (Specific Failure Mappings)

| Category | Failure Type | Primary Mode | Fallback | Rationale |
|----------|-------------|--------------|----------|-----------|
| **infra** | `disk_full` | hard_stop | - | Cannot write safely |
| | `memory_exhausted` | hard_stop | - | Crash imminent |
| | `cpu_throttled` | soft_fail | hard_stop | Can reduce load |
| | `disk_corruption` | immediate_escalation | - | Data loss risk |
| **dependency** | `api_timeout` | soft_fail | hard_stop | Retry possible |
| | `rate_limit_hit` | soft_fail | hard_stop | Backoff works |
| | `dependency_unavailable` | soft_fail | hard_stop | Use cache |
| | `dependency_data_invalid` | hard_stop | - | Cannot trust input |
| **data** | `validation_failure` | soft_fail | hard_stop | Can reject input |
| | `schema_drift` | hard_stop | - | Structure broken |
| | `corrupt_payload` | hard_stop | - | Cannot parse |
| | `data_loss` | immediate_escalation | - | Unrecoverable |
| **agent** | `low_confidence` | soft_fail | - | Fallback available |
| | `hallucination` | soft_fail | hard_stop | Use safer model |
| | `runaway_recursion` | hard_stop | - | Resource exhaustion |
| | `policy_violation` | immediate_escalation | - | Ethical/legal risk |
| **security** | `auth_failure` | soft_fail | hard_stop | Retry login |
| | `auth_breach` | hard_stop | immediate_escalation | Lock account |
| | `injection_attempt` | hard_stop | immediate_escalation | Attack detected |
| | `data_exfiltration` | immediate_escalation | - | Security incident |

**Change Control**: All matrix changes require:
1. YAML file update
2. Code review + approval
3. Audit trail entry
4. Rollback plan documented

---

## Integration with Other Sections

### Section 0 (Axioms & State Machine)
```python
# Mode selection respects state machine rules
if current_state == "isolated":
    # Cannot transition to degraded (forbidden)
    # Must get manual approval first
    raise StateTransitionError("Cannot exit isolation without approval")

# Mode transitions trigger state changes
mode_response = handler.handle_failure(...)
state_machine.transition(
    from_state=current_state,
    to_state=mode_response.state_change_requested,
    trigger="failure_mode_activated"
)
```

### Section 1 (Taxonomy)
```python
# Failure class from taxonomy determines mode selection
failure_class = "agent"  # From Section 1 taxonomy
failure_type = "hallucination"  # Specific agent failure

decision = selector.select_mode(
    failure_class=failure_class,  # Uses taxonomy
    failure_type=failure_type,
    ...
)
```

### Section 2 (Detection)
```python
# Detection confidence feeds into mode selection
detection_result = detector.evaluate_thresholds(signal_value)

decision = selector.select_mode(
    confidence=detection_result.confidence,  # From Section 2
    severity=detection_result.severity,
    ...
)

# Low confidence → soft fail (R007)
# High confidence → hard stop (R006)
```

---

## Configuration Files

### 1. `failure_modes.yaml`
Defines the three modes with full specifications:
- Eligibility criteria
- Capabilities and limitations
- Permission reductions
- Triggers and behaviors
- Forbidden actions

### 2. `decision_matrix.yaml`
Priority-ordered rules for mode selection:
- 10 specific rules (R001-R010)
- 1 default rule (R999)
- Evaluation algorithm
- Override policies
- Special case handling

### 3. `response_matrix.yaml`
Authoritative mapping of specific failures to modes:
- 50+ failure type mappings
- Primary mode + fallback
- Rationale for each decision
- Change control requirements

### 4. `mode_transition_rules.yaml`
State machine integration:
- Allowed transitions
- Forbidden transitions
- Guards and prerequisites
- Actions to execute
- Timing rules

---

## Design Principles

### 1. Determinism
**No randomness, no "maybe."**
- Same inputs → Same mode (every time)
- Decision matrix is evaluated mechanically
- No human judgment in selection (only in override)

### 2. One Mode Per Failure
**No committees, no voting.**
- First matching rule wins
- No ambiguity or tie-breaking needed
- Clear accountability for each decision

### 3. Safe Defaults
**When uncertain, protect.**
- Default rule (R999) → hard_stop
- Unknown failure classes → hard_stop
- Low confidence detection → soft_fail (limited damage)

### 4. Permission Stripping
**Soft fail ≠ business as usual.**
- Remove dangerous capabilities
- Preserve observability (logs, metrics)
- Explicit restore required

### 5. Escalation Discipline
**Avoid alert fatigue.**
- Rate limiting prevents spam
- Duplicate suppression (5 min window)
- Confidence thresholds (≥ 0.8)
- Only escalate true emergencies

### 6. State Discipline
**Cannot skip recovery steps.**
- Isolation requires manual intervention
- Failed state requires verification
- No silent auto-recovery from serious failures

---

## Testing

### Test Coverage (32 tests)

**Mode Selection (12 tests)**:
- All 10 decision rules (R001-R010)
- Default rule (R999)
- Response matrix lookup

**Permission Management (4 tests)**:
- Initial permissions granted
- Soft fail permission stripping
- Safe permissions preserved
- Permission restoration

**Escalation Guardrails (6 tests)**:
- First escalation allowed
- Low confidence blocked
- Rate limit enforcement (3/hour)
- Duplicate suppression (5 min)
- Rate limit resets after 1 hour
- Duplicate allowed after window

**Failure Mode Handler (4 tests)**:
- Soft fail response execution
- Hard stop response execution
- Immediate escalation execution
- Escalation blocked by guardrails

**Mode Transitions (3 tests)**:
- healthy → degraded (soft fail)
- degraded → failed (hard stop timeout)
- any → isolated (immediate escalation)

**FailureMode Enum (3 tests)**:
- Soft fail properties
- Hard stop properties
- Immediate escalation properties

### Run Tests
```bash
pytest tests/test_modes.py -v
# 32 passed in 0.53s
```

---

## Files Created

### Python Modules
- `ffap/modes.py` (556 lines)
  - `FailureMode` enum
  - `ModeDecision` dataclass
  - `ModeSelector` class
  - `PermissionManager` class
  - `EscalationGuardrails` class
  - `FailureModeHandler` class
  - `ModeResponse` dataclass

### Configuration Files
- `failure_modes.yaml` - Mode definitions
- `decision_matrix.yaml` - Selection rules
- `response_matrix.yaml` - Specific mappings
- `mode_transition_rules.yaml` - State discipline

### Examples
- `examples/modes_demo.py` - 5 comprehensive demos

### Tests
- `tests/test_modes.py` - 32 tests (100% pass rate)

---

## Key Takeaways

1. **Every failure gets EXACTLY ONE mode** - No ambiguity, no "it depends"
2. **Decision matrix is machine-evaluated** - Deterministic, repeatable, auditable
3. **Soft fail strips permissions** - Survival mode, not business as usual
4. **Hard stop freezes state** - Controlled quarantine, not a crash
5. **Escalation has guardrails** - Prevents alert storms (3/hour, 5 min dedup)
6. **Mode transitions follow state discipline** - Cannot skip recovery steps

---

## What's Next?

Section 3 provides the **"what happens next"** layer after Section 2 detection.

**Complete pipeline**:
1. Section 2 detects failure
2. Section 3 selects mode (soft_fail/hard_stop/immediate_escalation)
3. Section 0 transitions state (degraded/failed/isolated)
4. Section 1 routes to appropriate team
5. Humans intervene if escalated

**Failures are handled deliberately, not emotionally.**
