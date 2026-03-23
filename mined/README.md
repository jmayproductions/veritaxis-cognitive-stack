# Phase 22 Mining Scripts Archive

Generated: 2026-03-20 | Veritaxis Cognitive Stack v3.23.0

## Contents

### Phase 22 Survey & Analysis
- **p22_survey.py** — Initial workspace exploration, identified 7 groups

### Phase 22 Group A — GameDev Engines
- **p22a_scan.py** — Identified: blender_agent_suite, unity_agent_suite, unreal_godot_agent_suite, gamedev_system_core
- **p22a_register.py** — Registered M-281..M-284, stacks BJ+BK (v3.20.0)

### Phase 22 Group B — Old Frameworks New-Only
- **p22b_scan.py** — Identified 4 new modules + 13 already registered
- **p22b_classes.py** — Extracted classes for scaffold, llm_logic, agent_extras, toolchain
- **p22b_register.py** — Registered M-289..M-292, stacks BN+BO (v3.22.0)

### Phase 22 Group C — MaySkull Workspace
- **p22c_scan.py** — Identified 4-5 modules from coding_agents, core_system, services, pixel_synth
- **p22c_classes.py** — Extracted classes for each module
- **p22c_register.py** — Registered M-285..M-288, stacks BL+BM (v3.21.0)

### Phase 22 Group D — Parmenion
- **p22d_scan.py** — All 8 subdirectories already registered (no new additions)

### Phase 22 Group E — Extracted Reference Libraries
- **p22e_scan.py** — Identified: LLaVA, n8n, continue, claude-code (+ deferred large tier)
- **p22e_classes.py** — Extracted entry classes for each reference library
- **p22e_register.py** — Registered M-293..M-296, stacks BP+BQ (v3.23.0)

### Phase 22 Group F — S-Tier Extensions
- **p22f_scan.py** — All S_TIER_* directories already registered (no new additions)

### Phase 22 Group G — Omni-Builder
- **p22g_scan.py** — All omnicopilot subdirectories already registered (no new additions)

## Usage Reference

### Re-running a scan
```bash
cd S:\Stack Template\module_bench\thinking_module\thinking_types\mined
py -3.11 p22b_scan.py
```

### Adapting for future phases
Copy `MINING_TEMPLATE.py` to `p23x_scan.py` and customize:
```bash
# For Phase 23 Group A
py -3.11 ..\MINING_TEMPLATE.py "S:\MaySkull\codebase" --group-name "MaySkull Codebase"
```

## Summary Statistics

| Phase | Group | Status | Modules | Stacks | Version |
|-------|-------|--------|---------|--------|---------|
| 22 | A | ✅ | M-281..284 (4) | BJ, BK | v3.20.0 |
| 22 | B | ✅ | M-289..292 (4) | BN, BO | v3.22.0 |
| 22 | C | ✅ | M-285..288 (4) | BL, BM | v3.21.0 |
| 22 | D | ✅ | (0 new) | — | — |
| 22 | E | ✅ | M-293..296 (4) | BP, BQ | v3.23.0 |
| 22 | F | ✅ | (0 new) | — | — |
| 22 | G | ✅ | (0 new) | — | — |
| **22 Total** | — | **7/7 ✅** | **16 modules** | **12 stacks** | **v3.23.0** |

## Next Mining Opportunities (Phase 23+)

See `../NEXT_STEPS.md` for complete planning.

**Immediate targets:**
- Phase 23-A: `S:\MaySkull\codebase/` (cherry-pick modules)
- Phase 23-B: `S:\MaySkull\mayskull/` (cherry-pick core + agents)
- Phase 23-C: Extracted libs MEDIUM tier (sentence-transformers, llm-reasoners, etc.)

