"""
Tests for ZNIE → Politigon Signal Bridge.
Run: py -3.11 -m pytest layer_2_intelligence/politigon/tests/test_znie_bridge.py -v
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from dataclasses import dataclass
from layer_2_intelligence.politigon.znie_bridge import ZNIEBridge, ZNIEDerivedSignals
from layer_2_intelligence.politigon.corruption_engine import (
    CCHISignals, LPRSignals, VMMSignals, PLSISignals, SVSSSignals,
    CorruptionEngine,
)


# ── Minimal ScoreVector stub ──────────────────────────────────────────────────

@dataclass
class FakeScoreVector:
    nprs: float = 0.0
    std: float = 0.0
    cold: float = 0.0
    ndpq: float = 0.0
    esa: float = 0.0
    confidence: float = 0.8
    source_count: int = 3


bridge = ZNIEBridge()


class TestScaling:
    def test_scale_identity(self):
        assert bridge._scale(50, 0, 100, 0, 100) == 50.0

    def test_scale_to_half_range(self):
        assert bridge._scale(100, 0, 100, 0, 50) == 50.0

    def test_scale_clamps_low(self):
        assert bridge._scale(-10, 0, 100, 0, 100) == 0.0

    def test_scale_clamps_high(self):
        assert bridge._scale(200, 0, 100, 0, 100) == 100.0

    def test_scale_zero_input_range(self):
        # Should return out_min without dividing by zero
        result = bridge._scale(50, 100, 100, 0, 10)
        assert result == 0.0


class TestToPolitigonSignals:
    def test_returns_derived_signals_type(self):
        sv = FakeScoreVector()
        result = bridge.to_politigon_signals(sv)
        assert isinstance(result, ZNIEDerivedSignals)

    def test_zero_vector_all_zero(self):
        sv = FakeScoreVector(nprs=0, std=0, cold=0, ndpq=0, esa=0)
        result = bridge.to_politigon_signals(sv)
        assert result.cchi.donor_vote_alignment_pct == 0.0
        assert result.plsi.promise_gap_pct == 0.0
        assert result.svss.vote_post_mismatch_pct == 0.0

    def test_high_nprs_raises_vmm_and_svss(self):
        sv_high = FakeScoreVector(nprs=90)
        sv_low  = FakeScoreVector(nprs=10)
        high = bridge.to_politigon_signals(sv_high)
        low  = bridge.to_politigon_signals(sv_low)
        assert high.vmm.divisive_terms_per_month > low.vmm.divisive_terms_per_month
        assert high.svss.vote_post_mismatch_pct > low.svss.vote_post_mismatch_pct

    def test_high_std_raises_plsi(self):
        sv_high = FakeScoreVector(std=80, cold=70)
        sv_low  = FakeScoreVector(std=10, cold=5)
        high = bridge.to_politigon_signals(sv_high)
        low  = bridge.to_politigon_signals(sv_low)
        # STD → promise_gap_pct; COLD → committee_inactivity_pct
        assert high.plsi.promise_gap_pct > low.plsi.promise_gap_pct
        assert high.plsi.committee_inactivity_pct > low.plsi.committee_inactivity_pct

    def test_high_ndpq_raises_cchi_alignment(self):
        sv_high = FakeScoreVector(ndpq=90)
        sv_low  = FakeScoreVector(ndpq=10)
        high = bridge.to_politigon_signals(sv_high)
        low  = bridge.to_politigon_signals(sv_low)
        assert high.cchi.donor_vote_alignment_pct > low.cchi.donor_vote_alignment_pct

    def test_high_esa_raises_lpr_bill_success(self):
        sv_high = FakeScoreVector(esa=90)
        sv_low  = FakeScoreVector(esa=10)
        high = bridge.to_politigon_signals(sv_high)
        low  = bridge.to_politigon_signals(sv_low)
        assert high.lpr.bill_success_rate > low.lpr.bill_success_rate

    def test_confidence_preserved(self):
        sv = FakeScoreVector(confidence=0.95)
        result = bridge.to_politigon_signals(sv)
        assert result.znie_confidence == 0.95

    def test_all_signal_fields_non_negative(self):
        sv = FakeScoreVector(nprs=75, std=60, cold=50, ndpq=80, esa=40)
        result = bridge.to_politigon_signals(sv)
        for field_val in [
            result.cchi.donor_vote_alignment_pct,
            result.cchi.fundraising_time_pct,
            result.lpr.bill_success_rate,
            result.pvi.vote_mismatch_pct,
            result.vmm.divisive_terms_per_month,
            result.vmm.polarizing_engagement,
            result.vmm.promise_gap_pct,
            result.gfs.disclosure_gap_pct,
            result.plsi.promise_gap_pct,
            result.plsi.committee_inactivity_pct,
            result.plsi.donor_correlation_pct,
            result.plsi.trust_gap_pct,
            result.svss.vote_post_mismatch_pct,
            result.svss.hashtag_engagement,
        ]:
            assert field_val >= 0.0, f"Negative signal: {field_val}"


class TestMerge:
    def test_zero_domain_keeps_znie(self):
        sv = FakeScoreVector(nprs=70, std=60)
        znie_sig = bridge.to_politigon_signals(sv)
        merged = bridge.merge(znie_sig)  # no domain signals
        assert merged.plsi.promise_gap_pct == znie_sig.plsi.promise_gap_pct

    def test_domain_overrides_at_weight_zero(self):
        sv = FakeScoreVector(std=80)
        znie_sig = bridge.to_politigon_signals(sv)
        domain_plsi = PLSISignals(promise_gap_pct=10.0)
        merged = bridge.merge(znie_sig, plsi=domain_plsi, znie_weight=0.0)
        assert merged.plsi.promise_gap_pct == 10.0

    def test_znie_dominates_at_weight_one(self):
        sv = FakeScoreVector(std=80)
        znie_sig = bridge.to_politigon_signals(sv)
        znie_val = znie_sig.plsi.promise_gap_pct
        domain_plsi = PLSISignals(promise_gap_pct=20.0)
        merged = bridge.merge(znie_sig, plsi=domain_plsi, znie_weight=1.0)
        assert merged.plsi.promise_gap_pct == znie_val

    def test_blend_is_weighted_average(self):
        sv = FakeScoreVector(std=80)
        znie_sig = bridge.to_politigon_signals(sv)
        znie_val = znie_sig.plsi.promise_gap_pct
        domain_val = 20.0
        domain_plsi = PLSISignals(promise_gap_pct=domain_val)
        w = 0.6
        merged = bridge.merge(znie_sig, plsi=domain_plsi, znie_weight=w)
        expected = round(w * znie_val + (1 - w) * domain_val, 2)
        assert merged.plsi.promise_gap_pct == expected

    def test_integer_fields_from_domain(self):
        sv = FakeScoreVector()
        znie_sig = bridge.to_politigon_signals(sv)
        domain_cchi = CCHISignals(vote_flips=7, scandal_count=2)
        merged = bridge.merge(znie_sig, cchi=domain_cchi)
        assert merged.cchi.vote_flips == 7
        assert merged.cchi.scandal_count == 2


class TestEndToEnd:
    def test_znie_scores_produce_valid_politigon_card(self):
        """Full pipeline: ZNIE → Bridge → CorruptionEngine → PolitigonCard."""
        sv = FakeScoreVector(nprs=65, std=55, cold=40, ndpq=70, esa=60)
        derived = bridge.to_politigon_signals(sv)

        card = CorruptionEngine().compute(
            politician_name="Test Subject",
            party="D",
            state="NY",
            cchi_signals=derived.cchi,
            lpr_signals=derived.lpr,
            pvi_signals=derived.pvi,
            vmm_signals=derived.vmm,
            gfs_signals=derived.gfs,
            plsi_signals=derived.plsi,
            svss_signals=derived.svss,
        )
        assert 0 <= card.composite_corruption <= 10
        assert card.politician_name == "Test Subject"

    def test_high_znie_produces_higher_corruption(self):
        """High ZNIE scores should produce a higher corruption card than low scores."""
        def make_card(nprs, std, ndpq):
            sv = FakeScoreVector(nprs=nprs, std=std, ndpq=ndpq)
            derived = bridge.to_politigon_signals(sv)
            return CorruptionEngine().compute(
                "X", "R", "TX",
                derived.cchi, derived.lpr, derived.pvi,
                derived.vmm, derived.gfs, derived.plsi, derived.svss,
            )

        high = make_card(90, 85, 88)
        low  = make_card(10, 10, 10)
        assert high.composite_corruption > low.composite_corruption


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
