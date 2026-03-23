# Next Steps & Mining Opportunities — v2.0.0
<!-- Updated: 2026-03-23 | Phase 26 COMPLETE | Veritaxis Cognitive Stack v2.0.0 -->

---

## Current State (v2.0.0)

| Metric | Value |
|--------|-------|
| **Layer 2 Modules** | 114 |
| **Total files (layer_2_intelligence)** | 36,000+ |
| **Tests passing** | 315+ |
| **GitHub commit** | 5fe5b7f (pushed 2026-03-23) |
| **Phase 26 output** | 11 new modules from codebase mining round 2 |

**Phase 26 Output:**
- 11 new modules: kinematic_intelligence (6f), influence_ops (8f), rag_infrastructure (6f), social_media_intel (5f), risk_audit_engine (7f), logic_forge (4f), llm_dev_toolkit (3f), religious_media_analysis (2f), data_visualization_engine (14f), production_ops (16f), neural_puppet_system (6f)
- Cross-integration housekeeping: `.gitignore`, `__init__.py` REGISTRY, `STACK_INDEX.md`, commit + push

---

## Immediate Opportunities (Phase 27)

### 1. **Write Smoke Tests for 11 New Phase 26 Modules**
Pattern exists (`smoke_*.py`). Each module needs 3-5 assertions:
```python
# Template: 
from layer_2_intelligence.kinematic_intelligence.kinematic_analysis_core import *
# assert class exists, instantiate, call method
```

### 2. **Mine ai/generation/ and ai/integration/ from MaySkull codebase**
Still unexplored in `MaySkull/codebase/ai/`:
- `generation/` — AI content generation
- `integration/` — AI integration layer
Effort: LOW | Expected: 2 modules

### 3. **Deep Mine S:\dev\Veritaxis\core**
The Veritaxis core engine — may contain rich reasoning patterns:
- `advanced_reasoning_core.py`
- `api_enhanced_rag.py`
- `culturaxis.py`
- `data_ingest_engine.py`
Effort: MEDIUM | Risk: potential overlap with existing modules

### 4. **Phase 25-B Group 5 — Nations (173 profiles)**
173 nation profiles pending from nations integration:
- Data source: `layer_2_intelligence/gwsg/nation_adapter.py`
- Action: Expand NATION_PROFILES dict with 173 entries

### 5. **Register Extracted Libs**
Pre-scanned in `mined/p22e_classes.py`:
- `extracted_langgraph` (247py / 3.6MB)
- `extracted_chroma` (chromadb bindings)
- `extracted_sentence_transformers` (367py / 2.7MB)
- `extracted_llm_reasoners` (275py / 1.3MB)

### 6. **Mine S:\MaySkull\mayskull/ (Core OS)**
81MB / 6,946 py files — cherry-pick only top-level modules:
- `core/`, `agents/`, `memory/`, `providers/`
Effort: HIGH | Value: HIGH

---

## Immediate Opportunities (Phase 23+)

### 1. **MaySkull Main Workspace — Deferred Modules**
**Physical root:** `S:\MaySkull\`

Target: 4–5 large modules (cherry-pick top classes):

| Dir | Size | Status | Strategy |
|---|---|---|---|
| `codebase/` | 2458py / 34298KB | ⏳ deferred | Cherry-pick: top-level packages, skip vendor code |
| `mayskull/` | 6946py / 81599KB | ⏳ deferred | Cherry-pick: top-level `__init__`, `core/`, `agents/` only |
| `agents/` | 1327py / 8936KB | ⏳ deferred | Verify overlap with GameDev agents (BJ+BK) first |

**Recommendation:** Defer `codebase/` and `mayskull/` — too massive for single phase. Plan as Phase 23 Groups A–B.

**Phase 23 Group A candidate:** `S:\MaySkull\codebase/` → cherry-pick top 3–5 modules
**Phase 23 Group B candidate:** `S:\MaySkull\mayskull/` → cherry-pick 2–3 entry points

---

### 2. **Extracted Libs — Deferred LARGE Tier**
**Physical root:** `S:\Parmenion\extracted\`

3 candidates deferred from Phase 22 Group E due to size (100–500py) or cherry-pick needs:

| Lib | Size | Recommendation |
|---|---|---|
| `sentence-transformers-main` | 367py / 2729KB | Reference impl for embeddings — mine as single module |
| `llm-reasoners-main` | 275py / 1260KB | Reasoning strategies — extract reasoning patterns |
| `langgraph` | 247py / 3620KB | LangChain graph layer — cherry-pick graph patterns |
| `chroma-main` | 215py / 2186KB | Vector DB reference — extract vector interface patterns |
| `open-webui-0.6.34` | 190py / 1999KB | UI reference (low priority) |
| `lmstudio-python-main` | 79py / 1053KB | API client reference |

**Recommendation:** Phase 23 Group C — mine 3–4 MEDIUM tier (skip open-webui).

---

### 3. **Veritaxis/Omnicopilot Extended Workspace**
**Physical roots:** 
- `S:\dev\Veritaxis\core\` — core reasoning engines
- `S:\dev\Veritaxis\agents\agents\` — specialized agents
- `S:\dev\Veritaxis\omnicopilot\` — runtime orchestration

**Status:** Only `omnicopilot\` was scanned (all already registered). 
**Opportunity:** Deep scan of `Veritaxis\core\` and `\agents\` may reveal new reasoning/agent patterns.

**Recommendation:** Phase 23 Group D — investigate `core/agents/reasoning/` subdirs if not already in catalog.

---

### 4. **Knowledge Base & Reference Materials**
**Physical root:** `S:\Knowledge_base\`

**Status:** Not yet scanned. This is a documentation/reference collection, likely lower priority but may contain useful patterns.

**Candidates:**
- `01_Technology_and_Dev/`
- `AI/`, `AI_ML/`
- `Coding/`
- `Business.Finance/`, `Data Science/`

**Recommendation:** Low priority. Skip unless mining for documentation patterns.

---

### 5. **Framework Old Versions — Not Yet Scanned**
**Physical root:** `S:\Stack Template\frameworks\old_frameworks\`

**Deferred MASSIVE items from Phase 22 Group B (due to .venv or massive size):**

| Dir | Size | Reason | Strategy |
|---|---|---|---|
| `llm_framework/` | 31580py / 438278KB | Most .venv inflation — only 4–5 real files | Skip or cherry-pick specific modules |
| `conflict_resolution/` | 1281py / 14955KB | Large but real | Could be Phase 23 follow-up |
| `failure-first architecture pack/` | 1364py / 15359KB | Large, real code | Could be Phase 23 follow-up |
| `graceful_degradation_engine/` | 1988py / 23825KB | Massive, real code | DEFER — already registered as `graceful_degradation` |
| `if_this_then_that_plus_plus_engine/` | 1695py / 22232KB | Massive, real code | DEFER — already registered as `itt_engine` |
| `universal_system_scafffold/` | 1364py / 14981KB | .venv bloated (registered as M-289) | ✅ already mined |

**Recommendation:** Investigate `conflict_resolution/` and `failure-first architecture pack/` as Phase 23 Group E candidates (if truly new classes).

---

## Documentation Opportunities

### 1. **Architecture Reference Docs**
- [ ] **Integration Stacks Architecture Guide** — explain the 69 stacks, their layer composition, and cross-layer dependencies
- [ ] **Module Cross-Hook Pattern** — document how `cross_hooks` enable loosely-coupled module composition
- [ ] **Dry-Run Protocol** — explain the 100% pass guarantee mechanism

### 2. **Phase 22 Summary Report**
- [ ] **"AME Mining Pipeline: Phase 22 Complete"** — full walk-through with metrics
  - 7 groups scanned
  - 16 modules added
  - 12 stacks added
  - 0 duplicates or conflicts
  - Total time: ~2 hours

### 3. **Deferred Items Reference**
- [ ] **"Phase 22 Deferred: Cherry-Picking Strategy"** — guidelines for later phases
  - How to cherry-pick from massive codebases
  - Class extraction patterns
  - Cross-hook wiring for thin modules

### 4. **Mining Workflow Automation**
- [ ] **`p22h_batch_miner.py`** — template for batching future group scans
- [ ] **`duplicate_detector.py`** — more robust duplicate detection across all workspace roots
- [ ] **`cherry_pick_analyzer.py`** — quick scan to identify top N classes/functions from a codebase

---

## Phase 23 Proposal

### **Phase 23 Groups (Tentative)**

**Group A:** `S:\MaySkull\codebase/` cherry-picked top-level modules (50–100 classes suggested)
- Estimated modules: 2–3
- Target version: v3.24.0

**Group B:** `S:\MaySkull\mayskull/` cherry-picked core + agents (top-level only)
- Estimated modules: 2–3
- Target version: v3.24.0

**Group C:** Extracted Libs MEDIUM tier (sentence-transformers, llm-reasoners, langgraph, chroma)
- Estimated modules: 4
- Target version: v3.25.0

**Group D:** Veritaxis Core + Agents extended scan (if new patterns found)
- Estimated modules: 0–4
- Target version: v3.25.0

**Group E:** Old Frameworks conflict-resolution + failure-first (verify not duplicates first)
- Estimated modules: 0–2
- Target version: v3.26.0

---

## Deferred Items (Available Upon Request)

| Item | Size | Reason | Next Phase? |
|---|---|---|---|
| `llm_framework/` | 31.5K py | Cherry-pick only (massive .venv) | Phase ?? |
| `langchain-master/` | 2413py | Too large — extract patterns separately | Phase ?? |
| `haystack-main/` | 530py | Too large — extract patterns separately | Phase ?? |
| `S:\Knowledge_base\` | — | Documentation only (low priority) | Ad-hoc |
| `conflict_resolution/` | 1.3Kpy | Verify not already registered | Phase 23-E? |
| `failure-first architecture pack/` | 1.4Kpy | Verify not already registered | Phase 23-E? |

---

## Quick Reference: File Locations

### Core System Files
- **bootstrap.py** — 298 catalog entries (M-001..M-296)
- **integration_bridge.py** — 69 stacks (A–BQ)
- **MODULE_REGISTRY.md** — 296 documented modules with YAML specs
- **STACK.md** — Integration stack reference table
- **MEMORY.md** — Phase history + duplicate tracking rules

### Mining Scripts (organized in `mined/`)
```
mined/
  ├── p22_survey.py         — workspace initial survey
  ├── p22a_scan.py          — GameDev engines scan
  ├── p22a_register.py      — GameDev engines registration (M-281..284, stacks BJ+BK)
  ├── p22b_scan.py          — Old Frameworks scan
  ├── p22b_classes.py       — Old Frameworks class extraction
  ├── p22b_register.py      — Old Frameworks registration (M-289..292, stacks BN+BO)
  ├── p22c_scan.py          — MaySkull workspace scan
  ├── p22c_classes.py       — MaySkull class extraction
  ├── p22c_register.py      — MaySkull registration (M-285..288, stacks BL+BM)
  ├── p22d_scan.py          — Parmenion scan (all already registered)
  ├── p22e_scan.py          — Extracted libs scan
  ├── p22e_classes.py       — Extracted libs class extraction
  ├── p22e_register.py      — Extracted libs registration (M-293..296, stacks BP+BQ)
  ├── p22f_scan.py          — S-Tier extensions scan (all already registered)
  └── p22g_scan.py          — Omni-builder scan (all already registered)
```

### Generated Reference
- **NEXT_STEPS.md** ← you are here

---

## Command Quick Reference

### Verify Current State
```bash
py -3.11 -c "
import sys; sys.path.insert(0, r'S:\Stack Template\module_bench\thinking_module\thinking_types')
import bootstrap; print(f'Catalog: {len(bootstrap.MODULE_CATALOG)} entries')
import integration_bridge; bridge = integration_bridge.IntegrationBridge(); 
results = bridge.run_all_stacks(context={'q': 'test'}, dry_run=True)
print(f'Stacks: {sum(1 for r in results.values() if r.success)}/{len(results)} PASS')
"
```

### Perform New Group Scan
```bash
py -3.11 p22h_scan.py <workspace_root> <group_name>
```
(template script to be created)

### Run Memory Audit
```bash
grep -n "NOT YET REGISTERED" MEMORY.md
```

---

## Success Criteria for Next Phase

✅ **Before mining Phase 23 Group X:**
1. Create `p23x_scan.py` targeting specific workspace
2. Run and identify `NOT YET REGISTERED` dirs
3. Check MEMORY.md for overlap/deferred items
4. Create `p23x_classes.py` if any new candidates
5. Verify 100% dry-run PASS before stamping version
6. Update MEMORY.md with results

✅ **Documentation before Phase 24:**
1. Generate "Architecture Reference" guide
2. Create "Phase 23 Summary Report"
3. Record "Deferred Items Strategy"

---

## Notes

- **All Phase 22 scripts organized in `mined/` for future reference**
- **MEMORY.md is the canonical source of truth** — always check before mining
- **No islands principle:** Every new module MUST have ≥1 cross_hook
- **Dry-run MUST pass 100%** before any version stamp
- **Next opportunity: Phase 23 Group A → `S:\MaySkull\codebase/` cherry-pick**

