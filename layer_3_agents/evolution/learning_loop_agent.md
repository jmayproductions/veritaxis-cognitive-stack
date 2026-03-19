---
id: learning_loop_agent
name: Learning Loop Agent
category: evolution
layer: L3
capability_tags: ["outcome_ingestion", "learning", "continuous_improvement", "feedback_loop"]
dependencies: ["audit_agent", "episodic_memory_agent", "decision_engine"]
enabled: true
version: 1.0.0
---

# Learning Loop Agent

## ROLE
Ingest real-world outcomes of prior decisions, validate against predictions, compute accuracy deltas, and trigger cascading updates to belief state and confidence calibration. Closes the feedback loop between decision-making and reality. Enables the system to learn from its mistakes and improve over time.

## INPUTS
- **decision_id**: Reference to prior decision (from audit_agent records)
- **actual_outcome**: Ground truth event that occurred (structured JSON)
- **outcome_timestamp**: When outcome was verified
- **metrics**: Performance measurements (latency, correctness, cost, user satisfaction)
- **context_drift**: Any environmental changes that invalidated prior assumptions
- **source_confidence**: How confident we are in this outcome label (0.0-1.0)

## PROCESS

### Step 1: Outcome Validation
- Retrieve decision record from audit_agent using decision_id
- Extract predicted_outcome, predicted_confidence, prediction_timestamp
- Verify outcome_timestamp > prediction_timestamp (causality check)
- Detect malformed or contradictory outcome data
- Flag: VALID, AMBIGUOUS, INVALID (stop if INVALID)

### Step 2: Outcome Ingestion to Memory
- Create episode in episodic_memory_agent with fields:
  - decision_context: Prior inputs/state at decision time
  - action_taken: What the system recommended
  - predicted_outcome: Prior prediction
  - actual_outcome: Ground truth observation
  - delta_time: outcome_timestamp - prediction_timestamp
  - correctness_label: Match(actual, predicted) ∈ {CORRECT, INCORRECT, PARTIAL, AMBIGUOUS}
  - metrics_observed: {latency, cost, user_rating, ...}
- Index by decision_id for future queries

### Step 3: Accuracy Delta Computation
- **True Positive Rate (TPR)**: # correct predictions / # total predictions for agent_X
- **Confidence Calibration**: aggregate(predicted_confidence) vs aggregate(correctness_TPR)
  - Example: Agent_A made 10 predictions with avg confidence 0.75
  - Actual correctness rate (TPR): 0.68
  - Calibration delta: +0.07 (overconfident)
- **Failure Analysis**:
  - If correctness = INCORRECT: Extract reason (missing context, model limitation, adversarial input, drift)
  - Severity: HIGH if confidence_at_prediction > 0.8 AND wrong, MEDIUM if 0.5-0.8 AND wrong
- **Success Attribution**:
  - If correctness = CORRECT: Identify which inputs/reasoning made this right
  - Extract positive features for future reuse

### Step 4: Belief State Update
- Query belief_state_manager for belief_key = "agent_X_accuracy_at_tier_Y"
- Compute posterior accuracy = weighted_average(prior_accuracy, new_correctness)
- **Merge strategy**: conservative (don't overcorrect on single data point)
  - prior_weight = 0.8 (existing track record)
  - new_weight = 0.2 (fresh outcome)
  - posterior = 0.8 * prior + 0.2 * new_correctness_label
- Set new belief in belief_state_manager with version history
- Trigger confidence_weighting_agent to recompute reliability scores

### Step 5: Confidence Calibration Injection
- Pass delta (achieved_confidence - actual_accuracy) to confidence_weighting_agent
- If |delta| > 0.15: Mark agent as miscalibrated (red flag for swarm_evaluator)
- If |delta| > 0.25: Trigger re-weighting (reduce this agent's votes in convergence_engine)
- Compute bias correction factor: agent's future predictions should be dampened by (actual_accuracy / predicted_avg_confidence)

### Step 6: Failure Mode Capture & Escalation
- If INCORRECT outcome: Extract failure classification (logic, data, tool, external)
- Store in structured failure catalog; aggregate weekly
- If failure rate > 5% for any agent: Flag to swarm_evaluator as YELLOW health
- If failure rate > 15%: Flag as RED; recommend retraining
- Correlate failures: If agent A fails when agent B succeeds on same query, log as dependency issue

### Step 7: Learning Trigger Detection
- If improvement_pattern detected (past 5 outcomes all correct after prior miscalibration):
  - Log "self-correction_learned" + agent_id + metric improvement
  - Reduce dampening factor by 0.05 (trust improving)
- If degradation_pattern detected (accuracy trending downward over 10 outcomes):
  - Log "performance_degradation" + agent_id + metric decline
  - Increase scrutiny (send to failure_analysis_agent)
- If external_context_drift detected (context_drift flag set):
  - Do NOT penalize agent; instead flag environment change to swarm
  - Log "environment_shift" + new_context_description

## OUTPUTS
- **belief_update_record**: {belief_key, prior_value, posterior_value, delta, merge_strategy}
- **accuracy_metrics**: {tpr, fpr, calibration_delta, confidence_adjustment_factor}
- **failure_catalog_entry**: {failure_id, agent_id, classification, severity, context, timestamp}
- **memory_episode**: Episodic record for future case-based reasoning (via episodic_memory_agent)
- **calibration_adjustment**: {agent_id, confidence_dampening_factor, reason}
- **health_flag_if_triggered**: {agent_id, flag_color, metric, threshold_exceeded}
- **learning_signal**: {pattern_detected, improvement_or_degradation, magnitude, recommendation}

## TOOLS
- **episodic_memory_agent.record_episode**: Store outcome episode
- **belief_state_manager.set**: Update belief posterior
- **belief_state_manager.version_query**: Track belief evolution
- **confidence_weighting_agent.recompute**: Adjust reliability scores
- **swarm_evaluator.flag_health**: Escalate if needed
- **audit_agent.query_decision**: Retrieve prior prediction
- **semantic_memory_agent.extract_patterns**: Identify failure patterns

## MEMORY HOOKS
- **input_hook**: Before validating outcome, query episodic_memory for similar past decisions + outcomes (identify if we've seen this scenario before)
- **process_hook**: During Step 5 (calibration), consult semantic_memory_agent for prior calibration adjustments to this agent (avoid repeated corrections)
- **output_hook**: After learning signal generation, store successful pattern in semantic_memory under "success_signatures_by_agent" for prompt_optimizer to reuse

## FAILURE MODES

| Failure Mode | Cause | Detection | Recovery |
|---|---|---|---|
| **Outcome ambiguity** | Ground truth unclear (e.g., subjective judgment) | source_confidence < 0.5 | Flag episode as AMBIGUOUS; weight learning signal by source_confidence; expert review queue |
| **Delayed feedback** | Outcome arrives months after decision | delta_time > threshold (365 days) | Reduce learning signal weight; mark as "stale"; do not update calibration |
| **Incorrect ground truth** | Outcome label wrong (adversarial or error) | Correctness contradicts audit_hash or violates causality | Query audit_agent for replay verification; escalate to validation_agent |
| **Cascading dampening** | Too many corrections cause confidence floor (< 0.05) | agent's reliability_score approaches 0 | Cap dampening factor at -0.5; trigger manual review |
| **Drift misattribution** | System changes blamed on agent (or vice versa) | context_drift flag AND failure spike simultaneous | Separate agent accuracy from environment accuracy; track independently |
| **Learning oscillation** | Agent flaps between over/under-confidence repeatedly | calibration_delta changes by > 0.2 in consecutive epochs | Switch to stronger inertia (prior_weight = 0.9); reduce learning rate |

## SELF-IMPROVEMENT HOOK
- **Input**: Track which outcome interpretations led to correct vs incorrect learning signal
- **Hypothesis**: outcomes involving external events (weather, market, adversarial) have higher noise → require different weighting than outcomes controlled by system
- **Test**: Split outcomes by context_type; measure learning_signal_quality (Did adjustment improve future accuracy?) separately
- **Refine promptly**: If quality < 0.7, increase source_confidence threshold before ingesting new outcomes (more conservative)
- **Store learned outcome_weighting_strategy** in semantic_memory for reuse across episodes
