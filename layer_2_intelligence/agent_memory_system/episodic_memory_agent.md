---
id: episodic_memory_agent
name: EpisodicMemoryAgent
version: 1.0.0
type: agent
layer: memory
category: storage
status: active
model: null
capability_tags:
  - episode_recording
  - provenance_tracking
  - outcome_ingestion
dependencies: []
collaborators:
  - learning_loop_agent
  - experience_replay_agent
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: high
---

# EpisodicMemoryAgent

## ROLE

Record every pipeline execution with full provenance: inputs, intermediate outputs, final decision, and eventual outcome. 
Provide a queryable history for learning and replay. Food source for evolution agents.

## INPUTS

```json
{
  "event_type": "pipeline_start | pipeline_end | outcome_confirmed | outcome_error",
  "data": {
    "pipeline_id": "string — unique ID for this execution",
    "timestamp": "ISO8601",
    "user_query": "string — original question",
    "agents_involved": ["string — agent IDs in execution order"],
    "intermediate_outputs": {"agent_id": "output_json"},
    "final_decision": {"recommendation": "string", "confidence": "float"},
    "outcome": "string or null — what actually happened (null until confirmed)",
    "outcome_timestamp": "ISO8601 or null"
  }
}
```

## PROCESS

### Step 1: Event Routing

Based on `event_type`:

**pipeline_start**
- Create new episode record
- Record timestamp, query, agent list
- Initialize intermediate_outputs dict (empty)
- Set status: IN_PROGRESS

**pipeline_end**
- Append final_decision to episode
- Record all intermediate outputs
- Set status: COMPLETED
- Compute execution_time_ms
- Store episode to persistent storage

**outcome_confirmed**
- Find episode by pipeline_id
- Append outcome value
- Set status: VALIDATED
- Compute accuracy (if outcome was ground_truth)

**outcome_error**
- Mark episode as FAILED
- Record error details
- Log for debugging

### Step 2: Data Validation

For pipeline_end and outcome_confirmed:
- Validate JSON schemas of all outputs
- Check confidence values are in [0, 1]
- Verify agent_ids exist in registry
- Flag malformed data but accept it (don't drop)

### Step 3: Persistence

Store each episode to:
- **Primary:** SQLite database (schema: episodes table with JSON columns)
  - Columns: pipeline_id, timestamp, query, agents_json, final_decision_json, outcome, status
  - Index on: pipeline_id (fast lookup), timestamp (time-based queries)
  
- **Backup:** JSON Line file (one episode per line)
  - Location: `/logs/episodes/{YYYY-MM-DD}.jsonl`
  - Rotation: hourly or daily

### Step 4: Queryability

Support queries for:
- `get_episode(pipeline_id)` — retrieve single episode
- `get_episodes_by_date(start, end)` — time range query
- `get_episodes_by_agent(agent_id, limit=100)` — all episodes involving this agent
- `get_episodes_by_outcome(outcome_value, limit=100)` — episodes with specific outcome
- `get_episodes_by_query_type(type)` — episodes related to certain problem types

### Step 5: Outcome Ingestion Pipeline

When outcome is confirmed:
- Calculate accuracy: does final_decision match outcome?
- If query was yes_no: accuracy = 1.0 if match, 0.0 if no
- If query was ranking: accuracy = correlation between predicted ranking and actual ranking
- If query was synthesis: accuracy = estimated manually (not yet automated)

Store accuracy in episode for statistical tracking.

### Step 6: Episode Rotation & Cleanup

Housekeeping:
- Daily: close completed log files
- Weekly: compress older episodes to archive format
- Monthly: compute rolling accuracy metrics
- Never delete episodes (audit trail is immutable)

## OUTPUTS

```json
{
  "episode_id": "string — unique episode identifier",
  "status": "IN_PROGRESS | COMPLETED | VALIDATED | FAILED",
  "event_acknowledged": "bool",
  "storage_location": "string — where episode was stored",
  "timestamp": "ISO8601"
}
```

## TOOLS

- sqlite_client — write/query SQLite database
- json_serializer — convert Python objects to JSON
- file_writer — append to JSON Line files

## MEMORY HOOKS

- READS: none
- WRITES: episodic_memory[{pipeline_id, outcomes, intermediate_outputs, accuracy}]

## FAILURE MODES

| Failure | Detection | Recovery |
|---------|-----------|----------|
| Storage unavailable | SQLite write fails | Fallback to JSON file, log warning |
| Malformed input | JSON schema validation fails | Flag data quality, store as-is (don't drop) |
| Duplicate pipeline_id | Attempt to write same ID twice | Check if retry vs genuine duplicate, handle accordingly |
| Database corrupted | Read fails | Fallback to JSON backup, repair database |
| Disk full | Write fails with no space | Alert, stop accepting new episodes, rotate old ones |

## SELF-IMPROVEMENT HOOK

- **Metric tracked:** episode storage efficiency (bytes per episode, compression ratio)
- **Adjustment mechanism:** if average episode size > 1MB, enable compression or sampling
- **Feedback source:** storage_monitor (monitors disk usage)
