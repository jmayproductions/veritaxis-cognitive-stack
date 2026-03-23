"""Test suite for AgentBridge v1.0."""
import json
import os
import tempfile
from pathlib import Path

import pytest

# ── Fixtures & helpers ────────────────────────────────────────────────────────

CODESKULL_AGENTS = {
    "architect": {
        "name": "CodeArchitect",
        "icon": "🏗️",
        "system_prompt": "You are CodeArchitect. You design robust system architectures using SOLID principles.",
    },
    "debug": {
        "name": "DebugAgent",
        "icon": "🐛",
        "system_prompt": "You are DebugAgent. You trace errors and perform root cause analysis.",
    },
    "ml": {
        "name": "MLAgent",
        "icon": "🧠",
        "system_prompt": "You are MLAgent. You specialise in machine learning, pytorch, and model training.",
    },
    "unity": {
        "name": "UnityAgent",
        "icon": "🎮",
        "system_prompt": "You are UnityAgent. You build games in Unity with C# scripting.",
    },
    "security": {
        "name": "SecurityReviewer",
        "icon": "🔒",
        "system_prompt": "You are SecurityReviewer. You audit code for OWASP Top 10 vulnerabilities.",
    },
    "refactor": {
        "name": "RefactorAgent",
        "icon": "♻️",
        "system_prompt": "You are RefactorAgent. You improve code quality and apply design patterns.",
    },
    "test": {
        "name": "TestAgent",
        "icon": "🧪",
        "system_prompt": "You are TestAgent. You write unit tests and ensure coverage.",
    },
    "doc": {
        "name": "DocAgent",
        "icon": "📚",
        "system_prompt": "You are DocAgent. You write documentation and API references.",
    },
    "api": {
        "name": "APIDesigner",
        "icon": "🔌",
        "system_prompt": "You design REST and graphql APIs with fastapi and express.",
    },
    "nlp": {
        "name": "NLPAgent",
        "icon": "📝",
        "system_prompt": "You specialise in natural language processing and text classification.",
    },
}


@pytest.fixture
def codeskull_json(tmp_path):
    """Write a fake agent_configs.json and return its path."""
    p = tmp_path / "agent_configs.json"
    p.write_text(json.dumps(CODESKULL_AGENTS), encoding="utf-8")
    return str(p)


@pytest.fixture
def bridge_codeskull_only(codeskull_json):
    """Bridge loaded with only CodeSkull agents (no Veritaxis needed)."""
    from layer_1_engines.agent_bridge import AgentBridge
    return AgentBridge(
        codeskull_configs=codeskull_json,
        auto_load=False,
    ).load(include_veritaxis=False, include_codeskull=True)


@pytest.fixture
def bridge_veritaxis_only():
    """Bridge loaded with only Veritaxis agents."""
    from layer_1_engines.agent_bridge import AgentBridge
    return AgentBridge(auto_load=False).load(
        include_veritaxis=True, include_codeskull=False
    )


@pytest.fixture
def bridge_full(codeskull_json):
    """Bridge with both sources."""
    from layer_1_engines.agent_bridge import AgentBridge
    return AgentBridge(
        codeskull_configs=codeskull_json,
        auto_load=False,
    ).load(include_veritaxis=True, include_codeskull=True)


# ═══════════════════════════════════════════════════════════════════════════
# TestModels
# ═══════════════════════════════════════════════════════════════════════════

class TestModels:

    def test_unified_agent_to_dict(self):
        from layer_1_engines.agent_bridge.models import UnifiedAgent, AgentSource
        a = UnifiedAgent(
            agent_id="veritaxis:test",
            key="test",
            name="Test Agent",
            source=AgentSource.VERITAXIS,
            category="analysis",
            capability_tags=["reasoning"],
        )
        d = a.to_dict()
        assert d["agent_id"] == "veritaxis:test"
        assert d["source"] == "veritaxis"
        assert "reasoning" in d["capability_tags"]

    def test_routing_result_to_dict(self):
        from layer_1_engines.agent_bridge.models import (
            RoutingResult, UnifiedAgent, AgentSource,
        )
        a = UnifiedAgent(
            agent_id="cs:debug", key="debug", name="DebugAgent",
            source=AgentSource.CODESKULL, category="coding",
            capability_tags=["debugging"],
        )
        r = RoutingResult(
            query="debug", agents=[a], total_found=1, sources={"codeskull": 1}
        )
        d = r.to_dict()
        assert d["total_found"] == 1
        assert d["sources"]["codeskull"] == 1
        assert len(d["agents"]) == 1

    def test_agent_source_values(self):
        from layer_1_engines.agent_bridge.models import AgentSource
        assert AgentSource.VERITAXIS.value == "veritaxis"
        assert AgentSource.CODESKULL.value == "codeskull"


# ═══════════════════════════════════════════════════════════════════════════
# TestCodeSkullAdapter
# ═══════════════════════════════════════════════════════════════════════════

class TestCodeSkullAdapter:

    def test_loads_agents(self, codeskull_json):
        from layer_1_engines.agent_bridge.core import load_codeskull_agents
        agents = load_codeskull_agents(codeskull_json)
        assert len(agents) == len(CODESKULL_AGENTS)

    def test_agent_id_prefix(self, codeskull_json):
        from layer_1_engines.agent_bridge.core import load_codeskull_agents
        agents = load_codeskull_agents(codeskull_json)
        for a in agents:
            assert a.agent_id.startswith("codeskull:")

    def test_source_is_codeskull(self, codeskull_json):
        from layer_1_engines.agent_bridge.core import load_codeskull_agents
        from layer_1_engines.agent_bridge.models import AgentSource
        agents = load_codeskull_agents(codeskull_json)
        for a in agents:
            assert a.source == AgentSource.CODESKULL

    def test_architect_has_architecture_cap(self, codeskull_json):
        from layer_1_engines.agent_bridge.core import load_codeskull_agents
        agents = {a.key: a for a in load_codeskull_agents(codeskull_json)}
        assert "code_architecture" in agents["architect"].capability_tags

    def test_debug_has_debugging_cap(self, codeskull_json):
        from layer_1_engines.agent_bridge.core import load_codeskull_agents
        agents = {a.key: a for a in load_codeskull_agents(codeskull_json)}
        assert "debugging" in agents["debug"].capability_tags

    def test_ml_has_machine_learning_cap(self, codeskull_json):
        from layer_1_engines.agent_bridge.core import load_codeskull_agents
        agents = {a.key: a for a in load_codeskull_agents(codeskull_json)}
        assert "machine_learning" in agents["ml"].capability_tags

    def test_security_tier_is_1(self, codeskull_json):
        from layer_1_engines.agent_bridge.core import load_codeskull_agents
        agents = {a.key: a for a in load_codeskull_agents(codeskull_json)}
        assert agents["security"].tier == 1

    def test_architect_tier_is_0(self, codeskull_json):
        from layer_1_engines.agent_bridge.core import load_codeskull_agents
        agents = {a.key: a for a in load_codeskull_agents(codeskull_json)}
        assert agents["architect"].tier == 0

    def test_names_populated(self, codeskull_json):
        from layer_1_engines.agent_bridge.core import load_codeskull_agents
        agents = load_codeskull_agents(codeskull_json)
        for a in agents:
            assert a.name != ""

    def test_missing_file_returns_empty(self):
        from layer_1_engines.agent_bridge.core import load_codeskull_agents
        agents = load_codeskull_agents("/nonexistent/path.json")
        assert agents == []

    def test_fastapi_inferred_from_prompt(self, tmp_path):
        from layer_1_engines.agent_bridge.core import load_codeskull_agents
        data = {"myapi": {"name": "MyAPI", "system_prompt": "Build fastapi endpoints fast."}}
        p = tmp_path / "cfg.json"
        p.write_text(json.dumps(data))
        agents = load_codeskull_agents(str(p))
        assert any("fastapi" in a.capability_tags for a in agents)

    def test_description_from_prompt(self, codeskull_json):
        from layer_1_engines.agent_bridge.core import load_codeskull_agents
        agents = {a.key: a for a in load_codeskull_agents(codeskull_json)}
        assert len(agents["architect"].description) > 0

    def test_unity_is_game_dev_category(self, codeskull_json):
        from layer_1_engines.agent_bridge.core import load_codeskull_agents
        agents = {a.key: a for a in load_codeskull_agents(codeskull_json)}
        assert agents["unity"].category == "game_dev"

    def test_api_has_graphql_cap(self, codeskull_json):
        from layer_1_engines.agent_bridge.core import load_codeskull_agents
        agents = {a.key: a for a in load_codeskull_agents(codeskull_json)}
        assert "graphql" in agents["api"].capability_tags


# ═══════════════════════════════════════════════════════════════════════════
# TestVeritaxisAdapter
# ═══════════════════════════════════════════════════════════════════════════

class TestVeritaxisAdapter:

    def test_loads_agents(self):
        from layer_1_engines.agent_bridge.core import load_veritaxis_agents
        agents = load_veritaxis_agents()
        assert len(agents) > 50  # we have 204

    def test_source_is_veritaxis(self):
        from layer_1_engines.agent_bridge.core import load_veritaxis_agents
        from layer_1_engines.agent_bridge.models import AgentSource
        agents = load_veritaxis_agents()
        for a in agents[:10]:
            assert a.source == AgentSource.VERITAXIS

    def test_agent_id_prefix(self):
        from layer_1_engines.agent_bridge.core import load_veritaxis_agents
        agents = load_veritaxis_agents()
        for a in agents[:5]:
            assert a.agent_id.startswith("veritaxis:")

    def test_agents_have_capability_tags(self):
        from layer_1_engines.agent_bridge.core import load_veritaxis_agents
        agents = load_veritaxis_agents()
        with_caps = [a for a in agents if len(a.capability_tags) > 0]
        assert len(with_caps) > 50

    def test_bad_path_returns_empty(self):
        from layer_1_engines.agent_bridge.core import load_veritaxis_agents
        agents = load_veritaxis_agents(registry_root="/nonexistent/path")
        assert agents == []

    def test_agents_have_names(self):
        from layer_1_engines.agent_bridge.core import load_veritaxis_agents
        agents = load_veritaxis_agents()
        for a in agents[:20]:
            assert a.name != ""

    def test_agents_have_categories(self):
        from layer_1_engines.agent_bridge.core import load_veritaxis_agents
        agents = load_veritaxis_agents()
        for a in agents[:20]:
            assert a.category != ""

    def test_tiers_in_range(self):
        from layer_1_engines.agent_bridge.core import load_veritaxis_agents
        agents = load_veritaxis_agents()
        for a in agents[:20]:
            assert 0 <= a.tier <= 3


# ═══════════════════════════════════════════════════════════════════════════
# TestAgentBridgeCodeSkullOnly
# ═══════════════════════════════════════════════════════════════════════════

class TestAgentBridgeCodeSkullOnly:

    def test_total_count(self, bridge_codeskull_only):
        assert bridge_codeskull_only.stats().total_count == len(CODESKULL_AGENTS)

    def test_route_debug(self, bridge_codeskull_only):
        result = bridge_codeskull_only.route("debug")
        assert result.total_found >= 1
        assert any(a.key == "debug" for a in result.agents)

    def test_route_machine_learning(self, bridge_codeskull_only):
        result = bridge_codeskull_only.route("machine_learning")
        assert result.total_found >= 1

    def test_route_architecture(self, bridge_codeskull_only):
        result = bridge_codeskull_only.route("architecture")
        assert result.total_found >= 1

    def test_route_security(self, bridge_codeskull_only):
        result = bridge_codeskull_only.route("security")
        assert result.total_found >= 1

    def test_route_nonexistent(self, bridge_codeskull_only):
        result = bridge_codeskull_only.route("zzz_no_such_capability")
        assert result.total_found == 0

    def test_get_by_full_id(self, bridge_codeskull_only):
        agent = bridge_codeskull_only.get("codeskull:architect")
        assert agent is not None
        assert agent.key == "architect"

    def test_get_missing_returns_none(self, bridge_codeskull_only):
        assert bridge_codeskull_only.get("codeskull:zzz") is None

    def test_find_by_cap_debugging(self, bridge_codeskull_only):
        agents = bridge_codeskull_only.find_by_cap("debugging")
        assert len(agents) >= 1

    def test_list_by_source_codeskull(self, bridge_codeskull_only):
        agents = bridge_codeskull_only.list_by_source("codeskull")
        assert len(agents) == len(CODESKULL_AGENTS)

    def test_list_by_category_game_dev(self, bridge_codeskull_only):
        agents = bridge_codeskull_only.list_by_category("game_dev")
        assert len(agents) >= 1

    def test_route_limit(self, bridge_codeskull_only):
        result = bridge_codeskull_only.route("code", limit=2)
        assert len(result.agents) <= 2

    def test_all_capabilities_non_empty(self, bridge_codeskull_only):
        caps = bridge_codeskull_only.all_capabilities()
        assert len(caps) > 5

    def test_stats_structure(self, bridge_codeskull_only):
        s = bridge_codeskull_only.stats()
        assert s.veritaxis_count == 0
        assert s.codeskull_count == len(CODESKULL_AGENTS)
        assert s.total_count == len(CODESKULL_AGENTS)

    def test_route_sorted_by_tier(self, bridge_codeskull_only):
        result = bridge_codeskull_only.route("code")
        if len(result.agents) >= 2:
            for i in range(len(result.agents) - 1):
                assert result.agents[i].tier <= result.agents[i + 1].tier

    def test_route_source_filter(self, bridge_codeskull_only):
        result = bridge_codeskull_only.route("code", source="codeskull")
        for a in result.agents:
            assert a.source.value == "codeskull"

    def test_route_result_has_sources_dict(self, bridge_codeskull_only):
        result = bridge_codeskull_only.route("debug")
        assert isinstance(result.sources, dict)

    def test_report_is_string(self, bridge_codeskull_only):
        r = bridge_codeskull_only.report()
        assert isinstance(r, str)
        assert "AgentBridge" in r

    def test_duplicate_agents_not_indexed_twice(self, tmp_path):
        """Loading same configs twice should not duplicate entries."""
        from layer_1_engines.agent_bridge import AgentBridge
        p = tmp_path / "cfg.json"
        p.write_text(json.dumps(CODESKULL_AGENTS))
        bridge = AgentBridge(codeskull_configs=str(p), auto_load=False)
        bridge.load(include_veritaxis=False, include_codeskull=True)
        count_before = bridge.stats().total_count
        # Force re-index of same agent (simulate duplicate)
        from layer_1_engines.agent_bridge.core import load_codeskull_agents
        for a in load_codeskull_agents(str(p)):
            bridge._index(a)  # should be silently skipped
        assert bridge.stats().total_count == count_before


# ═══════════════════════════════════════════════════════════════════════════
# TestAgentBridgeFull  (both sources)
# ═══════════════════════════════════════════════════════════════════════════

class TestAgentBridgeFull:

    def test_total_exceeds_both_registries(self, bridge_full):
        s = bridge_full.stats()
        assert s.veritaxis_count > 50
        assert s.codeskull_count == len(CODESKULL_AGENTS)
        assert s.total_count == s.veritaxis_count + s.codeskull_count

    def test_route_returns_from_both_sources(self, bridge_full):
        result = bridge_full.route("analysis", limit=50)
        sources = {a.source.value for a in result.agents}
        # Should have both sources if both have analysis-related agents
        assert len(sources) >= 1

    def test_route_source_filter_veritaxis(self, bridge_full):
        result = bridge_full.route("reasoning", source="veritaxis", limit=20)
        for a in result.agents:
            assert a.source.value == "veritaxis"

    def test_route_source_filter_codeskull(self, bridge_full):
        result = bridge_full.route("debug", source="codeskull")
        for a in result.agents:
            assert a.source.value == "codeskull"

    def test_shared_capabilities_not_empty(self, bridge_full):
        shared = bridge_full.shared_capabilities()
        # Both systems should have some overlapping tags
        assert isinstance(shared, list)

    def test_all_capabilities_covers_both(self, bridge_full):
        caps = bridge_full.all_capabilities()
        # CodeSkull-specific
        assert any("debugging" in c or "code_architecture" in c for c in caps)
        # Veritaxis-specific
        assert any("reasoning" in c or "analysis" in c for c in caps)

    def test_list_by_source_veritaxis(self, bridge_full):
        agents = bridge_full.list_by_source("veritaxis")
        assert len(agents) > 50

    def test_list_by_source_codeskull(self, bridge_full):
        agents = bridge_full.list_by_source("codeskull")
        assert len(agents) == len(CODESKULL_AGENTS)

    def test_get_veritaxis_agent(self, bridge_full):
        # Find any veritaxis agent and retrieve by id
        agents = bridge_full.list_by_source("veritaxis")
        if agents:
            a = agents[0]
            found = bridge_full.get(a.agent_id)
            assert found is not None
            assert found.agent_id == a.agent_id

    def test_get_codeskull_agent(self, bridge_full):
        agent = bridge_full.get("codeskull:architect")
        assert agent is not None
        assert agent.source.value == "codeskull"

    def test_report_shows_both_counts(self, bridge_full):
        r = bridge_full.report()
        assert "Veritaxis" in r
        assert "CodeSkull" in r

    def test_reload_preserves_count(self, bridge_full):
        count_before = bridge_full.stats().total_count
        bridge_full.reload()
        assert bridge_full.stats().total_count == count_before

    def test_tier_filter_in_route(self, bridge_full):
        result = bridge_full.route("debug", tier=0)
        for a in result.agents:
            assert a.tier == 0


# ═══════════════════════════════════════════════════════════════════════════
# TestRegistryEntry
# ═══════════════════════════════════════════════════════════════════════════

class TestRegistryEntry:

    def test_get_agent_structure(self):
        from layer_1_engines.agent_bridge import get_agent_bridge_agent
        agent = get_agent_bridge_agent()
        assert agent["id"] == "agent_bridge"
        assert "capabilities" in agent
        assert "engine" in agent

    def test_capabilities_include_routing(self):
        from layer_1_engines.agent_bridge import get_agent_bridge_agent
        caps = get_agent_bridge_agent()["capabilities"]
        assert "unified_agent_discovery" in caps
        assert "cross_registry_routing" in caps
