"""GEOFIN smoke test. Run from thinking_types/ root."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))

from layer_2_intelligence.geofin import GEOFINSystem, ImperialEra

geofin = GEOFINSystem()
geofin.load()
print()

# ── HEI ranking
ranking = geofin.rank_nations_by_hei()
print(f"HEI ranking: {ranking}")

# ── Full analysis: India
report = geofin.full_analysis("india")
s = report.summary()
print(f"\nIndia full_analysis: {s}")
print(f"  HEI: {s['hei']:.1f} [{s['hei_severity']}]")

# ── Full analysis: China
report_cn = geofin.full_analysis("china_qing")
s_cn = report_cn.summary()
print(f"\nChina full_analysis: {s_cn}")
print(f"  HEI: {s_cn['hei']:.1f} [{s_cn['hei_severity']}]")

# ── Outcome comparison
cmp = geofin.compare_outcomes("india_china_divergence")
print(f"\nOutcome comparison: {cmp.outcome_verdict[:100]}")
print(f"  Recovery India: {cmp.recovery_index_a:.1f} | China: {cmp.recovery_index_b:.1f}")

# ── Response model effectiveness
eff = geofin.response_model_effectiveness()
print(f"\nResponse models: {eff}")

# ── Narrative bias
bias = geofin.analyze_narrative_bias("first_opium_war_1842")
print(f"\nOpium War narrative bias: {bias.mean_bias_score:.1f} [{bias.dominant_frame}]")
print(f"  Flags: {bias.flags}")

# ── Obfuscation index
oi = geofin.obfuscation_index()
print(f"\nSystem obfuscation index: {oi:.1f}/100")

# ── Most suppressed terms
terms = geofin.most_suppressed_terms(5)
print(f"Most suppressed terms: {terms}")

# ── Influence map
imap = geofin.influence_map()
print(f"\nInfluence map top 3:")
for e in imap[:3]:
    print(f"  {e.source_id} → {e.target_id} | ${e.total_magnitude_usd_b:,.0f}B | score={e.influence_score}")

# ── Capital flow graph: top extractors
top_ex = geofin.top_extractors(3)
print(f"\nTop extractors: {top_ex}")

# ── Graph path
path = geofin.trace_capital_path("india", "british_crown")
if path:
    print(f"\nCapital path india→british_crown: {' → '.join(path.path)} (${path.total_flow:,.0f}B)")

# ── Playbook completion
pb = geofin.playbook_completion()
print(f"\nPlaybook completion: {pb}")

# ── Era summary
era_s = geofin.era_summary(ImperialEra.INDUSTRIAL_COLONIALISM)
print(f"\nIndustrial colonialism era: {era_s}")

# ── Veritaxis
meta = geofin.to_veritaxis_registry_entry()
print(f"\nVeritaxis: module_id={meta['module_id']}, agents={len(meta['agents'])}")
print(f"Integration targets: {meta['integration_targets']}")

print("\n=== ALL GEOFIN SMOKE TESTS PASSED ===")
