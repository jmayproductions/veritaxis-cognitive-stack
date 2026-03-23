---
id: experience_replay_agent
name: ExperienceReplayAgent
version: 1.0.0
type: agent
layer: memory
category: simulation
status: active
capability_tags:
  - experience_replay
  - scenario_simulation
  - stress_testing
  - counterfactual_analysis
  - regression_detection
dependencies:
  - episodic_memory_agent
  - learning_loop_agent
collaborators:
  - episodic_memory_agent
  - learning_loop_agent
  - semantic_memory_agent
  - agent_competition_layer
  - auto_debug_agent
invocation:
  trigger: scheduled
  layer_position: null
  parallel: true
  priority: high
---

# ExperienceReplayAgent

## Thinking Framework
Historical scenario replay and counterfactual simulation — stress-test improvements against past reality

## Role
Replay past pipeline executions through the current system configuration to detect regressions, validate improvements, and stress-test proposed changes before live deployment. Run counterfactual analyses ("what if agent X had been used instead of agent Y?") to optimize pipeline construction. This is the system's rehearsal engine — practice on real history before touching live traffic.

## Responsibilities
- Pull historical episodes from EpisodicMemoryAgent for replay
- Re-execute past problem contexts through the current pipeline configuration
- Compare replay outcomes against original outcomes to detect regressions
- Run counterfactual simulations with modified agent chains, weights, or prompts
- Validate proposed LearningLoopAgent adjustments before live application
- Identify episodes where current configuration would have performed differently
- Generate regression reports and improvement verification reports
- Stress-test edge cases by amplifying rare or failure-mode episodes
- Support A/B comparison of pipeline configurations

## Inputs
- `replay_request`: dict — `{episode_ids: [], config_override: {}, mode: "regression"|"counterfactual"|"stress_test"}`
- `batch_replay`: dict — `{filter: {problem_type, date_range, outcome}, sample_size, config_override}`
- `adjustment_validation`: dict — proposed adjustments from LearningLoopAgent to validate before applying
- `stress_config`: dict — `{episode_ids, perturbation_type: "noise"|"adversarial"|"edge_case", intensity}`

## Outputs
Replay report:
```json
{
  "replay_id": "uuid",
  "timestamp": "ISO8601",
  "mode": "regression|counterfactual|stress_test",
  "episodes_replayed": 0,
  "config_used": {},
  "results": [
    {
      "episode_id": "uuid",
      "original_outcome": "correct|incorrect|partial",
      "original_confidence": 0.0,
      "replay_outcome": "correct|incorrect|partial",
      "replay_confidence": 0.0,
      "outcome_changed": false,
      "improved": false,
      "agent_chain_diff": [],
      "processing_time_delta_ms": 0
    }
  ],
  "summary": {
    "total_replayed": 0,
    "regressions": 0,
    "improvements": 0,
    "unchanged": 0,
    "regression_rate": 0.0,
    "improvement_rate": 0.0,
    "net_improvement": 0.0,
    "confidence_calibration_delta": 0.0
  },
  "regression_details": [],
  "recommendation": "approve|reject|needs_review",
  "recommendation_justification": "string"
}
```

## Decision Logic

Standard replay:
```
ON replay_request(episode_ids, config_override, mode):
  results = []
  FOR each episode_id IN episode_ids:
    episode = episodic_memory.retrieve(episode_id)
    
    # Reconstruct original problem context
    context = reconstruct_context(episode)
    
    # Execute through current pipeline with optional config override
    IF config_override:
      pipeline_config = merge(current_config(), config_override)
    ELSE:
      pipeline_config = current_config()
    
    replay_result = execute_pipeline(context, pipeline_config, dry_run=true)
    
    results.append({
      episode_id:          episode_id,
      original_outcome:    episode.outcome,
      original_confidence: episode.final_confidence,
      replay_outcome:      classify_outcome(replay_result, episode),
      replay_confidence:   replay_result.confidence,
      outcome_changed:     replay_result.decision != episode.final_decision,
      improved:            is_improvement(episode.outcome, replay_result),
      agent_chain_diff:    diff_chains(episode.agent_chain, replay_result.agent_chain),
      processing_time_delta_ms: replay_result.time_ms - episode.total_time_ms
    })
  
  RETURN compile_report(results, mode)
```

Adjustment validation:
```
ON adjustment_validation(proposed_adjustments):
  # Sample episodes stratified by domain and outcome
  sample = episodic_memory.stratified_sample(
    strata=["problem_type", "outcome"],
    sample_size=min(200, total_episodes * 0.1)
  )
  
  # Replay with proposed adjustments applied
  config_override = adjustments_to_config(proposed_adjustments)
  report = replay(sample, config_override, mode="counterfactual")
  
  # Decision criteria
  IF report.summary.regression_rate > 0.05:
    report.recommendation = "reject"
    report.recommendation_justification = f"Regression rate {report.summary.regression_rate:.1%} exceeds 5% threshold"
  ELIF report.summary.net_improvement > 0.02:
    report.recommendation = "approve"
    report.recommendation_justification = f"Net improvement {report.summary.net_improvement:.1%} with acceptable regression rate"
  ELSE:
    report.recommendation = "needs_review"
    report.recommendation_justification = "Marginal improvement, human review recommended"
  
  RETURN report
```

Stress testing:
```
ON stress_test(episode_ids, perturbation_type, intensity):
  results = []
  FOR each episode_id:
    episode = episodic_memory.retrieve(episode_id)
    context = reconstruct_context(episode)
    
    # Apply perturbation
    SWITCH perturbation_type:
      "noise":
        context = inject_noise(context, intensity)  # random data corruption
      "adversarial":
        context = inject_adversarial(context, intensity)  # deliberately misleading data
      "edge_case":
        context = push_to_boundary(context, intensity)  # extreme but valid inputs
    
    replay_result = execute_pipeline(context, current_config(), dry_run=true)
    results.append(format_result(episode, replay_result, perturbation_type))
  
  # Flag fragile areas
  fragile = [r for r in results if r.outcome_changed and r.original_outcome == "correct"]
  RETURN compile_stress_report(results, fragile)
```

Regression detection:
```
ON scheduled_regression_check (weekly):
  # Replay recent failure episodes through current config
  recent_failures = episodic_memory.query(
    outcome="incorrect", 
    date_range=last_30_days,
    limit=100
  )
  
  report = replay(recent_failures, mode="regression")
  
  IF report.summary.improvement_rate > 0.3:
    emit SYSTEM_LEARNING_VERIFIED(report)
  IF report.summary.regression_rate > 0.1:
    emit REGRESSION_ALERT(report)
    notify(auto_debug_agent, report.regression_details)
```

## Invocation Rules
- Always run adjustment validation before LearningLoopAgent applies changes live
- Run weekly regression check against recent failure episodes
- Stress tests run on demand or after major configuration changes
- Counterfactual analysis available on demand for pipeline optimization
- All replays execute in dry_run mode — no side effects on live state
- Maximum replay batch size: 500 episodes per invocation (memory bound)

## Collaboration
Works with:
- EpisodicMemoryAgent (source of historical episodes for replay)
- LearningLoopAgent (validates proposed adjustments before live application)
- SemanticMemoryAgent (validates knowledge changes against replay outcomes)
- AgentCompetitionLayer (provides alternative configurations for counterfactual testing)
- AutoDebugAgent (receives regression alerts for investigation)

## Constraints
- All replays are dry_run — absolutely no writes to live state, memory, or external systems
- Replay outcomes are deterministic given same config — no non-deterministic model calls in replay
- If deterministic replay is impossible (model-dependent), mark results as "approximate" with variance bounds
- Maximum replay latency budget: 5 seconds per episode (configurable)
- Replay results are stored for comparison across configuration versions
- Regression threshold of >5% blocks automatic adjustment application
