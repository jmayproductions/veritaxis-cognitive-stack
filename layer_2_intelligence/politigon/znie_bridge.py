"""
Politigon ↔ ZNIE Signal Bridge
================================
Translates ZNIE ScoreVector outputs into Politigon signal dataclasses,
enabling narrative intelligence to flow directly into corruption scoring.

Mapping rationale
-----------------
NPRS (Narrative Propaganda Risk Score 0-100)
  → SVSSSignals.vote_post_mismatch_pct
    High narrative propaganda use correlates with social-media virtue signaling
    that diverges from actual policy positions.
  → VMMSignals.polarizing_engagement (scaled)
    Propaganda-heavy narrative = high polarizing content.

STD (Suppression Transparency Deficit 0-100)
  → PLSISignals.promise_gap_pct
    Suppression of accountability language = politician not delivering on
    stated commitments; gap between rhetoric and record.
  → PLSISignals.donor_correlation_pct
    Suppression correlated with donor-driven vote compliance.

COLD (Civilian Oversight Legal Deficit 0-100)
  → PLSISignals.committee_inactivity_pct
    Legal/oversight deficit maps to committee non-participation.
  → CCHISignals.fundraising_time_pct (partial)
    Less oversight = more time redirected to fundraising.

NDPQ (Decision Predictability Quality 0-100; HIGH = low accountability)
  → CCHISignals.donor_vote_alignment_pct
    Predictable pro-donor decisions → high alignment.
  → PLSISignals.trust_gap_pct
    Low decision accountability → public trust gap.

ESA (Entity Score Assessment 0-100)
  → LPRSignals.bill_success_rate (inverted: high ESA entity = higher bill influence)
  → GFSSignals.disclosure_gap_pct

Usage
-----
    from layer_2_intelligence.znie.znie_score_engine import ZNIEScoreEngine
    from layer_2_intelligence.politigon.znie_bridge import ZNIEBridge

    score = ZNIEScoreEngine().compute(text, sources, signals)
    signals = ZNIEBridge().to_politigon_signals(score)
    card = CorruptionEngine().compute(
        politician_name="...",
        ...
        cchi_signals=signals.cchi,
        lpr_signals=signals.lpr,
        ...
    )
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .corruption_engine import (
    CCHISignals, LPRSignals, PVISignals, VMMSignals,
    GFSSignals, PLSISignals, SVSSSignals,
)


@dataclass
class ZNIEDerivedSignals:
    """
    Politigon signal dataclasses populated from a ZNIE ScoreVector.
    Fields not derivable from ZNIE default to 0 / neutral values.
    Merge with domain-specific signals before calling CorruptionEngine.compute().
    """
    cchi: CCHISignals = field(default_factory=CCHISignals)
    lpr: LPRSignals = field(default_factory=LPRSignals)
    pvi: PVISignals = field(default_factory=PVISignals)
    vmm: VMMSignals = field(default_factory=VMMSignals)
    gfs: GFSSignals = field(default_factory=GFSSignals)
    plsi: PLSISignals = field(default_factory=PLSISignals)
    svss: SVSSSignals = field(default_factory=SVSSSignals)
    znie_confidence: float = 0.0
    source_score_count: int = 0


class ZNIEBridge:
    """
    Translates a ZNIE ScoreVector into ZNIEDerivedSignals.

    The bridge uses linear mapping unless otherwise noted. All ZNIE scores
    are on [0, 100]; Politigon signal fields use various natural scales
    (mostly [0, 100] percent or integer counts).
    """

    # Scaling constants
    VMM_ENGAGEMENT_SCALE = 1000.0   # NPRS 0-100 → engagement proxy 0-100K

    def to_politigon_signals(self, score_vector) -> ZNIEDerivedSignals:
        """
        Convert a ZNIE ScoreVector to ZNIEDerivedSignals.

        Args:
            score_vector: ZNIEScoreEngine ScoreVector (or any object with
                          .nprs .std .cold .ndpq .esa .confidence attributes).

        Returns:
            ZNIEDerivedSignals with signal fields populated.
        """
        nprs = float(getattr(score_vector, "nprs", 0.0))
        std  = float(getattr(score_vector, "std",  0.0))
        cold = float(getattr(score_vector, "cold", 0.0))
        ndpq = float(getattr(score_vector, "ndpq", 0.0))
        esa  = float(getattr(score_vector, "esa",  0.0))
        conf = float(getattr(score_vector, "confidence", 0.0))
        src_count = int(getattr(score_vector, "source_count", 0))

        # ── CCHI signals ──────────────────────────────────────────────────────
        # COLD partial → fundraising time (less oversight = more fundraising)
        # NDPQ → donor vote alignment (predictable = aligned with donors)
        cchi = CCHISignals(
            donor_vote_alignment_pct=self._scale(ndpq, 0, 100),
            fundraising_time_pct=self._scale(cold, 0, 100, out_max=40),
            # Non-ZNIE fields left at dataclass defaults
        )

        # ── LPR signals ───────────────────────────────────────────────────────
        # ESA (entity prominence) → bill success rate proxy
        lpr = LPRSignals(
            bill_success_rate=self._scale(esa, 0, 100, out_max=80),
        )

        # ── PVI signals ───────────────────────────────────────────────────────
        # NPRS → vote mismatch (propaganda use correlates with stated-vs-actual gap)
        pvi = PVISignals(
            vote_mismatch_pct=self._scale(nprs, 0, 100),
        )

        # ── VMM signals ───────────────────────────────────────────────────────
        # NPRS → divisive terms + polarizing engagement
        # STD → promise gap (suppressing accountability = promises not kept)
        vmm = VMMSignals(
            divisive_terms_per_month=self._scale(nprs, 0, 100, out_max=50),
            polarizing_engagement=nprs * self.VMM_ENGAGEMENT_SCALE,
            promise_gap_pct=self._scale(std, 0, 100),
        )

        # ── GFS signals ───────────────────────────────────────────────────────
        # ESA-inverted → disclosure gap (high entity prominence + low accountability = hidden funding)
        gfs = GFSSignals(
            disclosure_gap_pct=self._scale(100 - esa, 0, 100, out_max=60),
        )

        # ── PLSI signals ──────────────────────────────────────────────────────
        # STD → promise gap + donor correlation
        # COLD → committee inactivity
        # NDPQ → trust gap
        plsi = PLSISignals(
            promise_gap_pct=self._scale(std, 0, 100),
            committee_inactivity_pct=self._scale(cold, 0, 100),
            donor_correlation_pct=self._scale(std * 0.7 + ndpq * 0.3, 0, 100),
            trust_gap_pct=self._scale(ndpq, 0, 100),
        )

        # ── SVSS signals ──────────────────────────────────────────────────────
        # NPRS → vote-post mismatch (propaganda posts vs. policy record)
        svss = SVSSSignals(
            vote_post_mismatch_pct=self._scale(nprs, 0, 100),
            hashtag_engagement=nprs * 500.0,
        )

        return ZNIEDerivedSignals(
            cchi=cchi,
            lpr=lpr,
            pvi=pvi,
            vmm=vmm,
            gfs=gfs,
            plsi=plsi,
            svss=svss,
            znie_confidence=conf,
            source_score_count=src_count,
        )

    def merge(
        self,
        znie_signals: ZNIEDerivedSignals,
        cchi: Optional[CCHISignals] = None,
        lpr: Optional[LPRSignals] = None,
        pvi: Optional[PVISignals] = None,
        vmm: Optional[VMMSignals] = None,
        gfs: Optional[GFSSignals] = None,
        plsi: Optional[PLSISignals] = None,
        svss: Optional[SVSSSignals] = None,
        znie_weight: float = 0.4,
    ) -> ZNIEDerivedSignals:
        """
        Blend ZNIE-derived signals with domain-specific signals.

        For each field: merged = znie_weight * znie_val + (1-znie_weight) * domain_val
        Only merges fields where the domain signal is non-zero (non-default).
        """
        w = max(0.0, min(1.0, znie_weight))
        w2 = 1.0 - w

        def blend(znie_val: float, domain_val: float) -> float:
            if domain_val == 0.0:
                return znie_val
            return round(w * znie_val + w2 * domain_val, 2)

        merged = ZNIEDerivedSignals(znie_confidence=znie_signals.znie_confidence)

        # CCHI
        d = cchi or CCHISignals()
        merged.cchi = CCHISignals(
            corp_pac_pct=blend(znie_signals.cchi.corp_pac_pct, d.corp_pac_pct),
            dark_money_pct=blend(znie_signals.cchi.dark_money_pct, d.dark_money_pct),
            small_donor_pct=blend(znie_signals.cchi.small_donor_pct, d.small_donor_pct),
            donor_vote_alignment_pct=blend(znie_signals.cchi.donor_vote_alignment_pct, d.donor_vote_alignment_pct),
            vote_flips=d.vote_flips or znie_signals.cchi.vote_flips,
            fundraising_time_pct=blend(znie_signals.cchi.fundraising_time_pct, d.fundraising_time_pct),
            scandal_count=d.scandal_count or znie_signals.cchi.scandal_count,
        )

        # LPR
        d2 = lpr or LPRSignals()
        merged.lpr = LPRSignals(
            lobbying_expenditure_m=blend(znie_signals.lpr.lobbying_expenditure_m, d2.lobbying_expenditure_m),
            dark_money_pct=blend(znie_signals.lpr.dark_money_pct, d2.dark_money_pct),
            bill_success_rate=blend(znie_signals.lpr.bill_success_rate, d2.bill_success_rate),
            committee_meetings=d2.committee_meetings or znie_signals.lpr.committee_meetings,
            revolving_door_count=d2.revolving_door_count or znie_signals.lpr.revolving_door_count,
            shell_entity_count=d2.shell_entity_count or znie_signals.lpr.shell_entity_count,
            media_appearances=d2.media_appearances or znie_signals.lpr.media_appearances,
        )

        # PVI
        d3 = pvi or PVISignals()
        merged.pvi = PVISignals(
            religious_references_per_month=blend(znie_signals.pvi.religious_references_per_month, d3.religious_references_per_month),
            evangelical_appeals=d3.evangelical_appeals or znie_signals.pvi.evangelical_appeals,
            prop_usage_count=d3.prop_usage_count or znie_signals.pvi.prop_usage_count,
            vote_mismatch_pct=blend(znie_signals.pvi.vote_mismatch_pct, d3.vote_mismatch_pct),
            scandal_count=d3.scandal_count or znie_signals.pvi.scandal_count,
            constituency_flip_rate=blend(znie_signals.pvi.constituency_flip_rate, d3.constituency_flip_rate),
        )

        # VMM
        d4 = vmm or VMMSignals()
        merged.vmm = VMMSignals(
            divisive_terms_per_month=blend(znie_signals.vmm.divisive_terms_per_month, d4.divisive_terms_per_month),
            culture_war_issue_mentions=d4.culture_war_issue_mentions or znie_signals.vmm.culture_war_issue_mentions,
            polarizing_engagement=blend(znie_signals.vmm.polarizing_engagement, d4.polarizing_engagement),
            promise_gap_pct=blend(znie_signals.vmm.promise_gap_pct, d4.promise_gap_pct),
            media_spike_count=d4.media_spike_count or znie_signals.vmm.media_spike_count,
            polarized_outlet_coverage_pct=blend(znie_signals.vmm.polarized_outlet_coverage_pct, d4.polarized_outlet_coverage_pct),
        )

        # GFS
        d5 = gfs or GFSSignals()
        merged.gfs = GFSSignals(
            llc_donor_pct=blend(znie_signals.gfs.llc_donor_pct, d5.llc_donor_pct),
            dark_money_overlap_pct=blend(znie_signals.gfs.dark_money_overlap_pct, d5.dark_money_overlap_pct),
            paid_grassroots_events=d5.paid_grassroots_events or znie_signals.gfs.paid_grassroots_events,
            bot_follower_pct=blend(znie_signals.gfs.bot_follower_pct, d5.bot_follower_pct),
            disclosure_gap_pct=blend(znie_signals.gfs.disclosure_gap_pct, d5.disclosure_gap_pct),
        )

        # PLSI
        d6 = plsi or PLSISignals()
        merged.plsi = PLSISignals(
            promise_gap_pct=blend(znie_signals.plsi.promise_gap_pct, d6.promise_gap_pct),
            vote_mismatch_pct=blend(znie_signals.plsi.vote_mismatch_pct, d6.vote_mismatch_pct),
            committee_inactivity_pct=blend(znie_signals.plsi.committee_inactivity_pct, d6.committee_inactivity_pct),
            key_vote_absences=d6.key_vote_absences or znie_signals.plsi.key_vote_absences,
            donor_correlation_pct=blend(znie_signals.plsi.donor_correlation_pct, d6.donor_correlation_pct),
            trust_gap_pct=blend(znie_signals.plsi.trust_gap_pct, d6.trust_gap_pct),
        )

        # SVSS
        d7 = svss or SVSSSignals()
        merged.svss = SVSSSignals(
            virtue_hashtag_count=d7.virtue_hashtag_count or znie_signals.svss.virtue_hashtag_count,
            hashtag_engagement=blend(znie_signals.svss.hashtag_engagement, d7.hashtag_engagement),
            vote_post_mismatch_pct=blend(znie_signals.svss.vote_post_mismatch_pct, d7.vote_post_mismatch_pct),
            bot_engagement_pct=blend(znie_signals.svss.bot_engagement_pct, d7.bot_engagement_pct),
            paid_ad_campaigns=d7.paid_ad_campaigns or znie_signals.svss.paid_ad_campaigns,
            religious_holiday_timing_pct=blend(znie_signals.svss.religious_holiday_timing_pct, d7.religious_holiday_timing_pct),
        )

        return merged

    @staticmethod
    def _scale(
        value: float,
        in_min: float = 0.0,
        in_max: float = 100.0,
        out_min: float = 0.0,
        out_max: float = 100.0,
    ) -> float:
        """Linear scale from input range to output range, clamped."""
        if in_max == in_min:
            return out_min
        ratio = (value - in_min) / (in_max - in_min)
        return round(max(out_min, min(out_max, out_min + ratio * (out_max - out_min))), 2)
