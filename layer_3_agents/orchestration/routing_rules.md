---
type: orchestration_spec
id: routing_rules
name: Routing Rules Specification
version: 1.0.0
domain: orchestration
layer: L4-L5
---

# Routing Rules Specification

## PURPOSE
Map incoming queries to appropriate agent pipelines based on query type, context, available resources, and latency/cost constraints. Routing is the traffic control system that decides which pipeline executes for a given query, accounting for dynamic factors like system load, agent health, and user-specified preferences. Enables efficient resource allocation and graceful degradation under load.

## ROUTING DECISION PROCESS

### Stage 1: Query Classification & Feature Extraction
```
incoming_query = {
  text: "What is the market outlook for tech stocks?",
  user_id: "user_123",
  domain_hint: "finance",  # optional, user-provided
  constraints: {
    max_latency_ms: 5000,
    max_cost_usd: 0.05,
    tier_preference: "fast",  # optional
    requires_audit: false,
    allows_degradation: true
  },
  metadata: {
    source: "web_api",
    timestamp: 2024-01-15T10:30:00Z,
    session_id: "sess_abc123"
  }
}

feature_extraction:
- text_length = 44 tokens
- query_complexity = estimate via embedding similarity to complexity taxonomy
- domain = extract from domain_hint or infer via NLP
- urgency = infer from max_latency_ms (< 2s = urgent, > 30s = patient)
- requires_reasoning = query_type in [counterfactual, multi_step, ethical, novel]
- requires_grounding = query_type in [factual, recent, domain_specific]
- ambiguity = estimate via query diversity of interpretations
```

### Stage 2: Pipeline Matching via Capability Scoring
```
for each pipeline in known_pipelines:
  capability_match = semantic_similarity(
    query_domain, 
    pipeline.domains
  )  # 0-1 scale
  
  if capability_match < 0.4:
    continue  # not applicable
  
  # Compute composite match score
  match_score = 
    0.5 * capability_match +
    0.2 * domain_specificity_boost +
    0.15 * agent_health_factor +
    0.15 * performance_history_factor
  
  # Check constraints feasibility
  feasible = (
    pipeline.min_latency_ms <= constraints.max_latency_ms AND
    pipeline.avg_cost_usd <= constraints.max_cost_usd AND
    all(agent in healthy_agents for agent in pipeline.stages)
  )
  
  if feasible:
    candidates.append({pipeline_id, match_score, feasibility_confidence})

ranked_candidates = sort(candidates, by=match_score, descending=True)
```

### Stage 3: Constraint Validation & Tier Selection
```
for candidate in ranked_candidates:
  # Check latency feasibility
  projected_latency = candidate.pipeline.avg_latency_ms
  if constraints.max_latency_ms:
    if projected_latency > constraints.max_latency_ms:
      # Try faster tier
      faster_tier = tier_downgrade(candidate.tier)
      if faster_tier exists:
        proj_latency_faster = estimate_latency(candidate, tier=faster_tier)
        if proj_latency_faster <= constraints.max_latency_ms:
          candidate.tier = faster_tier
        else:
          continue  # infeasible, try next candidate
      else:
        continue
  
  # Check cost feasibility
  projected_cost = candidate.pipeline.avg_cost_usd
  if constraints.max_cost_usd:
    if projected_cost > constraints.max_cost_usd:
      # Try cheaper tier
      cheaper_tier = tier_downgrade(candidate.tier)
      if cheaper_tier exists:
        proj_cost_cheaper = estimate_cost(candidate, tier=cheaper_tier)
        if proj_cost_cheaper <= constraints.max_cost_usd:
          candidate.tier = cheaper_tier
        else:
          continue  # infeasible, try next candidate
      else:
        continue
  
  # Passed all feasibility checks
  feasible_candidates.append(candidate)

if not feasible_candidates:
  # No pipeline exactly fits; trigger degradation logic
  return route_degradation(query, constraints)

selected_candidate = feasible_candidates[0]  # top-ranked
```

### Stage 4: Health & Load Assessment
```
final_selected = selected_candidate

# Check agent health in pipeline
pipeline_agents = selected_candidate.pipeline.stages
for agent_id in pipeline_agents:
  agent_health = swarm_evaluator.get_health(agent_id)
  if agent_health == RED:
    # Agent unavailable; try next candidate
    continue  # outer loop, try next pipeline
  elif agent_health == YELLOW:
    # Agent degraded but functional; boost latency estimate
    final_selected.latency_estimate *= 1.3

# Check system load
current_load = workflow_engine.get_queue_depth()
if current_load > capacity_threshold:
  # System busy; prefer faster pipeline
  if faster_alternative = find_pipeline(similar_capability, tier="fast"):
    final_selected = faster_alternative
    latency_estimate *= 1.1  # queue delay

# Final feasibility check after adjustments
if final_selected.latency_estimate > constraints.max_latency_ms:
  return route_degradation(query, constraints)

return final_selected
```

### Stage 5: Execution & Feedback Loop
```
execution_plan = {
  pipeline_id: final_selected.pipeline_id,
  tier: final_selected.tier,
  timeout_ms: constraints.max_latency_ms,
  root_input: incoming_query,
  execution_id: generate_uuid(),
  routing_rationale: {
    match_score: final_selected.match_score,
    constraints_applied: constraints,
    fallback_used: (current_load > threshold),
    tier_adjusted: (final_selected.tier != preferred_tier)
  }
}

# Execute via workflow_engine
result = workflow_engine.execute(execution_plan)

# Record routing decision for learning
semantic_memory.record_routing_decision({
  query_features: features_from_stage_1,
  selected_pipeline: final_selected.pipeline_id,
  actual_latency: result.execution_time,
  actual_cost: result.cost,
  accuracy: result.decision_confidence,
  outcome_success: (result.status == "success"),
  timestamp: now()
})

return result
```

## ROUTING STRATEGIES

### Strategy 1: Exact Match (Preferred)
- Query domain precisely matches pipeline's core domain
- Example: "Tech stock outlook" → "financial_analysis_pipeline"
- Quality: high accuracy, high confidence
- Used when: exactly matching pipeline exists and is healthy

### Strategy 2: Capability Generalization
- Query domain overlaps with multiple pipelines; choose best match
- Example: "Is this contract enforceable?" could use "legal_reasoning" or "general_reasoning" pipeline
- Quality: medium accuracy, requires disambiguation in pipeline
- Used when: exact match not available; multiple candidates viable

### Strategy 3: Cross-Domain Transfer
- Query domain not directly covered; find conceptually similar pipeline
- Example: "Diagnose this network issue" → use "medical_reasoning" pipeline (diagnostic structure similar)
- Quality: lower accuracy; requires explicit mapping rules
- Used when: no direct match available; user accepts reduced confidence

### Strategy 4: Hierarchical Fallback
- Priority-ordered list: try "reasoning" tier first (slow, accurate), then "standard", then "fast"
- User can override via tier_preference constraint
- Example: If "fast" tier pipeline fails → retry with "standard" tier
- Quality: highest accuracy guarantee (at cost of latency)
- Used when: accuracy > latency tradeoff, or latency constraint is generous

### Strategy 5: Degraded Mode
- If no pipeline exactly matches constraints → activate degradation
- Options:
  - **Reduce scope**: Answer subset of query (e.g., partial analysis instead of full)
  - **Faster approximation**: Use approximate algorithm (e.g., ANN instead of exact similarity)
  - **Lower confidence threshold**: Accept less confident answer (confidence_threshold += 0.1)
  - **Fewer agents**: Skip optional reasoning steps; go directly to decision
  - **Hybrid human-AI**: Route query to human expert for final decision
- Quality: lower confidence, but still produces answer within constraints
- Used when: user allows_degradation=true AND constraints cannot be otherwise satisfied

## ROUTING RULES (Priority-Ordered)

```
RULE 1: User-Specified Pipeline Override
IF constraints.pipeline_id == known_pipeline_id:
  THEN use specified_pipeline (bypass routing; trace: "user_override")
  CONFIDENCE: 1.0

RULE 2: Critical Queries (Audit Required)
IF constraints.requires_audit == true:
  THEN route to "critical_decision_pipeline" (includes audit_agent, manual review)
  TRACE: "critical_query_audit_required"

RULE 3: Exact Domain Match
IF query_domain in pipeline.domains:
  THEN consider pipeline as candidate (high match_score boost)
  TRACE: "exact_domain_match"

RULE 4: Health-Based Exclusion
IF agent_health(pipeline[i].primary_agent) == RED:
  THEN exclude pipeline[i] from candidates
  TRACE: "agent_red_health_excluded"

RULE 5: Constraint-Based Filtering
IF pipeline.min_latency_ms > constraints.max_latency_ms:
  THEN check if tier_downgrade possible
    IF yes AND downgraded_latency <= constraint: KEEP (modify tier)
    IF no: EXCLUDE
  TRACE: "latency_constraint_evaluation"

RULE 6: Load-Based Prioritization
IF workflow_engine.queue_depth() > 0.7 * capacity:
  THEN prefer faster pipelines (tier "fast" > "standard")
  BOOST: match_score by +0.15 if pipeline.tier == fast
  TRACE: "high_load_fast_tier_preference"

RULE 7: Cost Optimization
IF constraints.max_cost_usd AND current_spend_daily > budget * 0.8:
  THEN prefer cheaper tiers (tier "fast" > "standard" > "premium")
  TRACE: "cost_optimization_mode"

RULE 8: User Tier Preference
IF constraints.tier_preference specified:
  THEN use specified tier (if feasible with respect to constraints)
  TRACE: "user_tier_preference_respected"

RULE 9: Performance History
FOR each candidate_pipeline:
  COMPUTE historical_accuracy = recent_successes[pipeline_id] / recent_queries[pipeline_id]
  IF historical_accuracy > 0.85: BOOST match_score by +0.1
  IF historical_accuracy < 0.5: REDUCE match_score by -0.2
  TRACE: "performance_history_applied"

RULE 10: Fallback to General Reasoning
IF no domain-specific match found:
  THEN use "general_reasoning_pipeline"
  CONFIDENCE: 0.4 (reduced)
  TRACE: "fallback_general_reasoning"
```

## ROUTING TELEMETRY

```
routing_decision_record = {
  query_id: UUID,
  query_domain: str,
  selected_pipeline: str,
  match_score: float,
  projected_latency_ms: int,
  projected_cost_usd: float,
  tier_selected: str,
  constraints_satisfied: bool,
  fallback_used: bool,
  rules_triggered: [list of routing rules],
  timestamp: datetime,
  
  # After execution
  actual_latency_ms: int,
  actual_cost_usd: float,
  actual_accuracy: float,
  success: bool,
  degradation_applied: bool,
  query_outcome: str  # success/timeout/error/degraded
}
```

## DYNAMIC ROUTING PATTERNS

### Pattern 1: Cascade with Fallback
```
Try pipeline_X → if timeout, try pipeline_Y → if timeout, use fallback
Priority: accuracy > latency > cost
```

### Pattern 2: Split & Merge
```
If query clearly decomposable:
  1. Split into sub-queries
  2. Route each sub-query independently (possibly to different pipelines)
  3. Merge results at convergence_engine
Example: "Analyze political and economic factors" → route political to one pipeline, economic to another
```

### Pattern 3: Progressive Quality
```
Route to "fast" tier first (quick answer)
If confidence < threshold: Upgrade to "standard" tier (more reasoning)
If still < threshold: Upgrade to "premium" or "reasoning" tier (most thorough)
Return best answer achieved within latency budget
```

### Pattern 4: Load-Aware Spillover
```
If primary_pipeline queue depth > threshold:
  Route to secondary_pipeline or hold in queue
  Track bottleneck; trigger swarm_evaluator alert
```

## CONFIGURATION & TUNING

### Pipeline Registry (Example)
```yaml
pipelines:
  - id: financial_analysis
    domains: [finance, stocks, markets, economic]
    min_latency_ms: 3000
    avg_latency_ms: 8000
    avg_cost_usd: 0.02
    primary_agents: [critical_reasoning, domain_analyzer, convergence_engine]
    tier_default: standard
    tier_variants: [fast, standard, premium]
    
  - id: general_reasoning
    domains: [*]  # fallback, accepts anything
    min_latency_ms: 5000
    avg_latency_ms: 15000
    avg_cost_usd: 0.05
    primary_agents: [evidence_ingestion, critical_reasoning, convergence_engine, decision_engine]
    tier_default: standard
    tier_variants: [fast, standard, premium, reasoning]
```

### Tuning Parameters
| Parameter | Default | Purpose |
|---|---|---|
| match_score_threshold | 0.4 | Minimum match to consider pipeline |
| load_threshold_percent | 70 | When to trigger load-aware routing |
| health_boost_yellow | 1.3 | Latency multiplier for YELLOW agents |
| fallback_confidence_penalty | -0.1 | Confidence reduction for out-of-domain routing |
| tier_downgrade_iterations | 3 | Max tiers to try before giving up |

## FAILURE MODES & RECOVERY

| Scenario | Cause | Recovery |
|---|---|---|
| **No matching pipeline** | Query domain not covered | Use fallback general_reasoning pipeline (lower confidence) |
| **All candidates infeasible** | Constraints too strict | Relax constraints incrementally; offer user options or degraded answer |
| **Route flapping** | Routing keeps changing tier/pipeline | Apply hysteresis; stick with prior choice for similar queries in time window |
| **Cascade timeout** | All pipelines exceed latency budget | Return cached prior answer or escalate to human |
| **Load thrashing** | System oversaturated, all pipelines timeout | Implement backpressure; reject new queries; recommend user retry later |

