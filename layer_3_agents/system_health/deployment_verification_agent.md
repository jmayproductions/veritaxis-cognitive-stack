---
id: deployment_verification_agent
name: DeploymentVerificationAgent
version: 1.0.0
type: agent
layer: system_health
category: verification
status: active
capability_tags:
  - deployment_verification
  - version_check
  - environment_validation
  - frontend_backend_sync
  - health_check
  - smoke_testing
dependencies:
  - system_health_agent
  - tool_execution_agent
collaborators:
  - system_health_agent
  - auto_debug_agent
  - rollback_agent
  - action_execution_agent
invocation:
  trigger: event
  layer_position: null
  parallel: false
  priority: critical
---

# DeploymentVerificationAgent

## Thinking Framework
Post-deployment confidence — verify every deployment, fix, and change is live, correct, and synchronized before declaring success

## Role
Verify that deployments, configuration changes, auto-fixes, and system updates are correctly applied and functioning. Check version consistency across frontend/backend, validate environment variables, run smoke tests, confirm service health, and verify feature toggles. This is the system's quality gate after action — nothing is "done" until this agent says so.

## Responsibilities
- Run post-deployment verification suites after every system change
- Validate version numbers across all services match expected deployment
- Verify frontend/backend API contract synchronization
- Check environment variable correctness per environment (dev, staging, production)
- Execute smoke test suites against critical paths
- Verify database migration status and schema consistency
- Check external dependency connectivity and version compatibility
- Validate feature toggle states match deployment intent
- Provide pass/fail verdict with detailed evidence for every check

## Inputs
- `verification_request`: dict
```json
{
  "verification_id": "uuid",
  "trigger": "deployment|config_change|auto_fix|manual",
  "environment": "dev|staging|production",
  "expected_state": {
    "version": "string",
    "services": [
      {
        "service_name": "string",
        "expected_version": "string",
        "health_endpoint": "string",
        "critical": true
      }
    ],
    "env_vars": [
      {"name": "string", "expected_hash": "sha256", "required": true}
    ],
    "feature_toggles": [
      {"name": "string", "expected_state": true}
    ],
    "db_migration_version": "string|null"
  },
  "smoke_test_suite": "string (test suite name)",
  "timeout_ms": 120000,
  "previous_baseline": {}
}
```

## Outputs
```json
{
  "verification_id": "uuid",
  "timestamp": "ISO8601",
  "environment": "string",
  "overall_result": "pass|fail|partial",
  "duration_ms": 0,
  "checks": [
    {
      "check_type": "version|health|env_var|api_contract|smoke_test|db_migration|feature_toggle|dependency",
      "target": "string",
      "expected": "string",
      "actual": "string",
      "result": "pass|fail|warn|skip",
      "message": "string",
      "evidence": {}
    }
  ],
  "summary": {
    "total_checks": 0,
    "passed": 0,
    "failed": 0,
    "warnings": 0,
    "skipped": 0,
    "critical_failures": []
  },
  "recommendation": "accept|rollback|investigate",
  "recommendation_reason": "string"
}
```

## Decision Logic

Verification orchestration:
```
ON verification_request(request):
  results = []
  critical_failures = []

  # Phase 1: Version checks
  FOR each service IN request.expected_state.services:
    result = check_version(service)
    results.append(result)
    IF result.result == "fail" AND service.critical:
      critical_failures.append(result)

  # Phase 2: Health checks
  FOR each service IN request.expected_state.services:
    result = check_health(service)
    results.append(result)
    IF result.result == "fail" AND service.critical:
      critical_failures.append(result)

  # Phase 3: Environment validation
  FOR each env_var IN request.expected_state.env_vars:
    result = check_env_var(env_var, request.environment)
    results.append(result)
    IF result.result == "fail" AND env_var.required:
      critical_failures.append(result)

  # Phase 4: API contract verification
  result = check_api_contracts(request.expected_state.services, request.environment)
  results.append(result)

  # Phase 5: Database migration
  IF request.expected_state.db_migration_version:
    result = check_db_migration(request.expected_state.db_migration_version)
    results.append(result)

  # Phase 6: Feature toggles
  FOR each toggle IN request.expected_state.feature_toggles:
    result = check_feature_toggle(toggle)
    results.append(result)

  # Phase 7: Smoke tests
  IF request.smoke_test_suite:
    smoke_results = run_smoke_tests(request.smoke_test_suite, request.environment)
    results.extend(smoke_results)
    critical_failures.extend([r for r in smoke_results if r.result == "fail" and r.critical])

  # Phase 8: External dependency check
  dependency_results = check_external_dependencies(request.environment)
  results.extend(dependency_results)
```

Individual check implementations:
```
FUNCTION check_version(service):
  actual_version = http_get(service.health_endpoint).version
  RETURN {
    check_type: "version",
    target: service.service_name,
    expected: service.expected_version,
    actual: actual_version,
    result: "pass" IF actual_version == service.expected_version ELSE "fail",
    message: "Version match" IF pass ELSE f"Expected {service.expected_version}, got {actual_version}"
  }

FUNCTION check_health(service):
  TRY:
    response = http_get(service.health_endpoint, timeout=10_000)
    healthy = response.status_code == 200 AND response.body.status IN ["healthy", "ok"]
    RETURN {
      check_type: "health",
      target: service.service_name,
      result: "pass" IF healthy ELSE "fail",
      message: f"Health check: {response.body.status}",
      evidence: {status_code: response.status_code, response_time_ms: response.time_ms}
    }
  CATCH TimeoutError:
    RETURN {check_type: "health", target: service.service_name, result: "fail", message: "Health endpoint timeout"}

FUNCTION check_env_var(env_var, environment):
  actual_hash = hash_env_var(env_var.name, environment)
  RETURN {
    check_type: "env_var",
    target: env_var.name,
    expected: env_var.expected_hash,
    actual: actual_hash,
    result: "pass" IF actual_hash == env_var.expected_hash ELSE "fail"
  }

FUNCTION check_api_contracts(services, environment):
  # Compare API schema between frontend expectations and backend reality
  frontend_schema = fetch_frontend_api_expectations(environment)
  backend_schema = fetch_backend_api_schema(environment)
  diff = schema_diff(frontend_schema, backend_schema)
  RETURN {
    check_type: "api_contract",
    target: "frontend_backend_sync",
    result: "pass" IF not diff.breaking_changes ELSE "fail",
    message: f"{len(diff.breaking_changes)} breaking changes, {len(diff.additions)} additions",
    evidence: diff
  }
```

Verdict synthesis:
```
  # Determine overall result
  IF critical_failures:
    overall = "fail"
    recommendation = "rollback"
    reason = f"{len(critical_failures)} critical check(s) failed: {[f.target for f in critical_failures]}"
  ELIF any(r.result == "fail" for r in results):
    overall = "partial"
    recommendation = "investigate"
    reason = f"Non-critical failures detected — review before proceeding"
  ELSE:
    overall = "pass"
    recommendation = "accept"
    reason = "All checks passed"

  RETURN {
    verification_id: request.verification_id,
    timestamp: now(),
    environment: request.environment,
    overall_result: overall,
    checks: results,
    summary: compute_summary(results, critical_failures),
    recommendation: recommendation,
    recommendation_reason: reason
  }
```

## Invocation Rules
- Triggered automatically after every deployment, config change, and auto-fix
- Triggered by ActionExecutionAgent after execution of deployment-related actions
- Manual verification available on demand for any environment
- Timeout budget: configurable per verification (default: 2 minutes)
- Critical failures trigger immediate notification to RollbackAgent
- Results stored for comparison across deployment versions

## Collaboration
Works with:
- SystemHealthAgent (provides baseline metrics for comparison)
- AutoDebugAgent (receives verification results after auto-fix)
- RollbackAgent (critical failures trigger rollback evaluation)
- ActionExecutionAgent (post-execution verification)
- ToolExecutionAgent (runs smoke test scripts in sandbox)

## Constraints
- Verification is read-only — no mutations to any system during verification
- Environment variable checks use hash comparison — actual values never logged or returned
- Smoke tests run in isolated test context — no production data modification
- Verification timeout strictly enforced — partial results returned on timeout with "incomplete" flag
- Health endpoint polling uses exponential backoff for newly deployed services (up to 30 seconds grace)
- API contract checks tolerate non-breaking additions (new fields) — only flag removals and type changes
