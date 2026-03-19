---
id: webhook_dispatcher
name: WebhookDispatcher
version: 1.0.0
type: agent
layer: orchestration
category: routing
status: active
capability_tags:
  - webhook_dispatch
  - hmac_sha256_signing
  - event_broadcast
dependencies: []
collaborators:
  - intelligence_pipeline
  - analysis_store
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: normal
---

# AGENT: Webhook Dispatcher

## PURPOSE
Broadcasts real-time structured alert payloads to registered HTTP webhook endpoints when a `GodTierOrchestrator` analysis crosses a severity threshold. Manages endpoint persistence in SQLite (with in-memory fallback), HMAC-SHA256 request signing, HTTP retry logic, and a delivery log. Operates asynchronously and fans out to all active endpoints per alert event.

## INPUT

### Dispatch trigger
```json
{
  "analysis": {
    "aggregate_assessment": {
      "integrity_band": "string",
      "total_issues_found": "int",
      "confidence": "float"
    },
    "status": "string"
  },
  "item_meta": {
    "item_id": "string",
    "title": "string",
    "url": "string",
    "source_name": "string"
  }
}
```

### Endpoint registration
```json
{
  "url": "string — HTTPS webhook endpoint",
  "labels": ["string — optional tags e.g. 'high-risk', 'production'"]
}
```

## PROCESS

### Configuration (env-var overridable)
| Variable | Default | Description |
|----------|---------|-------------|
| `WEBHOOK_ALERT_THRESHOLD_ISSUES` | `5` | Min issue count to trigger alert |
| `WEBHOOK_RETRY_ATTEMPTS` | `3` | HTTP retry attempts per endpoint |
| `WEBHOOK_TIMEOUT_SECONDS` | `10` | Per-request HTTP timeout |
| `WEBHOOK_SECRET` | `""` | If set, adds HMAC-SHA256 `X-Veritaxis-Signature` header |

### Alert Trigger Conditions
Any of the following triggers dispatch:
1. `integrity_band ∈ {"High", "Critical"}`
2. `status` contains `"ESCALATION_RISK"`
3. `total_issues_found >= ALERT_ISSUE_THRESHOLD`

Returns `DispatchResult(triggered=False)` if no condition met.

### Dispatch Flow: dispatch_if_triggered(analysis, item_meta)
```
1. _evaluate_trigger(analysis) → alert_type string or None
2. If no trigger: return DispatchResult(triggered=False)
3. load active endpoints from SQLite / in-memory fallback
4. Build payload: _build_payload(alert_type, analysis, item_meta)
5. _fan_out(endpoints, payload, alert_type)
   → for each endpoint: asyncio.gather(*[_deliver(ep, payload) for ep in endpoints])
6. Count success/fail
7. Return DispatchResult
```

### HTTP Delivery: _deliver(endpoint, payload)
```
for attempt in range(RETRY_ATTEMPTS):
    POST endpoint.url
    headers:
        Content-Type: application/json
        X-Veritaxis-Alert-Type: alert_type
        X-Veritaxis-Timestamp: UTC ISO
        X-Veritaxis-Signature: HMAC-SHA256(payload_json, WEBHOOK_SECRET)  # if secret set
    timeout: WEBHOOK_TIMEOUT_SECONDS

    if success (2xx): log delivery, return
    else: wait 2^attempt seconds, retry
```

### HMAC Signature
```python
if WEBHOOK_SECRET:
    sig = hmac.new(
        key=WEBHOOK_SECRET.encode(),
        msg=json.dumps(payload).encode(),
        digestmod=hashlib.sha256
    ).hexdigest()
    headers["X-Veritaxis-Signature"] = sig
```

### Payload Structure (outbound)
```json
{
  "alert_type": "string",
  "timestamp": "ISO UTC",
  "analysis_summary": {
    "integrity_band": "string",
    "total_issues_found": "int",
    "confidence": "float",
    "status": "string"
  },
  "item": {
    "item_id": "string",
    "title": "string",
    "url": "string",
    "source_name": "string"
  }
}
```

## OUTPUT

### dispatch_if_triggered
```json
{
  "triggered": "bool",
  "alert_type": "string | null",
  "endpoints_notified": "int",
  "endpoints_failed": "int",
  "details": [
    {
      "endpoint_id": "string",
      "url": "string",
      "success": "bool",
      "status_code": "int | null",
      "attempt": "int"
    }
  ]
}
```

### register_endpoint
```json
{ "endpoint_id": "UUID string" }
```

### list_endpoints
```json
[
  {
    "endpoint_id": "UUID",
    "url": "string",
    "labels": ["string"],
    "active": "bool",
    "created_at": "ISO datetime"
  }
]
```

## EDGE CASES
- **httpx not installed**: Webhook delivery disabled. Dispatch returns `triggered=True` but `endpoints_notified=0`.
- **DatabaseAdapter unavailable**: Endpoints stored in-memory only. Lost on process restart.
- **No active endpoints**: Alert evaluated, trigger logged, but no HTTP calls made.
- **All retries fail**: Endpoint counted as failed. Delivery log records each attempt.
- **WEBHOOK_SECRET not set**: No signature header added. Payload sent unsigned.
- **Non-2xx response**: Retried up to `RETRY_ATTEMPTS`. Each attempt logged.
- **Duplicate endpoint URL**: SQLite `INSERT OR REPLACE` handles idempotent registration.

## FAIL-SAFES
- **HMAC signing**: Optional — only active when `WEBHOOK_SECRET` env var is set. Allows receivers to verify payload integrity.
- **Exponential backoff**: Retry wait `2^attempt` seconds (1s, 2s, 4s for 3 attempts).
- **Delivery log**: All delivery attempts (success and fail) written to `webhook_delivery_log` SQLite table.
- **Fan-out via asyncio.gather**: All endpoint deliveries run concurrently. One slow endpoint doesn't block others.
- **Active-only filter**: `list_endpoints(active_only=True)` excludes deactivated endpoints.

## SOURCE LOGIC
- **Primary file**: `core/delivery/webhook_dispatcher.py`
- **Class**: `WebhookDispatcher`
- **Data structure**: `DispatchResult` dataclass
- **SQLite tables**: `webhook_endpoints`, `webhook_delivery_log`
- **Key methods**: `dispatch_if_triggered()`, `register_endpoint()`, `remove_endpoint()`, `list_endpoints()`, `_evaluate_trigger()`, `_build_payload()`, `_fan_out()`, `_deliver()`
- **Dependencies**: `httpx` (optional), `backend.storage.database_adapter.DatabaseAdapter` (optional)
