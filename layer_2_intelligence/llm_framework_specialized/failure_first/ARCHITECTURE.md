# FFAP Architecture

**Design principles and system architecture for Failure-First Architecture Pack**

## Philosophy

FFAP inverts traditional system design:

| Traditional | FFAP |
|-------------|------|
| Assume success | Assume failure |
| Handle exceptions | Engineer failure modes |
| Recovery is improvised | Recovery is architected |
| Humans are heroes | Humans are last resort |
| Silence means OK | Silence is failure |
| Availability over state | State integrity over availability |

## Core Axioms (Non-Negotiable)

1. **Failure is inevitable** — Design systems assuming they will fail
2. **Detection precedes recovery** — You can't fix what you can't see
3. **Recovery precedes escalation** — Machines fix what they can before waking humans
4. **Humans are last resort** — Paging people should be rare and meaningful
5. **Silence is failure** — Missing signals are as important as bad signals
6. **State integrity > Availability** — Better to stop than silently corrupt data

## Architecture Layers

### Layer 0: Contracts
**Purpose:** Executable specification of failure modes

Contracts define:
- What can fail (FailureMode)
- How to detect it (DetectionSignal)
- How to recover (RecoveryStrategy)
- When to escalate (EscalationCondition)
- Can we rollback? (RollbackCapability)

```python
# Contract is executable — it's validated, not just documented
contract = FailureContract(
    known_failure_modes=[...],
    detection_signals=[...],
    recovery_strategies=[...],
    escalation_conditions=[...]
)

# Validation happens
validator = ContractValidator()
assert validator.validate(contract).is_valid
```

### Layer 1: Detection
**Purpose:** See failures before they become catastrophes

Four signal types work together:

**Metrics Detector** (Quantitative)
- Latency, error rate, resource usage
- Threshold-based: `latency > 5000ms`

**Semantic Detector** (Qualitative)
- Specific error messages, log patterns
- Pattern-based: `"FATAL_ERROR" in logs`

**Behavioral Detector** (Temporal)
- Unusual patterns over time
- Anomaly-based: `error_rate_2_sigma_above_normal`

**Silence Detector** (Absence)
- Missing signals indicate problems
- Timeout-based: `heartbeat missing > 30s`

Multi-signal orchestrator combines signals → higher confidence:

```
if (metrics_detector.fired AND semantic_detector.fired) then
    confidence = 0.95  # Both agree
else if (metrics_detector.fired) then
    confidence = 0.6   # Single signal
else
    confidence = 0.0   # No signal
```

### Layer 2: Failure Modes
**Purpose:** Track what state the system is in

Four states:

```
HEALTHY ──────> DEGRADED ──────> FAILED
  ↑                ↑                 ↑
  └────────────────┴─────────────────┘
           Recovery Paths
```

**HEALTHY**
- System operating normally
- All invariants satisfied
- All dependencies available

**DEGRADED**
- System partially broken
- Some invariants compromised
- Some dependencies unavailable
- Still serving traffic (reduced capacity)

**FAILED**
- System cannot serve traffic
- Critical invariants violated
- Critical dependencies down
- Only escalation/rollback possible

State transitions are validated:
- Can't skip states (HEALTHY can't jump to FAILED directly)
- Transitions require reason (what failure caused this?)
- Each state has timeout → escalate if stuck

### Layer 3: Recovery
**Purpose:** Automatically fix failures

Five recovery strategies:

**Retry**
```
try → fail → wait → retry → wait → retry → success
```
- Best for: Transient failures (network timeout, overload)
- Example: Database timeout → retry with backoff

**Fallback**
```
primary_source → unavailable → fallback_source → success
```
- Best for: Alternate implementations exist
- Example: Payment processor down → use cached rates

**Rollback**
```
bad_state → undo_changes → previous_state → success
```
- Best for: State corruption detected
- Example: Partial write detected → rollback transaction

**Degrade**
```
full_features → some_features_unavailable → reduced_features → success
```
- Best for: Partial system degradation acceptable
- Example: Recommendation engine down → serve site without recs

**Isolate**
```
system → quarantine_failure → circuit_breaker → wait → retry
```
- Best for: Cascading failures
- Example: Slow dependency → stop calling it, try later

Recovery eligibility gates:
- Resource available? (CPU, disk, memory)
- Max attempts not exceeded?
- Timeout not exceeded?
- State can be recovered?

### Layer 4: Escalation
**Purpose:** Wake humans when machines are exhausted

Only escalate when:
1. Recovery was attempted AND failed
2. Failure is ongoing (not transient)
3. Human action is needed (not automatic)
4. Action is not already in progress

Escalation includes context:
- What failed and why
- Recovery attempts and results
- Current system state
- Recommended actions
- Decision history

Rate limiting on escalation:
- Max 1 escalation per failure mode per hour
- Dedup identical failures within 5 minutes
- Progressive escalation (Slack → PagerDuty → CEO)

### Layer 5: Policies
**Purpose:** Enforce safety rules across multi-agent systems

Three enforcement models:

**Block on Violation**
```
agent_action → policy_check → ALLOWED | BLOCKED
```
- Dangerous action not allowed → reject

**Emit Event on Violation**
```
agent_action → policy_check → allowed_but_audited
                            → emit_violation_event
```
- Action allowed but tracked

**Progressive Consequences**
```
violation_1 → warning → capability_restriction
violation_2 → escalation
violation_3 → isolation
```
- Violators lose capabilities if they repeat

### Layer 6: Validation
**Purpose:** Continuously prove system keeps its promises

Five validation layers (defense in depth):

**Config Validation**
- On startup: Verify config is safe
- Forbid: production_mode=false in production
- Require: safe defaults present
- Enforce: fail_on_unknown fields

**Startup Validation**
- Before accepting traffic: Verify all components ready
- Check: taxonomy loaded, signals registered, playbooks present
- Check: escalation channels verified, state machine ready
- Failure → refuse to start

**Runtime Invariants**
- Continuously: Verify system properties hold
- Check: state machine consistency, permissions match state
- Check: audit log completeness, rate limits not exceeded
- Every 60s: Violation → detection event

**Chaos Testing**
- Weekly: Inject controlled failures
- Failure injection: api_timeout, rate_limit, corrupt_payload
- Scope: non_production only, safety rules enforced
- Verification: system recovered, no data loss, no new failures

**Regression Testing**
- On code changes: Verify failure handling unchanged
- Required when: failure_modes change, recovery logic changes
- Failure → fail build, block deployment

## Data Flow

```
┌─────────────────────────────────────────────────────────┐
│ Application Code                                         │
└────────────────────┬────────────────────────────────────┘
                     │
        ┌────────────▼─────────────┐
        │ FFAP Middleware/Wrapper  │
        └────────┬─────────────────┘
                 │
    ┌────────────▼────────────────┐
    │ 1. DETECTION LAYER          │
    │ - Metrics Detector          │
    │ - Semantic Detector         │
    │ - Behavioral Detector       │
    │ - Silence Detector          │
    └────────┬────────────────────┘
             │
    ┌────────▼────────────────────┐
    │ 2. STATE TRANSITION          │
    │ HEALTHY→DEGRADED→FAILED      │
    └────────┬────────────────────┘
             │
    ┌────────▼────────────────────┐
    │ 3. RECOVERY SELECTION        │
    │ - Choose strategy            │
    │ - Check eligibility          │
    │ - Execute recovery           │
    └────────┬────────────────────┘
             │
        ┌────┴──────────────┬──────────────┐
        │                   │              │
    ┌───▼────┐         ┌───▼────┐    ┌───▼────┐
    │SUCCESS  │         │PARTIAL │    │FAILURE │
    └────┬────┘         └───┬────┘    └───┬────┘
         │                  │             │
    RETURN DATA         DEGRADE      ┌────▼────────┐
                       FEATURES      │4. ESCALATE  │
                                     │- Context    │
                                     │- Actions    │
                                     │- Contacts   │
                                     └─────────────┘
         
    ┌─────────────────────────────────────────────┐
    │ 5. AUDIT LOGGING (for all paths)            │
    │ - Event type, timestamp, context            │
    │ - Immutable, encrypted, retention policy    │
    └─────────────────────────────────────────────┘
```

## Design Patterns

### Pattern 1: Middleware (Web/RPC)

```python
# High-level: Automatic
@app.route("/api/data")
@ffap_middleware  # All failure handling automatic
def get_data():
    return db.query("SELECT * FROM data")
```

### Pattern 2: Manual Recovery

```python
# Medium-level: Explicit
try:
    return db.query("...")
except Exception as e:
    recovery = recovery_engine.execute(
        failure_mode=classify(e),
        current_state=mode_selector.current_mode
    )
    if recovery.success:
        return recovery.value
    else:
        escalate(recovery)
        raise
```

### Pattern 3: Policy Enforcement

```python
# Low-level: Agent validation
policy_check = enforcer.validate_action(
    agent_id=agent_id,
    action=action,
    state=system_state
)
if policy_check.allowed:
    execute(action)
else:
    emit_violation_event(agent_id, action, policy_check.reason)
```

## Guarantees

FFAP makes these guarantees:

1. **Failure Detection Guarantee**
   - Every known failure mode is detected
   - Detection latency < contract specification
   - No silent failures (silence itself is detected)

2. **Recovery Attempt Guarantee**
   - Every detected failure triggers recovery attempt
   - Recovery strategy selected based on failure mode
   - Recovery eligibility gates enforced

3. **Escalation Guarantee**
   - Every failed recovery triggers escalation
   - Context and recommendations always included
   - Rate limiting prevents notification spam

4. **Audit Trail Guarantee**
   - Every event immutably logged
   - Encryption at rest, encrypted in transit
   - Retention per policy (default: 365 days)

5. **State Integrity Guarantee**
   - Invariants continuously verified
   - Violations trigger investigation
   - Better to stop than silently corrupt

## What FFAP Is NOT

FFAP is **not**:

- A monitoring system (but integrates with ones)
- A logging system (but uses structured logs)
- A service mesh (but can be layered on one)
- A database (but can store audit trails)
- Magic (but makes obvious patterns automatic)

FFAP is **what goes between** these tools and your business logic.

## Configuration

Three modes of operation:

### Strict Mode (Production)
- Configuration: fail_on_unknown fields
- Errors: Block immediately on policy violation
- Recovery: Required before accepting new traffic
- Escalation: Fast path to human

### Permissive Mode (Staging)
- Configuration: Warn on unknown fields
- Errors: Log but don't block on violation
- Recovery: Attempted but failure allowed
- Escalation: Delayed, batched

### Audit Mode (Development)
- Configuration: Accept anything, warn loudly
- Errors: Log all violations, continue anyway
- Recovery: Disabled, observe what would happen
- Escalation: Disabled, just log

## Deployment

### Phase 1: Audit Mode
```yaml
mode: audit_only
environment: production
recovery:
  enabled: false  # Just observe
escalation:
  enabled: false  # Just observe
```
→ Run for 1 week, learn what fails

### Phase 2: Permissive Mode
```yaml
mode: permissive
environment: production
recovery:
  enabled: true  # Actually recover
escalation:
  block_on_violation: false  # Allow anyway
```
→ Run for 2 weeks, verify recovery works

### Phase 3: Strict Mode
```yaml
mode: strict
environment: production
recovery:
  enabled: true
escalation:
  block_on_violation: true  # Block immediately
```
→ Production grade: Failures fixed automatically or blocked

## Metrics to Track

Essential metrics:

```
Detection Metrics:
- detection_latency (how fast we see failures)
- false_positive_rate (incorrect failure detections)
- detection_coverage (% of known failures we detect)

Recovery Metrics:
- recovery_attempt_rate (failures detected)
- recovery_success_rate (attempts that work)
- recovery_latency (time to recover)
- recovery_efficiency (cost to recover)

Escalation Metrics:
- escalation_rate (when recovery fails)
- escalation_latency (time to reach human)
- escalation_volume (pages per week)
- human_resolution_rate (what % humans can fix)

Trust Metrics:
- drill_pass_rate (0.4 weight)
- recovery_success_rate (0.4 weight)
- escalation_accuracy (0.2 weight)
- trust_score (weighted average, 0-1)
```

## Performance Considerations

FFAP is designed to be lightweight:

- **Detection**: Runs in parallel, <5ms overhead per request
- **Recovery**: Only on failure, not on success path
- **Escalation**: Async, doesn't block request
- **Audit Logging**: Async, batched writes

Memory footprint:
- Contract parsing: ~1MB
- Detection state: ~10MB for 1000 metrics
- Recovery registry: ~100KB
- Audit buffer: ~50MB (configurable)

CPU footprint:
- Detection check: <1ms per request
- Recovery selection: <5ms on failure
- Escalation decision: <10ms
- Audit write: <1ms (batched)

## Security

FFAP enforces:

- **Immutable audit logs** (write-once, cannot delete)
- **Encrypted at rest** (AES-256)
- **Encrypted in transit** (TLS 1.3 recommended)
- **Access control** (who can read logs)
- **Integrity checks** (detect tampering)
- **Compliance** (SOC2, PCI, HIPAA compatible)

Configuration secrets:
- API keys, webhook URLs: Environment variables only
- Never in code or config files
- Rotate keys regularly

## Testing Strategy

### Unit Tests
- Each detector works independently
- Each recovery strategy works
- Each escalation condition triggers correctly

### Integration Tests
- Multi-detector coordination
- Recovery → escalation chain
- State transitions

### End-to-End Tests
- Full failure → recovery → audit trail
- Failure injection with verification

### Chaos Tests
- Weekly: Inject each failure type
- Monthly: Inject combination failures
- Quarterly: Inject cascading failures

## What's Next?

1. Read [INTEGRATION.md](INTEGRATION.md) to add to your project
2. Review [examples/](examples/) for your use case
3. Define your failure contract
4. Deploy in audit mode
5. Gradually increase to strict mode
6. Monitor trust score
7. Iterate on failure modes as you learn
