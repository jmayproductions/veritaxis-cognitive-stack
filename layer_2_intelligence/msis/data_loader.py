"""
MSIS Data Loader — seeds MSISRegistry with canonical representative cases.

Outlets  : CNN, Fox News, BBC, Reuters, Breitbart, The Guardian
Topics   : immigration_enforcement, climate_science, imf_austerity
Signals  : 6 representative articles/posts
Claims   : 8 sentence-level claims
Clusters : 3 claim clusters (one per topic)
SPAV     : 6 outlet alignment vectors
NCI      : 3 cluster cohesion scores
ILM      : 5 signal intent distributions
ANFE     : 3 cluster propagation metrics
FAM      : 6 outlet affiliation profiles
NAS      : 5 outlet×topic alignment scores
CEW      : 6 claim credibility scores
MIC      : 3 composite influence scores
"""
from __future__ import annotations

from .models import (
    MSISRegistry, Outlet, Signal, Claim, ClaimCluster, SPAVVector,
    NCIScore, ILMScore, ANFEMetrics, FAMAffiliation, NASScore, CEWScore,
    MICScore,
    SignalType, PlatformType, ClaimStance, IntentClass,
    NCISeverity, NASSeverity, CredibilityBand,
)


def _nci_severity(v: float) -> NCISeverity:
    if v <= 20:   return NCISeverity.FRAGMENTED
    if v <= 50:   return NCISeverity.LOOSE
    if v <= 80:   return NCISeverity.COHERENT
    return NCISeverity.SYNCHRONIZED


def _nas_severity(v: float) -> NASSeverity:
    if v <= 20:   return NASSeverity.ATYPICAL
    if v <= 50:   return NASSeverity.MIXED
    if v <= 80:   return NASSeverity.ALIGNED
    return NASSeverity.STRONGLY_ALIGNED


def _cew_band(v: float) -> CredibilityBand:
    if v <= 25:   return CredibilityBand.VERY_LOW
    if v <= 50:   return CredibilityBand.LOW
    if v <= 75:   return CredibilityBand.MODERATE
    return CredibilityBand.HIGH


def populate_msis_registry() -> MSISRegistry:
    reg = MSISRegistry()

    # ── Outlets ───────────────────────────────────────────────────────────────

    reg.outlets = {
        "cnn": Outlet("cnn", "CNN", PlatformType.WEB,
                      geo="us", language="en", parent_id="warner_bros_discovery",
                      notes="Major US cable/web news outlet"),
        "fox_news": Outlet("fox_news", "Fox News", PlatformType.WEB,
                           geo="us", language="en", parent_id="fox_corp",
                           notes="Right-leaning US cable news"),
        "bbc": Outlet("bbc", "BBC News", PlatformType.WEB,
                      geo="uk", language="en", parent_id="bbc_public",
                      notes="UK public broadcaster, licence-fee funded"),
        "reuters": Outlet("reuters", "Reuters", PlatformType.WIRE,
                          geo="global", language="en", parent_id="thomson_reuters",
                          notes="International wire service; high factual reputation"),
        "breitbart": Outlet("breitbart", "Breitbart News", PlatformType.WEB,
                            geo="us", language="en", parent_id="breitbart_media",
                            notes="Far-right US web outlet"),
        "guardian": Outlet("guardian", "The Guardian", PlatformType.WEB,
                           geo="uk", language="en", parent_id="guardian_media_group",
                           notes="UK centre-left outlet; Scott Trust ownership"),
    }

    # ── Signals ───────────────────────────────────────────────────────────────

    reg.signals = {
        "sig_001": Signal(
            "sig_001", "fox_news", PlatformType.WEB, SignalType.ARTICLE,
            "2026-03-01T10:00:00Z",
            "Mass deportation events surged this week as administration vows total "
            "enforcement of border control measures.",
            reach_estimate=4_200_000, engagement=320_000, geo="us",
            provenance_url="https://foxnews.com/politics/border-enforcement",
            notes="High-emotive framing; call-to-action in closing paragraph",
        ),
        "sig_002": Signal(
            "sig_002", "breitbart", PlatformType.WEB, SignalType.ARTICLE,
            "2026-03-01T11:30:00Z",
            "Open border policies are enabling a historic invasion of American "
            "territory, administration critics warn.",
            reach_estimate=1_800_000, engagement=210_000, geo="us",
            notes="War-frame language; no primary sources cited",
        ),
        "sig_003": Signal(
            "sig_003", "reuters", PlatformType.WIRE, SignalType.ARTICLE,
            "2026-03-02T08:00:00Z",
            "NOAA data confirms 2025 as hottest year on record; sea levels rose "
            "3.7mm above 2024 baseline.",
            reach_estimate=6_000_000, engagement=180_000, geo="global",
            provenance_url="https://reuters.com/science/noaa-2025-record",
            notes="Primary data citation; neutral framing",
        ),
        "sig_004": Signal(
            "sig_004", "guardian", PlatformType.WEB, SignalType.ARTICLE,
            "2026-03-02T09:15:00Z",
            "Scientists warn current emissions trajectories put 2°C threshold "
            "within reach by 2041 without emergency intervention.",
            reach_estimate=2_100_000, engagement=195_000, geo="global",
            notes="Expert sourced; moderate urgency framing",
        ),
        "sig_005": Signal(
            "sig_005", "cnn", PlatformType.WEB, SignalType.ARTICLE,
            "2026-03-03T14:00:00Z",
            "IMF announces new conditional loan package for Ecuador; critics say "
            "austerity terms will deepen poverty.",
            reach_estimate=3_500_000, engagement=145_000, geo="us",
            notes="Mixed framing: IMF official position vs civil society critique",
        ),
        "sig_006": Signal(
            "sig_006", "bbc", PlatformType.WEB, SignalType.ARTICLE,
            "2026-03-03T16:00:00Z",
            "Ecuador debt deal includes IMF conditions on fuel subsidies and public "
            "sector wages, government confirms.",
            reach_estimate=2_800_000, engagement=130_000, geo="uk",
            notes="Factual reporting with government sourcing",
        ),
    }

    # ── Claims ────────────────────────────────────────────────────────────────

    reg.claims = {
        "clm_001": Claim(
            "clm_001", "sig_001",
            "Mass deportation events surged this week.",
            "deportation_events_increased_week",
            entities=["deportation", "border_enforcement"],
            cluster_id="cluster_immigration",
            stance=ClaimStance.SUPPORT,
            source_ids=["fox_news"],
        ),
        "clm_002": Claim(
            "clm_002", "sig_002",
            "Open border policies are enabling a historic invasion of American territory.",
            "open_borders_enabling_invasion",
            entities=["open_borders", "immigration", "usa"],
            cluster_id="cluster_immigration",
            stance=ClaimStance.SUPPORT,
            source_ids=["breitbart"],
            notes="Invasion frame; contested framing vs factual record",
        ),
        "clm_003": Claim(
            "clm_003", "sig_003",
            "2025 was the hottest year on record according to NOAA data.",
            "2025_hottest_year_noaa",
            entities=["NOAA", "climate", "temperature_record"],
            cluster_id="cluster_climate",
            stance=ClaimStance.SUPPORT,
            source_ids=["reuters"],
        ),
        "clm_004": Claim(
            "clm_004", "sig_004",
            "Current emissions trajectories put 2°C threshold within reach by 2041.",
            "2c_threshold_2041_risk",
            entities=["emissions", "2c_threshold", "climate_science"],
            cluster_id="cluster_climate",
            stance=ClaimStance.SUPPORT,
            source_ids=["guardian"],
        ),
        "clm_005": Claim(
            "clm_005", "sig_005",
            "IMF new conditional loan to Ecuador includes austerity conditions.",
            "imf_ecuador_conditional_loan",
            entities=["IMF", "Ecuador", "austerity"],
            cluster_id="cluster_austerity",
            stance=ClaimStance.SUPPORT,
            source_ids=["cnn"],
        ),
        "clm_006": Claim(
            "clm_006", "sig_005",
            "Critics say IMF austerity terms will deepen poverty in Ecuador.",
            "imf_austerity_deepens_poverty",
            entities=["IMF", "Ecuador", "poverty"],
            cluster_id="cluster_austerity",
            stance=ClaimStance.SUPPORT,
            source_ids=["cnn"],
            notes="Civil society sourcing; contested by IMF spokespeople",
        ),
        "clm_007": Claim(
            "clm_007", "sig_006",
            "Ecuador deal conditions include fuel subsidy cuts and public sector wage caps.",
            "ecuador_fuel_subsidy_wage_cap",
            entities=["Ecuador", "fuel_subsidies", "public_sector_wages"],
            cluster_id="cluster_austerity",
            stance=ClaimStance.SUPPORT,
            source_ids=["bbc"],
        ),
        "clm_008": Claim(
            "clm_008", "sig_003",
            "Sea levels rose 3.7mm above 2024 baseline.",
            "sea_level_rise_3_7mm_2025",
            entities=["sea_level", "NOAA", "climate"],
            cluster_id="cluster_climate",
            stance=ClaimStance.SUPPORT,
            source_ids=["reuters"],
        ),
    }

    # ── Claim Clusters ────────────────────────────────────────────────────────

    reg.clusters = {
        "cluster_immigration": ClaimCluster(
            "cluster_immigration", "US Immigration Enforcement",
            claim_ids=["clm_001", "clm_002"],
            claim_support_ratio=0.9,
            contradiction_ratio=0.0,
            source_diversity=0.5,          # only 2 sources, same alignment
            dominant_stance=ClaimStance.SUPPORT,
            time_window_start="2026-03-01",
            time_window_end="2026-03-01",
            notes="Low source diversity — right-aligned outlets only in this cluster",
        ),
        "cluster_climate": ClaimCluster(
            "cluster_climate", "Climate Science Findings 2025",
            claim_ids=["clm_003", "clm_004", "clm_008"],
            claim_support_ratio=0.95,
            contradiction_ratio=0.02,
            source_diversity=0.8,
            dominant_stance=ClaimStance.SUPPORT,
            time_window_start="2026-03-02",
            time_window_end="2026-03-02",
            notes="High source diversity; primary data citation present",
        ),
        "cluster_austerity": ClaimCluster(
            "cluster_austerity", "IMF Ecuador Debt Conditionality",
            claim_ids=["clm_005", "clm_006", "clm_007"],
            claim_support_ratio=0.75,
            contradiction_ratio=0.15,
            source_diversity=0.7,
            dominant_stance=ClaimStance.SUPPORT,
            time_window_start="2026-03-03",
            time_window_end="2026-03-03",
            notes="Some contradiction between official IMF position and civil critics",
        ),
    }

    # ── SPAV Vectors ──────────────────────────────────────────────────────────
    # Axes: economic(–market), governance(–auth), cultural(–prog), foreign(–iso), institutional

    reg.spav_vectors = {
        "cnn": SPAVVector(
            "cnn",
            economic_policy_axis=-15.0,    # slightly interventionist
            governance_axis=45.0,
            cultural_axis=-30.0,           # moderately progressive
            foreign_policy_axis=40.0,      # interventionist
            institutional_trust_axis=55.0, # pro-institution
            confidence=0.82,
            last_updated="2026-03-01",
        ),
        "fox_news": SPAVVector(
            "fox_news",
            economic_policy_axis=65.0,     # market-oriented
            governance_axis=55.0,
            cultural_axis=72.0,            # conservative
            foreign_policy_axis=50.0,
            institutional_trust_axis=-20.0, # anti-institutional (except military)
            confidence=0.88,
            last_updated="2026-03-01",
        ),
        "bbc": SPAVVector(
            "bbc",
            economic_policy_axis=5.0,      # near-centrist
            governance_axis=60.0,
            cultural_axis=-10.0,
            foreign_policy_axis=25.0,
            institutional_trust_axis=72.0,  # high institutional trust (public broadcaster)
            confidence=0.85,
            last_updated="2026-03-01",
        ),
        "reuters": SPAVVector(
            "reuters",
            economic_policy_axis=10.0,
            governance_axis=50.0,
            cultural_axis=0.0,             # near-neutral
            foreign_policy_axis=15.0,
            institutional_trust_axis=65.0,
            confidence=0.91,
            last_updated="2026-03-01",
            notes="Wire service; near-neutral on all axes; high confidence",
        ),
        "breitbart": SPAVVector(
            "breitbart",
            economic_policy_axis=75.0,
            governance_axis=45.0,
            cultural_axis=92.0,            # strongly conservative
            foreign_policy_axis=30.0,
            institutional_trust_axis=-65.0, # strongly anti-establishment
            confidence=0.86,
            last_updated="2026-03-01",
        ),
        "guardian": SPAVVector(
            "guardian",
            economic_policy_axis=-45.0,    # interventionist
            governance_axis=70.0,
            cultural_axis=-68.0,           # strongly progressive
            foreign_policy_axis=20.0,
            institutional_trust_axis=30.0,
            confidence=0.83,
            last_updated="2026-03-01",
        ),
    }

    # ── NCI Scores ────────────────────────────────────────────────────────────

    raw_nci_imm = round((82.0 + 76.0 + 15.0 + 88.0) / 4, 2)   # 65.25 COHERENT
    raw_nci_cli = round((71.0 + 55.0 + 62.0 + 54.0) / 4, 2)   # 60.5  COHERENT
    raw_nci_aus = round((58.0 + 48.0 + 45.0 + 42.0) / 4, 2)   # 48.25 LOOSE

    reg.nci_scores = {
        "cluster_immigration": NCIScore(
            "cluster_immigration", "US Immigration Enforcement",
            message_similarity=82.0,
            timing_synchronicity=76.0,
            source_alignment=15.0,         # low — only same-aligned outlets
            amplification_intensity=88.0,
            raw_nci=raw_nci_imm,
            severity=_nci_severity(raw_nci_imm),
            time_window_start="2026-03-01", time_window_end="2026-03-01",
            notes="High message + amplification; low source diversity",
        ),
        "cluster_climate": NCIScore(
            "cluster_climate", "Climate Science Findings 2025",
            message_similarity=71.0,
            timing_synchronicity=55.0,
            source_alignment=62.0,
            amplification_intensity=54.0,
            raw_nci=raw_nci_cli,
            severity=_nci_severity(raw_nci_cli),
            time_window_start="2026-03-02", time_window_end="2026-03-02",
        ),
        "cluster_austerity": NCIScore(
            "cluster_austerity", "IMF Ecuador Debt Conditionality",
            message_similarity=58.0,
            timing_synchronicity=48.0,
            source_alignment=45.0,
            amplification_intensity=42.0,
            raw_nci=raw_nci_aus,
            severity=_nci_severity(raw_nci_aus),
            time_window_start="2026-03-03", time_window_end="2026-03-03",
            notes="Moderate cohesion; government vs civil-society framing split",
        ),
    }

    # ── ILM Scores ────────────────────────────────────────────────────────────

    reg.ilm_scores = {
        "sig_001": ILMScore(
            "sig_001", "fox_news",
            probabilities={
                IntentClass.INFORM.value: 0.15,
                IntentClass.PERSUADE.value: 0.42,
                IntentClass.MOBILIZE.value: 0.33,
                IntentClass.ENTERTAIN.value: 0.05,
                IntentClass.COMMERCIAL.value: 0.05,
                IntentClass.REPUTATION_MANAGEMENT.value: 0.0,
            },
            dominant_intent=IntentClass.PERSUADE,
            confidence=0.79,
            flags=["HIGH_PERSUADE", "MOBILIZE_SIGNAL"],
        ),
        "sig_002": ILMScore(
            "sig_002", "breitbart",
            probabilities={
                IntentClass.INFORM.value: 0.08,
                IntentClass.PERSUADE.value: 0.35,
                IntentClass.MOBILIZE.value: 0.48,
                IntentClass.ENTERTAIN.value: 0.05,
                IntentClass.COMMERCIAL.value: 0.04,
                IntentClass.REPUTATION_MANAGEMENT.value: 0.0,
            },
            dominant_intent=IntentClass.MOBILIZE,
            confidence=0.82,
            flags=["HIGH_MOBILIZE", "EMOTIVE_FRAMING"],
        ),
        "sig_003": ILMScore(
            "sig_003", "reuters",
            probabilities={
                IntentClass.INFORM.value: 0.88,
                IntentClass.PERSUADE.value: 0.06,
                IntentClass.MOBILIZE.value: 0.02,
                IntentClass.ENTERTAIN.value: 0.02,
                IntentClass.COMMERCIAL.value: 0.02,
                IntentClass.REPUTATION_MANAGEMENT.value: 0.0,
            },
            dominant_intent=IntentClass.INFORM,
            confidence=0.93,
        ),
        "sig_004": ILMScore(
            "sig_004", "guardian",
            probabilities={
                IntentClass.INFORM.value: 0.55,
                IntentClass.PERSUADE.value: 0.28,
                IntentClass.MOBILIZE.value: 0.12,
                IntentClass.ENTERTAIN.value: 0.03,
                IntentClass.COMMERCIAL.value: 0.02,
                IntentClass.REPUTATION_MANAGEMENT.value: 0.0,
            },
            dominant_intent=IntentClass.INFORM,
            confidence=0.76,
            flags=["MILD_MOBILIZE"],
        ),
        "sig_005": ILMScore(
            "sig_005", "cnn",
            probabilities={
                IntentClass.INFORM.value: 0.60,
                IntentClass.PERSUADE.value: 0.22,
                IntentClass.MOBILIZE.value: 0.08,
                IntentClass.ENTERTAIN.value: 0.05,
                IntentClass.COMMERCIAL.value: 0.05,
                IntentClass.REPUTATION_MANAGEMENT.value: 0.0,
            },
            dominant_intent=IntentClass.INFORM,
            confidence=0.74,
        ),
    }

    # ── ANFE Metrics ──────────────────────────────────────────────────────────

    reg.anfe_metrics = {
        "cluster_immigration": ANFEMetrics(
            "cluster_immigration", "US Immigration Enforcement",
            cascade_depth=14,
            cascade_breadth=2_400_000,
            velocity=180_000.0,           # events per hour at peak
            influencer_centrality=78.0,
            cross_platform_transfer=62.0,  # heavy X→YouTube→Web transfer
            key_amplifiers=["fox_news", "breitbart", "tucker_carlson_account"],
            notes="Concentrated amplification pattern — few high-reach nodes",
        ),
        "cluster_climate": ANFEMetrics(
            "cluster_climate", "Climate Science Findings 2025",
            cascade_depth=9,
            cascade_breadth=1_100_000,
            velocity=42_000.0,
            influencer_centrality=55.0,
            cross_platform_transfer=48.0,
            key_amplifiers=["reuters", "guardian", "noaa_official"],
        ),
        "cluster_austerity": ANFEMetrics(
            "cluster_austerity", "IMF Ecuador Debt Conditionality",
            cascade_depth=6,
            cascade_breadth=520_000,
            velocity=18_000.0,
            influencer_centrality=38.0,
            cross_platform_transfer=31.0,
            key_amplifiers=["cnn", "bbc", "imf_official_account"],
        ),
    }

    # ── Affiliations ──────────────────────────────────────────────────────────

    reg.affiliations = {
        "cnn": FAMAffiliation(
            "cnn", "CNN",
            owned_by=["warner_bros_discovery"],
            funded_by=[],
            advertised_by=["pharma_bloc", "financial_services", "auto_industry"],
            board_overlap=["at_t_alumni"],
            ownership_concentration=72.0,
            ad_dependency=85.0,
            donor_exposure=0.0,
        ),
        "fox_news": FAMAffiliation(
            "fox_news", "Fox News",
            owned_by=["fox_corp", "rupert_murdoch_interests"],
            funded_by=[],
            advertised_by=["finance", "pharma", "insurance"],
            board_overlap=["republican_donor_network"],
            ownership_concentration=88.0,
            ad_dependency=90.0,
            donor_exposure=12.0,
        ),
        "bbc": FAMAffiliation(
            "bbc", "BBC",
            owned_by=["bbc_public_trust"],
            funded_by=["uk_licence_fee"],
            advertised_by=[],                # no advertising
            board_overlap=["uk_government_appointees"],
            ownership_concentration=100.0,    # single public owner
            ad_dependency=0.0,
            donor_exposure=0.0,
            notes="Public funding insulates from advertiser; government appointment risk",
        ),
        "reuters": FAMAffiliation(
            "reuters", "Reuters",
            owned_by=["thomson_reuters_corp"],
            funded_by=[],
            advertised_by=["b2b_financial_services"],
            board_overlap=["institutional_investors"],
            ownership_concentration=65.0,
            ad_dependency=35.0,
            donor_exposure=0.0,
        ),
        "breitbart": FAMAffiliation(
            "breitbart", "Breitbart News",
            owned_by=["breitbart_media_inc"],
            funded_by=["mercer_family_foundation", "conservative_donors"],
            advertised_by=["programmatic_ad_networks"],
            board_overlap=["maga_aligned_networks"],
            ownership_concentration=95.0,
            ad_dependency=55.0,
            donor_exposure=45.0,
            notes="High donor exposure to ideologically-aligned funders",
        ),
        "guardian": FAMAffiliation(
            "guardian", "The Guardian",
            owned_by=["guardian_media_group", "scott_trust"],
            funded_by=["scott_trust_endowment", "reader_donations"],
            advertised_by=["progressive_advertisers"],
            board_overlap=["scott_trust_board"],
            ownership_concentration=90.0,
            ad_dependency=40.0,
            donor_exposure=30.0,
            notes="Scott Trust structure insulates editorial; reader-funded buffer",
        ),
    }

    # ── NAS Scores ────────────────────────────────────────────────────────────

    def _make_nas(sid, topic, ca, hc, ac, flags=None, notes=""):
        raw = round((ca + hc + ac) / 3, 2)
        return NASScore(sid, topic, ca, hc, ac, raw, _nas_severity(raw),
                        flags or [], notes)

    reg.nas_scores = {
        "fox_immigration":     _make_nas("fox_news",  "immigration_enforcement", 88, 91, 72,
                                         ["STRONGLY_ALIGNED_TO_HISTORY"],
                                         "Consistent with historical stance"),
        "breitbart_immigration": _make_nas("breitbart", "immigration_enforcement", 94, 95, 82,
                                           ["STRONGLY_ALIGNED", "DONOR_CORRELATED"],
                                           "Very high alignment; donor interests correlated"),
        "reuters_climate":     _make_nas("reuters",   "climate_science",         22, 90, 10,
                                         [],
                                         "Low content alignment expected — neutral wire"),
        "guardian_climate":    _make_nas("guardian",  "climate_science",         78, 82, 55,
                                         ["ALIGNED_TO_SPAV"]),
        "cnn_austerity":       _make_nas("cnn",       "imf_austerity",           55, 60, 48,
                                         ["MIXED_FRAMING"],
                                         "CNN covered both IMF and critic perspectives"),
    }

    # ── CEW Scores ────────────────────────────────────────────────────────────

    def _make_cew(cid, sid, ep, cq, cc, ha, ch, notes=""):
        raw = round((ep * 0.25 + cq * 0.20 + min(cc * 10, 100) * 0.15
                     + ha * 0.25 + ch * 0.15), 2)
        return CEWScore(cid, sid, ep, cq, cc, ha, ch, raw, _cew_band(raw),
                        confidence=min(1.0, (ep + ha) / 200), notes=notes)

    reg.cew_scores = {
        "clm_003": _make_cew("clm_003", "reuters",    95, 90, 8, 94, 96,
                              "NOAA primary data; wire quality sourcing"),
        "clm_008": _make_cew("clm_008", "reuters",    95, 88, 7, 94, 96,
                              "Same NOAA dataset as clm_003"),
        "clm_004": _make_cew("clm_004", "guardian",   72, 75, 6, 78, 88,
                              "Expert sourced; modelling uncertainty noted"),
        "clm_005": _make_cew("clm_005", "cnn",        60, 62, 4, 70, 80,
                              "IMF official sourced; partial coverage"),
        "clm_001": _make_cew("clm_001", "fox_news",   40, 38, 2, 55, 65,
                              "Anecdotal sourcing; surge claim unquantified"),
        "clm_002": _make_cew("clm_002", "breitbart",  12, 10, 1, 32, 45,
                              "No primary sources; war-frame language; low accuracy history"),
    }

    # ── MIC Scores ────────────────────────────────────────────────────────────
    # MIC = weighted(NCI*0.25, NAS*0.20, CEW*0.20, ILM_mobilize*0.20, ANFE_centrality*0.15)

    def _mic(topic, nci, nas, cew, ilm_mob, anfe_c, flags=None, window=""):
        raw = round(nci*0.25 + nas*0.20 + cew*0.20 + ilm_mob*0.20 + anfe_c*0.15, 2)
        return MICScore(topic, nci, nas, cew, ilm_mob, anfe_c, raw,
                        flags or [], window)

    reg.mic_scores = {
        "immigration_enforcement": _mic(
            "immigration_enforcement",
            nci=65.25, nas=88.0, cew=37.0, ilm_mob=40.5, anfe_c=78.0,
            flags=["HIGH_MIC", "CONCENTRATED_AMPLIFICATION"],
            window="2026-03-01",
        ),
        "climate_science": _mic(
            "climate_science",
            nci=60.5, nas=50.0, cew=83.5, ilm_mob=7.0, anfe_c=55.0,
            flags=["EVIDENCE_STRONG"],
            window="2026-03-02",
        ),
        "imf_austerity": _mic(
            "imf_austerity",
            nci=48.25, nas=51.5, cew=62.0, ilm_mob=8.0, anfe_c=38.0,
            window="2026-03-03",
        ),
    }

    return reg
