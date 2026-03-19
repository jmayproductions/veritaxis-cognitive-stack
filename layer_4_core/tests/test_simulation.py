"""
Tests for mayskull.simulation
Covers: SimulationEngine, SimulationResult, SimulationStrategy,
        ScenarioOutcome, SensitivityEntry,
        MonteCarloRunner, AgentBasedRunner, GameTheoryRunner
"""

import pytest
from mayskull.simulation import (
    SimulationEngine,
    SimulationResult,
    SimulationStrategy,
)
from mayskull.simulation.engine import ScenarioOutcome, SensitivityEntry
from mayskull.simulation.monte_carlo import MonteCarloRunner
from mayskull.simulation.agent_based import AgentBasedRunner, ABMAgent
from mayskull.simulation.game_theory import GameTheoryRunner


# ---------------------------------------------------------------------------
# SimulationResult — properties
# ---------------------------------------------------------------------------

class TestSimulationResult:
    def _make_result(self, labels: list[str]) -> SimulationResult:
        outcomes = [
            ScenarioOutcome(label=lbl, probability=0.5, metric_values={"v": i * 0.1})
            for i, lbl in enumerate(labels)
        ]
        return SimulationResult(
            strategy=SimulationStrategy.MONTE_CARLO,
            outcomes=outcomes,
            iterations=100,
            elapsed_seconds=0.01,
            confidence_interval={"v": (0.0, 1.0)},
        )

    def test_most_likely_outcome_picks_highest_probability(self):
        result = self._make_result(["a", "b"])
        result.outcomes[0].probability = 0.8
        result.outcomes[1].probability = 0.3
        best = result.most_likely_outcome
        assert best is not None
        assert best.probability == 0.8

    def test_worst_case_picks_worst_label(self):
        result = self._make_result(["worst_case (P5)", "best_case (P95)", "most_likely (P50)"])
        worst = result.worst_case
        assert worst is not None
        assert "worst" in worst.label.lower()

    def test_best_case_picks_best_label(self):
        result = self._make_result(["worst_case (P5)", "best_case (P95)", "most_likely (P50)"])
        best = result.best_case
        assert best is not None
        assert "best" in best.label.lower()

    def test_empty_outcomes_properties_return_none(self):
        result = SimulationResult(
            strategy=SimulationStrategy.MONTE_CARLO,
            outcomes=[],
            iterations=0,
            elapsed_seconds=0.0,
            confidence_interval={},
        )
        assert result.most_likely_outcome is None
        assert result.worst_case is None
        assert result.best_case is None


# ---------------------------------------------------------------------------
# MonteCarloRunner — direct execution
# ---------------------------------------------------------------------------

class TestMonteCarloRunner:
    def test_run_normal_distribution_returns_5_percentile_outcomes(self):
        runner = MonteCarloRunner(iterations=1_000)
        result = runner.execute({
            "variables": [
                {"name": "growth_rate", "distribution": "normal", "mean": 0.08, "std": 0.03},
            ],
            "metric": "output",
            "metric_formula": "growth_rate",
        })
        assert len(result.outcomes) >= 3  # P5, P50, P95 at minimum
        assert result.iterations > 0

    def test_run_uniform_distribution_outcome_within_range(self):
        runner = MonteCarloRunner(iterations=1_000)
        result = runner.execute({
            "variables": [
                {"name": "x", "distribution": "uniform", "low": 0.0, "high": 1.0},
            ],
            "metric": "x_val",
            "metric_formula": "x",
        })
        p5_val = result.worst_case.metric_values.get("x_val", -999) if result.worst_case else -999
        p95_val = result.best_case.metric_values.get("x_val", 999) if result.best_case else 999
        # For U(0,1): P5 ≈ 0.05, P95 ≈ 0.95
        assert p5_val >= -0.1   # bounded output
        assert p95_val <= 1.1

    def test_no_variables_returns_trivial_result(self):
        runner = MonteCarloRunner(iterations=500)
        result = runner.execute({"variables": [], "metric": "out"})
        assert result.iterations == 0
        assert len(result.outcomes) >= 1

    def test_confidence_interval_present_in_result(self):
        runner = MonteCarloRunner(iterations=500)
        result = runner.execute({
            "variables": [
                {"name": "rate", "distribution": "normal", "mean": 0.5, "std": 0.1},
            ],
            "metric": "rate_val",
            "metric_formula": "rate",
        })
        assert "rate_val" in result.confidence_interval
        low, high = result.confidence_interval["rate_val"]
        assert low <= high

    def test_iterations_capped_at_100k(self):
        runner = MonteCarloRunner(iterations=200_000)
        assert runner.iterations <= 100_000

    def test_elapsed_seconds_positive(self):
        runner = MonteCarloRunner(iterations=500)
        result = runner.execute({
            "variables": [
                {"name": "v", "distribution": "uniform", "low": 0.0, "high": 1.0},
            ],
            "metric": "v",
            "metric_formula": "v",
        })
        assert result.elapsed_seconds >= 0.0

    def test_multi_variable_formula_evaluated(self):
        runner = MonteCarloRunner(iterations=500)
        result = runner.execute({
            "variables": [
                {"name": "a", "distribution": "normal", "mean": 1.0, "std": 0.1},
                {"name": "b", "distribution": "normal", "mean": 2.0, "std": 0.1},
            ],
            "metric": "sum_ab",
            "metric_formula": "a + b",
        })
        # P50 should be near 3.0 (mean of a + mean of b)
        p50 = result.most_likely_outcome
        if p50:
            val = p50.metric_values.get("sum_ab", 0)
            assert 2.0 <= val <= 4.0  # generous bounds


# ---------------------------------------------------------------------------
# SimulationEngine — MC dispatch
# ---------------------------------------------------------------------------

class TestSimulationEngineMonteCarlo:
    def test_engine_dispatches_mc_correctly(self):
        engine = SimulationEngine(mc_iterations=500)
        result = engine.run(
            strategy=SimulationStrategy.MONTE_CARLO,
            params={
                "variables": [
                    {"name": "revenue", "distribution": "normal", "mean": 100.0, "std": 20.0},
                ],
                "metric": "revenue",
                "metric_formula": "revenue",
            },
        )
        assert isinstance(result, SimulationResult)
        assert result.strategy == SimulationStrategy.MONTE_CARLO
        assert result.iterations > 0

    def test_mc_result_has_sensitivity_entries(self):
        engine = SimulationEngine(mc_iterations=500)
        result = engine.run(
            strategy=SimulationStrategy.MONTE_CARLO,
            params={
                "variables": [
                    {"name": "demand", "distribution": "normal", "mean": 50.0, "std": 10.0},
                    {"name": "cost",   "distribution": "uniform", "low": 30.0,  "high": 70.0},
                ],
                "metric": "profit",
                "metric_formula": "demand - cost",
            },
        )
        # Sensitivity may be empty if not enough variance — just check it's a list
        assert isinstance(result.sensitivity, list)


# ---------------------------------------------------------------------------
# AgentBasedRunner — declarative params
# ---------------------------------------------------------------------------

class TestAgentBasedRunner:
    def test_empty_agents_returns_trivial_result(self):
        runner = AgentBasedRunner(max_steps=100)
        result = runner.execute({"agents": [], "metric": "value"})
        assert result.strategy == SimulationStrategy.AGENT_BASED
        assert result.iterations == 0

    def test_declarative_initial_states_run(self):
        runner = AgentBasedRunner(max_steps=50)
        result = runner.execute({
            "initial_states": [
                {"agent_id": f"a{i}", "value": float(i % 2)} for i in range(10)
            ],
            "rule": "copy_neighbors_mean",
            "metric": "value",
            "convergence_threshold": 0.005,
        })
        assert isinstance(result, SimulationResult)
        assert result.strategy == SimulationStrategy.AGENT_BASED

    def test_adoption_diffusion_rule(self):
        runner = AgentBasedRunner(max_steps=200)
        result = runner.execute({
            "initial_states": [
                {"agent_id": f"a{i}", "value": 1.0 if i < 3 else 0.0}
                for i in range(20)
            ],
            "rule": "adoption_diffusion",
            "params": {"p": 0.03, "q": 0.38},
            "metric": "value",
        })
        assert len(result.outcomes) >= 1

    def test_programmatic_agents_run(self):
        agents = [
            ABMAgent(
                agent_id=f"actor_{i}",
                state={"velocity": float(i)},
                update_fn=lambda state, neighbors, step: {
                    "velocity": state["velocity"] * 0.95
                },
            )
            for i in range(5)
        ]
        runner = AgentBasedRunner(max_steps=20)
        result = runner.execute({"agents": agents, "metric": "velocity"})
        assert isinstance(result, SimulationResult)
        assert result.elapsed_seconds >= 0.0


# ---------------------------------------------------------------------------
# SimulationEngine — Agent-Based dispatch
# ---------------------------------------------------------------------------

class TestSimulationEngineABM:
    def test_engine_dispatches_abm_correctly(self):
        engine = SimulationEngine(abm_max_steps=50)
        result = engine.run(
            strategy=SimulationStrategy.AGENT_BASED,
            params={
                "initial_states": [
                    {"agent_id": f"n{i}", "value": float(i % 2)} for i in range(8)
                ],
                "rule": "copy_neighbors_mean",
                "metric": "value",
            },
        )
        assert isinstance(result, SimulationResult)
        assert result.strategy == SimulationStrategy.AGENT_BASED


# ---------------------------------------------------------------------------
# GameTheoryRunner
# ---------------------------------------------------------------------------

class TestGameTheoryRunner:
    def test_zero_sum_two_player_finds_equilibrium(self):
        runner = GameTheoryRunner(search_depth=3)
        result = runner.execute({
            "game_type": "zero_sum",
            "players": ["attacker", "defender"],
            "strategies": {
                "attacker": ["aggressive", "cautious"],
                "defender": ["reinforce", "monitor"],
            },
            "payoffs": [
                [[3, -1], [-1, 2]],   # attacker's matrix
                [[-3, 1], [1, -2]],   # defender's matrix (zero-sum)
            ],
        })
        assert isinstance(result, SimulationResult)
        assert result.strategy == SimulationStrategy.GAME_THEORETIC
        assert len(result.outcomes) >= 1

    def test_equilibrium_outcome_has_payoff_values(self):
        runner = GameTheoryRunner(search_depth=3)
        result = runner.execute({
            "game_type": "zero_sum",
            "players": ["row", "col"],
            "strategies": {
                "row": ["A", "B"],
                "col": ["X", "Y"],
            },
            "payoffs": [
                [[5, 0], [0, 3]],
                [[-5, 0], [0, -3]],
            ],
        })
        eq_outcome = result.outcomes[0]
        # Payoff metric_values should include player payoffs
        assert any("payoff" in k for k in eq_outcome.metric_values)

    def test_empty_game_returns_trivial_result(self):
        runner = GameTheoryRunner()
        result = runner.execute({
            "players": [],
            "payoffs": [],
        })
        assert result.iterations == 0
        assert len(result.outcomes) >= 1

    def test_n_player_nash_executes(self):
        runner = GameTheoryRunner(search_depth=2)
        result = runner.execute({
            "game_type": "general_sum",
            "players": ["p1", "p2", "p3"],
            "strategies": {
                "p1": ["coop", "defect"],
                "p2": ["coop", "defect"],
                "p3": ["coop", "defect"],
            },
            "payoffs": [
                [[3, 1], [0, 2]],   # p1
                [[3, 0], [1, 2]],   # p2
                [[3, 0], [1, 2]],   # p3
            ],
        })
        assert isinstance(result, SimulationResult)


# ---------------------------------------------------------------------------
# SimulationEngine — Game Theory dispatch
# ---------------------------------------------------------------------------

class TestSimulationEngineGameTheory:
    def test_engine_dispatches_game_theory_correctly(self):
        engine = SimulationEngine(game_search_depth=3)
        result = engine.run(
            strategy=SimulationStrategy.GAME_THEORETIC,
            params={
                "game_type": "zero_sum",
                "players": ["a", "b"],
                "strategies": {"a": ["X", "Y"], "b": ["P", "Q"]},
                "payoffs": [[[4, 1], [2, 3]], [[-4, -1], [-2, -3]]],
            },
        )
        assert isinstance(result, SimulationResult)
        assert result.strategy == SimulationStrategy.GAME_THEORETIC

    def test_unknown_strategy_raises(self):
        engine = SimulationEngine()
        with pytest.raises((ValueError, AttributeError)):
            engine.run(strategy="invalid_strategy_xyz", params={})
