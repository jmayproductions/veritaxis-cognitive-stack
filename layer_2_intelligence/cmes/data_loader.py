"""
CMES — Concurrent Media Event System
Data Loader: seeds the CMESRegistry with pre-computed records
Reference window: Q2 2022 high-saturation U.S. news cycle
"""
from __future__ import annotations
from .models import (
    CMESRegistry, NarrativeRecord, AAIRecord, NCSRecord,
    DPSRecord, ASIRecord, NPSRecord, NVGRecord,
    NarrativeRole, ConcurrentArchetype,
)


def populate_cmes_registry(registry: CMESRegistry) -> None:
    _seed_narratives(registry)
    _seed_aai(registry)
    _seed_ncs(registry)
    _seed_dps(registry)
    _seed_asi(registry)
    _seed_nps(registry)
    _seed_nvg(registry)


# ─── Narratives ───────────────────────────────────────────────────────────────

def _seed_narratives(r: CMESRegistry) -> None:
    entries = [
        NarrativeRecord(
            narrative_id="jan6_committee_hearings",
            name="Jan 6 Committee Hearings",
            role=NarrativeRole.PRIMARY,
            archetype=ConcurrentArchetype.DOMINANT_NARRATIVE_OVERLOAD,
            description="Public televised hearings on the January 6th Capitol attack.",
            category="Politics / Legal",
        ),
        NarrativeRecord(
            narrative_id="roe_v_wade_leak",
            name="Roe v. Wade Draft Leak",
            role=NarrativeRole.PRIMARY,
            archetype=ConcurrentArchetype.DOMINANT_NARRATIVE_OVERLOAD,
            description="Leaked SCOTUS draft overturning Roe v. Wade dominates national media.",
            category="Politics / Law",
        ),
        NarrativeRecord(
            narrative_id="ukraine_aid_package",
            name="Ukraine Aid Package Debate",
            role=NarrativeRole.SECONDARY,
            archetype=ConcurrentArchetype.ECHO_AMPLIFICATION,
            description="Congressional debate over military and economic aid to Ukraine.",
            category="Foreign Policy",
        ),
        NarrativeRecord(
            narrative_id="twitter_elon_acquisition",
            name="Elon Twitter Acquisition",
            role=NarrativeRole.SECONDARY,
            archetype=ConcurrentArchetype.DISTRACTION_PAIRING,
            description="Elon Musk's offer to acquire Twitter drives media saturation.",
            category="Technology / Business",
        ),
        NarrativeRecord(
            narrative_id="baby_formula_shortage",
            name="Baby Formula Shortage",
            role=NarrativeRole.SUPPRESSED,
            archetype=ConcurrentArchetype.SIGNAL_BURIAL,
            description="Critical shortage of infant formula affects millions of families.",
            category="Public Health / Domestic",
        ),
        NarrativeRecord(
            narrative_id="fbi_mar_a_lago_raid",
            name="FBI Mar-a-Lago Raid",
            role=NarrativeRole.PRIMARY,
            archetype=ConcurrentArchetype.STAGGERED_RELEASE,
            description="FBI executes search warrant at Trump's Mar-a-Lago estate.",
            category="Politics / Legal",
        ),
        NarrativeRecord(
            narrative_id="fed_interest_rate_hike",
            name="Fed Interest Rate Hike",
            role=NarrativeRole.SUPPRESSED,
            archetype=ConcurrentArchetype.SIGNAL_BURIAL,
            description="Federal Reserve aggressively raises rates amid inflation crisis.",
            category="Economics / Finance",
        ),
        NarrativeRecord(
            narrative_id="monkeypox_outbreak",
            name="Monkeypox Outbreak",
            role=NarrativeRole.SECONDARY,
            archetype=ConcurrentArchetype.NARRATIVE_FLOODING,
            description="Emerging global monkeypox outbreak draws public health coverage.",
            category="Public Health",
        ),
        NarrativeRecord(
            narrative_id="hunter_biden_laptop_ii",
            name="Hunter Biden Laptop Resurfacing",
            role=NarrativeRole.SUPPRESSED,
            archetype=ConcurrentArchetype.SIGNAL_BURIAL,
            description="Legacy media reconsideration of the Hunter Biden laptop story.",
            category="Politics",
        ),
    ]
    for n in entries:
        r.narratives[n.narrative_id] = n


# ─── AAI ─────────────────────────────────────────────────────────────────────

def _seed_aai(r: CMESRegistry) -> None:
    raw_entries = [
        AAIRecord("jan6_committee_hearings",  engagement=78, reach=85, coverage_weight=82),
        AAIRecord("roe_v_wade_leak",          engagement=88, reach=92, coverage_weight=90),
        AAIRecord("ukraine_aid_package",      engagement=62, reach=70, coverage_weight=65),
        AAIRecord("twitter_elon_acquisition", engagement=72, reach=80, coverage_weight=75),
        AAIRecord("baby_formula_shortage",    engagement=30, reach=25, coverage_weight=22),
        AAIRecord("fbi_mar_a_lago_raid",      engagement=65, reach=72, coverage_weight=68),
        AAIRecord("fed_interest_rate_hike",   engagement=15, reach=18, coverage_weight=12),
        AAIRecord("monkeypox_outbreak",       engagement=45, reach=50, coverage_weight=48),
        AAIRecord("hunter_biden_laptop_ii",   engagement=22, reach=20, coverage_weight=18),
    ]
    total_raw = sum(e.engagement + e.reach + e.coverage_weight for e in raw_entries)
    for rec in raw_entries:
        rec.derive(total_raw)
        r.aai_records[rec.narrative_id] = rec


# ─── NCS ─────────────────────────────────────────────────────────────────────

def _seed_ncs(r: CMESRegistry) -> None:
    pairs = [
        NCSRecord("jan6_vs_roe",          "jan6_committee_hearings",  "roe_v_wade_leak",        45, 88, 72),
        NCSRecord("roe_vs_twitter",        "roe_v_wade_leak",          "twitter_elon_acquisition",30, 75, 68),
        NCSRecord("jan6_vs_fbi_raid",      "jan6_committee_hearings",  "fbi_mar_a_lago_raid",    70, 65, 80),
        NCSRecord("twitter_vs_hunter",     "twitter_elon_acquisition", "hunter_biden_laptop_ii", 55, 70, 62),
        NCSRecord("baby_formula_vs_fed",   "baby_formula_shortage",    "fed_interest_rate_hike", 35, 80, 45),
        NCSRecord("roe_vs_ukraine",        "roe_v_wade_leak",          "ukraine_aid_package",    20, 85, 55),
        NCSRecord("fbi_raid_vs_hunter",    "fbi_mar_a_lago_raid",      "hunter_biden_laptop_ii", 82, 78, 88),
    ]
    for p in pairs:
        p.derive()
        r.ncs_records[p.pair_id] = p


# ─── DPS ─────────────────────────────────────────────────────────────────────

def _seed_dps(r: CMESRegistry) -> None:
    pairs = [
        DPSRecord("twitter_distracts_baby_formula",    "twitter_elon_acquisition", "baby_formula_shortage",   72, 78, 68, 80),
        DPSRecord("jan6_distracts_fed_rate",           "jan6_committee_hearings",  "fed_interest_rate_hike",  65, 70, 72, 75),
        DPSRecord("roe_distracts_ukraine",             "roe_v_wade_leak",          "ukraine_aid_package",     55, 65, 60, 58),
        DPSRecord("fbi_raid_distracts_hunter",         "fbi_mar_a_lago_raid",      "hunter_biden_laptop_ii",  80, 85, 78, 82),
        DPSRecord("monkeypox_distracts_baby_formula",  "monkeypox_outbreak",       "baby_formula_shortage",   60, 68, 55, 62),
    ]
    for p in pairs:
        p.derive()
        r.dps_records[p.pair_id] = p


# ─── ASI ─────────────────────────────────────────────────────────────────────

def _seed_asi(r: CMESRegistry) -> None:
    rec = ASIRecord(
        window_id="q2_2022_news_cycle",
        number_of_active_narratives=9,
        average_intensity=62.0,
        time_window=5.0,
    )
    rec.derive()
    r.asi_records[rec.window_id] = rec


# ─── NPS ─────────────────────────────────────────────────────────────────────

def _seed_nps(r: CMESRegistry) -> None:
    entries = [
        NPSRecord("jan6_committee_hearings",  impact_score=75, bsl=65, cross_domain_relevance=70, persistence=80),
        NPSRecord("roe_v_wade_leak",          impact_score=92, bsl=85, cross_domain_relevance=88, persistence=90),
        NPSRecord("ukraine_aid_package",      impact_score=80, bsl=78, cross_domain_relevance=82, persistence=75),
        NPSRecord("twitter_elon_acquisition", impact_score=40, bsl=30, cross_domain_relevance=45, persistence=55),
        NPSRecord("baby_formula_shortage",    impact_score=85, bsl=82, cross_domain_relevance=78, persistence=70),
        NPSRecord("fbi_mar_a_lago_raid",      impact_score=88, bsl=80, cross_domain_relevance=85, persistence=88),
        NPSRecord("fed_interest_rate_hike",   impact_score=90, bsl=88, cross_domain_relevance=92, persistence=85),
        NPSRecord("monkeypox_outbreak",       impact_score=65, bsl=62, cross_domain_relevance=70, persistence=60),
        NPSRecord("hunter_biden_laptop_ii",   impact_score=78, bsl=75, cross_domain_relevance=72, persistence=65),
    ]
    for rec in entries:
        rec.derive()
        r.nps_records[rec.narrative_id] = rec


# ─── NVG ─────────────────────────────────────────────────────────────────────

def _seed_nvg(r: CMESRegistry) -> None:
    for nid, nps_rec in r.nps_records.items():
        aai_pct = r.aai_records[nid].aai_pct
        rec = NVGRecord(
            narrative_id=nid,
            nps=nps_rec.nps,
            aai_pct=aai_pct,
        )
        rec.derive()
        r.nvg_records[nid] = rec
