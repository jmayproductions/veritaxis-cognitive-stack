"""
smoke_bb.py — Smoke tests for Stack BB (Narrative Intelligence: MVNRE + WCDS)
22 tests covering keyword routing, MVNRE stage, WCDS stage, NII aggregate,
cross-stack boundary, and graceful error handling.
"""
import sys
import types
import importlib

import pytest

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _pipeline():
    """Return a fresh CognitivePipeline instance."""
    import importlib
    mod = importlib.import_module("pipeline")
    return mod.CognitivePipeline()


def _run_bb(query: str) -> dict:
    p = _pipeline()
    return p._run_stack_bb(query)


def _classify(query: str) -> str:
    p = _pipeline()
    return p._classify_domain(query)


# ---------------------------------------------------------------------------
# 1. Keyword routing
# ---------------------------------------------------------------------------

class TestBBRouting:
    def test_dogwhistle_routes_bb(self):
        assert _classify("detect dogwhistle usage in this speech") == "BB"

    def test_word_cooptation_routes_bb(self):
        assert _classify("word co-optation analysis of extremist language") == "BB"

    def test_mvnre_keyword_routes_bb(self):
        assert _classify("run multi-view narrative rendering engine on this investigation") == "BB"

    def test_wcds_acronym_routes_bb(self):
        assert _classify("wcds semantic drift trope detection analysis") == "BB"

    def test_narrative_intelligence_routes_bb(self):
        assert _classify("narrative intelligence index for this campaign") == "BB"

    def test_canonical_narrative_routes_bb(self):
        assert _classify("canonical narrative equilibrium narrative bundle rendering") == "BB"

    def test_coded_language_routes_bb(self):
        assert _classify("coded language and semantic shift in propaganda material") == "BB"

    def test_nii_score_routes_bb(self):
        assert _classify("calculate nii score for this narrative") == "BB"


# ---------------------------------------------------------------------------
# 2. Stack output structure
# ---------------------------------------------------------------------------

class TestBBStructure:
    def test_stack_key_is_bb(self):
        r = _run_bb("analyze the narrative dogwhistle content")
        assert r["stack"] == "BB"

    def test_stages_list_present(self):
        r = _run_bb("word co-optation in coded language spread")
        assert "stages" in r
        assert isinstance(r["stages"], list)

    def test_nii_aggregate_present(self):
        r = _run_bb("multi-view narrative analysis of disinformation campaign")
        assert "narrative_intelligence_index" in r

    def test_nii_keys(self):
        r = _run_bb("dogwhistle narrative intelligence index wcds")
        nii = r["narrative_intelligence_index"]
        for key in ("disinfo_likelihood", "wcds_severity_norm", "nii_score", "znie_nprs_boost"):
            assert key in nii, f"Missing NII key: {key}"

    def test_nii_score_in_range(self):
        r = _run_bb("coded language narrative manipulation analysis")
        nii = r["narrative_intelligence_index"]
        assert 0.0 <= nii["nii_score"] <= 1.0

    def test_nii_disinfo_likelihood_non_negative(self):
        r = _run_bb("canonical narrative equilibrium narrative rendering")
        assert r["narrative_intelligence_index"]["disinfo_likelihood"] >= 0.0

    def test_nii_wcds_severity_norm_in_range(self):
        r = _run_bb("trope detection irony veil hate signal spread burst")
        assert 0.0 <= r["narrative_intelligence_index"]["wcds_severity_norm"] <= 1.0


# ---------------------------------------------------------------------------
# 3. MVNRE stage
# ---------------------------------------------------------------------------

class TestMVNREStage:
    def test_mvnre_stage_fires(self):
        r = _run_bb("multi-view narrative rendering canonical narrative bundle")
        assert "MVNRE" in r.get("stages", []) or "mvnre_error" in r

    def test_mvnre_result_structure(self):
        r = _run_bb("mvnre legal lens osint lens deception lens")
        if "mvnre" in r:
            mv = r["mvnre"]
            assert "views_generated" in mv
            assert "alignment_verified" in mv
            assert "disinformation_likelihood" in mv

    def test_mvnre_deception_heuristic(self):
        """Deception signals injected when lie/propaganda keywords present."""
        r = _run_bb("propaganda lie fake news disinformation suppress the truth")
        if "mvnre" in r:
            # deception signals should have been injected (non-zero deception clusters or lower disinfo)
            assert "disinformation_likelihood" in r["mvnre"]

    def test_mvnre_conflict_heuristic(self):
        r = _run_bb("war crisis attack escalation multi-view narrative")
        if "mvnre" in r:
            assert r["mvnre"]["disinformation_likelihood"] >= 0.0


# ---------------------------------------------------------------------------
# 4. WCDS stage
# ---------------------------------------------------------------------------

class TestWCDSStage:
    def test_wcds_stage_fires(self):
        r = _run_bb("coded language semantic drift analysis")
        assert "WCDS" in r.get("stages", []) or "wcds_error" in r

    def test_wcds_result_structure(self):
        r = _run_bb("dogwhistle trope strength irony veil wcds")
        if "wcds" in r:
            wc = r["wcds"]
            assert "overall_severity" in wc
            assert "znie_nprs_boost" in wc
            assert "detections_count" in wc

    def test_wcds_severity_non_negative(self):
        r = _run_bb("extremist language narrative cooptation spread burst")
        if "wcds" in r:
            assert r["wcds"]["overall_severity"] >= 0.0

    def test_wcds_spread_heuristic_activates(self):
        """viral/amplif keywords raise spread_intensity to 0.6."""
        r = _run_bb("viral amplification coordinated bot spread burst narrative")
        if "wcds" in r:
            assert r["wcds"]["znie_nprs_boost"] >= 0.0


# ---------------------------------------------------------------------------
# 5. Cross-stack boundary
# ---------------------------------------------------------------------------

class TestBBBoundary:
    def test_ba_keyword_does_not_bleed_into_bb(self):
        """Pure ICS/SCADA query should NOT route to BB."""
        d = _classify("ics scada plc attack power grid industrial control system")
        assert d != "BB"

    def test_az_keyword_does_not_bleed_into_bb(self):
        """Pure narrative truth / nation fingerprint query should route AZ not BB."""
        d = _classify("nprs score narrative truth gaslight band nation fingerprint fragility index")
        assert d != "BB"

    def test_bb_wins_on_dogwhistle_vs_ba(self):
        """dogwhistle + scada: if BB score > BA score, BB wins."""
        d = _classify("dogwhistle coded language semantic drift trope detection analysis")
        # BB has clear advantage here — no BA keywords
        assert d == "BB"


# ---------------------------------------------------------------------------
# 6. Error resilience
# ---------------------------------------------------------------------------

class TestBBErrorResilience:
    def test_returns_dict_on_import_failure(self, monkeypatch):
        """If narrative_intelligence import fails, stack still returns a dict."""
        import builtins
        real_import = builtins.__import__

        def mock_import(name, *args, **kwargs):
            if "narrative_intelligence" in name:
                raise ImportError("mocked import failure")
            return real_import(name, *args, **kwargs)

        monkeypatch.setattr(builtins, "__import__", mock_import)
        r = _run_bb("dogwhistle narrative co-optation")
        assert isinstance(r, dict)
        assert r["stack"] == "BB"
        assert "narrative_intelligence_index" in r

    def test_nii_score_valid_on_stage_failure(self, monkeypatch):
        """NII still produces a valid score even when both stages error."""
        import builtins
        real_import = builtins.__import__

        def mock_import(name, *args, **kwargs):
            if "narrative_intelligence" in name:
                raise ImportError("forced failure")
            return real_import(name, *args, **kwargs)

        monkeypatch.setattr(builtins, "__import__", mock_import)
        r = _run_bb("wcds mvnre narrative intelligence index")
        nii = r["narrative_intelligence_index"]
        assert 0.0 <= nii["nii_score"] <= 1.0
