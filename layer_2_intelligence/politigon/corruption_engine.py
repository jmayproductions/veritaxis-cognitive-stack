"""
Politigon Corruption Engine
===========================
Seven forensic indexes for political corruption and manipulation detection.

Source: veritlogicaddon1.md
"""

from __future__ import annotations
import math
from dataclasses import dataclass, field
from typing import Optional


# ── Tier definitions ──────────────────────────────────────────────────────────

CCHI_TIERS = [
    (0, 1,  "Straight Donor"),
    (1, 3,  "Donor Dabbler"),
    (3, 5,  "Pay-to-Play"),
    (5, 7,  "Donor Darling"),
    (7, 9,  "Captured Legislator"),
    (9, 10, "Influence Overlord"),
]

LPR_TIERS = [
    (0, 2,  "Peripheral"),
    (2, 4,  "Access Broker"),
    (4, 6,  "Policy Shaper"),
    (6, 8,  "Kingmaker"),
    (8, 10, "Shadow Senator"),
]

PVI_TIERS = [
    (0, 2,  "Authentic"),
    (2, 4,  "Occasional Performer"),
    (4, 6,  "Rhetoric Regular"),
    (6, 8,  "Virtue Merchant"),
    (8, 10, "Televangelist Tyrant"),
]

VMM_TIERS = [
    (0, 1,  "Straight Shooter"),
    (1, 3,  "Mild Rabble-Rouser"),
    (3, 5,  "Wedge Warrior"),
    (5, 7,  "Fearmonger"),
    (7, 8,  "Chaos Conductor"),
    (8, 9,  "Polarization Puppet"),
    (9, 10, "Distraction Overlord"),
]

GFS_TIERS = [
    (0, 3,  "Genuine Grassroots"),
    (3, 5,  "Mixed Signals"),
    (5, 7,  "Manufactured Movement"),
    (7, 9,  "Astroturf Architect"),
    (9, 10, "Synthetic Surge"),
]

PLSI_TIERS = [
    (0, 2,  "Delivers"),
    (2, 4,  "Minor Gaps"),
    (4, 6,  "Promise Lite"),
    (6, 8,  "Rhetoric Ringleader"),
    (8, 10, "Policy Ghost"),
]

SVSS_TIERS = [
    (0, 2,  "Transparent"),
    (2, 4,  "Selective Signaler"),
    (4, 6,  "Hashtag Hustler"),
    (6, 8,  "Clickbait Crusader"),
    (8, 10, "Virtue Industrial Complex"),
]


def _tier(score: float, tiers: list) -> str:
    for lo, hi, label in tiers:
        if lo <= score <= hi:
            return label
    return "Unknown"


def _sigmoid_normalize(value: float, lo: float = 0, hi: float = 100) -> float:
    """Normalize a raw signal to 0-10 via logistic curve."""
    midpoint = (hi + lo) / 2
    scale = (hi - lo) / 10
    return 10 / (1 + math.exp(-(value - midpoint) / scale))


# ── Score models ──────────────────────────────────────────────────────────────

@dataclass
class CCHISignals:
    corp_pac_pct: float = 0.0        # % of donations from corporate PACs
    dark_money_pct: float = 0.0      # % from dark money / undisclosed
    small_donor_pct: float = 100.0   # % from small donors (inverted — higher = better)
    donor_vote_alignment_pct: float = 0.0  # % votes aligned with top donors
    vote_flips: int = 0              # times voted opposite stated position after donations
    fundraising_time_pct: float = 0.0  # % of time fundraising vs. legislating
    scandal_count: int = 0


@dataclass
class LPRSignals:
    lobbying_expenditure_m: float = 0.0    # $M total lobbying spend
    dark_money_pct: float = 0.0
    bill_success_rate: float = 0.0         # % of pushed bills that pass
    committee_meetings: int = 0
    revolving_door_count: int = 0          # ex-staffers in lobbying roles
    shell_entity_count: int = 0
    media_appearances: int = 0


@dataclass
class PVISignals:
    religious_references_per_month: float = 0.0
    evangelical_appeals: int = 0
    prop_usage_count: int = 0              # Bible props, religious photo ops
    vote_mismatch_pct: float = 0.0         # % votes mismatched with stated values
    scandal_count: int = 0
    constituency_flip_rate: float = 0.0    # rhetoric changes by audience


@dataclass
class VMMSignals:
    divisive_terms_per_month: float = 0.0
    culture_war_issue_mentions: int = 0
    polarizing_engagement: float = 0.0    # engagements on divisive content
    promise_gap_pct: float = 0.0
    media_spike_count: int = 0
    polarized_outlet_coverage_pct: float = 0.0


@dataclass
class GFSSignals:
    llc_donor_pct: float = 0.0            # % "small donors" from LLCs
    dark_money_overlap_pct: float = 0.0
    paid_grassroots_events: int = 0
    bot_follower_pct: float = 0.0
    disclosure_gap_pct: float = 0.0


@dataclass
class PLSISignals:
    promise_gap_pct: float = 0.0          # promises made vs. bills passed
    vote_mismatch_pct: float = 0.0
    committee_inactivity_pct: float = 0.0
    key_vote_absences: int = 0
    donor_correlation_pct: float = 0.0
    trust_gap_pct: float = 0.0            # poll gap on key issues


@dataclass
class SVSSSignals:
    virtue_hashtag_count: int = 0
    hashtag_engagement: float = 0.0
    vote_post_mismatch_pct: float = 0.0
    bot_engagement_pct: float = 0.0
    paid_ad_campaigns: int = 0
    religious_holiday_timing_pct: float = 0.0


# ── Main engine ───────────────────────────────────────────────────────────────

@dataclass
class PolitigonCard:
    """Output card for a politician + lobbyist pair."""
    politician_name: str = ""
    party: str = ""
    state: str = ""
    cchi: float = 0.0
    lpr: float = 0.0
    pvi: float = 0.0
    vmm: float = 0.0
    gfs: float = 0.0
    plsi: float = 0.0
    svss: float = 0.0
    confidence: float = 0.7
    warnings: list = field(default_factory=list)

    @property
    def composite_corruption(self) -> float:
        """Weighted composite across all 7 indexes."""
        return (
            self.cchi * 0.25 +
            self.lpr  * 0.15 +
            self.pvi  * 0.15 +
            self.vmm  * 0.15 +
            self.gfs  * 0.10 +
            self.plsi * 0.10 +
            self.svss * 0.10
        )

    def to_dict(self) -> dict:
        return {
            "politician": self.politician_name,
            "party": self.party,
            "state": self.state,
            "scores": {
                "cchi":  {"score": round(self.cchi, 2),  "tier": _tier(self.cchi, CCHI_TIERS)},
                "lpr":   {"score": round(self.lpr, 2),   "tier": _tier(self.lpr, LPR_TIERS)},
                "pvi":   {"score": round(self.pvi, 2),   "tier": _tier(self.pvi, PVI_TIERS)},
                "vmm":   {"score": round(self.vmm, 2),   "tier": _tier(self.vmm, VMM_TIERS)},
                "gfs":   {"score": round(self.gfs, 2),   "tier": _tier(self.gfs, GFS_TIERS)},
                "plsi":  {"score": round(self.plsi, 2),  "tier": _tier(self.plsi, PLSI_TIERS)},
                "svss":  {"score": round(self.svss, 2),  "tier": _tier(self.svss, SVSS_TIERS)},
            },
            "composite_corruption": round(self.composite_corruption, 2),
            "confidence": self.confidence,
            "warnings": self.warnings,
        }

    def _class_band(self) -> str:
        """Map composite_corruption (0-10) to ideological class band."""
        c = self.composite_corruption
        if c >= 8.5: return "Oligarch Capture"
        if c >= 7.0: return "Deep Capture"
        if c >= 5.5: return "Corporate Aligned"
        if c >= 4.0: return "Moderate Drift"
        if c >= 2.5: return "Reformist Dual-Mode"
        return "Institutional Servant"

    def _esa_dial(self, esa_score: float) -> str:
        """Quick ESA embedding indicator for Section III header."""
        if esa_score is None:
            return "N/A"
        if esa_score >= 60:
            return f"Y ({esa_score:.1f})"
        return f"Y/RISK ({esa_score:.1f})"

    def format_report(self, esa_score: float = None, esa_band: str = None) -> str:
        """Render POLITIGON™ text report matching NPRS.md §III format."""
        c = self.composite_corruption
        lines = [
            "╔══ POLITIGON™ IDEOLOGICAL FINGERPRINT ═══════════════════════════",
            f"║  Figure     : {self.politician_name}",
            f"║  Role       : Politician ({self.party}, {self.state})",
            f"║  Class Band : {self._class_band()}",
            f"║  ESA Dial   : {self._esa_dial(esa_score)}",
            "╠══ III.A PRIMARY AXES ════════════════════════════════════════════",
            f"║  {'Axis':<32} {'Sub-Facets':<24} {'Score':>5}  {'Flags'}",
            "║  " + "─" * 72,
        ]
        axes = [
            ("Corporate Allegiance (CCHI)",  "Voting, PACs, appointments",    self.cchi, _tier(self.cchi, CCHI_TIERS)),
            ("Lobbying Penetration (LPR)",   "Expenditure, revolving door",   self.lpr,  _tier(self.lpr, LPR_TIERS)),
            ("Voter/Values Index (PVI)",     "Religious refs, vote mismatch", self.pvi,  _tier(self.pvi, PVI_TIERS)),
            ("Voter Manip Matrix (VMM)",     "Divisive terms, polarization",  self.vmm,  _tier(self.vmm, VMM_TIERS)),
            ("Grassroots Facade (GFS)",      "Astroturf, astro score",        self.gfs,  _tier(self.gfs, GFS_TIERS)),
            ("Party-Line Sabotage (PLSI)",   "Intra-party subversion",        self.plsi, _tier(self.plsi, PLSI_TIERS)),
            ("Systemic Vulnerability (SVSS)","Blackmail/leverage risk",       self.svss, _tier(self.svss, SVSS_TIERS)),
        ]
        for name, facets, score, tier_label in axes:
            flag = "⚠" if score >= 7.0 else ("△" if score >= 5.0 else "✓")
            lines.append(f"║  {name:<32} {facets:<24} {score:>5.2f}  {flag} {tier_label}")
        lines += [
            "║  " + "─" * 72,
            f"║  {'Composite Corruption':<32} {'(weighted 7 indexes)':<24} {c:>5.2f}  {self._class_band()}",
            f"║  Confidence: {self.confidence:.0%}",
        ]
        if self.warnings:
            lines += ["╠══ WARNINGS ══════════════════════════════════════════════════════"]
            for w in self.warnings:
                lines.append(f"║  ⚠  {w}")
        lines.append("╚══════════════════════════════════════════════════════════════════")
        return "\n".join(lines)


class CorruptionEngine:
    """
    Computes all 7 Politigon forensic corruption indexes.
    Returns a PolitigonCard.
    """

    def score_cchi(self, s: CCHISignals) -> float:
        dsm = _sigmoid_normalize(s.corp_pac_pct + s.dark_money_pct, 0, 100)
        dlc = _sigmoid_normalize(s.donor_vote_alignment_pct, 0, 100)
        fgl = _sigmoid_normalize(s.fundraising_time_pct + s.vote_flips * 5, 0, 100)
        ea  = _sigmoid_normalize(s.scandal_count * 10, 0, 50)
        return min(0.4 * dsm + 0.35 * dlc + 0.15 * fgl + 0.10 * ea, 10.0)

    def score_lpr(self, s: LPRSignals) -> float:
        ff = _sigmoid_normalize(s.lobbying_expenditure_m * 0.1 + s.dark_money_pct, 0, 100)
        ll = _sigmoid_normalize(s.bill_success_rate + s.committee_meetings * 2, 0, 150)
        ns = _sigmoid_normalize(s.revolving_door_count * 5 + s.media_appearances, 0, 100)
        ae = _sigmoid_normalize(s.shell_entity_count * 10, 0, 50)
        return min(0.30 * ff + 0.35 * ll + 0.20 * ns + 0.15 * ae, 10.0)

    def score_pvi(self, s: PVISignals) -> float:
        rrr = _sigmoid_normalize(s.religious_references_per_month + s.evangelical_appeals, 0, 80)
        arm = _sigmoid_normalize(s.vote_mismatch_pct, 0, 100)
        cpi = _sigmoid_normalize(s.constituency_flip_rate * 100, 0, 100)
        ad  = _sigmoid_normalize(s.scandal_count * 15, 0, 60)
        return min(0.25 * rrr + 0.40 * arm + 0.20 * cpi + 0.15 * ad, 10.0)

    def score_vmm(self, s: VMMSignals) -> float:
        wrf = _sigmoid_normalize(s.divisive_terms_per_month + s.culture_war_issue_mentions, 0, 100)
        sma = _sigmoid_normalize(s.polarizing_engagement / 1000, 0, 50)
        log = _sigmoid_normalize(s.promise_gap_pct, 0, 100)
        mcs = _sigmoid_normalize(s.media_spike_count * 3 + s.polarized_outlet_coverage_pct, 0, 150)
        return min(0.30 * wrf + 0.30 * sma + 0.20 * log + 0.20 * mcs, 10.0)

    def score_gfs(self, s: GFSSignals) -> float:
        qdr  = _sigmoid_normalize(s.llc_donor_pct + s.dark_money_overlap_pct, 0, 100)
        aa   = _sigmoid_normalize(s.paid_grassroots_events * 5, 0, 80)
        smba = _sigmoid_normalize(s.bot_follower_pct, 0, 50)
        td   = _sigmoid_normalize(s.disclosure_gap_pct, 0, 100)
        return min(0.30 * qdr + 0.25 * aa + 0.25 * smba + 0.20 * td, 10.0)

    def score_plsi(self, s: PLSISignals) -> float:
        pag = _sigmoid_normalize(s.promise_gap_pct, 0, 100)
        ci  = _sigmoid_normalize(s.committee_inactivity_pct + s.key_vote_absences * 5, 0, 100)
        dcs = _sigmoid_normalize(s.donor_correlation_pct, 0, 100)
        ptd = _sigmoid_normalize(s.trust_gap_pct, 0, 100)
        return min(0.35 * pag + 0.25 * ci + 0.25 * dcs + 0.15 * ptd, 10.0)

    def score_svss(self, s: SVSSSignals) -> float:
        he  = _sigmoid_normalize(s.virtue_hashtag_count * 3 + s.hashtag_engagement / 1000, 0, 100)
        pvd = _sigmoid_normalize(s.vote_post_mismatch_pct, 0, 100)
        bia = _sigmoid_normalize(s.bot_engagement_pct + s.paid_ad_campaigns * 2, 0, 60)
        cpa = _sigmoid_normalize(s.religious_holiday_timing_pct, 0, 100)
        return min(0.25 * he + 0.40 * pvd + 0.20 * bia + 0.15 * cpa, 10.0)

    def compute(
        self,
        politician_name: str,
        party: str,
        state: str,
        cchi_signals: CCHISignals,
        lpr_signals: LPRSignals,
        pvi_signals: PVISignals,
        vmm_signals: VMMSignals,
        gfs_signals: GFSSignals,
        plsi_signals: PLSISignals,
        svss_signals: SVSSSignals,
        confidence: float = 0.7,
    ) -> PolitigonCard:
        return PolitigonCard(
            politician_name=politician_name,
            party=party,
            state=state,
            cchi=self.score_cchi(cchi_signals),
            lpr=self.score_lpr(lpr_signals),
            pvi=self.score_pvi(pvi_signals),
            vmm=self.score_vmm(vmm_signals),
            gfs=self.score_gfs(gfs_signals),
            plsi=self.score_plsi(plsi_signals),
            svss=self.score_svss(svss_signals),
            confidence=confidence,
        )
