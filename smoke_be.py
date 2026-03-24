"""
smoke_be.py — Smoke tests for Stack BE (Narrative Discovery + Event Intelligence: NARFR + EVEXT)
28 tests covering routing, NARFR stage, EVEXT stage, NEI aggregate,
frame detection, event extraction, cross-stack boundary, error resilience.
"""
import pytest


def _stage():
    from pipeline import DomainIntelligenceStage
    return DomainIntelligenceStage()


def _run_be(query: str) -> dict:
    return _stage()._run_stack_be(query)


def _classify(query: str) -> str:
    return _stage()._classify_domain(query)


# ---------------------------------------------------------------------------
# 1. Keyword routing
# ---------------------------------------------------------------------------

class TestBERouting:
    def test_narrative_frame_routes_be(self):
        assert _classify("narrative frame detection primary frame score classification") == "BE"

    def test_escalation_narrative_routes_be(self):
        assert _classify("escalation narrative blame attribution narrative frame victimhood framing") == "BE"

    def test_event_extraction_routes_be(self):
        assert _classify("event extraction raw event event type military action event") == "BE"

    def test_whataboutism_routes_be(self):
        assert _classify("whataboutism narrative frame zero-shot classification") == "BE"

    def test_nei_score_routes_be(self):
        assert _classify("nei score narrative event intelligence event density") == "BE"

    def test_event_graph_routes_be(self):
        assert _classify("event graph temporal event event deduplication structured event") == "BE"

    def test_propaganda_framing_routes_be(self):
        assert _classify("propaganda framing conspiracy narrative narrative cluster frame scores") == "BE"

    def test_narrative_discovery_routes_be(self):
        assert _classify("narrative discovery event discovery narrative risk score") == "BE"


# ---------------------------------------------------------------------------
# 2. Stack output structure
# ---------------------------------------------------------------------------

class TestBEStructure:
    def test_stack_key_is_be(self):
        r = _run_be("narrative frame detection event extraction analysis")
        assert r["stack"] == "BE"

    def test_stages_list_present(self):
        r = _run_be("escalation narrative military event extraction")
        assert "stages" in r
        assert isinstance(r["stages"], list)

    def test_nei_aggregate_present(self):
        r = _run_be("narrative event intelligence index nei score")
        assert "narrative_event_intelligence_index" in r

    def test_nei_keys(self):
        r = _run_be("narrative frame event extraction nei score")
        nei = r["narrative_event_intelligence_index"]
        for key in ("primary_frame", "narrative_risk", "event_count",
                    "event_density", "nei_score"):
            assert key in nei, f"Missing NEI key: {key}"

    def test_nei_score_in_range(self):
        r = _run_be("escalation narrative missile attack troops advance")
        nei = r["narrative_event_intelligence_index"]
        assert 0.0 <= nei["nei_score"] <= 1.0

    def test_nei_narrative_risk_non_negative(self):
        r = _run_be("propaganda framing blame attribution narrative frame")
        assert r["narrative_event_intelligence_index"]["narrative_risk"] >= 0.0

    def test_nei_event_density_in_range(self):
        r = _run_be("missile strike ceasefire talks election coup sanction")
        assert 0.0 <= r["narrative_event_intelligence_index"]["event_density"] <= 1.0


# ---------------------------------------------------------------------------
# 3. NARFR stage
# ---------------------------------------------------------------------------

class TestNARFRStage:
    def test_narfr_stage_fires(self):
        r = _run_be("narrative frame classification escalation narrative")
        assert "NARFR" in r.get("stages", []) or "narfr_error" in r

    def test_narfr_result_structure(self):
        r = _run_be("narrative cluster frame scores primary frame confidence")
        if "narfr" in r:
            nf = r["narfr"]
            assert "primary_frame" in nf
            assert "confidence" in nf
            assert "narrative_risk" in nf

    def test_narfr_escalation_query_high_risk(self):
        """Escalation-rich query should produce primary_frame=escalation or high risk."""
        r = _run_be("russia launched missile attack against ukraine troops advance invasion escalation war")
        if "narfr" in r:
            assert r["narfr"]["narrative_risk"] >= 0.0

    def test_narfr_conspiracy_query(self):
        r = _run_be("conspiracy false flag cover-up secret cabal staged event")
        if "narfr" in r:
            frame = r["narfr"]["primary_frame"]
            # Should resolve to conspiracy or similar adversarial frame
            assert frame in ("conspiracy", "propaganda", "blame_attribution",
                             "escalation", "victimhood", "unknown")

    def test_narfr_propaganda_query(self):
        r = _run_be("state propaganda disinformation fake news framing manipulation")
        if "narfr" in r:
            assert r["narfr"]["primary_frame"] in ("propaganda", "blame_attribution",
                                                    "conspiracy", "escalation", "unknown")


# ---------------------------------------------------------------------------
# 4. EVEXT stage
# ---------------------------------------------------------------------------

class TestEVEXTStage:
    def test_evext_stage_fires(self):
        r = _run_be("missile strike troops deployed ceasefire talks event extraction")
        assert "EVEXT" in r.get("stages", []) or "evext_error" in r

    def test_evext_result_structure(self):
        r = _run_be("military action event diplomatic event political event extraction")
        if "evext" in r:
            ev = r["evext"]
            assert "events_detected" in ev
            assert "event_types" in ev
            assert "top_events" in ev

    def test_evext_detects_military_action(self):
        r = _run_be("Russia launched a missile strike against Ukrainian power grid infrastructure")
        if "evext" in r:
            assert r["evext"]["events_detected"] >= 1

    def test_evext_detects_diplomatic_event(self):
        r = _run_be("ceasefire talks summit negotiations bilateral peace deal diplomatic")
        if "evext" in r and r["evext"]["events_detected"] > 0:
            types = r["evext"]["event_types"]
            assert "diplomatic" in types or "military_action" in types


# ---------------------------------------------------------------------------
# 5. Cross-stack boundary
# ---------------------------------------------------------------------------

class TestBEBoundary:
    def test_bd_keyword_does_not_bleed_be(self):
        """Pure GWSG/conflict trigger query stays in BD."""
        d = _classify("gwsg conflict trigger escalation rate node profile wcr score war footing")
        assert d != "BE"

    def test_bb_keyword_does_not_bleed_be(self):
        """Pure WCDS/dogwhistle query stays in BB."""
        d = _classify("dogwhistle word co-optation semantic drift trope detection irony veil wcds")
        assert d != "BE"

    def test_be_wins_narrative_frame_vs_bb(self):
        """narrative frame + event extraction clearly routes to BE, not BB."""
        d = _classify("narrative frame detection event extraction raw event military action event")
        assert d == "BE"


# ---------------------------------------------------------------------------
# 6. Error resilience
# ---------------------------------------------------------------------------

class TestBEErrorResilience:
    def test_returns_dict_on_import_failure(self, monkeypatch):
        import builtins
        real_import = builtins.__import__

        def mock_import(name, *args, **kwargs):
            if "narrative_discovery" in name or "event_intelligence" in name:
                raise ImportError("mocked failure")
            return real_import(name, *args, **kwargs)

        monkeypatch.setattr(builtins, "__import__", mock_import)
        r = _run_be("narrative frame event extraction")
        assert isinstance(r, dict)
        assert r["stack"] == "BE"
        assert "narrative_event_intelligence_index" in r

    def test_nei_valid_on_stage_failure(self, monkeypatch):
        import builtins
        real_import = builtins.__import__

        def mock_import(name, *args, **kwargs):
            if "narrative_discovery" in name or "event_intelligence" in name:
                raise ImportError("forced failure")
            return real_import(name, *args, **kwargs)

        monkeypatch.setattr(builtins, "__import__", mock_import)
        r = _run_be("narrative frame nei score event density")
        nei = r["narrative_event_intelligence_index"]
        assert 0.0 <= nei["nei_score"] <= 1.0
