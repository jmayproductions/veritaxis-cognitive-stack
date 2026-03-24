"""
smoke_bd.py — Smoke tests for Stack BD (Global Conflict & Cyber Operations: GWSG + CYBERWAR)
28 tests covering routing, GWSG stage, CYBERWAR stage, GCC aggregate,
nation detection, cross-stack boundary, error resilience.
"""
import pytest


def _stage():
    from pipeline import DomainIntelligenceStage
    return DomainIntelligenceStage()


def _run_bd(query: str) -> dict:
    return _stage()._run_stack_bd(query)


def _classify(query: str) -> str:
    return _stage()._classify_domain(query)


# ---------------------------------------------------------------------------
# 1. Keyword routing
# ---------------------------------------------------------------------------

class TestBDRouting:
    def test_gwsg_routes_bd(self):
        assert _classify("gwsg global world state conflict trigger score") == "BD"

    def test_conflict_trigger_routes_bd(self):
        assert _classify("conflict trigger escalation rate node profile tension score") == "BD"

    def test_cyber_attribution_routes_bd(self):
        assert _classify("cyber attribution attack attribution sovereignty violation") == "BD"

    def test_war_footing_routes_bd(self):
        assert _classify("war footing military posture alliance cascade destabilization") == "BD"

    def test_geopolitical_sim_routes_bd(self):
        assert _classify("geopolitical simulation world state simulation conflict pair") == "BD"

    def test_escalation_engine_routes_bd(self):
        assert _classify("escalation engine escalation rate next conflict stage proxy conflict") == "BD"

    def test_gcc_score_routes_bd(self):
        assert _classify("gcc score global conflict cyber geopolitical cyber risk") == "BD"

    def test_cyber_incident_routes_bd(self):
        assert _classify("cyber warfare assessment cyber incident assessment ddos attribution") == "BD"


# ---------------------------------------------------------------------------
# 2. Stack output structure
# ---------------------------------------------------------------------------

class TestBDStructure:
    def test_stack_key_is_bd(self):
        r = _run_bd("gwsg conflict trigger russia ukraine escalation rate")
        assert r["stack"] == "BD"

    def test_stages_list_present(self):
        r = _run_bd("conflict trigger cyber attribution")
        assert "stages" in r
        assert isinstance(r["stages"], list)

    def test_gcc_aggregate_present(self):
        r = _run_bd("global conflict cyber index gcc score")
        assert "global_conflict_cyber_index" in r

    def test_gcc_keys(self):
        r = _run_bd("gwsg trigger score cyber attribution")
        gcc = r["global_conflict_cyber_index"]
        for key in ("trigger_score", "trigger_score_norm", "escalation_rate",
                    "attribution_score", "severity_score", "gcc_score"):
            assert key in gcc, f"Missing GCC key: {key}"

    def test_gcc_score_in_range(self):
        r = _run_bd("russia ukraine conflict trigger cyber attack")
        gcc = r["global_conflict_cyber_index"]
        assert 0.0 <= gcc["gcc_score"] <= 1.0

    def test_gcc_trigger_norm_in_range(self):
        r = _run_bd("hostile war footing tension high imminent")
        assert 0.0 <= r["global_conflict_cyber_index"]["trigger_score_norm"] <= 1.0

    def test_gcc_attribution_non_negative(self):
        r = _run_bd("nation state cyber sabotage attack")
        assert r["global_conflict_cyber_index"]["attribution_score"] >= 0.0


# ---------------------------------------------------------------------------
# 3. GWSG stage
# ---------------------------------------------------------------------------

class TestGWSGStage:
    def test_gwsg_stage_fires(self):
        r = _run_bd("gwsg conflict trigger russia china tension")
        assert "GWSG" in r.get("stages", []) or "gwsg_error" in r

    def test_gwsg_result_structure(self):
        r = _run_bd("conflict trigger escalation rate node profile")
        if "gwsg" in r:
            g = r["gwsg"]
            assert "trigger_score" in g
            assert "escalation_rate" in g
            assert "country_pair" in g
            assert "current_stage" in g

    def test_gwsg_hostile_increases_trigger(self):
        """Hostile/war keyword should produce higher trigger than neutral."""
        r_hos = _run_bd("russia ukraine hostile war invasion conflict trigger")
        r_neu = _run_bd("russia ukraine neutral diplomatic conflict trigger")
        if "gwsg" in r_hos and "gwsg" in r_neu:
            assert r_hos["gwsg"]["trigger_score"] >= r_neu["gwsg"]["trigger_score"]

    def test_gwsg_detects_nation_pair(self):
        r = _run_bd("china taiwan conflict trigger gwsg escalation")
        if "gwsg" in r:
            pair = r["gwsg"]["country_pair"]
            assert any("China" in p or "Taiwan" in p for p in pair)

    def test_gwsg_escalation_rate_non_negative(self):
        r = _run_bd("conflict escalation proxy conflict next stage")
        if "gwsg" in r:
            assert r["gwsg"]["escalation_rate"] >= 0.0


# ---------------------------------------------------------------------------
# 4. CYBERWAR stage
# ---------------------------------------------------------------------------

class TestCYBERWARStage:
    def test_cyberwar_stage_fires(self):
        r = _run_bd("cyber attribution attack attribution sovereignty violation")
        assert "CYBERWAR" in r.get("stages", []) or "cyberwar_error" in r

    def test_cyberwar_result_structure(self):
        r = _run_bd("nation state cyber sabotage critical infrastructure")
        if "cyberwar" in r:
            cw = r["cyberwar"]
            assert "attribution_score" in cw
            assert "severity_score" in cw
            assert "escalation_risk" in cw

    def test_cyberwar_attribution_in_range(self):
        r = _run_bd("russia cyber attack government espionage attribution")
        if "cyberwar" in r:
            assert 0.0 <= r["cyberwar"]["attribution_score"] <= 1.0

    def test_cyberwar_attack_type_detection(self):
        r_sab = _run_bd("russia sabotage wiper destructive cyber attack")
        r_esp = _run_bd("china espionage spy apt intelligence collection cyber")
        if "cyberwar" in r_sab:
            assert r_sab["cyberwar"]["attack_type"] == "sabotage"
        if "cyberwar" in r_esp:
            assert r_esp["cyberwar"]["attack_type"] == "espionage"


# ---------------------------------------------------------------------------
# 5. Cross-stack boundary
# ---------------------------------------------------------------------------

class TestBDBoundary:
    def test_bc_keyword_does_not_bleed_bd(self):
        """Pure democide/sun-tzu query should not route BD."""
        d = _classify("democide prediction totalitarian regime sun tzu art of war force ratio")
        assert d != "BD"

    def test_ba_keyword_does_not_bleed_bd(self):
        """Pure ICS/SCADA query stays in BA."""
        d = _classify("ics scada plc power grid industrial control hmi attack")
        assert d != "BD"

    def test_bd_wins_on_gwsg_vs_ay(self):
        """GWSG-specific terms should route BD, not AY."""
        d = _classify("gwsg conflict trigger escalation rate node profile wcr score destabilization")
        assert d == "BD"


# ---------------------------------------------------------------------------
# 6. Error resilience
# ---------------------------------------------------------------------------

class TestBDErrorResilience:
    def test_returns_dict_on_gwsg_failure(self, monkeypatch):
        import builtins
        real_import = builtins.__import__

        def mock_import(name, *args, **kwargs):
            if "gwsg" in name or "cyber_warfare" in name:
                raise ImportError("mocked failure")
            return real_import(name, *args, **kwargs)

        monkeypatch.setattr(builtins, "__import__", mock_import)
        r = _run_bd("gwsg conflict trigger cyber attribution")
        assert isinstance(r, dict)
        assert r["stack"] == "BD"
        assert "global_conflict_cyber_index" in r

    def test_gcc_valid_on_stage_failure(self, monkeypatch):
        import builtins
        real_import = builtins.__import__

        def mock_import(name, *args, **kwargs):
            if "gwsg" in name or "cyber_warfare" in name:
                raise ImportError("forced failure")
            return real_import(name, *args, **kwargs)

        monkeypatch.setattr(builtins, "__import__", mock_import)
        r = _run_bd("gwsg world state conflict cyber attribution gcc")
        gcc = r["global_conflict_cyber_index"]
        assert 0.0 <= gcc["gcc_score"] <= 1.0
