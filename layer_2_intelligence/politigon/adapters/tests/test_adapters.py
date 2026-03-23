"""
Tests for Politigon data ingestion adapters (offline/mock mode only).
No API keys required — all tests use manually-provided raw data.

Run: py -3.11 -m pytest layer_2_intelligence/politigon/adapters/tests/test_adapters.py -v
"""
import sys, os, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))

from layer_2_intelligence.politigon.adapters.opensecrets import (
    OpenSecretsAdapter, OpenSecretsRaw
)
from layer_2_intelligence.politigon.adapters.govtrack import (
    GovTrackAdapter, GovTrackRaw
)
from layer_2_intelligence.politigon.adapters.fec import (
    FECAdapter, FECRaw, AdapterPipeline
)
from layer_2_intelligence.politigon.corruption_engine import (
    CCHISignals, LPRSignals, PVISignals, PLSISignals, GFSSignals, CorruptionEngine
)


# ── OpenSecretsRaw ────────────────────────────────────────────────────────────

class TestOpenSecretsRaw:
    def test_dark_money_pct_computed(self):
        raw = OpenSecretsRaw(
            dark_money_groups_m=1.0, outside_spending_total_m=5.0
        )
        assert raw.dark_money_pct == 20.0

    def test_dark_money_pct_capped_at_100(self):
        raw = OpenSecretsRaw(
            dark_money_groups_m=10.0, outside_spending_total_m=1.0
        )
        assert raw.dark_money_pct == 100.0

    def test_dark_money_zero_when_no_outside(self):
        raw = OpenSecretsRaw(dark_money_groups_m=0, outside_spending_total_m=0)
        assert raw.dark_money_pct == 0.0

    def test_llc_donor_pct_computed(self):
        raw = OpenSecretsRaw(llc_donor_count=10)
        assert raw.llc_donor_pct == 25.0

    def test_llc_donor_pct_capped_at_100(self):
        raw = OpenSecretsRaw(llc_donor_count=1000)
        assert raw.llc_donor_pct == 100.0


class TestOpenSecretsAdapter:
    def _make_raw(self):
        return OpenSecretsRaw(
            corp_pac_pct=45.0, small_donor_pct=20.0,
            dark_money_groups_m=2.0, outside_spending_total_m=8.0,
            donor_vote_alignment_pct=72.0, vote_flips_after_donation=4,
            fundraising_time_pct=35.0, ethics_violations=1,
            llc_donor_count=8,
        )

    def test_returns_cchi_and_gfs(self):
        cchi, gfs = OpenSecretsAdapter().to_signals(self._make_raw())
        assert isinstance(cchi, CCHISignals)
        assert isinstance(gfs, GFSSignals)

    def test_cchi_corp_pac_mapped(self):
        raw = OpenSecretsRaw(corp_pac_pct=55.0)
        cchi, _ = OpenSecretsAdapter().to_signals(raw)
        assert cchi.corp_pac_pct == 55.0

    def test_cchi_dark_money_derived(self):
        raw = OpenSecretsRaw(dark_money_groups_m=3.0, outside_spending_total_m=6.0)
        cchi, _ = OpenSecretsAdapter().to_signals(raw)
        assert abs(cchi.dark_money_pct - 50.0) < 0.1

    def test_cchi_vote_flips(self):
        raw = OpenSecretsRaw(vote_flips_after_donation=7)
        cchi, _ = OpenSecretsAdapter().to_signals(raw)
        assert cchi.vote_flips == 7

    def test_cchi_scandal_count(self):
        raw = OpenSecretsRaw(ethics_violations=3)
        cchi, _ = OpenSecretsAdapter().to_signals(raw)
        assert cchi.scandal_count == 3

    def test_gfs_llc_pct(self):
        raw = OpenSecretsRaw(llc_donor_count=12)
        _, gfs = OpenSecretsAdapter().to_signals(raw)
        assert gfs.llc_donor_pct == min(100.0, 12 * 2.5)

    def test_fetch_no_key_raises(self):
        adapter = OpenSecretsAdapter(api_key=None)
        # Override env to ensure no key
        old = os.environ.pop("OPENSECRETS_API_KEY", None)
        try:
            adapter._api_key = None
            with pytest.raises(EnvironmentError):
                adapter.fetch("N00007360")
        finally:
            if old:
                os.environ["OPENSECRETS_API_KEY"] = old


# ── GovTrackRaw ───────────────────────────────────────────────────────────────

class TestGovTrackRaw:
    def test_promise_gap_computed(self):
        raw = GovTrackRaw(bills_sponsored=100, bills_passed=10)
        assert raw.promise_gap_pct == 90.0

    def test_promise_gap_zero_no_bills(self):
        raw = GovTrackRaw(bills_sponsored=0)
        assert raw.promise_gap_pct == 0.0

    def test_vote_mismatch_computed(self):
        raw = GovTrackRaw(total_votes=200, votes_against_stated_position=40)
        assert raw.vote_mismatch_pct == 20.0

    def test_vote_mismatch_zero_no_votes(self):
        raw = GovTrackRaw(total_votes=0)
        assert raw.vote_mismatch_pct == 0.0

    def test_committee_inactivity_computed(self):
        raw = GovTrackRaw(
            committee_meetings_scheduled=20,
            committee_meetings_attended=15,
        )
        assert raw.committee_inactivity_pct == 25.0

    def test_committee_inactivity_zero_no_scheduled(self):
        raw = GovTrackRaw(committee_meetings_scheduled=0)
        assert raw.committee_inactivity_pct == 0.0


class TestGovTrackAdapter:
    def _make_raw(self):
        return GovTrackRaw(
            member_id="P000197",
            bills_sponsored=60, bills_passed=4,
            total_votes=800, votes_against_stated_position=96,
            key_vote_absences=12,
            committee_meetings_scheduled=30, committee_meetings_attended=22,
            religious_floor_references_monthly=8.0,
            evangelical_appeals=3, scandal_count=0,
            constituency_flip_rate=0.25,
        )

    def test_returns_plsi_and_pvi(self):
        plsi, pvi = GovTrackAdapter().to_signals(self._make_raw())
        assert isinstance(plsi, PLSISignals)
        assert isinstance(pvi, PVISignals)

    def test_plsi_promise_gap(self):
        raw = GovTrackRaw(bills_sponsored=50, bills_passed=5)
        plsi, _ = GovTrackAdapter().to_signals(raw)
        assert plsi.promise_gap_pct == 90.0

    def test_plsi_committee_inactivity(self):
        raw = GovTrackRaw(
            committee_meetings_scheduled=40,
            committee_meetings_attended=20,
        )
        plsi, _ = GovTrackAdapter().to_signals(raw)
        assert plsi.committee_inactivity_pct == 50.0

    def test_plsi_key_vote_absences(self):
        raw = GovTrackRaw(key_vote_absences=9)
        plsi, _ = GovTrackAdapter().to_signals(raw)
        assert plsi.key_vote_absences == 9

    def test_pvi_religious_references(self):
        raw = GovTrackRaw(religious_floor_references_monthly=15.0)
        _, pvi = GovTrackAdapter().to_signals(raw)
        assert pvi.religious_references_per_month == 15.0

    def test_pvi_constituency_flip(self):
        raw = GovTrackRaw(constituency_flip_rate=0.4)
        _, pvi = GovTrackAdapter().to_signals(raw)
        assert pvi.constituency_flip_rate == 0.4


# ── FECRaw ────────────────────────────────────────────────────────────────────

class TestFECRaw:
    def test_corp_pac_pct(self):
        raw = FECRaw(total_raised_m=10.0, pac_contributions_m=3.0)
        assert raw.corp_pac_pct == 30.0

    def test_corp_pac_zero_total(self):
        raw = FECRaw(total_raised_m=0)
        assert raw.corp_pac_pct == 0.0

    def test_dark_money_pct(self):
        raw = FECRaw(
            non_disclosing_groups_m=2.0,
            outside_spending_support_m=5.0,
            electioneering_m=1.0,
        )
        # 2 / (5+1+2) = 25%
        assert abs(raw.dark_money_pct - 25.0) < 0.5

    def test_disclosure_gap_pct(self):
        raw = FECRaw(
            non_disclosing_groups_m=4.0,
            outside_spending_support_m=6.0,
            electioneering_m=0.0,
        )
        # 4/(6+4) = 40%
        assert abs(raw.disclosure_gap_pct - 40.0) < 0.5

    def test_llc_donor_pct_capped(self):
        raw = FECRaw(shell_entity_count=500)
        assert raw.llc_donor_pct == 100.0


class TestFECAdapter:
    def _make_raw(self):
        return FECRaw(
            candidate_id="H0TX31090",
            total_raised_m=5.0, pac_contributions_m=2.0,
            non_disclosing_groups_m=0.8, outside_spending_support_m=3.0,
            electioneering_m=0.3,
            shell_entity_count=10, revolving_door_staffers=4,
            lobbying_expenditure_m=3.2, media_appearances_funded=25,
            bill_success_rate=12.0,
        )

    def test_returns_three_signals(self):
        cchi, lpr, gfs = FECAdapter().to_signals(self._make_raw())
        assert isinstance(cchi, CCHISignals)
        assert isinstance(lpr, LPRSignals)
        assert isinstance(gfs, GFSSignals)

    def test_lpr_revolving_door(self):
        raw = FECRaw(revolving_door_staffers=7)
        _, lpr, _ = FECAdapter().to_signals(raw)
        assert lpr.revolving_door_count == 7

    def test_lpr_shell_entities(self):
        raw = FECRaw(shell_entity_count=15)
        _, lpr, _ = FECAdapter().to_signals(raw)
        assert lpr.shell_entity_count == 15

    def test_gfs_disclosure_gap(self):
        raw = FECRaw(
            non_disclosing_groups_m=5.0,
            outside_spending_support_m=5.0,
        )
        _, _, gfs = FECAdapter().to_signals(raw)
        assert gfs.disclosure_gap_pct > 0.0

    def test_fetch_no_key_raises(self):
        adapter = FECAdapter(api_key=None)
        old = os.environ.pop("FEC_API_KEY", None)
        try:
            adapter._api_key = None
            with pytest.raises(EnvironmentError):
                adapter.fetch("H0TX31090")
        finally:
            if old:
                os.environ["FEC_API_KEY"] = old


# ── AdapterPipeline ───────────────────────────────────────────────────────────

class TestAdapterPipeline:
    def test_no_data_returns_defaults(self):
        signals = AdapterPipeline().build_all_signals()
        assert signals["cchi"].corp_pac_pct == 0.0
        assert signals["plsi"].promise_gap_pct == 0.0

    def test_govtrack_sets_plsi_pvi(self):
        raw = GovTrackRaw(bills_sponsored=40, bills_passed=5, total_votes=500,
                          votes_against_stated_position=50)
        signals = AdapterPipeline().build_all_signals(govtrack_raw=raw)
        assert signals["plsi"].promise_gap_pct > 0.0
        assert signals["pvi"].vote_mismatch_pct > 0.0

    def test_fec_sets_lpr(self):
        raw = FECRaw(revolving_door_staffers=3, lobbying_expenditure_m=2.0)
        signals = AdapterPipeline().build_all_signals(fec_raw=raw)
        assert signals["lpr"].revolving_door_count == 3

    def test_combined_pipeline_feeds_corruption_engine(self):
        os_raw = OpenSecretsRaw(corp_pac_pct=50, small_donor_pct=15,
                                donor_vote_alignment_pct=70)
        gt_raw = GovTrackRaw(bills_sponsored=30, bills_passed=2,
                             total_votes=400, key_vote_absences=8)
        fec_raw = FECRaw(total_raised_m=4.0, pac_contributions_m=1.5,
                         revolving_door_staffers=2, lobbying_expenditure_m=1.0)

        signals = AdapterPipeline().build_all_signals(
            opensecrets_raw=os_raw, govtrack_raw=gt_raw, fec_raw=fec_raw
        )

        card = CorruptionEngine().compute(
            politician_name="Pipeline Test",
            party="R", state="TX",
            **{f"{k}_signals": v for k, v in signals.items()},
        )
        assert 0 <= card.composite_corruption <= 10


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
