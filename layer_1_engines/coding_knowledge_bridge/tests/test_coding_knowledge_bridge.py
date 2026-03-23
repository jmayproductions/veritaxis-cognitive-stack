"""
Test suite for CodingKnowledgeBridge v1.0
27 tests across 5 test classes.
"""
from __future__ import annotations

import json
import os
import tempfile
from typing import Any, Dict, List, Optional
from unittest.mock import MagicMock, patch

import pytest

from layer_1_engines.coding_knowledge_bridge import CodingKnowledgeBridge
from layer_1_engines.coding_knowledge_bridge.models import (
    BridgeStats, QueryResponse, RAGChunk, ResultKind, UnifiedResult,
)


# ── Helpers / stubs ────────────────────────────────────────────────────────────

def _make_skill(name: str, tags: list, lang: str = "python", confidence: float = 1.0) -> Dict:
    return {
        "name": name,
        "description": f"{name} description",
        "language": lang,
        "tags": tags,
        "template": f"def {name.lower().replace(' ', '_')}():\n    pass\n",
        "source": "CKI built-in knowledge base",
        "confidence": confidence,
    }


def _make_function(name: str, lang: str = "python") -> Dict:
    return {
        "name": name,
        "docstring": f"Does {name}",
        "language": lang,
        "params": ["x", "y"],
        "path": f"module/{name}.py",
    }


def _make_agent(agent_id: str, name: str, source: str, caps: list) -> MagicMock:
    a = MagicMock()
    a.agent_id   = agent_id
    a.name       = name
    a.description = f"{name} agent"
    a.source     = MagicMock()
    a.source.value = source
    a.capability_tags = caps
    a.tier       = 1
    a.category   = "coding"
    return a


def _make_routing_result(agents: list) -> MagicMock:
    r = MagicMock()
    r.agents = agents
    return r


def _make_cki(skills=None, functions=None, patterns=None):
    """Build a mock CKI that returns given data."""
    cki = MagicMock()
    cki.find_skills.return_value   = skills   or []
    cki.find_functions.return_value = functions or []
    cki.find_patterns.return_value  = patterns or []
    return cki


def _make_bridge(agents=None):
    """Build a mock AgentBridge."""
    bridge = MagicMock()
    _agents = agents or []
    bridge.route.return_value = _make_routing_result(_agents)
    bridge.find_by_cap.return_value = _agents
    bridge.stats.return_value = MagicMock(
        veritaxis_count=4, codeskull_count=3,
        shared_capabilities=["python", "api"],
    )
    return bridge


# ── 1. TestModels ──────────────────────────────────────────────────────────────

class TestModels:
    def test_unified_result_to_dict(self):
        r = UnifiedResult(
            kind=ResultKind.SKILL, name="FastAPI", description="API",
            language="python", source="CKI", tags=["api"], confidence=0.9,
        )
        d = r.to_dict()
        assert d["kind"] == "skill"
        assert d["name"] == "FastAPI"
        assert d["confidence"] == 0.9

    def test_rag_chunk_to_dict(self):
        c = RAGChunk(chunk_id="c1", content="def foo(): pass",
                     metadata={"kind": "skill"})
        d = c.to_dict()
        assert d["id"] == "c1"
        assert "def foo" in d["content"]
        assert d["metadata"]["kind"] == "skill"

    def test_bridge_stats_total_knowledge_items(self):
        s = BridgeStats(
            cki_skills=8, cki_functions=20, cki_patterns=3,
            agent_veritaxis=50, agent_codeskull=60, total_agents=110,
        )
        assert s.total_knowledge_items == 8 + 20 + 3 + 110

    def test_query_response_total_count(self):
        r1 = UnifiedResult(kind=ResultKind.SKILL, name="A", description="")
        r2 = UnifiedResult(kind=ResultKind.AGENT, name="B", description="")
        qr = QueryResponse(query="x", results=[r1, r2])
        assert qr.total == 2

    def test_result_kind_values(self):
        assert ResultKind.SKILL.value    == "skill"
        assert ResultKind.FUNCTION.value == "function"
        assert ResultKind.PATTERN.value  == "pattern"
        assert ResultKind.AGENT.value    == "agent"


# ── 2. TestCodingKnowledgeBridgeQuery ─────────────────────────────────────────

class TestCodingKnowledgeBridgeQuery:
    def setup_method(self):
        self.skills = [
            _make_skill("FastAPI Endpoint", ["fastapi", "api", "rest"]),
            _make_skill("Async Worker",     ["async", "asyncio"]),
        ]
        self.fns = [
            _make_function("get_user"),
            _make_function("create_item"),
        ]
        self.agents = [
            _make_agent("v:a1", "API Agent",   "veritaxis", ["api", "fastapi"]),
            _make_agent("c:a2", "Code Helper", "codeskull",  ["python", "debugging"]),
        ]
        self.cki    = _make_cki(self.skills, self.fns)
        self.bridge = _make_bridge(self.agents)
        self.ckb    = CodingKnowledgeBridge(cki=self.cki, agent_bridge=self.bridge)

    def test_query_returns_response(self):
        resp = self.ckb.query("fastapi")
        assert isinstance(resp, QueryResponse)

    def test_query_populates_skills(self):
        resp = self.ckb.query("fastapi")
        assert len(resp.skills) == 2

    def test_query_populates_functions(self):
        resp = self.ckb.query("get_user")
        assert len(resp.functions) == 2

    def test_query_populates_agents(self):
        resp = self.ckb.query("fastapi")
        assert len(resp.agents) == 2

    def test_query_total_reflects_all_results(self):
        resp = self.ckb.query("fastapi")
        assert resp.total == len(resp.results)
        assert resp.total > 0

    def test_query_no_cki_returns_agents_only(self):
        ckb = CodingKnowledgeBridge(cki=None, agent_bridge=self.bridge)
        resp = ckb.query("python")
        assert resp.skills    == []
        assert resp.functions == []
        assert len(resp.agents) > 0

    def test_query_no_bridge_returns_cki_only(self):
        ckb = CodingKnowledgeBridge(cki=self.cki, agent_bridge=None)
        resp = ckb.query("fastapi")
        assert resp.agents == []
        assert len(resp.skills) > 0

    def test_query_no_sources_returns_empty(self):
        ckb = CodingKnowledgeBridge()
        resp = ckb.query("fastapi")
        assert resp.total == 0

    def test_query_results_sorted_skills_first(self):
        resp = self.ckb.query("api")
        if resp.results:
            # First results should be skills (kind_order 0) before agents (3)
            kinds = [r.kind for r in resp.results]
            first_agent_idx = next((i for i, k in enumerate(kinds) if k == ResultKind.AGENT), len(kinds))
            first_skill_idx = next((i for i, k in enumerate(kinds) if k == ResultKind.SKILL), len(kinds))
            assert first_skill_idx <= first_agent_idx

    def test_query_language_filter_passed_to_cki(self):
        self.ckb.query("python", language="python")
        self.cki.find_skills.assert_called_with("python", language="python")

    def test_query_max_skills_respected(self):
        resp = self.ckb.query("x", max_skills=1)
        assert len(resp.skills) <= 1

    def test_query_max_agents_respected(self):
        resp = self.ckb.query("x", max_agents=1)
        assert len(resp.agents) <= 1


# ── 3. TestAgentsForSkill ──────────────────────────────────────────────────────

class TestAgentsForSkill:
    def setup_method(self):
        self.skill = _make_skill("FastAPI Endpoint", ["fastapi", "api", "rest"])
        self.agent = _make_agent("v:a1", "API Builder", "veritaxis", ["fastapi", "api"])
        cki         = _make_cki(skills=[self.skill])
        # CKI.find_skills returns list of dicts
        cki.find_skills.return_value = [self.skill]
        bridge      = _make_bridge([self.agent])
        self.ckb    = CodingKnowledgeBridge(cki=cki, agent_bridge=bridge)

    def test_agents_for_skill_returns_list(self):
        agents = self.ckb.agents_for_skill("FastAPI Endpoint")
        assert isinstance(agents, list)

    def test_agents_for_skill_finds_agents(self):
        agents = self.ckb.agents_for_skill("FastAPI Endpoint")
        assert len(agents) > 0

    def test_agents_for_skill_kind_is_agent(self):
        agents = self.ckb.agents_for_skill("FastAPI Endpoint")
        for a in agents:
            assert a.kind == ResultKind.AGENT

    def test_agents_for_skill_no_bridge_returns_empty(self):
        ckb = CodingKnowledgeBridge(cki=_make_cki([self.skill]), agent_bridge=None)
        assert ckb.agents_for_skill("FastAPI Endpoint") == []

    def test_coding_agents_filters_to_coding_caps(self):
        agents = self.ckb.coding_agents()
        # All returned agents should be UnifiedResult with kind=AGENT
        for a in agents:
            assert a.kind == ResultKind.AGENT

    def test_coding_agents_source_filter(self):
        agents = self.ckb.coding_agents(source="veritaxis")
        # bridge.find_by_cap is called with source="veritaxis"
        self.ckb._bridge.find_by_cap.assert_called()


# ── 4. TestRAGExport ──────────────────────────────────────────────────────────

class TestRAGExport:
    def setup_method(self):
        skills = [_make_skill("FastAPI Endpoint", ["fastapi", "api"])]
        fns    = [_make_function("get_user")]
        agents = [_make_agent("v:a1", "Coder", "veritaxis", ["python", "api"])]
        cki    = _make_cki(skills=skills, functions=fns)
        bridge = _make_bridge(agents)
        # Make find_by_cap return the agent for coding capability tags
        bridge.find_by_cap.return_value = agents
        self.ckb = CodingKnowledgeBridge(cki=cki, agent_bridge=bridge)

    def test_export_returns_chunks(self):
        chunks = self.ckb.export_rag_chunks()
        assert isinstance(chunks, list)
        assert len(chunks) > 0

    def test_export_chunks_have_content(self):
        chunks = self.ckb.export_rag_chunks()
        for c in chunks:
            assert isinstance(c, RAGChunk)
            assert len(c.content) > 0

    def test_export_chunks_have_metadata(self):
        chunks = self.ckb.export_rag_chunks()
        for c in chunks:
            assert "kind" in c.metadata
            assert "name" in c.metadata

    def test_export_writes_jsonl(self):
        with tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False, mode="w") as f:
            path = f.name
        try:
            self.ckb.export_rag_chunks(output_path=path)
            with open(path) as f:
                lines = f.readlines()
            assert len(lines) > 0
            for line in lines:
                obj = json.loads(line)
                assert "id" in obj
                assert "content" in obj
                assert "metadata" in obj
        finally:
            os.unlink(path)

    def test_export_skill_chunk_contains_template(self):
        chunks = self.ckb.export_rag_chunks()
        skill_chunks = [c for c in chunks if c.metadata.get("kind") == "skill"]
        assert len(skill_chunks) > 0
        assert "SKILL:" in skill_chunks[0].content

    def test_export_no_sources_returns_empty(self):
        ckb = CodingKnowledgeBridge()
        chunks = ckb.export_rag_chunks()
        assert chunks == []


# ── 5. TestStatsAndReport ──────────────────────────────────────────────────────

class TestStatsAndReport:
    def setup_method(self):
        skills = [_make_skill("S1", ["api"]), _make_skill("S2", ["async"])]
        fns    = [_make_function("fn1"), _make_function("fn2"), _make_function("fn3")]
        self.cki    = _make_cki(skills=skills, functions=fns)
        self.bridge = _make_bridge()
        self.ckb    = CodingKnowledgeBridge(cki=self.cki, agent_bridge=self.bridge)

    def test_stats_returns_bridge_stats(self):
        s = self.ckb.stats()
        assert isinstance(s, BridgeStats)

    def test_stats_cki_skills_count(self):
        s = self.ckb.stats()
        assert s.cki_skills == 2

    def test_stats_cki_functions_count(self):
        s = self.ckb.stats()
        assert s.cki_functions == 3

    def test_stats_agent_counts(self):
        s = self.ckb.stats()
        assert s.agent_veritaxis == 4
        assert s.agent_codeskull == 3
        assert s.total_agents == 7

    def test_stats_no_sources_zeros(self):
        ckb = CodingKnowledgeBridge()
        s = ckb.stats()
        assert s.cki_skills == 0
        assert s.total_agents == 0

    def test_report_is_string(self):
        r = self.ckb.report()
        assert isinstance(r, str)

    def test_report_contains_key_sections(self):
        r = self.ckb.report()
        assert "KNOWLEDGE STORE" in r
        assert "AGENT REGISTRY" in r
        assert "TOTAL KNOWLEDGE ITEMS" in r

    def test_registry_entry(self):
        from layer_1_engines.coding_knowledge_bridge import get_coding_knowledge_bridge_agent
        entry = get_coding_knowledge_bridge_agent()
        assert entry["id"] == "coding_knowledge_bridge"
        assert "unified_knowledge_query" in entry["capabilities"]
        assert entry["engine"] is CodingKnowledgeBridge
