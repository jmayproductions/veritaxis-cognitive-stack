"""Smoke test for the WFLS module.

Run from s:/Stack Template/module_bench/thinking_module/thinking_types/:
    python layer_2_intelligence/western_finance_lineage/_smoke_test.py
"""
import sys, os
# Add thinking_types root to path
_here = os.path.dirname(os.path.abspath(__file__))
_root = os.path.normpath(os.path.join(_here, '..', '..'))
sys.path.insert(0, _root)

from layer_2_intelligence.western_finance_lineage import WFLSSystem

wfls = WFLSSystem()
wfls.load(verbose=True)
print("\nLOAD OK")

# Big Three BCI
big3 = wfls.score_big_three()
print(f"\nBig Three mean BCI: {big3.mean_bci:.1f}")
print(f"Regulatory flags: {big3.regulatory_flags}")

# Lineage trace
lt = wfls.trace_lineage('catholic_church_medieval', direction='forward')
print(f"\nLineage trace: {len(lt.chain)} hops, span={lt.span_years} yrs")

# Lineage summary
chain_txt = wfls.lineage_summary('western_banking_mainline')
print(f"Lineage summary ({len(chain_txt)} chars):\n  {chain_txt[:120]}...")

# Full analysis of BlackRock
report = wfls.full_analysis('blackrock')
rpt_summary = report.summary()
print(f"\nfull_analysis BlackRock keys: {list(rpt_summary.keys())}")
print(f"  Flags: {rpt_summary['flags']}")

# BCI pair report
bci = wfls.bci_pair('blackrock', 'vanguard')
interp = bci.score.interpretation.value
print(f"\nBlackRock/Vanguard BCI: {bci.score.bci:.1f} [{interp}]")
print(f"BCI flags: {bci.flags}")

# Risk profile (returns summary dict)
rp = wfls.risk_profile('goldman_sachs')
print(f"\nGoldman risk profile keys: {list(rp.keys())}")

# Veritaxis registry entry
meta = wfls.to_veritaxis_registry_entry()
agent_count = len(meta["agents"])
print(f"\nVeritaxis: module_id={meta['module_id']}, registered_agents={agent_count}")
print(f"Integration targets: {meta['integration_targets']}")

print("\n=== ALL SMOKE TESTS PASSED ===")
