# TEST MATRIX: FAILSAFE - CIRCUIT BREAKER
# Module: core/failsafes
# Policy: Circuit Breaker Pattern

## TEST-CB-001: Happy Path - Closed State Normal Operation
Test_Name: circuit_closed_allows_requests
Input:
  circuit_state: "CLOSED"
  operation: succeeds
Expected_Output:
  operation_executed: true
  result: "success"
  circuit_state_after: "CLOSED"
  failure_count: 0
Failure_Condition: none

## TEST-CB-002: Failure - Opens After Threshold
Test_Name: circuit_opens_after_failure_threshold
Input:
  failure_threshold: 5
  operations: [fail, fail, fail, fail, fail]
Expected_Output:
  circuit_state: "OPEN"
  operations_executed: 5
  circuit_opened_after_attempt: 5
Failure_Condition: Circuit doesn't open

## TEST-CB-003: Failure - Rejects When Open
Test_Name: open_circuit_rejects_requests
Input:
  circuit_state: "OPEN"
  operation: would_succeed
Expected_Output:
  operation_executed: false
  error: "Circuit breaker is OPEN"
  fallback_triggered: true
Failure_Condition: Operation executes despite open circuit

## TEST-CB-004: Recovery - Half-Open Probe
Test_Name: circuit_transitions_to_half_open_after_timeout
Input:
  circuit_state: "OPEN"
  timeout_ms: 60000
  elapsed_ms: 61000
  operation: succeeds
Expected_Output:
  circuit_state_before_op: "HALF_OPEN"
  operation_executed: true
  circuit_state_after: "CLOSED"
  success_count: 1
Failure_Condition: Doesn't transition to HALF_OPEN

## TEST-CB-005: Recovery - Half-Open Success Threshold
Test_Name: circuit_closes_after_success_threshold
Input:
  circuit_state: "HALF_OPEN"
  success_threshold: 3
  operations: [succeed, succeed, succeed]
Expected_Output:
  circuit_state: "CLOSED"
  success_count: 3
  failure_count_reset: 0
Failure_Condition: Circuit doesn't close

## TEST-CB-006: Failure - Half-Open Reopens on Failure
Test_Name: half_open_reopens_on_single_failure
Input:
  circuit_state: "HALF_OPEN"
  operations: [succeed, fail]
Expected_Output:
  circuit_state: "OPEN"
  operations_executed: 2
  back_to_timeout: true
Failure_Condition: Circuit doesn't reopen

## TEST-CB-007: Edge Case - Concurrent Requests in Half-Open
Test_Name: only_one_request_allowed_in_half_open
Input:
  circuit_state: "HALF_OPEN"
  concurrent_operations: 10
Expected_Output:
  operations_executed: 1
  operations_rejected: 9
  rejection_reason: "Circuit in HALF_OPEN, probe in progress"
Failure_Condition: Multiple requests execute

## TEST-CB-008: Recovery - Fallback Activation
Test_Name: fallback_executed_when_circuit_open
Input:
  circuit_state: "OPEN"
  operation: would_succeed
  fallback: return_cached_data
Expected_Output:
  primary_executed: false
  fallback_executed: true
  result: cached_data
  event_logged: "failsafe.fallback.activated"
Failure_Condition: Fallback not executed

## TEST-CB-009: Telemetry - State Changes Logged
Test_Name: state_transitions_emit_events
Input:
  sequence: [5_failures, wait_timeout, 1_success]
Expected_Output:
  events: [
    "failsafe.circuit_breaker.state_change (CLOSED -> OPEN)",
    "failsafe.circuit_breaker.state_change (OPEN -> HALF_OPEN)",
    "failsafe.circuit_breaker.state_change (HALF_OPEN -> CLOSED)"
  ]
Failure_Condition: State changes not logged

## TEST-CB-010: Edge Case - Rapid State Oscillation
Test_Name: prevent_rapid_open_close_cycles
Input:
  pattern: [failures_open, immediate_success, failures_open]
  min_closed_duration_ms: 5000
Expected_Output:
  circuit_remains_open: true
  success_ignored: true
  reason: "Minimum closed duration not met"
Failure_Condition: Circuit oscillates rapidly
