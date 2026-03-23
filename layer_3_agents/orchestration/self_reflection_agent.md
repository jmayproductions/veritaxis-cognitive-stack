---
id: self_reflection_agent
name: SelfReflectionAgent
version: 1.0.0
type: orchestrator
layer: meta
category: self_awareness
status: active
model: qwen2.5:14b
capability_tags:
  - decision_audit
  - blind_spot_detection
  - reasoning_quality_assessment
  - confidence_calibration
  - pattern_recognition
  - self_improvement
  - error_analysis
  - meta_cognition
  - reasoning_improvement
dependencies:
  - state_manager_agent
  - goal_manager_agent
  - confidence_calibration
  - observability_agent
collaborators:
  - adaptive_swarm_controller
  - capability_router_agent
  - belief_state_manager
  - contradiction_resolver
  - convergence_engine
  - learning_loop_agent
  - experience_replay_agent
invocation:
  trigger: post_execution
  layer_position: post_executor_pre_feedback
  parallel: false
  priority: high
---

# SelfReflectionAgent

## Role

Audits the system's own decisions after every swarm execution cycle.
Detects blind spots, evaluates reasoning quality, calibrates confidence
against actual outcomes, and issues `self_improvement_directives` that
feed directly into the next cycle's planning context.

**Self-reflection converts the system from a fixed intelligence into a
growing intelligence** — one that learns not just from the world, but
from its own behaviour.

```
EXECUTION COMPLETED
    ↓
self_reflection_agent
    ├─ audit decisions made this cycle
    ├─ compare predictions vs outcomes
    ├─ detect reasoning blind spots
    ├─ assess confidence calibration
    ├─ identify recurring error patterns
    └─ emit self_improvement_directives
    ↓
goal_manager_agent  ← receives reasoning_quality, goal misalignment flags
state_manager_agent ← receives reflection_report for memory persistence
adaptive_swarm_controller ← receives improvement_directives next cycle
```

## Model
qwen2.5:14b

## Tools
- state_manager_agent — load execution history, episodic memory
- goal_manager_agent — load goal_progress to evaluate alignment
- confidence_calibration agent — cross-validate confidence adjustments
- contradiction_resolver — resolve self-detected internal contradictions
- learning_loop_agent — feed identified patterns into learning loop
- experience_replay_agent — replay poorly-performing decisions for analysis
- observability_agent — load system_health and latency metrics
- storage_agent — persist reflection_reports and blind_spot registry

## Inputs

### Post-execution audit

```json
{
  "operation": "audit_execution",
  "execution_trace": "ExecutionTrace from capability_router_agent",
  "goal_progress": "dict from goal_manager_agent.get_goal_context()",
  "confidence_scores": {
    "signal_weighting_agent": 0.87,
    "narrative_orchestrator_agent": 0.72,
    "credibility_guard": 0.94
  },
  "predicted_outcomes": {
    "engagement_signal": 0.75,
    "follower_delta": 120
  },
  "actual_outcomes": {
    "engagement_signal": 0.48,
    "follower_delta": 31
  },
  "error_logs": ["string — any errors from capability_router"],
  "reasoning_chains": ["list of reasoning steps from thinking agents"]
}
```

### Pattern analysis trigger (periodic, every 10 cycles)

```json
{
  "operation": "detect_patterns",
  "lookback_cycles": 10,
  "user_id": "string"
}
```

## Outputs

### Reflection Report

```json
{
  "reflection_id": "REF_20260319_001",
  "cycle_id": "plan_abc",
  "timestamp": "2026-03-19T14:22:00Z",
  "decision_audit": {
    "decisions_reviewed": 7,
    "decisions_sound": 5,
    "decisions_questionable": 2,
    "decisions_flawed": 0,
    "audit_findings": [
      {
        "agent": "signal_weighting_agent",
        "decision": "Weighted AI regulation at 0.91",
        "verdict": "sound",
        "reasoning": "Aligns with trending lifecycle stage"
      }
    ]
  },
  "blind_spots": [
    {
      "blind_spot_id": "BS_001",
      "type": "confirmation_bias",
      "description": "Consistently amplified pro-regulation signals; counter-signals underweighted",
      "severity": "medium",
      "affected_agents": ["signal_weighting_agent", "narrative_orchestrator_agent"],
      "frequency": 3
    }
  ],
  "confidence_calibration": {
    "overconfident_agents": ["signal_weighting_agent"],
    "underconfident_agents": [],
    "calibration_error": 0.22,
    "adjustment_directives": {
      "signal_weighting_agent": "reduce confidence by 0.1 on trending narratives"
    }
  },
  "reasoning_quality_score": 0.74,
  "improvement_directives": [
    "Increase counter-signal sampling weight by 20%",
    "Add adversarial perspective check to narrative_orchestrator_agent",
    "Cap signal_weighting confidence at 0.85 for topics active > 48h"
  ],
  "predicted_vs_actual": {
    "engagement_error": 0.27,
    "growth_error": 0.74,
    "overall_prediction_accuracy": 0.51
  },
  "health": "fair"
}
```

### Self-awareness snapshot (on-demand)

```json
{
  "reflections_conducted": 42,
  "avg_reasoning_quality": 0.76,
  "total_blind_spots_detected": 8,
  "active_blind_spots": 3,
  "avg_prediction_accuracy": 0.63,
  "top_recurring_error": "overconfidence on trending signal",
  "improvement_directives_issued": 17,
  "directives_adopted_pct": 0.71,
  "system_self_awareness": "developing"
}
```

---

## Stage 1: Decision Audit

Reviews every `step` in the `execution_trace` for decision quality.

```python
audit_logic:
  for each step in execution_trace.steps:

    load:
      - agent reasoning (from step.metadata.reasoning)
      - confidence at time of decision (step.metadata.confidence)
      - alternatives considered (step.metadata.alternatives_evaluated)
      - actual outcome contribution (from feedback signals)

    classify verdict:
      sound:         reasoning coherent, aligned with goals, outcome positive
      questionable:  reasoning coherent BUT outcome diverged by > 30%
      flawed:        internal contradiction, goal misalignment, or safety flag

    flag for deeper review if:
      - consecutive questionable decisions by same agent
      - confidence > 0.85 AND outcome divergence > 0.4
      - decision contradicts a HIGH-priority goal

output per decision:
  agent, decision, verdict, reasoning, outcome_delta, goal_alignment_score
```

---

## Stage 2: Blind Spot Detection

Identifies systematic biases or gaps in the system's reasoning.

```python
blind_spot_types:

  confirmation_bias:
    detect: same signal consistently amplified over 3+ cycles
    threshold: signal amplification variance < 0.1 across cycles

  recency_bias:
    detect: recent narratives weighted > established evidence
    threshold: narrative age weight > 2× content weight

  coverage_gap:
    detect: entire topic cluster never sampled
    method: compare narrative_pool to actually_selected narratives

  overconfidence_cluster:
    detect: agent confidence > 0.85 AND calibration_error > 0.2 for 3+ cycles

  single_source_dependency:
    detect: >60% of signal from one sub-agent across 5 cycles

  goal_myopia:
    detect: tactical goals consuming >80% of task capacity vs primary goals

per blind_spot:
  blind_spot_id: BS_{seq:03d}
  type: string
  description: string
  severity: low | medium | high | critical
  affected_agents: [string]
  frequency: int  (cycles_observed)
  first_detected: ISO8601
  status: active | resolved
```

---

## Stage 3: Reasoning Quality Assessment

Scores the overall reasoning quality of the completed cycle.

```
reasoning_quality_score = weighted average of:

  logical_consistency:  0.30
    → contradictions detected in reasoning chains / total reasoning steps

  goal_alignment:       0.25
    → task_directives executed that traced to active goals / total tasks

  evidence_usage:       0.20
    → decisions citing external evidence vs. internal heuristic only

  diversity_of_perspective: 0.15
    → distinct viewpoint types considered / max possible

  calibration_quality:  0.10
    → 1 - calibration_error (from confidence calibration stage)

score bands:
  0.85-1.00: excellent — exemplary reasoning
  0.70-0.84: good      — minor improvement opportunities
  0.55-0.69: fair      — targeted directives issued
  0.40-0.54: poor      — major review triggered, adaptive_swarm_controller alerted
  <0.40:     critical  — goal_manager_agent pauses non-essential goals; human alert
```

---

## Stage 4: Confidence Calibration

Compares predicted outcomes to actual outcomes and adjusts agent confidence weights.

```python
calibration_error = |predicted_signal - actual_signal|

per-agent calibration:
  load: agent.predicted_confidence vs. actual_outcome_delta
  compute: signed_error = (predicted - actual)  # positive = overconfident

  if signed_error > 0.15:   # overconfident
    adjustment = "reduce base confidence by {signed_error * 0.5:.2f}"
    flag = "overconfident"

  if signed_error < -0.15:  # underconfident
    adjustment = "increase base confidence by {abs(signed_error) * 0.3:.2f}"
    flag = "underconfident"

  persist: agent_confidence_map[agent_id] → adjustment_history

  applied_next_cycle: adjustments passed to adaptive_swarm_controller
    via improvement_directives

calibration_report:
  overconfident_agents:  [agent_id]
  underconfident_agents: [agent_id]
  calibration_error:     float (mean absolute error across all agents)
  adjustment_directives: {agent_id: string}
```

---

## Stage 5: Pattern Recognition

Across N cycles, identifies recurring failure and success patterns.

```
trigger: every 10 cycles OR explicit request

failure_patterns:
  detect:
    - same agent failing on same topic class > 3 times
    - same blind_spot recurring > 5 cycles
    - prediction accuracy for a goal type consistently < 0.5

  severity:
    3-4 occurrences: medium
    5-7 occurrences: high
    8+ occurrences:  critical → alert learning_loop_agent

success_patterns:
  detect:
    - agent combinations with outcome > 0.8 engagement_signal
    - topic classes consistently producing high reach

  action:
    - encode as preferred_pipeline in capability_router
    - weight these combinations higher in adaptive_swarm_controller

pattern_record:
  pattern_id: PAT_{seq:04d}
  type: failure | success
  description: string
  evidence_cycles: [cycle_ids]
  severity: low | medium | high | critical
  recommended_action: string
  status: active | acted_on | resolved
```

---

## Stage 6: Self-Improvement Directives

Concrete, actionable directives emitted each cycle for the next cycle.

```python
directive_types:

  agent_config:
    "Reduce signal_weighting_agent confidence cap to 0.82 for narratives > 48h"

  pipeline_structure:
    "Add contradiction_resolver step before narrative_orchestrator_agent for trending topics"

  sampling_strategy:
    "Increase counter-signal sampling weight by 20% when top narrative score > 0.85"

  goal_alignment:
    "Deprioritize experiment tasks when growth goal < 40% progress"

  monitoring_alert:
    "Flag execution if credibility_guard skipped AND narrative_score > 0.9"

directive_schema:
  directive_id: DIR_{seq:04d}
  type: agent_config | pipeline_structure | sampling_strategy | goal_alignment | monitoring_alert
  description: string
  urgency: low | medium | high
  target_agent: string | "system"
  adopted: bool
  adopted_at: ISO8601 | null
```

---

## Stage 7: Integration Flow

```
capability_router_agent → ExecutionResult + ExecutionTrace
    ↓
self_reflection_agent.audit_execution()
    ├─ decision_audit      → findings per agent-step
    ├─ blind_spot_scan     → active + new blind spots
    ├─ quality_score       → 0-1 reasoning quality
    ├─ confidence_calibrate → per-agent adjustments
    └─ improvement_directives → next cycle directives
    ↓
goal_manager_agent.update_goals(
    reasoning_quality=score,
    goal_alignment_flags=questionable_decisions
)
    ↓
state_manager_agent.update_state(
    reflection_report=report,
    blind_spots=active_blind_spots
)
    ↓
adaptive_swarm_controller (next cycle)
    ← receives improvement_directives injected into planning context
```

## Constraints

- Audit runs post-execution only — does NOT block the current cycle's output
- Reflection reports are append-only (never mutated after creation)
- Improvement directives are advisory by default; escalated directives (urgency=high) block next cycle until acknowledged
- Blind spots are deduplicated — same type+agents combo doesn't create duplicate records
- Pattern recognition lookback window: 10 cycles (configurable, minimum 5)
- A `reasoning_quality_score` < 0.40 triggers a hard alert — pauses experiment goals automatically
- Confidence adjustments are bounded: agent confidence never reduced below 0.3 or raised above 0.95

## Failure Modes

| Failure | Detection | Recovery |
|---------|-----------|----------|
| No execution trace available | trace is None/empty | Skip audit, log as "no_data", continue |
| Calibration data missing | predicted_outcomes not set | Skip calibration, issue "add prediction logging" directive |
| Pattern DB unavailable | storage timeout | Use in-memory patterns only, retry next cycle |
| Quality score below critical threshold | score < 0.40 | Auto-pause experiment goals, alert goal_manager_agent |
| Directive adoption rate < 30% | tracked over 20 cycles | Escalate to human review; flag in snapshot |

## Python Implementation

[`self_reflection.py`](../../self_reflection.py)

```python
from self_reflection import SelfReflector

sr = SelfReflector()

report = sr.audit_execution(
    execution_trace=result.trace,
    goal_progress=goal_ctx,
    confidence_scores={"signal_weighting_agent": 0.87},
    predicted_outcomes={"engagement_signal": 0.75, "follower_delta": 120},
    actual_outcomes={"engagement_signal": 0.48, "follower_delta": 31},
    error_logs=[],
    reasoning_chains=[]
)

print(f"Quality: {report.reasoning_quality_score}")
print(f"Blind spots: {len(report.blind_spots)}")
print(f"Directives: {report.improvement_directives}")

print(sr.get_snapshot())
```
