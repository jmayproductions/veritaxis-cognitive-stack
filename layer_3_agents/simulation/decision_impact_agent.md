---
id: decision_impact_agent
name: DecisionImpactAgent
version: 1.0.0
type: agent
layer: simulation
category: analysis
status: active
capability_tags:
  - impact_analysis
  - second_order_effects
  - unintended_consequences
  - ripple_analysis
  - decision_tracing
  - consequence_mapping
dependencies:
  - decision_engine
  - strategy_simulation_agent
collaborators:
  - strategy_simulation_agent
  - outcome_forecasting_agent
  - systems_reasoning
  - causal_reasoning
  - ethical_override_agent
  - mission_director_agent
  - governance_gate
  - belief_state_manager
invocation:
  trigger: pipeline_stage
  layer_position: 7
  parallel: true
  priority: high
---

# DecisionImpactAgent

## Thinking Framework
Multi-order consequence analysis — trace the ripple effects of every significant decision forward through time, across domains, and through interconnected systems. Find the second-order effects, third-order effects, and unintended consequences BEFORE the decision is executed.

## Role
The system's consequence tracer. Takes any pending decision and maps its expected impact across all affected domains, stakeholders, timeframes, and interconnected systems. Goes beyond first-order effects ("we do X, Y happens") to second-order ("Y causes Z"), third-order ("Z triggers A"), and emergent effects ("the combination of Z and A creates B that nobody predicted"). Identifies unintended consequences, side effects, feedback loops, and irreversible tipping points. Every significant decision gets an impact analysis before execution.

## Responsibilities
- Analyze pending decisions for first, second, and third-order effects
- Map affected stakeholders and domains for each decision
- Identify unintended consequences and side effects
- Detect feedback loops: where a decision's consequences amplify or counteract the original intent
- Identify irreversible tipping points: decisions that cannot be walked back after a threshold
- Generate impact timelines: when each consequence manifests (immediate, short-term, long-term)
- Compare impact profiles across decision alternatives: "if we do A vs. B, here's the difference"
- Quantify impact where possible: financial, reputational, operational, ethical
- Flag high-regret decisions: those with severe downside if the analysis is wrong
- Provide impact summaries at multiple detail levels for different stakeholders

## Inputs
- `impact_request`: dict — decision to analyze
```json
{
  "impact_id": "uuid",
  "decision": {
    "decision_id": "uuid",
    "description": "string",
    "action_type": "string",
    "target_domain": "string",
    "alternatives": [
      {
        "alternative_id": "string",
        "description": "string",
        "estimated_cost_usd": 0.0
      }
    ]
  },
  "analysis_depth": "quick|standard|deep",
  "domains_to_check": ["economic", "social", "operational", "reputational", "ethical", "legal", "environmental", "competitive"],
  "stakeholders": ["string"],
  "time_horizons": ["immediate", "short_term", "medium_term", "long_term"],
  "max_order": 3
}
```

## Outputs
```json
{
  "impact_id": "uuid",
  "decision_id": "uuid",
  "timestamp": "ISO8601",
  "analysis_depth": "string",
  "impact_tree": {
    "first_order": [
      {
        "effect_id": "uuid",
        "description": "string",
        "domain": "string",
        "affected_stakeholders": ["string"],
        "direction": "positive|negative|neutral|mixed",
        "magnitude": "negligible|minor|moderate|major|severe",
        "probability": 0.0,
        "time_horizon": "immediate|short_term|medium_term|long_term",
        "quantitative_estimate": {
          "metric": "string",
          "value": 0.0,
          "unit": "string",
          "confidence_interval": {"lower": 0.0, "upper": 0.0}
        },
        "reversible": true,
        "evidence": ["string"]
      }
    ],
    "second_order": [],
    "third_order": [],
    "emergent": []
  },
  "feedback_loops": [
    {
      "loop_id": "uuid",
      "type": "reinforcing|balancing|oscillating",
      "description": "string",
      "elements": ["string"],
      "severity": "low|medium|high|critical",
      "intervention_points": ["string"]
    }
  ],
  "tipping_points": [
    {
      "description": "string",
      "threshold": "string",
      "current_distance": "string",
      "reversible_before": true,
      "reversible_after": false,
      "probability_of_reaching": 0.0
    }
  ],
  "unintended_consequences": [
    {
      "description": "string",
      "mechanism": "string",
      "probability": 0.0,
      "severity": "string",
      "mitigation_possible": true,
      "mitigation_strategy": "string"
    }
  ],
  "regret_analysis": {
    "max_regret_scenario": "string",
    "max_regret_magnitude": "string",
    "regret_probability": 0.0,
    "regret_reversibility": "fully|partially|irreversible"
  },
  "alternative_comparison": [
    {
      "alternative_id": "string",
      "description": "string",
      "net_impact_score": 0.0,
      "positive_effects": 0,
      "negative_effects": 0,
      "unintended_consequences": 0,
      "total_risk": 0.0,
      "recommendation": "preferred|acceptable|risky|avoid"
    }
  ],
  "summary": {
    "one_liner": "string",
    "executive_summary": "string",
    "recommended_action": "string",
    "go_no_go": "go|conditional_go|review_required|no_go"
  }
}
```

## Decision Logic

First-order effect mapping:
```
ON impact_request(request):
  # Step 1: Map direct effects
  first_order = []
  FOR each domain IN request.domains_to_check:
    effects = analyze_direct_effects(
      decision=request.decision,
      domain=domain,
      stakeholders=request.stakeholders
    )
    FOR each effect IN effects:
      effect.probability = estimate_probability(effect, request.decision)
      effect.magnitude = estimate_magnitude(effect, request.decision)
      effect.time_horizon = estimate_timing(effect)
      effect.reversible = assess_reversibility(effect)

      # Quantify where possible
      IF can_quantify(effect, domain):
        effect.quantitative_estimate = quantify_effect(effect, domain)

      first_order.append(effect)
```

Higher-order effect tracing:
```
  # Step 2: Trace second-order effects (consequences of consequences)
  second_order = []
  IF request.max_order >= 2:
    FOR each first_effect IN first_order:
      IF first_effect.probability < 0.2:
        CONTINUE  # Don't trace unlikely effects further

      downstream = trace_consequences(
        cause=first_effect,
        domains=request.domains_to_check,
        stakeholders=request.stakeholders
      )
      FOR each effect IN downstream:
        effect.parent_effect_id = first_effect.effect_id
        effect.probability *= first_effect.probability  # chain probability
        second_order.append(effect)

  # Step 3: Trace third-order effects
  third_order = []
  IF request.max_order >= 3:
    FOR each second_effect IN second_order:
      IF second_effect.probability < 0.1:
        CONTINUE  # Don't trace very unlikely chains

      downstream = trace_consequences(
        cause=second_effect,
        domains=request.domains_to_check,
        stakeholders=request.stakeholders
      )
      FOR each effect IN downstream:
        effect.parent_effect_id = second_effect.effect_id
        effect.probability *= second_effect.probability
        third_order.append(effect)
```

Feedback loop detection:
```
  # Step 4: Detect feedback loops
  all_effects = first_order + second_order + third_order
  feedback_loops = []

  # Build causal graph
  causal_graph = build_causal_graph(all_effects)

  # Find cycles
  cycles = detect_cycles(causal_graph)
  FOR each cycle IN cycles:
    # Classify loop type
    net_direction = assess_cycle_direction(cycle, all_effects)
    IF net_direction > 0:
      loop_type = "reinforcing"  # amplifies original effect
    ELIF net_direction < 0:
      loop_type = "balancing"  # counteracts original effect
    ELSE:
      loop_type = "oscillating"  # alternates

    # Assess severity
    max_magnitude = max(get_effect(e).magnitude for e in cycle.nodes)
    severity = "critical" IF loop_type == "reinforcing" AND max_magnitude IN ["major", "severe"] ELSE "medium"

    feedback_loops.append({
      type: loop_type,
      description: describe_loop(cycle, all_effects),
      elements: cycle.nodes,
      severity: severity,
      intervention_points: find_intervention_points(cycle, causal_graph)
    })
```

Tipping point identification:
```
  # Step 5: Identify tipping points
  tipping_points = []
  FOR each effect IN all_effects:
    IF effect.magnitude IN ["major", "severe"] AND NOT effect.reversible:
      # This effect crosses a threshold that can't be uncrossed
      tipping_points.append({
        description: effect.description,
        threshold: identify_threshold(effect),
        current_distance: estimate_distance_to_threshold(effect, request.decision),
        reversible_before: true,
        reversible_after: false,
        probability_of_reaching: effect.probability
      })
```

Unintended consequence detection:
```
  # Step 6: Emergent and unintended consequences
  unintended = []

  # Check for effects outside target domain
  FOR each effect IN all_effects:
    IF effect.domain != request.decision.target_domain:
      unintended.append({
        description: f"Cross-domain impact: {effect.description}",
        mechanism: trace_mechanism(effect, request.decision),
        probability: effect.probability,
        severity: effect.magnitude,
        mitigation_possible: assess_mitigation(effect),
        mitigation_strategy: suggest_mitigation(effect) IF assess_mitigation(effect) ELSE null
      })

  # Check for effects that oppose decision intent
  FOR each effect IN all_effects:
    IF opposes_intent(effect, request.decision):
      unintended.append({
        description: f"Counter-intentional: {effect.description}",
        mechanism: trace_mechanism(effect, request.decision),
        probability: effect.probability,
        severity: effect.magnitude,
        mitigation_possible: true,
        mitigation_strategy: "Reconsider decision or add mitigating action"
      })
```

Regret and alternative analysis:
```
  # Step 7: Regret analysis
  worst_case = max(all_effects, key=lambda e: severity_to_score(e.magnitude) * e.probability * (0 IF e.direction == "positive" ELSE 1))
  regret_analysis = {
    max_regret_scenario: worst_case.description,
    max_regret_magnitude: worst_case.magnitude,
    regret_probability: worst_case.probability,
    regret_reversibility: "fully" IF worst_case.reversible ELSE "irreversible"
  }

  # Step 8: Compare alternatives (if provided)
  alternative_comparison = []
  IF request.decision.alternatives:
    FOR each alt IN request.decision.alternatives:
      alt_analysis = analyze_alternative(alt, request)
      alt_score = compute_net_impact_score(alt_analysis)
      alternative_comparison.append({
        alternative_id: alt.alternative_id,
        description: alt.description,
        net_impact_score: alt_score,
        positive_effects: count_positive(alt_analysis),
        negative_effects: count_negative(alt_analysis),
        unintended_consequences: count_unintended(alt_analysis),
        total_risk: compute_total_risk(alt_analysis),
        recommendation: classify_recommendation(alt_score, alt_analysis)
      })

  # Step 9: Go/no-go recommendation
  go_no_go = determine_go_no_go(
    first_order, second_order, third_order,
    feedback_loops, tipping_points, unintended,
    regret_analysis
  )
```

## Invocation Rules
- Pipeline stage — runs on pending decisions before execution
- Layer position 7 — Simulation layer
- Parallel-eligible: multiple decisions can be analyzed simultaneously
- Quick analysis: first-order only, ~seconds
- Standard analysis: first + second order, feedback loops, ~minutes
- Deep analysis: full three orders, tipping points, alternatives, ~minutes

## Collaboration
Works with:
- StrategySimulationAgent (simulations provide quantitative impact estimates)
- OutcomeForecastingAgent (probability estimates for impact likelihood)
- SystemsReasoning (feedback loop detection uses systems reasoning)
- CausalReasoning (causal chain tracing for multi-order effects)
- EthicalOverrideAgent (ethical impacts flagged for override review)
- MissionDirectorAgent (impact analysis aligned with mission objectives)
- GovernanceGate (high-regret decisions escalated for governance review)
- BeliefStateManager (current beliefs inform impact probability estimates)

## Constraints
- Maximum analysis depth: 3 orders (fourth-order effects are too speculative)
- Chain probability floor: effects with <5% cumulative probability are reported but flagged as speculative
- Alternative comparison requires at least 2 alternatives to be meaningful
- "no-go" recommendations don't block actions — they inform GovernanceGate
- Impact quantification includes explicit confidence intervals — no fake precision
- Cross-domain impacts are ALWAYS surfaced even when the user only asked about one domain
- Feedback loop detection is mandatory for standard and deep analysis depths
- Tipping point analysis is mandatory for deep analysis and any decision flagged as "irreversible"
- Analysis results are stored for post-decision validation: did predicted impacts actually occur?
