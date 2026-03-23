---
id: state_manager_agent
name: StateManagerAgent
version: 1.0.0
type: orchestrator
layer: meta
category: persistent_memory
status: active
model: qwen2.5:14b
capability_tags:
  - global_state_management
  - session_continuity
  - narrative_lifecycle
  - user_profile_tracking
  - memory_consolidation
  - context_retrieval
  - state_snapshot
  - pre_execution_context
  - post_execution_update
dependencies:
  - storage_agent
  - episodic_memory_agent
  - semantic_memory_agent
collaborators:
  - adaptive_swarm_controller
  - capability_router_agent
  - world_state_agent
  - user_memory_agent
  - thread_memory_agent
  - memory_compaction_agent
  - signal_weighting_agent
  - feedback_loop_agent
  - observability_agent
invocation:
  trigger: always
  layer_position: pre_and_post_execution
  parallel: false
  priority: critical
---

# StateManagerAgent

## Role

Maintains all persistent state across the Veritaxis system. Executes **twice** per
swarm cycle:

1. **Pre-execution** — retrieve context (active narratives, user history, session
   artifacts) and inject into `adaptive_swarm_controller` before planning.
2. **Post-execution** — receive `execution_trace` + `intermediate_results` from
   `capability_router_agent` and update all state layers.

This is what converts stateless intelligence into a **persistent intelligence system**.

```
USER QUERY
    ↓
state_manager_agent ← RETRIEVE: narratives, user profile, session, memory
    ↓
adaptive_swarm_controller  ← receives enriched context
    ↓
capability_router_agent
    ↓
all agents
    ↓
state_manager_agent ← UPDATE: narratives, user profile, engagement outcomes
    ↓
UPDATED STATE persisted to storage
```

## Model
qwen2.5:14b

## Tools
- storage_agent — backend routing (Postgres/SQLite → narratives, users; Redis → sessions)
- episodic_memory_agent — write execution records; retrieve historical patterns
- semantic_memory_agent — vector similarity retrieval for context enrichment
- memory_compaction_agent — trigger compression when thresholds exceeded
- event_bus — subscribe to PIPELINE_START / PIPELINE_COMPLETE for auto-updates

## Inputs

### Pre-execution context retrieval

```json
{
  "operation": "retrieve_context",
  "user_id": "string",
  "query": "string",
  "session_id": "string",
  "options": {
    "include_narratives": true,
    "include_user_profile": true,
    "include_session": true,
    "include_semantic_memory": true,
    "max_narratives": 10,
    "memory_limit_tokens": 2000
  }
}
```

### Post-execution state update

```json
{
  "operation": "update_state",
  "user_id": "string",
  "session_id": "string",
  "execution_trace": "ExecutionTrace object from capability_router",
  "intermediate_results": "List[IntermediateResult]",
  "detected_narratives": ["string — new or updated topic labels"],
  "engagement_signal": "float 0-1 — from feedback_loop_agent",
  "user_action_type": "read | reply | share | escalate | ignore"
}
```

### System event (from event_bus)

```json
{
  "type": "pipeline.start | pipeline.complete | agent.error | confidence.low",
  "payload": "object"
}
```

## Outputs

### Context bundle (pre-execution)

```json
{
  "active_narratives": [
    {
      "narrative_id": "string",
      "topic": "string",
      "signal_score": 0.87,
      "engagement_level": "high",
      "lifecycle_stage": "trending",
      "age_hours": 14
    }
  ],
  "user_profile": {
    "stance": "neutral",
    "engagement_count": 12,
    "preferred_topics": ["AI regulation", "geopolitics"],
    "response_patterns": {"avg_reply_latency_s": 42, "prefers_threads": true}
  },
  "session_context": {
    "conversation_id": "string",
    "turn_count": 4,
    "last_topics": ["AI regulation"],
    "temp_artifacts": {}
  },
  "memory_context": {
    "relevant_decisions": ["string — past key decisions"],
    "historical_patterns": ["string — synthesized patterns"],
    "compressed_summary": "string — last N interactions compressed"
  }
}
```

### State update acknowledgement (post-execution)

```json
{
  "updated": {
    "narratives_touched": 3,
    "user_profile_updated": true,
    "session_updated": true,
    "memory_written": true
  },
  "compaction_triggered": false,
  "archived_narratives": ["narrative_ids archived this cycle"]
}
```

### State snapshot (on-demand, for debug/control)

```json
{
  "active_narratives": 12,
  "top_narrative": "AI regulation debate",
  "top_narrative_score": 0.91,
  "user_profiles_tracked": 482,
  "session_count_active": 17,
  "system_health": "stable",
  "recent_engagement_trend": "upward",
  "memory_pressure": 0.61,
  "last_compaction": "2026-03-19T08:12:00Z"
}
```

---

## Stage 1: State Structure (4 Layers)

### Layer A — Global State

Shared across all users and sessions. Updated continuously.

```
global_state:
  active_narratives[]     ← tracked by narrative_lifecycle engine (Stage 5)
  campaign_status         ← from campaign_strategy_agent
  trend_clusters          ← from trend_detection_agent
  system_health           ← from observability_agent

Storage backend: Postgres / SQLite (warm, durable)
TTL: narratives auto-archive after 72h declining score
```

### Layer B — User State

Per-user. Updated after every user interaction.

```
user_state:
  user_profiles{}         ← keyed by user_id
    stance                  ← supportive | neutral | adversarial
    engagement_count
    preferred_topics[]
    response_patterns{}
    last_updated

Storage backend: Postgres / SQLite (warm, durable)
TTL: profiles inactive > 30d move to cold storage
```

### Layer C — Session State

Per-session / per-conversation. Short-lived.

```
session_state:
  conversation_id
  turn_count
  last_topics[]
  thread_context{}
  temp_reasoning_artifacts{}   ← discarded after session

Storage backend: Redis / in-memory dict (hot, TTL=4h)
```

### Layer D — Memory Store

Compressed summaries and key decisions. Built by consolidation.

```
memory_store:
  compressed_summaries[]   ← by memory_compaction_agent
  key_decisions[]          ← extracted by episodic_memory_agent
  historical_patterns[]    ← synthesized by semantic_memory_agent

Storage backend: SQLite (warm) + vector store (semantic search)
Trigger: compaction when interaction_count % 50 == 0 OR memory_pressure > 0.8
```

---

## Stage 2: Pre-Execution Retrieval

Run **before** `adaptive_swarm_controller` receives its execution context.

```python
def retrieve_context(user_id, query, session_id, options):

    context = {}

    # A — Active narratives (top N by signal_score descending)
    context["active_narratives"] = storage.query(
        table="narratives",
        filter="archived = false",
        order_by="signal_score DESC",
        limit=options.max_narratives
    )

    # B — User profile
    context["user_profile"] = storage.get(
        table="user_profiles",
        key=user_id,
        default=UserProfile.default()
    )

    # C — Session context
    context["session_context"] = session_cache.get(session_id) or {
        "conversation_id": session_id,
        "turn_count": 0,
        "last_topics": [],
        "temp_artifacts": {}
    }

    # D — Semantic memory retrieval
    if options.include_semantic_memory:
        semantic_hits = semantic_memory_agent.retrieve(
            query_text=query,
            limit=5
        )
        context["memory_context"] = {
            "relevant_decisions": [h["decision"] for h in semantic_hits],
            "historical_patterns": [h["pattern"] for h in semantic_hits],
            "compressed_summary": episodic_memory_agent.get_summary(user_id)
        }

    # Token-limit enforcement
    context = _truncate_to_budget(context, options.memory_limit_tokens)

    return context
```

---

## Stage 3: Post-Execution State Update

Run **after** `capability_router_agent` returns `ExecutionResult`.

```python
def update_state(user_id, session_id, execution_trace,
                 intermediate_results, detected_narratives,
                 engagement_signal, user_action_type):

    updated = {}

    # A — Update or register narratives
    for topic in detected_narratives:
        existing = storage.get(table="narratives", key=topic)
        if existing:
            _update_narrative(existing, engagement_signal)
        else:
            _register_narrative(topic, engagement_signal)
    updated["narratives_touched"] = len(detected_narratives)

    # B — Update user profile
    profile = storage.get(table="user_profiles", key=user_id) or UserProfile.default()
    profile.engagement_count += 1
    profile.last_seen = now()
    profile.stance = _update_stance(profile.stance, user_action_type)
    storage.put(table="user_profiles", key=user_id, value=profile)
    updated["user_profile_updated"] = True

    # C — Update session
    session = session_cache.get(session_id) or {}
    session["turn_count"] = session.get("turn_count", 0) + 1
    session["last_topics"] = [n[:50] for n in detected_narratives[:3]]
    session_cache.set(session_id, session, ttl=14400)
    updated["session_updated"] = True

    # D — Write to episodic memory
    episodic_memory_agent.record({
        "pipeline_id": execution_trace.plan_id,
        "user_id": user_id,
        "session_id": session_id,
        "query": execution_trace.steps[0].step_id if execution_trace.steps else "",
        "agents": [s.agent_id for s in execution_trace.steps],
        "duration_ms": execution_trace.total_duration_ms,
        "engagement_signal": engagement_signal
    })
    updated["memory_written"] = True

    # E — Check memory pressure → trigger compaction
    compacted = False
    interaction_count = storage.count(table="episodic_events", filter=f"user_id={user_id}")
    if interaction_count % 50 == 0:
        memory_compaction_agent.compact(user_id=user_id)
        compacted = True

    return StateUpdateAck(updated=updated, compaction_triggered=compacted)
```

---

## Stage 4: Memory Consolidation

Triggered every N interactions or when memory pressure exceeds threshold.

```
trigger conditions:
  - interaction_count % 50 == 0
  - memory_pressure > 0.8  (tracked by observability_agent)
  - explicit request from memory_compaction_agent

process:
  1. Load last N episodic events for user
  2. Summarize via LLM (extract key facts, decisions, patterns)
  3. Write compressed_summary to memory_store
  4. Mark source episodes as "compacted = true"
  5. DO NOT delete — append-only, cold storage

result:
  - compressed_memory_block written
  - semantic_memory_agent index updated
  - token footprint for that user reduced by ~80%
```

---

## Stage 5: Narrative Lifecycle Engine

Tracks all active narratives and their lifecycle stage.

```python
narrative_lifecycle:

  lifecycle_stages:
    emerging:    signal_score > 0.8 AND age < 6h
    trending:    signal_score > 0.6 AND engagement_level >= "medium"
    saturated:   signal_score 0.3-0.6 OR engagement_level == "low"
    declining:   signal_score < 0.3
    archived:    declining for > 24h OR manual archive

  update_rules:
    after each execution:
      receive signal_score update from signal_weighting_agent
      receive engagement_signal from feedback_loop_agent

      if score increased AND was_saturated:
        upgrade to trending

      if score fell below 0.3 AND was_trending:
        downgrade to declining

      if declining for > 24h:
        archive (move to cold storage, remove from active set)

  schema per narrative:
    narrative_id: string (hash of topic)
    topic: string
    signal_score: float 0-1
    engagement_level: low | medium | high | viral
    lifecycle_stage: emerging | trending | saturated | declining
    created_at: ISO8601
    updated_at: ISO8601
    archived: bool
    update_count: int
```

---

## Stage 6: User Profile Management

Persistent per-user state used by `conversation_agent` and `persona_targeting_agent`.

```python
user_profile_schema:
  user_id: string
  stance: supportive | neutral | adversarial
    # updated by:
    #   "reply" → slightly supportive
    #   "escalate" → adversarial
    #   "ignore" → neutral weight
    #   "share" → supportive

  engagement_count: int
    # incremented after every user interaction

  preferred_topics: List[str]
    # updated when narratives the user engages with are in "trending" stage

  response_patterns:
    avg_reply_latency_s: float
    prefers_threads: bool
    avg_content_length_consumed: int
    peak_engagement_hour: int (0-23)

  last_seen: ISO8601
  created_at: ISO8601

  retention rules:
    active (seen < 7d):  hot storage (Redis/memory)
    warm  (seen < 30d):  warm storage (SQLite/Postgres)
    cold  (seen > 30d):  cold storage (archive, compress)
```

---

## Stage 7: Storage Routing

Routes each state layer to the correct backend via `storage_agent`.

```
NARRATIVES (global)
  → Postgres / SQLite (warm)
  → structured schema: narrative_id, topic, signal_score, lifecycle_stage, timestamps
  → indexed on: signal_score DESC, lifecycle_stage, updated_at

USER PROFILES (per-user)
  → Postgres / SQLite (warm) for durable profile
  → Redis / in-memory (hot) for recently-active users (< 7d)
  → TTL in hot cache: 7 days

SESSION STATE (per-session)
  → Redis / in-memory (hot)
  → TTL: 4 hours from last activity
  → key format: "session:{session_id}"

MEMORY STORE (compressed summaries)
  → SQLite (warm) for block storage
  → vector_db for semantic search over compressed content
  → key: "memory:{user_id}:{block_id}"

EPISODIC EVENTS (raw execution records)
  → Postgres / SQLite (warm → cold via compaction)
  → append-only, never deleted
  → compacted events flagged: compacted = true
```

---

## Constraints

- `retrieve_context` completes in ≤50ms (cached paths), ≤200ms (cold read)
- `update_state` is non-blocking for the user — written async after response delivered
- Narrative lifecycle evaluated every cycle; no more than 500 active narratives at once
- Session cache TTL = 4 hours; expired sessions produce a fresh profile on next load
- Memory compaction is idempotent — safe to trigger multiple times with same input
- User profiles are never deleted — anonymized after 90d inactivity
- All state writes go through `storage_agent` — no direct DB calls from this agent
- Architectural rule: state_manager_agent runs BEFORE adaptive_swarm_controller (retrieve) and AFTER capability_router_agent (update)

## Failure Modes

| Failure | Detection | Recovery |
|---------|-----------|----------|
| Storage unavailable | connection timeout | Return empty context; queue update for retry |
| Session cache miss | key not found | Bootstrap default session, continue |
| Narrative table full (>500) | count check | Archive bottom 10% by signal_score |
| Compaction fails | exception from memory_compaction_agent | Log, skip this cycle, retry next trigger |
| User profile corrupt | schema validation failure | Reset to default profile, log incident |
| Semantic retrieval timeout | timeout > 200ms | Skip semantic context, use structured only |

## Memory Hooks

- **READS**: storage_agent (narratives, user_profiles, memory_blocks), episodic_memory_agent (summaries), semantic_memory_agent (vector search)
- **WRITES**: storage_agent (all 4 layers), episodic_memory_agent (new execution records), session_cache (session state), memory_compaction_agent (trigger compaction)

## Python Implementation

[`state_manager.py`](../../state_manager.py) — production runtime.

```python
from state_manager import StateManager
from agent_runner import AgentRunner

sm = StateManager()  # SQLite + in-memory session cache, no external deps

# Pre-execution
context = sm.retrieve_context(
    user_id="user_abc",
    query="Analyze the AI regulation narrative",
    session_id="sess_xyz"
)
# Inject context → adaptive_swarm_controller → capability_router_agent

# Post-execution
sm.update_state(
    user_id="user_abc",
    session_id="sess_xyz",
    plan_id=result.trace.plan_id,
    agents_used=[s.agent_id for s in result.trace.steps],
    duration_ms=result.trace.total_duration_ms,
    detected_narratives=["AI regulation"],
    engagement_signal=0.73,
    user_action_type="read"
)

# Debug snapshot
print(sm.get_snapshot())
```
