"""
pytest tests for AgentRegistry and RoutingEngine.

Run:
    cd "S:\\Stack Template\\module_bench\\thinking_module\\thinking_types"
    py -3.11 -m pytest layer_3_orchestration/test_agent_routing.py -v
"""

import pytest
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent


@pytest.fixture(scope="session")
def registry():
    from layer_3_orchestration.agent_registry import AgentRegistry
    return AgentRegistry(REPO_ROOT)


@pytest.fixture(scope="session")
def engine():
    from layer_3_orchestration.agent_routing import RoutingEngine
    return RoutingEngine(REPO_ROOT)


# --- Registry load ---

def test_loads_enough_agents(registry):
    assert len(registry.agents) >= 150, f"Expected >=150, got {len(registry.agents)}"

def test_no_catastrophic_parse_errors(registry):
    assert len(registry._parse_errors) < 20, f"Too many errors: {registry._parse_errors}"

def test_all_agents_have_id(registry):
    empty_ids = [s for s in registry.agents.values() if not s.id]
    assert not empty_ids

def test_no_duplicate_ids(registry):
    assert len(registry.agents) == len(set(registry.agents.keys()))

def test_active_agents_majority(registry):
    from layer_3_orchestration.agent_registry import AgentStatus
    active = sum(1 for s in registry.agents.values() if s.status == AgentStatus.ACTIVE)
    assert active / len(registry.agents) > 0.5

# --- Indices ---

def test_capability_index_populated(registry):
    assert len(registry.capability_index) >= 10

def test_layer_index_populated(registry):
    assert len(registry.layer_index) >= 5

def test_category_index_populated(registry):
    assert len(registry.category_index) >= 5

def test_reasoning_layer_exists(registry):
    assert "reasoning" in registry.layer_index
    assert len(registry.layer_index["reasoning"]) >= 10

def test_get_agent_by_id(registry):
    first_id = next(iter(registry.agents))
    spec = registry.get_agent(first_id)
    assert spec is not None
    assert spec.id == first_id

def test_get_agent_unknown_returns_none(registry):
    assert registry.get_agent("__nonexistent_xyz__") is None

def test_get_by_capability(registry):
    cap = next(iter(registry.capability_index))
    results = registry.get_by_capability(cap)
    assert len(results) >= 1
    assert all(cap in s.capability_tags for s in results)

def test_get_by_layer(registry):
    results = registry.get_by_layer("reasoning")
    assert len(results) >= 10
    assert all(s.layer_name == "reasoning" for s in results)

def test_get_active(registry):
    from layer_3_orchestration.agent_registry import AgentStatus
    active = registry.get_active()
    assert all(s.status == AgentStatus.ACTIVE for s in active)

def test_search_returns_results(registry):
    assert len(registry.search("reason")) >= 1

def test_search_no_results_for_garbage(registry):
    assert registry.search("zzzzz_no_match_xyzabc") == []

# --- Dependency validation ---

def test_broken_deps_is_dict(registry):
    assert isinstance(registry.get_broken_deps(), dict)

def test_broken_deps_content(registry):
    for aid, missing in registry.get_broken_deps().items():
        assert aid in registry.agents
        for dep in missing:
            assert dep not in registry.agents

def test_summary_keys(registry):
    s = registry.summary()
    for key in ["total_agents","active_agents","total_capabilities","total_layers","total_categories","agents_with_broken_deps","parse_errors","agents_by_layer"]:
        assert key in s

def test_summary_consistency(registry):
    s = registry.summary()
    assert s["active_agents"] <= s["total_agents"]
    assert s["total_agents"] == len(registry.agents)

# --- Routing ---

def test_route_reasoning(engine):
    plan = engine.route(required_capabilities=["reasoning"], domain="reasoning")
    assert plan.total_agents >= 1
    assert len(plan.steps) == plan.total_agents

def test_route_returns_routing_plan(engine):
    from layer_3_orchestration.agent_routing import RoutingPlan
    plan = engine.route(required_capabilities=["reasoning"])
    assert isinstance(plan, RoutingPlan)

def test_step_ids_sequential(engine):
    plan = engine.route(required_capabilities=["reasoning"])
    ids = [s.step_id for s in plan.steps]
    assert ids == list(range(len(ids)))

def test_relevance_scores_bounded(engine):
    plan = engine.route(required_capabilities=["reasoning"])
    for step in plan.steps:
        assert 0.0 <= step.relevance_score <= 1.0

def test_no_duplicate_agent_in_plan(engine):
    plan = engine.route(required_capabilities=["reasoning"])
    ids = [s.agent_id for s in plan.steps]
    assert len(ids) == len(set(ids))

def test_route_unknown_capability(engine):
    plan = engine.route(required_capabilities=["__does_not_exist_zzz__"])
    assert not plan.feasible
    assert plan.total_agents == 0
    assert len(plan.warnings) >= 1

def test_route_with_optional_caps(engine):
    plan = engine.route(required_capabilities=["reasoning"], optional_capabilities=["verification","scoring"])
    assert plan.total_agents >= 1

def test_max_agents_respected(engine):
    plan = engine.route(required_capabilities=["reasoning"], max_agents=3)
    assert plan.total_agents <= 3

def test_route_by_agent_ids(engine):
    three_ids = list(engine.registry.agents.keys())[:3]
    plan = engine.route_by_agent_ids(three_ids)
    assert plan.total_agents == 3
    assert {s.agent_id for s in plan.steps} == set(three_ids)

def test_route_by_agent_ids_unknown(engine):
    plan = engine.route_by_agent_ids(["__fake_xyz__"])
    assert not plan.feasible
    assert any("not found" in w for w in plan.warnings)

def test_parallel_steps_within_bounds(engine):
    plan = engine.route(required_capabilities=["reasoning"])
    assert 0 <= plan.parallelizable_steps <= plan.total_agents

def test_estimated_latency_positive(engine):
    plan = engine.route(required_capabilities=["reasoning"])
    if plan.total_agents > 0:
        assert plan.estimated_latency_ms > 0

def test_depends_on_valid_step_ids(engine):
    plan = engine.route(required_capabilities=["reasoning"])
    valid_ids = {s.step_id for s in plan.steps}
    for step in plan.steps:
        for dep in step.depends_on:
            assert dep in valid_ids

def test_parallelizable_with_valid_step_ids(engine):
    plan = engine.route(required_capabilities=["reasoning"])
    valid_ids = {s.step_id for s in plan.steps}
    for step in plan.steps:
        for par in step.parallelizable_with:
            assert par in valid_ids

@pytest.mark.parametrize("caps,domain", [
    (["scoring"],    "scoring"),
    (["memory"],     "memory"),
    (["routing"],    "orchestration"),
    (["extraction"], "extraction"),
])
def test_route_various_domains(engine, caps, domain):
    plan = engine.route(required_capabilities=caps, domain=domain)
    assert isinstance(plan.total_agents, int)
    assert isinstance(plan.feasible, bool)
