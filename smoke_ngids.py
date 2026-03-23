"""
smoke_ngids.py — NGIDS Smoke Test (16-point validation)
Run from: s:\Stack Template\module_bench\thinking_module\thinking_types
  python smoke_ngids.py
"""
import sys
sys.path.insert(0, ".")

from layer_2_intelligence.ngids import NGIDSSystem
from layer_2_intelligence.ngids.models import NACClass, InjectionArchetype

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

# ────────────────────────────────────────────────────────────────────────────
m = NGIDSSystem()
m.load(verbose=False)
reg = m.registry

print("\n── 1. Registry Sizes ──────────────────────────────────────────────────")
check("narratives == 5",       len(reg.narratives)        == 5)
check("first_signals == 5",    len(reg.first_signals)     == 5)
check("nis_scores == 5",       len(reg.nis_scores)        == 5)
check("apm_graphs == 5",       len(reg.apm_graphs)        == 5)
check("nac_curves == 5",       len(reg.nac_curves)        == 5)
check("nocr_scores == 5",      len(reg.nocr_scores)       == 5)
check("archetype_records == 5",len(reg.archetype_records) == 5)

print("\n── 2. Agent Swarm ──────────────────────────────────────────────────────")
EXPECTED_KEYS = [
    "first_signal", "injection_analysis", "pathway",
    "adoption", "origin_credibility", "archetype_classifier",
]
check("6 agents present", len(m.agents) == 6)
for key in EXPECTED_KEYS:
    present = key in m.agents
    check(f"agent '{key}' present", present)
    if present:
        desc = m.agents[key].describe()
        check(f"agent '{key}' describe() has 'agent' key", "agent" in desc)

print("\n── 3. NIS Scoring ──────────────────────────────────────────────────────")
vd_nis = m.nis("vaccine_doubt").nis
tw_nis = m.nis("trade_war_narrative").nis
iw_nis = m.nis("immigration_wave").nis
check("vaccine_doubt NIS > 80",        vd_nis > 80,  f"got {vd_nis}")
check("trade_war NIS < 20",            tw_nis < 20,  f"got {tw_nis}")
check("immigration_wave NIS > 50",     iw_nis > 50,  f"got {iw_nis}")

ranked = m.rank_by_nis()
check("rank_by_nis()[0] == vaccine_doubt", ranked[0][0] == "vaccine_doubt",
      f"got {ranked[0][0]}")

print("\n── 4. Likely Injected / Organic ────────────────────────────────────────")
injected = m.likely_injected(50.0)
check("vaccine_doubt in likely_injected",     "vaccine_doubt"      in injected)
check("immigration_wave in likely_injected",  "immigration_wave"   in injected)
check("climate_denial in likely_injected",    "climate_denial"     in injected)
check("trade_war NOT in likely_injected",     "trade_war_narrative" not in injected)

print("\n── 5. APM Graph Directions ─────────────────────────────────────────────")
check("immigration_wave direction == top_down",
      m.apm("immigration_wave").direction == "top_down")
check("climate_denial direction == top_down",
      m.apm("climate_denial").direction == "top_down")
check("austerity_framing direction == top_down",
      m.apm("austerity_framing").direction == "top_down")
check("vaccine_doubt direction == bottom_up",
      m.apm("vaccine_doubt").direction == "bottom_up")
check("trade_war direction == bottom_up",
      m.apm("trade_war_narrative").direction == "bottom_up")

print("\n── 6. APM Edges & Speed ────────────────────────────────────────────────")
check("immigration_wave has ≥4 edges",
      len(m.apm("immigration_wave").edges) >= 4)
check("vaccine_doubt time_to_mainstream > 0",
      m.apm("vaccine_doubt").time_to_mainstream_hours > 0)

print("\n── 7. NAC Velocity Classification ─────────────────────────────────────")
check("vaccine_doubt velocity == VIRAL_SPIKE",
      m.nac("vaccine_doubt").velocity_class == NACClass.VIRAL_SPIKE,
      f"got {m.nac('vaccine_doubt').velocity_class}")
check("austerity_framing velocity == SLOW_BURN",
      m.nac("austerity_framing").velocity_class == NACClass.SLOW_BURN,
      f"got {m.nac('austerity_framing').velocity_class}")
check("climate_denial velocity == SUSTAINED_CAMPAIGN",
      m.nac("climate_denial").velocity_class == NACClass.SUSTAINED_CAMPAIGN,
      f"got {m.nac('climate_denial').velocity_class}")

print("\n── 8. NAC Reach Ranking ────────────────────────────────────────────────")
reach = m.rank_by_reach()
check("rank_by_reach()[0] == vaccine_doubt", reach[0][0] == "vaccine_doubt",
      f"got {reach[0][0]}")
viral = m.viral_narratives()
check("viral_narratives includes vaccine_doubt",   "vaccine_doubt"    in viral)
check("viral_narratives includes immigration_wave","immigration_wave" in viral)

print("\n── 9. NOCr Credibility ─────────────────────────────────────────────────")
reuters_score = m.nocr("trade_war_narrative").credibility_score
anon_score    = m.nocr("vaccine_doubt").credibility_score
check("trade_war (reuters) NOCr > 80",   reuters_score > 80,  f"got {reuters_score}")
check("vaccine_doubt (anon) NOCr < 20",  anon_score    < 20,  f"got {anon_score}")

low_cred = m.low_credibility_origins(40.0)
check("vaccine_doubt in low_credibility",         "vaccine_doubt"    in low_cred)
check("immigration_wave in low_credibility",      "immigration_wave" in low_cred)
check("trade_war NOT in low_credibility",         "trade_war_narrative" not in low_cred)

print("\n── 10. Archetype Classification ────────────────────────────────────────")
check("vaccine_doubt archetype == STEALTH_SEEDING",
      m.archetype("vaccine_doubt").archetype    == InjectionArchetype.STEALTH_SEEDING,
      f"got {m.archetype('vaccine_doubt').archetype}")
check("trade_war archetype == BOTTOM_UP",
      m.archetype("trade_war_narrative").archetype == InjectionArchetype.BOTTOM_UP,
      f"got {m.archetype('trade_war_narrative').archetype}")
check("immigration_wave archetype == SHOCK_DROP",
      m.archetype("immigration_wave").archetype == InjectionArchetype.SHOCK_DROP,
      f"got {m.archetype('immigration_wave').archetype}")
check("climate_denial archetype == TOP_DOWN",
      m.archetype("climate_denial").archetype   == InjectionArchetype.TOP_DOWN,
      f"got {m.archetype('climate_denial').archetype}")

print("\n── 11. Veritaxis Registry Entry ─────────────────────────────────────────")
meta = m.to_veritaxis_registry_entry()
check("module_id == 'ngids'",               meta["module_id"]  == "ngids")
check("6 agents in entry",                  len(meta["agents"]) == 6)
check("'msis' in integration_targets",      "msis"  in meta["integration_targets"])
check("'mpss' in integration_targets",      "mpss"  in meta["integration_targets"])
check("'ceks' in integration_targets",      "ceks"  in meta["integration_targets"])
check("status == 'production'",             meta["status"] == "production")

# ── Summary ──────────────────────────────────────────────────────────────────
print(f"\n{'='*60}")
print(f"  NGIDS Smoke Test — PASS: {PASS}  FAIL: {FAIL}")
print(f"{'='*60}")


def test_no_failures():
    assert FAIL == 0, f"{FAIL} smoke check(s) failed"
