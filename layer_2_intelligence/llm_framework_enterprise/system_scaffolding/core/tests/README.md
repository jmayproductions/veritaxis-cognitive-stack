# Tests Layer

## Purpose
Unit, integration, and contract tests organized by component.

## Responsibilities
- Validate business logic correctness
- Test input validation
- Verify output formatting
- Test failsafe mechanisms
- Integration testing with dependencies
- Contract testing for APIs

## Structure

```
/tests
  /unit
    /inputs
    /logic
    /outputs
  /integration
  /contract
  /performance
```

## Rules
- Each component has corresponding tests
- Logic layer should have 100% coverage
- Use dependency injection for testability
- Mock external dependencies
- Test error cases thoroughly

## Patterns

### Unit Test
```
test_function_name():
    arrange: setup test data
    act: execute function
    assert: verify result
```

### Integration Test
```
test_end_to_end_flow():
    setup: prepare test environment
    execute: run full workflow
    verify: check all side effects
    teardown: cleanup
```

### Contract Test
```
test_api_contract():
    given: expected schema
    when: call API
    then: validate response matches contract
```

## Best Practices
- Test happy path and error cases
- Use descriptive test names
- Keep tests independent
- Fast unit tests (< 100ms)
- Integration tests can be slower
- Use test fixtures and factories
- Mock time-dependent code

## Test Matrix

**77 production-grade test cases** across 7 modules:

| Matrix | Tests | Focus |
|--------|-------|-------|
| [inputs](test_matrix_inputs.spec) | 10 | Validation, sanitization, security |
| [logic](test_matrix_logic.spec) | 10 | Business rules, decisions, edge cases |
| [outputs](test_matrix_outputs.spec) | 10 | Serialization, formatting, redaction |
| [failsafe_retry](test_matrix_failsafe_retry.spec) | 10 | Retry logic, backoff, idempotency |
| [failsafe_circuit](test_matrix_failsafe_circuit.spec) | 10 | Circuit breaker states, transitions |
| [integration](test_matrix_integration.spec) | 10 | End-to-end, performance, chaos |
| [policies](test_matrix_policies.spec) | 17 | Failsafe policies, escalation |

**Test Categories:**
- Happy Path: 18 tests
- Edge Cases: 21 tests  
- Failure Tests: 24 tests
- Recovery Tests: 14 tests

See [test_matrix_index.md](test_matrix_index.md) for execution order, coverage targets, and chaos testing scenarios.
