"""
smoke_bf.py — Smoke tests for Stack BF (Network Influence & Strategic Leverage: TPINS + SLPPS)
28 tests covering routing, TPINS stage, SLPPS stage, NIL aggregate,
centrality detection, leverage discovery, cross-stack boundary, error resilience.
"""
import pytest


def _stage():
    from pipeline import DomainIntelligenceStage
    return DomainIntelligenceStage()


def _run_bf(query: str) -> dict:
    return _stage()._run_stack_bf(query)


def _classify(query: str) -> str:
    return _stage()._classify_domain(query)


# ---------------------------------------------------------------------------
# 1. Keyword routing
# ---------------------------------------------------------------------------

class TestBFRouting:
    def test_tpins_routes_bf(self):
        assert _classify("tpins transnational power network entity centrality") == "BF"

    def test_influence_network_routes_bf(self):
        assert _classify("influence network network topology influence graph entity network") == "BF"

    def test_slpps_routes_bf(self):
        assert _classify("slpps strategic leverage leverage discovery leverage index") == "BF"

    def test_leverage_score_routes_bf(self):
        assert _classify("composite leverage leverage score cascade amplification leverage target") == "BF"

    def test_network_centrality_routes_bf(self):
        assert _classify("network centrality entity centrality centrality score node centrality") == "BF"

    def test_network_mapping_routes_bf(self):
        assert _classify("network mapping entity mapping power network actor network influence node") == "BF"

    def test_nil_score_routes_bf(self):
        assert _classify("nil score network influence index influence leverage index leverage network score") == "BF"

    def test_power_graph_routes_bf(self):
        assert _classify("power graph entity graph cross-domain influence network analysis geopolitical network") == "BF"


# ---------------------------------------------------------------------------
# 2. Stack output structure
# ---------------------------------------------------------------------------

class TestBFStructure:
    def test_stack_key_is_bf(self):
        r = _run_bf("tpins influence network entity centrality network topology")
        assert r["stack"] == "BF"

    def test_stages_list_present(self):
        r = _run_bf("slpps strategic leverage tpins entity network")
        assert "stages" in r
        assert isinstance(r["stages"], list)

    def test_nil_aggregate_present(self):
        r = _run_bf("network influence leverage index nil score tpins slpps")
        assert "network_influence_leverage_index" in r

    def test_nil_keys(self):
        r = _run_bf("tpins slpps influence network leverage score nil score")
        nil = r["network_influence_leverage_index"]
        for key in ("entity_count", "top_entity", "centrality_norm",
                    "leverage_cli_norm", "nil_score"):
            assert key in nil, f"Missing NIL key: {key}"

    def test_nil_score_in_range(self):
        r = _run_bf("russia nato ukraine tpins influence network strategic leverage")
        nil = r["network_influence_leverage_index"]
        assert 0.0 <= nil["nil_score"] <= 1.0

    def test_nil_centrality_norm_in_range(self):
        r = _run_bf("tpins entity centrality network topology influence graph")
        assert 0.0 <= r["network_influence_leverage_index"]["centrality_norm"] <= 1.0

    def test_nil_leverage_cli_norm_in_range(self):
        r = _run_bf("slpps composite leverage leverage index cascade amplification")
        assert 0.0 <= r["network_influence_leverage_index"]["leverage_cli_norm"] <= 1.0


# ---------------------------------------------------------------------------
# 3. TPINS stage
# ---------------------------------------------------------------------------

class TestTPINSStage:
    def test_tpins_stage_fires(self):
        r = _run_bf("tpins influence graph entity network centrality")
        assert "TPINS" in r.get("stages", []) or "tpins_error" in r

    def test_tpins_result_structure(self):
        r = _run_bf("tpins entity network influence graph centrality score")
        if "tpins" in r:
            t = r["tpins"]
            assert "entity_count" in t
            assert "entities" in t
            assert "centrality_scores" in t
            assert "top_entity" in t

    def test_tpins_entity_count_positive(self):
        r = _run_bf("russia nato ukraine tpins influence network centrality conflict")
        if "tpins" in r:
            assert r["tpins"]["entity_count"] >= 2

    def test_tpins_known_entity_detected(self):
        r = _run_bf("russia ukraine nato tpins influence network entity centrality")
        if "tpins" in r:
            entities = r["tpins"]["entities"]
            assert len(entities) >= 2
            assert any(e in entities for e in ("russia", "ukraine", "nato", "actor_a"))

    def test_tpins_centrality_scores_normalized(self):
        r = _run_bf("russia ukraine nato tpins centrality network topology")
        if "tpins" in r:
            scores = r["tpins"]["centrality_scores"]
            for v in scores.values():
                assert 0.0 <= v <= 1.0


# ---------------------------------------------------------------------------
# 4. SLPPS stage
# ---------------------------------------------------------------------------

class TestSLPPSStage:
    def test_slpps_stage_fires(self):
        r = _run_bf("slpps strategic leverage leverage discovery power projection")
        assert "SLPPS" in r.get("stages", []) or "slpps_error" in r

    def test_slpps_result_structure(self):
        r = _run_bf("slpps leverage discovery tpins entity network influence")
        if "slpps" in r:
            s = r["slpps"]
            assert "leverage_targets" in s
            assert "top_leverage_target" in s

    def test_slpps_leverage_targets_list(self):
        r = _run_bf("tpins slpps leverage discovery composite leverage index")
        if "slpps" in r:
            assert isinstance(r["slpps"]["leverage_targets"], list)
            assert len(r["slpps"]["leverage_targets"]) >= 1

    def test_slpps_leverage_target_fields(self):
        r = _run_bf("tpins slpps leverage score efficiency cascade amplification")
        if "slpps" in r and r["slpps"]["leverage_targets"]:
            t = r["slpps"]["leverage_targets"][0]
            for field in ("id", "name", "composite_leverage_index",
                          "leverage_score", "efficiency_score", "cascade_amplification"):
                assert field in t, f"Missing field: {field}"


# ---------------------------------------------------------------------------
# 5. Cross-stack boundary
# ---------------------------------------------------------------------------

class TestBFBoundary:
    def test_be_keyword_does_not_bleed_bf(self):
        """Pure narrative frame / event extraction query stays in BE."""
        d = _classify("narrative frame detection event extraction raw event nei score event density")
        assert d != "BF"

    def test_bd_keyword_does_not_bleed_bf(self):
        """Pure GWSG/cyber attribution query stays in BD."""
        d = _classify("gwsg conflict trigger escalation rate cyber attribution gcc score war footing")
        assert d != "BF"

    def test_bf_wins_tpins_vs_ab(self):
        """TPINS-specific terms should route BF, not AB."""
        d = _classify("tpins transnational power network entity centrality slpps leverage index nil score")
        assert d == "BF"


# ---------------------------------------------------------------------------
# 6. Error resilience
# ---------------------------------------------------------------------------

class TestBFErrorResilience:
    def test_returns_dict_on_import_failure(self, monkeypatch):
        import builtins
        real_import = builtins.__import__

        def mock_import(name, *args, **kwargs):
            if "tpins" in name or "slpps" in name or "gecsp" in name:
                raise ImportError("mocked failure")
            return real_import(name, *args, **kwargs)

        monkeypatch.setattr(builtins, "__import__", mock_import)
        r = _run_bf("tpins influence network slpps leverage discovery")
        assert isinstance(r, dict)
        assert r["stack"] == "BF"
        assert "network_influence_leverage_index" in r

    def test_nil_valid_on_stage_failure(self, monkeypatch):
        import builtins
        real_import = builtins.__import__

        def mock_import(name, *args, **kwargs):
            if "tpins" in name or "slpps" in name or "gecsp" in name:
                raise ImportError("forced failure")
            return real_import(name, *args, **kwargs)

        monkeypatch.setattr(builtins, "__import__", mock_import)
        r = _run_bf("nil score network influence leverage index tpins slpps")
        nil = r["network_influence_leverage_index"]
        assert 0.0 <= nil["nil_score"] <= 1.0
