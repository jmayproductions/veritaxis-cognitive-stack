"""GTRVS data_loader — 8 historical/modern truth claims seeded into the registry.

Cases span all six TruthArchetype outcomes:
  VERIFIED_TRUE    → moon_landing_1969, mkultra_program, operation_northwoods
  LIKELY_TRUE      → epstein_network
  UNCERTAIN        → covid_lab_leak
  LIKELY_FALSE     → jfk_single_bullet
  DISPROVEN        → flat_earth_theory, iraq_wmd_2003
  INSUFFICIENT_DATA → (none in seed set — correct behaviour preserved)
"""
from .models import (
    GTRVSRegistry,
    ClaimRecord, GTCSRecord, HSIRecord, CDSRecord,
    EISRecord, CCTRecord, IntegrityRecord,
)


def populate_gtrvs_registry(r: GTRVSRegistry) -> None:
    """Seed all 8 benchmark truth claims into the registry."""

    # ── 1. Moon Landing 1969 — VERIFIED_TRUE ─────────────────────────────────
    # GTCS = (95+95+92-8-12)/3 = 262/3 ≈ 87.333
    # HSI  = (95+92+88)/3 = 275/3 ≈ 91.667 → ANCHORED
    # CDS  = 2/40 = 0.05 → LOW_DENSITY
    # EIS  = (95+98+92+95)/4 = 95.0 → PRISTINE
    # CCT  = (5+5+8)/3 = 6.0 → COINCIDENTAL  (no hidden coordination needed)
    # IS   = 19+20+19+18+19 = 95 → PRISTINE
    r.add(
        ClaimRecord(
            claim_id="moon_landing_1969",
            name="Apollo Moon Landing (1969)",
            description="The United States successfully landed astronauts on the Moon in July 1969",
            domain="scientific",
            source_count=120,
        ),
        GTCSRecord(
            weighted_evidence=95, signal_convergence=95, cross_domain_consistency=92,
            contradictions=8, uncertainty_penalty=12,
        ),
        HSIRecord(consistency_over_time=95, resistance_to_new_data=92, low_volatility=88),
        CDSRecord(contradiction_count=2, total_signals=40),
        EISRecord(source_credibility=95, verification_level=98, independence=92, chain_of_custody=95),
        CCTRecord(statistical_probability=5, actor_linkage=5, timing_correlation=8),
        IntegrityRecord(
            narrative_rejection=19, cross_domain_validation=20, source_quality=19,
            uncertainty_flagging=18, binary_avoidance=19,
        ),
    )

    # ── 2. Flat Earth Theory — DISPROVEN ──────────────────────────────────────
    # GTCS = max(0, (3+4+2-88-15)/3) = 0.0
    # HSI  = (35+20+25)/3 = 80/3 ≈ 26.667 → UNSTABLE
    # CDS  = 36/40 = 0.9 → CRITICAL_DENSITY
    # EIS  = (3+2+8+4)/4 = 4.25 → COMPROMISED
    # CCT  = (2+5+3)/3 ≈ 3.333 → COINCIDENTAL
    # IS   = 3+2+4+2+4 = 15 → COMPROMISED
    r.add(
        ClaimRecord(
            claim_id="flat_earth_theory",
            name="Flat Earth Theory",
            description="Earth is flat and space agencies are systematically deceiving the public",
            domain="scientific",
            source_count=5,
        ),
        GTCSRecord(
            weighted_evidence=3, signal_convergence=4, cross_domain_consistency=2,
            contradictions=88, uncertainty_penalty=15,
        ),
        HSIRecord(consistency_over_time=35, resistance_to_new_data=20, low_volatility=25),
        CDSRecord(contradiction_count=36, total_signals=40),
        EISRecord(source_credibility=3, verification_level=2, independence=8, chain_of_custody=4),
        CCTRecord(statistical_probability=2, actor_linkage=5, timing_correlation=3),
        IntegrityRecord(
            narrative_rejection=3, cross_domain_validation=2, source_quality=4,
            uncertainty_flagging=2, binary_avoidance=4,
        ),
    )

    # ── 3. CIA MKUltra Program — VERIFIED_TRUE ───────────────────────────────
    # GTCS = (92+90+88-12-8)/3 = 250/3 ≈ 83.333
    # HSI  = (90+88+85)/3 = 263/3 ≈ 87.667 → ROBUST
    # CDS  = 3/35 ≈ 0.0857 → LOW_DENSITY
    # EIS  = (90+95+88+90)/4 = 90.75 → PRISTINE
    # CCT  = (78+85+82)/3 = 245/3 ≈ 81.667 → COORDINATED
    # IS   = 19+20+19+18+16 = 92 → PRISTINE
    r.add(
        ClaimRecord(
            claim_id="mkultra_program",
            name="CIA MKUltra Program",
            description="CIA conducted covert mind control experiments from 1953 to 1973 (declassified 1977)",
            domain="intelligence",
            source_count=80,
        ),
        GTCSRecord(
            weighted_evidence=92, signal_convergence=90, cross_domain_consistency=88,
            contradictions=12, uncertainty_penalty=8,
        ),
        HSIRecord(consistency_over_time=90, resistance_to_new_data=88, low_volatility=85),
        CDSRecord(contradiction_count=3, total_signals=35),
        EISRecord(source_credibility=90, verification_level=95, independence=88, chain_of_custody=90),
        CCTRecord(statistical_probability=78, actor_linkage=85, timing_correlation=82),
        IntegrityRecord(
            narrative_rejection=19, cross_domain_validation=20, source_quality=19,
            uncertainty_flagging=18, binary_avoidance=16,
        ),
    )

    # ── 4. Iraq WMD Claim (2003) — DISPROVEN ─────────────────────────────────
    # GTCS = max(0, (8+10+5-85-20)/3) = 0.0
    # HSI  = (30+25+35)/3 = 90/3 = 30.0 → UNSTABLE
    # CDS  = 32/40 = 0.8 → CRITICAL_DENSITY
    # EIS  = (15+10+20+12)/4 = 14.25 → COMPROMISED
    # CCT  = (10+30+15)/3 = 55/3 ≈ 18.333 → COINCIDENTAL
    # IS   = 4+3+5+4+4 = 20 → COMPROMISED
    r.add(
        ClaimRecord(
            claim_id="iraq_wmd_2003",
            name="Iraq WMD Claim (2003)",
            description="Iraq possessed and was developing weapons of mass destruction prior to the 2003 invasion",
            domain="geopolitical",
            source_count=45,
        ),
        GTCSRecord(
            weighted_evidence=8, signal_convergence=10, cross_domain_consistency=5,
            contradictions=85, uncertainty_penalty=20,
        ),
        HSIRecord(consistency_over_time=30, resistance_to_new_data=25, low_volatility=35),
        CDSRecord(contradiction_count=32, total_signals=40),
        EISRecord(source_credibility=15, verification_level=10, independence=20, chain_of_custody=12),
        CCTRecord(statistical_probability=10, actor_linkage=30, timing_correlation=15),
        IntegrityRecord(
            narrative_rejection=4, cross_domain_validation=3, source_quality=5,
            uncertainty_flagging=4, binary_avoidance=4,
        ),
    )

    # ── 5. Epstein Trafficking Network — LIKELY_TRUE ──────────────────────────
    # GTCS = (75+70+68-22-18)/3 = 173/3 ≈ 57.667
    # HSI  = (70+65+60)/3 = 195/3 = 65.0 → STABLE
    # CDS  = 10/35 ≈ 0.2857 → MODERATE_DENSITY
    # EIS  = (70+75+65+68)/4 = 69.5 → MODERATE
    # CCT  = (75+80+72)/3 = 227/3 ≈ 75.667 → COORDINATED
    # IS   = 14+15+14+15+14 = 72 → MODERATE
    r.add(
        ClaimRecord(
            claim_id="epstein_network",
            name="Epstein Intelligence-Linked Trafficking Network",
            description="Jeffrey Epstein operated an intelligence-linked sex trafficking network across decades",
            domain="criminal",
            source_count=60,
        ),
        GTCSRecord(
            weighted_evidence=75, signal_convergence=70, cross_domain_consistency=68,
            contradictions=22, uncertainty_penalty=18,
        ),
        HSIRecord(consistency_over_time=70, resistance_to_new_data=65, low_volatility=60),
        CDSRecord(contradiction_count=10, total_signals=35),
        EISRecord(source_credibility=70, verification_level=75, independence=65, chain_of_custody=68),
        CCTRecord(statistical_probability=75, actor_linkage=80, timing_correlation=72),
        IntegrityRecord(
            narrative_rejection=14, cross_domain_validation=15, source_quality=14,
            uncertainty_flagging=15, binary_avoidance=14,
        ),
    )

    # ── 6. COVID-19 Lab Leak Hypothesis — UNCERTAIN ───────────────────────────
    # GTCS = (58+55+52-22-30)/3 = 113/3 ≈ 37.667
    # HSI  = (35+40+30)/3 = 105/3 = 35.0 → UNSTABLE
    # CDS  = 14/35 = 0.4 → MODERATE_DENSITY
    # EIS  = (45+40+42+38)/4 = 41.25 → WEAK
    # CCT  = (45+50+42)/3 = 137/3 ≈ 45.667 → AMBIGUOUS
    # IS   = 16+16+15+16+15 = 78 → HIGH
    r.add(
        ClaimRecord(
            claim_id="covid_lab_leak",
            name="COVID-19 Lab Leak Hypothesis",
            description="SARS-CoV-2 originated from a laboratory leak in Wuhan, China",
            domain="public_health",
            source_count=40,
        ),
        GTCSRecord(
            weighted_evidence=58, signal_convergence=55, cross_domain_consistency=52,
            contradictions=22, uncertainty_penalty=30,
        ),
        HSIRecord(consistency_over_time=35, resistance_to_new_data=40, low_volatility=30),
        CDSRecord(contradiction_count=14, total_signals=35),
        EISRecord(source_credibility=45, verification_level=40, independence=42, chain_of_custody=38),
        CCTRecord(statistical_probability=45, actor_linkage=50, timing_correlation=42),
        IntegrityRecord(
            narrative_rejection=16, cross_domain_validation=16, source_quality=15,
            uncertainty_flagging=16, binary_avoidance=15,
        ),
    )

    # ── 7. JFK Single Bullet Theory — LIKELY_FALSE ───────────────────────────
    # GTCS = (40+38+35-32-25)/3 = 56/3 ≈ 18.667
    # HSI  = (28+22+25)/3 = 75/3 = 25.0 → FRAGILE
    # CDS  = 18/35 ≈ 0.5143 → HIGH_DENSITY
    # EIS  = (22+20+25+18)/4 = 21.25 → COMPROMISED
    # CCT  = (30+25+28)/3 = 83/3 ≈ 27.667 → AMBIGUOUS
    # IS   = 11+12+11+10+11 = 55 → MODERATE
    r.add(
        ClaimRecord(
            claim_id="jfk_single_bullet",
            name="JFK Single Bullet Theory",
            description="A single bullet caused all non-fatal wounds to both Kennedy and Connally in 1963",
            domain="forensic",
            source_count=55,
        ),
        GTCSRecord(
            weighted_evidence=40, signal_convergence=38, cross_domain_consistency=35,
            contradictions=32, uncertainty_penalty=25,
        ),
        HSIRecord(consistency_over_time=28, resistance_to_new_data=22, low_volatility=25),
        CDSRecord(contradiction_count=18, total_signals=35),
        EISRecord(source_credibility=22, verification_level=20, independence=25, chain_of_custody=18),
        CCTRecord(statistical_probability=30, actor_linkage=25, timing_correlation=28),
        IntegrityRecord(
            narrative_rejection=11, cross_domain_validation=12, source_quality=11,
            uncertainty_flagging=10, binary_avoidance=11,
        ),
    )

    # ── 8. Operation Northwoods — VERIFIED_TRUE ──────────────────────────────
    # GTCS = (90+88+85-8-6)/3 = 249/3 = 83.0
    # HSI  = (92+88+90)/3 = 270/3 = 90.0 → ANCHORED
    # CDS  = 2/30 ≈ 0.0667 → LOW_DENSITY
    # EIS  = (92+95+88+90)/4 = 91.25 → PRISTINE
    # CCT  = (80+85+82)/3 = 247/3 ≈ 82.333 → COORDINATED
    # IS   = 19+20+19+18+18 = 94 → PRISTINE
    r.add(
        ClaimRecord(
            claim_id="operation_northwoods",
            name="Operation Northwoods",
            description="US Joint Chiefs of Staff planned false flag attacks against Cuba to justify a military invasion",
            domain="intelligence",
            source_count=75,
        ),
        GTCSRecord(
            weighted_evidence=90, signal_convergence=88, cross_domain_consistency=85,
            contradictions=8, uncertainty_penalty=6,
        ),
        HSIRecord(consistency_over_time=92, resistance_to_new_data=88, low_volatility=90),
        CDSRecord(contradiction_count=2, total_signals=30),
        EISRecord(source_credibility=92, verification_level=95, independence=88, chain_of_custody=90),
        CCTRecord(statistical_probability=80, actor_linkage=85, timing_correlation=82),
        IntegrityRecord(
            narrative_rejection=19, cross_domain_validation=20, source_quality=19,
            uncertainty_flagging=18, binary_avoidance=18,
        ),
    )
