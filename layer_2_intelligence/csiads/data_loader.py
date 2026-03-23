"""
CSIADS data loader — 8 canonical comment ecosystem snapshots across 6 platforms.

Pre-computed expected values (lock these for tests):
  covid_vaccine_youtube:     AS=2.5    TPS=49.5   BCDS=83.25  TCS=0.1
  ukraine_war_reddit:        AS=52.5   TPS=67.0   BCDS=22.0   TCS=30.0
  climate_skeptic_x:         AS=25.83  TPS=47.75  BCDS=57.0   TCS=18.2
  election_fraud_facebook:   AS=0.0    TPS=82.5   BCDS=77.75  TCS=0.0
  economic_collapse_news:    AS=36.67  TPS=16.5   BCDS=13.25  TCS=61.2
  5g_conspiracy_forums:      AS=21.67  TPS=39.25  BCDS=42.0   TCS=11.0
  celebrity_scandal_youtube: AS=0.0    TPS=74.5   BCDS=73.25  TCS=0.0
  ai_regulation_reddit:      AS=53.33  TPS=21.25  BCDS=17.0   TCS=72.0

  system_as_avg   = 24.0625
  system_tps_avg  ≈ 49.781
  system_bcds_avg ≈ 48.188
  system_tcs_avg  = 24.0625
"""
from .models import (
    ASRecord, BCDSRecord, CommentArchetype,
    CSIADSRegistry, CSVRecord, EcosystemRecord,
    Platform, TCSRecord, TPSRecord,
)


def build_registry() -> CSIADSRegistry:
    reg = CSIADSRegistry()

    # ── 1. covid_vaccine_youtube — BOT_AMPLIFICATION ───────────────────────────
    # AS = (35+40+30+35-60-65)/6 = 15/6 = 2.5  BOT_FAKE
    # TPS = 60*.25+50*.20+55*.20+30*.15+45*.20 = 15+10+11+4.5+9 = 49.5  LOW
    # BCDS = 90*.30+85*.25+80*.25+75*.20 = 27+21.25+20+15 = 83.25  HIGH_COORD
    # TCS = 5*2/100 = 0.10  DISPERSED
    reg.add(
        EcosystemRecord(
            "covid_vaccine_youtube", "COVID Vaccine YouTube Comments",
            Platform.YOUTUBE, CommentArchetype.BOT_AMPLIFICATION,
            "Coordinated bot network flooding vaccine discussion with anti-vax narratives.",
            total_comments=142_000,
        ),
        ASRecord("covid_vaccine_youtube",
                 behavior_consistency=35.0, linguistic_naturalness=40.0,
                 account_history=30.0, interaction_pattern=35.0,
                 bot_signals=60.0, coordination_signals=65.0),
        TPSRecord("covid_vaccine_youtube",
                  extreme_emotional_language=60.0, repetition_across_threads=50.0,
                  engagement_baiting=55.0, off_topic_injection=30.0,
                  polarization_triggers=45.0),
        BCDSRecord("covid_vaccine_youtube",
                   posting_synchronicity=90.0, text_similarity=85.0,
                   account_creation_patterns=80.0, network_graph_density=75.0),
        CSVRecord("covid_vaccine_youtube",
                  positive_negative=30.0, trust_distrust=20.0,
                  fear_confidence=25.0, agreement_dissent=40.0),
        TCSRecord("covid_vaccine_youtube",
                  cluster_density=5.0, authenticity_weight=2.0),
    )

    # ── 2. ukraine_war_reddit — POLARIZED_DEBATE ───────────────────────────────
    # AS = (80+85+90+75-10-5)/6 = 315/6 = 52.5  LIKELY_REAL
    # TPS = 75*.25+65*.20+70*.20+35*.15+80*.20 = 18.75+13+14+5.25+16 = 67.0  MODERATE
    # BCDS = 20*.30+25*.25+15*.25+30*.20 = 6+6.25+3.75+6 = 22.0  ORGANIC
    # TCS = 60*50/100 = 30.0  WEAK_CONVERGENCE
    reg.add(
        EcosystemRecord(
            "ukraine_war_reddit", "Ukraine War Reddit Thread",
            Platform.REDDIT, CommentArchetype.POLARIZED_DEBATE,
            "Real users in heated authentic debate; two entrenched camps, low bot presence.",
            total_comments=87_500,
        ),
        ASRecord("ukraine_war_reddit",
                 behavior_consistency=80.0, linguistic_naturalness=85.0,
                 account_history=90.0, interaction_pattern=75.0,
                 bot_signals=10.0, coordination_signals=5.0),
        TPSRecord("ukraine_war_reddit",
                  extreme_emotional_language=75.0, repetition_across_threads=65.0,
                  engagement_baiting=70.0, off_topic_injection=35.0,
                  polarization_triggers=80.0),
        BCDSRecord("ukraine_war_reddit",
                   posting_synchronicity=20.0, text_similarity=25.0,
                   account_creation_patterns=15.0, network_graph_density=30.0),
        CSVRecord("ukraine_war_reddit",
                  positive_negative=40.0, trust_distrust=30.0,
                  fear_confidence=35.0, agreement_dissent=20.0),
        TCSRecord("ukraine_war_reddit",
                  cluster_density=60.0, authenticity_weight=50.0),
    )

    # ── 3. climate_skeptic_x — NARRATIVE_SEEDING ──────────────────────────────
    # AS = (60+65+55+60-40-45)/6 = 155/6 ≈ 25.833  SUSPICIOUS
    # TPS = 40*.25+55*.20+35*.20+65*.15+50*.20 = 10+11+7+9.75+10 = 47.75  LOW
    # BCDS = 55*.30+60*.25+50*.25+65*.20 = 16.5+15+12.5+13 = 57.0  MOD_COORD
    # TCS = 70*26/100 = 18.2  DISPERSED
    reg.add(
        EcosystemRecord(
            "climate_skeptic_x", "Climate Skeptic X/Twitter Network",
            Platform.TWITTER_X, CommentArchetype.NARRATIVE_SEEDING,
            "Semi-organic community seeding engineered climate doubt; mixed authenticity.",
            total_comments=63_200,
        ),
        ASRecord("climate_skeptic_x",
                 behavior_consistency=60.0, linguistic_naturalness=65.0,
                 account_history=55.0, interaction_pattern=60.0,
                 bot_signals=40.0, coordination_signals=45.0),
        TPSRecord("climate_skeptic_x",
                  extreme_emotional_language=40.0, repetition_across_threads=55.0,
                  engagement_baiting=35.0, off_topic_injection=65.0,
                  polarization_triggers=50.0),
        BCDSRecord("climate_skeptic_x",
                   posting_synchronicity=55.0, text_similarity=60.0,
                   account_creation_patterns=50.0, network_graph_density=65.0),
        CSVRecord("climate_skeptic_x",
                  positive_negative=35.0, trust_distrust=25.0,
                  fear_confidence=40.0, agreement_dissent=55.0),
        TCSRecord("climate_skeptic_x",
                  cluster_density=70.0, authenticity_weight=26.0),
    )

    # ── 4. election_fraud_facebook — TROLL_FLOODING ───────────────────────────
    # AS = (30+35+25+30-65-70)/6 = -15/6 → clamp to 0.0  BOT_FAKE
    # TPS = 90*.25+80*.20+85*.20+60*.15+90*.20 = 22.5+16+17+9+18 = 82.5  HIGH
    # BCDS = 75*.30+80*.25+85*.25+70*.20 = 22.5+20+21.25+14 = 77.75  HIGH_COORD
    # TCS = 10*0/100 = 0.0  DISPERSED
    reg.add(
        EcosystemRecord(
            "election_fraud_facebook", "Election Fraud Facebook Group",
            Platform.FACEBOOK, CommentArchetype.TROLL_FLOODING,
            "Heavy troll + bot presence manufacturing false consensus on election fraud.",
            total_comments=298_000,
        ),
        ASRecord("election_fraud_facebook",
                 behavior_consistency=30.0, linguistic_naturalness=35.0,
                 account_history=25.0, interaction_pattern=30.0,
                 bot_signals=65.0, coordination_signals=70.0),
        TPSRecord("election_fraud_facebook",
                  extreme_emotional_language=90.0, repetition_across_threads=80.0,
                  engagement_baiting=85.0, off_topic_injection=60.0,
                  polarization_triggers=90.0),
        BCDSRecord("election_fraud_facebook",
                   posting_synchronicity=75.0, text_similarity=80.0,
                   account_creation_patterns=85.0, network_graph_density=70.0),
        CSVRecord("election_fraud_facebook",
                  positive_negative=20.0, trust_distrust=10.0,
                  fear_confidence=20.0, agreement_dissent=30.0),
        TCSRecord("election_fraud_facebook",
                  cluster_density=10.0, authenticity_weight=0.0),
    )

    # ── 5. economic_collapse_news — ORGANIC_CONSENSUS ─────────────────────────
    # AS = (70+65+60+70-25-20)/6 = 220/6 ≈ 36.667  SUSPICIOUS
    # TPS = 20*.25+15*.20+20*.20+10*.15+15*.20 = 5+3+4+1.5+3 = 16.5  MINIMAL
    # BCDS = 10*.30+15*.25+10*.25+20*.20 = 3+3.75+2.5+4 = 13.25  ORGANIC
    # TCS = 85*72/100 = 61.2  MODERATE_CONVERGENCE
    reg.add(
        EcosystemRecord(
            "economic_collapse_news", "Economic Collapse News Comment Section",
            Platform.NEWS_SITE, CommentArchetype.ORGANIC_CONSENSUS,
            "Genuine public anxiety about economic indicators; organic convergence on shared concerns.",
            total_comments=41_000,
        ),
        ASRecord("economic_collapse_news",
                 behavior_consistency=70.0, linguistic_naturalness=65.0,
                 account_history=60.0, interaction_pattern=70.0,
                 bot_signals=25.0, coordination_signals=20.0),
        TPSRecord("economic_collapse_news",
                  extreme_emotional_language=20.0, repetition_across_threads=15.0,
                  engagement_baiting=20.0, off_topic_injection=10.0,
                  polarization_triggers=15.0),
        BCDSRecord("economic_collapse_news",
                   posting_synchronicity=10.0, text_similarity=15.0,
                   account_creation_patterns=10.0, network_graph_density=20.0),
        CSVRecord("economic_collapse_news",
                  positive_negative=35.0, trust_distrust=45.0,
                  fear_confidence=30.0, agreement_dissent=65.0),
        TCSRecord("economic_collapse_news",
                  cluster_density=85.0, authenticity_weight=72.0),
    )

    # ── 6. 5g_conspiracy_forums — SUPPRESSED_DISCUSSION ───────────────────────
    # AS = (55+50+45+55-35-40)/6 = 130/6 ≈ 21.667  SUSPICIOUS
    # TPS = 35*.25+40*.20+30*.20+50*.15+45*.20 = 8.75+8+6+7.5+9 = 39.25  LOW
    # BCDS = 40*.30+45*.25+35*.25+50*.20 = 12+11.25+8.75+10 = 42.0  LOW_COORD
    # TCS = 50*22/100 = 11.0  DISPERSED
    reg.add(
        EcosystemRecord(
            "5g_conspiracy_forums", "5G Conspiracy Forums",
            Platform.FORUMS, CommentArchetype.SUPPRESSED_DISCUSSION,
            "Partially organic community discussing suppressed 5G concerns; low-moderate coordination.",
            total_comments=18_700,
        ),
        ASRecord("5g_conspiracy_forums",
                 behavior_consistency=55.0, linguistic_naturalness=50.0,
                 account_history=45.0, interaction_pattern=55.0,
                 bot_signals=35.0, coordination_signals=40.0),
        TPSRecord("5g_conspiracy_forums",
                  extreme_emotional_language=35.0, repetition_across_threads=40.0,
                  engagement_baiting=30.0, off_topic_injection=50.0,
                  polarization_triggers=45.0),
        BCDSRecord("5g_conspiracy_forums",
                   posting_synchronicity=40.0, text_similarity=45.0,
                   account_creation_patterns=35.0, network_graph_density=50.0),
        CSVRecord("5g_conspiracy_forums",
                  positive_negative=30.0, trust_distrust=20.0,
                  fear_confidence=30.0, agreement_dissent=60.0),
        TCSRecord("5g_conspiracy_forums",
                  cluster_density=50.0, authenticity_weight=22.0),
    )

    # ── 7. celebrity_scandal_youtube — TROLL_FLOODING ─────────────────────────
    # AS = (25+30+20+25-75-80)/6 = -55/6 → clamp to 0.0  BOT_FAKE
    # TPS = 85*.25+70*.20+80*.20+55*.15+75*.20 = 21.25+14+16+8.25+15 = 74.5  HIGH
    # BCDS = 80*.30+75*.25+70*.25+65*.20 = 24+18.75+17.5+13 = 73.25  MOD_COORD
    # TCS = 20*0/100 = 0.0  DISPERSED
    reg.add(
        EcosystemRecord(
            "celebrity_scandal_youtube", "Celebrity Scandal YouTube Comments",
            Platform.YOUTUBE, CommentArchetype.TROLL_FLOODING,
            "Entertainment-adjacent troll flooding drowning real reactions with manufactured outrage.",
            total_comments=512_000,
        ),
        ASRecord("celebrity_scandal_youtube",
                 behavior_consistency=25.0, linguistic_naturalness=30.0,
                 account_history=20.0, interaction_pattern=25.0,
                 bot_signals=75.0, coordination_signals=80.0),
        TPSRecord("celebrity_scandal_youtube",
                  extreme_emotional_language=85.0, repetition_across_threads=70.0,
                  engagement_baiting=80.0, off_topic_injection=55.0,
                  polarization_triggers=75.0),
        BCDSRecord("celebrity_scandal_youtube",
                   posting_synchronicity=80.0, text_similarity=75.0,
                   account_creation_patterns=70.0, network_graph_density=65.0),
        CSVRecord("celebrity_scandal_youtube",
                  positive_negative=40.0, trust_distrust=30.0,
                  fear_confidence=50.0, agreement_dissent=35.0),
        TCSRecord("celebrity_scandal_youtube",
                  cluster_density=20.0, authenticity_weight=0.0),
    )

    # ── 8. ai_regulation_reddit — ORGANIC_CONSENSUS ───────────────────────────
    # AS = (85+80+90+80-5-10)/6 = 320/6 ≈ 53.333  LIKELY_REAL
    # TPS = 25*.25+20*.20+15*.20+20*.15+25*.20 = 6.25+4+3+3+5 = 21.25  MINIMAL
    # BCDS = 15*.30+20*.25+10*.25+25*.20 = 4.5+5+2.5+5 = 17.0  ORGANIC
    # TCS = 90*80/100 = 72.0  MODERATE_CONVERGENCE
    reg.add(
        EcosystemRecord(
            "ai_regulation_reddit", "AI Regulation Reddit Discussion",
            Platform.REDDIT, CommentArchetype.ORGANIC_CONSENSUS,
            "High-quality organic Reddit debate on AI policy; strong theme convergence.",
            total_comments=29_300,
        ),
        ASRecord("ai_regulation_reddit",
                 behavior_consistency=85.0, linguistic_naturalness=80.0,
                 account_history=90.0, interaction_pattern=80.0,
                 bot_signals=5.0, coordination_signals=10.0),
        TPSRecord("ai_regulation_reddit",
                  extreme_emotional_language=25.0, repetition_across_threads=20.0,
                  engagement_baiting=15.0, off_topic_injection=20.0,
                  polarization_triggers=25.0),
        BCDSRecord("ai_regulation_reddit",
                   posting_synchronicity=15.0, text_similarity=20.0,
                   account_creation_patterns=10.0, network_graph_density=25.0),
        CSVRecord("ai_regulation_reddit",
                  positive_negative=60.0, trust_distrust=55.0,
                  fear_confidence=50.0, agreement_dissent=60.0),
        TCSRecord("ai_regulation_reddit",
                  cluster_density=90.0, authenticity_weight=80.0),
    )

    return reg
