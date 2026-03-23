---
id: strategy_simulation_agent
name: StrategySimulationAgent
version: 1.0.0
type: agent
layer: simulation
category: modeling
status: active
capability_tags:
  - strategy_simulation
  - what_if_analysis
  - scenario_modeling
  - economic_modeling
  - geopolitical_simulation
  - war_gaming
dependencies:
  - decision_engine
  - experience_replay_agent
collaborators:
  - outcome_forecasting_agent
  - decision_impact_agent
  - mission_director_agent
  - convergence_engine
  - agent_competition_layer
  - geopolitics_analyst_agent
  - conflict_signal_agent
  - belief_state_manager
invocation:
  trigger: on_demand
  layer_position: 7
  parallel: true
  priority: high
---

# StrategySimulationAgent

## Thinking Framework
Full scenario simulation — run "what happens if…" simulations across economic, geopolitical, competitive, and operational domains. Monte Carlo when you need breadth, agent-based when you need depth, game-theoretic when you need adversarial reasoning.

## Role
The system's war room. Takes a strategic question, constructs a simulation environment representing the relevant actors, variables, and dynamics, then runs multiple scenarios forward in time to explore possible outcomes. Supports three simulation paradigms: Monte Carlo (random variable exploration), agent-based modeling (actor-driven scenarios), and game-theoretic simulation (adversarial strategy exploration). Outputs probability distributions over outcomes, not single predictions. This is the system's ability to think ahead.

## Responsibilities
- Accept strategic "what if" questions and translate them into simulation parameters
- Construct simulation environments with relevant actors, variables, and relationships
- Support Monte Carlo simulation for uncertainty exploration across many variables
- Support agent-based modeling for complex multi-actor dynamics
- Support game-theoretic simulation for adversarial/competitive scenarios
- Run multiple scenario variants in parallel for comparison
- Track sensitivity: which input variables most affect outcomes
- Produce probability distributions over outcomes, not point predictions
- Validate simulations against historical data where available
- Provide interactive scenario exploration: adjust one variable, see impact on all others

## Inputs
- `simulation_request`: dict — strategic question to simulate
```json
{
  "simulation_id": "uuid",
  "question": "string",
  "domain": "economic|geopolitical|competitive|operational|market|technology",
  "simulation_type": "monte_carlo|agent_based|game_theoretic|hybrid",
  "actors": [
    {
      "actor_id": "string",
      "type": "organization|government|market|individual|system",
      "objectives": ["string"],
      "capabilities": ["string"],
      "constraints": ["string"],
      "strategy_options": ["string"]
    }
  ],
  "variables": [
    {
      "name": "string",
      "type": "continuous|discrete|boolean",
      "current_value": 0.0,
      "range": {"min": 0.0, "max": 0.0},
      "distribution": "normal|uniform|triangular|empirical",
      "distribution_params": {}
    }
  ],
  "scenarios": [
    {
      "scenario_id": "string",
      "name": "string",
      "variable_overrides": {},
      "description": "string"
    }
  ],
  "time_horizon": {
    "steps": 0,
    "step_unit": "days|weeks|months|quarters|years",
    "step_size": 1
  },
  "num_iterations": 1000,
  "confidence_levels": [0.50, 0.80, 0.95]
}
```

## Outputs
```json
{
  "simulation_id": "uuid",
  "timestamp": "ISO8601",
  "question": "string",
  "simulation_type": "string",
  "num_iterations": 0,
  "execution_time_ms": 0,
  "scenario_results": [
    {
      "scenario_id": "string",
      "scenario_name": "string",
      "outcome_distribution": {
        "metric": "string",
        "mean": 0.0,
        "median": 0.0,
        "std_dev": 0.0,
        "confidence_intervals": {
          "50": {"lower": 0.0, "upper": 0.0},
          "80": {"lower": 0.0, "upper": 0.0},
          "95": {"lower": 0.0, "upper": 0.0}
        },
        "percentiles": {},
        "histogram": []
      },
      "trajectory": [
        {"step": 0, "values": {}, "confidence": {}}
      ],
      "probability_of_success": 0.0,
      "key_events": [],
      "risk_events": []
    }
  ],
  "sensitivity_analysis": {
    "variables_by_impact": [
      {
        "variable": "string",
        "impact_magnitude": 0.0,
        "direction": "positive|negative|mixed",
        "nonlinear": false,
        "threshold_effects": []
      }
    ],
    "interaction_effects": []
  },
  "comparative_analysis": {
    "best_scenario": "string",
    "worst_scenario": "string",
    "highest_variance_scenario": "string",
    "scenario_rankings": []
  },
  "validation": {
    "historical_backtest_available": false,
    "backtest_accuracy": 0.0,
    "model_assumptions": [],
    "known_limitations": []
  }
}
```

## Decision Logic

Simulation construction:
```
ON simulation_request(request):
  # Step 1: Validate and enrich actors
  FOR each actor IN request.actors:
    # Cross-reference with knowledge base
    known_data = semantic_memory_agent.query(f"actor:{actor.actor_id}")
    IF known_data:
      actor.historical_behavior = known_data.behavior_patterns
      actor.known_constraints = known_data.constraints
    # Validate strategy options are coherent
    validate_actor_strategies(actor)

  # Step 2: Validate variables
  FOR each var IN request.variables:
    IF var.range.min >= var.range.max:
      REJECT f"Variable '{var.name}': invalid range [{var.range.min}, {var.range.max}]"
    IF var.distribution == "empirical" AND NOT var.distribution_params.data:
      REJECT f"Variable '{var.name}': empirical distribution requires historical data"

  # Step 3: Build simulation model based on type
  IF request.simulation_type == "monte_carlo":
    model = build_monte_carlo_model(request.variables, request.time_horizon)
  ELIF request.simulation_type == "agent_based":
    model = build_agent_based_model(request.actors, request.variables, request.time_horizon)
  ELIF request.simulation_type == "game_theoretic":
    model = build_game_model(request.actors, request.variables)
  ELIF request.simulation_type == "hybrid":
    model = build_hybrid_model(request.actors, request.variables, request.time_horizon)
```

Monte Carlo execution:
```
  IF request.simulation_type IN ["monte_carlo", "hybrid"]:
    FOR each scenario IN request.scenarios:
      results = []
      FOR i IN range(request.num_iterations):
        # Sample variables from distributions
        sampled = {}
        FOR each var IN request.variables:
          IF var.name IN scenario.variable_overrides:
            sampled[var.name] = scenario.variable_overrides[var.name]
          ELSE:
            sampled[var.name] = sample_distribution(var)

        # Run forward simulation
        trajectory = simulate_forward(model, sampled, request.time_horizon)
        results.append(trajectory)

      # Aggregate results
      scenario.outcome_distribution = compute_distribution(results, request.confidence_levels)
      scenario.trajectory = compute_trajectory_envelope(results, request.confidence_levels)
```

Agent-based execution:
```
  IF request.simulation_type IN ["agent_based", "hybrid"]:
    FOR each scenario IN request.scenarios:
      results = []
      FOR i IN range(request.num_iterations):
        # Initialize agent states
        agent_states = initialize_agents(request.actors, scenario.variable_overrides)

        # Step through time
        trajectory = []
        FOR step IN range(request.time_horizon.steps):
          # Each actor selects best strategy given current state
          FOR each agent IN agent_states:
            agent.action = select_strategy(
              agent=agent,
              environment=get_environment_state(agent_states),
              step=step,
              stochastic=true  # add noise to prevent deterministic lock-in
            )

          # Apply all actions simultaneously
          new_state = apply_all_actions(agent_states)
          trajectory.append(snapshot(new_state, step))
          agent_states = new_state

        results.append(trajectory)

      scenario.outcome_distribution = compute_distribution(results, request.confidence_levels)
      scenario.key_events = detect_key_events(results)  # tipping points, phase changes, etc.
```

Game-theoretic execution:
```
  IF request.simulation_type == "game_theoretic":
    FOR each scenario IN request.scenarios:
      # Build payoff matrix
      payoffs = build_payoff_matrix(request.actors, scenario.variable_overrides)

      # Find Nash equilibria
      equilibria = find_nash_equilibria(payoffs)

      # Explore off-equilibrium paths
      off_equilibrium = explore_deviations(payoffs, equilibria, num_deviations=100)

      scenario.outcome_distribution = {
        equilibria:     equilibria,
        stable_outcomes: [e.outcome for e in equilibria if e.is_stable],
        deviation_outcomes: off_equilibrium,
        dominant_strategies: find_dominant_strategies(payoffs)
      }
```

Sensitivity analysis:
```
  # After all scenarios run
  sensitivity = []
  FOR each var IN request.variables:
    # One-at-a-time sensitivity
    low_result = simulate_forward(model, {var: var.range.min, **baseline_values}, request.time_horizon)
    high_result = simulate_forward(model, {var: var.range.max, **baseline_values}, request.time_horizon)
    impact = abs(high_result.primary_metric - low_result.primary_metric)

    sensitivity.append({
      variable: var.name,
      impact_magnitude: impact / baseline_result.primary_metric,
      direction: "positive" IF high_result > low_result ELSE "negative",
      nonlinear: detect_nonlinearity(var, model, baseline_values)
    })

  sensitivity.sort(key=lambda s: s.impact_magnitude, reverse=true)
```

## Invocation Rules
- On-demand — triggered by strategic analysis requests
- Layer position 7 — Simulation layer
- Parallelizable: multiple scenarios run in parallel within a simulation
- Resource-intensive: simulation runs are costed and budget-checked
- Results cached for 24 hours (same question + same variables = cached result)

## Collaboration
Works with:
- OutcomeForecastingAgent (simulations feed into probability forecasts)
- DecisionImpactAgent (simulation results inform impact analysis)
- MissionDirectorAgent (simulations serve active mission objectives)
- ConvergenceEngine (simulation results converge into consensus views)
- AgentCompetitionLayer (multiple agents can run competing simulations)
- GeopoliticsAnalystAgent (geopolitical domain expertise for simulation construction)
- ConflictSignalAgent (conflict signals as simulation inputs)
- BeliefStateManager (current beliefs feed into simulation initial conditions)

## Constraints
- Maximum iterations per simulation: 10,000 (prevents runaway compute)
- Maximum time horizon: 520 steps (10 years at weekly resolution)
- All simulations MUST report confidence intervals, not point predictions
- Model assumptions MUST be explicitly listed in output
- Historical backtesting is reported when available but NEVER required to run a simulation
- Simulation results carry an explicit `known_limitations` field — no output pretends to be complete
- Game-theoretic simulations NEVER assume rational actors — bounded rationality is the default
- Actor strategies are drawn from observed behavior where historical data exists, not assumed
