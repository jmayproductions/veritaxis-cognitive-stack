"""
MPSS Data Loader (MPSS-003)
Populates MPSSRegistry with baseline outlet data and CSIS seed pairs.
Values are starting priors — not absolute truths. Must be updated dynamically.
"""
from __future__ import annotations

from layer_2_intelligence.mpss.models import (
    MPSSRegistry, MediaOutlet, NarrativePositionVector,
    MediaTier, CSISScore, CalibrationRecord,
)


def populate_mpss_registry() -> MPSSRegistry:
    """Seed the MPSS registry with baseline media outlet positions and CSIS pairs."""
    reg = MPSSRegistry()

    # ── Outlets (MPSS-003) ────────────────────────────────────────────────────
    # NPV axis order: [economic, governance, cultural, global, institutional_trust, narrative_style]
    # Scale: -100 (left/centralized/traditional/national/skeptical/analytical)
    #    to +100 (right/decentralized/progressive/globalist/establishment/emotional)
    outlets_data = [
        # (id, name, tier, npv_list, editorial_ctrl, funding, audience_m, speed, notes)

        # ── Tier 1: Legacy Institutional ─────────────────────────────────────
        (
            "cnn", "CNN", MediaTier.TIER_1,
            [20, 40, 60, 50, 70, 30],
            "strong", "advertising", 90.0, "breaking",
            "Moderate-progressive, institutional alignment",
        ),
        (
            "fox_news", "Fox News", MediaTier.TIER_1,
            [-40, 30, -60, -50, 60, 50],
            "strong", "advertising", 85.0, "breaking",
            "Conservative, institutional but oppositional framing",
        ),
        (
            "nyt", "New York Times", MediaTier.TIER_1,
            [30, 50, 70, 60, 80, 20],
            "strong", "subscription", 120.0, "daily",
            "High institutional trust, analytical tone",
        ),
        (
            "bbc", "BBC", MediaTier.TIER_1,
            [10, 60, 40, 70, 75, 15],
            "strong", "subscription", 450.0, "breaking",
            "Centrist-globalist, high institutional trust",
        ),
        (
            "reuters", "Reuters", MediaTier.TIER_1,
            [5, 45, 30, 60, 85, 10],
            "strong", "subscription", 200.0, "breaking",
            "High editorial standards, neutral wire service",
        ),

        # ── Tier 2: Digital-Native Media ─────────────────────────────────────
        (
            "guardian", "The Guardian", MediaTier.TIER_2,
            [40, 55, 75, 65, 65, 25],
            "moderate", "mixed", 30.0, "daily",
            "Progressive, internationally focused",
        ),
        (
            "breitbart", "Breitbart", MediaTier.TIER_2,
            [-60, -20, -75, -65, -50, 65],
            "moderate", "advertising", 12.0, "breaking",
            "Far-right, anti-establishment, high emotional intensity",
        ),

        # ── Tier 3: Independent Journalism ───────────────────────────────────
        (
            "breaking_points", "Breaking Points", MediaTier.TIER_3,
            [-20, -10, 0, -20, -60, 40],
            "moderate", "subscription", 2.0, "daily",
            "Populist, anti-institutional framing",
        ),
        (
            "substack_avg", "Substack (independent avg)", MediaTier.TIER_3,
            [0, -5, 10, 5, -20, 35],
            "weak", "subscription", 0.5, "weekly",
            "Diverse, generally independent, moderate anti-institutional tilt",
        ),

        # ── Tier 4: Influencer / YouTube Personalities ────────────────────────
        (
            "jre", "Joe Rogan Experience", MediaTier.TIER_4,
            [-10, -20, 10, -10, -40, 70],
            "weak", "mixed", 11.0, "variable",
            "Skeptical, conversational, anti-establishment tendencies",
        ),
        (
            "hasanabi", "HasanAbi", MediaTier.TIER_4,
            [60, 20, 80, 40, -30, 80],
            "weak", "donations", 4.5, "variable",
            "Progressive, emotional delivery, anti-establishment",
        ),
        (
            "ben_shapiro", "Ben Shapiro", MediaTier.TIER_4,
            [-70, 40, -80, -60, 50, 60],
            "moderate", "advertising", 5.0, "variable",
            "Strong conservative, high rhetorical intensity",
        ),
    ]

    for (oid, name, tier, npv_list, editorial, funding, audience, speed, notes) in outlets_data:
        reg.outlets[oid] = MediaOutlet(
            outlet_id         = oid,
            name              = name,
            tier              = tier,
            npv               = NarrativePositionVector.from_list(npv_list),
            editorial_control = editorial,
            funding_model     = funding,
            audience_size_m   = audience,
            content_speed     = speed,
            notes             = notes,
        )

    # ── Calibration records (MPSS-010) ────────────────────────────────────────
    for oid in reg.outlets:
        reg.calibrations[oid] = CalibrationRecord(
            outlet_id        = oid,
            multi_source     = True,
            temporal_check   = True,
            outlier_flag     = False,
            confidence_score = 0.85,
        )

    # ── CSIS seed pairs (MPSS-006) ─────────────────────────────────────────────
    # raw_csis = (cross_citations + debates + shared_topics - pol_norm) / 2
    # pol_norm = NPV distance / 4.9  (max theoretical dist ≈ 490)
    csis_data = [
        # (outlet_a, outlet_b, cross_citations, debates, shared_topics, notes)
        ("cnn",           "fox_news",      30.0, 40.0, 70.0, "High mutual coverage, oppositional framing"),
        ("nyt",           "fox_news",      20.0, 10.0, 65.0, "Frequent counter-references"),
        ("jre",           "ben_shapiro",   15.0, 20.0, 50.0, "Shared skeptical/conservative base"),
        ("hasanabi",      "ben_shapiro",    5.0, 25.0, 40.0, "Direct ideological opposition, occasional debate clips"),
        ("breaking_points", "cnn",         10.0,  5.0, 55.0, "Anti-establishment critique of mainstream"),
        ("reuters",       "breitbart",      8.0,  2.0, 45.0, "Low interaction, high polarization"),
        ("guardian",      "breitbart",     12.0,  8.0, 50.0, "Strong opposition, occasional cross-reference"),
        ("nyt",           "jre",           18.0,  5.0, 35.0, "Mainstream vs independent skeptic tension"),
    ]

    MAX_DIST = 490.0  # sqrt(6) * 200 ≈ 489.9; normalise pol distance to 0–100
    for (a, b, xc, db, st, notes) in csis_data:
        a_npv    = reg.outlets[a].npv
        b_npv    = reg.outlets[b].npv
        pol_dist = a_npv.distance_to(b_npv)
        pol_norm = round(min(pol_dist / (MAX_DIST / 100.0), 100.0), 2)
        raw      = round(max(0.0, min(100.0, (xc + db + st - pol_norm) / 2.0)), 2)
        pair_id  = f"{a}::{b}"
        reg.csis_scores[pair_id] = CSISScore(
            pair_id               = pair_id,
            outlet_a              = a,
            outlet_b              = b,
            cross_citations       = xc,
            debates               = db,
            shared_topics         = st,
            polarization_distance = pol_norm,
            raw_csis              = raw,
            notes                 = notes,
        )

    return reg
