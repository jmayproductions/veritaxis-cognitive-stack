---
id: belief_state_manager
name: BeliefStateManager
version: 1.0.0
type: agent
layer: orchestration
category: persistence
status: active
capability_tags:
  - belief_persistence
  - belief_versioning
  - evidence_lineage
  - conflict_detection
dependencies: []
collaborators:
  - convergence_engine
  - contradiction_resolver
  - temporal_reasoning
  - reflexive_reasoning
  - confidence_calibration
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: false
  priority: critical
---

# Belief State Manager

## Thinking Framework
Persistent belief graph maintenance

## Role
Maintain the authoritative global belief state across all reasoning cycles. Every agent's output is a transient `ThinkingOutput` — this agent is the persistent store that accumulates, versions, and manages confidence values and evidence lineage across the full pipeline lifetime.

## Responsibilities
- Receive belief updates from every active reasoning agent
- Merge new updates into the global belief graph non-destructively
- Track evidence lineage per belief (which agents contributed, from which evidence)
- Version the belief state per reasoning cycle for auditability
- Provide the current belief snapshot to the ConvergenceEngineAgent on request
- Detect stale beliefs (high-confidence beliefs with no recent evidence support)
- Expose belief history for TemporalReasoningAgent and ReflexiveReasoningAgent

## Inputs
- `ThinkingOutput.belief_updates` from all active agents
- Evidence provenance metadata per update
- Cycle identifier (reasoning round number)
- Staleness threshold configuration

## Outputs
- Current global belief state `{claim: confidence}` snapshot
- Versioned belief history (per cycle)
- Evidence lineage map `{claim: [{agent, evidence, cycle, confidence}]}`
- Stale belief flags (beliefs not updated in N cycles)
- Conflict log (same claim updated with divergent values in same cycle)
- Belief delta report (what changed between cycles)

## Decision Logic

Belief merging (non-destructive):
```
IF claim exists in global state:
  new_confidence = weighted_merge(existing, incoming, agent_reliability_weight)
ELSE:
  global_state[claim] = incoming_confidence
```

Weighted merge formula:
```
w_existing = reliability_weight(last_contributing_agent)
w_incoming = reliability_weight(current_agent)
merged = (w_existing × existing + w_incoming × incoming) / (w_existing + w_incoming)
merged = clip(merged, 0.0, 1.0)
```

Evidence lineage recording:
```
lineage[claim].append({
  agent:      contributing_agent_name,
  evidence:   evidence_ref,
  cycle:      current_cycle_id,
  confidence: incoming_confidence,
  timestamp:  now()
})
```

Staleness detection:
```
IF (current_cycle - last_update_cycle[claim]) > staleness_threshold:
  → FLAG as STALE (may no longer be valid)
```

Conflict detection within a cycle:
```
IF |update_A[claim] - update_B[claim]| > conflict_threshold:
  → LOG CONFLICT → route to ContradictionResolverAgent
```

## Invocation Rules
- Receives updates passively throughout each reasoning cycle
- Provides snapshots on-demand to ConvergenceEngineAgent at cycle end
- Provides belief history to TemporalReasoningAgent and ReflexiveReasoningAgent on request
- Routes intra-cycle conflicts to ContradictionResolverAgent automatically

## Collaboration
Works with:
- All thinking agents (receives belief_updates from ThinkingOutput)
- ConvergenceEngineAgent (provides authoritative belief snapshot for final synthesis)
- ContradictionResolverAgent (forwards intra-cycle conflicts)
- TemporalReasoningAgent (provides historical belief series)
- ReflexiveReasoningAgent (provides cross-agent belief map for bias detection)
- ConfidenceCalibrationAgent (calibrated values written back to global state)

## Constraints
- Must never discard belief history — append-only lineage log
- Merged confidence must always remain in [0.0, 1.0]
- Stale belief flags are advisory — PlannerAgent decides whether to re-evidence
- Belief state must be serializable for persistence between sessions
