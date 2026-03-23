"""
AIDDS data loader — 8 canonical adversarial operations spanning 6 domains.

Pre-computed expected values (for test reference):
  kremlin_media_op:       DPS=66.0   FFLI=67.5  NPS=85.25  MVS=62.5  ACI=77.25  threat=71.70
  gulf_war_incubator:     DPS=69.0   FFLI=85.0  NPS=65.75  MVS=72.5  ACI=83.0   threat=75.05
  sock_puppet_network:    DPS=55.0   FFLI=42.5  NPS=78.0   MVS=52.5  ACI=57.25  threat=57.05
  financial_pump_dump:    DPS=60.0   FFLI=32.5  NPS=57.0   MVS=62.5  ACI=53.0   threat=53.0
  intel_strategic_leak:   DPS=63.0   FFLI=62.5  NPS=41.75  MVS=77.5  ACI=86.25  threat=66.2
  info_blackout_op:       DPS=22.0   FFLI=20.0  NPS=28.0   MVS=82.5  ACI=48.0   threat=40.1
  religious_psy_op:       DPS=48.0   FFLI=52.5  NPS=63.0   MVS=57.5  ACI=67.25  threat=57.65
  grassroots_astroturf:   DPS=42.0   FFLI=27.5  NPS=72.0   MVS=42.5  ACI=38.0   threat=44.4
  system_threat_avg ≈ 58.144
"""
from .models import (
    ACIRecord, AdversarialDomain, AIDDSRegistry,
    DeceptionArchetype, DPSRecord, FFLIRecord,
    MVSRecord, NPSRecord, OperationRecord,
)


def build_registry() -> AIDDSRegistry:
    reg = AIDDSRegistry()

    # ── 1. kremlin_media_op — MEDIA / NARRATIVE_FLOODING ──────────────────────
    reg.add(
        OperationRecord(
            "kremlin_media_op", "Kremlin Media Operation",
            AdversarialDomain.MEDIA, DeceptionArchetype.NARRATIVE_FLOODING,
            "State-sponsored narrative flooding across Western media platforms.",
        ),
        DPSRecord("kremlin_media_op",
                  inconsistency=80.0, strategic_benefit=90.0,
                  narrative_timing=85.0, signal_manipulation=85.0,
                  verified_evidence=10.0),
        FFLIRecord("kremlin_media_op",
                   attribution_mismatch=70.0, beneficiary_mismatch=65.0,
                   capability_mismatch=60.0, narrative_inconsistency=75.0),
        NPSRecord("kremlin_media_op",
                  contradictory_narratives=90.0, high_volume_content=85.0,
                  confusion_amplification=80.0, truth_dilution=85.0),
        MVSRecord("kremlin_media_op",
                  attention_shift=60.0, narrative_collision=70.0,
                  suppression_gap=65.0, distraction_pattern=55.0),
        ACIRecord("kremlin_media_op",
                  multi_layer_coordination=80.0, cross_domain_integration=75.0,
                  temporal_staging=70.0, narrative_adaptability=85.0),
    )

    # ── 2. gulf_war_incubator — STATE / FALSE_FLAG ─────────────────────────────
    reg.add(
        OperationRecord(
            "gulf_war_incubator", "Gulf War Incubator Testimony",
            AdversarialDomain.STATE, DeceptionArchetype.FALSE_FLAG,
            "Fabricated testimony used to justify military intervention.",
        ),
        DPSRecord("gulf_war_incubator",
                  inconsistency=90.0, strategic_benefit=95.0,
                  narrative_timing=85.0, signal_manipulation=80.0,
                  verified_evidence=5.0),
        FFLIRecord("gulf_war_incubator",
                   attribution_mismatch=85.0, beneficiary_mismatch=90.0,
                   capability_mismatch=80.0, narrative_inconsistency=85.0),
        NPSRecord("gulf_war_incubator",
                  contradictory_narratives=60.0, high_volume_content=70.0,
                  confusion_amplification=65.0, truth_dilution=70.0),
        MVSRecord("gulf_war_incubator",
                  attention_shift=75.0, narrative_collision=80.0,
                  suppression_gap=70.0, distraction_pattern=65.0),
        ACIRecord("gulf_war_incubator",
                  multi_layer_coordination=85.0, cross_domain_integration=80.0,
                  temporal_staging=90.0, narrative_adaptability=75.0),
    )

    # ── 3. sock_puppet_network — MEDIA / CONTROLLED_OPPOSITION ────────────────
    reg.add(
        OperationRecord(
            "sock_puppet_network", "Sock Puppet Network",
            AdversarialDomain.MEDIA, DeceptionArchetype.CONTROLLED_OPPOSITION,
            "Coordinated inauthentic behavior via fake accounts.",
        ),
        DPSRecord("sock_puppet_network",
                  inconsistency=70.0, strategic_benefit=65.0,
                  narrative_timing=75.0, signal_manipulation=80.0,
                  verified_evidence=15.0),
        FFLIRecord("sock_puppet_network",
                   attribution_mismatch=40.0, beneficiary_mismatch=35.0,
                   capability_mismatch=45.0, narrative_inconsistency=50.0),
        NPSRecord("sock_puppet_network",
                  contradictory_narratives=75.0, high_volume_content=90.0,
                  confusion_amplification=70.0, truth_dilution=80.0),
        MVSRecord("sock_puppet_network",
                  attention_shift=50.0, narrative_collision=55.0,
                  suppression_gap=45.0, distraction_pattern=60.0),
        ACIRecord("sock_puppet_network",
                  multi_layer_coordination=60.0, cross_domain_integration=55.0,
                  temporal_staging=50.0, narrative_adaptability=65.0),
    )

    # ── 4. financial_pump_dump — FINANCE / SMEAR_CAMPAIGN ─────────────────────
    reg.add(
        OperationRecord(
            "financial_pump_dump", "Financial Pump-and-Dump Smear",
            AdversarialDomain.FINANCE, DeceptionArchetype.SMEAR_CAMPAIGN,
            "Coordinated smear campaign to drive stock price manipulation.",
        ),
        DPSRecord("financial_pump_dump",
                  inconsistency=75.0, strategic_benefit=85.0,
                  narrative_timing=70.0, signal_manipulation=90.0,
                  verified_evidence=20.0),
        FFLIRecord("financial_pump_dump",
                   attribution_mismatch=30.0, beneficiary_mismatch=35.0,
                   capability_mismatch=25.0, narrative_inconsistency=40.0),
        NPSRecord("financial_pump_dump",
                  contradictory_narratives=50.0, high_volume_content=60.0,
                  confusion_amplification=55.0, truth_dilution=65.0),
        MVSRecord("financial_pump_dump",
                  attention_shift=65.0, narrative_collision=70.0,
                  suppression_gap=60.0, distraction_pattern=55.0),
        ACIRecord("financial_pump_dump",
                  multi_layer_coordination=55.0, cross_domain_integration=50.0,
                  temporal_staging=60.0, narrative_adaptability=45.0),
    )

    # ── 5. intel_strategic_leak — INTELLIGENCE / STRATEGIC_LEAK ───────────────
    reg.add(
        OperationRecord(
            "intel_strategic_leak", "Intelligence Strategic Leak",
            AdversarialDomain.INTELLIGENCE, DeceptionArchetype.STRATEGIC_LEAK,
            "Controlled release of classified info to shape adversary behavior.",
        ),
        DPSRecord("intel_strategic_leak",
                  inconsistency=85.0, strategic_benefit=90.0,
                  narrative_timing=95.0, signal_manipulation=70.0,
                  verified_evidence=25.0),
        FFLIRecord("intel_strategic_leak",
                   attribution_mismatch=60.0, beneficiary_mismatch=70.0,
                   capability_mismatch=55.0, narrative_inconsistency=65.0),
        NPSRecord("intel_strategic_leak",
                  contradictory_narratives=40.0, high_volume_content=30.0,
                  confusion_amplification=45.0, truth_dilution=50.0),
        MVSRecord("intel_strategic_leak",
                  attention_shift=80.0, narrative_collision=85.0,
                  suppression_gap=75.0, distraction_pattern=70.0),
        ACIRecord("intel_strategic_leak",
                  multi_layer_coordination=90.0, cross_domain_integration=85.0,
                  temporal_staging=88.0, narrative_adaptability=80.0),
    )

    # ── 6. info_blackout_op — STATE / INFORMATION_BLACKOUT ────────────────────
    reg.add(
        OperationRecord(
            "info_blackout_op", "Information Blackout Operation",
            AdversarialDomain.STATE, DeceptionArchetype.INFORMATION_BLACKOUT,
            "Suppression of information channels to control narrative access.",
        ),
        DPSRecord("info_blackout_op",
                  inconsistency=40.0, strategic_benefit=50.0,
                  narrative_timing=35.0, signal_manipulation=45.0,
                  verified_evidence=60.0),
        FFLIRecord("info_blackout_op",
                   attribution_mismatch=20.0, beneficiary_mismatch=25.0,
                   capability_mismatch=15.0, narrative_inconsistency=20.0),
        NPSRecord("info_blackout_op",
                  contradictory_narratives=30.0, high_volume_content=20.0,
                  confusion_amplification=25.0, truth_dilution=35.0),
        MVSRecord("info_blackout_op",
                  attention_shift=85.0, narrative_collision=80.0,
                  suppression_gap=90.0, distraction_pattern=75.0),
        ACIRecord("info_blackout_op",
                  multi_layer_coordination=50.0, cross_domain_integration=45.0,
                  temporal_staging=55.0, narrative_adaptability=40.0),
    )

    # ── 7. religious_psy_op — RELIGION / PLAUSIBLE_DENIABILITY_LAYERING ───────
    reg.add(
        OperationRecord(
            "religious_psy_op", "Religious Psychological Operation",
            AdversarialDomain.RELIGION, DeceptionArchetype.PLAUSIBLE_DENIABILITY_LAYERING,
            "Exploitation of religious narratives for political misdirection.",
        ),
        DPSRecord("religious_psy_op",
                  inconsistency=60.0, strategic_benefit=70.0,
                  narrative_timing=65.0, signal_manipulation=75.0,
                  verified_evidence=30.0),
        FFLIRecord("religious_psy_op",
                   attribution_mismatch=55.0, beneficiary_mismatch=50.0,
                   capability_mismatch=45.0, narrative_inconsistency=60.0),
        NPSRecord("religious_psy_op",
                  contradictory_narratives=65.0, high_volume_content=55.0,
                  confusion_amplification=70.0, truth_dilution=60.0),
        MVSRecord("religious_psy_op",
                  attention_shift=55.0, narrative_collision=60.0,
                  suppression_gap=50.0, distraction_pattern=65.0),
        ACIRecord("religious_psy_op",
                  multi_layer_coordination=70.0, cross_domain_integration=65.0,
                  temporal_staging=60.0, narrative_adaptability=75.0),
    )

    # ── 8. grassroots_astroturf — PSYCHOLOGY / CONTROLLED_OPPOSITION ──────────
    reg.add(
        OperationRecord(
            "grassroots_astroturf", "Grassroots Astroturfing Campaign",
            AdversarialDomain.PSYCHOLOGY, DeceptionArchetype.CONTROLLED_OPPOSITION,
            "Manufactured grassroots movement funded by hidden actors.",
        ),
        DPSRecord("grassroots_astroturf",
                  inconsistency=55.0, strategic_benefit=60.0,
                  narrative_timing=50.0, signal_manipulation=65.0,
                  verified_evidence=20.0),
        FFLIRecord("grassroots_astroturf",
                   attribution_mismatch=25.0, beneficiary_mismatch=30.0,
                   capability_mismatch=20.0, narrative_inconsistency=35.0),
        NPSRecord("grassroots_astroturf",
                  contradictory_narratives=70.0, high_volume_content=80.0,
                  confusion_amplification=65.0, truth_dilution=75.0),
        MVSRecord("grassroots_astroturf",
                  attention_shift=40.0, narrative_collision=45.0,
                  suppression_gap=35.0, distraction_pattern=50.0),
        ACIRecord("grassroots_astroturf",
                  multi_layer_coordination=40.0, cross_domain_integration=35.0,
                  temporal_staging=45.0, narrative_adaptability=30.0),
    )

    return reg
