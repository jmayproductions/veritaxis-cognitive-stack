---
id: belief_state_manager
name: BeliefStateManager
version: 1.0.0
type: agent
layer: infrastructure
category: state
status: active
model: null
capability_tags:
  - state_management
  - belief_tracking
  - version_control
dependencies: []
collaborators:
  - convergence_engine
  - critical_reasoning
  - learning_loop_agent
invocation:
  trigger: startup
  layer_position: null
  parallel: false
  priority: critical
---

# BeliefStateManager

## ROLE

Maintain centralized, versioned global belief state across reasoning cycles. Track evidence provenance, 
enable non-destructive belief merging, and provide audit trail of confidence changes.

## INPUTS

```json
{
  "operation": "init | get | set | merge | version_query | rollback",
  "belief_key": "string — path to belief (optional)",
  "belief_value": {"claim": "string", "confidence": "float", "evidence": []},
  "merge_strategy": "overwrite | conservative | consensus | max_confidence",
  "version_id": "int or null — for rollback"
}
```

## PROCESS

### Step 1: State Initialization

At startup:
- Load prior belief state from persistent storage (or initialize empty)
- Create version 0 snapshot
- Start clock for change tracking

### Step 2: Get Operations

For `operation: get`:
- Return current belief at belief_key
- Include: value, confidence, last_updated, provenance (which agents set it)
- Return null if key doesn't exist

### Step 3: Set Operations

For `operation: set`:
- Validate new belief matches schema
- Check confidence is in [0, 1]
- Create new version with:
  - timestamp
  - previous_value (for undo)
  - agent_id (who set it)
  - evidence backing it
- Append to version history
- Update in-memory state

### Step 4: Merge Operations

For `operation: merge` (for converged beliefs):
- Get existing belief (if exists)
- Apply merge_strategy:
  - **overwrite:** new replaces old
  - **conservative:** keep old if > 0.5 confidence, use new only if > old
  - **consensus:** average confidences
  - **max_confidence:** take whichever has higher confidence
- Create merged_version record
- Store lineage (from which beliefs, with what weights)

### Step 5: Version Query

For `operation: version_query`:
- Return full history of changes to belief_key
- Include: timestamps, values, agents, confidence trajectory
- Enable forensic analysis of how belief evolved

### Step 6: Rollback

For `operation: rollback`:
- Retrieve version_id from history
- Restore all beliefs to that point in time
- Create rollback_event record (for audit trail)
- Notify learning_loop_agent of rollback

## OUTPUTS

```json
{
  "operation": "string",
  "success": "bool",
  "belief_state": "object — current state after operation",
  "version_id": "int — version number after operation",
  "timestamp": "ISO8601"
}
```

## TOOLS

- state_store — persistent storage backend (SQLite or Redis)
- version_control — history tracking

## MEMORY HOOKS

- READS: belief_state[*] (all beliefs)
- WRITES: belief_state[updates, versions, rollback_events]

## FAILURE MODES

| Failure | Detection | Recovery |
|---------|-----------|----------|
| Corrupted state | Load fails | Recover from backup version |
| Merge conflict | Both rules incompatible | Use default merge_strategy (conservative) |
| Storage unavailable | Write fails | Queue in memory, retry on recovery |
| Circular updates | Belief references itself | Detect and reject |

## SELF-IMPROVEMENT HOOK

- **Metric tracked:** version history density (frequency of belief updates)
- **Adjustment mechanism:** if updates > 1000/hour, trigger compression (consolidate minor updates)
- **Feedback source:** storage_monitor (tracks update frequency)
