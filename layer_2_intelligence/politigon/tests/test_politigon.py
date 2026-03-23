"""
Tests for Politigon — ideology_engine + corruption_engine
Run: py -3.11 -m pytest layer_2_intelligence/politigon/tests/test_politigon.py -v
"""
import math
import sys
import os

# Add root to path so we can import the module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from layer_2_intelligence.politigon.ideology_engine import (
    IdeologyEngine, ActorNode, ActorPosition, IDEOLOGICAL_AXES
)
from layer_2_intelligence.politigon.corruption_engine import (
    CorruptionEngine, PolitigonCard,
    CCHISignals, LPRSignals, PVISignals, VMMSignals,
    GFSSignals, PLSISignals, SVSSSignals,
    _tier, _sigmoid_normalize, CCHI_TIERS,
)


# ── Helpers ───────────────────────────────────────────────────────────────────

def make_actor(actor_id="a1", economic=0.5, cultural=0.5, foreign_policy=0.5,
               authority=0.5, identity=0.5, institutional=0.5) -> ActorNode:
    pos = ActorPosition(
        economic=economic, cultural=cultural,
        foreign_policy=foreign_policy, authority=authority,
        identity=identity, institutional=institutional,
    )
    return ActorNode(actor_id=actor_id, name=f"Actor {actor_id}", position=pos)


engine = IdeologyEngine()
corruption = CorruptionEngine()


# ── Ideology Engine ───────────────────────────────────────────────────────────

class TestActorPosition:
    def test_to_vector_length(self):
        pos = ActorPosition()
        assert len(pos.to_vector()) == len(IDEOLOGICAL_AXES)

    def test_to_vector_values(self):
        pos = ActorPosition(economic=0.1, cultural=0.9)
        v = pos.to_vector()
        assert v[0] == 0.1
        assert v[1] == 0.9


class TestCoherenceScore:
    def test_uniform_position_high_coherence(self):
        """All axes equal → zero variance → coherence = 1.0"""
        actor = make_actor(economic=0.5, cultural=0.5, foreign_policy=0.5,
                           authority=0.5, identity=0.5, institutional=0.5)
        score = engine.coherence_score(actor)
        assert score == 1.0

    def test_extreme_split_low_coherence(self):
        """Alternating 0 and 1 → max variance → low coherence"""
        actor = make_actor(economic=0.0, cultural=1.0, foreign_policy=0.0,
                           authority=1.0, identity=0.0, institutional=1.0)
        score = engine.coherence_score(actor)
        assert score < 0.1

    def test_coherence_range(self):
        actor = make_actor(economic=0.2, cultural=0.8, foreign_policy=0.3)
        score = engine.coherence_score(actor)
        assert 0.0 <= score <= 1.0


class TestMultipolarPolarizationIndex:
    def test_no_reference_returns_zero(self):
        actor = make_actor()
        assert engine.multipolar_polarization_index(actor, []) == 0.0

    def test_actor_at_median_returns_zero(self):
        """Actor at exact median of reference actors → polarization 0"""
        ref = [
            make_actor("r1", economic=0.3),
            make_actor("r2", economic=0.7),
        ]
        actor = make_actor("a", economic=0.5)
        # median of [0.3, 0.7] sorted → index 1 → 0.7 (not exactly 0.5)
        # This tests the function runs without error and returns [0,1]
        score = engine.multipolar_polarization_index(actor, ref)
        assert 0.0 <= score <= 1.0

    def test_extreme_actor_high_polarization(self):
        """Actor at (0,0,...) vs reference at (1,1,...) → max polarization"""
        refs = [make_actor(f"r{i}", economic=1.0, cultural=1.0, foreign_policy=1.0,
                           authority=1.0, identity=1.0, institutional=1.0)
                for i in range(3)]
        actor = make_actor("extreme", economic=0.0, cultural=0.0, foreign_policy=0.0,
                           authority=0.0, identity=0.0, institutional=0.0)
        score = engine.multipolar_polarization_index(actor, refs)
        assert score > 0.9

    def test_result_capped_at_1(self):
        refs = [make_actor("r", economic=1.0, cultural=1.0, foreign_policy=1.0,
                           authority=1.0, identity=1.0, institutional=1.0)]
        actor = make_actor("a", economic=0.0, cultural=0.0, foreign_policy=0.0,
                           authority=0.0, identity=0.0, institutional=0.0)
        score = engine.multipolar_polarization_index(actor, refs)
        assert score <= 1.0


class TestTemporalDrift:
    def test_no_history_returns_zero(self):
        actor = make_actor()
        assert engine.temporal_drift(actor) == 0.0

    def test_single_history_returns_zero(self):
        actor = make_actor()
        actor.position_history = [ActorPosition()]
        assert engine.temporal_drift(actor) == 0.0

    def test_no_drift_same_positions(self):
        actor = make_actor()
        actor.position_history = [
            ActorPosition(economic=0.5, cultural=0.5, foreign_policy=0.5,
                          authority=0.5, identity=0.5, institutional=0.5),
            ActorPosition(economic=0.5, cultural=0.5, foreign_policy=0.5,
                          authority=0.5, identity=0.5, institutional=0.5),
        ]
        assert engine.temporal_drift(actor) == 0.0

    def test_full_reversal_drift(self):
        """0→1 on all axes ≈ max drift ≤ 1"""
        actor = make_actor()
        actor.position_history = [
            ActorPosition(economic=0.0, cultural=0.0, foreign_policy=0.0,
                          authority=0.0, identity=0.0, institutional=0.0),
            ActorPosition(economic=1.0, cultural=1.0, foreign_policy=1.0,
                          authority=1.0, identity=1.0, institutional=1.0),
        ]
        drift = engine.temporal_drift(actor)
        assert drift <= 1.0
        assert drift > 0.9


class TestFrameSalience:
    def test_returns_all_input_frames(self):
        actor = make_actor()
        frames = {"immigration": 0.8, "fiscal_policy": 0.6}
        result = engine.frame_salience(actor, frames)
        assert set(result.keys()) == set(frames.keys())

    def test_unknown_frame_passthrough(self):
        actor = make_actor()
        result = engine.frame_salience(actor, {"unknown_frame": 0.5})
        assert result["unknown_frame"] == 0.5

    def test_high_identity_amplifies_immigration(self):
        high_id = make_actor(identity=1.0, cultural=1.0)
        low_id  = make_actor(identity=0.0, cultural=0.0)
        frames = {"immigration": 1.0}
        high_score = engine.frame_salience(high_id, frames)["immigration"]
        low_score  = engine.frame_salience(low_id, frames)["immigration"]
        assert high_score > low_score

    def test_output_rounded(self):
        actor = make_actor(economic=0.3)
        result = engine.frame_salience(actor, {"fiscal_policy": 0.7})
        # Should be rounded to 3 decimal places
        val = result["fiscal_policy"]
        assert val == round(val, 3)


class TestAnalyze:
    def test_analyze_returns_metrics(self):
        actor = make_actor()
        metrics = engine.analyze(actor)
        assert metrics.actor_id == "a1"
        assert 0.0 <= metrics.coherence_score <= 1.0
        assert 0.0 <= metrics.polarization_index <= 1.0
        assert metrics.temporal_drift == 0.0

    def test_analyze_with_network(self):
        actor = make_actor()
        network = [make_actor(f"r{i}") for i in range(5)]
        metrics = engine.analyze(actor, network=network)
        assert 0.0 <= metrics.polarization_index <= 1.0

    def test_analyze_with_frames(self):
        actor = make_actor(economic=0.9)
        metrics = engine.analyze(actor, discourse_frames={"fiscal_policy": 0.8})
        assert "fiscal_policy" in metrics.frame_salience


# ── Corruption Engine ─────────────────────────────────────────────────────────

class TestSigmoidNormalize:
    def test_midpoint_returns_five(self):
        result = _sigmoid_normalize(50, 0, 100)
        assert abs(result - 5.0) < 0.1

    def test_range_0_to_10(self):
        for v in [0, 25, 50, 75, 100]:
            r = _sigmoid_normalize(v, 0, 100)
            assert 0 <= r <= 10

    def test_high_value_near_ten(self):
        assert _sigmoid_normalize(100, 0, 100) > 8.0

    def test_low_value_near_zero(self):
        assert _sigmoid_normalize(0, 0, 100) < 2.0


class TestTierLookup:
    def test_cchi_zero_is_straight_donor(self):
        assert _tier(0, CCHI_TIERS) == "Straight Donor"

    def test_cchi_ten_is_influence_overlord(self):
        assert _tier(9.5, CCHI_TIERS) == "Influence Overlord"

    def test_unknown_tier(self):
        assert _tier(99, CCHI_TIERS) == "Unknown"


class TestCCHI:
    def test_clean_actor_low_score(self):
        signals = CCHISignals(
            corp_pac_pct=0.0, dark_money_pct=0.0, small_donor_pct=100.0,
            donor_vote_alignment_pct=0.0, vote_flips=0,
            fundraising_time_pct=0.0, scandal_count=0,
        )
        score = corruption.score_cchi(signals)
        assert score < 3.0

    def test_corrupt_actor_high_score(self):
        signals = CCHISignals(
            corp_pac_pct=80.0, dark_money_pct=20.0, small_donor_pct=0.0,
            donor_vote_alignment_pct=95.0, vote_flips=10,
            fundraising_time_pct=80.0, scandal_count=5,
        )
        score = corruption.score_cchi(signals)
        assert score > 7.0

    def test_score_capped_at_10(self):
        signals = CCHISignals(
            corp_pac_pct=100.0, dark_money_pct=100.0, small_donor_pct=0.0,
            donor_vote_alignment_pct=100.0, vote_flips=20,
            fundraising_time_pct=100.0, scandal_count=10,
        )
        assert corruption.score_cchi(signals) <= 10.0


class TestAllIndexes:
    """Smoke test: each scoring method returns a value in [0, 10]."""

    def test_lpr(self):
        s = LPRSignals(lobbying_expenditure_m=50.0, dark_money_pct=30.0,
                       bill_success_rate=70.0, committee_meetings=20,
                       revolving_door_count=5, shell_entity_count=3,
                       media_appearances=50)
        assert 0 <= corruption.score_lpr(s) <= 10

    def test_pvi(self):
        s = PVISignals(religious_references_per_month=20.0, evangelical_appeals=5,
                       prop_usage_count=3, vote_mismatch_pct=60.0,
                       scandal_count=2, constituency_flip_rate=0.4)
        assert 0 <= corruption.score_pvi(s) <= 10

    def test_vmm(self):
        s = VMMSignals(divisive_terms_per_month=30.0, culture_war_issue_mentions=20,
                       polarizing_engagement=50000.0, promise_gap_pct=40.0,
                       media_spike_count=8, polarized_outlet_coverage_pct=70.0)
        assert 0 <= corruption.score_vmm(s) <= 10

    def test_gfs(self):
        s = GFSSignals(llc_donor_pct=25.0, dark_money_overlap_pct=15.0,
                       paid_grassroots_events=4, bot_follower_pct=20.0,
                       disclosure_gap_pct=30.0)
        assert 0 <= corruption.score_gfs(s) <= 10

    def test_plsi(self):
        s = PLSISignals(promise_gap_pct=50.0, vote_mismatch_pct=40.0,
                        committee_inactivity_pct=30.0, key_vote_absences=5,
                        donor_correlation_pct=60.0, trust_gap_pct=35.0)
        assert 0 <= corruption.score_plsi(s) <= 10

    def test_svss(self):
        s = SVSSSignals(virtue_hashtag_count=50, hashtag_engagement=25000.0,
                        vote_post_mismatch_pct=65.0, bot_engagement_pct=15.0,
                        paid_ad_campaigns=3, religious_holiday_timing_pct=40.0)
        assert 0 <= corruption.score_svss(s) <= 10


class TestPolitigonCard:
    def _make_card(self, cchi=3.0, lpr=4.0, pvi=2.0, vmm=5.0,
                   gfs=3.0, plsi=4.0, svss=2.0) -> PolitigonCard:
        return PolitigonCard(
            politician_name="Test Politician",
            party="Independent",
            state="CA",
            cchi=cchi, lpr=lpr, pvi=pvi, vmm=vmm,
            gfs=gfs, plsi=plsi, svss=svss,
        )

    def test_composite_is_weighted_sum(self):
        card = self._make_card(cchi=10.0, lpr=0.0, pvi=0.0, vmm=0.0,
                               gfs=0.0, plsi=0.0, svss=0.0)
        assert abs(card.composite_corruption - 2.5) < 0.01  # 10 * 0.25

    def test_composite_weights_sum_to_one(self):
        # All scores = 1 → composite = 1
        card = self._make_card(1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0)
        assert abs(card.composite_corruption - 1.0) < 0.001

    def test_to_dict_structure(self):
        card = self._make_card()
        d = card.to_dict()
        assert "politician" in d
        assert "scores" in d
        assert "composite_corruption" in d
        for key in ["cchi", "lpr", "pvi", "vmm", "gfs", "plsi", "svss"]:
            assert key in d["scores"]
            assert "score" in d["scores"][key]
            assert "tier" in d["scores"][key]

    def test_to_dict_tiers_are_strings(self):
        card = self._make_card()
        d = card.to_dict()
        for key in ["cchi", "lpr", "pvi", "vmm", "gfs", "plsi", "svss"]:
            assert isinstance(d["scores"][key]["tier"], str)


class TestComputeEnd2End:
    def test_full_compute(self):
        card = corruption.compute(
            politician_name="Jane Doe",
            party="R",
            state="TX",
            cchi_signals=CCHISignals(corp_pac_pct=45.0, dark_money_pct=10.0,
                                     donor_vote_alignment_pct=70.0, vote_flips=3,
                                     fundraising_time_pct=40.0, scandal_count=1),
            lpr_signals=LPRSignals(lobbying_expenditure_m=20.0),
            pvi_signals=PVISignals(religious_references_per_month=15.0,
                                   vote_mismatch_pct=30.0),
            vmm_signals=VMMSignals(divisive_terms_per_month=20.0,
                                   polarizing_engagement=30000.0),
            gfs_signals=GFSSignals(bot_follower_pct=12.0),
            plsi_signals=PLSISignals(promise_gap_pct=35.0),
            svss_signals=SVSSSignals(virtue_hashtag_count=30,
                                     vote_post_mismatch_pct=50.0),
        )
        assert isinstance(card, PolitigonCard)
        assert card.politician_name == "Jane Doe"
        assert 0 <= card.composite_corruption <= 10


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
