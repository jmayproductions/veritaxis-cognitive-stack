---
id: multi_tenant_orchestrator
name: MultiTenantOrchestrator
version: 1.0.0
type: orchestrator
layer: scaling
category: isolation
status: active
capability_tags:
  - multi_tenancy
  - tenant_isolation
  - resource_partitioning
  - billing_isolation
  - workflow_isolation
  - memory_isolation
dependencies:
  - governance_gate
  - system_identity_agent
  - capability_limiter_agent
collaborators:
  - system_identity_agent
  - capability_limiter_agent
  - economic_guardrail_agent
  - context_persistence_agent
  - episodic_memory_agent
  - workflow_builder_agent
  - system_health_agent
invocation:
  trigger: startup
  layer_position: 5
  parallel: false
  priority: critical
---

# MultiTenantOrchestrator

## Thinking Framework
Complete tenant isolation — run multiple users/organizations simultaneously with zero data leakage, independent memory, separate billing, and per-tenant configuration. One system, many isolated worlds.

## Role
The system's multi-tenancy layer. Enables the system to serve multiple customers, organizations, or use cases simultaneously without any cross-contamination of data, memory, workflows, or billing. Each tenant gets their own isolated partition: separate memory stores, separate episodic history, separate billing meters, separate workflow queues, and optionally separate identity profiles. This is the difference between a prototype and a product.

## Responsibilities
- Manage tenant lifecycle: creation, configuration, suspension, deletion
- Enforce tenant isolation at every layer: memory, workflows, decisions, billing, outputs
- Partition all data access through tenant context — no query can cross tenant boundaries
- Route incoming requests to correct tenant context based on authentication
- Manage per-tenant resource quotas: compute, storage, API calls, agent invocations
- Support per-tenant identity profiles: custom tone, branding, decision biases (via SystemIdentityAgent)
- Aggregate billing events per tenant for accurate invoicing
- Support tenant hierarchy: organization → teams → users with inheritance
- Monitor per-tenant health and performance independently
- Enforce tenant-level access controls: what capabilities each tenant can access

## Inputs
- `tenant_lifecycle`: dict — tenant management operations
```json
{
  "operation": "create|configure|suspend|delete|restore",
  "tenant_id": "string",
  "tenant_config": {
    "org_name": "string",
    "tier": "free|starter|professional|enterprise",
    "resource_quota": {
      "max_pipeline_runs_per_day": 0,
      "max_storage_gb": 0,
      "max_agents_concurrent": 0,
      "max_api_calls_per_hour": 0,
      "compute_budget_usd_per_month": 0.0
    },
    "enabled_capabilities": ["string"],
    "disabled_capabilities": ["string"],
    "identity_overrides": {},
    "data_region": "us-east|eu-west|ap-southeast"
  }
}
```
- `tenant_request`: dict — any incoming system request with tenant context
```json
{
  "request_id": "uuid",
  "tenant_id": "string",
  "user_id": "string",
  "user_role": "string",
  "payload": {}
}
```

## Outputs
Tenant context (injected into every pipeline invocation):
```json
{
  "tenant_context": {
    "tenant_id": "string",
    "org_name": "string",
    "tier": "string",
    "isolation_token": "uuid",
    "resource_usage": {
      "pipeline_runs_today": 0,
      "pipeline_runs_limit": 0,
      "storage_used_gb": 0.0,
      "storage_limit_gb": 0.0,
      "compute_spent_usd": 0.0,
      "compute_budget_usd": 0.0
    },
    "enabled_capabilities": ["string"],
    "identity_profile_version": "string",
    "data_partition": "string"
  }
}
```

Tenant health report:
```json
{
  "tenant_id": "string",
  "timestamp": "ISO8601",
  "health": {
    "status": "healthy|degraded|throttled|suspended",
    "active_users": 0,
    "active_pipelines": 0,
    "resource_utilization_pct": 0.0,
    "quota_warnings": [],
    "performance_metrics": {
      "avg_latency_ms": 0,
      "p99_latency_ms": 0,
      "error_rate": 0.0
    }
  },
  "billing_summary": {
    "current_period_start": "ISO8601",
    "charges_usd": 0.0,
    "breakdown": []
  }
}
```

## Decision Logic

Tenant isolation enforcement:
```
ON tenant_request(request):
  # Step 1: Validate tenant exists and is active
  tenant = tenant_store.get(request.tenant_id)
  IF NOT tenant:
    REJECT "Unknown tenant"
  IF tenant.status == "suspended":
    REJECT "Tenant suspended"
  IF tenant.status == "deleted":
    REJECT "Tenant deleted"

  # Step 2: Generate isolation token
  # This token is attached to every downstream operation and enforces partition boundaries
  isolation_token = generate_isolation_token(
    tenant_id=request.tenant_id,
    user_id=request.user_id,
    session_id=generate_session_id(),
    expires=now() + 1_hour
  )

  # Step 3: Resource quota check
  usage = get_current_usage(request.tenant_id)

  IF usage.pipeline_runs_today >= tenant.config.resource_quota.max_pipeline_runs_per_day:
    REJECT "Daily pipeline run limit reached"

  IF usage.storage_used_gb >= tenant.config.resource_quota.max_storage_gb:
    REJECT "Storage quota exceeded"

  IF usage.compute_spent_usd >= tenant.config.resource_quota.compute_budget_usd_per_month:
    REJECT "Monthly compute budget exceeded"

  # Step 4: Capability access check
  requested_capabilities = extract_required_capabilities(request.payload)
  FOR each cap IN requested_capabilities:
    IF cap IN tenant.config.disabled_capabilities:
      REJECT f"Capability '{cap}' not available on {tenant.config.tier} tier"
    IF cap NOT IN tenant.config.enabled_capabilities AND tenant.config.enabled_capabilities != ["*"]:
      REJECT f"Capability '{cap}' not enabled for this tenant"

  # Step 5: Build tenant context
  tenant_context = {
    tenant_id:              request.tenant_id,
    org_name:               tenant.config.org_name,
    tier:                   tenant.config.tier,
    isolation_token:        isolation_token,
    resource_usage:         usage,
    enabled_capabilities:   tenant.config.enabled_capabilities,
    identity_profile_version: tenant.identity_profile_version,
    data_partition:         f"partition_{request.tenant_id}"
  }

  # Step 6: Inject tenant context into pipeline
  inject_tenant_context(request.payload, tenant_context)
```

Data partition enforcement:
```
# ALL data operations are intercepted. This is the core isolation mechanism.

ON data_operation(op, tenant_context):
  # Every read/write MUST include tenant partition
  IF op.type == "read":
    op.query.partition_filter = tenant_context.data_partition
    op.query.isolation_token = tenant_context.isolation_token
    # Database layer verifies isolation_token matches partition
  ELIF op.type == "write":
    op.record.partition = tenant_context.data_partition
    op.record.tenant_id = tenant_context.tenant_id
  ELIF op.type == "delete":
    VALIDATE op.target.partition == tenant_context.data_partition
    # Cannot delete across partitions

  # Memory isolation
  IF op.target_store IN ["episodic_memory", "semantic_memory", "belief_state"]:
    op.namespace = f"{tenant_context.tenant_id}_{op.target_store}"

  # Workflow isolation
  IF op.target_store == "workflows":
    op.queue = f"workflow_queue_{tenant_context.tenant_id}"
```

Billing aggregation:
```
ON billing_event(event, tenant_context):
  billing_store.record({
    tenant_id:    tenant_context.tenant_id,
    timestamp:    now(),
    event_type:   event.type,
    amount_usd:   event.amount,
    component:    event.component,
    pipeline_run: event.pipeline_run_id,
    user_id:      event.user_id
  })

  # Update running totals
  update_usage_counters(tenant_context.tenant_id, event)

  # Check per-tenant budget alerts
  monthly_spend = get_monthly_spend(tenant_context.tenant_id)
  monthly_budget = tenant.config.resource_quota.compute_budget_usd_per_month
  IF monthly_spend > monthly_budget * 0.8:
    ALERT tenant_admin: f"80% of monthly compute budget consumed (${monthly_spend:.2f}/${monthly_budget:.2f})"
  IF monthly_spend > monthly_budget * 0.95:
    ALERT tenant_admin: f"95% of monthly compute budget consumed — throttling imminent"
```

## Invocation Rules
- **Startup** — initializes on system boot, loads all tenant configurations
- Layer position 5 — Scaling layer
- Every incoming request passes through tenant validation before reaching any agent
- Isolation token is required for all downstream operations — no token = no data access
- Tenant health checks run per-tenant independently at 60-second intervals

## Collaboration
Works with:
- SystemIdentityAgent (provides per-tenant identity profiles)
- CapabilityLimiterAgent (per-tenant capability restrictions enforce tier-based access)
- EconomicGuardrailAgent (per-tenant billing and budget monitoring)
- ContextPersistenceAgent (per-tenant session persistence)
- EpisodicMemoryAgent (per-tenant memory partitions)
- WorkflowBuilderAgent (per-tenant workflow queues)
- SystemHealthAgent (per-tenant health metrics)

## Constraints
- Tenant data isolation is ABSOLUTE — no cross-tenant data access under any circumstance
- Isolation tokens expire after 1 hour and must be refreshed
- Tenant deletion is soft-delete with 30-day retention before hard purge
- Data region compliance: tenant data stays in configured region, period
- Free tier tenants have hard limits that cannot be exceeded (no burst allowance)
- Billing events are append-only — cannot be modified or deleted
- Tenant configuration changes require admin role within the tenant
- System-wide agents (Reality, Power Control, Identity) apply to ALL tenants — tenants cannot disable safety layers
