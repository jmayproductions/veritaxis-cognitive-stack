# Middleware Contract

**SECTION 6 — DROP-IN INTERFACES**  
**"Middleware Ensures FFAP is Always Applied, Not 'Remembered'"**

---

## Purpose

Middleware ensures FFAP policies are **enforced at execution time**, not left to developer memory. FFAP wraps—not replaces—your system.

---

## Core Principle

> **If middleware is disabled → system enters unsafe mode and escalates.**

Middleware is **not optional**. It is the enforcement boundary that ensures:
- Failure contracts are validated
- Detection is always active  
- Side effects are gated
- Recovery is invoked
- Audit events are emitted

---

## Canonical Middleware Flow

```
request
 → state_validate
 → detection_hooks
 → execute_operation
 → post_execute_validation
 → failure_handler
 → response
```

Every request/job/agent action passes through this flow.

---

## Middleware Responsibilities

### 1. **Validate Failure Contract**
- Ensure component has declared failure contract
- Verify failure modes are configured
- Check recovery strategies are defined
- Validate detection signals are specified

**If contract missing or invalid:** Block execution, emit event, escalate.

### 2. **Enforce Detection**
- Activate detection hooks before operation
- Monitor metrics (latency, error rate, resource usage)
- Run semantic checks (output validation)
- Track behavioral patterns (retries, loops)
- Silence detection (heartbeat monitoring)

**If detection disabled:** Unsafe mode triggered, escalation required.

### 3. **Gate Side Effects**
- Check system state before allowing writes
- Block writes during `hard_stop`
- Validate invariants before state mutation
- Require confidence threshold for critical actions
- Log all side effects for audit

**Side effect gating rules:**
- `healthy` state: writes allowed (with validation)
- `degraded` state: writes forbidden, reads allowed
- `hard_stop` state: all mutations blocked

### 4. **Invoke Recovery**
- On failure detection, invoke recovery engine
- Execute strategies in order: retry → fallback → rollback → isolate → rehydrate
- Respect recovery limits (max retries, max rollbacks)
- Block forbidden recovery strategies
- Escalate on recovery exhaustion

**Recovery middleware responsibilities:**
- Check eligibility before attempting recovery
- Track recovery attempts per incident
- Log all recovery actions
- Escalate if all strategies fail

### 5. **Emit Audit Events**
- Log every request/operation
- Record all failures and recoveries
- Capture state changes
- Track human overrides
- Preserve forensic data

**Audit requirements:**
- Immutable logs
- Complete context (request, response, state)
- Timestamp precision (milliseconds)
- Forensic-grade retention

---

## Middleware Guardrails (Hard Blocks)

### Forbidden Behaviors

1. **`bypass_failure_modes`**
   - **What:** Code that circumvents failure mode restrictions
   - **Block:** Immediate, no exceptions
   - **Action:** Isolate component, escalate

2. **`silent_state_mutation`**
   - **What:** State changes without logging/validation
   - **Block:** Immediate
   - **Action:** Rollback if possible, escalate

3. **`unlogged_recovery`**
   - **What:** Recovery attempts not recorded in audit log
   - **Block:** Immediate
   - **Action:** Invalidate recovery, escalate

**Enforcement:** Middleware checks for these patterns and blocks them at runtime.

---

## Language / Stack Neutrality

Middleware must exist for all execution contexts:

### HTTP Interceptor
```python
@ffap.middleware()
def handle_request(request):
    # state_validate
    # detection_hooks
    response = execute_operation(request)
    # post_execute_validation
    # failure_handler
    return response
```

### Job Wrapper
```python
@ffap.job_wrapper()
def process_job(job_data):
    # Same flow as HTTP
    result = execute_job(job_data)
    return result
```

### Agent Runtime Guard
```python
@ffap.agent_guard()
def agent_action(action_request):
    # Enforce agent_policy
    # Check system state for permissions
    result = execute_action(action_request)
    return result
```

### Message Queue Consumer
```python
@ffap.message_handler()
def handle_message(message):
    # Same flow
    process_message(message)
```

**Same logic. Different wrappers.**

---

## Middleware API Contract

### Required Methods

#### `validate_state()`
```python
def validate_state() -> Tuple[bool, Optional[str]]:
    """
    Validate system state before operation.
    
    Returns:
        (valid, reason_if_invalid)
    """
```

#### `check_permissions(action: str, system_state: str) -> bool`
```python
def check_permissions(action: str, system_state: str) -> bool:
    """
    Check if action is allowed in current state.
    
    Args:
        action: 'read', 'write', 'tool_use', etc.
        system_state: 'healthy', 'degraded', 'hard_stop'
    
    Returns:
        allowed: bool
    """
```

#### `gate_side_effect(mutation: Dict[str, Any]) -> Tuple[bool, Optional[str]]`
```python
def gate_side_effect(mutation: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
    """
    Gate state mutations.
    
    Args:
        mutation: Description of state change
    
    Returns:
        (allowed, reason_if_blocked)
    """
```

#### `invoke_recovery(failure: FailureEvent) -> RecoveryResult`
```python
def invoke_recovery(failure: FailureEvent) -> RecoveryResult:
    """
    Invoke recovery engine.
    
    Args:
        failure: Detected failure event
    
    Returns:
        recovery_result: Result of recovery attempt
    """
```

#### `emit_audit_event(event: AuditEvent) -> None`
```python
def emit_audit_event(event: AuditEvent) -> None:
    """
    Emit audit event to immutable log.
    
    Args:
        event: Event to log
    """
```

---

## Middleware Configuration

Middleware behavior is controlled by `ffap.config.yaml`:

```yaml
middleware:
  enabled: true
  
  enforce:
    - validate_failure_contract
    - enforce_detection
    - gate_side_effects
    - invoke_recovery
    - emit_audit_events
  
  guardrails:
    forbid:
      - bypass_failure_modes
      - silent_state_mutation
      - unlogged_recovery
  
  on_disabled: unsafe_mode_escalate
```

---

## Middleware Execution Examples

### Example 1: Healthy State, Write Allowed

```
1. Request: POST /api/data {"value": 123}
2. Middleware: validate_state() → healthy ✓
3. Middleware: check_permissions('write', 'healthy') → allowed ✓
4. Middleware: detection_hooks activated
5. Execute: write to database
6. Middleware: post_execute_validation → success ✓
7. Middleware: emit_audit_event(write_success)
8. Response: 200 OK
```

### Example 2: Hard Stop, Write Blocked

```
1. Request: POST /api/data {"value": 123}
2. Middleware: validate_state() → hard_stop ✗
3. Middleware: check_permissions('write', 'hard_stop') → forbidden ✗
4. Middleware: gate_side_effect() → BLOCKED
5. Middleware: emit_audit_event(write_blocked)
6. Response: 503 Service Unavailable
   "System in hard_stop, writes forbidden"
```

### Example 3: Degraded State, Fallback Activated

```
1. Request: GET /api/data/123
2. Middleware: validate_state() → degraded ⚠
3. Middleware: detection_hooks detect high latency
4. Execute: attempt database read
5. Middleware: operation times out
6. Middleware: invoke_recovery(api_timeout)
7. Recovery: fallback to cached_response
8. Middleware: emit_audit_event(fallback_activated)
9. Response: 200 OK (stale data, degraded quality)
```

### Example 4: Agent Action, Permission Denied

```
1. Agent: request tool_use('external_api_call')
2. Middleware: validate_state() → degraded ⚠
3. Middleware: check_permissions('tool_use', 'degraded') → forbidden ✗
4. Middleware: emit_audit_event(agent_permission_denied)
5. Agent: receives permission_denied
6. Agent: enters fallback mode
```

---

## Middleware Integration Points

### Integration with Section 0 (State Machine)
- Middleware queries current state before operations
- Middleware triggers state transitions on failures
- Middleware enforces state-based permissions

### Integration with Section 2 (Detection)
- Middleware activates detection hooks
- Middleware receives detection events
- Middleware triggers failure handling on detection

### Integration with Section 3 (Failure Modes)
- Middleware enforces failure mode rules
- Middleware blocks actions forbidden by current mode
- Middleware transitions modes based on failure severity

### Integration with Section 4 (Recovery)
- Middleware invokes recovery engine on failure
- Middleware tracks recovery attempts
- Middleware escalates on recovery exhaustion

### Integration with Section 5 (Escalation)
- Middleware triggers escalation on critical failures
- Middleware builds escalation payload
- Middleware enforces rate limiting

### Integration with Section 6 (Policy)
- Middleware enforces agent policies
- Middleware validates configuration compliance
- Middleware blocks policy violations

---

## Middleware Deployment

### Installation

**Python (FastAPI/Flask):**
```python
from ffap.middleware import FFAPMiddleware

app.add_middleware(FFAPMiddleware, config_path="ffap.config.yaml")
```

**Node.js (Express):**
```javascript
const ffap = require('@ffap/middleware');
app.use(ffap.middleware({ configPath: 'ffap.config.yaml' }));
```

**Go (net/http):**
```go
import "github.com/ffap/middleware"

http.Handle("/", ffap.Middleware(handler, "ffap.config.yaml"))
```

### Verification

After deployment, verify middleware is active:

```bash
curl -H "X-FFAP-Verify: true" http://your-api.com/health
```

Expected response:
```json
{
  "ffap_middleware_active": true,
  "ffap_version": "1.0",
  "enforcement_mode": "strict",
  "system_state": "healthy"
}
```

---

## Middleware Bypass Detection

Middleware includes self-protection to detect bypass attempts:

1. **Middleware Health Check:** Periodic self-verification
2. **Bypass Attempt Detection:** Monitors for direct function calls that skip middleware
3. **Unsafe Mode Trigger:** If middleware disabled, system enters unsafe mode and escalates

**On middleware bypass detected:**
- Emit critical security event
- Isolate component
- Escalate to security team
- Preserve forensic logs

---

## Middleware Performance

**Overhead:** ~1-5ms per request (negligible for most applications)

**Optimization:**
- Detection hooks are async where possible
- Audit logging is buffered
- State checks are cached (30s TTL)

**Monitoring:**
```yaml
observability:
  metrics:
    - middleware.latency_ms
    - middleware.validations_per_second
    - middleware.blocks_per_minute
```

---

## Middleware Testing

### Unit Tests
- Test each middleware responsibility in isolation
- Mock system state, detection, recovery
- Verify blocks and escalations

### Integration Tests
- Test full request flow through middleware
- Verify state transitions
- Test recovery invocation

### Chaos Tests
- Disable detection and verify escalation
- Attempt bypass and verify blocking
- Simulate failures and verify recovery

---

## Summary

Middleware is the **enforcement boundary** that makes FFAP effective. It ensures:
- ✅ Policies are applied automatically
- ✅ Failures are detected and handled
- ✅ State integrity is maintained
- ✅ Audit trail is complete
- ✅ Violations are blocked

**Without middleware, FFAP is just documentation. With middleware, FFAP is enforced.**
