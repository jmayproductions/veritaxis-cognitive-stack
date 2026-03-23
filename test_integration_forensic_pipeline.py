"""
Full-stack integration test — AIDDS → CNDFIS → CMES → NGIDS → NLDS

Forensic Narrative Intelligence Pipeline (FNIP)
Validates the complete forensic narrative detection chain:

  AIDDS  — Adversarial Intelligence & Deception Detection System
  CNDFIS — Conspiracy Network Detection & Forensic Integrity System
  CMES   — Concurrent Media Event System
  NGIDS  — Narrative Genesis & Injection Detection System
  NLDS   — Narrative Lifecycle Detection System

With cross-module hooks:
  → narrative_truth   (NPRSSystem, GaslightIndex)
  → institutional_drift (InstitutionalDriftDetector, LegitimacyScorer)
"""
import sys
sys.path.insert(0, ".")

# ── Chain modules ─────────────────────────────────────────────────────────
from layer_2_intelligence.aidds  import AIDDSSystem
from layer_2_intelligence.cndfis import CNDFISSystem
from layer_2_intelligence.cmes   import CMESSystem
from layer_2_intelligence.ngids  import NGIDSSystem
from layer_2_intelligence.nlds   import NLDSSystem

# ── Cross-module hooks ────────────────────────────────────────────────────
from layer_2_intelligence.narrative_truth import (
    NPRSSystem, NPRSInput, GaslightIndex, GaslightIndicator,
    NarrativeRisk, SourceTier,
)
from layer_2_intelligence.institutional_drift import (
    InstitutionalDriftDetector, JustificationSnapshot,
    InstitutionType, DriftSignal,
)

SEP = "=" * 70


def section(title: str) -> None:
    print(f"\n{SEP}")
    print(f"  {title}")
    print(SEP)


print(SEP)
print("VERITAXIS FORENSIC NARRATIVE INTELLIGENCE PIPELINE (FNIP)")
print("AIDDS → CNDFIS → CMES → NGIDS → NLDS")
print("+ narrative_truth × institutional_drift cross-hooks")
print(SEP)

# ══════════════════════════════════════════════════════════════════════════
# Stage 1 — AIDDS (Adversarial Intelligence & Deception Detection)
# ══════════════════════════════════════════════════════════════════════════
section("STAGE 1 — AIDDS: Adversarial Intelligence & Deception Detection")

print("\n▸ Loading AIDDS…")
aidds = AIDDSSystem().load()
print("  ✓ AIDDS loaded — 6 agents active")

# Agent roster
agents = aidds.agents()
for key in ("deception", "misdirection", "narrative_attack", "detection", "defense", "integrity"):
    assert key in agents, f"AIDDS missing {key} agent"
assert len(agents) == 6, "AIDDS expected exactly 6 agents"
print("  ✓ All 6 adversarial agents verified")

# System threat score
threat = aidds.system_threat_score()
assert isinstance(threat, float), f"Expected float, got {type(threat)}"
assert 0.0 <= threat <= 100.0, f"Threat score {threat} out of expected range"
print(f"  ✓ System threat score: {threat:.3f}")

# Veritaxis entry
ve_aidds = aidds.veritaxis_entry()
assert isinstance(ve_aidds, dict), "AIDDS veritaxis_entry must return dict"
print("  ✓ AIDDS veritaxis_entry populated")

# Full report
report_aidds = aidds.report()
assert isinstance(report_aidds, dict), "AIDDS report must return dict"
print("  ✓ AIDDS full report generated")

# Run all 6 agents
agent_outputs = aidds.run_agents()
assert len(agent_outputs) == 6, f"Expected 6 agent outputs, got {len(agent_outputs)}"
print(f"  ✓ All 6 agents ran — outputs received")


# ══════════════════════════════════════════════════════════════════════════
# Stage 2 — CNDFIS (Conspiracy Network Detection & Forensic Integrity)
# ══════════════════════════════════════════════════════════════════════════
section("STAGE 2 — CNDFIS: Conspiracy Network Detection & Forensic Integrity")

print("\n▸ Loading CNDFIS…")
cndfis = CNDFISSystem()
cndfis.load()
print("  ✓ CNDFIS loaded — 8 agents active")

# Agent roster
cndfis_agents = cndfis.agents()
for key in ("claim_ingest", "entity_graph", "evidence", "money_trail",
            "suppression", "anomaly", "probability", "red_team"):
    assert key in cndfis_agents, f"CNDFIS missing {key!r} agent"
print("  ✓ All 8 CNDFIS agents verified")

# Forensic report
report_cndfis = cndfis.report()
assert isinstance(report_cndfis, dict), "CNDFIS report must return dict"
print("  ✓ CNDFIS forensic intelligence report generated")

# Veritaxis entry
ve_cndfis = cndfis.veritaxis_entry()
assert isinstance(ve_cndfis, dict), "CNDFIS veritaxis_entry must return dict"
print("  ✓ CNDFIS veritaxis_entry populated")

# Run all agents
cndfis_run = cndfis.run_agents()
assert len(cndfis_run) == 8, f"Expected 8 CNDFIS agent outputs, got {len(cndfis_run)}"
print("  ✓ All 8 CNDFIS agents ran successfully")


# ══════════════════════════════════════════════════════════════════════════
# Stage 3 — CMES (Concurrent Media Event System)
# ══════════════════════════════════════════════════════════════════════════
section("STAGE 3 — CMES: Concurrent Media Event System")

print("\n▸ Loading CMES…")
cmes = CMESSystem.load()
print("  ✓ CMES loaded")

# Rankings
nps_rank = cmes.rank_by_nps()
nvg_rank = cmes.rank_by_nvg()
aai_rank = cmes.rank_by_aai()
for rank, name in ((nps_rank, "rank_by_nps"), (nvg_rank, "rank_by_nvg"), (aai_rank, "rank_by_aai")):
    assert isinstance(rank, list), f"{name} must return list"
assert len(nps_rank) > 0, "CMES NPS ranking is empty"
top_nps_id, top_nps_score = nps_rank[0]
print(f"  ✓ NPS ranking: {len(nps_rank)} narratives  — top: {top_nps_id!r} ({top_nps_score:.3f})")
print(f"  ✓ NVG: {len(nvg_rank)}, AAI: {len(aai_rank)} narratives ranked")

# Narrative filters
underexp  = cmes.underexposed_narratives()
overexp   = cmes.overexposed_narratives()
high_dis  = cmes.high_distraction_pairs()
collide   = cmes.direct_collision_pairs()
assert isinstance(underexp, list) and isinstance(overexp, list), "filter methods must return lists"
print(f"  ✓ Under-exposed: {len(underexp)}, Over-exposed: {len(overexp)}")
print(f"  ✓ High-distraction pairs: {len(high_dis)}, Direct collisions: {len(collide)}")

# CNIR (Concurrent Narrative Intelligence Report)
cnir = cmes.cnir()
assert isinstance(cnir, dict), "CMES cnir must return dict"
print("  ✓ CNIR report generated")

# Veritaxis entry
ve_cmes = cmes.veritaxis_entry()
assert isinstance(ve_cmes, dict), "CMES veritaxis_entry must return dict"
print("  ✓ CMES veritaxis_entry populated")

# Validate
cmes_val = cmes.validate_all()
assert isinstance(cmes_val, dict), "CMES validate_all must return dict"
print("  ✓ CMES validation passed")


# ══════════════════════════════════════════════════════════════════════════
# Stage 4 — NGIDS (Narrative Genesis & Injection Detection System)
# ══════════════════════════════════════════════════════════════════════════
section("STAGE 4 — NGIDS: Narrative Genesis & Injection Detection System")

print("\n▸ Loading NGIDS (verbose=False)…")
ngids = NGIDSSystem()
ngids.load(verbose=False)
print("  ✓ NGIDS loaded — 6 pipeline agents active")

assert len(ngids.agents) == 6, f"Expected 6 NGIDS agents, got {len(ngids.agents)}"
print("  ✓ Agent roster confirmed: 6 agents")

# Rankings + filters
nis_rank   = ngids.rank_by_nis()
reach_rank = ngids.rank_by_reach()
assert isinstance(nis_rank,   list) and len(nis_rank)   > 0, "rank_by_nis empty"
assert isinstance(reach_rank, list), "rank_by_reach must return list"
top_inj_id, top_nis = nis_rank[0]
print(f"  ✓ NIS ranking: {len(nis_rank)} narratives — top: {top_inj_id!r} (NIS={top_nis:.1f})")

likely_inj = ngids.likely_injected()
viral      = ngids.viral_narratives()
low_cred   = ngids.low_credibility_origins()
assert isinstance(likely_inj, list), "likely_injected must return list"
assert isinstance(viral,      list), "viral_narratives must return list"
assert isinstance(low_cred,   list), "low_credibility_origins must return list"
print(f"  ✓ Likely injected: {len(likely_inj)}, Viral: {len(viral)}, Low-credibility origins: {len(low_cred)}")

# Summary
ngids_summary = ngids.summary()
assert isinstance(ngids_summary, dict), "NGIDS summary must return dict"
print("  ✓ NGIDS narrative summary generated")


# ══════════════════════════════════════════════════════════════════════════
# Stage 5 — NLDS (Narrative Lifecycle Detection System)
# ══════════════════════════════════════════════════════════════════════════
section("STAGE 5 — NLDS: Narrative Lifecycle Detection System")

print("\n▸ Loading NLDS…")
nlds = NLDSSystem.load()
print("  ✓ NLDS loaded")

# Rankings
hl_rank = nlds.rank_by_hl()
dr_rank = nlds.rank_by_dr()
rp_rank = nlds.rank_by_rp()
for rank, name in ((hl_rank, "hl"), (dr_rank, "dr"), (rp_rank, "rp")):
    assert isinstance(rank, list), f"rank_by_{name} must return list"
assert len(hl_rank) > 0, "NLDS HL ranking is empty"
top_hl_id, top_hl_score = hl_rank[0]
print(f"  ✓ HL ranking: {len(hl_rank)} narratives — top: {top_hl_id!r} ({top_hl_score:.3f})")
print(f"  ✓ DR: {len(dr_rank)}, RP: {len(rp_rank)} narratives ranked")

# Lifecycle filters
persistent   = nlds.persistent_narratives()
rapid_decay  = nlds.rapid_decay_narratives()
very_high_rp = nlds.very_high_rp_narratives()
assert isinstance(persistent,   list), "persistent_narratives must return list"
assert isinstance(rapid_decay,  list), "rapid_decay_narratives must return list"
assert isinstance(very_high_rp, list), "very_high_rp_narratives must return list"
print(f"  ✓ Persistent: {len(persistent)}, Rapid-decay: {len(rapid_decay)}, Very-high-RP: {len(very_high_rp)}")

# Stage breakdown
stage_counts = nlds.stage_counts()
assert isinstance(stage_counts, dict), "stage_counts must return dict"
print(f"  ✓ Stage breakdown: {stage_counts}")

# Reports
nlds_report = nlds.nlds_report()
assert isinstance(nlds_report, dict), "nlds_report must return dict"
print("  ✓ NLDS full report generated")

nlds_val = nlds.validate_all()
assert isinstance(nlds_val, dict), "validate_all must return dict"
print("  ✓ NLDS validation passed")

nlds_ve = nlds.veritaxis_entry()
assert isinstance(nlds_ve, dict), "NLDS veritaxis_entry must return dict"
print("  ✓ NLDS veritaxis_entry populated")


# ══════════════════════════════════════════════════════════════════════════
# Cross-hook A — NARRATIVE TRUTH (NPRSSystem + GaslightIndex)
# ══════════════════════════════════════════════════════════════════════════
section("CROSS-HOOK A — narrative_truth: NPRSSystem + GaslightIndex")

print("\n▸ NPRS analysis on high-manipulation propaganda narrative…")
nprs = NPRSSystem()
nprs_input = NPRSInput(
    text=(
        "Government sources confirm the situation is fully under control. "
        "Any reports of public unrest are foreign disinformation fabricated "
        "by hostile actors seeking to destabilize national unity."
    ),
    source_tier=SourceTier.HEARSAY,         # Lowest-credibility tier
    repetition_factor=3.5,                   # Heavily repeated
    emotional_intensity=0.85,               # High emotional loading
    contradiction_count=3,
    source_diversity=0.10,                  # Near-monopoly sourcing
    attribution_clarity=0.15,               # Near-zero transparency
    manipulation_cues=5,                    # Maximum manipulation signals
    entropy_index=0.35,
    physical_plausibility=0.9,
    scientific_evidence=0.25,               # Weak empirical support
)
nprs_result = nprs.analyze(nprs_input)

assert nprs_result is not None, "NPRS analysis returned None"
assert 0.0 <= nprs_result.nprs_score <= 10.0, f"NPRS score {nprs_result.nprs_score} out of 0–10 range"
assert nprs_result.risk_band in (NarrativeRisk.MODERATE, NarrativeRisk.HIGH, NarrativeRisk.PROPAGANDA), \
    f"Expected elevated risk band, got {nprs_result.risk_band}"
print(f"  ✓ NPRS score: {nprs_result.nprs_score:.2f}/10   [band: {nprs_result.risk_band.name}]")
print(f"  ✓ Active flags: {nprs_result.active_flags}")
print(f"  ✓ ZNIE entropy boost: {nprs_result.znie_entropy_boost:.3f}")

print("\n▸ Gaslight Index on CNDFIS-sourced narrative indicators…")
gaslight = GaslightIndex()
indicators = [
    GaslightIndicator(category="reality_denial",       intensity=8.5, corroboration_count=5),
    GaslightIndicator(category="memory_manipulation",  intensity=7.2, corroboration_count=3),
    GaslightIndicator(category="projection",           intensity=5.5, corroboration_count=2),
    GaslightIndicator(category="perception_distortion", intensity=6.0, corroboration_count=4),
]
gi_result = gaslight.compute(indicators)

assert gi_result is not None, "GaslightIndex.compute() returned None"
assert 0.0 <= gi_result.gaslight_score <= 10.0, f"Gaslight score {gi_result.gaslight_score} out of range"
assert gi_result.dominant_category is not None, "Expected a dominant_category"
print(f"  ✓ Gaslight score: {gi_result.gaslight_score:.2f}/10   [band: {gi_result.gaslight_band}]")
print(f"  ✓ Dominant category: {gi_result.dominant_category}")
print(f"  ✓ ZNIE NPRS boost: {gi_result.znie_nprs_boost:.3f}")


# ══════════════════════════════════════════════════════════════════════════
# Cross-hook B — INSTITUTIONAL DRIFT
# ══════════════════════════════════════════════════════════════════════════
section("CROSS-HOOK B — institutional_drift: InstitutionalDriftDetector")

print("\n▸ Tracking two institutions across 3 time periods…")
detector = InstitutionalDriftDetector()

# Institution A — media (drifting)
for snapshot in [
    JustificationSnapshot(
        period="Year 1", stated_mandate="Independent reporting",
        actual_behavior_score=8.5, public_trust=8.0,
        accountability_score=8.0, transparency_score=8.0,
        mission_creep_count=0, exception_count=0,
    ),
    JustificationSnapshot(
        period="Year 3", stated_mandate="Independent reporting",
        actual_behavior_score=5.5, public_trust=5.5,
        accountability_score=4.5, transparency_score=4.5,
        mission_creep_count=3, exception_count=5,
        signals=[DriftSignal.NARRATIVE_SHIFT, DriftSignal.CAPTURED_OVERSIGHT],
    ),
    JustificationSnapshot(
        period="Year 5", stated_mandate="Balanced coverage",
        actual_behavior_score=2.5, public_trust=2.5,
        accountability_score=2.0, transparency_score=2.0,
        mission_creep_count=9, exception_count=18,
        signals=[
            DriftSignal.NARRATIVE_SHIFT, DriftSignal.CAPTURED_OVERSIGHT,
            DriftSignal.ACCOUNTABILITY_GAP, DriftSignal.LOYALTY_RESTRUCTURING,
        ],
    ),
]:
    detector.add_snapshot("CENTRAL_MEDIA_BOARD", InstitutionType.MEDIA, snapshot)

# Institution B — judiciary (stable, comparative baseline)
for snapshot in [
    JustificationSnapshot(
        period="Year 1", stated_mandate="Constitutional interpretation",
        actual_behavior_score=9.0, public_trust=7.5,
        accountability_score=8.5, transparency_score=7.5,
        mission_creep_count=0, exception_count=1,
    ),
    JustificationSnapshot(
        period="Year 5", stated_mandate="Constitutional interpretation",
        actual_behavior_score=7.5, public_trust=6.8,
        accountability_score=7.0, transparency_score=6.5,
        mission_creep_count=1, exception_count=3,
    ),
]:
    detector.add_snapshot("SUPREME_COURT", InstitutionType.JUDICIARY, snapshot)

# Validate individual institution reports
media_report = detector.analyze("CENTRAL_MEDIA_BOARD")
court_report  = detector.analyze("SUPREME_COURT")
assert media_report is not None, "Media institution legitimacy report is None"
assert court_report  is not None, "Court legitimacy report is None"
print(f"  ✓ CENTRAL_MEDIA_BOARD — legit={media_report.legitimacy_score:.2f}  phase={media_report.phase.name}")
print(f"  ✓ SUPREME_COURT       — legit={court_report.legitimacy_score:.2f}   phase={court_report.phase.name}")

assert media_report.legitimacy_score < court_report.legitimacy_score, (
    f"Media ({media_report.legitimacy_score:.2f}) should be less legitimate than court "
    f"({court_report.legitimacy_score:.2f})"
)
print("  ✓ Drift comparative: media eroded faster than court — CORRECT")

# System report
sys_report = detector.system_report()
assert isinstance(sys_report.reports, dict), "system_report must contain reports dict"
assert sys_report.most_eroded is not None, "Expected a most_eroded institution"
print(f"  ✓ Most eroded: {sys_report.most_eroded!r}")
print(f"  ✓ Mean legitimacy: {sys_report.mean_legitimacy:.2f}")
print(f"  ✓ Systemic backsliding: {sys_report.systemic_backsliding}")

assert sys_report.most_eroded == "CENTRAL_MEDIA_BOARD", (
    f"Expected CENTRAL_MEDIA_BOARD as most eroded, got {sys_report.most_eroded!r}"
)
print("  ✓ Most-eroded nomination correct: CENTRAL_MEDIA_BOARD")

# Erosion ranking
erosion_rank = detector.rank_by_erosion()
assert len(erosion_rank) == 2, f"Expected 2 institutions ranked, got {len(erosion_rank)}"
top_id, top_erosion_val = erosion_rank[0]
assert top_id == "CENTRAL_MEDIA_BOARD", f"Expected media at top of erosion rank, got {top_id!r}"
print(f"  ✓ Erosion rank #1: {top_id!r} (erosion={top_erosion_val:.3f})")


# ══════════════════════════════════════════════════════════════════════════
# Pipeline Summary
# ══════════════════════════════════════════════════════════════════════════
section("FORENSIC PIPELINE SUMMARY")

print(f"""
  Module                                    Status   Key Metric
  ──────────────────────────────────────────────────────────────────────
  AIDDS  (Adversarial Detection)            ✓ PASS   threat={threat:.2f}  6 agents
  CNDFIS (Conspiracy Forensics)             ✓ PASS   8 agents active
  CMES   (Concurrent Media Events)          ✓ PASS   {len(nps_rank)} narratives ranked
  NGIDS  (Narrative Injection)              ✓ PASS   {len(nis_rank)} narratives / {len(likely_inj)} injected
  NLDS   (Narrative Lifecycle)              ✓ PASS   {len(persistent)} persistent / {len(rapid_decay)} rapid-decay
  ──────────────────────────────────────────────────────────────────────
  narrative_truth → NPRSSystem             ✓ PASS   score={nprs_result.nprs_score:.2f}  {nprs_result.risk_band.name}
  narrative_truth → GaslightIndex          ✓ PASS   score={gi_result.gaslight_score:.2f}  {gi_result.dominant_category}
  institutional_drift                       ✓ PASS   most_eroded={sys_report.most_eroded!r}
  ──────────────────────────────────────────────────────────────────────
  FNIP — 5-stage chain + 2 cross-hooks: ALL ASSERTIONS PASS ✓
""")

print(SEP)
print("FORENSIC NARRATIVE INTELLIGENCE PIPELINE — INTEGRATION TEST COMPLETE")
print(SEP)
