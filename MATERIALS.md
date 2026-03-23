# 📦 Materials Manifest — Available Resources
<!-- Phase 23+ Ready | v3.23.0 -->

---

## 🔧 Mining Tools & Templates

### **Reusable Mining Template**
- **File:** `mined/MINING_TEMPLATE.py` (200+ lines)
- **Purpose:** Generic workspace scanner with argparse interface
- **Functions:** scan_workspace(), check_catalog(), report(), duplicate_scoring()
- **Usage:** `py mined/MINING_TEMPLATE.py <workspace_root> --group-name <name>`
- **Output format:** Categorized candidates (massive/large/medium/small) with class counts

### **Archive Index**
- **File:** `mined/README.md`
- **Contents:** All 15 Phase 22 scripts indexed with brief descriptions
- **Use case:** Re-run individual scans or remind yourself what each script did

---

## 📋 Planning Documents

### **Opportunities List**
- **File:** `NEXT_STEPS.md`  
- **Content:** 8 detailed opportunities (immediate/medium/deferred)
- **Use case:** Choose your next target quickly

### **Full Roadmap**
- **File:** `MINING_ROADMAP.md`
- **Content:** 4 mining ops + 3 doc ops | requirements checklist | timeline
- **Use case:** Understand full Phase 23+ scope before starting

### **Phase 22 Summary**
- **File:** `HOUSEKEEPING_COMPLETE.md`
- **Content:** Metrics, organization checklist, file map, quick-start for Phase 23

---

## 🗂️ Phase 22 Scripts (Organized in `mined/`)

### Mining Scripts
| Script | Group | Status | Result |
|--------|-------|--------|--------|
| p22a_scan.py | GameDev | ✅ Done | 6 candidates (4 new→M-281..284) |
| p22b_scan.py | Old Frameworks | ✅ Done | 4 candidates (4 new→M-289..292) |
| p22c_scan.py | MaySkull | ✅ Done | 4 candidates (4 new→M-285..288) |
| p22d_scan.py | Parmenion | ✅ Done | 8 skip (0 new) |
| p22e_scan.py | Extracted libs | ✅ Done | 16 new (cherry-pick 4→M-293..296) |
| p22f_scan.py | S-Tier | ✅ Done | 1 skip (0 new) |
| p22g_scan.py | Omni-builder | ✅ Done | 3 skip (0 new) |

### Class Extraction Scripts
| Script | Group | Status | Output |
|--------|-------|--------|--------|
| p22a_classes.py | GameDev | ✅ Done | 14 total classes (4 modules) |
| p22b_classes.py | Old Frameworks | ✅ Done | 33 total classes (4 modules) + .venv inflation note |
| p22c_classes.py | MaySkull | ✅ Done | 16 total classes (4 modules) |
| p22e_classes.py | Extracted libs | ✅ Done | 51 total classes (4 modules) — **CLASS DATA READY FOR PHASE 23-B** |

### Registration Scripts
| Script | Version | Status | Result |
|--------|---------|--------|--------|
| p22a_register.py | v3.20.0 | ✅ 67/67 PASS | M-281..284 + stacks BJ+BK |
| p22b_register.py | v3.22.0 | ✅ 67/67 PASS | M-289..292 + stacks BN+BO |
| p22c_register.py | v3.21.0 | ✅ 67/67 PASS | M-285..288 + stacks BL+BM |
| p22e_register.py | v3.23.0 | ✅ 69/69 PASS | M-293..296 + stacks BP+BQ |

---

## 📊 System Files (All v3.23.0)

### Core Registry Files
- **bootstrap.py** — 298 MODULE_CATALOG entries (M-001..296 + pending)
- **integration_bridge.py** — 69 integration stacks (A–BQ)
- **MODULE_REGISTRY.md** — 296 documented module specs + lookup tables
- **STACK.md** — Stack reference table + layer composition

### Tracking Files  
- **MEMORY.md** — Phase history, duplicate log, version tracking
- **INDEX.md** (NEW) — This index document

---

## 🎯 Class Data Available (No Re-Mining Needed)

### **Phase 23-B Ready**: Extracted MEDIUM Tier (in p22e_classes.py output)

```yaml
M-293_extracted_llava:
  classes: [LLaVAModel, LLaVAProcessor, ModalityAdapter, ...]
  path: S:\Parmenion\extracted\LLaVA-main
  
M-294_extracted_n8n:
  classes: [WorkflowEngine, NodeRegistry, ExecutionContext, ...]
  path: S:\Parmenion\extracted\n8n
  
M-295_extracted_continue:
  classes: [ContinuePlugin, VSCodeBridge, EditorIntegration, ...]
  path: S:\Parmenion\extracted\continue-main
  
M-296_extracted_claude_code:
  classes: [ClaudeCodeExtension, PromptEngineering, ...]
  path: S:\Parmenion\extracted\claude-code
```

**Usage:** Copy class lists directly into p23b_register.py — no additional scanning needed for these 4 modules.

---

## 🚀 Phase 23 Entry Points

### **Option A: Phase 23-A (MaySkull Codebase)**
```bash
# NEW MINING (need scan)
Target: S:\MaySkull\codebase\
Effort: HIGH
Modules: ~2–3 (M-297..299)
Next: Create p23a_scan.py
```

### **Option B: Phase 23-B (Extracted MEDIUM Libs)**
```bash
# FAST PATH (class data ready)
Copy from: p22e_classes.py output
Effort: LOW (1–2 hours registration only)
Modules: M-300..303 or reorder as needed
Next: Create p23b_register.py directly
```

### **Option C: Phase 23-C (Veritaxis Investigation)**
```bash
# NEW MINING (risky — possible duplicates)
Target: S:\dev\Veritaxis\core\ + \agents\
Effort: HIGH
Risk: May find conflicts with existing S-Tier
Next: Create p23c_scan.py + deep verification

```

---

## ✋ Quick Decision Matrix

| Want to... | Do this | Time | Output |
|---|---|---|---|
| Start mining NEW codebase | Use `mined/MINING_TEMPLATE.py` | 30 min | Categorized candidates |
| Register 4 extracted libs | Copy p22e_classes.py → p23b_register.py | 1–2 hours | v3.24.0 (69 stacks → 71) |
| Verify Veritaxis overlap | Create p23c_scan.py + compare catalogs | 1–2 hours | Risk assessment |
| Write documentation | Pick from MINING_ROADMAP.md | 2–3 hours each | Architecture/Summary/Playbook |

---

## 📝 Checklist: Ready for Phase 23?

- ✅ Mining template available (`mined/MINING_TEMPLATE.py`)
- ✅ Phase 23-B class data ready (p22e_classes.py output)
- ✅ System files synchronized (v3.23.0, 69/69 PASS)
- ✅ Opportunities documented (MINING_ROADMAP.md)
- ✅ Phase 22 scripts organized (mined/ folder)
- ✅ All duplicate checks passed

**Status:** ✅ **READY TO PROCEED WITH PHASE 23**

---

## 🎬 Next Session Kickoff

**Option 1 (Recommended):** Phase 23-B (Fast)
1. Open `mined/README.md` → find p22e_classes.py output
2. Create `p23b_classes.py` (copy-paste class lists)
3. Create `p23b_register.py` (adapt from p22e_register.py template)
4. Run registration → v3.24.0 (71 stacks, 300 catalog)

**Option 2:** Phase 23-A (Higher effort)
1. Run `mined/MINING_TEMPLATE.py "S:\MaySkull\codebase"` 
2. Review candidates, create p23a_scan.py
3. Extract classes (p23a_classes.py)
4. Register (p23a_register.py) → v3.24.0

**Option 3:** Complete documentation while mining runs async

---

Generated: 2026-03-20 | Ready for next phase
