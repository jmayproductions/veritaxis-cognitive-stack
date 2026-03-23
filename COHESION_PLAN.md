# Veritaxis Stack Cohesion Plan

**Created**: 2026-03-22
**Status**: EXECUTING
**Goal**: Transform 64-module collection into a unified, testable, CI-ready intelligence system.

---

## Current State (Audit Findings)

| Metric | Value |
|--------|-------|
| Total module dirs | 64 |
| Smoke-tested modules | 27 (all passing) |
| Total confirmed assertions | 3,740+ |
| Untested modules | 37 |
| Test runners | 2 incompatible (pytest vs custom) |
| Integration tests | 0 |
| Dev artifact scripts at root | 38 `p*_*.py` files |
| Orphan root scripts | 6 (goal_manager, state_manager, self_reflection, etc.) |

---

## Execution Plan (Priority Order)

### Phase 1 — Unified Test Surface (THIS SESSION)

**1.1** Create `run_all_smoke.py` — single entrypoint that discovers and runs all `smoke_*.py`, aggregates results, returns exit code 0/1.

**1.2** Fix `smoke_mpss.py` and `smoke_msis.py` — add explicit `N/N PASS | 0 FAIL` summary line so counts are machine-parseable.

**1.3** Convert all 19 custom smoke scripts to pytest-compatible format. Keep existing assertions but wrap them in `def test_*()` functions so `pytest .` works.

### Phase 2 — Namespace Cleanup (THIS SESSION)

**2.1** Archive all 38 `p*_*.py` dev artifact scripts to `_archived_dev_scripts/`.

**2.2** Classify orphan root scripts:
- `goal_manager.py` → archive (not wired)
- `state_manager.py` → archive (not wired)
- `self_reflection.py` → archive (not wired)
- `epstein_ast_scan.py` → archive (domain-specific scan)
- `extract_nations.py` → keep (data extraction util)
- `geo_pol_batch_miner.py` → keep (data mining util)
- `geo_pol_intel_mine.py` → keep (data mining util)
- `verify_final_7.py` → archive
- `test_coding_fusion.py` → archive (test for coding_fusion)

**2.3** Keep and verify production root scripts:
- `pipeline.py` — 20-stage pipeline orchestrator
- `poc_pipeline.py` — proof of concept demo
- `integration_bridge.py` — 28 integration stacks
- `capability_router.py` — module routing
- `agent_runner.py` — agent execution
- `bootstrap.py` — system bootstrap
- `mcp_server.py` — MCP integration
- `coding_fusion.py` — code analysis

### Phase 3 — Module Status Registry (THIS SESSION)

**3.1** Classify all 37 untested modules:

**PRODUCTION-READY** (have models.py + scoring/extraction + agents):
- `msc` (12 files, models+scoring+agents) → needs smoke test
- `ceks` (14 files, models+extraction+agents) → needs smoke test
- `geofin` (13 files, models+extraction+agents, has internal _smoke_test) → needs pytest smoke
- `western_finance_lineage` (14 files, models+agents, has internal _smoke_test) → needs pytest smoke

**SUBSTANTIAL** (9+ files, full structure, no smoke test):
- `actor_cognition` (9 files)
- `narrative_intelligence` (11 files)
- `physics_math_intelligence` (10 files)
- `visual_design_intelligence` (20 files)
- `comparative_religious_political_intelligence` (20 files)
- `politigon` (21 files)

**LARGE DOMAIN MODULES** (specialized subsystems):
- `psych_module` (75 files) — psychology intelligence
- `geo_pol` (56 files) — geopolitical analysis
- `znie` (38 files) — specialized intelligence

**INFRASTRUCTURE**:
- `shared` (2 files) — shared utilities
- `financial_systems` (5 files, has models.py)
- `cyber_domain` (5 files)
- `culturaxis` (4 files)
- `mindforge_osint` (7 files)

**STUBS** (2 files = `__init__.py` + 1 other, no models/scoring):
- blockchain_narrative, content_authenticity, corporate_power
- drone_warfare, election_simulation, elite_oversight
- ethical_scoring, false_flag_detection, geopolitical_prediction
- historical_myth_database, institutional_drift, intelligence_agencies
- narrative_truth, nation_fingerprint, smim, social_network
- soft_authoritarianism, structured_analytic_techniques, web_recon

**3.2** Update `MODULE_REGISTRY.md` with status tiers.

### Phase 4 — Integration Tests (NEXT SESSION)

**4.1** Write 3 pipeline integration tests:
1. Media bias pipeline: CIBFS → CNDS → GTRVS
2. Crowd intelligence: CSIADS → AIDDS
3. Counter-disinfo: ANOCS → CNDFIS → UPACCS

### Phase 5 — Doc Consolidation (NEXT SESSION)

**5.1** Archive `PHASE_*_COMPLETE.md` and `SESSION_COMPLETE.md` → `_archived_sessions/`
**5.2** Merge redundant registry docs into single source of truth.

---

## Success Criteria

- [ ] `pytest smoke_*.py -q` runs ALL tests from one command
- [ ] All 27 modules report `N/N PASS | 0 FAIL` consistently
- [ ] Zero `p*.py` dev scripts in root
- [ ] Every module has a status tier in MODULE_REGISTRY.md
- [ ] 3+ integration tests validate cross-module pipelines
