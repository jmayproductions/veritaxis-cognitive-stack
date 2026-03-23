"""
Phase 22 Group B — Old Frameworks (New-Only) Registration
===========================================================
Registers M-289..M-292:
  M-289  old_frameworks_scaffold     — universal_system_scafffold/
  M-290  old_frameworks_llm_logic    — llm_logic/
  M-291  old_frameworks_agent_extras — agent_framework/ + agent_role_boundary/
                                       + directive_orchestrative_executive/ + learning_loop/
  M-292  old_frameworks_toolchain    — documentation_framework/ + builder_handoff/
                                       + schoenberg_logic/ + marketplace_licensing/
                                       + universal_pixel_art_system/

Adds stacks BN + BO. Stamps v3.22.0.
SKIPPED (already registered):
  conflict_resolution, graceful_degradation, itt_engine, failure_first_contracts,
  decision_operating_system, thinking_module, universal_logic_system_generator,
  universal_ingestor, assumption_translator, autonomous_coding_agent,
  meta_framework, self_critique_learning, failsafe_system
DEFERRED (too massive):
  llm_framework — 31580py / 438278KB

Run: py -3.11 p22b_register.py
"""
import pathlib, sys, re

BASE = pathlib.Path(__file__).parent

def patch(path: pathlib.Path, old: str, new: str, tag: str) -> None:
    src = path.read_text(encoding="utf-8")
    if old not in src:
        print(f"  [FAIL] {tag} — anchor not found in {path.name}")
        sys.exit(1)
    if src.count(old) > 1:
        print(f"  [FAIL] {tag} — appears {src.count(old)}x in {path.name}")
        sys.exit(1)
    path.write_text(src.replace(old, new, 1), encoding="utf-8")
    print(f"  [OK]   {tag}")

# ═══════════════════════════════════════════════════════════════════════════════
# 1 ─ bootstrap.py
# ═══════════════════════════════════════════════════════════════════════════════
print("=== bootstrap.py ===")

BOOT_ANCHOR = (
    '        "cross_hooks": ["visual_design_intel", "blender_agent_suite", "mayskull_core_system"],\n'
    '    },\n'
    '}\n'
    '\n'
    '\n'
    'class CognitiveStack:'
)

BOOT_REPLACE = (
    '        "cross_hooks": ["visual_design_intel", "blender_agent_suite", "mayskull_core_system"],\n'
    '    },\n'
    '\n'
    '    # ── Phase 22 Group B: Old Frameworks (New-Only) ──────────────────────────\n'
    '    "old_frameworks_scaffold": {\n'
    '        "id": "old_frameworks_scaffold",\n'
    '        "path": "layer_4_engines/old_frameworks/universal_system_scafffold/",\n'
    '        "package": "old_frameworks_scaffold",\n'
    '        "layer_dir": "layer_4_engines",\n'
    '        "entry_classes": ["OrderRequest", "CircuitState", "CircuitBreaker"],\n'
    '        "layer": 1,\n'
    '        "cross_hooks": ["old_frameworks_decision_os", "old_frameworks_agent_stack", "graceful_degradation"],\n'
    '    },\n'
    '    "old_frameworks_llm_logic": {\n'
    '        "id": "old_frameworks_llm_logic",\n'
    '        "path": "layer_4_engines/old_frameworks/llm_logic/",\n'
    '        "package": "old_frameworks_llm_logic",\n'
    '        "layer_dir": "layer_4_engines",\n'
    '        "entry_classes": ["AlgebraicAxiom", "BinaryOperation", "AlgebraicStructure",\n'
    '                          "AbstractAlgebraModule", "FieldAutomorphism", "GaloisGroup",\n'
    '                          "GaloisCorrespondence", "SolvableGroup", "Identity", "Inverse"],\n'
    '        "layer": 1,\n'
    '        "cross_hooks": ["old_frameworks_decision_os", "old_frameworks_cognition", "s_tier_llm_core_engine"],\n'
    '    },\n'
    '    "old_frameworks_agent_extras": {\n'
    '        "id": "old_frameworks_agent_extras",\n'
    '        "path": "layer_4_engines/old_frameworks/agent_framework/",\n'
    '        "package": "old_frameworks_agent_extras",\n'
    '        "layer_dir": "layer_4_engines",\n'
    '        "entry_classes": ["ActionType", "EscalationLevel", "AgentCapability", "AgentRestriction",\n'
    '                          "EscalationRule", "DisagreementProtocol", "BoundaryViolationError",\n'
    '                          "AgentRoleBoundary", "ModelTier", "DisagreementType"],\n'
    '        "layer": 2,\n'
    '        "cross_hooks": ["old_frameworks_agent_stack", "old_frameworks_cognition", "old_frameworks_decision_os"],\n'
    '    },\n'
    '    "old_frameworks_toolchain": {\n'
    '        "id": "old_frameworks_toolchain",\n'
    '        "path": "layer_4_engines/old_frameworks/documentation_framework/",\n'
    '        "package": "old_frameworks_toolchain",\n'
    '        "layer_dir": "layer_4_engines",\n'
    '        "entry_classes": ["DecisionStatus", "ImpactArea", "Assumption", "Decision",\n'
    '                          "DecisionTracker", "DocumentationSection", "SystemDocumentation",\n'
    '                          "LiveDocumentationEngine", "LogLevel", "AnomalyType"],\n'
    '        "layer": 2,\n'
    '        "cross_hooks": ["old_frameworks_cognition", "old_frameworks_agent_stack", "living_docs"],\n'
    '    },\n'
    '}\n'
    '\n'
    '\n'
    'class CognitiveStack:'
)

patch(BASE / "bootstrap.py", BOOT_ANCHOR, BOOT_REPLACE, "4 catalog entries M-289..M-292")

src = (BASE / "bootstrap.py").read_text(encoding="utf-8")
# Import to get real count
sys.path.insert(0, str(BASE))
for m in list(sys.modules): 
    if m in ("bootstrap", "integration_bridge"): del sys.modules[m]
import bootstrap as bs
print(f"  MODULE_CATALOG entries: {len(bs.MODULE_CATALOG)}  (expected 294)")

# ═══════════════════════════════════════════════════════════════════════════════
# 2 ─ integration_bridge.py — BN + BO stacks after BM
# ═══════════════════════════════════════════════════════════════════════════════
print("\n=== integration_bridge.py ===")

IB_ANCHOR = (
    '                      "BM-2: PixelSynth — AgentChainBridge/AgentAuthorityTier/MotionValidatorAgent/LoopQualityAgent"),\n'
    '        ],\n'
    '    },\n'
    '}\n'
    '\n'
    '\n'
    '# ---------------------------------------------------------------------------'
)

IB_REPLACE = (
    '                      "BM-2: PixelSynth — AgentChainBridge/AgentAuthorityTier/MotionValidatorAgent/LoopQualityAgent"),\n'
    '        ],\n'
    '    },\n'
    '\n'
    '    "BN": {\n'
    '        "name": "Old Frameworks Scaffold + LLM Logic",\n'
    '        "description": "Universal system scaffold (OrderRequest/CircuitBreaker) + LLM logic algebra (671py/7822KB — AlgebraicStructure/GaloisGroup/AbstractAlgebraModule/SolvableGroup)",\n'
    '        "layers": [1],\n'
    '        "steps": [\n'
    '            StackStep("scaffold", "old_frameworks_scaffold", 1,\n'
    '                      "BN-1: Universal scaffold — OrderRequest/CircuitState/CircuitBreaker"),\n'
    '            StackStep("llm_logic", "old_frameworks_llm_logic", 1,\n'
    '                      "BN-2: LLM logic algebra — AlgebraicStructure/GaloisGroup/AbstractAlgebraModule/SolvableGroup"),\n'
    '        ],\n'
    '    },\n'
    '\n'
    '    "BO": {\n'
    '        "name": "Old Frameworks Agent Extras + Toolchain",\n'
    '        "description": "Agent boundary/role/DOE/learning extras (42py/512KB) + documentation/builder/schoenberg/marketplace/pixel-art toolchain (33py/264KB)",\n'
    '        "layers": [2],\n'
    '        "steps": [\n'
    '            StackStep("agent_extras", "old_frameworks_agent_extras", 2,\n'
    '                      "BO-1: Agent extras — AgentRoleBoundary/EscalationRule/BoundaryViolationError/ModelTier"),\n'
    '            StackStep("toolchain", "old_frameworks_toolchain", 2,\n'
    '                      "BO-2: Toolchain — LiveDocumentationEngine/DecisionTracker/SystemDocumentation/AnomalyType"),\n'
    '        ],\n'
    '    },\n'
    '}\n'
    '\n'
    '\n'
    '# ---------------------------------------------------------------------------'
)

patch(BASE / "integration_bridge.py", IB_ANCHOR, IB_REPLACE, "stacks BN + BO")

src = (BASE / "integration_bridge.py").read_text(encoding="utf-8")
n_stacks = len(re.findall(r'^\s+"[A-Z]{1,3}":\s*\{', src, re.MULTILINE))
print(f"  stack count: {n_stacks}  (expected 67)")

# ═══════════════════════════════════════════════════════════════════════════════
# 3 ─ MODULE_REGISTRY.md
# ═══════════════════════════════════════════════════════════════════════════════
print("\n=== MODULE_REGISTRY.md ===")

reg_path = BASE / "MODULE_REGISTRY.md"

patch(
    reg_path,
    "# Complete catalog of all 288 documented modules (290 catalog entries) with entry points, dependencies, and status.",
    "# Complete catalog of all 292 documented modules (294 catalog entries) with entry points, dependencies, and status.",
    "header counts → 292 documented / 294 catalog"
)
patch(
    reg_path,
    "# Generated: 2026-03-20 | Schema: BOOT.md v1.0.0 | Version: v3.21.0 | Phase 22 Group C: MaySkull Workspace (coding_agents/core_system/services/pixel_synth)",
    "# Generated: 2026-03-20 | Schema: BOOT.md v1.0.0 | Version: v3.22.0 | Phase 22 Group B: Old Frameworks new-only (scaffold/llm_logic/agent_extras/toolchain)",
    "header version v3.22.0"
)

# YAML blocks — insert after M-288 block (before the closing ```)
REG_YAML_ANCHOR = (
    '  cross_hooks: [visual_design_intel, blender_agent_suite, mayskull_core_system]\n'
    '```\n'
    '\n'
    '#### L21x'
)

REG_YAML_REPLACE = (
    '  cross_hooks: [visual_design_intel, blender_agent_suite, mayskull_core_system]\n'
    'M-289:\n'
    '  id: old_frameworks_scaffold\n'
    '  layer: 1 | layer_4_engines\n'
    '  source: "4py (real) — OrderRequest/CircuitState/CircuitBreaker (universal_system_scafffold/ core scaffold)"\n'
    '  cross_hooks: [old_frameworks_decision_os, old_frameworks_agent_stack, graceful_degradation]\n'
    'M-290:\n'
    '  id: old_frameworks_llm_logic\n'
    '  layer: 1 | layer_4_engines\n'
    '  source: "671py/7822KB — AlgebraicAxiom/AlgebraicStructure/AbstractAlgebraModule/GaloisGroup/SolvableGroup"\n'
    '  cross_hooks: [old_frameworks_decision_os, old_frameworks_cognition, s_tier_llm_core_engine]\n'
    'M-291:\n'
    '  id: old_frameworks_agent_extras\n'
    '  layer: 2 | layer_4_engines\n'
    '  source: "42py/512KB — AgentRoleBoundary/EscalationRule/BoundaryViolationError/ModelTier (agent_framework + role_boundary + DOE + learning_loop)"\n'
    '  cross_hooks: [old_frameworks_agent_stack, old_frameworks_cognition, old_frameworks_decision_os]\n'
    'M-292:\n'
    '  id: old_frameworks_toolchain\n'
    '  layer: 2 | layer_4_engines\n'
    '  source: "33py/264KB — LiveDocumentationEngine/DecisionTracker/SystemDocumentation/AnomalyType (docs + builder_handoff + schoenberg + marketplace + pixel_art)"\n'
    '  cross_hooks: [old_frameworks_cognition, old_frameworks_agent_stack, living_docs]\n'
    '```\n'
    '\n'
    '#### L21x'
)

patch(reg_path, REG_YAML_ANCHOR, REG_YAML_REPLACE, "YAML blocks M-289..M-292")

# L22x-B dep graph — insert after Group C short refs
patch(
    reg_path,
    "Short refs: `MCA` · `MCS` · `MSV` · `MPX`\n",
    "Short refs: `MCA` · `MCS` · `MSV` · `MPX`\n"
    "\n"
    "#### L22x-B — Phase 22 Group B Dependency Graph\n"
    "\n"
    "```\n"
    "[Old Frameworks New Layer L1→L2]\n"
    "SCF(old_frameworks_scaffold)     ──► OF_DOS(old_frameworks_decision_os), GRD(graceful_degradation)\n"
    "LML(old_frameworks_llm_logic)    ──► OF_DOS, OF_COG(old_frameworks_cognition), STE(s_tier_llm_core_engine)\n"
    "AGX(old_frameworks_agent_extras) ──► OF_AGT(old_frameworks_agent_stack), OF_COG\n"
    "TCH(old_frameworks_toolchain)    ──► OF_COG, OF_AGT, LDS(living_docs)\n"
    "```\n"
    "\n"
    "Short refs: `SCF` · `LML` · `AGX` · `TCH`\n",
    "L22x-B dep graph + short refs"
)

# lookup rows after M-288
patch(
    reg_path,
    "| M-288 | mayskull_pixel_synth | 2 | visual_design_intel, blender_agent_suite, mayskull_core_system |\n",
    "| M-288 | mayskull_pixel_synth | 2 | visual_design_intel, blender_agent_suite, mayskull_core_system |\n"
    "| M-289 | old_frameworks_scaffold | 1 | old_frameworks_decision_os, old_frameworks_agent_stack, graceful_degradation |\n"
    "| M-290 | old_frameworks_llm_logic | 1 | old_frameworks_decision_os, old_frameworks_cognition, s_tier_llm_core_engine |\n"
    "| M-291 | old_frameworks_agent_extras | 2 | old_frameworks_agent_stack, old_frameworks_cognition, old_frameworks_decision_os |\n"
    "| M-292 | old_frameworks_toolchain | 2 | old_frameworks_cognition, old_frameworks_agent_stack, living_docs |\n",
    "lookup rows M-289..M-292"
)

# ═══════════════════════════════════════════════════════════════════════════════
# 4 ─ STACK.md
# ═══════════════════════════════════════════════════════════════════════════════
print("\n=== STACK.md ===")

stk_path = BASE / "STACK.md"

patch(
    stk_path,
    "<!-- v3.21.0 | 22-stage pipeline. 288 modules (290 catalog). 65 integration stacks. -->",
    "<!-- v3.22.0 | 22-stage pipeline. 292 modules (294 catalog). 67 integration stacks. -->",
    "header v3.22.0"
)

patch(
    stk_path,
    "| **BM** | MaySkull Services + PixelSynth | L2 | BM-1: AdaptiveDocumentChunker/IntelligenceLayer → BM-2: AgentChainBridge/MotionValidatorAgent/LoopQualityAgent |\n",
    "| **BM** | MaySkull Services + PixelSynth | L2 | BM-1: AdaptiveDocumentChunker/IntelligenceLayer → BM-2: AgentChainBridge/MotionValidatorAgent/LoopQualityAgent |\n"
    "| **BN** | Old Frameworks Scaffold + LLM Logic | L1 | BN-1: OrderRequest/CircuitBreaker scaffold → BN-2: AlgebraicStructure/GaloisGroup/AbstractAlgebraModule |\n"
    "| **BO** | Old Frameworks Agent Extras + Toolchain | L2 | BO-1: AgentRoleBoundary/EscalationRule/ModelTier → BO-2: LiveDocumentationEngine/DecisionTracker |\n",
    "BN + BO stack rows"
)

patch(
    stk_path,
    "| MaySkull Workspace (AME-Mined Ph22-C) | 4 (L22x-C: MCA \u00b7 MCS \u00b7 MSV \u00b7 MPX) |\n",
    "| MaySkull Workspace (AME-Mined Ph22-C) | 4 (L22x-C: MCA \u00b7 MCS \u00b7 MSV \u00b7 MPX) |\n"
    "| Old Frameworks New-Only (AME-Mined Ph22-B) | 4 (L22x-B: SCF \u00b7 LML \u00b7 AGX \u00b7 TCH) |\n",
    "Ph22-B layer row"
)

patch(
    stk_path,
    "| Total modules | 288 documented (290 catalog) across 33 layers, L0\u2013L17 + L7a + L2x + L3x + LS + L8x\u2013L22x |",
    "| Total modules | 292 documented (294 catalog) across 33 layers, L0\u2013L17 + L7a + L2x + L3x + LS + L8x\u2013L22x |",
    "total modules row"
)

patch(
    stk_path,
    "| Integration stacks | 65 (A\u2013BM cross-layer composites) |",
    "| Integration stacks | 67 (A\u2013BO cross-layer composites) |",
    "integration stacks row"
)

# ═══════════════════════════════════════════════════════════════════════════════
# 5 ─ Dry-run
# ═══════════════════════════════════════════════════════════════════════════════
print("\n=== Dry-run validation ===")

for m in list(sys.modules):
    if m in ("bootstrap", "integration_bridge"): del sys.modules[m]

try:
    import bootstrap as bs2
    n = len(bs2.MODULE_CATALOG)
    print(f"  MODULE_CATALOG entries: {n}  (expected 294)")
    print(f"  Last 4 keys: {list(bs2.MODULE_CATALOG.keys())[-4:]}")
except Exception as e:
    print(f"  [FAIL] bootstrap: {e}"); sys.exit(1)

try:
    import integration_bridge as ib
    bridge = ib.IntegrationBridge()
    results = bridge.run_all_stacks(context={"query": "Phase 22-B dry-run"}, dry_run=True)
    total = len(results)
    passed = sum(1 for r in results.values() if r.success)
    bn = results.get("BN"); bo = results.get("BO")
    print(f"  dry-run: {passed}/{total} PASS")
    print(f"  BN: {bn.stack_name if bn else 'MISSING'} | pass={bn.success if bn else False}")
    print(f"  BO: {bo.stack_name if bo else 'MISSING'} | pass={bo.success if bo else False}")
    if passed != total:
        for sid, r in results.items():
            if not r.success:
                print(f"    FAIL {sid}: {r.errors}")
        sys.exit(1)
except Exception as e:
    print(f"  [FAIL] dry-run: {e}")
    import traceback; traceback.print_exc()
    sys.exit(1)

# ═══════════════════════════════════════════════════════════════════════════════
# 6 ─ MEMORY.md update
# ═══════════════════════════════════════════════════════════════════════════════
mem_path = BASE / "MEMORY.md"
mem = mem_path.read_text(encoding="utf-8")
mem = mem.replace("| **Version** | v3.21.0 |", "| **Version** | v3.22.0 |")
mem = mem.replace("| **Catalog entries** | 290 (MODULE_CATALOG keys in bootstrap.py) |",
                  "| **Catalog entries** | 294 (MODULE_CATALOG keys in bootstrap.py) |")
mem = mem.replace("| **Documented modules** | 288 (M-001..M-288, in MODULE_REGISTRY.md) |",
                  "| **Documented modules** | 292 (M-001..M-292, in MODULE_REGISTRY.md) |")
mem = mem.replace("| **Integration stacks** | 65 (A–BM, in integration_bridge.py) |",
                  "| **Integration stacks** | 67 (A–BO, in integration_bridge.py) |")
mem = mem.replace("| **Phases complete** | 22 (Phase 22 Groups A+C done) |",
                  "| **Phases complete** | 22 (Phase 22 Groups A+B+C done) |")
mem = mem.replace(
    "### Group B — Old Frameworks Giants",
    "### Group B — Old Frameworks Giants ✅ DONE (v3.22.0)\n"
    "Registered: M-289 old_frameworks_scaffold, M-290 old_frameworks_llm_logic, "
    "M-291 old_frameworks_agent_extras, M-292 old_frameworks_toolchain → stacks BN + BO\n"
    "Deferred: llm_framework (31580py — venv-bloated, cherry-pick later)\n\n"
    "### Group B — Old Frameworks Giants (original notes)"
)
mem_path.write_text(mem, encoding="utf-8")
print("  [OK]   MEMORY.md updated to v3.22.0")

print(f"\n{'='*60}")
print(f"Phase 22 Group B — COMPLETE")
print(f"  M-289..M-292 registered")
print(f"  Stacks BN + BO added")
print(f"  Catalog: {n} entries")
print(f"  Dry-run: {passed}/{total} PASS")
print(f"  Version: v3.22.0")
print(f"{'='*60}")
