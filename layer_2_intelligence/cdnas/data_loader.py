"""CDNAS — Data Loader."""
from __future__ import annotations
from .models import CDNASRegistry, NarrativeCultureRecord, ARRecord, CCTSRecord, LIRecord, CultureRegion


def populate_cdnas_registry(r: CDNASRegistry) -> None:
    _seed_pairs(r); _seed_ar(r); _seed_ccts(r); _seed_li(r)


def _seed_pairs(r: CDNASRegistry) -> None:
    for p in [
        NarrativeCultureRecord("ukraine_war_western",   "Ukraine War — Western Framing",   CultureRegion.WESTERN,      "Sovereignty/democracy framing for Russia-Ukraine conflict.",        "Ukraine/NATO",  2022),
        NarrativeCultureRecord("ukraine_war_global_south","Ukraine War — Global South",     CultureRegion.GLOBAL_SOUTH, "Non-aligned, proxy war, and sanctions impact framing.",             "Russia/China",  2022),
        NarrativeCultureRecord("us_election_latam",     "US Election — Latin America",      CultureRegion.LATAM,        "US election framing through lens of democracy/authoritarianism.",   "US media",      2024),
        NarrativeCultureRecord("ai_risk_europe",        "AI Risk — European Framing",       CultureRegion.EUROPE,       "AI governance and existential risk framing in EU regulatory context.","Tech media",   2023),
        NarrativeCultureRecord("climate_africa",        "Climate Crisis — African Framing", CultureRegion.AFRICA,       "Climate justice framing emphasizing colonial responsibility.",        "NGO/intl media",2023),
        NarrativeCultureRecord("populism_latam",        "Populism — Latin America",         CultureRegion.LATAM,        "Left/right populist narrative diffusion across LatAm nations.",      "Regional media",2022),
    ]:
        r.pairs[p.pair_id] = p


def _seed_ar(r: CDNASRegistry) -> None:
    # AR = (new_adopter_rate + spread_velocity + retention_rate) / 3
    for rec in [
        ARRecord("ukraine_war_western",    78, 82, 75),  # 78.33 RAPID
        ARRecord("ukraine_war_global_south",45,48, 42),  # 45.00 MODERATE
        ARRecord("us_election_latam",      62, 65, 58),  # 61.67 HIGH
        ARRecord("ai_risk_europe",         55, 60, 52),  # 55.67 HIGH
        ARRecord("climate_africa",         35, 38, 32),  # 35.00 MODERATE
        ARRecord("populism_latam",         72, 78, 75),  # 75.00 HIGH (boundary)
    ]:
        rec.derive(); r.ar_records[rec.pair_id] = rec


def _seed_ccts(r: CDNASRegistry) -> None:
    # CCTS = (language_adaptation + framing_adaptation + symbol_adaptation) / 3
    for rec in [
        CCTSRecord("ukraine_war_western",    85, 80, 78),  # 81.00 SEAMLESS
        CCTSRecord("ukraine_war_global_south",52,55, 48),  # 51.67 HIGH
        CCTSRecord("us_election_latam",      68, 72, 65),  # 68.33 HIGH
        CCTSRecord("ai_risk_europe",         75, 78, 72),  # 75.00 HIGH (boundary)
        CCTSRecord("climate_africa",         48, 45, 52),  # 48.33 MODERATE
        CCTSRecord("populism_latam",         70, 75, 68),  # 71.00 HIGH
    ]:
        rec.derive(); r.ccts_records[rec.pair_id] = rec


def _seed_li(r: CDNASRegistry) -> None:
    # LI = (local_references + local_influencers + local_media_coverage) / 3
    for rec in [
        LIRecord("ukraine_war_western",    70, 75, 72),  # 72.33 HIGH
        LIRecord("ukraine_war_global_south",40,35, 42),  # 39.00 MODERATE
        LIRecord("us_election_latam",      65, 62, 70),  # 65.67 HIGH
        LIRecord("ai_risk_europe",         60, 65, 58),  # 61.00 HIGH
        LIRecord("climate_africa",         30, 28, 25),  # 27.67 MODERATE
        LIRecord("populism_latam",         78, 82, 80),  # 80.00 DEEP
    ]:
        rec.derive(); r.li_records[rec.pair_id] = rec
