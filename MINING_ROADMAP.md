# Veritaxis Mining Roadmap
<!-- v2.3.0 | Phase 29 Complete | 2026-03-23 -->

---

## Mining History

| Phase | Date | Modules Added | Source |
|-------|------|--------------|--------|
| 1–22 | Pre-2026-03-20 | 103 modules | Various workspace sources |
| 23–25 | 2026-03-20 | 13 modules | `_archive/` (forensic_science, osint_archive, humint, military_strategy, + 9 more) |
| 25 (codebase R1) | 2026-03-21 | 16 modules | `MaySkull/codebase/` (llm_logic 1137f, reinforcement_learning, behavioral_forensics, + 13) |
| 26 (codebase R2) | 2026-03-23 | 11 modules | `MaySkull/codebase/` (kinematic_intelligence, influence_ops, rag_infrastructure, + 8) |
| 27 (cross-integration) | 2026-03-23 | 43 modules | 5 source trees: Veritaxis core, agent specs, Layer 1 engines, Layer 3 agents, codebase remaining |
| 28 (S-Tier + gamedev) | 2026-03-23 | 40 modules | S_TIER_LLM_CORE (6 civilizational + 23 runtime), integrations/adapters, xcoder, STS-001, gamedev (blender/gamemaker/godot/unity/unreal) |
| 29 (archives + LLM framework + core) | 2026-03-23 | 81 modules | old_frameworks/* (21 modules), llm_framework full tree (34 modules), MaySkull_Core production (7), mayskull-edition agents (6), xcoder/living_docs/RAG, stier deeper subs (6), adapters+demos |

**Total: 278 modules | Committed to GitHub**

---

## Phase 27 Mining — Cross-Integration Pass (COMPLETE)

### Sources Mined

| Source | Modules | Files |
|--------|---------|-------|
| `S:\dev\Veritaxis\core\` | 9 modules | ~56 files |
| `S:\dev\Veritaxis\agents\` | 1 module (agent_spec_library) | 58 specs |
| `S:\MaySkull\mayskull\layer_1_engines\` | 7 modules | ~145 files |
| `S:\MaySkull\mayskull\layer_3_agents\` | 21 modules | ~110 files |
| `S:\MaySkull\codebase\` remaining | 8 modules | ~65 files |
| cross_integration_hub | 1 | 1 file |

**Phase 27 Total: 43 new modules, 433 new files, commit pending**

---

## Phase 27+ Mining Opportunities (Prioritized)

### 🔴 **IMMEDIATE (High Value, Lower Effort)**

#### **Opportunity 1: ai/ subdirs — Phase 27-A**
**Physical:** `MaySkull/codebase/ai/generation/`, `MaySkull/codebase/ai/integration/`
**Effort:** LOW | **Risk:** Low
**Strategy:** Copy entire subdirs as `ai_generation/` and `ai_integration/` modules

#### **Opportunity 2: Smoke Tests for Phase 26 Modules**
**Physical:** Root `thinking_types/` — create smoke_kinematic.py, smoke_influence_ops.py, etc.
**Effort:** LOW | **Pattern:** Copy existing smoke_gwsg.py as template

---

### 🟡 **MEDIUM PRIORITY**

#### **Opportunity 3: S:\dev\Veritaxis\core — Phase 27-B**
**Physical:** `S:\dev\Veritaxis\core/` (advanced_reasoning_core, culturaxis, api_enhanced_rag, etc.)
**Effort:** MEDIUM | **Complexity:** MEDIUM
**Strategy:** Investigate overlap first, then cherry-pick 3–5 modules

#### **Opportunity 4: Phase 25-B Group 5 — Nations**
**Physical:** 173 nation profiles from NATIONS_GEOPOLITICAL_INTELLIGENCE_COMPLETE.md
**Effort:** MEDIUM | **Action:** Expand nation_adapter.py NATION_PROFILES dict

#### **Opportunity 5: Extracted Libs MEDIUM Tier — Phase 27-C**
**Physical:** `S:\Parmenion\extracted/`
```
Candidates:
  - extracted_langgraph              (247py / 3.6MB)
  - extracted_chroma                 (chromadb bindings)
  - extracted_sentence_transformers  (367py / 2.7MB)
  - extracted_llm_reasoners          (275py / 1.3MB)
```
**Status:** Pre-scanned (class data in `mined/p22e_classes.py`)

---

### 🔵 **LARGE-SCALE (Plan Carefully)**

#### **Opportunity 6: MaySkull Core OS — Phase 28**
**Physical:** `S:\MaySkull\mayskull/` (81MB / 6,946py)
**Strategy:** Cherry-pick ONLY: `core/`, `agents/`, `memory/`, `providers/`
**Do NOT copy wholesale** — too large, too much overlap

#### **Opportunity 7: MaySkull Agents — Phase 28-B**
**Physical:** `S:\MaySkull\agents/` (8.9MB / 1,327py)
**Risk:** May overlap with `layer_3_agents/` content
**Strategy:** Verify overlap first, then cherry-pick unique agents only
```
Suggested modules:
  - M-297: mayskull_codebase_core
  - M-298: mayskull_codebase_adapters
  - M-299: mayskull_codebase_external (optional)
```
**Next steps:** Run `p23a_scan.py`, review class structure, cherry-pick top 3–5 classes per module

---

#### **Opportunity 2: Extracted Libs MEDIUM Tier — Phase 23-B**
**Physical:** `S:\Parmenion\extracted/` (4 libraries, ~900py total)
**Effort:** Low | **Complexity:** Low
**Recommendation:** Mine all 4 as individual modules (they're already separated)
```
Candidates (size):
  - extracted_sentence_transformers  (367py / 2.7MB)
  - extracted_llm_reasoners          (275py / 1.3MB)
  - extracted_langgraph              (247py / 3.6MB)
  - extracted_chroma                 (215py / 2.2MB)
```
**Status:** All passed initial class extraction (NEXT_STEPS.md has class lists ready)
**Next steps:** Run `p23b_classes.py`, proceed directly to `p23b_register.py`

---

### 🟡 **MEDIUM PRIORITY (Value TBD)**

#### **Opportunity 3: Veritaxis Extended Workspace — Phase 23-C**
**Physical:** `S:\dev\Veritaxis\core/` + `S:\dev\Veritaxis\agents\agents/`
**Effort:** High | **Complexity:** Medium (deep investigation needed)
**Status:** Not yet scanned. Omnicopilot scanned (all already registered).
**Recommendation:** Investigate if `core/` and `agents/` contain new reasoning patterns
```
Risk: May find overlap with existing S-Tier or old_frameworks entries
Next steps: Run similar scan_workspace analysis on core/ subdirs
```

---

#### **Opportunity 4: Old Frameworks Conflict Resolution — Phase 23-D**
**Physical:** `S:\Stack Template\frameworks\old_frameworks\conflict_resolution/` (1.3Kpy / 15MB)
**Effort:** High | **Complexity:** High (check for duplicates first)
**Status:** Marked as already registered but needs verification
**Recommendation:** Verify it's not a duplicate of existing `conflict_resolution` entry
```
Risk: May already be registered as "conflict_resolution" stack
Review: Check MEMORY.md duplicate rules before proceeding
```

---

### 🟠 **DEFERRED (Massive or Uncertain)**

#### **Opportunity 5: MaySkull Main Package — Deferred**
**Physical:** `S:\MaySkull\mayskull/` (6946py / 81.6MB)
**Effort:** VERY HIGH | **Complexity:** VERY HIGH
**Status:** Too large to mine in one phase
**Recommendation:** Defer to Phase 24+. Cherry-pick only if needed for specific features.
```
Suggested approach:
  - Extract top 2–3 entry points from __init__.py
  - Create thin wrapper modules (3–5 classes each)
  - Link via cross_hooks to existing modules
```

---

#### **Opportunity 6: Massive Extracted Libs — Deferred**
**Physical:** `S:\Parmenion\extracted/` (LARGE tier)
**Effort:** VERY HIGH | **Complexity:** VERY HIGH
```
Items (size):
  - langchain-master (2413py / 8.9MB)
  - haystack-main (530py / 5.2MB)
  - lmstudio-python-main (79py / 1.0MB)
  - open-webui (190py / 2.0MB)
```
**Recommendation:** Defer all. Only cherry-pick if specific feature needed.

---

#### **Opportunity 7: Large Old Frameworks — Deferred**
**Physical:** `S:\Stack Template\frameworks\old_frameworks/`
**Items (already checked in Phase 22-B):**
```
  - llm_framework/ (31.5Kpy — venv bloated, only 4 real files)
  - failure-first architecture pack/ (1364py — duplicate check needed)
  - graceful_degradation_engine/ (1988py — already registered)
  - if_this_then_that_plus_plus_engine/ (1695py — already registered)
```
**Recommendation:** Defer all (already registered or .venv bloated).

---

### 📚 **DOCUMENTATION OPPORTUNITIES (Lower Technical Priority)**

#### **Doc Opportunity 1: Architecture Reference Guide**
**Type:** System design documentation
**Topics:**
  - 69 integration stacks: naming convention, layer composition, cross-layer dependencies
  - Module cross-hook pattern: how modules link without creating cycles
  - Dry-run protocol: what 100% PASS means, failure modes, retry logic
**Audience:** Future engineers extending the stack
**Effort:** 2–3 hours
**Deliverable:** `ARCHITECTURE_REFERENCE.md` (5–10K words)

---

#### **Doc Opportunity 2: Phase 22 Summary Report**
**Type:** Project retrospective
**Topics:**
  - Timeline: 7 groups, 3+ hours of scanning, 16 modules added
  - Metrics: 0 conflicts, 100% dry-run pass rate
  - Patterns discovered: what worked, what didn't, best practices
  - Challenges: .venv inflation, duplicate detection, large codebase handling
**Audience:** Internal + future archive
**Effort:** 1–2 hours
**Deliverable:** `PHASE_22_SUMMARY.md` (3–5K words)

---

#### **Doc Opportunity 3: Cherry-Picking Strategy**
**Type:** Playbook for handling massive codebases
**Topics:**
  - When to cherry-pick vs. full mine
  - Techniques for identifying "canonical" classes/functions
  - Layer assignment for thin modules
  - Cross-hook wiring patterns
**Audience:** Future phase miners
**Effort:** 2–3 hours
**Deliverable:** `CHERRY_PICKING_PLAYBOOK.md` (5–7K words)

---

## Mining Requirements Checklist

### **Before starting Phase 23 Group X:**

- [ ] **Scope defined** — physical root path identified
- [ ] **MEMORY.md reviewed** — any known overlaps/deferred notes logged
- [ ] **Duplicate audit run** — `p23x_scan.py` script executed, results reviewed
- [ ] **Class extraction ready** — if new candidates found, `p23x_classes.py` prepared
- [ ] **Cross-hooks identified** — every new module has ≥1 hook to existing modules
- [ ] **Layer assignment confirmed** — all modules assigned to appropriate layer
- [ ] **Test data prepared** — sample queries for dry-run validation
- [ ] **No islands rule enforced** — module doesn't introduce isolated entry points

### **Before running `p23x_register.py`:**

- [ ] **All 4 system files prepped** — anchors identified in each file
- [ ] **MEMORY.md updated** — pre-registration notes added
- [ ] **Class data confirmed** — entry_classes list complete and accurate
- [ ] **Stack names chosen** — stack letters assigned, stack names descriptive
- [ ] **Cross-hooks verified** — all hooks point to existing (registered) modules
- [ ] **Dry-run placeholder created** — expected module count vs. initial state documented

### **Before stamping new version:**

- [ ] **Registration script executed** — all 4 files updated successfully
- [ ] **Dry-run executed** — integration_bridge.run_all_stacks() called
- [ ] **100% PASS confirmed** — all stacks return success
- [ ] **MEMORY.md finalized** — group results logged, next group planned
- [ ] **No errors in bootstrap** — import test passes
- [ ] **Version incremented** — v3.N.0 → v3.(N+1).0 in all 4 files

---

## Quick Reference: File Locations

**Ready to run:**
- `mined/MINING_TEMPLATE.py` — Copy and customize for p23x_scan.py
- `mined/p22*_*.py` — Reference implementations from Phase 22

**System state (v3.23.0):**
- `bootstrap.py` — 298 entries
- `integration_bridge.py` — 69 stacks
- `MODULE_REGISTRY.md` — 296 documented
- `STACK.md` — reference table
- `MEMORY.md` — phase history

**Next phase planning:**
- `NEXT_STEPS.md` — detailed opportunities overview
- `HOUSEKEEPING_COMPLETE.md` — Phase 22 wrap-up summary
- `NEXT_MINING_& DOCUMENTATION_ROADMAP.md` ← you are here

---

## Phase 23 Estimated Timeline

| Task | Effort | Time |
|------|--------|------|
| Phase 23-A: MaySkull codebase (cherry-pick) | High | 1–2 hours |
| Phase 23-B: Extracted MEDIUM libs (4 modules) | Low | 30–45 min |
| Dry-run validation | Low | 10–15 min |
| Documentation + MEMORY.md update | Low | 15–20 min |
| **Total Phase 23 (A+B)** | **Medium** | **2–3 hours** |
| Phase 23-C: Veritaxis investigation | High | 1–2 hours (if proceeding) |
| Documentation opportunities | Medium | 2–3 hours (if prioritized) |

---

## Success Criteria for Phase 23

✅ **Execution:**
- [ ] Phase 23-A registered (est. M-297..M-298)
- [ ] Phase 23-B registered (est. M-299..M-302)
- [ ] Version stamped v3.24.0
- [ ] Dry-run: 71+/71+ PASS
- [ ] MEMORY.md updated

✅ **Documentation (if time permits):**
- [ ] PHASE_23_SUMMARY.md created
- [ ] Cherry-picking patterns documented
- [ ] Next opportunities identified

---

**Generated:** 2026-03-20
**Status:** Phase 22 COMPLETE | Phase 23 ready to begin
**Contact:** See MEMORY.md for phase coordination notes

