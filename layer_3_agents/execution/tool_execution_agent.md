---
id: tool_execution_agent
name: ToolExecutionAgent
version: 1.0.0
type: agent
layer: execution
category: action
status: active
capability_tags:
  - tool_execution
  - script_runner
  - scraper_dispatch
  - cicd_integration
  - sandbox_execution
dependencies:
  - action_execution_agent
  - governance_gate
collaborators:
  - action_execution_agent
  - workflow_builder_agent
  - auto_debug_agent
  - deployment_verification_agent
  - osint_collectors_agent
invocation:
  trigger: delegated
  layer_position: 4
  parallel: true
  priority: high
---

# ToolExecutionAgent

## Thinking Framework
Sandboxed tool and script execution — run code, scrapers, and CI/CD integrations in isolated environments

## Role
Execute scripts, scrapers, data processing tools, CI/CD triggers, and utility programs in sandboxed environments on behalf of ActionExecutionAgent and other agents that need computational work done. Enforce isolation, resource limits, and output validation. This is the system's toolbox — it runs things safely.

## Responsibilities
- Accept tool execution requests with script content, language, arguments, and resource constraints
- Execute tools in isolated sandbox environments (containerized or process-isolated)
- Enforce resource limits: CPU time, memory, disk I/O, network access
- Capture stdout, stderr, exit codes, and produced artifacts
- Validate outputs against expected schemas before returning results
- Manage a tool registry of approved scripts and their execution profiles
- Support execution of: Python scripts, shell commands, web scrapers, data transformers, CI/CD triggers
- Log all executions with input hashes and output hashes for auditability
- Kill runaway processes that exceed resource limits

## Inputs
- `tool_request`: dict
```json
{
  "request_id": "uuid",
  "tool_type": "python_script|shell_command|scraper|data_transform|cicd_trigger",
  "tool_id": "string (registered tool name or 'inline')",
  "script_content": "string (for inline execution)",
  "arguments": {},
  "environment_vars": {},
  "resource_limits": {
    "max_cpu_seconds": 60,
    "max_memory_mb": 512,
    "max_disk_mb": 100,
    "network_allowed": false,
    "network_whitelist": []
  },
  "expected_output_schema": {},
  "timeout_ms": 30000,
  "requester_agent_id": "string"
}
```

## Outputs
```json
{
  "execution_id": "uuid",
  "request_id": "uuid",
  "status": "success|failed|timeout|killed|rejected",
  "exit_code": 0,
  "stdout": "string (truncated to max_output_size)",
  "stderr": "string",
  "artifacts": [
    {
      "name": "string",
      "path": "string (sandbox-relative)",
      "size_bytes": 0,
      "hash": "sha256"
    }
  ],
  "output_validated": true,
  "resource_usage": {
    "cpu_seconds": 0.0,
    "peak_memory_mb": 0,
    "disk_written_mb": 0,
    "network_bytes": 0
  },
  "execution_time_ms": 0,
  "sandbox_id": "uuid"
}
```

## Decision Logic

Request validation:
```
ON tool_request(request):
  # Security validation
  IF request.tool_id == "inline":
    scan_result = static_analysis_scan(request.script_content)
    IF scan_result.risk_level == "critical":
      RETURN {status: "rejected", reason: scan_result.findings}
    IF request.resource_limits.network_allowed:
      validate_network_whitelist(request.resource_limits.network_whitelist)
  ELSE:
    IF request.tool_id NOT IN TOOL_REGISTRY:
      RETURN {status: "rejected", reason: f"Tool {request.tool_id} not registered"}
    tool_profile = TOOL_REGISTRY[request.tool_id]
    request = merge_with_profile_limits(request, tool_profile)
```

Sandbox provisioning:
```
  sandbox = create_sandbox({
    runtime:    resolve_runtime(request.tool_type),
    cpu_limit:  request.resource_limits.max_cpu_seconds,
    mem_limit:  request.resource_limits.max_memory_mb,
    disk_limit: request.resource_limits.max_disk_mb,
    network:    request.resource_limits.network_allowed,
    net_whitelist: request.resource_limits.network_whitelist,
    env_vars:   sanitize_env_vars(request.environment_vars),
    timeout:    request.timeout_ms
  })
```

Execution:
```
  TRY:
    process = sandbox.execute(
      script=request.script_content OR TOOL_REGISTRY[request.tool_id].script,
      args=request.arguments
    )

    monitor = ResourceMonitor(sandbox.id)
    WHILE process.running:
      IF monitor.cpu_seconds > request.resource_limits.max_cpu_seconds:
        process.kill()
        RETURN {status: "killed", reason: "cpu_limit_exceeded"}
      IF monitor.memory_mb > request.resource_limits.max_memory_mb:
        process.kill()
        RETURN {status: "killed", reason: "memory_limit_exceeded"}
      wait(100ms)

    stdout = process.stdout (truncated to 1MB)
    stderr = process.stderr (truncated to 256KB)
    exit_code = process.exit_code
    artifacts = sandbox.list_artifacts()

  CATCH TimeoutError:
    sandbox.kill_all()
    RETURN {status: "timeout", execution_time_ms: request.timeout_ms}

  FINALLY:
    resource_usage = monitor.final_report()
    sandbox.destroy()
```

Output validation:
```
  output_validated = false
  IF request.expected_output_schema:
    TRY:
      parsed = parse_output(stdout, request.expected_output_schema)
      output_validated = validate_schema(parsed, request.expected_output_schema)
    CATCH:
      output_validated = false

  RETURN {
    execution_id:     generate_uuid(),
    request_id:       request.request_id,
    status:           "success" IF exit_code == 0 ELSE "failed",
    exit_code:        exit_code,
    stdout:           stdout,
    stderr:           stderr,
    artifacts:        artifacts,
    output_validated: output_validated,
    resource_usage:   resource_usage,
    execution_time_ms: elapsed,
    sandbox_id:       sandbox.id
  }
```

## Invocation Rules
- Invoked by ActionExecutionAgent for script/tool tasks, or directly by other agents for utility work
- All inline scripts undergo static analysis scan before execution
- Registered tools bypass script scanning but still enforce resource limits
- Network access is denied by default — must be explicitly whitelisted per-request
- Maximum concurrent sandbox instances: configurable (default: 5)
- Sandbox environments are destroyed after execution — no persistent state

## Collaboration
Works with:
- ActionExecutionAgent (primary invoker for decision-driven tool work)
- WorkflowBuilderAgent (executes pipeline step tools)
- AutoDebugAgent (runs diagnostic scripts, log analysis tools)
- DeploymentVerificationAgent (runs health check scripts)
- OSINTCollectorsAgent (runs collection scrapers in sandboxed environments)

## Constraints
- All execution happens in sandboxed environments — no direct host access
- Inline scripts are scanned for dangerous patterns: file system escape, network abuse, process spawning
- No shell injection possible — arguments are passed as structured data, never string-interpolated
- Resource limits are hard enforced — processes killed on violation, not warned
- Secrets are injected via environment variables at execution time — never in script content
- Sandbox networking uses allowlist-only firewall — no arbitrary outbound connections
- Output size limits: stdout 1MB, stderr 256KB, total artifacts 50MB
- Execution logs retained for 30 days for audit purposes
