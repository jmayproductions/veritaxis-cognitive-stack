"""ipmsis/data_loader.py — Pre-seeds IPMSISRegistry with entities, topics, and all scored records.

Entity registry: 7 independent creators + 5 mainstream institutional outlets (12 total)
Topic registry: 9 comparison topics
Scoring records: NFSI, VVS, NDI, NCD, SAB (9 each) + OJCS, ISI (2 each = per ecosystem)

All scores pre-computed. Scoring engine re-derives from components for validation.
"""
from __future__ import annotations

from .models import (
    IPMSISRegistry,
    MediaEntityRecord, MediaTopicRecord,
    MediaEcosystem,
    IndependentArchetype, MainstreamArchetype,
    NFSIRecord, NFSILevel,
    VVSRecord, VVSLevel,
    NDIRecord, NDILevel,
    NCDRecord, NCDLevel,
    OJCSRecord, OJCSLevel,
    ISIRecord, ISILevel,
    SABRecord, SABLevel,
)


def populate_ipmsis_registry(registry: IPMSISRegistry) -> None:
    """Seed all 9 tables."""
    _seed_entities(registry)
    _seed_topics(registry)
    _seed_nfsi(registry)
    _seed_vvs(registry)
    _seed_ndi(registry)
    _seed_ncd(registry)
    _seed_ojcs(registry)
    _seed_isi(registry)
    _seed_sab(registry)


# ── Entities ──────────────────────────────────────────────────────────────────

def _seed_entities(r: IPMSISRegistry) -> None:
    rows = [
        # ── Independent ecosystem (7) ─────────────────────────────────────────
        MediaEntityRecord(
            entity_id="tucker_carlson",
            name="Tucker Carlson",
            ecosystem=MediaEcosystem.INDEPENDENT,
            reach_estimate="15M+ monthly viewers",
            engagement_rate=78.0,
            platform_mix=["X", "YouTube", "Tucker Carlson Network"],
            content_format=["Long-form interview", "Documentary commentary"],
            archetype=IndependentArchetype.LONG_FORM_CONVERSATIONAL_ANALYSIS.value,
            notes="Largest independent political commentator by reach. Departed Fox News 2023.",
        ),
        MediaEntityRecord(
            entity_id="theo_von",
            name="Theo Von",
            ecosystem=MediaEcosystem.INDEPENDENT,
            reach_estimate="2M+ podcast listeners",
            engagement_rate=82.0,
            platform_mix=["Spotify", "YouTube", "X"],
            content_format=["Comedy podcast", "Long-form interview"],
            archetype=IndependentArchetype.AUDIENCE_FEEDBACK_LOOP.value,
            notes="Comedy-first format generates high audience resonance and cross-demographic reach.",
        ),
        MediaEntityRecord(
            entity_id="candace_owens",
            name="Candace Owens",
            ecosystem=MediaEcosystem.INDEPENDENT,
            reach_estimate="4M+ social followers",
            engagement_rate=75.0,
            platform_mix=["YouTube", "X", "Rumble", "CandaceShow.com"],
            content_format=["Commentary", "Interview", "Opinion series"],
            archetype=IndependentArchetype.SPECULATIVE_FRAMING.value,
            notes="High-engagement political commentary. Departed DailyWire 2024.",
        ),
        MediaEntityRecord(
            entity_id="tim_dillon",
            name="Tim Dillon",
            ecosystem=MediaEcosystem.INDEPENDENT,
            reach_estimate="800K+ podcast subscribers",
            engagement_rate=80.0,
            platform_mix=["Patreon", "YouTube", "Spotify", "X"],
            content_format=["Comedy commentary", "Satirical analysis", "Podcast"],
            archetype=IndependentArchetype.RAPID_NARRATIVE_EXPLORATION.value,
            notes="Satire-driven rapid narrative iteration. High audience loyalty and retention.",
        ),
        MediaEntityRecord(
            entity_id="ian_carroll",
            name="Ian Carroll",
            ecosystem=MediaEcosystem.INDEPENDENT,
            reach_estimate="500K+ subscribers",
            engagement_rate=72.0,
            platform_mix=["YouTube", "X"],
            content_format=["Investigative commentary", "Documentary-style analysis"],
            archetype=IndependentArchetype.SPECULATIVE_FRAMING.value,
            notes="Deep-dive investigative style with heavy primary source emphasis.",
        ),
        MediaEntityRecord(
            entity_id="valhalla_vft",
            name="Valhalla VFT",
            ecosystem=MediaEcosystem.INDEPENDENT,
            reach_estimate="2M+ subscribers",
            engagement_rate=85.0,
            platform_mix=["YouTube", "Rumble"],
            content_format=["Investigation", "Documentary", "Analysis"],
            archetype=IndependentArchetype.LONG_FORM_CONVERSATIONAL_ANALYSIS.value,
            notes="Long-form investigation format with audience-sourced leads and high evidence transparency.",
        ),
        MediaEntityRecord(
            entity_id="baron_coleman",
            name="Baron Coleman",
            ecosystem=MediaEcosystem.INDEPENDENT,
            reach_estimate="800K+ followers",
            engagement_rate=78.0,
            platform_mix=["YouTube", "X", "Rumble"],
            content_format=["Commentary", "Legal analysis", "Political theory"],
            archetype=IndependentArchetype.RAPID_NARRATIVE_EXPLORATION.value,
            notes="Rapid legal and political commentary. High cross-platform velocity.",
        ),
        # ── Mainstream ecosystem (5) ──────────────────────────────────────────
        MediaEntityRecord(
            entity_id="cnn_institutional",
            name="CNN Institutional Pundits",
            ecosystem=MediaEcosystem.MAINSTREAM,
            reach_estimate="1.5M nightly viewers",
            engagement_rate=42.0,
            platform_mix=["Cable TV", "CNN.com", "CNN+"],
            content_format=["News segment", "Panel discussion", "Breaking news"],
            archetype=MainstreamArchetype.CONSENSUS_FRAMING.value,
            notes="Institutional consensus-framing broadcaster. High editorial constraint.",
        ),
        MediaEntityRecord(
            entity_id="msnbc_institutional",
            name="MSNBC Institutional Hosts",
            ecosystem=MediaEcosystem.MAINSTREAM,
            reach_estimate="1.2M nightly viewers",
            engagement_rate=45.0,
            platform_mix=["Cable TV", "MSNBC.com"],
            content_format=["News segment", "Political commentary", "Panel"],
            archetype=MainstreamArchetype.INSTITUTIONAL_NARRATIVE_ALIGNMENT.value,
            notes="Strong institutional narrative alignment with progressive editorial framework.",
        ),
        MediaEntityRecord(
            entity_id="fox_news_institutional",
            name="Fox News Institutional Shows",
            ecosystem=MediaEcosystem.MAINSTREAM,
            reach_estimate="2.5M nightly viewers",
            engagement_rate=55.0,
            platform_mix=["Cable TV", "FoxNews.com"],
            content_format=["News segment", "Opinion show", "Panel discussion"],
            archetype=MainstreamArchetype.EDITORIAL_GATEKEEPING.value,
            notes="Highest cable viewership. Institutional format despite populist framing.",
        ),
        MediaEntityRecord(
            entity_id="nyt_opinion",
            name="New York Times Opinion",
            ecosystem=MediaEcosystem.MAINSTREAM,
            reach_estimate="10M+ monthly readers",
            engagement_rate=38.0,
            platform_mix=["NYTimes.com", "Newsletter", "Print"],
            content_format=["Opinion column", "Editorial", "Analysis"],
            archetype=MainstreamArchetype.RISK_MITIGATION_REPORTING.value,
            notes="Long editorial review cycle. High legal/institutional constraint. Low speed-variance.",
        ),
        MediaEntityRecord(
            entity_id="wapo_opinion",
            name="Washington Post Opinion",
            ecosystem=MediaEcosystem.MAINSTREAM,
            reach_estimate="6M+ monthly readers",
            engagement_rate=35.0,
            platform_mix=["WashingtonPost.com", "Newsletter"],
            content_format=["Opinion column", "Editorial"],
            archetype=MainstreamArchetype.CONSENSUS_FRAMING.value,
            notes="High verification standards. Ownership alignment (Bezos) an active editorial factor.",
        ),
    ]
    for row in rows:
        r.entities[row.entity_id] = row


# ── Topics ────────────────────────────────────────────────────────────────────

def _seed_topics(r: IPMSISRegistry) -> None:
    rows = [
        MediaTopicRecord(
            "covid_pandemic_coverage", "COVID-19 Pandemic Coverage",
            "Reporting on COVID origins, mandates, vaccine safety signals, and institutional response.",
            "health_policy",
        ),
        MediaTopicRecord(
            "ukraine_russia_conflict", "Ukraine-Russia Conflict",
            "Coverage of the 2022+ conflict including causes, aid flows, and diplomatic framing.",
            "geopolitics",
        ),
        MediaTopicRecord(
            "border_immigration_crisis", "U.S. Southern Border / Immigration Crisis",
            "Coverage of border policy, migrant flows, enforcement, and narrative framing.",
            "domestic_politics",
        ),
        MediaTopicRecord(
            "hunter_biden_laptop", "Hunter Biden Laptop Story",
            "Independent vs mainstream coverage timing and depth of laptop content story.",
            "domestic_politics",
            notes="Pre-election suppression pattern widely analyzed as a censorship case study.",
        ),
        MediaTopicRecord(
            "january_6_coverage", "January 6 Capitol Events",
            "Coverage of events, characterization (riot vs insurrection), and participant framing.",
            "domestic_politics",
        ),
        MediaTopicRecord(
            "wef_davos_reporting", "WEF/Davos Annual Forum Coverage",
            "Reporting on World Economic Forum agenda, participants, and policy implications.",
            "global_governance",
        ),
        MediaTopicRecord(
            "us_election_integrity", "U.S. Election Integrity Debate",
            "Coverage of election system claims, audits, voting machine debates, and legal challenges.",
            "domestic_politics",
        ),
        MediaTopicRecord(
            "big_pharma_regulatory_capture", "Big Pharma Regulatory Capture",
            "Coverage of pharmaceutical industry influence over FDA, NIH, and public health policy.",
            "health_finance",
        ),
        MediaTopicRecord(
            "deep_state_surveillance", "Deep State / Intelligence Community Surveillance",
            "Coverage of NSA programs, domestic spying, intelligence community political involvement.",
            "national_security",
        ),
    ]
    for row in rows:
        r.topics[row.topic_id] = row


# ── NFSI — Narrative Formation Speed Index ────────────────────────────────────
# Formula per ecosystem: (time_to_first_signal + iteration_frequency + cross_platform_latency) / 3
# Bands: LOW(0-25), MODERATE(26-50), HIGH(51-75), RAPID(76-100)

def _seed_nfsi(r: IPMSISRegistry) -> None:
    rows = [
        # covid: indep(85,88,82)=85.0/RAPID | ms(45,40,55)=46.67/MODERATE
        NFSIRecord("covid_pandemic_coverage",
                   85,88,82, 85.0, NFSILevel.RAPID,
                   45,40,55, 46.67, NFSILevel.MODERATE),
        # ukraine: indep(82,85,78)=81.67/RAPID | ms(55,50,60)=55.0/HIGH
        NFSIRecord("ukraine_russia_conflict",
                   82,85,78, 81.67, NFSILevel.RAPID,
                   55,50,60, 55.0, NFSILevel.HIGH),
        # border: indep(88,90,85)=87.67/RAPID | ms(42,38,48)=42.67/MODERATE
        NFSIRecord("border_immigration_crisis",
                   88,90,85, 87.67, NFSILevel.RAPID,
                   42,38,48, 42.67, NFSILevel.MODERATE),
        # hunter_biden: indep(90,88,85)=87.67/RAPID | ms(22,18,28)=22.67/LOW
        NFSIRecord("hunter_biden_laptop",
                   90,88,85, 87.67, NFSILevel.RAPID,
                   22,18,28, 22.67, NFSILevel.LOW),
        # january_6: indep(78,80,75)=77.67/RAPID | ms(72,68,78)=72.67/HIGH
        NFSIRecord("january_6_coverage",
                   78,80,75, 77.67, NFSILevel.RAPID,
                   72,68,78, 72.67, NFSILevel.HIGH),
        # wef_davos: indep(85,88,80)=84.33/RAPID | ms(48,45,52)=48.33/MODERATE
        NFSIRecord("wef_davos_reporting",
                   85,88,80, 84.33, NFSILevel.RAPID,
                   48,45,52, 48.33, NFSILevel.MODERATE),
        # us_election: indep(92,90,88)=90.0/RAPID | ms(35,30,42)=35.67/MODERATE
        NFSIRecord("us_election_integrity",
                   92,90,88, 90.0, NFSILevel.RAPID,
                   35,30,42, 35.67, NFSILevel.MODERATE),
        # big_pharma: indep(82,85,78)=81.67/RAPID | ms(38,35,45)=39.33/MODERATE
        NFSIRecord("big_pharma_regulatory_capture",
                   82,85,78, 81.67, NFSILevel.RAPID,
                   38,35,45, 39.33, NFSILevel.MODERATE),
        # deep_state: indep(88,90,85)=87.67/RAPID | ms(30,25,38)=31.0/MODERATE
        NFSIRecord("deep_state_surveillance",
                   88,90,85, 87.67, NFSILevel.RAPID,
                   30,25,38, 31.0, NFSILevel.MODERATE),
    ]
    for row in rows:
        r.nfsi_records[row.topic_id] = row


# ── VVS — Verification vs Velocity Score ──────────────────────────────────────
# Formula: VVS = VerificationDepth - PublicationSpeedVariance per ecosystem
# Bands: EXTREME_SPEED(< -50), SPEED_WEIGHTED(-50 to -1),
#        VERIFICATION_WEIGHTED(1 to 60), DEEPLY_VERIFIED(> 60)

def _seed_vvs(r: IPMSISRegistry) -> None:
    rows = [
        # covid: indep(35,78)=-43/SPEED | ms(72,35)=+37/VERIFICATION
        VVSRecord("covid_pandemic_coverage",
                  35,78, -43, VVSLevel.SPEED_WEIGHTED,
                  72,35, 37, VVSLevel.VERIFICATION_WEIGHTED),
        # ukraine: indep(40,75)=-35/SPEED | ms(68,40)=+28/VERIFICATION
        VVSRecord("ukraine_russia_conflict",
                  40,75, -35, VVSLevel.SPEED_WEIGHTED,
                  68,40, 28, VVSLevel.VERIFICATION_WEIGHTED),
        # border: indep(30,82)=-52/EXTREME | ms(65,38)=+27/VERIFICATION
        VVSRecord("border_immigration_crisis",
                  30,82, -52, VVSLevel.EXTREME_SPEED,
                  65,38, 27, VVSLevel.VERIFICATION_WEIGHTED),
        # hunter_biden: indep(45,80)=-35/SPEED | ms(15,25)=-10/SPEED (suppressed)
        VVSRecord("hunter_biden_laptop",
                  45,80, -35, VVSLevel.SPEED_WEIGHTED,
                  15,25, -10, VVSLevel.SPEED_WEIGHTED),
        # january_6: indep(42,70)=-28/SPEED | ms(78,30)=+48/VERIFICATION
        VVSRecord("january_6_coverage",
                  42,70, -28, VVSLevel.SPEED_WEIGHTED,
                  78,30, 48, VVSLevel.VERIFICATION_WEIGHTED),
        # wef_davos: indep(35,78)=-43/SPEED | ms(58,42)=+16/VERIFICATION
        VVSRecord("wef_davos_reporting",
                  35,78, -43, VVSLevel.SPEED_WEIGHTED,
                  58,42, 16, VVSLevel.VERIFICATION_WEIGHTED),
        # us_election: indep(28,88)=-60/EXTREME | ms(12,30)=-18/SPEED
        VVSRecord("us_election_integrity",
                  28,88, -60, VVSLevel.EXTREME_SPEED,
                  12,30, -18, VVSLevel.SPEED_WEIGHTED),
        # big_pharma: indep(48,76)=-28/SPEED | ms(55,45)=+10/VERIFICATION
        VVSRecord("big_pharma_regulatory_capture",
                  48,76, -28, VVSLevel.SPEED_WEIGHTED,
                  55,45, 10, VVSLevel.VERIFICATION_WEIGHTED),
        # deep_state: indep(35,80)=-45/SPEED | ms(18,35)=-17/SPEED (minimal coverage)
        VVSRecord("deep_state_surveillance",
                  35,80, -45, VVSLevel.SPEED_WEIGHTED,
                  18,35, -17, VVSLevel.SPEED_WEIGHTED),
    ]
    for row in rows:
        r.vvs_records[row.topic_id] = row


# ── NDI — Narrative Divergence Index ─────────────────────────────────────────
# Formula: NDI = (claim_embedding_distance + topic_distribution_gap + framing_vector_distance) / 3
# Bands: ALIGNED(0-20), MODERATE_DIVERGENCE(21-50), HIGH_DIVERGENCE(51-80), OPPOSITIONAL(81-100)

def _seed_ndi(r: IPMSISRegistry) -> None:
    rows = [
        # (70+68+78)/3=216/3=72.0 → HIGH_DIVERGENCE
        NDIRecord("covid_pandemic_coverage",
                  70,68,78, 72.0, NDILevel.HIGH_DIVERGENCE),
        # (42+40+52)/3=134/3=44.67 → MODERATE_DIVERGENCE
        NDIRecord("ukraine_russia_conflict",
                  42,40,52, 44.67, NDILevel.MODERATE_DIVERGENCE),
        # (65+62+75)/3=202/3=67.33 → HIGH_DIVERGENCE
        NDIRecord("border_immigration_crisis",
                  65,62,75, 67.33, NDILevel.HIGH_DIVERGENCE),
        # (95+92+98)/3=285/3=95.0 → OPPOSITIONAL
        NDIRecord("hunter_biden_laptop",
                  95,92,98, 95.0, NDILevel.OPPOSITIONAL),
        # (75+72+85)/3=232/3=77.33 → HIGH_DIVERGENCE
        NDIRecord("january_6_coverage",
                  75,72,85, 77.33, NDILevel.HIGH_DIVERGENCE),
        # (82+85+88)/3=255/3=85.0 → OPPOSITIONAL
        NDIRecord("wef_davos_reporting",
                  82,85,88, 85.0, NDILevel.OPPOSITIONAL),
        # (88+85+92)/3=265/3=88.33 → OPPOSITIONAL
        NDIRecord("us_election_integrity",
                  88,85,92, 88.33, NDILevel.OPPOSITIONAL),
        # (72+70+82)/3=224/3=74.67 → HIGH_DIVERGENCE
        NDIRecord("big_pharma_regulatory_capture",
                  72,70,82, 74.67, NDILevel.HIGH_DIVERGENCE),
        # (88+90+92)/3=270/3=90.0 → OPPOSITIONAL
        NDIRecord("deep_state_surveillance",
                  88,90,92, 90.0, NDILevel.OPPOSITIONAL),
    ]
    for row in rows:
        r.ndi_records[row.topic_id] = row


# ── NCD — Narrative Cohesion Differential ─────────────────────────────────────
# Formula: NCD = mainstream_nci - independent_nci
# Bands: STRONGLY_INDEPENDENT(< -20), SLIGHTLY_INDEPENDENT(-20 to -1),
#        EQUAL_COHESION(0), SLIGHTLY_MAINSTREAM(1 to 20), STRONGLY_MAINSTREAM(> 20)

def _seed_ncd(r: IPMSISRegistry) -> None:
    rows = [
        # ms=82, indep=45 → 82-45=+37 → STRONGLY_MAINSTREAM
        NCDRecord("covid_pandemic_coverage",        82, 45,  37, NCDLevel.STRONGLY_MAINSTREAM),
        # ms=78, indep=50 → +28 → STRONGLY_MAINSTREAM
        NCDRecord("ukraine_russia_conflict",        78, 50,  28, NCDLevel.STRONGLY_MAINSTREAM),
        # ms=72, indep=52 → +20 → SLIGHTLY_MAINSTREAM (≤ 20 boundary)
        NCDRecord("border_immigration_crisis",      72, 52,  20, NCDLevel.SLIGHTLY_MAINSTREAM),
        # ms=35, indep=38 → -3 → SLIGHTLY_INDEPENDENT
        NCDRecord("hunter_biden_laptop",            35, 38,  -3, NCDLevel.SLIGHTLY_INDEPENDENT),
        # ms=88, indep=48 → +40 → STRONGLY_MAINSTREAM
        NCDRecord("january_6_coverage",             88, 48,  40, NCDLevel.STRONGLY_MAINSTREAM),
        # ms=58, indep=42 → +16 → SLIGHTLY_MAINSTREAM
        NCDRecord("wef_davos_reporting",            58, 42,  16, NCDLevel.SLIGHTLY_MAINSTREAM),
        # ms=38, indep=40 → -2 → SLIGHTLY_INDEPENDENT
        NCDRecord("us_election_integrity",          38, 40,  -2, NCDLevel.SLIGHTLY_INDEPENDENT),
        # ms=62, indep=55 → +7 → SLIGHTLY_MAINSTREAM
        NCDRecord("big_pharma_regulatory_capture",  62, 55,   7, NCDLevel.SLIGHTLY_MAINSTREAM),
        # ms=35, indep=60 → -25 → STRONGLY_INDEPENDENT
        NCDRecord("deep_state_surveillance",        35, 60, -25, NCDLevel.STRONGLY_INDEPENDENT),
    ]
    for row in rows:
        r.ncd_records[row.topic_id] = row


# ── OJCS — OSINT Journalism Capability Score ──────────────────────────────────
# Formula: (primary + data_analysis + cross_source + audience_sourced + transparency) / 5
# Bands: LOW(0-33), MODERATE(34-55), HIGH(56-75), EXPERT(76-100)

def _seed_ojcs(r: IPMSISRegistry) -> None:
    rows = [
        # Independent: (75+55+70+85+65)/5 = 350/5 = 70.0 → HIGH
        OJCSRecord(
            "INDEPENDENT", MediaEcosystem.INDEPENDENT,
            primary_source_usage=75, data_analysis_depth=55,
            cross_source_synthesis=70, audience_sourced_investigation=85,
            transparency_of_evidence=65,
            raw_ojcs=70.0, ojcs_level=OJCSLevel.HIGH,
        ),
        # Mainstream: (65+72+60+22+45)/5 = 264/5 = 52.8 → MODERATE
        OJCSRecord(
            "MAINSTREAM", MediaEcosystem.MAINSTREAM,
            primary_source_usage=65, data_analysis_depth=72,
            cross_source_synthesis=60, audience_sourced_investigation=22,
            transparency_of_evidence=45,
            raw_ojcs=52.8, ojcs_level=OJCSLevel.MODERATE,
        ),
    ]
    for row in rows:
        r.ojcs_records[row.ecosystem_id] = row


# ── ISI — Incentive Structure Index ──────────────────────────────────────────
# Formula: (revenue_dependence + audience_sensitivity + institutional_constraint) / 3
# Bands: LOW(0-25), MODERATE(26-50), HIGH(51-75), EXTREME(76-100)

def _seed_isi(r: IPMSISRegistry) -> None:
    rows = [
        # Independent: (85+90+20)/3 = 195/3 = 65.0 → HIGH
        # High revenue+audience sensitivity; very low institutional constraint
        ISIRecord(
            "INDEPENDENT", MediaEcosystem.INDEPENDENT,
            revenue_dependence=85, audience_sensitivity=90,
            institutional_constraint=20,
            raw_isi=65.0, isi_level=ISILevel.HIGH,
        ),
        # Mainstream: (68+52+82)/3 = 202/3 = 67.33 → HIGH
        # Moderate revenue+audience sensitivity; very HIGH institutional constraint
        ISIRecord(
            "MAINSTREAM", MediaEcosystem.MAINSTREAM,
            revenue_dependence=68, audience_sensitivity=52,
            institutional_constraint=82,
            raw_isi=67.33, isi_level=ISILevel.HIGH,
        ),
    ]
    for row in rows:
        r.isi_records[row.ecosystem_id] = row


# ── SAB — Suppression vs Amplification Balance ────────────────────────────────
# Formula: SAB = Coverage_independent - Coverage_mainstream
# Bands: MAINSTREAM_DOMINANT(-100 to -50), MAINSTREAM_LEANING(-49 to -1),
#        BALANCED(0), INDEPENDENT_LEANING(1 to 49), INDEPENDENT_DOMINANT(50 to 100)

def _seed_sab(r: IPMSISRegistry) -> None:
    rows = [
        # covid: (75,92) → 75-92=-17 → MAINSTREAM_LEANING
        SABRecord("covid_pandemic_coverage",        75, 92, -17, SABLevel.MAINSTREAM_LEANING),
        # ukraine: (68,88) → -20 → MAINSTREAM_LEANING
        SABRecord("ukraine_russia_conflict",        68, 88, -20, SABLevel.MAINSTREAM_LEANING),
        # border: (85,65) → +20 → INDEPENDENT_LEANING
        SABRecord("border_immigration_crisis",      85, 65,  20, SABLevel.INDEPENDENT_LEANING),
        # hunter_biden: (90,12) → +78 → INDEPENDENT_DOMINANT
        SABRecord("hunter_biden_laptop",            90, 12,  78, SABLevel.INDEPENDENT_DOMINANT),
        # january_6: (65,90) → -25 → MAINSTREAM_LEANING
        SABRecord("january_6_coverage",             65, 90, -25, SABLevel.MAINSTREAM_LEANING),
        # wef_davos: (88,25) → +63 → INDEPENDENT_DOMINANT
        SABRecord("wef_davos_reporting",            88, 25,  63, SABLevel.INDEPENDENT_DOMINANT),
        # us_election: (92,15) → +77 → INDEPENDENT_DOMINANT
        SABRecord("us_election_integrity",          92, 15,  77, SABLevel.INDEPENDENT_DOMINANT),
        # big_pharma: (82,30) → +52 → INDEPENDENT_DOMINANT
        SABRecord("big_pharma_regulatory_capture",  82, 30,  52, SABLevel.INDEPENDENT_DOMINANT),
        # deep_state: (88,12) → +76 → INDEPENDENT_DOMINANT
        SABRecord("deep_state_surveillance",        88, 12,  76, SABLevel.INDEPENDENT_DOMINANT),
    ]
    for row in rows:
        r.sab_records[row.topic_id] = row
