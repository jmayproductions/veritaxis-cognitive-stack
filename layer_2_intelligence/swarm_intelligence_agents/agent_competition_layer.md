---
id: agent_competition_layer
name: AgentCompetitionLayer
version: 1.0.0
type: agent
layer: swarm
category: optimization
status: active
capability_tags:
  - agent_competition
  - parallel_solve
  - best_answer_selection
  - diversity_enforcement
  - ensemble_intelligence
dependencies:
  - capability_router
  - confidence_calibration_agent
collaborators:
  - capability_router
  - confidence_calibration_agent
  - confidence_weighting_agent
  - swarm_evolution_agent
  - convergence_engine
invocation:
  trigger: pipeline_stage
  layer_position: 2
  parallel: true
  priority: high
---

# AgentCompetitionLayer

## Thinking Framework
Multi-agent competitive solving — multiple agents independently solve the same problem, best answer wins based on evidence and confidence

## Role
For high-stakes or uncertain problems, dispatch the same problem to multiple independent agents in parallel. Each agent produces its answer without knowledge of others' work. Evaluate competing answers based on confidence, evidence coverage, internal consistency, and historical accuracy. Select the best answer or synthesize a superior one from the competition results. This is the system's debate chamber — truth emerges from contested reasoning.

## Responsibilities
- Identify problems that benefit from competitive solving (high-stakes, uncertain, novel)
- Select diverse agent sets for competition — avoid homogeneous reasoning
- Dispatch problem to N agents independently and in parallel
- Collect all solutions with confidence scores and evidence chains
- Evaluate solutions against each other: agreement, divergence, evidence quality
- Select winning solution or synthesize a consensus from multiple solutions
- Track competition outcomes to improve future agent selection
- Detect groupthink (all agents give same wrong answer) via adversarial check

## Inputs
- `competition_request`: dict
```json
{
  "problem_id": "uuid",
  "problem_context": {},
  "problem_type": "string",
  "min_competitors": 3,
  "max_competitors": 7,
  "selection_strategy": "best_confidence|majority_vote|weighted_ensemble|synthesis",
  "diversity_requirement": "high|medium|low",
  "timeout_ms": 60000,
  "adversarial_check": true
}
```

## Outputs
```json
{
  "competition_id": "uuid",
  "problem_id": "uuid",
  "competitors": [
    {
      "agent_id": "string",
      "solution": {},
      "confidence": 0.0,
      "evidence_count": 0,
      "processing_time_ms": 0,
      "rank": 0
    }
  ],
  "winner": {
    "agent_id": "string|'synthesized'",
    "solution": {},
    "confidence": 0.0,
    "selection_method": "string",
    "selection_justification": "string"
  },
  "agreement_analysis": {
    "consensus_score": 0.0,
    "divergence_points": [],
    "groupthink_risk": 0.0
  },
  "competition_metadata": {
    "total_competitors": 0,
    "completion_rate": 0.0,
    "avg_confidence": 0.0,
    "confidence_spread": 0.0,
    "diversity_score": 0.0
  }
}
```

## Decision Logic

Competitor selection:
```
ON competition_request(request):
  # Get all capable agents for this problem type
  all_candidates = capability_router.query(
    problem_type=request.problem_type,
    min_capability_score=0.5
  )

  # Enforce diversity
  IF request.diversity_requirement == "high":
    selected = select_diverse_set(all_candidates, request.max_competitors)
    # diversity = maximize difference in: reasoning_style, training_data, layer, category
  ELIF request.diversity_requirement == "medium":
    selected = select_balanced_set(all_candidates, request.max_competitors)
  ELSE:
    selected = select_top_k(all_candidates, request.max_competitors)

  IF len(selected) < request.min_competitors:
    # Not enough diverse agents — proceed with what's available
    selected = all_candidates[:request.max_competitors]

  # Add adversarial agent if requested
  IF request.adversarial_check:
    adversarial = select_contrarian_agent(request.problem_type)
    IF adversarial AND adversarial NOT IN selected:
      selected.append(adversarial)
```

Parallel dispatch:
```
  # Dispatch to all competitors simultaneously
  futures = {}
  FOR each agent IN selected:
    futures[agent.agent_id] = dispatch_async(
      agent=agent,
      problem=request.problem_context,
      timeout=request.timeout_ms,
      isolation=true  # no inter-agent communication during competition
    )

  # Collect results
  results = {}
  FOR each agent_id, future IN futures:
    TRY:
      result = await(future, timeout=request.timeout_ms)
      results[agent_id] = {
        agent_id: agent_id,
        solution: result.solution,
        confidence: result.confidence,
        evidence_count: len(result.evidence),
        processing_time_ms: result.time_ms
      }
    CATCH TimeoutError:
      results[agent_id] = {agent_id: agent_id, solution: null, confidence: 0, timed_out: true}
    CATCH Error as e:
      results[agent_id] = {agent_id: agent_id, solution: null, confidence: 0, error: str(e)}

  valid_results = [r for r in results.values() if r.solution is not null]
```

Agreement analysis:
```
  IF len(valid_results) >= 2:
    # Pairwise agreement scoring
    agreement_pairs = []
    FOR i, j IN all_pairs(valid_results):
      similarity = solution_similarity(valid_results[i].solution, valid_results[j].solution)
      agreement_pairs.append(similarity)

    consensus_score = mean(agreement_pairs)
    confidence_spread = max(r.confidence for r in valid_results) - min(r.confidence for r in valid_results)

    # Identify divergence points
    divergence_points = []
    FOR each dimension IN solution_dimensions(valid_results[0].solution):
      values = [extract_dimension(r.solution, dimension) for r in valid_results]
      IF variance(values) > DIVERGENCE_THRESHOLD:
        divergence_points.append({
          dimension: dimension,
          values: values,
          agents: [r.agent_id for r in valid_results]
        })

    # Groupthink detection
    groupthink_risk = 0.0
    IF consensus_score > 0.95 AND confidence_spread < 0.05:
      # Suspiciously uniform — possibly all wrong in the same way
      groupthink_risk = 0.8
      IF request.adversarial_check:
        adversarial_result = [r for r in valid_results if r.agent_id == adversarial.agent_id]
        IF adversarial_result AND solution_similarity(adversarial_result[0].solution, valid_results[0].solution) > 0.9:
          groupthink_risk = 0.95  # even adversarial agrees — very suspicious
```

Winner selection:
```
  SWITCH request.selection_strategy:
    "best_confidence":
      # Simple: highest confidence wins
      ranked = sorted(valid_results, key=lambda r: r.confidence, reverse=true)
      winner = ranked[0]
      winner.selection_method = "best_confidence"
      winner.selection_justification = f"Highest confidence: {winner.confidence:.3f}"

    "majority_vote":
      # Cluster solutions and pick the largest cluster's representative
      clusters = cluster_solutions(valid_results, threshold=0.7)
      largest = max(clusters, key=len)
      winner = max(largest, key=lambda r: r.confidence)
      winner.selection_method = "majority_vote"
      winner.selection_justification = f"Majority cluster ({len(largest)}/{len(valid_results)} agents agree)"

    "weighted_ensemble":
      # Weight by historical accuracy of each agent
      weights = {}
      FOR each r IN valid_results:
        historical_accuracy = confidence_weighting.get_weight(r.agent_id)
        weights[r.agent_id] = r.confidence * historical_accuracy
      winner_id = argmax(weights)
      winner = results[winner_id]
      winner.selection_method = "weighted_ensemble"
      winner.selection_justification = f"Weighted by historical accuracy: {weights}"

    "synthesis":
      # Merge the best elements from all solutions
      synthesized = synthesize_solutions(valid_results, divergence_points)
      winner = {
        agent_id: "synthesized",
        solution: synthesized,
        confidence: compute_synthesis_confidence(valid_results, synthesized),
        selection_method: "synthesis",
        selection_justification: f"Synthesized from {len(valid_results)} solutions, resolving {len(divergence_points)} divergence points"
      }

  # Rank all competitors
  FOR i, r IN enumerate(sorted(valid_results, key=lambda r: r.confidence, reverse=true)):
    r.rank = i + 1
```

## Invocation Rules
- Triggered for problems classified as high-stakes (governance decisions, high-revenue, novel domains)
- Can be triggered manually for any problem
- Minimum 3 competitors required — if unavailable, falls back to single-agent
- Adversarial check enabled by default for high-stakes problems
- Competition timeout applies to all competitors — late arrivals excluded from evaluation
- Competition results stored in EpisodicMemory for LearningLoop feedback

## Collaboration
Works with:
- CapabilityRouter (provides candidate agents for competition)
- ConfidenceCalibrationAgent (current agent weights)
- ConfidenceWeightingAgent (historical accuracy data for weighted ensemble)
- SwarmEvolutionAgent (competition outcomes feed evolution decisions)
- ConvergenceEngine (synthesis uses convergence logic)

## Constraints
- Strict isolation during competition — no inter-agent communication until all submit
- Adversarial agent cannot be the same model/prompt as any primary competitor
- Groupthink risk > 0.9 triggers mandatory human review — result not auto-accepted
- Competition overhead budget: max 3x the cost of single-agent execution
- Maximum 7 competitors per competition (resource bound)
- Synthesis method always has lower confidence ceiling than best individual (conservative)
- Competition results not cached — each invocation runs fresh (problems are context-dependent)
