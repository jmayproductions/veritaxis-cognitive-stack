---
id: tool_registry
name: ToolRegistry
version: 1.0.0
type: agent
layer: orchestration
category: routing
status: active
capability_tags:
  - tool_registry
  - service_discovery
  - graceful_degradation
dependencies: []
collaborators:
  - agent_registry
  - unified_orchestrator
invocation:
  trigger: startup
  layer_position: null
  parallel: false
  priority: high
---

# AGENT: Tool Registry

## PURPOSE
Deterministic service registry that maps `eventType` identifiers to intelligence service classes. Provides safe import with graceful degradation — if a service fails to import, it is recorded as unavailable rather than crashing the backend. Single resolution point for all event-driven service dispatch.

## INPUT

### Registration (boot-time)
```json
{
  "event_type": "string — unique event type identifier (from service class's eventType attribute)",
  "service_class": "class reference — service class with eventType attribute"
}
```

### Resolution (runtime)
```json
{
  "event_type": "string — event type to resolve"
}
```

## PROCESS

### Step 1: Safe Import Pattern
```python
def safe_import(module_path: str, class_name: str) -> Optional[class]:
    try:
        module = __import__(module_path, fromlist=[class_name])
        return getattr(module, class_name)
    except Exception:
        log warning → return None
```
- Uses `__import__` with `fromlist` for dynamic module loading.
- Never raises on import failure. Returns None.

### Step 2: Service Discovery (module-level)
12 service classes attempted:

| Module Path | Class Name |
|-------------|-----------|
| `backend.services.intelligence.amplification` | `AmplificationService` |
| `backend.services.intelligence.narrative_injection` | `NarrativeInjectionService` |
| `backend.services.intelligence.belief_timeline` | `BeliefTimelineService` |
| `backend.services.intelligence.cross_platform` | `CrossPlatformService` |
| `backend.services.transcription_service` | `TranscriptionService` |
| `backend.services.intelligence.batch_transcription` | `BatchTranscriptionService` |
| `backend.services.intelligence.god_tier_service` | `GodTierService` |
| `backend.services.intelligence.agent_planning_service` | `AgentPlanningService` |
| `backend.services.intelligence.znie_narrative_service` | `ZNIENarrativeIntegrityService` |
| `backend.services.intelligence.znie_transparency_service` | `ZNIETransparencyReportService` |
| `backend.services.intelligence.znie_feed_monitor_service` | `ZNIELiveFeedMonitorService` |
| `backend.services.intelligence.agent_registry_service` | `AgentRegistryService` |

Successfully imported classes stored in `_service_classes` dict.

### Step 3: Safe Registration
```python
def _safe_register(class_name):
    svc = _service_classes.get(class_name)
    if svc and hasattr(svc, 'eventType'):
        ToolRegistry.register(svc.eventType, svc)
    elif not svc:
        ToolRegistry.register_unavailable(
            class_name.replace("Service", "").lower(),
            f"{class_name} failed to import"
        )
```
- Only registers if the class has an `eventType` attribute.
- Failed imports tracked in `_unavailable` dict with reason.

### Step 4: Resolution
```python
def resolve(event_type: str) -> service_instance:
    service_class = _registry.get(event_type)
    if not service_class:
        if event_type in _unavailable:
            raise ValueError(f"Service unavailable: {_unavailable[event_type]}")
        raise ValueError(f"No service registered for: {event_type}")
    return service_class()  # Fresh instance per resolution
```
- Returns a **new instance** each time (factory pattern).
- Distinguishes between "never registered" and "known unavailable".

## OUTPUT

### resolve(event_type)
Returns: service instance (freshly instantiated).

### list_available()
```json
{
  "amplification_analysis": "AmplificationService",
  "narrative_injection": "NarrativeInjectionService",
  "...": "..."
}
```

### list_unavailable()
```json
{
  "crosspLatform": "CrossPlatformService failed to import",
  "...": "reason string"
}
```

## EDGE CASES
- **Service import fails**: Logged as warning. Registered as unavailable. Other services unaffected.
- **Service missing eventType attribute**: Not registered (silently skipped). Not tracked as unavailable.
- **Resolve unknown event_type**: Raises `ValueError` with "No service registered" message.
- **Resolve unavailable event_type**: Raises `ValueError` with the specific failure reason.
- **All services fail to import**: Registry is empty. `list_available()` returns `{}`. System runs in fully degraded mode.
- **Service instantiation fails at resolve time**: Exception propagates to caller (not caught by registry).

## FAIL-SAFES
- **Boot isolation**: Every service import is independently try/except wrapped. One broken service cannot crash the backend.
- **Dual tracking**: Both available (`_registry`) and unavailable (`_unavailable`) services tracked for full observability.
- **No silent failures**: Unavailable services produce logged warnings at boot and descriptive errors at resolve time.
- **Class-level registry**: `_registry` and `_unavailable` are class variables — shared singleton state across all `ToolRegistry` usages.
- **Fresh instances**: `resolve()` creates new instances, preventing state leakage between requests.

## SOURCE LOGIC
- **Primary file**: `backend/tools/registry.py`
- **Class**: `ToolRegistry` (class-level registry pattern)
- **Helper**: `safe_import(module_path, class_name) → Optional[class]`
- **Key methods**: `register()`, `register_unavailable()`, `resolve()`, `list_available()`, `list_unavailable()`
- **Boot-time**: Module-level `_imports` list + loop calling `_safe_register()` for all 12 services
