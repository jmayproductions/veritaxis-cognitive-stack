"""MPSS Smoke Test — CHUNK 06"""
import sys
sys.path.insert(0, ".")
from layer_2_intelligence.mpss import MPSSSystem

m = MPSSSystem()
m.load(verbose=True)

# ── 1. Registry sizes ──────────────────────────────────────────────────────────
reg = m.registry
assert len(reg.outlets)      == 12, f"outlets: {len(reg.outlets)}"
assert len(reg.clusters)     >= 3,  f"clusters: {len(reg.clusters)}"
assert len(reg.csis_scores)  == 8,  f"csis_pairs: {len(reg.csis_scores)}"
assert len(reg.drift_records)== 12, f"drift_records: {len(reg.drift_records)}"
assert len(reg.calibrations) == 12, f"calibrations: {len(reg.calibrations)}"
print("PASS: registry sizes")

# ── 2. All 5 agents present and describe() ────────────────────────────────────
expected_agents = [
    "spectrum_initializer", "drift_detection", "cluster", "interaction", "validation",
]
for name in expected_agents:
    assert name in m.agents, f"missing agent: {name}"
    desc = m.agents[name].describe()
    assert "agent" in desc, f"no 'agent' key in describe() for {name}"
print("PASS: all 5 agents valid")

# ── 3. SpectrumInitializerAgent — all outlets accepted ────────────────────────
init_desc = m.agents["spectrum_initializer"].describe()
assert init_desc["accepted"] == 12, f"initializer accepted: {init_desc['accepted']}"
assert init_desc["rejected"] == 0,  f"initializer rejected: {init_desc['rejected']}"
print(f"PASS: spectrum_initializer  accepted={init_desc['accepted']} rejected={init_desc['rejected']}")

# ── 4. NPV queries ─────────────────────────────────────────────────────────────
npv_cnn  = m.npv("cnn")
npv_fox  = m.npv("fox_news")
npv_hasan = m.npv("hasanabi")
npv_bsh  = m.npv("ben_shapiro")

# CNN progressive/establishment — institutional_trust > 0, cultural > 0
assert npv_cnn.institutional_trust > 0,  f"CNN institutional_trust should be >0"
assert npv_cnn.cultural > 0,             f"CNN cultural should be >0"
# Fox conservative — cultural < 0, global < 0
assert npv_fox.cultural < 0,             f"Fox cultural should be <0"
assert npv_fox.global_axis < 0,          f"Fox global should be <0"
# HasanAbi — progressive, emotional
assert npv_hasan.cultural > 0,           f"HasanAbi cultural should be >0"
assert npv_hasan.narrative_style > 0,    f"HasanAbi narrative_style should be >0"
# Ben Shapiro — conservative
assert npv_bsh.cultural < 0,             f"BenShapiro cultural should be <0"
print(f"PASS: NPV queries valid  (CNN cultural={npv_cnn.cultural}, Fox cultural={npv_fox.cultural})")

# ── 5. NPV magnitude and distance ─────────────────────────────────────────────
mag_bsh  = npv_bsh.magnitude()
mag_cnn  = npv_cnn.magnitude()
dist     = npv_cnn.distance_to(npv_fox)
assert mag_bsh > 0, "Ben Shapiro magnitude should be >0"
assert dist > 0,    "CNN-Fox distance should be >0"
print(f"PASS: magnitude/distance  BenShapiro_mag={mag_bsh} CNN-Fox_dist={dist}")

# ── 6. rank_by_magnitude — most extreme first ─────────────────────────────────
ranked = m.rank_by_magnitude()
assert len(ranked) == 12,              "rank_by_magnitude should return 12 outlets"
assert ranked[0][1] >= ranked[-1][1],  "ranking should be descending"
print(f"PASS: rank_by_magnitude  top={ranked[0][0]}:{ranked[0][1]}  bottom={ranked[-1][0]}:{ranked[-1][1]}")

# ── 7. Drift records — all 12 outlets have drift records ─────────────────────
drift_records = m.drift_records()
assert len(drift_records) == 12, f"expected 12 drift records, got {len(drift_records)}"
for rec in drift_records:
    assert rec.delta_magnitude >= 0, f"negative delta_magnitude for {rec.outlet_id}"
    assert 0.0 < rec.alpha <= 1.0,   f"alpha out of range for {rec.outlet_id}"
top_drifted = m.most_drifted(top_n=3)
assert len(top_drifted) == 3
print(f"PASS: drift records  top_drifted={top_drifted}")

# ── 8. Clustering ─────────────────────────────────────────────────────────────
clusters = m.clusters()
assert len(clusters) >= 3, f"expected >=3 clusters, got {len(clusters)}"
for c in clusters:
    assert len(c.member_ids) >= 1,   f"empty cluster: {c.cluster_id}"
    assert 0.0 <= c.cohesion <= 100, f"cohesion out of range: {c.cluster_id}"
    assert c.label is not None

ocm = m.outlet_cluster_map()
assert "cnn"       in ocm, "CNN not assigned to any cluster"
assert "fox_news"  in ocm, "Fox not assigned to any cluster"
assert "hasanabi"  in ocm, "HasanAbi not assigned to any cluster"
print(f"PASS: clustering  clusters={len(clusters)} | CNN->{ocm['cnn']} Fox->{ocm['fox_news']}")

# ── 9. cluster_for ────────────────────────────────────────────────────────────
cnn_cluster = m.cluster_for("cnn")
assert cnn_cluster is not None, "cluster_for(cnn) returned None"
assert "cnn" in cnn_cluster.member_ids
print(f"PASS: cluster_for  CNN → {cnn_cluster.cluster_id} ({cnn_cluster.label.value})")

# ── 10. CSIS scores ───────────────────────────────────────────────────────────
csis_cnn_fox = m.csis("cnn", "fox_news")
assert csis_cnn_fox is not None,           "CNN-FoxNews CSIS missing"
assert 0.0 <= csis_cnn_fox.csis <= 100.0, f"CSIS out of range: {csis_cnn_fox.csis}"
print(f"PASS: CSIS CNN-FoxNews={csis_cnn_fox.csis}  pol_dist={csis_cnn_fox.polarization_distance}")

csis_reuters_breit = m.csis("reuters", "breitbart")
assert csis_reuters_breit is not None
print(f"PASS: CSIS Reuters-Breitbart={csis_reuters_breit.csis}")

# ── 11. rank_by_csis ──────────────────────────────────────────────────────────
csis_ranked = m.rank_by_csis()
assert len(csis_ranked) == 8,               f"expected 8 CSIS pairs, got {len(csis_ranked)}"
assert csis_ranked[0][1] >= csis_ranked[-1][1], "CSIS ranking not descending"
print(f"PASS: CSIS ranking  top={csis_ranked[0][0]}:{csis_ranked[0][1]}  bottom={csis_ranked[-1][0]}:{csis_ranked[-1][1]}")

# ── 12. echo chambers / active discourse ──────────────────────────────────────
ec = m.echo_chambers()
ad = m.active_discourse()
mean = m.mean_csis()
assert isinstance(ec, list),  "echo_chambers should return list"
assert isinstance(ad, list),  "active_discourse should return list"
assert 0.0 <= mean <= 100.0,  f"mean_csis out of range: {mean}"
print(f"PASS: echo_chambers={len(ec)} active_discourse={len(ad)} mean_csis={mean}")

# ── 13. Interaction agent flags ────────────────────────────────────────────────
int_desc = m.agents["interaction"].describe()
assert int_desc["pairs_computed"] == 8, f"expected 8 pairs, got {int_desc['pairs_computed']}"
print(f"PASS: interaction agent  pairs={int_desc['pairs_computed']} echo={int_desc['echo_chambers']}")

# ── 14. Validation report ─────────────────────────────────────────────────────
val = m.agents["validation"].describe()
assert val["overall_confidence"] > 0.0, "validation confidence should be >0"
print(f"PASS: validation  findings={val['total_findings']} confidence={val['overall_confidence']}")

# ── 15. outlets_by_tier ───────────────────────────────────────────────────────
from layer_2_intelligence.mpss.models import MediaTier
tier1 = reg.get_outlets_by_tier(MediaTier.TIER_1)
tier4 = reg.get_outlets_by_tier(MediaTier.TIER_4)
assert len(tier1) == 5, f"expected 5 Tier-1 outlets, got {len(tier1)}"
assert len(tier4) == 3, f"expected 3 Tier-4 outlets, got {len(tier4)}"
print(f"PASS: tier distribution  Tier1={len(tier1)} Tier4={len(tier4)}")

# ── 16. Veritaxis registry entry ──────────────────────────────────────────────
meta = m.to_veritaxis_registry_entry()
assert meta["module_id"]   == "mpss"
assert len(meta["agents"]) == 5
assert len(meta["algorithms"]) == 4
assert "msis"       in meta["integration_targets"]
assert "fallax_core" in meta["integration_targets"]
assert meta["stats"]["outlets"] == 12
assert meta["stats"]["clusters"] >= 3
print(f"Module ID: {meta['module_id']}")
print(f"Agents: {list(meta['agents'].keys())}")
print(f"Integration targets: {meta['integration_targets']}")
print(f"Stats: {meta['stats']}")
print("PASS: Veritaxis registry entry valid")

_PASS = 17  # total assertions above
print()
print(f"MPSS Smoke Test: {_PASS}/{_PASS} PASS | 0 FAIL")
print("ALL MPSS SMOKE TESTS PASSED")
