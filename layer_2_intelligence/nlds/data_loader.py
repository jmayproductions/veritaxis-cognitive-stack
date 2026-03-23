"""NLDS — Data Loader."""
from __future__ import annotations
from .models import NLDSRegistry, NarrativeRecord, HLRecord, DRRecord, RPRecord, LifecycleStage


def populate_nlds_registry(r: NLDSRegistry) -> None:
    _seed_narratives(r); _seed_hl(r); _seed_dr(r); _seed_rp(r)


def _seed_narratives(r: NLDSRegistry) -> None:
    for n in [
        NarrativeRecord("russiagate_narrative",   "Russiagate Conspiracy Narrative",  LifecycleStage.RESIDUAL,  "Trump-Russia election interference narrative in residual phase.", 2016, "Cable news"),
        NarrativeRecord("covid_lab_leak",         "COVID-19 Lab Leak Hypothesis",     LifecycleStage.PEAK,      "Lab leak theory cycling between suppression and peak attention.",  2020, "Social media/print"),
        NarrativeRecord("qanon_narrative",        "QAnon Conspiracy Narrative",       LifecycleStage.DECLINE,   "Deep state/cabal narrative declining after Jan 6 deplatforming.", 2017, "Social media"),
        NarrativeRecord("climate_emergency",      "Climate Emergency Framing",        LifecycleStage.GROWTH,    "Escalating climate crisis framing growing in mainstream media.",  2018, "All media"),
        NarrativeRecord("ai_threat_narrative",    "AI Existential Threat Narrative",  LifecycleStage.EMERGENCE, "Emerging AI safety/extinction risk narrative in early growth.",    2023, "Tech media"),
        NarrativeRecord("great_replacement_theory","Great Replacement Theory",        LifecycleStage.GROWTH,    "White nationalist demographic replacement conspiracy growing.",   2017, "Alt-right/social media"),
        NarrativeRecord("stolen_election_2020",   "Stolen Election 2020 Narrative",  LifecycleStage.RESIDUAL,  "Claims of widespread 2020 election fraud in residual persistence.",2020, "Right-wing media"),
    ]:
        r.narratives[n.narrative_id] = n


def _seed_hl(r: NLDSRegistry) -> None:
    # HL = (media_persistence + audience_recall + search_volume_stability) / 3
    for rec in [
        HLRecord("russiagate_narrative",    55, 60, 52),  # 55.67 SUSTAINED
        HLRecord("covid_lab_leak",          70, 75, 68),  # 71.00 SUSTAINED
        HLRecord("qanon_narrative",         35, 38, 32),  # 35.00 TRANSIENT
        HLRecord("climate_emergency",       78, 82, 80),  # 80.00 PERSISTENT
        HLRecord("ai_threat_narrative",     82, 85, 88),  # 85.00 PERSISTENT
        HLRecord("great_replacement_theory",62, 65, 58),  # 61.67 SUSTAINED
        HLRecord("stolen_election_2020",    75, 78, 72),  # 75.00 SUSTAINED (boundary)
    ]:
        rec.derive(); r.hl_records[rec.narrative_id] = rec


def _seed_dr(r: NLDSRegistry) -> None:
    # DR = (daily_intensity_loss + share_rate_decline + engagement_drop) / 3
    for rec in [
        DRRecord("russiagate_narrative",    42, 38, 45),  # 41.67 MODERATE
        DRRecord("covid_lab_leak",          25, 28, 22),  # 25.00 SLOW (boundary)
        DRRecord("qanon_narrative",         72, 78, 75),  # 75.00 FAST (boundary)
        DRRecord("climate_emergency",       20, 22, 18),  # 20.00 SLOW
        DRRecord("ai_threat_narrative",     15, 18, 12),  # 15.00 SLOW
        DRRecord("great_replacement_theory",35, 30, 38),  # 34.33 MODERATE
        DRRecord("stolen_election_2020",    45, 48, 42),  # 45.00 MODERATE
    ]:
        rec.derive(); r.dr_records[rec.narrative_id] = rec


def _seed_rp(r: NLDSRegistry) -> None:
    # RP = (trigger_availability + dormant_audience_size + emotional_resonance) / 3
    for rec in [
        RPRecord("russiagate_narrative",    48, 52, 45),  # 48.33 MODERATE
        RPRecord("covid_lab_leak",          80, 82, 78),  # 80.00 VERY_HIGH
        RPRecord("qanon_narrative",         62, 65, 60),  # 62.33 HIGH
        RPRecord("climate_emergency",       70, 75, 72),  # 72.33 HIGH
        RPRecord("ai_threat_narrative",     78, 82, 80),  # 80.00 VERY_HIGH
        RPRecord("great_replacement_theory",72, 75, 70),  # 72.33 HIGH
        RPRecord("stolen_election_2020",    85, 88, 82),  # 85.00 VERY_HIGH
    ]:
        rec.derive(); r.rp_records[rec.narrative_id] = rec
