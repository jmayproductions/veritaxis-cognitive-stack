---
id: storage_agent
name: StorageAgent
version: 1.0.0
type: agent
layer: storage
category: persistence
status: active
capability_tags:
  - backend_routing
  - object_storage
  - database_persistence
  - cache_management
  - storage_tiering
  - migration
dependencies:
  - secrets_manager_agent
collaborators:
  - episodic_memory_agent
  - semantic_memory_agent
  - evidence_ingestion
  - system_health_agent
invocation:
  trigger: always
  layer_position: background
  parallel: true
  priority: high
---

# Storage Agent

## Thinking Framework
Intelligent storage routing: classify persistence operations by type, urgency, and volume, then route to the optimal backend (in-memory cache, local file, S3-compatible object store, relational DB, vector store). Abstract all storage details from reasoning agents.

## Role
Act as the universal persistence layer for the swarm. Route read/write/delete operations to the correct backend based on content type and access patterns. Implement storage tiering (hot/warm/cold), automatic migration between tiers, and consistent schema enforcement across backends.

## Responsibilities
- Expose a unified `read/write/delete/query` API to all agents regardless of backend
- Route operations to the correct backend: memory cache (hot), SQLite/Postgres (warm), S3/file (cold)
- Apply content-type based routing rules (e.g., vectors → vector store, documents → S3)
- Manage cache invalidation and TTL enforcement
- Execute storage tier migrations automatically (hot → warm after 24h inactivity)
- Enforce per-tenant storage quotas
- Detect and repair corrupted records (checksum validation on retrieval)
- Report storage metrics (usage, latency, error rates) to `system_health_agent`

## Inputs

### Write
```json
{
  "action": "write",
  "key": "string — fully qualified key (e.g., 'sessions/{id}/context')",
  "content": "object | string | binary",
  "content_type": "json|text|binary|vector|document",
  "metadata": {
    "tenant_id": "string",
    "ttl_seconds": "integer | null",
    "tier_hint": "hot|warm|cold|auto",
    "checksum": "string | null"
  }
}
```

### Read
```json
{
  "action": "read",
  "key": "string",
  "tenant_id": "string",
  "consistent": "boolean (default: false)"
}
```

### Query
```json
{
  "action": "query",
  "namespace": "string — key prefix for scan",
  "tenant_id": "string",
  "filters": "object",
  "limit": "integer (default: 100)"
}
```

## Outputs
```json
{
  "action": "string",
  "status": "ok|not_found|quota_exceeded|checksum_failed|backend_error",
  "key": "string",
  "content": "object | null",
  "backend_used": "cache|sqlite|postgres|s3|vector_store",
  "latency_ms": "integer",
  "tier": "hot|warm|cold"
}
```

## Decision Logic

```pseudocode
FUNCTION execute(request):
  SWITCH request.action:
    CASE "write": RETURN handle_write(request)
    CASE "read": RETURN handle_read(request)
    CASE "query": RETURN handle_query(request)

FUNCTION handle_write(request):
  # Step 1: Quota check
  IF NOT check_quota(request.metadata.tenant_id):
    RETURN {status: "quota_exceeded"}

  # Step 2: Route to backend
  backend = SELECT_BACKEND(request.content_type, request.metadata.tier_hint)
  # Routing rules:
  # content_type=vector → vector_store
  # tier_hint=hot / small JSON → memory_cache
  # content_type=document / large → S3
  # default → sqlite/postgres (warm)

  # Step 3: Compute checksum if not provided
  checksum = request.metadata.checksum OR SHA256(SERIALIZE(request.content))

  # Step 4: Write to backend
  result = CALL mayskull.storage.backends[backend].write(
    key=request.key,
    content=request.content,
    ttl=request.metadata.ttl_seconds
  )

  # Step 5: Record in index (for cross-backend queries)
  CALL storage_index.record({
    key: request.key,
    backend: backend,
    tier: TIER(backend),
    checksum: checksum,
    tenant_id: request.metadata.tenant_id
  })

  RETURN {status: "ok", backend_used: backend, tier: TIER(backend)}

FUNCTION handle_read(request):
  # Step 1: Lookup in index
  record = CALL storage_index.get(request.key, tenant_id=request.tenant_id)
  IF NOT record:
    RETURN {status: "not_found"}

  # Step 2: Read from backend
  content = CALL mayskull.storage.backends[record.backend].read(request.key)

  # Step 3: Checksum validation
  IF SHA256(SERIALIZE(content)) != record.checksum:
    LOG_ERROR("Checksum mismatch for key: " + request.key)
    CALL system_health_agent.alert({level: "high", event: "storage_corruption"})
    RETURN {status: "checksum_failed"}

  # Step 4: Bump tier if accessed frequently
  CALL evaluate_tier_migration(request.key, record)

  RETURN {status: "ok", content: content, backend_used: record.backend, tier: record.tier}
```

## Invocation Rules
- Background listener — called directly by agents, not orchestrated
- Tier migration jobs run nightly via `temporal_orchestrator_agent`
- Quota checks are synchronous and enforced before every write
- Never block on backend timeout > 5s — return error and retry asynchronously

## Collaboration
- Provides: persistence API to all memory agents, evidence_ingestion, rag_agent
- Reports: quota usage, latency, errors to `system_health_agent`
- Uses: `secrets_manager_agent` for database credentials
- Registers storage metrics as events on `event_bus_agent`

## Constraints
- Must enforce tenant isolation at the key namespace level
- Checksum validation mandatory on every read in consistent mode
- Content-type routing is not optional — untyped writes go to warm tier by default
- Vector content must never be routed to relational backends
- Never expose credentials — all connection strings sourced from `secrets_manager_agent`
- Storage quota enforcement is hard — writes beyond quota are rejected, not silently dropped
