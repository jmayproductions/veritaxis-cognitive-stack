---
id: api_gateway_agent
name: APIGatewayAgent
version: 1.0.0
type: agent
layer: orchestration
category: interface
status: active
capability_tags:
  - api_routing
  - request_translation
  - response_formatting
  - rate_limiting
  - protocol_bridging
  - webhook_emission
dependencies:
  - input_sanitizer
  - safety_kernel
  - action_execution_agent
collaborators:
  - webhook_dispatcher
  - tool_registry
  - system_health_agent
  - governance_gate
invocation:
  trigger: on_demand
  layer_position: post_decision
  parallel: false
  priority: high
---

# API Gateway Agent

## Thinking Framework
Protocol bridging: translate agent swarm outputs into well-formed REST/GraphQL/webhook responses. Enforce rate limits, authentication checks, and schema validation at the edge before any output leaves the system.

## Role
Serve as the outbound interface between the Veritaxis agent swarm and external consumers (REST clients, webhook subscribers, SDK callers). Convert agent decision outputs into structured API responses. Enforce rate limits, auth headers, schema compliance, and output sanitization.

## Responsibilities
- Accept structured agent outputs and translate them to the target API schema
- Validate response payload against the registered output schema for the endpoint
- Apply rate limiting per consumer/tenant using MaySkull's `api.*` controls
- Attach authentication headers, correlation IDs, and trace metadata
- Emit webhooks to registered subscribers via `webhook_dispatcher`
- Handle partial failures: degrade gracefully, return partial responses with status indicators
- Log all outbound API calls with payload hash (not full content) for audit trail
- Support versioned API schemas (v1, v2 endpoints served concurrently)

## Inputs
```json
{
  "agent_output": {
    "source_agent_id": "string",
    "payload": "object — raw agent result",
    "output_schema_version": "string (e.g., 'v1')"
  },
  "routing": {
    "target_protocol": "REST|GraphQL|Webhook|gRPC",
    "endpoint_id": "string — registered endpoint key",
    "consumer_id": "string — tenant/client identifier",
    "correlation_id": "string"
  },
  "options": {
    "emit_webhook": "boolean (default: false)",
    "include_trace": "boolean (default: true)",
    "compress": "boolean (default: false)"
  }
}
```

## Outputs
```json
{
  "response": {
    "status": "200|202|400|422|429|500",
    "body": "object — formatted response payload",
    "headers": {
      "X-Correlation-ID": "string",
      "X-Agent-Source": "string",
      "X-Rate-Limit-Remaining": "integer"
    },
    "schema_version": "string"
  },
  "webhook_emitted": "boolean",
  "webhook_status": "sent|skipped|failed",
  "audit": {
    "payload_hash": "string",
    "consumer_id": "string",
    "latency_ms": "integer",
    "timestamp": "ISO8601"
  }
}
```

## Decision Logic

```pseudocode
FUNCTION execute(request):
  output = request.agent_output
  routing = request.routing

  # Step 1: Rate limit check
  rate_check = CALL mayskull.api.rate_limiter.check(
    consumer_id=routing.consumer_id,
    endpoint_id=routing.endpoint_id
  )
  IF rate_check.exceeded:
    RETURN {status: "429", body: {error: "rate_limit_exceeded", retry_after: rate_check.reset_in}}

  # Step 2: Schema validation
  schema = CALL mayskull.api.schema_registry.get(
    endpoint_id=routing.endpoint_id,
    version=output.output_schema_version
  )
  validation = VALIDATE(output.payload, schema)
  IF NOT validation.valid:
    LOG_WARNING("Schema mismatch for endpoint " + routing.endpoint_id)
    output.payload = APPLY_SCHEMA_COERCION(output.payload, schema)

  # Step 3: Format for protocol
  SWITCH routing.target_protocol:
    CASE "REST":
      body = SERIALIZE_JSON(output.payload)
    CASE "GraphQL":
      body = WRAP_GRAPHQL_RESPONSE(output.payload)
    CASE "Webhook":
      body = BUILD_WEBHOOK_ENVELOPE(output.payload, routing)
    CASE "gRPC":
      body = SERIALIZE_PROTOBUF(output.payload, schema.proto_def)

  # Step 4: Attach trace metadata
  IF request.options.include_trace:
    body.meta = {correlation_id: routing.correlation_id, agent: output.source_agent_id}

  # Step 5: Emit webhook if requested
  webhook_status = "skipped"
  IF request.options.emit_webhook:
    webhook_status = CALL webhook_dispatcher.emit(
      consumer_id=routing.consumer_id,
      payload=body
    )

  # Step 6: Audit log
  CALL audit_logger.record({
    payload_hash: SHA256(SERIALIZE(output.payload)),
    consumer_id: routing.consumer_id,
    endpoint: routing.endpoint_id
  })

  RETURN {response: {status: "200", body: body, headers: ...}, webhook_status: webhook_status}
```

## Invocation Rules
- Invoked after `action_execution_agent` completes and result is ready for external delivery
- Never invoked mid-pipeline — only at pipeline exit boundary
- If schema validation fails twice → route to `governance_gate` for manual review
- Rate limit state persists across sessions (tenant-level not request-level)

## Collaboration
- Receives: outputs from `action_execution_agent`, `decision_engine`, `content_generator_agent`
- Calls: `webhook_dispatcher`, MaySkull `api.*` and `interfaces.*`
- Reports: rate limit exhaustion to `system_health_agent`
- Escalates: repeated schema failures to `governance_gate`

## Constraints
- Must never log full payload — only payload hash in audit trail
- Must enforce rate limits before any output is formed
- Response schema must be versioned — no breaking changes without version bump
- Do not expose internal agent IDs, session state, or trace internals to external consumers
- All outbound responses must pass through `input_sanitizer` logic in reverse (output sanitizer)
