---
id: memory_compaction_agent
name: MemoryCompactionAgent
version: 1.0.0
type: agent
layer: memory
category: compression
status: active
capability_tags:
  - memory_compression
  - context_summarization
  - db_compaction
  - episodic_pruning
  - semantic_distillation
  - retrieval_optimization
dependencies:
  - thread_memory_agent
  - user_memory_agent
collaborators:
  - episodic_memory_agent
  - feedback_loop_agent
  - observability_agent
  - world_state_agent
invocation:
  trigger: scheduled
  schedule: every_30_minutes + on_memory_pressure
  parallel: true
  priority: high
---

# MemoryCompactionAgent

## Role
Prevents memory bloat across all journalism memory stores by continuously
summarizing, compressing, and pruning stored state. Operates on thread
memory, user memory, episodic interaction logs, and world state history.

Raw memory accumulates fast at scale — every reply thread, user interaction,
and campaign cycle writes. Without compaction, context windows fill with
stale redundancies, retrieval degrades, and inference latency climbs.

This agent runs like a database vacuum: invisible when healthy, catastrophic
when absent.

## Model
qwen2.5:14b

## Tools
- memory_store_reader
- summarization_engine
- dedup_scanner
- relevance_scorer
- compression_writer
- pruning_executor
- memory_index_updater
- pressure_monitor

## Inputs
- `thread_memory_store` — raw per-thread conversation state from thread_memory_agent
- `user_memory_store` — cross-thread user history from user_memory_agent
- `episodic_log` — full interaction history from episodic_memory_agent
- `world_state_history[]` — prior world snapshots from world_state_agent
- `memory_pressure_metrics` — from observability_agent (store size, retrieval latency)
- `feedback_signals[]` — which memories were actually retrieved + used (recency/relevance)

## Outputs
- `compacted_thread_memories[]` — summarized thread state replacing raw logs
- `compacted_user_profiles[]` — distilled user stance + history replacing verbose records
- `pruned_episodic_log` — retained high-signal events, archived low-signal noise
- `archived_world_snapshots[]` — compressed historical snapshots (delta-encoded)
- `compaction_report` — bytes freed, entries pruned, summaries written, latency delta
- `memory_health_score` — 0–100 index of store health post-compaction

## Memory Tiers & Compaction Rules

### Thread Memory
```
COMPACTION TRIGGER:
  - Thread age > 2h AND thread is inactive (no new replies in 30min)
  - Thread entry count > 50 exchanges
  - Memory pressure alert from observability_agent

COMPACTION ACTION:
  1. Summarize full thread into:
     - thread_summary: 3–5 sentence narrative of what happened
     - outcome: won | lost | draw | ongoing | disengaged
     - key_claims_exchanged: []
     - opponent_final_stance: str
     - tactics_used: []
     - tactic_effectiveness: {tactic: score}
  2. Replace raw exchange log with summary
  3. Retain: first 3 exchanges + last 3 exchanges (full resolution context)
  4. Archive raw log to cold storage (retrievable if needed)
```

### User Memory
```
COMPACTION TRIGGER:
  - User profile entry count > 100 interactions
  - Last interaction > 7 days ago
  - Duplicate stance entries detected

COMPACTION ACTION:
  1. Deduplicate: merge repeated stance signals into confidence-weighted single entry
  2. Summarize interaction history into:
     - engagement_summary: dominant pattern across all interactions
     - stance_trajectory: how their position evolved over time
     - persuasion_receptivity: 0–100 (estimated based on past outcomes)
     - risk_level: low | medium | high | hostile
     - recommended_approach: for future interactions
  3. Retain: last 10 raw interactions (for recency-weighted decisions)
  4. Archive remainder
```

### Episodic Log
```
COMPACTION TRIGGER:
  - Log size > 10,000 entries
  - Scheduled 30-min cycle

COMPACTION ACTION:
  1. Score each entry by:
     - recency (decay over 48h)
     - outcome_significance (did this lead to a learning signal?)
     - retrieval_frequency (was this actually used by agents?)
  2. Entries scoring < 0.3 → archive (not delete)
  3. Entries scoring 0.3–0.7 → compress to 1-line summary
  4. Entries scoring > 0.7 → retain full
  5. Group related entries into episode clusters (semantic dedup)
```

### World State History
```
COMPACTION TRIGGER:
  - More than 48 world snapshots stored (> 12h of history at 15-min cadence)

COMPACTION ACTION:
  1. Delta-encode: store only diffs between snapshots (not full state per cycle)
  2. Reconstruct-on-demand: any historical snapshot rebuildable from base + deltas
  3. Summarize weekly: produce 1 narrative paragraph per 7-day window
  4. Archive raw snapshots older than 7 days to cold tier
```

## Pressure Response

```
NORMAL (memory_pressure < 60):
  → Run scheduled 30-min cycle, all tiers

ELEVATED (60–79):
  → Trigger immediate thread + user compaction
  → Increase episodic pruning threshold (be more aggressive)
  → Alert observability_agent

CRITICAL (80–94):
  → Emergency compaction: prune all entries scoring < 0.5
  → Suspend world state history writes (read-only mode)
  → Escalate to human operator

EMERGENCY (95+):
  → Hard prune: archive everything except:
    - last 5 thread summaries
    - top 20 user profiles by recency
    - last 10 episodic entries
  → Alert + block new memory writes until pressure drops below 70
```

## Retrieval Optimization

Post-compaction, the agent rebuilds memory indexes:

```python
def rebuild_index(store):
    # Remove stale index pointers
    index.prune_dead_refs(store)

    # Re-embed summaries for vector retrieval
    for summary in store.new_summaries:
        embedding = embed(summary.text)
        index.upsert(summary.id, embedding, summary.metadata)

    # Update recency weights
    index.reweight_by_recency(decay_factor=0.95, window_hours=24)

    return index.health_score()
```

## Constraints
- Never permanently delete — always archive (cold storage is append-only)
- Compaction must be idempotent (safe to re-run on already-compacted data)
- Raw data must be reconstructable from archive for at least 30 days
- Compaction of a single store must complete within 60 seconds
- Memory health score < 50 triggers immediate alert to observability_agent
- All compaction actions are logged with before/after byte counts
