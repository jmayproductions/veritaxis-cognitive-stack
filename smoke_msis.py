"""MSIS Smoke Test — CHUNK 06"""
import sys
sys.path.insert(0, ".")
from layer_2_intelligence.msis import MSISSystem

m = MSISSystem()
m.load(verbose=True)

# ── 1. Registry sizes ──────────────────────────────────────────────────────────
reg = m.registry
assert len(reg.outlets)      == 6, f"outlets: {len(reg.outlets)}"
assert len(reg.signals)      == 6, f"signals: {len(reg.signals)}"
assert len(reg.clusters)     == 3, f"clusters: {len(reg.clusters)}"
assert len(reg.nci_scores)   == 3, f"nci_scores: {len(reg.nci_scores)}"
assert len(reg.nas_scores)   == 5, f"nas_scores: {len(reg.nas_scores)}"
assert len(reg.cew_scores)   == 6, f"cew_scores: {len(reg.cew_scores)}"
assert len(reg.mic_scores)   == 3, f"mic_scores: {len(reg.mic_scores)}"
assert len(reg.anfe_metrics) == 3, f"anfe_metrics: {len(reg.anfe_metrics)}"
assert len(reg.affiliations) == 6, f"affiliations: {len(reg.affiliations)}"
assert len(reg.spav_vectors) == 6, f"spav_vectors: {len(reg.spav_vectors)}"
print("PASS: registry sizes")

# ── 2. All 9 agents present ────────────────────────────────────────────────────
expected = [
    "ingest", "claim_extraction", "source_profiler", "narrative_cluster",
    "intent_model", "network_flow", "affiliation", "scoring", "audit",
]
for name in expected:
    assert name in m.agents, f"missing agent: {name}"
    desc = m.agents[name].describe()
    assert "agent" in desc, f"no agent key in describe() for {name}"
print("PASS: all 9 agents present and describe()")

# ── 3. NCI scores ──────────────────────────────────────────────────────────────
nci_imm = m.nci("cluster_immigration")
nci_cli = m.nci("cluster_climate")
nci_aus = m.nci("cluster_austerity")
assert nci_imm.raw_nci > 0
assert nci_cli.raw_nci > 0
assert nci_aus.raw_nci > 0
print(f"NCI immigration={nci_imm.raw_nci} {nci_imm.severity.value}")
print(f"NCI climate={nci_cli.raw_nci} {nci_cli.severity.value}")
print(f"NCI austerity={nci_aus.raw_nci} {nci_aus.severity.value}")
print("PASS: NCI scores valid")

# ── 4. NAS scores ──────────────────────────────────────────────────────────────
nas_fox = m.nas("fox_immigration")
nas_bre = m.nas("breitbart_immigration")
assert nas_fox.nas > 80, f"Fox NAS expected >80, got {nas_fox.nas}"
assert nas_bre.nas > 80, f"Breitbart NAS expected >80, got {nas_bre.nas}"
print(f"NAS fox_immigration={nas_fox.nas} {nas_fox.severity.value}")
print(f"NAS breitbart_immigration={nas_bre.nas} {nas_bre.severity.value}")
print("PASS: NAS scores valid")

# ── 5. CEW scores ──────────────────────────────────────────────────────────────
cew_reuters = m.cew("clm_003")
cew_breit   = m.cew("clm_002")
assert cew_reuters.credibility_score > 70, f"Reuters CEW expected >70, got {cew_reuters.credibility_score}"
assert cew_breit.credibility_score   < 40, f"Breitbart CEW expected <40, got {cew_breit.credibility_score}"
print(f"CEW clm_003 (reuters)={cew_reuters.credibility_score} {cew_reuters.band.value}")
print(f"CEW clm_002 (breitbart)={cew_breit.credibility_score} {cew_breit.band.value}")
print("PASS: CEW scores valid")

# ── 6. MIC scores ──────────────────────────────────────────────────────────────
mic_imm = m.mic("immigration_enforcement")
mic_cli = m.mic("climate_science")
mic_aus = m.mic("imf_austerity")
assert mic_imm.mic > 0
assert mic_cli.mic > 0
assert mic_aus.mic > 0
ranked = m.rank_by_mic()
print(f"MIC ranked: {ranked}")
assert ranked[0][1] >= ranked[-1][1], "ranking not descending"
print("PASS: MIC scores valid")

# ── 7. Influence map ───────────────────────────────────────────────────────────
imap = m.influence_map()
assert len(imap) > 0
top = imap[0]
assert top.influence_score > 0
print(f"Influence map: {len(imap)} edges | top: {top.source_id} -> {top.target_id} score={top.influence_score}")
print("PASS: influence map valid")

# ── 8. mean_mic / highest_mic ──────────────────────────────────────────────────
mean = m.mean_mic()
assert 0 < mean < 100, f"mean_mic out of range: {mean}"
high = m.highest_mic()
assert high is not None
print(f"Mean MIC={mean} | Highest={high}")
print("PASS: mean/highest MIC valid")

# ── 9. Coherent / synchronized clusters ───────────────────────────────────────
coherent = m.coherent_clusters()
assert len(coherent) > 0
print(f"Coherent clusters: {coherent}")
synced = m.synchronized_clusters()
print(f"Synchronized clusters: {synced}")
print("PASS: cluster severity filters valid")

# ── 10. Strongly aligned outlets ──────────────────────────────────────────────
aligned = m.strongly_aligned_outlets()
assert len(aligned) > 0
print(f"Strongly aligned outlets: {aligned}")
print("PASS: strongly aligned outlets valid")

# ── 11. Low credibility claims ─────────────────────────────────────────────────
low_cred = m.low_credibility_claims()
assert len(low_cred) > 0
print(f"Low credibility claims: {low_cred}")
print("PASS: low credibility claims valid")

# ── 12. Audit report ──────────────────────────────────────────────────────────
audit = m.audit()
asumm = audit.summary()
print(f"Audit: findings={asumm['total_findings']} gaps={asumm['data_gaps']} confidence={asumm['overall_confidence']}")
assert asumm["total_findings"] > 0, "audit found zero findings"
assert len(audit.provenance_log) > 0, "provenance log empty"
print("PASS: audit report valid")

# ── 13. SPAV vectors / source profiler ────────────────────────────────────────
profiler = m.agents["source_profiler"]
mags = profiler.most_extreme(top_n=3)
assert len(mags) == 3
print(f"Most extreme SPAV: {mags}")
print("PASS: SPAV vectors valid")

# ── 14. Affiliation / flow agents ─────────────────────────────────────────────
affil_reports = m.affiliation_report()
assert len(affil_reports) == 6
risk_ranked = m.agents["affiliation"].rank_by_composite_risk()
print(f"Affiliation risk top-3: {[(r[0], r[1]) for r in risk_ranked[:3]]}")
flow_reports = m.flow_report()
assert len(flow_reports) == 3
vel_ranked = m.agents["network_flow"].rank_by_velocity()
print(f"Velocity ranked: {vel_ranked}")
print("PASS: affiliation and network flow valid")

# ── 15. Veritaxis registry entry ──────────────────────────────────────────────
meta = m.to_veritaxis_registry_entry()
assert meta["module_id"]  == "msis"
assert len(meta["agents"]) == 9
assert "ceks"        in meta["integration_targets"]
assert "msc"         in meta["integration_targets"]
assert "fallax_core" in meta["integration_targets"]
assert len(meta["algorithms"]) == 8
print(f"Module ID: {meta['module_id']}")
print(f"Agents: {list(meta['agents'].keys())}")
print(f"Integration targets: {meta['integration_targets']}")
print(f"Stats: {meta['stats']}")
print("PASS: Veritaxis registry entry valid")

_PASS = 15  # total assertions above
print()
print(f"MSIS Smoke Test: {_PASS}/{_PASS} PASS | 0 FAIL")
print("ALL MSIS SMOKE TESTS PASSED")
