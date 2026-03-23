"""smoke_ipmsis.py — Smoke test for IPMSIS (Independent Press vs Mainstream Media Intelligence System).

Target: 300+ assertions across 17 sections.
Exit code 0 = all pass. Non-zero = failure count printed.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from layer_2_intelligence.ipmsis import IPMSISSystem
from layer_2_intelligence.ipmsis.models import (
    MediaEcosystem,
    IndependentArchetype, MainstreamArchetype,
    NFSILevel, VVSLevel, NDILevel, NCDLevel, OJCSLevel, ISILevel, SABLevel,
)

PASS = 0
FAIL = 0


def chk(label: str, condition: bool) -> None:
    global PASS, FAIL
    if condition:
        PASS += 1
    else:
        FAIL += 1
        print(f"  FAIL: {label}")


def section(title: str) -> None:
    print(f"\n[{title}]")


# ══════════════════════════════════════════════════════════════════════════════
# Bootstrap
# ══════════════════════════════════════════════════════════════════════════════

sys_ = IPMSISSystem.load()
reg = sys_.registry

# ══════════════════════════════════════════════════════════════════════════════
# S1 — Registry table sizes
# ══════════════════════════════════════════════════════════════════════════════

section("S1: Registry table sizes")

chk("entities table: 12", len(reg.entities) == 12)
chk("topics table: 9", len(reg.topics) == 9)
chk("nfsi_records: 9", len(reg.nfsi_records) == 9)
chk("vvs_records: 9", len(reg.vvs_records) == 9)
chk("ndi_records: 9", len(reg.ndi_records) == 9)
chk("ncd_records: 9", len(reg.ncd_records) == 9)
chk("sab_records: 9", len(reg.sab_records) == 9)
chk("ojcs_records: 2", len(reg.ojcs_records) == 2)
chk("isi_records: 2", len(reg.isi_records) == 2)

# All 9 topic IDs present in each per-topic table
TOPIC_IDS = [
    "covid_pandemic_coverage", "ukraine_russia_conflict", "border_immigration_crisis",
    "hunter_biden_laptop", "january_6_coverage", "wef_davos_reporting",
    "us_election_integrity", "big_pharma_regulatory_capture", "deep_state_surveillance",
]
for tid in TOPIC_IDS:
    chk(f"topic {tid} in topics", tid in reg.topics)
    chk(f"topic {tid} in nfsi_records", tid in reg.nfsi_records)
    chk(f"topic {tid} in vvs_records", tid in reg.vvs_records)
    chk(f"topic {tid} in ndi_records", tid in reg.ndi_records)
    chk(f"topic {tid} in ncd_records", tid in reg.ncd_records)
    chk(f"topic {tid} in sab_records", tid in reg.sab_records)

chk("ojcs_records has INDEPENDENT", "INDEPENDENT" in reg.ojcs_records)
chk("ojcs_records has MAINSTREAM", "MAINSTREAM" in reg.ojcs_records)
chk("isi_records has INDEPENDENT", "INDEPENDENT" in reg.isi_records)
chk("isi_records has MAINSTREAM", "MAINSTREAM" in reg.isi_records)

# ══════════════════════════════════════════════════════════════════════════════
# S2 — Entity registry
# ══════════════════════════════════════════════════════════════════════════════

section("S2: Entity registry")

INDEP_IDS = [
    "tucker_carlson", "theo_von", "candace_owens",
    "tim_dillon", "ian_carroll", "valhalla_vft", "baron_coleman",
]
MS_IDS = [
    "cnn_institutional", "msnbc_institutional", "fox_news_institutional",
    "nyt_opinion", "wapo_opinion",
]
for eid in INDEP_IDS:
    chk(f"independent entity {eid} exists", eid in reg.entities)
    chk(f"  {eid} ecosystem == INDEPENDENT",
        reg.entities[eid].ecosystem == MediaEcosystem.INDEPENDENT)
    chk(f"  {eid} engagement > 0",
        reg.entities[eid].engagement_rate > 0)

for eid in MS_IDS:
    chk(f"mainstream entity {eid} exists", eid in reg.entities)
    chk(f"  {eid} ecosystem == MAINSTREAM",
        reg.entities[eid].ecosystem == MediaEcosystem.MAINSTREAM)

chk("independent_entities() count == 7", len(sys_.independent_entities()) == 7)
chk("mainstream_entities() count == 5", len(sys_.mainstream_entities()) == 5)

# Archetype spot-checks
chk("tucker_carlson archetype == LONG_FORM_CONVERSATIONAL_ANALYSIS",
    reg.entities["tucker_carlson"].archetype == IndependentArchetype.LONG_FORM_CONVERSATIONAL_ANALYSIS.value)
chk("theo_von archetype == AUDIENCE_FEEDBACK_LOOP",
    reg.entities["theo_von"].archetype == IndependentArchetype.AUDIENCE_FEEDBACK_LOOP.value)
chk("candace_owens archetype == SPECULATIVE_FRAMING",
    reg.entities["candace_owens"].archetype == IndependentArchetype.SPECULATIVE_FRAMING.value)
chk("tim_dillon archetype == RAPID_NARRATIVE_EXPLORATION",
    reg.entities["tim_dillon"].archetype == IndependentArchetype.RAPID_NARRATIVE_EXPLORATION.value)
chk("cnn_institutional archetype == CONSENSUS_FRAMING",
    reg.entities["cnn_institutional"].archetype == MainstreamArchetype.CONSENSUS_FRAMING.value)
chk("msnbc_institutional archetype == INSTITUTIONAL_NARRATIVE_ALIGNMENT",
    reg.entities["msnbc_institutional"].archetype == MainstreamArchetype.INSTITUTIONAL_NARRATIVE_ALIGNMENT.value)
chk("fox_news_institutional archetype == EDITORIAL_GATEKEEPING",
    reg.entities["fox_news_institutional"].archetype == MainstreamArchetype.EDITORIAL_GATEKEEPING.value)
chk("nyt_opinion archetype == RISK_MITIGATION_REPORTING",
    reg.entities["nyt_opinion"].archetype == MainstreamArchetype.RISK_MITIGATION_REPORTING.value)

# entities_by_archetype
lfc_entities = sys_.entities_by_archetype(IndependentArchetype.LONG_FORM_CONVERSATIONAL_ANALYSIS)
chk("LONG_FORM_CONVERSATIONAL_ANALYSIS has 2 entities", len(lfc_entities) == 2)

afl_entities = sys_.entities_by_archetype(IndependentArchetype.AUDIENCE_FEEDBACK_LOOP)
chk("AUDIENCE_FEEDBACK_LOOP has 1 entity", len(afl_entities) == 1)

rapid_entities = sys_.entities_by_archetype(IndependentArchetype.RAPID_NARRATIVE_EXPLORATION)
chk("RAPID_NARRATIVE_EXPLORATION has 2 entities", len(rapid_entities) == 2)

spec_entities = sys_.entities_by_archetype(IndependentArchetype.SPECULATIVE_FRAMING)
chk("SPECULATIVE_FRAMING has 2 entities", len(spec_entities) == 2)

# ══════════════════════════════════════════════════════════════════════════════
# S3 — NFSI scores
# ══════════════════════════════════════════════════════════════════════════════

section("S3: NFSI — Narrative Formation Speed Index")

# All 9 independent → RAPID
for tid in TOPIC_IDS:
    chk(f"NFSI independent {tid} == RAPID",
        sys_.nfsi(tid).independent_nfsi_level == NFSILevel.RAPID)

# Exact independent NFSI scores
nfsi_indep_expected = {
    "covid_pandemic_coverage": 85.0,
    "ukraine_russia_conflict": 81.67,
    "border_immigration_crisis": 87.67,
    "hunter_biden_laptop": 87.67,
    "january_6_coverage": 77.67,
    "wef_davos_reporting": 84.33,
    "us_election_integrity": 90.0,
    "big_pharma_regulatory_capture": 81.67,
    "deep_state_surveillance": 87.67,
}
for tid, expected in nfsi_indep_expected.items():
    chk(f"NFSI indep score {tid} == {expected}",
        abs(sys_.nfsi(tid).independent_nfsi - expected) < 0.01)

# Mainstream levels
nfsi_ms_expected_levels = {
    "covid_pandemic_coverage": NFSILevel.MODERATE,
    "ukraine_russia_conflict": NFSILevel.HIGH,
    "border_immigration_crisis": NFSILevel.MODERATE,
    "hunter_biden_laptop": NFSILevel.LOW,
    "january_6_coverage": NFSILevel.HIGH,
    "wef_davos_reporting": NFSILevel.MODERATE,
    "us_election_integrity": NFSILevel.MODERATE,
    "big_pharma_regulatory_capture": NFSILevel.MODERATE,
    "deep_state_surveillance": NFSILevel.MODERATE,
}
for tid, expected_level in nfsi_ms_expected_levels.items():
    chk(f"NFSI mainstream {tid} level == {expected_level.value}",
        sys_.nfsi(tid).mainstream_nfsi_level == expected_level)

# Only 1 mainstream LOW
ms_low_count = sum(
    1 for tid in TOPIC_IDS if sys_.nfsi(tid).mainstream_nfsi_level == NFSILevel.LOW
)
chk("exactly 1 mainstream NFSI LOW", ms_low_count == 1)
chk("only mainstream LOW == hunter_biden_laptop",
    sys_.nfsi("hunter_biden_laptop").mainstream_nfsi_level == NFSILevel.LOW)

# 2 mainstream HIGH
ms_high_count = sum(
    1 for tid in TOPIC_IDS if sys_.nfsi(tid).mainstream_nfsi_level == NFSILevel.HIGH
)
chk("exactly 2 mainstream NFSI HIGH", ms_high_count == 2)

# Exact mainstream NFSI scores
nfsi_ms_expected = {
    "covid_pandemic_coverage": 46.67,
    "ukraine_russia_conflict": 55.0,
    "border_immigration_crisis": 42.67,
    "hunter_biden_laptop": 22.67,
    "january_6_coverage": 72.67,
    "wef_davos_reporting": 48.33,
    "us_election_integrity": 35.67,
    "big_pharma_regulatory_capture": 39.33,
    "deep_state_surveillance": 31.0,
}
for tid, expected in nfsi_ms_expected.items():
    chk(f"NFSI ms score {tid} == {expected}",
        abs(sys_.nfsi(tid).mainstream_nfsi - expected) < 0.01)

# ══════════════════════════════════════════════════════════════════════════════
# S4 — VVS scores
# ══════════════════════════════════════════════════════════════════════════════

section("S4: VVS — Verification vs Velocity Score")

# Independent: 2 EXTREME_SPEED, 7 SPEED_WEIGHTED
indep_extreme = [tid for tid in TOPIC_IDS
                 if sys_.vvs(tid).independent_vvs_level == VVSLevel.EXTREME_SPEED]
chk("independent VVS: exactly 2 EXTREME_SPEED", len(indep_extreme) == 2)
chk("border_immigration_crisis is EXTREME_SPEED",
    "border_immigration_crisis" in indep_extreme)
chk("us_election_integrity is EXTREME_SPEED",
    "us_election_integrity" in indep_extreme)

indep_speed = [tid for tid in TOPIC_IDS
               if sys_.vvs(tid).independent_vvs_level == VVSLevel.SPEED_WEIGHTED]
chk("independent VVS: exactly 7 SPEED_WEIGHTED", len(indep_speed) == 7)

# No independent VERIFICATION_WEIGHTED or DEEPLY_VERIFIED
indep_verif = [tid for tid in TOPIC_IDS
               if sys_.vvs(tid).independent_vvs_level in
               (VVSLevel.VERIFICATION_WEIGHTED, VVSLevel.DEEPLY_VERIFIED)]
chk("independent VVS: 0 VERIFICATION_WEIGHTED or DEEPLY_VERIFIED", len(indep_verif) == 0)

# Mainstream: 3 SPEED_WEIGHTED, 6 VERIFICATION_WEIGHTED
ms_verif = [tid for tid in TOPIC_IDS
            if sys_.vvs(tid).mainstream_vvs_level == VVSLevel.VERIFICATION_WEIGHTED]
chk("mainstream VVS: exactly 6 VERIFICATION_WEIGHTED", len(ms_verif) == 6)

ms_speed = [tid for tid in TOPIC_IDS
            if sys_.vvs(tid).mainstream_vvs_level == VVSLevel.SPEED_WEIGHTED]
chk("mainstream VVS: exactly 3 SPEED_WEIGHTED", len(ms_speed) == 3)
chk("hunter_biden mainstream VVS == SPEED_WEIGHTED",
    sys_.vvs("hunter_biden_laptop").mainstream_vvs_level == VVSLevel.SPEED_WEIGHTED)
chk("us_election mainstream VVS == SPEED_WEIGHTED",
    sys_.vvs("us_election_integrity").mainstream_vvs_level == VVSLevel.SPEED_WEIGHTED)
chk("deep_state mainstream VVS == SPEED_WEIGHTED",
    sys_.vvs("deep_state_surveillance").mainstream_vvs_level == VVSLevel.SPEED_WEIGHTED)

# No mainstream EXTREME_SPEED
ms_extreme = [tid for tid in TOPIC_IDS
              if sys_.vvs(tid).mainstream_vvs_level == VVSLevel.EXTREME_SPEED]
chk("mainstream VVS: 0 EXTREME_SPEED", len(ms_extreme) == 0)

# Exact VVS scores
vvs_indep_expected = {
    "covid_pandemic_coverage": -43,
    "ukraine_russia_conflict": -35,
    "border_immigration_crisis": -52,
    "hunter_biden_laptop": -35,
    "january_6_coverage": -28,
    "wef_davos_reporting": -43,
    "us_election_integrity": -60,
    "big_pharma_regulatory_capture": -28,
    "deep_state_surveillance": -45,
}
for tid, expected in vvs_indep_expected.items():
    chk(f"VVS indep {tid} == {expected}", sys_.vvs(tid).independent_vvs == expected)

vvs_ms_expected = {
    "covid_pandemic_coverage": 37,
    "ukraine_russia_conflict": 28,
    "border_immigration_crisis": 27,
    "hunter_biden_laptop": -10,
    "january_6_coverage": 48,
    "wef_davos_reporting": 16,
    "us_election_integrity": -18,
    "big_pharma_regulatory_capture": 10,
    "deep_state_surveillance": -17,
}
for tid, expected in vvs_ms_expected.items():
    chk(f"VVS ms {tid} == {expected}", sys_.vvs(tid).mainstream_vvs == expected)

# ══════════════════════════════════════════════════════════════════════════════
# S5 — NDI scores
# ══════════════════════════════════════════════════════════════════════════════

section("S5: NDI — Narrative Divergence Index")

# Level distribution
ndi_levels = {tid: sys_.ndi(tid).ndi_level for tid in TOPIC_IDS}

oppositional = [tid for tid, lv in ndi_levels.items() if lv == NDILevel.OPPOSITIONAL]
chk("NDI: exactly 4 OPPOSITIONAL", len(oppositional) == 4)
chk("hunter_biden NDI == OPPOSITIONAL",
    ndi_levels["hunter_biden_laptop"] == NDILevel.OPPOSITIONAL)
chk("wef_davos NDI == OPPOSITIONAL",
    ndi_levels["wef_davos_reporting"] == NDILevel.OPPOSITIONAL)
chk("us_election NDI == OPPOSITIONAL",
    ndi_levels["us_election_integrity"] == NDILevel.OPPOSITIONAL)
chk("deep_state NDI == OPPOSITIONAL",
    ndi_levels["deep_state_surveillance"] == NDILevel.OPPOSITIONAL)

high_div = [tid for tid, lv in ndi_levels.items() if lv == NDILevel.HIGH_DIVERGENCE]
chk("NDI: exactly 4 HIGH_DIVERGENCE", len(high_div) == 4)

moderate_div = [tid for tid, lv in ndi_levels.items() if lv == NDILevel.MODERATE_DIVERGENCE]
chk("NDI: exactly 1 MODERATE_DIVERGENCE", len(moderate_div) == 1)
chk("ukraine NDI == MODERATE_DIVERGENCE",
    ndi_levels["ukraine_russia_conflict"] == NDILevel.MODERATE_DIVERGENCE)

aligned = [tid for tid, lv in ndi_levels.items() if lv == NDILevel.ALIGNED]
chk("NDI: 0 ALIGNED", len(aligned) == 0)

# Exact scores
ndi_expected = {
    "covid_pandemic_coverage": 72.0,
    "ukraine_russia_conflict": 44.67,
    "border_immigration_crisis": 67.33,
    "hunter_biden_laptop": 95.0,
    "january_6_coverage": 77.33,
    "wef_davos_reporting": 85.0,
    "us_election_integrity": 88.33,
    "big_pharma_regulatory_capture": 74.67,
    "deep_state_surveillance": 90.0,
}
for tid, expected in ndi_expected.items():
    chk(f"NDI score {tid} == {expected}",
        abs(sys_.ndi(tid).raw_ndi - expected) < 0.01)

# ══════════════════════════════════════════════════════════════════════════════
# S6 — NCD scores
# ══════════════════════════════════════════════════════════════════════════════

section("S6: NCD — Narrative Cohesion Differential")

ncd_levels = {tid: sys_.ncd(tid).ncd_level for tid in TOPIC_IDS}

strongly_ms = [tid for tid, lv in ncd_levels.items() if lv == NCDLevel.STRONGLY_MAINSTREAM]
chk("NCD: exactly 3 STRONGLY_MAINSTREAM", len(strongly_ms) == 3)
chk("covid NCD == STRONGLY_MAINSTREAM", ncd_levels["covid_pandemic_coverage"] == NCDLevel.STRONGLY_MAINSTREAM)
chk("ukraine NCD == STRONGLY_MAINSTREAM", ncd_levels["ukraine_russia_conflict"] == NCDLevel.STRONGLY_MAINSTREAM)
chk("january_6 NCD == STRONGLY_MAINSTREAM", ncd_levels["january_6_coverage"] == NCDLevel.STRONGLY_MAINSTREAM)

slightly_ms = [tid for tid, lv in ncd_levels.items() if lv == NCDLevel.SLIGHTLY_MAINSTREAM]
chk("NCD: exactly 3 SLIGHTLY_MAINSTREAM", len(slightly_ms) == 3)
chk("border NCD == SLIGHTLY_MAINSTREAM", ncd_levels["border_immigration_crisis"] == NCDLevel.SLIGHTLY_MAINSTREAM)
chk("wef_davos NCD == SLIGHTLY_MAINSTREAM", ncd_levels["wef_davos_reporting"] == NCDLevel.SLIGHTLY_MAINSTREAM)
chk("big_pharma NCD == SLIGHTLY_MAINSTREAM", ncd_levels["big_pharma_regulatory_capture"] == NCDLevel.SLIGHTLY_MAINSTREAM)

slightly_indep = [tid for tid, lv in ncd_levels.items() if lv == NCDLevel.SLIGHTLY_INDEPENDENT]
chk("NCD: exactly 2 SLIGHTLY_INDEPENDENT", len(slightly_indep) == 2)
chk("hunter_biden NCD == SLIGHTLY_INDEPENDENT", ncd_levels["hunter_biden_laptop"] == NCDLevel.SLIGHTLY_INDEPENDENT)
chk("us_election NCD == SLIGHTLY_INDEPENDENT", ncd_levels["us_election_integrity"] == NCDLevel.SLIGHTLY_INDEPENDENT)

strongly_indep = [tid for tid, lv in ncd_levels.items() if lv == NCDLevel.STRONGLY_INDEPENDENT]
chk("NCD: exactly 1 STRONGLY_INDEPENDENT", len(strongly_indep) == 1)
chk("deep_state NCD == STRONGLY_INDEPENDENT", ncd_levels["deep_state_surveillance"] == NCDLevel.STRONGLY_INDEPENDENT)

equal_cohesion = [tid for tid, lv in ncd_levels.items() if lv == NCDLevel.EQUAL_COHESION]
chk("NCD: 0 EQUAL_COHESION", len(equal_cohesion) == 0)

# Exact NCD values
ncd_expected = {
    "covid_pandemic_coverage": 37,
    "ukraine_russia_conflict": 28,
    "border_immigration_crisis": 20,
    "hunter_biden_laptop": -3,
    "january_6_coverage": 40,
    "wef_davos_reporting": 16,
    "us_election_integrity": -2,
    "big_pharma_regulatory_capture": 7,
    "deep_state_surveillance": -25,
}
for tid, expected in ncd_expected.items():
    chk(f"NCD value {tid} == {expected}", sys_.ncd(tid).raw_ncd == expected)

# Boundary edge case: border NCD = +20 → SLIGHTLY_MAINSTREAM (not STRONGLY)
chk("border NCD +20 boundary → SLIGHTLY_MAINSTREAM (not STRONGLY)",
    ncd_levels["border_immigration_crisis"] == NCDLevel.SLIGHTLY_MAINSTREAM)
chk("STRONGLY_MAINSTREAM requires NCD > 20 (border at +20 is NOT strongly)",
    sys_.ncd("border_immigration_crisis").raw_ncd == 20 and
    ncd_levels["border_immigration_crisis"] != NCDLevel.STRONGLY_MAINSTREAM)

# ══════════════════════════════════════════════════════════════════════════════
# S7 — SAB scores
# ══════════════════════════════════════════════════════════════════════════════

section("S7: SAB — Suppression vs Amplification Balance")

sab_levels = {tid: sys_.sab(tid).sab_level for tid in TOPIC_IDS}

indep_dominant = [tid for tid, lv in sab_levels.items() if lv == SABLevel.INDEPENDENT_DOMINANT]
chk("SAB: exactly 5 INDEPENDENT_DOMINANT", len(indep_dominant) == 5)
chk("hunter_biden SAB == INDEPENDENT_DOMINANT",
    sab_levels["hunter_biden_laptop"] == SABLevel.INDEPENDENT_DOMINANT)
chk("wef_davos SAB == INDEPENDENT_DOMINANT",
    sab_levels["wef_davos_reporting"] == SABLevel.INDEPENDENT_DOMINANT)
chk("us_election SAB == INDEPENDENT_DOMINANT",
    sab_levels["us_election_integrity"] == SABLevel.INDEPENDENT_DOMINANT)
chk("big_pharma SAB == INDEPENDENT_DOMINANT",
    sab_levels["big_pharma_regulatory_capture"] == SABLevel.INDEPENDENT_DOMINANT)
chk("deep_state SAB == INDEPENDENT_DOMINANT",
    sab_levels["deep_state_surveillance"] == SABLevel.INDEPENDENT_DOMINANT)

indep_leaning = [tid for tid, lv in sab_levels.items() if lv == SABLevel.INDEPENDENT_LEANING]
chk("SAB: exactly 1 INDEPENDENT_LEANING", len(indep_leaning) == 1)
chk("border SAB == INDEPENDENT_LEANING",
    sab_levels["border_immigration_crisis"] == SABLevel.INDEPENDENT_LEANING)

ms_leaning = [tid for tid, lv in sab_levels.items() if lv == SABLevel.MAINSTREAM_LEANING]
chk("SAB: exactly 3 MAINSTREAM_LEANING", len(ms_leaning) == 3)
chk("covid SAB == MAINSTREAM_LEANING",
    sab_levels["covid_pandemic_coverage"] == SABLevel.MAINSTREAM_LEANING)
chk("ukraine SAB == MAINSTREAM_LEANING",
    sab_levels["ukraine_russia_conflict"] == SABLevel.MAINSTREAM_LEANING)
chk("january_6 SAB == MAINSTREAM_LEANING",
    sab_levels["january_6_coverage"] == SABLevel.MAINSTREAM_LEANING)

ms_dominant = [tid for tid, lv in sab_levels.items() if lv == SABLevel.MAINSTREAM_DOMINANT]
chk("SAB: 0 MAINSTREAM_DOMINANT", len(ms_dominant) == 0)

balanced = [tid for tid, lv in sab_levels.items() if lv == SABLevel.BALANCED]
chk("SAB: 0 BALANCED", len(balanced) == 0)

# Exact SAB values
sab_expected = {
    "covid_pandemic_coverage": -17,
    "ukraine_russia_conflict": -20,
    "border_immigration_crisis": 20,
    "hunter_biden_laptop": 78,
    "january_6_coverage": -25,
    "wef_davos_reporting": 63,
    "us_election_integrity": 77,
    "big_pharma_regulatory_capture": 52,
    "deep_state_surveillance": 76,
}
for tid, expected in sab_expected.items():
    chk(f"SAB value {tid} == {expected}", sys_.sab(tid).raw_sab == expected)

# ══════════════════════════════════════════════════════════════════════════════
# S8 — OJCS scores
# ══════════════════════════════════════════════════════════════════════════════

section("S8: OJCS — OSINT Journalism Capability Score")

indep_ojcs = sys_.ojcs("INDEPENDENT")
ms_ojcs = sys_.ojcs("MAINSTREAM")

chk("independent OJCS raw == 70.0", abs(indep_ojcs.raw_ojcs - 70.0) < 0.01)
chk("independent OJCS level == HIGH", indep_ojcs.ojcs_level == OJCSLevel.HIGH)
chk("mainstream OJCS raw == 52.8", abs(ms_ojcs.raw_ojcs - 52.8) < 0.01)
chk("mainstream OJCS level == MODERATE", ms_ojcs.ojcs_level == OJCSLevel.MODERATE)

# Component spot checks
chk("independent audience_sourced > mainstream audience_sourced",
    indep_ojcs.audience_sourced_investigation > ms_ojcs.audience_sourced_investigation)
chk("mainstream data_analysis > independent data_analysis",
    ms_ojcs.data_analysis_depth > indep_ojcs.data_analysis_depth)
chk("OJCS gap > 15 (independent leads)",
    abs(indep_ojcs.raw_ojcs - ms_ojcs.raw_ojcs) > 15)

# Ecosystem accessor
chk("ojcs() default = INDEPENDENT", sys_.ojcs().ecosystem == MediaEcosystem.INDEPENDENT)

# ══════════════════════════════════════════════════════════════════════════════
# S9 — ISI scores
# ══════════════════════════════════════════════════════════════════════════════

section("S9: ISI — Incentive Structure Index")

indep_isi = sys_.isi("INDEPENDENT")
ms_isi = sys_.isi("MAINSTREAM")

chk("independent ISI raw == 65.0", abs(indep_isi.raw_isi - 65.0) < 0.01)
chk("independent ISI level == HIGH", indep_isi.isi_level == ISILevel.HIGH)
chk("mainstream ISI raw == 67.33", abs(ms_isi.raw_isi - 67.33) < 0.01)
chk("mainstream ISI level == HIGH", ms_isi.isi_level == ISILevel.HIGH)

# Both HIGH
chk("both ecosystems ISI level == HIGH",
    indep_isi.isi_level == ISILevel.HIGH and ms_isi.isi_level == ISILevel.HIGH)

# Driver contrast
chk("independent revenue_dependence > mainstream",
    indep_isi.revenue_dependence > ms_isi.revenue_dependence)
chk("independent audience_sensitivity > mainstream",
    indep_isi.audience_sensitivity > ms_isi.audience_sensitivity)
chk("mainstream institutional_constraint > independent",
    ms_isi.institutional_constraint > indep_isi.institutional_constraint)
chk("independent institutional_constraint < 30",
    indep_isi.institutional_constraint < 30)
chk("mainstream institutional_constraint > 75",
    ms_isi.institutional_constraint > 75)

# Default accessor
chk("isi() default = INDEPENDENT", sys_.isi().ecosystem == MediaEcosystem.INDEPENDENT)

# ══════════════════════════════════════════════════════════════════════════════
# S10 — Rankings
# ══════════════════════════════════════════════════════════════════════════════

section("S10: Rankings")

ranked_ndi = sys_.rank_by_ndi()
chk("rank_by_ndi() returns 9 topics", len(ranked_ndi) == 9)
chk("rank_by_ndi()[0] == hunter_biden_laptop", ranked_ndi[0] == "hunter_biden_laptop")
chk("rank_by_ndi()[-1] == ukraine_russia_conflict", ranked_ndi[-1] == "ukraine_russia_conflict")
chk("rank_by_ndi() hunter_biden NDI == 95.0",
    abs(sys_.ndi(ranked_ndi[0]).raw_ndi - 95.0) < 0.01)
chk("rank_by_ndi() ukraine NDI == 44.67",
    abs(sys_.ndi(ranked_ndi[-1]).raw_ndi - 44.67) < 0.01)

# NDI rank order spot-checks
chk("rank_by_ndi()[1] == deep_state_surveillance", ranked_ndi[1] == "deep_state_surveillance")
chk("rank_by_ndi()[2] == us_election_integrity", ranked_ndi[2] == "us_election_integrity")
chk("rank_by_ndi()[3] == wef_davos_reporting", ranked_ndi[3] == "wef_davos_reporting")

ranked_sab = sys_.rank_by_sab()
chk("rank_by_sab() returns 9 topics", len(ranked_sab) == 9)
chk("rank_by_sab()[0] == hunter_biden_laptop", ranked_sab[0] == "hunter_biden_laptop")
chk("rank_by_sab()[-1] == january_6_coverage", ranked_sab[-1] == "january_6_coverage")
chk("rank_by_sab() hunter_biden SAB == 78", sys_.sab(ranked_sab[0]).raw_sab == 78)
chk("rank_by_sab() january_6 SAB == -25", sys_.sab(ranked_sab[-1]).raw_sab == -25)

# SAB rank order spot-checks
chk("rank_by_sab()[1] == us_election_integrity", ranked_sab[1] == "us_election_integrity")
chk("rank_by_sab()[2] == deep_state_surveillance", ranked_sab[2] == "deep_state_surveillance")

ranked_gap = sys_.rank_by_nfsi_gap()
chk("rank_by_nfsi_gap() returns 9 topics", len(ranked_gap) == 9)
chk("rank_by_nfsi_gap()[0] == hunter_biden_laptop", ranked_gap[0] == "hunter_biden_laptop")
chk("rank_by_nfsi_gap()[-1] == january_6_coverage", ranked_gap[-1] == "january_6_coverage")

# NFSI gap values
chk("nfsi_gap(hunter_biden) == 65.0", abs(sys_.nfsi_gap("hunter_biden_laptop") - 65.0) < 0.01)
chk("nfsi_gap(january_6) == 5.0", abs(sys_.nfsi_gap("january_6_coverage") - 5.0) < 0.01)
chk("nfsi_gap(deep_state) == 56.67", abs(sys_.nfsi_gap("deep_state_surveillance") - 56.67) < 0.01)
chk("nfsi_gap(us_election) == 54.33", abs(sys_.nfsi_gap("us_election_integrity") - 54.33) < 0.01)

# ══════════════════════════════════════════════════════════════════════════════
# S11 — Classification helpers
# ══════════════════════════════════════════════════════════════════════════════

section("S11: Classification helpers")

opp = sys_.oppositional_topics()
chk("oppositional_topics() returns 4", len(opp) == 4)
chk("hunter_biden in oppositional_topics()", "hunter_biden_laptop" in opp)
chk("wef_davos in oppositional_topics()", "wef_davos_reporting" in opp)
chk("us_election in oppositional_topics()", "us_election_integrity" in opp)
chk("deep_state in oppositional_topics()", "deep_state_surveillance" in opp)

hd = sys_.high_divergence_topics()
chk("high_divergence_topics() returns 8 (HIGH + OPPOSITIONAL)", len(hd) == 8)
chk("ukraine NOT in high_divergence_topics() (MODERATE_DIVERGENCE)",
    "ukraine_russia_conflict" not in hd)
chk("hunter_biden in high_divergence_topics()", "hunter_biden_laptop" in hd)
chk("covid in high_divergence_topics()", "covid_pandemic_coverage" in hd)

id_ = sys_.independent_dominant_topics()
chk("independent_dominant_topics() returns 5", len(id_) == 5)
chk("hunter_biden in independent_dominant_topics()", "hunter_biden_laptop" in id_)
chk("border NOT in independent_dominant_topics() (INDEPENDENT_LEANING only)",
    "border_immigration_crisis" not in id_)

ml = sys_.mainstream_leaning_topics()
chk("mainstream_leaning_topics() returns 3", len(ml) == 3)
chk("covid in mainstream_leaning_topics()", "covid_pandemic_coverage" in ml)
chk("ukraine in mainstream_leaning_topics()", "ukraine_russia_conflict" in ml)
chk("january_6 in mainstream_leaning_topics()", "january_6_coverage" in ml)

# Registry-level helpers
chk("registry.get_oppositional_topics() returns 4", len(reg.get_oppositional_topics()) == 4)
chk("registry.get_high_ndi_topics() returns 8", len(reg.get_high_ndi_topics()) == 8)
chk("registry.get_independent_dominant_topics() returns 5",
    len(reg.get_independent_dominant_topics()) == 5)
chk("registry.get_mainstream_leaning_topics() returns 3",
    len(reg.get_mainstream_leaning_topics()) == 3)

# ══════════════════════════════════════════════════════════════════════════════
# S12 — NFSI gap analysis
# ══════════════════════════════════════════════════════════════════════════════

section("S12: NFSI gap analysis")

gaps = {tid: sys_.nfsi_gap(tid) for tid in TOPIC_IDS}
chk("all 9 topics have a gap value", len(gaps) == 9)
chk("all gaps > 0 (independent always faster)", all(g > 0 for g in gaps.values()))
chk("max gap == hunter_biden (65.0)", max(gaps, key=gaps.get) == "hunter_biden_laptop")
chk("min gap == january_6 (5.0)", min(gaps, key=gaps.get) == "january_6_coverage")
chk("gap rank 2 == deep_state (56.67)",
    abs(gaps["deep_state_surveillance"] - 56.67) < 0.01)
chk("gap rank 3 == us_election (54.33)",
    abs(gaps["us_election_integrity"] - 54.33) < 0.01)
chk("gap rank 4 == border (45.0)",
    abs(gaps["border_immigration_crisis"] - 45.0) < 0.01)
chk("gap rank 8 == ukraine (26.67)",
    abs(gaps["ukraine_russia_conflict"] - 26.67) < 0.01)
chk("gap rank 7 == wef_davos (36.0)",
    abs(gaps["wef_davos_reporting"] - 36.0) < 0.01)

# ══════════════════════════════════════════════════════════════════════════════
# S13 — Ecosystem comparison
# ══════════════════════════════════════════════════════════════════════════════

section("S13: Ecosystem comparison")

comparison = sys_.ecosystem_comparison()
chk("ecosystem_comparison() returns dict", isinstance(comparison, dict))
chk("comparison has 'ojcs' key", "ojcs" in comparison)
chk("comparison has 'isi' key", "isi" in comparison)
chk("comparison has 'nfsi' key", "nfsi" in comparison)
chk("comparison has 'ndi' key", "ndi" in comparison)
chk("comparison has 'sab' key", "sab" in comparison)
chk("comparison has 'rankings' key", "rankings" in comparison)
chk("comparison ojcs INDEPENDENT score == 70.0",
    abs(comparison["ojcs"]["INDEPENDENT"]["score"] - 70.0) < 0.01)
chk("comparison ojcs MAINSTREAM score == 52.8",
    abs(comparison["ojcs"]["MAINSTREAM"]["score"] - 52.8) < 0.01)
chk("comparison isi INDEPENDENT score == 65.0",
    abs(comparison["isi"]["INDEPENDENT"]["score"] - 65.0) < 0.01)
chk("comparison nfsi has 9 topics", len(comparison["nfsi"]) == 9)
chk("comparison rankings has by_ndi", "by_ndi" in comparison["rankings"])
chk("comparison rankings by_ndi[0] == hunter_biden",
    comparison["rankings"]["by_ndi"][0] == "hunter_biden_laptop")

# ══════════════════════════════════════════════════════════════════════════════
# S14 — Agent outputs
# ══════════════════════════════════════════════════════════════════════════════

section("S14: Agent outputs")

AGENT_KEYS = [
    "independent_tracker", "mainstream_tracker",
    "divergence", "osint", "incentive", "balance",
]
for key in AGENT_KEYS:
    out = sys_.agent_output(key)
    chk(f"agent '{key}' output is dict", isinstance(out, dict))
    chk(f"agent '{key}' output has 'agent' key", "agent" in out)
    chk(f"agent '{key}' key matches", out["agent"] == key)

# IndependentTrackerAgent specifics
it = sys_.agent_output("independent_tracker")
chk("independent_tracker entity_count == 7", it["entity_count"] == 7)
chk("independent_tracker nfsi avg > 80",  it["nfsi"]["avg"] > 80)
chk("independent_tracker nfsi rapid_topics == 9", it["nfsi"]["rapid_topics"] == 9)
chk("independent_tracker vvs extreme_speed_topics == 2",
    it["vvs"]["extreme_speed_topics"] == 2)
chk("independent_tracker vvs speed_weighted_topics == 7",
    it["vvs"]["speed_weighted_topics"] == 7)

# MainstreamTrackerAgent specifics
mt = sys_.agent_output("mainstream_tracker")
chk("mainstream_tracker entity_count == 5", mt["entity_count"] == 5)
chk("mainstream_tracker suppression nfsi_low_topics == ['hunter_biden_laptop']",
    mt["suppression_signatures"]["nfsi_low_topics"] == ["hunter_biden_laptop"])
chk("mainstream_tracker vvs distribution has VERIFICATION_WEIGHTED key",
    VVSLevel.VERIFICATION_WEIGHTED.value in mt["vvs"]["distribution"])

# DivergenceAgent specifics
div = sys_.agent_output("divergence")
chk("divergence agent has 'ndi' key", "ndi" in div)
chk("divergence agent has 'ncd' key", "ncd" in div)
chk("divergence ndi most_oppositional == hunter_biden",
    div["ndi"]["most_oppositional"]["topic_id"] == "hunter_biden_laptop")
chk("divergence ndi least_divergent == ukraine",
    div["ndi"]["least_divergent"]["topic_id"] == "ukraine_russia_conflict")

# OSINTAgent specifics
osa = sys_.agent_output("osint")
chk("osint INDEPENDENT ojcs == 70.0", abs(osa["INDEPENDENT"]["ojcs"] - 70.0) < 0.01)
chk("osint MAINSTREAM ojcs == 52.8", abs(osa["MAINSTREAM"]["ojcs"] - 52.8) < 0.01)
chk("osint INDEPENDENT validated == True", osa["INDEPENDENT"]["validated"] is True)
chk("osint MAINSTREAM validated == True", osa["MAINSTREAM"]["validated"] is True)
chk("osint gap > 0 (independent leads)", osa["gap"] > 0)

# IncentiveAgent specifics
inc = sys_.agent_output("incentive")
chk("incentive INDEPENDENT isi == 65.0",
    abs(inc["INDEPENDENT"]["isi"] - 65.0) < 0.01)
chk("incentive MAINSTREAM isi == 67.33",
    abs(inc["MAINSTREAM"]["isi"] - 67.33) < 0.01)
chk("incentive both levels HIGH",
    inc["INDEPENDENT"]["level"] == "High" and inc["MAINSTREAM"]["level"] == "High")

# BalanceAgent specifics
bal = sys_.agent_output("balance")
chk("balance agent has summary",  "summary" in bal)
chk("balance summary independent_dominant_count == 5",
    bal["summary"]["independent_dominant_count"] == 5)
chk("balance summary mainstream_leaning_count == 3",
    bal["summary"]["mainstream_leaning_count"] == 3)
chk("balance coverage_extremes most_independent_dominant == hunter_biden",
    bal["coverage_extremes"]["most_independent_dominant"]["topic_id"] == "hunter_biden_laptop")
chk("balance coverage_extremes most_mainstream_dominant == january_6",
    bal["coverage_extremes"]["most_mainstream_dominant"]["topic_id"] == "january_6_coverage")

# ══════════════════════════════════════════════════════════════════════════════
# S15 — MEIR report
# ══════════════════════════════════════════════════════════════════════════════

section("S15: MEIR — Media Ecosystem Intelligence Report")

meir = sys_.meir()
chk("meir() returns dict", isinstance(meir, dict))
chk("meir module == 'IPMSIS v1.0'", meir["module"] == "IPMSIS v1.0")
chk("meir report_type == 'MEIR'", meir["report_type"] == "MEIR")
chk("meir has 'algorithms' key", "algorithms" in meir)
chk("meir algorithms has 7 entries", len(meir["algorithms"]) == 7)
chk("meir algorithms has NFSI", "NFSI" in meir["algorithms"])
chk("meir algorithms has VVS", "VVS" in meir["algorithms"])
chk("meir algorithms has NDI", "NDI" in meir["algorithms"])
chk("meir algorithms has NCD", "NCD" in meir["algorithms"])
chk("meir algorithms has OJCS", "OJCS" in meir["algorithms"])
chk("meir algorithms has ISI", "ISI" in meir["algorithms"])
chk("meir algorithms has SAB", "SAB" in meir["algorithms"])
chk("meir entities total == 12", meir["entities"]["total"] == 12)
chk("meir entities independent == 7", meir["entities"]["independent"] == 7)
chk("meir entities mainstream == 5", meir["entities"]["mainstream"] == 5)
chk("meir topics total == 9", meir["topics"]["total"] == 9)
chk("meir topics oppositional_ndi == 4", len(meir["topics"]["oppositional_ndi"]) == 4)
chk("meir topics independent_dominant_sab == 5",
    len(meir["topics"]["independent_dominant_sab"]) == 5)
chk("meir topics mainstream_leaning_sab == 3",
    len(meir["topics"]["mainstream_leaning_sab"]) == 3)
chk("meir topics high_divergence_ndi == 8", len(meir["topics"]["high_divergence_ndi"]) == 8)
chk("meir has 'ecosystem_scores' key", "ecosystem_scores" in meir)
chk("meir ecosystem_scores INDEPENDENT ojcs == 70.0",
    abs(meir["ecosystem_scores"]["INDEPENDENT"]["ojcs"] - 70.0) < 0.01)
chk("meir ecosystem_scores MAINSTREAM ojcs_level == MODERATE",
    meir["ecosystem_scores"]["MAINSTREAM"]["ojcs_level"] == "Moderate")
chk("meir has 'rankings' key", "rankings" in meir)
chk("meir integration_targets includes mpss", "mpss" in meir["integration_targets"])
chk("meir integration_targets includes dcds", "dcds" in meir["integration_targets"])
chk("meir integration_targets length == 5", len(meir["integration_targets"]) == 5)

# ══════════════════════════════════════════════════════════════════════════════
# S16 — Veritaxis entry
# ══════════════════════════════════════════════════════════════════════════════

section("S16: Veritaxis entry")

ve = sys_.veritaxis_entry()
chk("veritaxis_entry() returns dict", isinstance(ve, dict))
chk("module_id == 'ipmsis'", ve["module_id"] == "ipmsis")
chk("version == '1.0'", ve["version"] == "1.0")
chk("layer == 'layer_2_intelligence'", ve["layer"] == "layer_2_intelligence")
chk("status == 'production'", ve["status"] == "production")
chk("algorithms == 7", ve["algorithms"] == 7)
chk("algorithm_ids has 7 entries", len(ve["algorithm_ids"]) == 7)
chk("agents == 6", ve["agents"] == 6)
chk("agent_ids has 6 entries", len(ve["agent_ids"]) == 6)
chk("topics == 9", ve["topics"] == 9)
chk("entities == 12", ve["entities"] == 12)
chk("output_format == 'MEIR'", ve["output_format"] == "MEIR")
chk("integration_targets has 5 entries", len(ve["integration_targets"]) == 5)
chk("stack_position == 6", ve["stack_position"] == 6)

# ══════════════════════════════════════════════════════════════════════════════
# S17 — Boundary conditions and edge cases
# ══════════════════════════════════════════════════════════════════════════════

section("S17: Boundary conditions and edge cases")

# VVS boundary: EXTREME_SPEED is strictly < -50
chk("border indep VVS = -52 → EXTREME_SPEED (< -50)",
    sys_.vvs("border_immigration_crisis").independent_vvs == -52 and
    sys_.vvs("border_immigration_crisis").independent_vvs_level == VVSLevel.EXTREME_SPEED)

# NFSI boundary: RAPID starts at > 75
chk("january_6 indep NFSI = 77.67 → RAPID (> 75)",
    sys_.nfsi("january_6_coverage").independent_nfsi > 75 and
    sys_.nfsi("january_6_coverage").independent_nfsi_level == NFSILevel.RAPID)

# NDI boundary: OPPOSITIONAL starts at > 80
chk("wef_davos NDI = 85.0 → OPPOSITIONAL (> 80)",
    sys_.ndi("wef_davos_reporting").raw_ndi > 80 and
    sys_.ndi("wef_davos_reporting").ndi_level == NDILevel.OPPOSITIONAL)

# NDI boundary: HIGH_DIVERGENCE top (january_6 = 77.33 < 80 → HIGH not OPPOSITIONAL)
chk("january_6 NDI = 77.33 → HIGH_DIVERGENCE (not OPPOSITIONAL)",
    sys_.ndi("january_6_coverage").raw_ndi < 80 and
    sys_.ndi("january_6_coverage").ndi_level == NDILevel.HIGH_DIVERGENCE)

# SAB: +20 is INDEPENDENT_LEANING (< 50), not INDEPENDENT_DOMINANT
chk("border SAB = +20 → INDEPENDENT_LEANING (not DOMINANT, needs ≥ 50)",
    sys_.sab("border_immigration_crisis").raw_sab == 20 and
    sys_.sab("border_immigration_crisis").sab_level == SABLevel.INDEPENDENT_LEANING)

# ISI: both HIGH despite different mixes
chk("ISI both HIGH verifies counterintuitive equal constraint magnitude",
    sys_.isi("INDEPENDENT").isi_level == ISILevel.HIGH and
    sys_.isi("MAINSTREAM").isi_level == ISILevel.HIGH)

# NCD = 0 would be EQUAL_COHESION — none in dataset
chk("no NCD == EQUAL_COHESION in dataset",
    all(sys_.ncd(tid).ncd_level != NCDLevel.EQUAL_COHESION for tid in TOPIC_IDS))

# Scoring engine validation: all formulas re-derive correctly
from layer_2_intelligence.ipmsis.scoring_engine import IPMSISEngine
engine = IPMSISEngine(reg)
val = engine.validate_all()

for tid in TOPIC_IDS:
    chk(f"NFSI formula validated for {tid}",
        val["nfsi"][tid]["independent"]["match"] and val["nfsi"][tid]["mainstream"]["match"])
    chk(f"VVS formula validated for {tid}",
        val["vvs"][tid]["independent"]["match"] and val["vvs"][tid]["mainstream"]["match"])
    chk(f"NDI formula validated for {tid}", val["ndi"][tid]["match"])
    chk(f"NCD formula validated for {tid}", val["ncd"][tid]["match"])
    chk(f"SAB formula validated for {tid}", val["sab"][tid]["match"])

for eid in ("INDEPENDENT", "MAINSTREAM"):
    chk(f"OJCS formula validated for {eid}", val["ojcs"][eid]["match"])
    chk(f"ISI formula validated for {eid}", val["isi"][eid]["match"])

# ══════════════════════════════════════════════════════════════════════════════
# Final report
# ══════════════════════════════════════════════════════════════════════════════

total = PASS + FAIL
print(f"\n{'='*60}")
print(f"IPMSIS Smoke Test: {PASS}/{total} PASS  |  {FAIL} FAIL")
print(f"{'='*60}")

if FAIL > 0:
    sys.exit(FAIL)
