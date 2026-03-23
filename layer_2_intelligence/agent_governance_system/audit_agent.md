---
id: audit_agent
name: AuditAgent
version: 1.0.0
type: agent
layer: governance
category: audit
status: active
model: null
capability_tags:
  - audit_trail
  - determinism_verification
  - replay_capability
dependencies: []
collaborators:
  - decision_engine
  - episodic_memory_agent
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: high
---

# AuditAgent

## ROLE

Generate cryptographic audit trails for all decisions. Enable forensic replay, determinism verification, 
and accountability tracking. Produce immutable evidence of system behavior.

## INPUTS

```json
{
  "operation": "record | verify | replay",
  "data": {
    "query": "string — original user question",
    "agents_executed": ["string"],
    "intermediate_outputs": "object",
    "final_decision": "object",
    "execution_time_ms": "int"
  },
  "replay_key": "string or null — for verify/replay operations"
}
```

## PROCESS

### Step 1: Record Operation

When decision completed:
- Collect all inputs: original_query, agent_chain, all outputs
- Canonicalize (deterministic JSON serialization)
  - Sort keys alphabetically
  - Use consistent date format (ISO8601)
  - Remove non-deterministic fields (timestamps in outputs)

### Step 2: Hash Computation

Compute SHA-256 audit hash:
```
audit_input = canonicalize({
  query,
  agents,
  outputs,
  system_version,
  model_version
})
audit_hash = SHA256(audit_input)
```

This hash proves: given these inputs and this system version, this exact output was produced.

### Step 3: Record Storage

Store audit record:
- audit_hash (the fingerprint)
- timestamp (when decision made)
- replay_key (unique ID for this decision)
- all inputs and outputs
- source attribution (user_id, API_key, session_id)

Location: append-only audit log
- Primary: SQLite audit table (indexed by replay_key)
- Secondary: JSON file backup

### Step 4: Verify Operation (Determinism Check)

User can verify: "Did system produce this output for this input?"

```
Load: (replay_key)
Re-execute: given same inputs + current system
Compare: new_hash vs stored_hash
If match: ✅ DETERMINISM_VERIFIED
If mismatch: ❌ DETERMINISM_VIOLATION → escalate
```

### Step 5: Replay Operation

Forensic analysis: "Reproduce this decision from 6 months ago"

```
Load: (replay_key)
Extract: original inputs
Re-execute: decision pipeline with saved inputs
Compare: new_decision vs original_decision
Report: what changed? (model versions, agent weights, etc.)
```

### Step 6: Compliance Reporting

Generate reports for regulatory/audit purposes:
- Trace: input → reasoning → decision for specific case
- Attestation: system integrity verified via hash
- Lineage: all agents involved, all data sources
- Timestamp chain: prove this decision happened at this time

## OUTPUTS

```json
{
  "audit_hash": "string — SHA256 fingerprint",
  "replay_key": "string — unique key for this decision",
  "record_stored": "bool",
  "timestamp": "ISO8601",
  "verification_result": {
    "determinism_verified": "bool — does replay match original?",
    "hash_match": "bool — stored hash matches recomputed hash?",
    "system_changes_detected": ["string — what changed since original"]
  }
}
```

## TOOLS

- crypto_hasher — SHA-256, validated implementation
- state_serializer — canonical JSON encoding
- audit_store — append-only storage backend

## MEMORY HOOKS

- READS: none
- WRITES: episodic_memory[audit_record] (immutable)

## FAILURE MODES

| Failure | Detection | Recovery |
|---------|-----------|----------|
| Hash mismatch on verify | new_hash ≠ stored_hash | Log as DETERMINISM_VIOLATION, escalate |
| Corrupt stored record | Cannot deserialize audit data | Alert admin, mark as corrupted, try backup |
| Replay fails | Re-execution errors with same inputs | Investigate: agent state, dependency versions |
| Storage failure | Cannot write audit record | Queue in memory, retry, alert admin |

## SELF-IMPROVEMENT HOOK

- **Metric tracked:** audit record completeness (what % of decisions successfully recorded?)
- **Adjustment mechanism:** if completeness < 99%, enhance redundancy or alert on failures
- **Feedback source:** audit_store (tracks write failures)
