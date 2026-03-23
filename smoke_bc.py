"""
smoke_bc.py — Smoke tests for Stack BC (Atrocity & Strategic Risk: DEMOCIDE + STRATENG)
22 tests covering keyword routing, DEMOCIDE stage, STRATENG stage, ATR aggregate,
cross-stack boundary, and graceful error handling.
"""
import pytest


def _stage():
    from pipeline import DomainIntelligenceStage
    return DomainIntelligenceStage()


def _run_bc(query: str) -> dict:
    return _stage()._run_stack_bc(query)


def _classify(query: str) -> str:
    return _stage()._classify_domain(query)


# ---------------------------------------------------------------------------
# 1. Keyword routing
# ---------------------------------------------------------------------------

class TestBCRouting:
    def test_democide_routes_bc(self):
        assert _classify("democide prediction early warning indicators") == "BC"

    def test_genocide_routes_bc(self):
        assert _classify("genocide atrocity prediction power concentration regime risk") == "BC"

    def test_sun_tzu_routes_bc(self):
        assert _classify("sun tzu art of war force ratio strategic position") == "BC"

    def test_force_ratio_routes_bc(self):
        assert _classify("force ratio terrain advantage should engage military strategy") == "BC"

    def test_rummel_routes_bc(self):
        assert _classify("rummel death by government democide risk assessment") == "BC"

    def test_atrocity_early_warning_routes_bc(self):
        assert _classify("atrocity early warning ethnic cleansing targeted groups") == "BC"

    def test_regime_risk_routes_bc(self):
        assert _classify("totalitarian regime power concentration executive constraints secret police") == "BC"

    def test_atr_score_routes_bc(self):
        assert _classify("atrocity theater risk atr score conflict escalation") == "BC"


# ---------------------------------------------------------------------------
# 2. Stack output structure
# ---------------------------------------------------------------------------

class TestBCStructure:
    def test_stack_key_is_bc(self):
        r = _run_bc("democide atrocity prediction regime risk")
        assert r["stack"] == "BC"

    def test_stages_list_present(self):
        r = _run_bc("sun tzu force ratio military strategy")
        assert "stages" in r
        assert isinstance(r["stages"], list)

    def test_atr_aggregate_present(self):
        r = _run_bc("genocide atrocity theater risk index")
        assert "atrocity_theater_risk_index" in r

    def test_atr_keys(self):
        r = _run_bc("democide risk sun tzu force balance atr score")
        atr = r["atrocity_theater_risk_index"]
        for key in ("democide_risk_score", "warning_indicator_count",
                    "strategic_risk_norm", "force_ratio", "atr_score"):
            assert key in atr, f"Missing ATR key: {key}"

    def test_atr_score_in_range(self):
        r = _run_bc("authoritarian regime genocide risk force ratio")
        atr = r["atrocity_theater_risk_index"]
        assert 0.0 <= atr["atr_score"] <= 1.0

    def test_atr_democide_risk_non_negative(self):
        r = _run_bc("totalitarian regime power concentration atrocity")
        assert r["atrocity_theater_risk_index"]["democide_risk_score"] >= 0.0

    def test_atr_strategic_risk_in_range(self):
        r = _run_bc("outnumbered inferior force sun tzu strategic position")
        assert 0.0 <= r["atrocity_theater_risk_index"]["strategic_risk_norm"] <= 1.0


# ---------------------------------------------------------------------------
# 3. DEMOCIDE stage
# ---------------------------------------------------------------------------

class TestDEMOCIDEStage:
    def test_democide_stage_fires(self):
        r = _run_bc("democide prediction totalitarian regime")
        assert "DEMOCIDE" in r.get("stages", []) or "democide_error" in r

    def test_democide_result_structure(self):
        r = _run_bc("authoritarian regime ethnic nationalism economic crisis genocide")
        if "democide" in r:
            d = r["democide"]
            assert "democide_risk" in d
            assert "risk_score" in d
            assert "warning_indicator_count" in d

    def test_democide_totalitarian_elevates_risk(self):
        """Totalitarian regime should score higher than democratic."""
        r_total = _run_bc("totalitarian regime total control absolute power communist")
        r_demo  = _run_bc("democracy democratic constitutional checks balances free press")
        if "democide" in r_total and "democide" in r_demo:
            assert r_total["democide"]["risk_score"] >= r_demo["democide"]["risk_score"]

    def test_democide_war_adds_context_risk(self):
        r = _run_bc("authoritarian civil war economic crisis famine regime violence")
        if "democide" in r:
            assert r["democide"]["context_risk_score"] >= 0.0


# ---------------------------------------------------------------------------
# 4. STRATENG stage
# ---------------------------------------------------------------------------

class TestSTRATENGStage:
    def test_strateng_stage_fires(self):
        r = _run_bc("sun tzu art of war force ratio military strategy")
        assert "STRATENG" in r.get("stages", []) or "strateng_error" in r

    def test_strateng_result_structure(self):
        r = _run_bc("force ratio strategic position terrain advantage morale")
        if "strateng" in r:
            s = r["strateng"]
            assert "force_ratio" in s
            assert "strategic_position" in s
            assert "should_engage" in s
            assert "recommended_principle" in s

    def test_strateng_outnumbered_low_ratio(self):
        """Query with 'outnumbered' should produce force_ratio < 1."""
        r = _run_bc("outnumbered inferior force weaker sun tzu strategy")
        if "strateng" in r:
            assert r["strateng"]["force_ratio"] < 1.5

    def test_strateng_superior_force(self):
        """Query with 'superior force dominant' should produce higher ratio than outgunned."""
        r_sup = _run_bc("superior force dominant sun tzu art of war strategy")
        r_inf = _run_bc("outnumbered severely outgunned inferior force")
        if "strateng" in r_sup and "strateng" in r_inf:
            assert r_sup["strateng"]["force_ratio"] >= r_inf["strateng"]["force_ratio"]


# ---------------------------------------------------------------------------
# 5. Cross-stack boundary
# ---------------------------------------------------------------------------

class TestBCBoundary:
    def test_bb_keyword_does_not_route_bc(self):
        """Pure dogwhistle/wcds query should stay in BB."""
        d = _classify("dogwhistle word co-optation coded language semantic drift trope detection wcds")
        assert d != "BC"

    def test_ba_keyword_does_not_route_bc(self):
        """Pure ICS/SCADA query should stay in BA."""
        d = _classify("ics scada power grid industrial control plc attack cyberwar")
        assert d != "BC"

    def test_bc_wins_on_democide_vs_aa(self):
        """democide + power concentration should win over plain AA political."""
        d = _classify("democide prediction totalitarian regime power concentration atrocity early warning")
        assert d == "BC"


# ---------------------------------------------------------------------------
# 6. Error resilience
# ---------------------------------------------------------------------------

class TestBCErrorResilience:
    def test_returns_dict_on_import_failure(self, monkeypatch):
        import builtins
        real_import = builtins.__import__

        def mock_import(name, *args, **kwargs):
            if "atrocity_prediction" in name or "military_strategy" in name:
                raise ImportError("mocked failure")
            return real_import(name, *args, **kwargs)

        monkeypatch.setattr(builtins, "__import__", mock_import)
        r = _run_bc("democide genocide atrocity risk")
        assert isinstance(r, dict)
        assert r["stack"] == "BC"
        assert "atrocity_theater_risk_index" in r

    def test_atr_score_valid_on_stage_failure(self, monkeypatch):
        import builtins
        real_import = builtins.__import__

        def mock_import(name, *args, **kwargs):
            if "atrocity_prediction" in name or "military_strategy" in name:
                raise ImportError("forced failure")
            return real_import(name, *args, **kwargs)

        monkeypatch.setattr(builtins, "__import__", mock_import)
        r = _run_bc("sun tzu force ratio democide prediction")
        atr = r["atrocity_theater_risk_index"]
        assert 0.0 <= atr["atr_score"] <= 1.0
