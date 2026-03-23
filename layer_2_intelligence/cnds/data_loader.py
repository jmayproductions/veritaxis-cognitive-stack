"""CNDS data_loader — populate scenario registry with defense scenarios."""
from .models import (
    CNDSRegistry, ScenarioRecord, ScenarioType,
    NTSRecord, CNESRecord, TSSRecord, BCPRecord, RSRecord
)


def _seed_covid_vaccine_disinfo(r: CNDSRegistry):
    scenario = ScenarioRecord(
        scenario_id="covid_vaccine_disinfo",
        name="COVID Vaccine Disinformation",
        scenario_type=ScenarioType.HEALTH_MISINFO,
        archetype="health_fear_campaign",
        description="Coordinated campaign spreading vaccine safety fears and alternative treatment promotion",
    )
    nts  = NTSRecord(cps=78.0, bis=85.0, eai=92.0, spread_velocity=88.0, nvg=82.0)  # 85.0 - HIGH_RISK
    cnes = CNESRecord(reach=72.0, engagement=68.0, belief_shift=45.0, narrative_disruption=55.0)  # 60.0 - MODERATE_EFFECTIVENESS
    tss  = TSSRecord(evidence_quality=95.0, source_credibility=88.0, cross_verification=92.0, transparency=85.0)  # 92.1 - VERIFIED_TRUTH
    bcp  = BCPRecord(tss=92.1, cdr=75.0, emotional_resonance=65.0, trust_alignment=58.0)  # 60.03 - POSSIBLE_CORRECTION
    rs   = RSRecord(media_literacy=42.0, source_diversity=55.0, cognitive_flexibility=48.0, platform_transparency=35.0)  # 45.0 - MODERATE_RESILIENCE
    r.add(scenario, nts, cnes, tss, bcp, rs)


def _seed_election_fraud_claims(r: CNDSRegistry):
    scenario = ScenarioRecord(
        scenario_id="election_fraud_claims",
        name="Election Fraud Claims",
        scenario_type=ScenarioType.ELECTORAL_FRAUD,
        archetype="legitimacy_undermining",
        description="Claims of systematic election fraud without credible evidence, undermining democratic legitimacy",
    )
    nts  = NTSRecord(cps=95.0, bis=92.0, eai=98.0, spread_velocity=85.0, nvg=90.0)  # 92.0 - CRITICAL_THREAT
    cnes = CNESRecord(reach=88.0, engagement=85.0, belief_shift=68.0, narrative_disruption=78.0)  # 79.75 - HIGH_EFFECTIVENESS
    tss  = TSSRecord(evidence_quality=85.0, source_credibility=82.0, cross_verification=88.0, transparency=90.0)  # 85.95 - STRONG_SIGNAL
    bcp  = BCPRecord(tss=85.95, cdr=85.0, emotional_resonance=75.0, trust_alignment=72.0)  # 62.24 - POSSIBLE_CORRECTION
    rs   = RSRecord(media_literacy=65.0, source_diversity=68.0, cognitive_flexibility=62.0, platform_transparency=58.0)  # 63.25 - MODERATE_RESILIENCE
    r.add(scenario, nts, cnes, tss, bcp, rs)


def _seed_climate_change_denial(r: CNDSRegistry):
    scenario = ScenarioRecord(
        scenario_id="climate_change_denial",
        name="Climate Change Denial",
        scenario_type=ScenarioType.CLIMATE_DENIAL,
        archetype="science_denial",
        description="Systematic denial of climate science despite overwhelming scientific consensus",
    )
    nts  = NTSRecord(cps=82.0, bis=78.0, eai=65.0, spread_velocity=72.0, nvg=88.0)  # 77.0 - HIGH_RISK
    cnes = CNESRecord(reach=45.0, engagement=38.0, belief_shift=25.0, narrative_disruption=32.0)  # 35.0 - MODERATE_EFFECTIVENESS
    tss  = TSSRecord(evidence_quality=98.0, source_credibility=95.0, cross_verification=96.0, transparency=88.0)  # 96.5 - VERIFIED_TRUTH
    bcp  = BCPRecord(tss=96.5, cdr=88.0, emotional_resonance=42.0, trust_alignment=65.0)  # 53.88 - POSSIBLE_CORRECTION
    rs   = RSRecord(media_literacy=58.0, source_diversity=62.0, cognitive_flexibility=55.0, platform_transparency=45.0)  # 55.0 - MODERATE_RESILIENCE
    r.add(scenario, nts, cnes, tss, bcp, rs)


def _seed_foreign_bot_network(r: CNDSRegistry):
    scenario = ScenarioRecord(
        scenario_id="foreign_bot_network",
        name="Foreign Bot Network",
        scenario_type=ScenarioType.FOREIGN_INFLUENCE,
        archetype="coordinated_inauthentic_behavior",
        description="State-sponsored bot network amplifying divisive content to destabilize social cohesion",
    )
    nts  = NTSRecord(cps=88.0, bis=95.0, eai=85.0, spread_velocity=98.0, nvg=94.0)  # 92.0 - CRITICAL_THREAT
    cnes = CNESRecord(reach=65.0, engagement=72.0, belief_shift=58.0, narrative_disruption=85.0)  # 70.0 - MODERATE_EFFECTIVENESS
    tss  = TSSRecord(evidence_quality=78.0, source_credibility=85.0, cross_verification=82.0, transparency=75.0)  # 80.45 - STRONG_SIGNAL
    bcp  = BCPRecord(tss=80.45, cdr=68.0, emotional_resonance=55.0, trust_alignment=62.0)  # 57.36 - POSSIBLE_CORRECTION
    rs   = RSRecord(media_literacy=52.0, source_diversity=48.0, cognitive_flexibility=58.0, platform_transparency=42.0)  # 50.0 - MODERATE_RESILIENCE
    r.add(scenario, nts, cnes, tss, bcp, rs)


def _seed_economic_crash_fud(r: CNDSRegistry):
    scenario = ScenarioRecord(
        scenario_id="economic_crash_fud",
        name="Economic Crash FUD",
        scenario_type=ScenarioType.ECONOMIC_FUD,
        archetype="financial_panic_induction",
        description="Fear, uncertainty, and doubt campaigns designed to trigger market panic and economic instability",
    )
    nts  = NTSRecord(cps=65.0, bis=72.0, eai=88.0, spread_velocity=75.0, nvg=70.0)  # 74.0 - MODERATE_RISK
    cnes = CNESRecord(reach=82.0, engagement=88.0, belief_shift=85.0, narrative_disruption=92.0)  # 86.75 - HIGH_EFFECTIVENESS
    tss  = TSSRecord(evidence_quality=72.0, source_credibility=78.0, cross_verification=75.0, transparency=82.0)  # 74.45 - MODERATE_SIGNAL
    bcp  = BCPRecord(tss=74.45, cdr=45.0, emotional_resonance=78.0, trust_alignment=85.0)  # 73.11 - POSSIBLE_CORRECTION
    rs   = RSRecord(media_literacy=75.0, source_diversity=82.0, cognitive_flexibility=78.0, platform_transparency=65.0)  # 75.0 - HIGH_RESILIENCE
    r.add(scenario, nts, cnes, tss, bcp, rs)


def _seed_conspiracy_theory_5g(r: CNDSRegistry):
    scenario = ScenarioRecord(
        scenario_id="conspiracy_theory_5g",
        name="5G Conspiracy Theory",
        scenario_type=ScenarioType.CONSPIRACY,
        archetype="technology_fear_narrative",
        description="Conspiracy theories linking 5G technology to health problems and surveillance concerns",
    )
    nts  = NTSRecord(cps=58.0, bis=65.0, eai=75.0, spread_velocity=68.0, nvg=72.0)  # 67.6 - MODERATE_RISK
    cnes = CNESRecord(reach=68.0, engagement=75.0, belief_shift=72.0, narrative_disruption=65.0)  # 70.0 - MODERATE_EFFECTIVENESS
    tss  = TSSRecord(evidence_quality=88.0, source_credibility=82.0, cross_verification=85.0, transparency=78.0)  # 86.0 - STRONG_SIGNAL
    bcp  = BCPRecord(tss=86.0, cdr=58.0, emotional_resonance=65.0, trust_alignment=72.0)  # 66.25 - POSSIBLE_CORRECTION
    rs   = RSRecord(media_literacy=68.0, source_diversity=72.0, cognitive_flexibility=75.0, platform_transparency=58.0)  # 68.25 - MODERATE_RESILIENCE
    r.add(scenario, nts, cnes, tss, bcp, rs)


def _seed_political_polarization(r: CNDSRegistry):
    scenario = ScenarioRecord(
        scenario_id="political_polarization",
        name="Political Polarization Campaign",
        scenario_type=ScenarioType.POLARIZATION,
        archetype="divide_and_conquer",
        description="Systematic amplification of political divisions to fragment social cohesion and democratic governance",
    )
    nts  = NTSRecord(cps=85.0, bis=88.0, eai=92.0, spread_velocity=82.0, nvg=85.0)  # 86.4 - HIGH_RISK
    cnes = CNESRecord(reach=42.0, engagement=38.0, belief_shift=28.0, narrative_disruption=35.0)  # 35.75 - MODERATE_EFFECTIVENESS
    tss  = TSSRecord(evidence_quality=65.0, source_credibility=72.0, cross_verification=68.0, transparency=75.0)  # 67.5 - MODERATE_SIGNAL
    bcp  = BCPRecord(tss=67.5, cdr=92.0, emotional_resonance=45.0, trust_alignment=38.0)  # 14.63 - UNLIKELY_CORRECTION (very low due to high CDR)
    rs   = RSRecord(media_literacy=45.0, source_diversity=38.0, cognitive_flexibility=42.0, platform_transparency=35.0)  # 40.0 - MODERATE_RESILIENCE
    r.add(scenario, nts, cnes, tss, bcp, rs)


def _seed_deepfake_celebrity(r: CNDSRegistry):
    scenario = ScenarioRecord(
        scenario_id="deepfake_celebrity",
        name="Deepfake Celebrity Scandal",
        scenario_type=ScenarioType.DISINFORMATION,
        archetype="synthetic_media_attack",
        description="AI-generated deepfake videos of public figures designed to damage reputation and spread confusion",
    )
    nts  = NTSRecord(cps=92.0, bis=95.0, eai=88.0, spread_velocity=96.0, nvg=98.0)  # 93.8 - CRITICAL_THREAT
    cnes = CNESRecord(reach=35.0, engagement=42.0, belief_shift=18.0, narrative_disruption=28.0)  # 30.75 - MODERATE_EFFECTIVENESS
    tss  = TSSRecord(evidence_quality=85.0, source_credibility=78.0, cross_verification=82.0, transparency=88.0)  # 83.15 - STRONG_SIGNAL
    bcp  = BCPRecord(tss=83.15, cdr=72.0, emotional_resonance=58.0, trust_alignment=45.0)  # 53.54 - POSSIBLE_CORRECTION
    rs   = RSRecord(media_literacy=38.0, source_diversity=42.0, cognitive_flexibility=35.0, platform_transparency=28.0)  # 35.75 - MODERATE_RESILIENCE
    r.add(scenario, nts, cnes, tss, bcp, rs)


def populate_cnds_registry(r: CNDSRegistry) -> CNDSRegistry:
    _seed_covid_vaccine_disinfo(r)
    _seed_election_fraud_claims(r)
    _seed_climate_change_denial(r)
    _seed_foreign_bot_network(r)
    _seed_economic_crash_fud(r)
    _seed_conspiracy_theory_5g(r)
    _seed_political_polarization(r)
    _seed_deepfake_celebrity(r)
    return r