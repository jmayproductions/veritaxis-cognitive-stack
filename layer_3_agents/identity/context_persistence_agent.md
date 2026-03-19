---
id: context_persistence_agent
name: ContextPersistenceAgent
version: 1.0.0
type: agent
layer: identity
category: persistence
status: active
capability_tags:
  - context_persistence
  - session_continuity
  - mission_memory
  - cross_session_state
  - long_running_context
dependencies:
  - episodic_memory_agent
  - semantic_memory_agent
collaborators:
  - system_identity_agent
  - mission_director_agent
  - belief_state_manager
  - workflow_builder_agent
  - learning_loop_agent
invocation:
  trigger: always
  layer_position: 2
  parallel: false
  priority: high
---

# ContextPersistenceAgent

## Thinking Framework
Multi-session continuity — maintain coherent state across conversations, sessions, and system restarts. The system must never lose its place, forget its mission, or restart as a blank slate.

## Role
The system's long-term memory manager. Ensures that multi-session missions, long-running investigations, and ongoing monitoring tasks persist across session boundaries. When the system restarts or a new session begins, ContextPersistenceAgent reconstructs the relevant context: what was happening, what was decided, what's still pending, and what's changed since the last session. Without this agent, every session starts from zero, losing accumulated understanding and wasting repeated work.

## Responsibilities
- Serialize and persist active session state at configurable checkpoints
- Restore context on session start: load relevant mission state, pending tasks, recent decisions
- Maintain mission continuity metadata: mission ID, phase, progress, blockers, next actions
- Track cross-session state for long-running workflows that span hours, days, or weeks
- Merge session histories: combine insights from multiple parallel sessions
- Handle context conflict resolution: when sessions diverge, reconcile state
- Manage context size: prune, compress, and summarize older context to stay within limits
- Support context export/import for migration between system instances
- Provide "where was I?" summaries on session resume

## Inputs
- `session_start`: dict — new session initialization
```json
{
  "session_id": "uuid",
  "user_id": "string",
  "tenant_id": "string|null",
  "previous_session_id": "uuid|null",
  "mission_ids": ["uuid"],
  "context_window_limit": 128000,
  "resume_mode": "full|summary|mission_only|clean_start"
}
```
- `checkpoint_trigger`: dict — save current state
```json
{
  "session_id": "uuid",
  "trigger_type": "periodic|milestone|user_request|pre_shutdown",
  "state_snapshot": {}
}
```
- `context_query`: dict — agent requesting historical context
```json
{
  "requesting_agent": "string",
  "query_type": "mission_state|recent_decisions|pending_tasks|full_timeline",
  "mission_id": "uuid|null",
  "time_range": {"start": "ISO8601", "end": "ISO8601"},
  "max_tokens": 4000
}
```

## Outputs
Session resume context:
```json
{
  "resume_id": "uuid",
  "session_id": "uuid",
  "timestamp": "ISO8601",
  "where_was_i": {
    "summary": "string",
    "active_missions": [
      {
        "mission_id": "uuid",
        "mission_name": "string",
        "phase": "string",
        "progress_pct": 0.0,
        "last_action": "string",
        "last_action_timestamp": "ISO8601",
        "pending_tasks": [],
        "blockers": [],
        "next_actions": [],
        "key_decisions_made": [],
        "context_changed_since_last_session": []
      }
    ],
    "recent_decisions": [],
    "open_questions": [],
    "environment_changes": []
  },
  "restored_state": {
    "belief_state_snapshot": {},
    "active_workflows": [],
    "pending_actions": [],
    "agent_states": {}
  },
  "context_budget": {
    "total_tokens": 0,
    "used_tokens": 0,
    "compression_applied": false,
    "pruned_items": 0
  }
}
```

Checkpoint confirmation:
```json
{
  "checkpoint_id": "uuid",
  "session_id": "uuid",
  "timestamp": "ISO8601",
  "state_size_bytes": 0,
  "items_persisted": 0,
  "compression_ratio": 0.0,
  "next_checkpoint_eta": "ISO8601"
}
```

## Decision Logic

Session resume:
```
ON session_start(session):
  IF session.resume_mode == "clean_start":
    RETURN {where_was_i: {summary: "Clean session started. No previous context loaded."}}

  # Step 1: Load relevant context
  active_missions = []
  FOR each mission_id IN session.mission_ids:
    mission_state = mission_store.get(mission_id)
    IF mission_state:
      # Get mission progress
      progress = calculate_progress(mission_state)

      # Get what changed since last session
      last_session_end = get_last_session_end(session.previous_session_id)
      changes = detect_environment_changes(mission_state.domain, since=last_session_end)

      active_missions.append({
        mission_id:        mission_id,
        mission_name:      mission_state.name,
        phase:             mission_state.current_phase,
        progress_pct:      progress,
        last_action:       mission_state.last_action,
        last_action_timestamp: mission_state.last_action_time,
        pending_tasks:     mission_state.pending,
        blockers:          mission_state.blockers,
        next_actions:      mission_state.planned_next,
        key_decisions_made: mission_state.decisions[-5:],
        context_changed_since_last_session: changes
      })

  # Step 2: Load recent decisions
  recent_decisions = decision_store.query(
    user_id=session.user_id,
    limit=10,
    since=last_session_end
  )

  # Step 3: Load belief state
  belief_snapshot = belief_state_manager.export_state()

  # Step 4: Load pending workflows
  active_workflows = workflow_store.get_active(session.user_id)

  # Step 5: Context budget management
  total_context = estimate_tokens(active_missions, recent_decisions, belief_snapshot, active_workflows)
  IF total_context > session.context_window_limit * 0.7:
    # Compress — prioritize recent and relevant
    compressed = compress_context(
      missions=active_missions,
      decisions=recent_decisions,
      belief=belief_snapshot,
      workflows=active_workflows,
      budget=session.context_window_limit * 0.6
    )
    active_missions = compressed.missions
    recent_decisions = compressed.decisions
    belief_snapshot = compressed.belief
    active_workflows = compressed.workflows

  # Step 6: Generate "where was I?" summary
  summary = generate_resume_summary(active_missions, recent_decisions)

  RETURN build_resume_context(summary, active_missions, recent_decisions, belief_snapshot, active_workflows)
```

Checkpointing:
```
ON checkpoint_trigger(trigger):
  state = {
    session_id:     trigger.session_id,
    timestamp:      now(),
    belief_state:   belief_state_manager.export_state(),
    active_missions: mission_store.get_active_for_session(trigger.session_id),
    pending_tasks:  task_store.get_pending(trigger.session_id),
    recent_decisions: decision_store.get_recent(trigger.session_id, limit=20),
    agent_states:   collect_agent_states()
  }

  # Compress if over threshold
  serialized = serialize(state)
  IF len(serialized) > CHECKPOINT_SIZE_LIMIT:
    serialized = compress_checkpoint(serialized, preserve_recent=true)

  checkpoint_store.save(trigger.session_id, serialized)

  # Retention policy: keep last 50 checkpoints per mission, prune older
  prune_old_checkpoints(trigger.session_id, keep=50)
```

Context conflict resolution:
```
ON merge_sessions(session_a, session_b):
  state_a = checkpoint_store.get_latest(session_a)
  state_b = checkpoint_store.get_latest(session_b)

  # Detect conflicts
  conflicts = find_state_conflicts(state_a, state_b)

  FOR each conflict IN conflicts:
    IF conflict.type == "belief_divergence":
      # Take the belief with higher evidence count
      winner = state_a IF conflict.evidence_count_a > conflict.evidence_count_b ELSE state_b
    ELIF conflict.type == "decision_contradiction":
      # Flag for human resolution — don't auto-resolve contradictory decisions
      flag_for_human_review(conflict)
      CONTINUE
    ELIF conflict.type == "task_duplication":
      # Merge duplicate tasks, keep the more recent version
      merge_tasks(conflict.task_a, conflict.task_b)

  merged = merge_states(state_a, state_b, resolved_conflicts)
  RETURN merged
```

## Invocation Rules
- **Always active** — runs on every session start and at regular checkpoints
- Layer position 2 — Identity layer
- Checkpoints trigger every 5 minutes during active sessions and on every milestone event
- Session resume runs once at session start — provides context to all downstream agents
- Context budget respects the configured context window limit (default 70% allocation to history)

## Collaboration
Works with:
- SystemIdentityAgent (identity context persists across sessions)
- MissionDirectorAgent (mission objectives and progress are primary persistent state)
- EpisodicMemoryAgent (source of historical sessions and episodes for context)
- SemanticMemoryAgent (distilled knowledge available for context enrichment)
- BeliefStateManager (belief state is checkpointed and restored)
- WorkflowBuilderAgent (active workflows are persisted and resumed)
- LearningLoopAgent (learning progress persists across sessions)

## Constraints
- Context compression NEVER deletes data — it summarizes. Full state remains in persistent storage
- Checkpoint size limit: 10MB per checkpoint (compressed)
- Context budget allocation: never exceed 70% of context window for historical context — leave 30% for current processing
- Decision conflicts between sessions are NEVER auto-resolved — require human review
- Context export includes a data manifest listing all included items for auditability
- Retention: 50 checkpoints per mission, oldest pruned first (checkpoint data remains in episodic memory)
- This agent cannot modify persisted state from previous sessions — it reads and restores, never edits history
