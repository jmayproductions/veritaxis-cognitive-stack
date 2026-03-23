"""
Politigon™ Political Scoring Suite
=====================================
Seven forensic scoring systems for political actor analysis.

Systems (all scored 0–10 with named tier labels):
  VMM   v1.0  — Voter Manipulation Matrix          ("Distraction Dynamo" index)
  GFS   v1.0  — Grassroots Facade Score            ("Astroturf Authenticity" index)
  PLSI  v1.0  — Policy Lip Service Index           ("Hot Air" index)
  SVSS  v1.0  — Social Media Virtue Signal Scanner ("Digital Pandering" index)
  PVI   v1.0  — Performative Virtue Index™         ("Halo Polishing" index)
  LPR   v1.0  — Lobbyist Power Rankings™           ("Puppetmaster Power" index)
  CCHI  v1.1  — Campaign Contribution Hunger Index™ (refined)

All systems:
  - Use logistic normalization on raw signal values
  - Apply context-sensitive weights (federal vs. state/local)
  - Apply red-flag multipliers on high-risk signals
  - Return score + tier label + confidence interval

Cross-integration:
  - CCHI DLC  → PVI ARM multiplier, SVSS PVD multiplier, GFS QDR, PLSI DCS
  - LPR FF    → GFS QDR dark money flag
  - PVI CPI   → SVSS CPA alignment
  - ESA       : high scorers generate "performative_hypocrisy", "astroturfing",
                "donor_capture", "dark_money" modifiers
  - ZNIE NPRS : aggregate score feeds narrative propaganda risk

Spec source: veritlogicaddon1.md lines 200–1207
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional


# ── Shared helpers ──────────────────────────────────────────────────────────

def _logistic(score: float, lo: float, hi: float) -> float:
    """Sigmoid normalization → 0–10."""
    span = hi - lo if hi != lo else 1.0
    return 10.0 / (1.0 + math.exp(-(score - lo) / span))


def _clamp10(v: float) -> float:
    return max(0.0, min(10.0, v))


@dataclass
class ScoreResult:
    score: float
    tier: str
    confidence: float
    components: Dict[str, float] = field(default_factory=dict)
    esa_modifiers: List[str] = field(default_factory=list)
    znie_nprs_boost: float = 0.0


# ── 1. VMM — Voter Manipulation Matrix ─────────────────────────────────────

@dataclass
class VMMInput:
    """
    wrf: {divisive_terms: 0-100, issue_mentions: 0-100, complete: bool}
    sma: {engagement: 0-100, hashtag_usage: 0-100, complete: bool}
    log: {promise_gap: 0-100, cchi_dlc_correlation: 0-100, complete: bool}
    mcs: {spikes: 0-100, polarized_coverage: 0-100, complete: bool}
    """
    wrf: Dict
    sma: Dict
    log: Dict
    mcs: Dict
    context: str = "federal"   # "federal" | "state"


VMM_TIERS = [
    (0,  "Straight Shooter"),
    (2,  "Mild Rabble-Rouser"),
    (4,  "Wedge Warrior"),
    (6,  "Fearmonger"),
    (8,  "Chaos Conductor"),
    (9,  "Polarization Puppet"),
    (10, "Distraction Overlord"),
]


class VoterManipulationMatrix:
    """Quantifies use of divisive tactics to distract from financial ties."""

    WEIGHTS = {
        "federal": {"wrf": 0.30, "sma": 0.30, "log": 0.20, "mcs": 0.20},
        "state":   {"wrf": 0.25, "sma": 0.25, "log": 0.25, "mcs": 0.25},
    }

    def score(self, inp: VMMInput) -> ScoreResult:
        w = self.WEIGHTS.get(inp.context, self.WEIGHTS["federal"])

        wrf_raw = inp.wrf.get("divisive_terms", 0) + inp.wrf.get("issue_mentions", 0)
        sma_raw = inp.sma.get("engagement", 0) + inp.sma.get("hashtag_usage", 0)
        log_raw = inp.log.get("promise_gap", 0) + inp.log.get("cchi_dlc_correlation", 0)
        mcs_raw = inp.mcs.get("spikes", 0) + inp.mcs.get("polarized_coverage", 0)

        wrf_s = _logistic(wrf_raw, 0, 100)
        sma_s = _logistic(sma_raw, 0, 100)
        log_s = _logistic(log_raw, 0, 100)
        mcs_s = _logistic(mcs_raw, 0, 100)

        vmm = (
            w["wrf"] * _clamp10(wrf_s)
            + w["sma"] * _clamp10(sma_s)
            + w["log"] * _clamp10(log_s)
            + w["mcs"] * _clamp10(mcs_s)
        )
        vmm = round(vmm, 2)

        complete = all([
            inp.wrf.get("complete"), inp.sma.get("complete"),
            inp.log.get("complete"), inp.mcs.get("complete"),
        ])
        conf = 0.9 if complete else 0.7

        esa = []
        if vmm >= 7.0:
            esa.append("political_manipulation")
        if inp.log.get("cchi_dlc_correlation", 0) > 70:
            esa.append("donor_capture")

        return ScoreResult(
            score=vmm, tier=_tier(vmm, VMM_TIERS), confidence=conf,
            components={"wrf": round(wrf_s, 2), "sma": round(sma_s, 2),
                        "log": round(log_s, 2), "mcs": round(mcs_s, 2)},
            esa_modifiers=esa,
            znie_nprs_boost=round(vmm * 0.8, 2),
        )


# ── 2. GFS — Grassroots Facade Score ───────────────────────────────────────

@dataclass
class GFSInput:
    """
    qdr: {suspect_donors: 0-100, cchi_dark_money: 0-100, dark_money_pct: 0-1, complete: bool}
    aa:  {paid_campaigns: 0-100, pr_firm_usage: 0-100, complete: bool}
    smba:{bot_pct: 0-100, spike_activity: 0-100, complete: bool}
    td:  {disclosure_gap: 0-50, complete: bool}
    """
    qdr: Dict
    aa: Dict
    smba: Dict
    td: Dict
    context: str = "federal"


GFS_TIERS = [
    (0,  "True Grassroots"),
    (2,  "Minor Mirage"),
    (4,  "Shady Supporter"),
    (6,  "Facade Frontliner"),
    (8,  "Astroturf Architect"),
    (9,  "Puppet of the People"),
    (10, "Facade Overlord"),
]


class GrassrootsFacadeScore:
    """Measures extent of faked grassroots support masking dark money."""

    WEIGHTS = {
        "federal": {"qdr": 0.30, "aa": 0.30, "smba": 0.20, "td": 0.20},
        "state":   {"qdr": 0.25, "aa": 0.25, "smba": 0.25, "td": 0.25},
    }

    def score(self, inp: GFSInput) -> ScoreResult:
        w = self.WEIGHTS.get(inp.context, self.WEIGHTS["federal"])

        dark_money_pct = inp.qdr.get("dark_money_pct", 0.0)
        qdr_mult = 1.0 + (2.0 if dark_money_pct > 0.20 else 0.0)

        qdr_raw = inp.qdr.get("suspect_donors", 0) + inp.qdr.get("cchi_dark_money", 0)
        aa_raw  = inp.aa.get("paid_campaigns", 0) + inp.aa.get("pr_firm_usage", 0)
        smba_raw = inp.smba.get("bot_pct", 0) + inp.smba.get("spike_activity", 0)
        td_raw  = inp.td.get("disclosure_gap", 0)

        qdr_s  = _logistic(qdr_raw, 0, 100) * qdr_mult
        aa_s   = _logistic(aa_raw, 0, 100)
        smba_s = _logistic(smba_raw, 0, 100)
        td_s   = _logistic(td_raw, 0, 50)

        gfs = (
            w["qdr"] * _clamp10(qdr_s)
            + w["aa"] * _clamp10(aa_s)
            + w["smba"] * _clamp10(smba_s)
            + w["td"] * _clamp10(td_s)
        )
        gfs = round(gfs, 2)

        complete = all([
            inp.qdr.get("complete"), inp.aa.get("complete"),
            inp.smba.get("complete"), inp.td.get("complete"),
        ])

        esa = []
        if gfs >= 6.0:
            esa.append("astroturfing")
        if dark_money_pct > 0.20:
            esa.append("dark_money")

        return ScoreResult(
            score=gfs, tier=_tier(gfs, GFS_TIERS),
            confidence=0.9 if complete else 0.7,
            components={"qdr": round(qdr_s, 2), "aa": round(aa_s, 2),
                        "smba": round(smba_s, 2), "td": round(td_s, 2)},
            esa_modifiers=esa,
            znie_nprs_boost=round(gfs * 0.7, 2),
        )


# ── 3. PLSI — Policy Lip Service Index ─────────────────────────────────────

@dataclass
class PLSIInput:
    """
    pag: {promise_gap: 0-100, vote_mismatch: 0-100, complete: bool}
    ci:  {committee_inactivity: 0-100, vote_absences: 0-100, complete: bool}
    dcs: {industry_donations: 0-100, cchi_dlc_correlation: 0-100, complete: bool}
    ptd: {trust_gap: 0-50, complete: bool}
    """
    pag: Dict
    ci: Dict
    dcs: Dict
    ptd: Dict
    context: str = "federal"


PLSI_TIERS = [
    (0,  "Policy Purist"),
    (2,  "Minor Windbag"),
    (4,  "Selective Supporter"),
    (6,  "Promise Peddler"),
    (8,  "Rhetoric Ringleader"),
    (9,  "Lip Service Lord"),
    (10, "Hot Air Overlord"),
]


class PolicyLipServiceIndex:
    """Evaluates promise-action gap, donor-driven inaction."""

    WEIGHTS = {
        "federal": {"pag": 0.30, "ci": 0.20, "dcs": 0.30, "ptd": 0.20},
        "state":   {"pag": 0.25, "ci": 0.25, "dcs": 0.25, "ptd": 0.25},
    }

    def score(self, inp: PLSIInput) -> ScoreResult:
        w = self.WEIGHTS.get(inp.context, self.WEIGHTS["federal"])

        dlc_corr = inp.dcs.get("cchi_dlc_correlation", 0)
        dcs_mult = 1.0 + (2.0 if dlc_corr > 80 else 0.0)

        pag_raw = inp.pag.get("promise_gap", 0) + inp.pag.get("vote_mismatch", 0)
        ci_raw  = inp.ci.get("committee_inactivity", 0) + inp.ci.get("vote_absences", 0)
        dcs_raw = inp.dcs.get("industry_donations", 0) + dlc_corr
        ptd_raw = inp.ptd.get("trust_gap", 0)

        pag_s = _logistic(pag_raw, 0, 100)
        ci_s  = _logistic(ci_raw, 0, 100)
        dcs_s = _logistic(dcs_raw, 0, 100) * dcs_mult
        ptd_s = _logistic(ptd_raw, 0, 50)

        plsi = (
            w["pag"] * _clamp10(pag_s)
            + w["ci"] * _clamp10(ci_s)
            + w["dcs"] * _clamp10(dcs_s)
            + w["ptd"] * _clamp10(ptd_s)
        )
        plsi = round(plsi, 2)

        complete = all([
            inp.pag.get("complete"), inp.ci.get("complete"),
            inp.dcs.get("complete"), inp.ptd.get("complete"),
        ])

        esa = []
        if plsi >= 6.0:
            esa.append("performative_hypocrisy")
        if dlc_corr > 80:
            esa.append("donor_capture")

        return ScoreResult(
            score=plsi, tier=_tier(plsi, PLSI_TIERS),
            confidence=0.9 if complete else 0.7,
            components={"pag": round(pag_s, 2), "ci": round(ci_s, 2),
                        "dcs": round(dcs_s, 2), "ptd": round(ptd_s, 2)},
            esa_modifiers=esa,
            znie_nprs_boost=round(plsi * 0.6, 2),
        )


# ── 4. SVSS — Social Media Virtue Signal Scanner ───────────────────────────

@dataclass
class SVSSInput:
    """
    he:  {hashtag_usage: 0-100, engagement: 0-100, complete: bool}
    pvd: {vote_mismatch: 0-100, pvi_arm_correlation: 0-100, complete: bool}
    bia: {bot_pct: 0-100, paid_ads: 0-100, complete: bool}
    cpa: {pvi_cpi_alignment: 0-100, event_timed_posts: 0-100, complete: bool}
    """
    he: Dict
    pvd: Dict
    bia: Dict
    cpa: Dict
    context: str = "federal"


SVSS_TIERS = [
    (0,  "Genuine Poster"),
    (2,  "Light Signalist"),
    (4,  "Hashtag Hustler"),
    (6,  "Virtue Vlogger"),
    (8,  "Clickbait Crusader"),
    (9,  "Digital Deceiver"),
    (10, "Pandering Overlord"),
]


class SocialMediaVirtueSignalScanner:
    """Detects performative social media behavior masking donor agendas."""

    WEIGHTS = {
        "federal": {"he": 0.30, "pvd": 0.30, "bia": 0.20, "cpa": 0.20},
        "state":   {"he": 0.25, "pvd": 0.25, "bia": 0.25, "cpa": 0.25},
    }

    def score(self, inp: SVSSInput) -> ScoreResult:
        w = self.WEIGHTS.get(inp.context, self.WEIGHTS["federal"])

        arm_corr = inp.pvd.get("pvi_arm_correlation", 0)
        pvd_mult = 1.0 + (2.0 if arm_corr > 80 else 0.0)

        he_raw  = inp.he.get("hashtag_usage", 0) + inp.he.get("engagement", 0)
        pvd_raw = inp.pvd.get("vote_mismatch", 0) + arm_corr
        bia_raw = inp.bia.get("bot_pct", 0) + inp.bia.get("paid_ads", 0)
        cpa_raw = inp.cpa.get("pvi_cpi_alignment", 0) + inp.cpa.get("event_timed_posts", 0)

        he_s  = _logistic(he_raw, 0, 100)
        pvd_s = _logistic(pvd_raw, 0, 100) * pvd_mult
        bia_s = _logistic(bia_raw, 0, 100)
        cpa_s = _logistic(cpa_raw, 0, 100)

        svss = (
            w["he"] * _clamp10(he_s)
            + w["pvd"] * _clamp10(pvd_s)
            + w["bia"] * _clamp10(bia_s)
            + w["cpa"] * _clamp10(cpa_s)
        )
        svss = round(svss, 2)

        complete = all([
            inp.he.get("complete"), inp.pvd.get("complete"),
            inp.bia.get("complete"), inp.cpa.get("complete"),
        ])

        esa = []
        if svss >= 6.0:
            esa.append("performative_hypocrisy")
        if inp.bia.get("bot_pct", 0) > 20:
            esa.append("astroturfing")

        return ScoreResult(
            score=svss, tier=_tier(svss, SVSS_TIERS),
            confidence=0.9 if complete else 0.7,
            components={"he": round(he_s, 2), "pvd": round(pvd_s, 2),
                        "bia": round(bia_s, 2), "cpa": round(cpa_s, 2)},
            esa_modifiers=esa,
            znie_nprs_boost=round(svss * 0.65, 2),
        )


# ── 5. PVI — Performative Virtue Index™ ────────────────────────────────────

@dataclass
class PVIInput:
    """
    rrr: {religious_references: 0-100, evangelical_appeals: 0-100, complete: bool}
    arm: {vote_mismatch: 0-100, scandal_points: 0-100, cchi_dlc_correlation: 0-100, complete: bool}
    cpi: {cultural_shifts: 0-100, event_attendance: 0-100, complete: bool}
    ad:  {excuses: 0-100, polling_resilience: 0-100, complete: bool}
    """
    rrr: Dict
    arm: Dict
    cpi: Dict
    ad: Dict
    context: str = "federal"


PVI_TIERS = [
    (0,  "Authentic Ally"),
    (2,  "Mild Posturer"),
    (4,  "Crocodile Tears"),
    (6,  "Pulpit Profiteer"),
    (8,  "Sanctimonious Swindler"),
    (9,  "Televangelist Tyrant"),
    (10, "Hypocrisy Overlord"),
]


class PerformativeVirtueIndex:
    """Quantifies performative moral/religious behavior masking donor ties."""

    WEIGHTS = {
        "federal": {"rrr": 0.30, "arm": 0.30, "cpi": 0.20, "ad": 0.20},
        "state":   {"rrr": 0.25, "arm": 0.25, "cpi": 0.25, "ad": 0.25},
    }

    def score(self, inp: PVIInput) -> ScoreResult:
        w = self.WEIGHTS.get(inp.context, self.WEIGHTS["federal"])

        dlc_corr = inp.arm.get("cchi_dlc_correlation", 0)
        arm_mult = 1.0 + (2.0 if dlc_corr > 80 else 0.0)

        rrr_raw = inp.rrr.get("religious_references", 0) + inp.rrr.get("evangelical_appeals", 0)
        arm_raw = inp.arm.get("vote_mismatch", 0) + inp.arm.get("scandal_points", 0)
        cpi_raw = inp.cpi.get("cultural_shifts", 0) + inp.cpi.get("event_attendance", 0)
        ad_raw  = inp.ad.get("excuses", 0) + inp.ad.get("polling_resilience", 0)

        rrr_s = _logistic(rrr_raw, 0, 100)
        arm_s = _logistic(arm_raw, 0, 100) * arm_mult
        cpi_s = _logistic(cpi_raw, 0, 100)
        ad_s  = _logistic(ad_raw, 0, 50)

        pvi = (
            w["rrr"] * _clamp10(rrr_s)
            + w["arm"] * _clamp10(arm_s)
            + w["cpi"] * _clamp10(cpi_s)
            + w["ad"] * _clamp10(ad_s)
        )
        pvi = round(pvi, 2)

        complete = all([
            inp.rrr.get("complete"), inp.arm.get("complete"),
            inp.cpi.get("complete"), inp.ad.get("complete"),
        ])

        esa = []
        if pvi >= 7.0:
            esa.append("performative_hypocrisy")
        if dlc_corr > 80:
            esa.append("donor_capture")
        if inp.arm.get("scandal_points", 0) > 50:
            esa.append("integrity_violation")

        return ScoreResult(
            score=pvi, tier=_tier(pvi, PVI_TIERS),
            confidence=0.9 if complete else 0.7,
            components={"rrr": round(rrr_s, 2), "arm": round(arm_s, 2),
                        "cpi": round(cpi_s, 2), "ad": round(ad_s, 2)},
            esa_modifiers=esa,
            znie_nprs_boost=round(pvi * 0.75, 2),
        )


# ── 6. LPR — Lobbyist Power Rankings™ ──────────────────────────────────────

@dataclass
class LPRInput:
    """
    ff: {expenditures: 0-100, donations: 0-100, dark_money_pct: 0-1, complete: bool}
    ll: {bill_success: 0-100, committee_access: 0-100, cchi_dlc_correlation: 0-100, complete: bool}
    ns: {lobbyist_count: 0-100, media_presence: 0-100, revolving_door: int, complete: bool}
    ae: {shell_entities: 0-100, dodged_complaints: 0-100, complete: bool}
    sector: str  (replaces context for lobbyists)
    """
    ff: Dict
    ll: Dict
    ns: Dict
    ae: Dict
    sector: str = "federal"


LPR_TIERS = [
    (0,  "Ghost in the Room"),
    (2,  "Nuisance Networker"),
    (4,  "Policy Pusher"),
    (6,  "Beltway Broker"),
    (8,  "Capitol Kingpin"),
    (9,  "Shadow Senator"),
    (10, "Deep State Dealer"),
]


class LobbyistPowerRankings:
    """Quantifies lobbyist financial reach, legislative leverage, network, accountability evasion."""

    WEIGHTS = {
        "federal": {"ff": 0.30, "ll": 0.30, "ns": 0.20, "ae": 0.20},
        "state":   {"ff": 0.25, "ll": 0.25, "ns": 0.25, "ae": 0.25},
    }

    def score(self, inp: LPRInput) -> ScoreResult:
        w = self.WEIGHTS.get(inp.sector, self.WEIGHTS["federal"])

        dark_money_pct = inp.ff.get("dark_money_pct", 0.0)
        revolving_door = inp.ns.get("revolving_door", 0)
        ff_mult = 1.0 + (2.0 if dark_money_pct > 0.15 or revolving_door > 5 else 0.0)

        ff_raw = inp.ff.get("expenditures", 0) + inp.ff.get("donations", 0)
        ll_raw = inp.ll.get("bill_success", 0) + inp.ll.get("committee_access", 0)
        ns_raw = inp.ns.get("lobbyist_count", 0) + inp.ns.get("media_presence", 0)
        ae_raw = inp.ae.get("shell_entities", 0) + inp.ae.get("dodged_complaints", 0)

        ff_s = _logistic(ff_raw, 0, 100) * ff_mult
        ll_s = _logistic(ll_raw, 0, 100)
        ns_s = _logistic(ns_raw, 0, 100)
        ae_s = _logistic(ae_raw, 0, 50)

        lpr = (
            w["ff"] * _clamp10(ff_s)
            + w["ll"] * _clamp10(ll_s)
            + w["ns"] * _clamp10(ns_s)
            + w["ae"] * _clamp10(ae_s)
        )
        lpr = round(lpr, 2)

        complete = all([
            inp.ff.get("complete"), inp.ll.get("complete"),
            inp.ns.get("complete"), inp.ae.get("complete"),
        ])

        esa = []
        if lpr >= 7.0:
            esa.append("regulatory_capture")
        if dark_money_pct > 0.15:
            esa.append("dark_money")
        if revolving_door > 5:
            esa.append("revolving_door")

        return ScoreResult(
            score=lpr, tier=_tier(lpr, LPR_TIERS),
            confidence=0.9 if complete else 0.7,
            components={"ff": round(ff_s, 2), "ll": round(ll_s, 2),
                        "ns": round(ns_s, 2), "ae": round(ae_s, 2)},
            esa_modifiers=esa,
            znie_nprs_boost=round(lpr * 1.0, 2),
        )


# ── 7. CCHI v1.1 — Campaign Contribution Hunger Index™ ─────────────────────

@dataclass
class CCHIInput:
    """
    dsm: {score: 0-100, foreign: 0-1, dark_money: 0-1, complete: bool}
    dlc: {alignment: 0-100, flips: int, complete: bool}
    fgl: {dollars_per_voter: 0-100, events: 0-100, complete: bool}
    ea:  {scandal_points: 0-100, transparency: 0-100, complete: bool}
    """
    dsm: Dict
    dlc: Dict
    fgl: Dict
    ea: Dict
    politician_type: str = "federal"


CCHI_TIERS = [
    (0,  "Monk Mode"),
    (2,  "Grassroots Guru"),
    (4,  "Local Influencer"),
    (6,  "PAC Pal"),
    (8,  "Corporate Crony"),
    (9,  "Lobbyist Puppet"),
    (10, "Influence Overlord"),
]


class CampaignContributionHungerIndex:
    """Refined CCHI v1.1 — Donor source, legislation correlation, grind level, ethics."""

    WEIGHTS = {
        "federal": {"dsm": 0.30, "dlc": 0.30, "fgl": 0.20, "ea": 0.20},
        "state":   {"dsm": 0.25, "dlc": 0.25, "fgl": 0.25, "ea": 0.25},
    }

    def score(self, inp: CCHIInput) -> ScoreResult:
        w = self.WEIGHTS.get(inp.politician_type, self.WEIGHTS["federal"])

        foreign = inp.dsm.get("foreign", 0.0)
        dark    = inp.dsm.get("dark_money", 0.0)
        dsm_mult = 1.0 + (2.0 if (foreign + dark) > 0.10 else 0.0)

        dsm_s = _logistic(inp.dsm.get("score", 0), 0, 100) * dsm_mult
        dlc_s = _logistic(
            inp.dlc.get("alignment", 0) + 2 * inp.dlc.get("flips", 0), 0, 100
        )
        fgl_s = _logistic(
            inp.fgl.get("dollars_per_voter", 0) + inp.fgl.get("events", 0), 0, 100
        )
        ea_s  = _logistic(
            inp.ea.get("scandal_points", 0) - inp.ea.get("transparency", 0), 0, 50
        )

        cchi = (
            w["dsm"] * _clamp10(dsm_s)
            + w["dlc"] * _clamp10(dlc_s)
            + w["fgl"] * _clamp10(fgl_s)
            + w["ea"] * _clamp10(ea_s)
        )
        cchi = round(cchi, 2)

        complete = all([
            inp.dsm.get("complete"), inp.dlc.get("complete"),
            inp.fgl.get("complete"), inp.ea.get("complete"),
        ])

        esa = []
        if cchi >= 7.0:
            esa.append("donor_capture")
        if (foreign + dark) > 0.10:
            esa.append("dark_money")
        if inp.ea.get("scandal_points", 0) > 5:
            esa.append("ethics_violation")

        return ScoreResult(
            score=cchi, tier=_tier(cchi, CCHI_TIERS),
            confidence=0.9 if complete else 0.7,
            components={"dsm": round(dsm_s, 2), "dlc": round(dlc_s, 2),
                        "fgl": round(fgl_s, 2), "ea": round(ea_s, 2)},
            esa_modifiers=esa,
            znie_nprs_boost=round(cchi * 0.9, 2),
        )


# ── Shared tier resolver ────────────────────────────────────────────────────

def _tier(score: float, tiers: list) -> str:
    label = tiers[0][1]
    for threshold, name in tiers:
        if score >= threshold:
            label = name
    return label


# ── Unified PolitigonCard ───────────────────────────────────────────────────

@dataclass
class PolitigonCard:
    """Full composite card for a politician or lobbying entity."""
    name: str
    vmm: Optional[ScoreResult] = None
    gfs: Optional[ScoreResult] = None
    plsi: Optional[ScoreResult] = None
    svss: Optional[ScoreResult] = None
    pvi: Optional[ScoreResult] = None
    lpr: Optional[ScoreResult] = None
    cchi: Optional[ScoreResult] = None

    @property
    def composite_score(self) -> float:
        scores = [
            r.score for r in [self.vmm, self.gfs, self.plsi, self.svss,
                               self.pvi, self.lpr, self.cchi]
            if r is not None
        ]
        return round(sum(scores) / len(scores), 2) if scores else 0.0

    @property
    def esa_modifiers(self) -> List[str]:
        seen, out = set(), []
        for r in [self.vmm, self.gfs, self.plsi, self.svss, self.pvi, self.lpr, self.cchi]:
            if r:
                for m in r.esa_modifiers:
                    if m not in seen:
                        seen.add(m); out.append(m)
        return out

    @property
    def znie_nprs_boost(self) -> float:
        total = sum(
            r.znie_nprs_boost for r in
            [self.vmm, self.gfs, self.plsi, self.svss, self.pvi, self.lpr, self.cchi]
            if r is not None
        )
        return round(min(25.0, total), 2)

    def summary(self) -> str:
        active = {
            k: r for k, r in {
                "VMM": self.vmm, "GFS": self.gfs, "PLSI": self.plsi,
                "SVSS": self.svss, "PVI": self.pvi, "LPR": self.lpr,
                "CCHI": self.cchi,
            }.items() if r is not None
        }
        lines = [f"PolitigonCard: {self.name} | composite={self.composite_score:.2f}"]
        for k, r in active.items():
            lines.append(f"  {k}: {r.score:.2f} [{r.tier}] conf={r.confidence}")
        lines.append(f"  ESA: {self.esa_modifiers}")
        lines.append(f"  ZNIE NPRS boost: +{self.znie_nprs_boost}pts")
        return "\n".join(lines)


# ── Scorer factory ──────────────────────────────────────────────────────────

class PolitigonScorer:
    """
    Run any or all scoring systems and produce a PolitigonCard.

    Usage::
        scorer = PolitigonScorer()
        card = scorer.score_politician(
            name="Sen. J. Lobbyington",
            vmm_input=VMMInput(wrf={...}, sma={...}, log={...}, mcs={...}),
            cchi_input=CCHIInput(dsm={...}, dlc={...}, fgl={...}, ea={...}),
        )
        print(card.summary())
    """

    def __init__(self):
        self._vmm  = VoterManipulationMatrix()
        self._gfs  = GrassrootsFacadeScore()
        self._plsi = PolicyLipServiceIndex()
        self._svss = SocialMediaVirtueSignalScanner()
        self._pvi  = PerformativeVirtueIndex()
        self._lpr  = LobbyistPowerRankings()
        self._cchi = CampaignContributionHungerIndex()

    def score_politician(
        self,
        name: str,
        vmm_input:  Optional[VMMInput]  = None,
        gfs_input:  Optional[GFSInput]  = None,
        plsi_input: Optional[PLSIInput] = None,
        svss_input: Optional[SVSSInput] = None,
        pvi_input:  Optional[PVIInput]  = None,
        lpr_input:  Optional[LPRInput]  = None,
        cchi_input: Optional[CCHIInput] = None,
    ) -> PolitigonCard:
        return PolitigonCard(
            name=name,
            vmm  = self._vmm.score(vmm_input)   if vmm_input  else None,
            gfs  = self._gfs.score(gfs_input)   if gfs_input  else None,
            plsi = self._plsi.score(plsi_input) if plsi_input else None,
            svss = self._svss.score(svss_input) if svss_input else None,
            pvi  = self._pvi.score(pvi_input)   if pvi_input  else None,
            lpr  = self._lpr.score(lpr_input)   if lpr_input  else None,
            cchi = self._cchi.score(cchi_input) if cchi_input else None,
        )
