"""
smoke_bsews.py — BSEWS Smoke Test (comprehensive validation)
Run from: s:\Stack Template\module_bench\thinking_module\thinking_types
  python smoke_bsews.py
"""
import sys
sys.path.insert(0, ".")

from layer_2_intelligence.bsews import BSEWSSystem
from layer_2_intelligence.bsews.models import (
    BSLLevel, SLMLevel, CGILevel, AlertStatus, UndercoverageArchetype,
)

PASS = 0
FAIL = 0


def check(label: str, condition: bool, detail: str = "") -> None:
    global PASS, FAIL
    if condition:
        print(f"  [PASS] {label}")
        PASS += 1
    else:
        print(f"  [FAIL] {label}" + (f" — {detail}" if detail else ""))
        FAIL += 1


# ── Bootstrap ──────────────────────────────────────────────────────────────
m = BSEWSSystem()
m.load(verbose=False)
reg = m.registry

# ── 1. Registry Sizes ──────────────────────────────────────────────────────
print("\n── 1. Registry Sizes ──────────────────────────────────────────────────")
check("signals == 5",           len(reg.signals)           == 5)
check("anomaly_records == 5",   len(reg.anomaly_records)   == 5)
check("cgi_records == 5",       len(reg.cgi_records)       == 5)
check("cpds_records == 5",      len(reg.cpds_records)      == 5)
check("slm_records == 5",       len(reg.slm_records)       == 5)
check("bsl_records == 5",       len(reg.bsl_records)       == 5)
check("archetype_records == 5", len(reg.archetype_records) == 5)
check("audit_records == 5",     len(reg.audit_records)     == 5)

# ── 2. Agent Swarm ─────────────────────────────────────────────────────────
print("\n── 2. Agent Swarm ──────────────────────────────────────────────────────")
EXPECTED_KEYS = [
    "anomaly", "coverage_gap", "divergence", "suppression_model",
    "black_swan", "archetype", "audit",
]
check("7 agents present", len(m.agents) == 7)
for key in EXPECTED_KEYS:
    present = key in m.agents
    check(f"agent '{key}' present", present)
    if present:
        desc = m.agents[key].describe()
        check(f"agent '{key}' describe() has 'agent' key", "agent" in desc)

# ── 3. BSL Scoring ─────────────────────────────────────────────────────────
print("\n── 3. BSL Scoring ──────────────────────────────────────────────────────")
dis_bsl = m.bsl("disinformation_campaign").bsl_score
pol_bsl = m.bsl("political_realignment").bsl_score
ep_bsl  = m.bsl("emerging_pathogen").bsl_score
fc_bsl  = m.bsl("financial_contagion").bsl_score

check("disinformation_campaign BSL > 80",  dis_bsl > 80,  f"got {dis_bsl}")
check("political_realignment BSL < 50",    pol_bsl < 50,  f"got {pol_bsl}")
check("emerging_pathogen BSL > 60",        ep_bsl  > 60,  f"got {ep_bsl}")
check("financial_contagion BSL > 60",      fc_bsl  > 60,  f"got {fc_bsl}")

ranked = m.rank_by_bsl()
check("rank_by_bsl()[0] == disinformation_campaign",
      ranked[0][0] == "disinformation_campaign", f"got {ranked[0][0]}")

# ── 4. BSL Levels & Alert Status ───────────────────────────────────────────
print("\n── 4. BSL Levels & Alert Status ────────────────────────────────────────")
check("disinformation bsl_level == CRITICAL",
      m.bsl("disinformation_campaign").bsl_level == BSLLevel.CRITICAL,
      f"got {m.bsl('disinformation_campaign').bsl_level}")
check("political_realignment bsl_level == WATCH",
      m.bsl("political_realignment").bsl_level == BSLLevel.WATCH,
      f"got {m.bsl('political_realignment').bsl_level}")
check("disinformation alert_status == CRITICAL",
      m.bsl("disinformation_campaign").alert_status == AlertStatus.CRITICAL)
check("emerging_pathogen alert_status == ELEVATED",
      m.bsl("emerging_pathogen").alert_status == AlertStatus.ELEVATED)
check("supply_chain_collapse alert_status == WATCH",
      m.bsl("supply_chain_collapse").alert_status == AlertStatus.WATCH)

# ── 5. Critical & Elevated Signals ─────────────────────────────────────────
print("\n── 5. Alerts & Signal Lists ────────────────────────────────────────────")
critical = m.critical_signals()
elevated = m.elevated_signals()
alerts   = m.get_alerts()

check("disinformation in critical_signals",      "disinformation_campaign" in critical)
check("political_realignment NOT in critical",   "political_realignment" not in critical)
check("emerging_pathogen in elevated_signals",   "emerging_pathogen" in elevated)
check("financial_contagion in elevated_signals", "financial_contagion" in elevated)
check("alerts['critical'] non-empty",            len(alerts.get("critical", [])) >= 1)
check("alerts['elevated'] non-empty",            len(alerts.get("elevated", [])) >= 1)
check("alerts['watch'] non-empty",               len(alerts.get("watch", [])) >= 1)

# ── 6. Anomaly Scoring ─────────────────────────────────────────────────────
print("\n── 6. Anomaly Scoring ──────────────────────────────────────────────────")
ep_anom  = m.anomaly("emerging_pathogen").anomaly_score
dis_anom = m.anomaly("disinformation_campaign").anomaly_score
pol_anom = m.anomaly("political_realignment").anomaly_score

check("emerging_pathogen anomaly > 75",         ep_anom  > 75,  f"got {ep_anom}")
check("disinformation_campaign anomaly > 80",   dis_anom > 80,  f"got {dis_anom}")
check("political_realignment anomaly < 60",     pol_anom < 60,  f"got {pol_anom}")
check("rank_by_anomaly()[0] == disinformation",
      m.rank_by_anomaly()[0][0] == "disinformation_campaign",
      f"got {m.rank_by_anomaly()[0][0]}")

# ── 7. CGI Coverage Gaps ───────────────────────────────────────────────────
print("\n── 7. CGI Coverage Gaps ────────────────────────────────────────────────")
dis_cgi = m.cgi("disinformation_campaign")
pol_cgi = m.cgi("political_realignment")

check("disinformation cgi_level == SIGNIFICANT_GAP",
      dis_cgi.cgi_level == CGILevel.SIGNIFICANT_GAP, f"got {dis_cgi.cgi_level}")
check("political_realignment cgi_level == NO_GAP",
      pol_cgi.cgi_level == CGILevel.NO_GAP, f"got {pol_cgi.cgi_level}")
check("disinformation cgi_score > 60",   dis_cgi.cgi_score > 60, f"got {dis_cgi.cgi_score}")
check("political_realignment cgi_score < 15", pol_cgi.cgi_score < 15, f"got {pol_cgi.cgi_score}")

sig_gaps = m.significant_gaps(50.0)
check("disinformation in significant_gaps", "disinformation_campaign" in sig_gaps)
check("political_realignment NOT in significant_gaps",
      "political_realignment" not in sig_gaps)

# ── 8. CPDS Divergence ────────────────────────────────────────────────────
print("\n── 8. CPDS Cross-Platform Divergence ───────────────────────────────────")
dis_cpds = m.cpds("disinformation_campaign")
pol_cpds = m.cpds("political_realignment")
ep_cpds  = m.cpds("emerging_pathogen")

check("disinformation cpds_normalized > 90",   dis_cpds.cpds_normalized > 90,
      f"got {dis_cpds.cpds_normalized}")
check("political_realignment cpds_normalized < 30", pol_cpds.cpds_normalized < 30,
      f"got {pol_cpds.cpds_normalized}")
check("emerging_pathogen cpds_normalized > 80", ep_cpds.cpds_normalized > 80,
      f"got {ep_cpds.cpds_normalized}")
check("disinformation cpds_raw > 0.8", dis_cpds.cpds_raw > 0.8,
      f"got {dis_cpds.cpds_raw}")
check("political_realignment cpds_raw < 0", pol_cpds.cpds_raw < 0,
      f"got {pol_cpds.cpds_raw}")

high_div = m.high_divergence(70.0)
check("disinformation in high_divergence", "disinformation_campaign" in high_div)
check("emerging_pathogen in high_divergence", "emerging_pathogen" in high_div)

# ── 9. SLM Suppression Likelihood ────────────────────────────────────────
print("\n── 9. SLM Suppression Likelihood ───────────────────────────────────────")
dis_slm = m.slm("disinformation_campaign")
pol_slm = m.slm("political_realignment")
sc_slm  = m.slm("supply_chain_collapse")

check("disinformation slm_level == ELEVATED_LIKELIHOOD",
      dis_slm.slm_level == SLMLevel.ELEVATED_LIKELIHOOD, f"got {dis_slm.slm_level}")
check("political_realignment slm_level == UNLIKELY",
      pol_slm.slm_level == SLMLevel.UNLIKELY, f"got {pol_slm.slm_level}")
check("supply_chain_collapse slm_level == POSSIBLE",
      sc_slm.slm_level == SLMLevel.POSSIBLE, f"got {sc_slm.slm_level}")
check("disinformation slm_score > 70",       dis_slm.slm_score > 70, f"got {dis_slm.slm_score}")
check("political_realignment slm_score < 20", pol_slm.slm_score < 20, f"got {pol_slm.slm_score}")

elev_sup = m.elevated_suppression(50.0)
check("disinformation in elevated_suppression",  "disinformation_campaign" in elev_sup)
check("political_realignment NOT in elevated_suppression",
      "political_realignment" not in elev_sup)

# ── 10. Archetype Classification ─────────────────────────────────────────
print("\n── 10. Archetype Classification ────────────────────────────────────────")
check("emerging_pathogen → COMPLEXITY_LAG",
      m.archetype("emerging_pathogen").archetype == UndercoverageArchetype.COMPLEXITY_LAG,
      f"got {m.archetype('emerging_pathogen').archetype}")
check("financial_contagion → RISK_AVERSION",
      m.archetype("financial_contagion").archetype == UndercoverageArchetype.RISK_AVERSION,
      f"got {m.archetype('financial_contagion').archetype}")
check("supply_chain → AGENDA_DISPLACEMENT",
      m.archetype("supply_chain_collapse").archetype == UndercoverageArchetype.AGENDA_DISPLACEMENT,
      f"got {m.archetype('supply_chain_collapse').archetype}")
check("political_realignment → STRUCTURAL_BLIND_SPOT",
      m.archetype("political_realignment").archetype == UndercoverageArchetype.STRUCTURAL_BLIND_SPOT,
      f"got {m.archetype('political_realignment').archetype}")
check("disinformation_campaign → RISK_AVERSION",
      m.archetype("disinformation_campaign").archetype == UndercoverageArchetype.RISK_AVERSION,
      f"got {m.archetype('disinformation_campaign').archetype}")

# ── 11. Audit Validation ──────────────────────────────────────────────────
print("\n── 11. Audit Validation ────────────────────────────────────────────────")
check("no failed audits",  len(m.failed_audits()) == 0)
check("all audit_passed",  all(r.audit_passed for r in reg.audit_records.values()))
check("disinformation corroboration >= 4",
      m.audit("disinformation_campaign").corroboration_count >= 4,
      f"got {m.audit('disinformation_campaign').corroboration_count}")
check("all corroboration >= 2",
      all(r.corroboration_count >= 2 for r in reg.audit_records.values()))
check("disinformation has counter_hypotheses",
      len(m.audit("disinformation_campaign").counter_hypotheses) >= 2)
check("disinformation has ATTRIBUTION_BIAS flag",
      "ATTRIBUTION_BIAS" in m.audit("disinformation_campaign").bias_flags)

# ── 12. Registry Critical / Elevated Helpers ─────────────────────────────
print("\n── 12. Registry Critical / Elevated Helpers ────────────────────────────")
check("registry.get_critical_signals() contains disinformation",
      "disinformation_campaign" in reg.get_critical_signals())
check("registry.get_elevated_signals() contains emerging_pathogen",
      "emerging_pathogen" in reg.get_elevated_signals())

# ── 13. Veritaxis Registry Entry ──────────────────────────────────────────
print("\n── 13. Veritaxis Registry Entry ────────────────────────────────────────")
meta = m.to_veritaxis_registry_entry()
check("module_id == 'bsews'",            meta["module_id"] == "bsews")
check("7 agents in entry",               len(meta["agents"]) == 7)
check("'msis' in integration_targets",   "msis"  in meta["integration_targets"])
check("'ngids' in integration_targets",  "ngids" in meta["integration_targets"])
check("'mpss' in integration_targets",   "mpss"  in meta["integration_targets"])
check("alert_thresholds correct",        meta["alert_thresholds"] == {"watch": 40, "elevated": 60, "critical": 80})
check("status == 'production'",          meta["status"] == "production")
check("7 algorithms listed",             len(meta["algorithms"]) == 7)

# ── Summary ───────────────────────────────────────────────────────────────
print(f"\n{'='*60}")
print(f"  BSEWS Smoke Test — PASS: {PASS}  FAIL: {FAIL}")
print(f"{'='*60}")


def test_no_failures():
    assert FAIL == 0, f"{FAIL} smoke check(s) failed"
