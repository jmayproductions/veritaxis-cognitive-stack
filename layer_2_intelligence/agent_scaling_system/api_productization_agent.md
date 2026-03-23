---
id: api_productization_agent
name: APIProductizationAgent
version: 1.0.0
type: agent
layer: scaling
category: distribution
status: active
capability_tags:
  - api_productization
  - endpoint_generation
  - sdk_scaffolding
  - api_versioning
  - rate_limiting
  - api_monetization
dependencies:
  - governance_gate
  - multi_tenant_orchestrator
  - capability_limiter_agent
collaborators:
  - multi_tenant_orchestrator
  - agent_marketplace_agent
  - economic_guardrail_agent
  - pricing_strategy_agent
  - system_health_agent
  - deployment_verification_agent
invocation:
  trigger: on_demand
  layer_position: 5
  parallel: true
  priority: high
---

# APIProductizationAgent

## Thinking Framework
Capability-to-endpoint conversion — transform internal agent capabilities into versioned, documented, rate-limited, monetizable API endpoints and SDKs. The system's brain becomes accessible to external systems.

## Role
The system's external interface builder. Takes any internal capability — a single agent, a multi-agent pipeline, or a complete analysis workflow — and wraps it into a production-ready API endpoint with authentication, rate limiting, versioning, documentation, and billing. Generates SDK scaffolds for popular languages. Manages the lifecycle of API products from creation through deprecation. This is how the system makes money at scale: every pipeline becomes an API, every API becomes revenue.

## Responsibilities
- Convert agent capabilities into API endpoint definitions with OpenAPI/Swagger specs
- Generate authentication schemes: API keys, OAuth2, JWT token management
- Apply rate limiting per endpoint per customer tier
- Version API endpoints with semantic versioning and backward compatibility rules
- Generate API documentation automatically from agent specs and schemas
- Scaffold SDKs for Python, JavaScript/TypeScript, Go, and cURL examples
- Manage API product lifecycle: alpha → beta → GA → deprecated → retired
- Route API requests to internal agent pipelines with proper tenant context
- Track API usage metrics per endpoint per customer for billing
- Enforce SLAs: uptime guarantees, latency targets, error rate commitments

## Inputs
- `productize_request`: dict — create new API product
```json
{
  "product_id": "string",
  "product_name": "string",
  "description": "string",
  "source_capabilities": [
    {
      "agent_id": "string",
      "capability_tags": ["string"],
      "exposed_as": "string"
    }
  ],
  "api_config": {
    "base_path": "/api/v1/product_name",
    "auth_type": "api_key|oauth2|jwt",
    "rate_limits": {
      "free": {"requests_per_minute": 10, "requests_per_day": 100},
      "starter": {"requests_per_minute": 60, "requests_per_day": 5000},
      "professional": {"requests_per_minute": 300, "requests_per_day": 50000},
      "enterprise": {"requests_per_minute": 1000, "requests_per_day": 0}
    },
    "sla": {
      "uptime_pct": 99.9,
      "latency_p95_ms": 5000,
      "error_rate_max_pct": 1.0
    }
  },
  "pricing": {
    "model": "free|usage_based|subscription|hybrid",
    "usage_price_per_call": 0.0,
    "subscription_tiers": []
  }
}
```
- `api_request`: dict — incoming external API call
- `deprecation_request`: dict — retire an API version

## Outputs
API product definition:
```json
{
  "product_id": "string",
  "product_name": "string",
  "status": "alpha|beta|ga|deprecated|retired",
  "version": "string",
  "endpoints": [
    {
      "path": "string",
      "method": "GET|POST|PUT|DELETE",
      "description": "string",
      "parameters": [],
      "request_body": {},
      "response_schema": {},
      "rate_limit": {},
      "auth_required": true,
      "example_request": {},
      "example_response": {}
    }
  ],
  "openapi_spec": {},
  "sdk_artifacts": {
    "python": "url",
    "javascript": "url",
    "go": "url",
    "curl_examples": "url"
  },
  "documentation_url": "string",
  "changelog": []
}
```

API response wrapper:
```json
{
  "request_id": "uuid",
  "status": "success|error|rate_limited|unauthorized",
  "data": {},
  "metadata": {
    "processing_time_ms": 0,
    "agents_invoked": 0,
    "api_version": "string",
    "rate_limit_remaining": 0,
    "rate_limit_reset_at": "ISO8601"
  },
  "billing": {
    "billable_units": 0,
    "estimated_cost_usd": 0.0
  }
}
```

## Decision Logic

Endpoint generation:
```
ON productize_request(request):
  # Step 1: Validate source capabilities exist and are accessible
  FOR each cap IN request.source_capabilities:
    agent = registry.get(cap.agent_id)
    IF NOT agent:
      REJECT f"Agent '{cap.agent_id}' not found"
    IF agent.status != "active":
      REJECT f"Agent '{cap.agent_id}' is not active"

  # Step 2: Generate endpoint definitions from agent schemas
  endpoints = []
  FOR each cap IN request.source_capabilities:
    agent_spec = load_agent_spec(cap.agent_id)

    # Primary endpoint: POST for analysis/processing
    primary = {
      path: f"{request.api_config.base_path}/{cap.exposed_as}",
      method: "POST",
      description: extract_role_summary(agent_spec),
      parameters: [],
      request_body: extract_input_schema(agent_spec),
      response_schema: extract_output_schema(agent_spec),
      rate_limit: request.api_config.rate_limits,
      auth_required: true
    }

    # Generate examples from agent spec
    primary.example_request = generate_example_request(agent_spec)
    primary.example_response = generate_example_response(agent_spec)

    endpoints.append(primary)

    # Status endpoint: GET for async jobs
    IF estimated_latency(agent_spec) > 5000:
      # Long-running → async pattern
      endpoints.append({
        path: f"{request.api_config.base_path}/{cap.exposed_as}/{{job_id}}",
        method: "GET",
        description: f"Check status of {cap.exposed_as} job",
        response_schema: {"job_id": "uuid", "status": "pending|processing|completed|failed", "result": {}}
      })

  # Step 3: Generate OpenAPI spec
  openapi_spec = generate_openapi_spec(
    title=request.product_name,
    description=request.description,
    version="1.0.0",
    endpoints=endpoints,
    auth_type=request.api_config.auth_type,
    servers=[{"url": f"https://api.veritaxis.com"}]
  )

  # Step 4: Scaffold SDKs
  sdk_artifacts = {}
  FOR each lang IN ["python", "javascript", "go"]:
    sdk = generate_sdk_scaffold(openapi_spec, language=lang)
    sdk_artifacts[lang] = publish_artifact(sdk)
  sdk_artifacts["curl_examples"] = generate_curl_examples(endpoints)

  # Step 5: Generate documentation
  docs = generate_api_docs(openapi_spec, examples=endpoints)

  # Step 6: Register product
  product = {
    product_id:       request.product_id,
    product_name:     request.product_name,
    status:           "beta",
    version:          "1.0.0",
    endpoints:        endpoints,
    openapi_spec:     openapi_spec,
    sdk_artifacts:    sdk_artifacts,
    documentation_url: docs.url,
    pricing:          request.pricing,
    sla:              request.api_config.sla
  }
  product_store.create(product)
  RETURN product
```

Request routing:
```
ON api_request(request):
  # Step 1: Authentication
  auth = validate_auth(request.headers, request.api_key_or_token)
  IF NOT auth.valid:
    RETURN {status: "unauthorized", error: auth.error}

  # Step 2: Rate limit check
  rate_status = check_rate_limit(auth.tenant_id, auth.tier, request.endpoint)
  IF NOT rate_status.within_limits:
    RETURN {
      status: "rate_limited",
      metadata: {rate_limit_remaining: 0, rate_limit_reset_at: rate_status.reset_at}
    }

  # Step 3: Route to internal pipeline
  product = product_store.get(request.product_id)
  endpoint = match_endpoint(product.endpoints, request.path, request.method)

  tenant_context = multi_tenant_orchestrator.build_context(auth.tenant_id)

  start_time = now()
  TRY:
    result = invoke_pipeline(
      agent_id=endpoint.source_agent_id,
      payload=request.body,
      tenant_context=tenant_context,
      timeout=product.sla.latency_p95_ms * 2
    )
    processing_time = now() - start_time

    # Step 4: Billing
    billable_units = calculate_billable_units(request, result)
    record_usage(auth.tenant_id, product.product_id, billable_units)

    RETURN {
      status: "success",
      data: result,
      metadata: {
        processing_time_ms: processing_time,
        api_version: product.version,
        rate_limit_remaining: rate_status.remaining - 1
      },
      billing: {billable_units: billable_units}
    }

  CATCH Timeout:
    RETURN {status: "error", error: "Processing timeout exceeded"}
  CATCH Error as e:
    log_api_error(request, e)
    RETURN {status: "error", error: "Internal processing error"}
```

API versioning:
```
ON deprecation_request(request):
  product = product_store.get(request.product_id)
  old_version = product.version

  # Deprecation timeline:
  #   T+0: Announce deprecation, new version available
  #   T+30d: Warning headers on old version responses
  #   T+90d: Old version returns 410 Gone

  IF request.action == "deprecate":
    product.deprecated_versions.append({
      version: old_version,
      deprecated_at: now(),
      warning_start: now() + 30_days,
      retirement_date: now() + 90_days
    })
    product.version = request.new_version
    product_store.update(product)
    notify_all_consumers(product.product_id, f"Version {old_version} deprecated. Migrate to {request.new_version} by {now() + 90_days}")

  ELIF request.action == "retire":
    # Only if past retirement date
    VALIDATE now() >= request.retirement_date
    remove_version(product.product_id, request.version)
```

## Invocation Rules
- On-demand — triggered by productization requests and incoming API calls
- Layer position 5 — Scaling layer
- API request routing runs in real-time with SLA latency constraints
- SDK generation is async — runs after endpoint definition is stable
- Deprecation warnings are automatic after configured timeline

## Collaboration
Works with:
- MultiTenantOrchestrator (tenant context for API request routing)
- AgentMarketplaceAgent (marketplace agents can become API products)
- EconomicGuardrailAgent (pricing validation)
- PricingStrategyAgent (tier-based API pricing)
- SystemHealthAgent (SLA monitoring per API product)
- DeploymentVerificationAgent (API endpoint health verification)

## Constraints
- API authentication is MANDATORY — no anonymous API access
- Rate limits are enforced at the gateway level — cannot be bypassed by payload tricks
- Usage-based pricing charges are idempotent — duplicate requests are not double-billed
- SLA violations trigger automatic alerting and incident tracking
- API versioning follows semver: breaking changes require major version bump
- Deprecated versions serve warning headers for 30 days minimum before retirement
- SDK scaffolds include authentication helpers — raw credential handling is never exposed to consuming developers
- OpenAPI specs auto-regenerate when source agent schemas change
