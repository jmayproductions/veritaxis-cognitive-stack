"""
pytest tests for AgentRegistry and RoutingEngine.

Run:
    cd "S:\\Stack Template\\module_bench\\thinking_module\\thinking_types"
    py -3.11 -m pytest layer_3_orchestration/test_agent_routing.py -v
"""

import pytest
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def registry():
    from layer_3_orchestration.agent_registry import AgentRegistry
    return AgentRegistry(REPO_ROOT)


@pytest.fixture(scope="session")
def engine():
    from layer_3_orchestration.agent_routing import RoutingEngine
    return RoutingEngine(REPO_ROOT)


# ---------------------------------------------------------------------------
# AgentRegistry — discovery & loading
# ---------------------------------------------------------------------------

class TestAgentRegistryLoad:

    def test_loads_enough_agents(self, registry):
        """Expect at least 150 agents (repo has ~177 parseable specs)."""
        assert len(registry.agents) >= 150, (
            f"Expected ≥150 agents, got {len(registry.agents)}"
        )

    def test_no_catastrophic_parse_errors(self, registry):
        """Parse errors should be rare (a handful of malformed files is fine)."""
        assert registry._parse_errors.__len__() < 20, (
            f"Too many parse errors: {registry._parse_errors}"
        )

    def test_all_agents_have_id(self, registry):
        """Every AgentSpec must have a non-empty id."""
        empty_ids = [s for s in registry.agents.values() if not s.id]
        assert not empty_ids, f"Agents with empty id: {empty_ids}"

    def test_no_duplicate_ids(self, registry):
        """The registry dict keyed by id guarantees uniqueness."""
        assert len(registry.agents) == len(set(registry.agents.keys()))

    def test_active_agents_majority(self, registry):
        """Most agents should be active."""
        from layer_3_orchestration.agent_registry import AgentStatus
        active = sum(1 for s in registry.agents.values() if s.status == AgentStatus.ACTIVE)
        total  = len(registry.agents)
        assert active / total > 0.5, f"Less than 50% active: {active}/{total}"


# ---------------------------------------------------------------------------
# AgentRegistry — indices
# ---------------------------------------------------------------------------

class TestAgentRegistryIndices:

    def test_capability_index_populated(self, registry):
        """At least 10 distinct capability tags should be indexed."""
        assert len(registry.capability_index) >= 10, (
            f"Only {len(registry.capability_index)} capability tags indexed"
        )

    def test_layer_index_populated(self, registry):
        """Multiple layers should be present."""
        assert len(registry.layer_index) >= 5

    def test_category_index_populated(self, registry):
        assert len(registry.category_index) >= 5

    def test_reasoning_layer_exists(self, registry):
        """'reasoning' is the largest layer — must be populated."""
        assert "reasoning" in registry.layer_index
        assert len(registry.layer_index["reasoning"]) >= 10

    def test_get_agent_by_id(self, registry):
        """get_agent() should return an AgentSpec for a known id."""
        # Pick the first agent from the registry
        first_id = next(iter(registry.agents))
        spec = registry.get_agent(first_id)
        assert spec is not None
        assert spec.id == first_id

    def test_get_agent_unknown_returns_none(self, registry):
        assert registry.get_agent("__nonexistent_agent_xyz__") is None

    def test_get_by_capability_returns_list(self, registry):
        # Find a capability that exists
        some_cap = next(iter(registry.capability_index))
        results  = registry.get_by_capability(some_cap)
        assert isinstance(results, list)
        assert len(results) >= 1
        assert all(some_cap in s.capability_tags for s in results)

    def test_get_by_layer(self, registry):
        results = registry.get_by_layer("reasoning")
        assert len(results) >= 10
        assert all(s.layer_name == "reasoning" for s in results)

    def test_get_by_category(self, registry):
        # Pick a real category from the index
        some_cat = next(iter(registry.category_index))
        results  = registry.get_by_category(some_cat)
        assert len(results) >= 1

    def test_get_active(self, registry):
        from layer_3_orchestration.agent_registry import AgentStatus
        active = registry.get_active()
        assert all(s.status == AgentStatus.ACTIVE for s in active)

    def test_search_returns_results(self, registry):
        results = registry.search("reason")
        assert len(results) >= 1, "search('reason') returned nothing"

    def test_search_no_results_for_garbage(self, registry):
        results = registry.search("zzzzz_no_match_xyzabc")
        assert results == []


# ---------------------------------------------------------------------------
# AgentRegistry — dependency validation
# ---------------------------------------------------------------------------

class TestDependencyValidation:

    def test_broken_deps_is_dict(self, registry):
        broken = registry.get_broken_deps()
        assert isinstance(broken, dict)

    def test_broken_deps_content(self, registry):
        """If broken deps exist, they should reference non-registry ids."""
        broken = registry.get_broken_deps()
        for agent_id, missing in broken.items():
            assert agent_id in registry.agents
            for dep in missing:
                assert dep not in registry.agents

    def test_summary_keys(self, registry):
        s = registry.summary()
        required_keys = {
            "total_agents", "active_agents", "total_capabilities",
            "total_layers", "total_categories", "agents_with_broken_deps",
            "parse_errors", "agents_by_layer",
        }
        assert required_keys.issubset(s.keys())

    def test_summary_consistency(self, registry):
        s = registry.summary()
        assert s["active_agents"] <= s["total_agents"]
        assert s["total_agents"] == len(registry.agents)


# ---------------------------------------------------------------------------
# RoutingEngine — plan generation
# ---------------------------------------------------------------------------

class TestRoutingEngine:

    def test_route_reasoning(self, engine):
        """Routing for a known reasoning cap should return a feasible plan."""
        plan = engine.route(
            required_capabilities=["causal_reasoning"],
            domain="reasoning",
        )
        assert plan.total_agents >= 1
        assert len(plan.steps) == plan.total_agents

    def test_route_returns_routing_plan(self, engine):
        from layer_3_orchestration.agent_routing import RoutingPlan
        plan = engine.route(required_capabilities=["causal_reasoning"])
        assert isinstance(plan, RoutingPlan)

    def test_step_ids_sequential(self, engine):
        plan = engine.route(required_capabilities=["causal_reasoning"])
        ids = [s.step_id for s in plan.steps]
        assert ids == list(range(len(ids))), f"Step ids not sequential: {ids}"

    def test_relevance_scores_bounded(self, engine):
        plan = engine.route(required_capabilities=["causal_reasoning"])
        for step in plan.steps:
            assert 0.0 <= step.relevance_score <= 1.0, (
                f"Score out of range for {step.agent_id}: {step.relevance_score}"
            )

    def test_steps_sorted_by_layer(self, engine):
        """Earlier layers should generally appear before later ones."""
        plan = engine.route(required_capabilities=["causal_reasoning"])
        orders = [step.agent_spec.layer_order for step in plan.steps]
        # Allow mild out-of-order due to dependency overrides; just check trend
        if len(orders) >= 3:
            first_third  = sum(orders[:len(orders)//3])
            last_third   = sum(orders[2*len(orders)//3:])
            # Earlier steps should have lower (or equal) cumulative layer order
            assert first_third <= last_third + 10, (
                "Steps are not roughly sorted by layer order"
            )

    def test_no_duplicate_agent_in_plan(self, engine):
        plan = engine.route(required_capabilities=["causal_reasoning"])
        agent_ids = [s.agent_id for s in plan.steps]
        assert len(agent_ids) == len(set(agent_ids)), "Duplicate agents in plan"

    def test_route_unknown_capability_returns_plan(self, engine):
        plan = engine.route(
            required_capabilities=["__does_not_exist_zzz__"],
            domain="reasoning",
        )
        # Should return infeasible plan (not crash)
        assert not plan.feasible
        assert plan.total_agents == 0
        assert len(plan.warnings) >= 1

    def test_route_with_optional_caps(self, engine):
        plan = engine.route(
            required_capabilities=["causal_reasoning"],
            optional_capabilities=["verification", "scoring"],
            domain="reasoning",
        )
        assert plan.total_agents >= 1

    def test_max_agents_respected(self, engine):
        plan = engine.route(
            required_capabilities=["causal_reasoning"],
            max_agents=3,
        )
        assert plan.total_agents <= 3

    def test_route_by_agent_ids(self, engine):
        """Explicit agent ID routing should include all found agents."""
        # Pick 3 known ids from registry
        three_ids = list(engine.registry.agents.keys())[:3]
        plan = engine.route_by_agent_ids(three_ids)
        assert plan.total_agents == 3
        plan_ids = {s.agent_id for s in plan.steps}
        assert plan_ids == set(three_ids)

    def test_route_by_agent_ids_unknown(self, engine):
        plan = engine.route_by_agent_ids(["__fake_agent_xyz__"])
        assert not plan.feasible
        assert any("not found" in w for w in plan.warnings)

    def test_parallel_steps_within_bounds(self, engine):
        plan = engine.route(required_capabilities=["causal_reasoning"])
        assert plan.parallelizable_steps >= 0
        assert plan.parallelizable_steps <= plan.total_agents

    def test_estimated_latency_positive(self, engine):
        plan = engine.route(required_capabilities=["causal_reasoning"])
        if plan.total_agents > 0:
            assert plan.estimated_latency_ms > 0

    def test_depends_on_valid_step_ids(self, engine):
        plan = engine.route(required_capabilities=["causal_reasoning"])
        valid_ids = {s.step_id for s in plan.steps}
        for step in plan.steps:
            for dep in step.depends_on:
                assert dep in valid_ids, (
                    f"Step {step.step_id} depends on non-existent step {dep}"
                )

    def test_parallelizable_with_valid_step_ids(self, engine):
        plan = engine.route(required_capabilities=["causal_reasoning"])
        valid_ids = {s.step_id for s in plan.steps}
        for step in plan.steps:
            for par in step.parallelizable_with:
                assert par in valid_ids, (
                    f"Step {step.step_id} has invalid parallel step {par}"
                )


# ---------------------------------------------------------------------------
# RoutingEngine — multi-domain routes
# ---------------------------------------------------------------------------

class TestRoutingDomains:

    @pytest.mark.parametrize("caps,domain", [
        (["scoring"],      "scoring"),
        (["memory"],       "memory"),
        (["routing"],      "orchestration"),
        (["extraction"],   "extraction"),
    ])
    def test_route_various_domains(self, engine, caps, domain):
        plan = engine.route(required_capabilities=caps, domain=domain)
        # Some domains may have no agents — just ensure no crash
        assert isinstance(plan.total_agents, int)
        assert isinstance(plan.feasible, bool)
