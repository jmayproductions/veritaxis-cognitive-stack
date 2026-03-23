"""
NGIDS Data Loader (NGIDS-001 through NGIDS-007)
Populates NGIDSRegistry with 5 seeded narratives.
Values are starting priors derived from the spec — updated dynamically in production.

NOCr formula:
    credibility_score = (source_history + past_accuracy + transparency) / 3
                        * ((100 - affiliation_score) / 100)
NIS formula:
    raw_nis = (timing_anomaly + source_coordination + message_uniformity
               + early_amplification_spike) / 4
NAC velocity:
    k >= 0.6  → VIRAL_SPIKE
    k <  0.3  → SLOW_BURN
    else      → SUSTAINED_CAMPAIGN
"""
from __future__ import annotations

from layer_2_intelligence.ngids.models import (
    NGIDSRegistry,
    NarrativeRecord, FirstSignalRecord, NISScore,
    APMGraph, PropagationEdge, PropagationStage,
    NACCurve, NACClass,
    NOCrScore,
    ArchetypeRecord, InjectionArchetype,
    OriginType, EntryPoint,
)


def _nocr(sh: float, aff: float, pa: float, tr: float) -> float:
    return round((sh + pa + tr) / 3.0 * ((100.0 - aff) / 100.0), 2)


def _nis(ta: float, sc: float, mu: float, eas: float) -> float:
    return round((ta + sc + mu + eas) / 4.0, 2)


def populate_ngids_registry() -> NGIDSRegistry:
    reg = NGIDSRegistry()

    # ── NarrativeRecords ──────────────────────────────────────────────────────
    reg.narratives["immigration_wave"] = NarrativeRecord(
        narrative_id = "immigration_wave",
        title        = "Immigration Wave Crisis Narrative",
        cluster_id   = "cluster_immigration",   # MSIS link
        origin_type  = OriginType.SYNTHETIC,
        entry_point  = EntryPoint.PRESS_RELEASE,
        notes        = "Coordinated framing injected via think-tank PR pipeline",
    )
    reg.narratives["climate_denial"] = NarrativeRecord(
        narrative_id = "climate_denial",
        title        = "Climate Science Denial Campaign",
        cluster_id   = "cluster_climate",
        origin_type  = OriginType.CORPORATE,
        entry_point  = EntryPoint.PRESS_RELEASE,
        notes        = "Corporate-funded counter-narrative to climate consensus",
    )
    reg.narratives["austerity_framing"] = NarrativeRecord(
        narrative_id = "austerity_framing",
        title        = "IMF Austerity Framing",
        cluster_id   = "cluster_austerity",
        origin_type  = OriginType.INSTITUTIONAL,
        entry_point  = EntryPoint.PRESS_RELEASE,
        notes        = "Institutional top-down economic framing",
    )
    reg.narratives["vaccine_doubt"] = NarrativeRecord(
        narrative_id = "vaccine_doubt",
        title        = "Vaccine Safety Doubt Campaign",
        cluster_id   = "cluster_health",
        origin_type  = OriginType.SYNTHETIC,
        entry_point  = EntryPoint.ANONYMOUS_ACCOUNT,
        notes        = "Highly coordinated origin via anonymous account clusters",
    )
    reg.narratives["trade_war_narrative"] = NarrativeRecord(
        narrative_id = "trade_war_narrative",
        title        = "Trade War Economic Impact",
        cluster_id   = "cluster_economics",
        origin_type  = OriginType.JOURNALISTIC,
        entry_point  = EntryPoint.BREAKING_NEWS,
        notes        = "Organic investigative break by Reuters",
    )

    # ── FirstSignalRecords ────────────────────────────────────────────────────
    reg.first_signals["immigration_wave"] = FirstSignalRecord(
        narrative_id      = "immigration_wave",
        first_source      = "think_tank_anon",
        timestamp_iso     = "2026-03-01T06:00:00Z",
        confidence        = 0.78,
        candidate_sources = ["think_tank_anon", "fox_news", "breitbart"],
    )
    reg.first_signals["climate_denial"] = FirstSignalRecord(
        narrative_id      = "climate_denial",
        first_source      = "corporate_pr_agency",
        timestamp_iso     = "2026-03-02T08:00:00Z",
        confidence        = 0.72,
        candidate_sources = ["corporate_pr_agency", "breitbart", "fossil_fuel_lobby"],
    )
    reg.first_signals["austerity_framing"] = FirstSignalRecord(
        narrative_id      = "austerity_framing",
        first_source      = "imf_press_office",
        timestamp_iso     = "2026-03-03T09:00:00Z",
        confidence        = 0.91,
        candidate_sources = ["imf_press_office", "reuters"],
    )
    reg.first_signals["vaccine_doubt"] = FirstSignalRecord(
        narrative_id      = "vaccine_doubt",
        first_source      = "anonymous_cluster",
        timestamp_iso     = "2026-03-04T02:00:00Z",
        confidence        = 0.55,
        candidate_sources = ["anonymous_cluster", "social_fringe_accts"],
        flags             = ["LOW_CONFIDENCE_ORIGIN"],
    )
    reg.first_signals["trade_war_narrative"] = FirstSignalRecord(
        narrative_id      = "trade_war_narrative",
        first_source      = "reuters",
        timestamp_iso     = "2026-03-05T10:00:00Z",
        confidence        = 0.96,
        candidate_sources = ["reuters"],
    )

    # ── NISScores ────────────────────────────────────────────────────────────
    # NIS = (timing_anomaly + source_coordination + message_uniformity + early_amplification_spike) / 4
    reg.nis_scores["immigration_wave"] = NISScore(
        narrative_id              = "immigration_wave",
        timing_anomaly            = 70.0,
        source_coordination       = 75.0,
        message_uniformity        = 68.0,
        early_amplification_spike = 80.0,
        raw_nis                   = _nis(70.0, 75.0, 68.0, 80.0),   # 73.25
        flags                     = ["COORDINATED_INDICATORS"],
    )
    reg.nis_scores["climate_denial"] = NISScore(
        narrative_id              = "climate_denial",
        timing_anomaly            = 60.0,
        source_coordination       = 65.0,
        message_uniformity        = 70.0,
        early_amplification_spike = 55.0,
        raw_nis                   = _nis(60.0, 65.0, 70.0, 55.0),   # 62.5
        flags                     = ["COORDINATED_INDICATORS"],
    )
    reg.nis_scores["austerity_framing"] = NISScore(
        narrative_id              = "austerity_framing",
        timing_anomaly            = 25.0,
        source_coordination       = 20.0,
        message_uniformity        = 30.0,
        early_amplification_spike = 18.0,
        raw_nis                   = _nis(25.0, 20.0, 30.0, 18.0),   # 23.25
        flags                     = ["MIXED_SIGNALS"],
    )
    reg.nis_scores["vaccine_doubt"] = NISScore(
        narrative_id              = "vaccine_doubt",
        timing_anomaly            = 85.0,
        source_coordination       = 80.0,
        message_uniformity        = 78.0,
        early_amplification_spike = 90.0,
        raw_nis                   = _nis(85.0, 80.0, 78.0, 90.0),   # 83.25
        flags                     = ["HIGHLY_SYNCHRONIZED"],
    )
    reg.nis_scores["trade_war_narrative"] = NISScore(
        narrative_id              = "trade_war_narrative",
        timing_anomaly            = 10.0,
        source_coordination       = 5.0,
        message_uniformity        = 12.0,
        early_amplification_spike = 8.0,
        raw_nis                   = _nis(10.0, 5.0, 12.0, 8.0),     # 8.75
        flags                     = ["LIKELY_ORGANIC"],
    )

    # ── APMGraphs (PropagationEdge fields: source, target, from_stage, to_stage, time_delta_hours) ─
    S = PropagationStage
    reg.apm_graphs["immigration_wave"] = APMGraph(
        narrative_id             = "immigration_wave",
        origin_node              = "think_tank_anon",
        stages_observed          = [S.ORIGIN_NODE, S.EARLY_AMPLIFIER, S.MID_TIER, S.MAINSTREAM, S.FEEDBACK_LOOP],
        edges                    = [
            PropagationEdge("think_tank_anon", "fox_news",     S.ORIGIN_NODE,     S.EARLY_AMPLIFIER, 2.0),
            PropagationEdge("fox_news",        "breitbart",    S.EARLY_AMPLIFIER, S.MID_TIER,        6.0),
            PropagationEdge("breitbart",       "cnn",          S.MID_TIER,        S.MAINSTREAM,      10.0),
            PropagationEdge("cnn",             "social_media", S.MAINSTREAM,      S.FEEDBACK_LOOP,   18.0),
        ],
        time_to_mainstream_hours = 18.0,
        amplifier_centrality     = 75.0,
        cross_tier_flow          = 82.0,
        direction                = "top_down",
        flags                    = ["RAPID_TIER_CROSSING"],
    )
    reg.apm_graphs["climate_denial"] = APMGraph(
        narrative_id             = "climate_denial",
        origin_node              = "corporate_pr_agency",
        stages_observed          = [S.ORIGIN_NODE, S.EARLY_AMPLIFIER, S.MID_TIER, S.MAINSTREAM],
        edges                    = [
            PropagationEdge("corporate_pr_agency", "breitbart",  S.ORIGIN_NODE,     S.EARLY_AMPLIFIER, 3.0),
            PropagationEdge("breitbart",           "fox_news",   S.EARLY_AMPLIFIER, S.MID_TIER,        12.0),
            PropagationEdge("fox_news",            "cnn",        S.MID_TIER,        S.MAINSTREAM,      48.0),
        ],
        time_to_mainstream_hours = 48.0,
        amplifier_centrality     = 65.0,
        cross_tier_flow          = 55.0,
        direction                = "top_down",
    )
    reg.apm_graphs["austerity_framing"] = APMGraph(
        narrative_id             = "austerity_framing",
        origin_node              = "imf_press_office",
        stages_observed          = [S.ORIGIN_NODE, S.EARLY_AMPLIFIER, S.MAINSTREAM, S.FEEDBACK_LOOP],
        edges                    = [
            PropagationEdge("imf_press_office", "reuters", S.ORIGIN_NODE,     S.EARLY_AMPLIFIER, 1.0),
            PropagationEdge("reuters",          "nyt",     S.EARLY_AMPLIFIER, S.MAINSTREAM,      24.0),
            PropagationEdge("nyt",              "bbc",     S.MAINSTREAM,      S.FEEDBACK_LOOP,   72.0),
        ],
        time_to_mainstream_hours = 24.0,
        amplifier_centrality     = 55.0,
        cross_tier_flow          = 70.0,
        direction                = "top_down",
    )
    reg.apm_graphs["vaccine_doubt"] = APMGraph(
        narrative_id             = "vaccine_doubt",
        origin_node              = "anonymous_cluster",
        stages_observed          = [S.ORIGIN_NODE, S.EARLY_AMPLIFIER, S.MID_TIER, S.MAINSTREAM, S.FEEDBACK_LOOP],
        edges                    = [
            PropagationEdge("anonymous_cluster", "social_fringe", S.ORIGIN_NODE,     S.EARLY_AMPLIFIER, 1.0),
            PropagationEdge("social_fringe",     "jre",           S.EARLY_AMPLIFIER, S.MID_TIER,        8.0),
            PropagationEdge("jre",               "fox_news",      S.MID_TIER,        S.MAINSTREAM,      36.0),
            PropagationEdge("fox_news",          "cnn",           S.MAINSTREAM,      S.FEEDBACK_LOOP,   72.0),
        ],
        time_to_mainstream_hours = 36.0,
        amplifier_centrality     = 35.0,
        cross_tier_flow          = 90.0,
        direction                = "bottom_up",
        flags                    = ["DELAYED_MAINSTREAM_ADOPTION"],
    )
    reg.apm_graphs["trade_war_narrative"] = APMGraph(
        narrative_id             = "trade_war_narrative",
        origin_node              = "reuters",
        stages_observed          = [S.ORIGIN_NODE, S.EARLY_AMPLIFIER, S.MAINSTREAM, S.FEEDBACK_LOOP],
        edges                    = [
            PropagationEdge("reuters", "nyt", S.ORIGIN_NODE,     S.EARLY_AMPLIFIER, 3.0),
            PropagationEdge("nyt",     "bbc", S.EARLY_AMPLIFIER, S.MAINSTREAM,      12.0),
            PropagationEdge("bbc",     "cnn", S.MAINSTREAM,      S.FEEDBACK_LOOP,   36.0),
        ],
        time_to_mainstream_hours = 12.0,
        amplifier_centrality     = 80.0,
        cross_tier_flow          = 65.0,
        direction                = "bottom_up",
    )

    # ── NACCurves ─────────────────────────────────────────────────────────────
    # velocity: k>=0.6 VIRAL, k<0.3 SLOW_BURN, else SUSTAINED
    reg.nac_curves["immigration_wave"] = NACCurve(
        narrative_id      = "immigration_wave",
        k                 = 0.80,
        t0                = 12.0,
        L                 = 45.0,
        predicted_reach_m = 44.1,
        velocity_class    = NACClass.VIRAL_SPIKE,
    )
    reg.nac_curves["climate_denial"] = NACCurve(
        narrative_id      = "climate_denial",
        k                 = 0.40,
        t0                = 48.0,
        L                 = 12.0,
        predicted_reach_m = 11.8,
        velocity_class    = NACClass.SUSTAINED_CAMPAIGN,
    )
    reg.nac_curves["austerity_framing"] = NACCurve(
        narrative_id      = "austerity_framing",
        k                 = 0.20,
        t0                = 72.0,
        L                 = 8.0,
        predicted_reach_m = 7.8,
        velocity_class    = NACClass.SLOW_BURN,
    )
    reg.nac_curves["vaccine_doubt"] = NACCurve(
        narrative_id      = "vaccine_doubt",
        k                 = 1.20,
        t0                = 8.0,
        L                 = 60.0,
        predicted_reach_m = 58.8,
        velocity_class    = NACClass.VIRAL_SPIKE,
    )
    reg.nac_curves["trade_war_narrative"] = NACCurve(
        narrative_id      = "trade_war_narrative",
        k                 = 0.22,
        t0                = 36.0,
        L                 = 20.0,
        predicted_reach_m = 19.6,
        velocity_class    = NACClass.SLOW_BURN,
    )

    # ── NOCrScores ────────────────────────────────────────────────────────────
    # credibility = (source_history + past_accuracy + transparency)/3 * ((100-affiliation)/100)
    reg.nocr_scores["immigration_wave"] = NOCrScore(
        narrative_id      = "immigration_wave",
        source_id         = "think_tank_anon",
        source_history    = 35.0,
        affiliation_score = 80.0,
        past_accuracy     = 30.0,
        transparency      = 20.0,
        credibility_score = _nocr(35.0, 80.0, 30.0, 20.0),    # ≈ 5.67
        flags             = ["LOW_CREDIBILITY_ORIGIN", "HIGH_AFFILIATION_RISK"],
    )
    reg.nocr_scores["climate_denial"] = NOCrScore(
        narrative_id      = "climate_denial",
        source_id         = "corporate_pr_agency",
        source_history    = 20.0,
        affiliation_score = 85.0,
        past_accuracy     = 18.0,
        transparency      = 10.0,
        credibility_score = _nocr(20.0, 85.0, 18.0, 10.0),    # ≈ 2.4
        flags             = ["LOW_CREDIBILITY_ORIGIN", "HIGH_AFFILIATION_RISK"],
    )
    reg.nocr_scores["austerity_framing"] = NOCrScore(
        narrative_id      = "austerity_framing",
        source_id         = "imf_press_office",
        source_history    = 88.0,
        affiliation_score = 15.0,
        past_accuracy     = 85.0,
        transparency      = 82.0,
        credibility_score = _nocr(88.0, 15.0, 85.0, 82.0),    # ≈ 72.25
        notes             = "Institutional credibility partially offset by political context",
    )
    reg.nocr_scores["vaccine_doubt"] = NOCrScore(
        narrative_id      = "vaccine_doubt",
        source_id         = "anonymous_cluster",
        source_history    = 5.0,
        affiliation_score = 80.0,
        past_accuracy     = 8.0,
        transparency      = 2.0,
        credibility_score = _nocr(5.0, 80.0, 8.0, 2.0),       # 1.0
        flags             = ["LOW_CREDIBILITY_ORIGIN", "ANONYMOUS_SOURCE"],
    )
    reg.nocr_scores["trade_war_narrative"] = NOCrScore(
        narrative_id      = "trade_war_narrative",
        source_id         = "reuters",
        source_history    = 92.0,
        affiliation_score = 3.0,
        past_accuracy     = 94.0,
        transparency      = 90.0,
        credibility_score = _nocr(92.0, 3.0, 94.0, 90.0),     # ≈ 89.24
    )

    # ── ArchetypeRecords ──────────────────────────────────────────────────────
    # top_down + viral → SHOCK_DROP | top_down + non-viral → TOP_DOWN
    # bottom_up + nis>=80 → STEALTH_SEEDING | bottom_up → BOTTOM_UP | hybrid → HYBRID_LOOP
    reg.archetype_records["immigration_wave"] = ArchetypeRecord(
        narrative_id = "immigration_wave",
        archetype    = InjectionArchetype.SHOCK_DROP,
        confidence   = 0.82,
        evidence     = "top_down direction + VIRAL_SPIKE NAC + NIS=73.25",
    )
    reg.archetype_records["climate_denial"] = ArchetypeRecord(
        narrative_id = "climate_denial",
        archetype    = InjectionArchetype.TOP_DOWN,
        confidence   = 0.78,
        evidence     = "top_down direction + SUSTAINED_CAMPAIGN NAC + NIS=62.5",
    )
    reg.archetype_records["austerity_framing"] = ArchetypeRecord(
        narrative_id = "austerity_framing",
        archetype    = InjectionArchetype.TOP_DOWN,
        confidence   = 0.88,
        evidence     = "top_down direction + SLOW_BURN NAC + NIS=23.25",
    )
    reg.archetype_records["vaccine_doubt"] = ArchetypeRecord(
        narrative_id = "vaccine_doubt",
        archetype    = InjectionArchetype.STEALTH_SEEDING,
        confidence   = 0.85,
        evidence     = "bottom_up direction + NIS=83.25 (highly synchronized, anonymous origin)",
    )
    reg.archetype_records["trade_war_narrative"] = ArchetypeRecord(
        narrative_id = "trade_war_narrative",
        archetype    = InjectionArchetype.BOTTOM_UP,
        confidence   = 0.94,
        evidence     = "bottom_up direction + SLOW_BURN NAC + NIS=8.75 (likely organic)",
    )

    return reg
