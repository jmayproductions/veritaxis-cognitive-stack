"""
Phase 22 Group C — MaySkull Workspace Registration
====================================================
Registers M-285..M-288:
  M-285  mayskull_coding_agents  — S:\MaySkull\coding_agents\
  M-286  mayskull_core_system    — S:\MaySkull\core_system\
  M-287  mayskull_services       — S:\MaySkull\services\
  M-288  mayskull_pixel_synth    — S:\MaySkull\pixel_synth\

Adds stacks BL + BM. Stamps v3.21.0.
Run: py -3.11 p22c_register.py
"""
import pathlib, sys, re

BASE = pathlib.Path(__file__).parent

def patch(path: pathlib.Path, old: str, new: str, tag: str) -> None:
    src = path.read_text(encoding="utf-8")
    if old not in src:
        print(f"  [FAIL] {tag} — anchor not found in {path.name}")
        sys.exit(1)
    if src.count(old) > 1:
        print(f"  [FAIL] {tag} — anchor appears {src.count(old)} times in {path.name}")
        sys.exit(1)
    path.write_text(src.replace(old, new, 1), encoding="utf-8")
    print(f"  [OK]   {tag}")

# ═══════════════════════════════════════════════════════════════════════════════
# 1 ─ bootstrap.py — 4 entries after gamedev_system_core block
# ═══════════════════════════════════════════════════════════════════════════════
print("=== bootstrap.py ===")

BOOT_ANCHOR = (
    '        "cross_hooks": ["gamedev_intelligence", "gamedev_engines_suite", "s_tier_llm_core_engine"],\n'
    '    },\n'
    '}\n'
    '\n'
    '\n'
    'class CognitiveStack:'
)

BOOT_REPLACE = (
    '        "cross_hooks": ["gamedev_intelligence", "gamedev_engines_suite", "s_tier_llm_core_engine"],\n'
    '    },\n'
    '\n'
    '    # ── Phase 22 Group C: MaySkull Workspace ─────────────────────────────────\n'
    '    "mayskull_coding_agents": {\n'
    '        "id": "mayskull_coding_agents",\n'
    '        "path": "layer_4_engines/mayskull_workspace/coding_agents/",\n'
    '        "package": "mayskull_coding_agents",\n'
    '        "layer_dir": "layer_4_engines",\n'
    '        "entry_classes": ["ArchitectureEnforcer", "CodeChange", "AuthoredCode", "CodeAuthor",\n'
    '                          "IntegrationResult", "CodeIntegrator", "FilePlan",\n'
    '                          "ExecutionPlan", "CodePlanner", "Colors"],\n'
    '        "layer": 2,\n'
    '        "cross_hooks": ["codeskull_agent_backend", "mayskull_core_modules", "s_tier_llm_core_engine"],\n'
    '    },\n'
    '    "mayskull_core_system": {\n'
    '        "id": "mayskull_core_system",\n'
    '        "path": "layer_4_engines/mayskull_workspace/core_system/",\n'
    '        "package": "mayskull_core_system",\n'
    '        "layer_dir": "layer_4_engines",\n'
    '        "entry_classes": ["AccessibilityAgent", "AgentDispatcher", "AgentManager", "AgentState",\n'
    '                          "AgentRegistry", "AIDecisionAgent", "APIKeyHasher",\n'
    '                          "UserAuthManager", "MaySkullRequest", "MaySkullResponse"],\n'
    '        "layer": 2,\n'
    '        "cross_hooks": ["mayskull_coding_agents", "mayskull_core_modules", "codeskull_agent_backend"],\n'
    '    },\n'
    '    "mayskull_services": {\n'
    '        "id": "mayskull_services",\n'
    '        "path": "layer_4_engines/mayskull_workspace/services/",\n'
    '        "package": "mayskull_services",\n'
    '        "layer_dir": "layer_4_engines",\n'
    '        "entry_classes": ["AdaptiveDocumentChunker", "AdvancedIntelligenceLayer", "ChatRequest",\n'
    '                          "ChatResponse", "PromptRequest", "ControlRequest",\n'
    '                          "DocumentChunk", "ChunkMetadata", "ChunkType", "ContentComplexity"],\n'
    '        "layer": 2,\n'
    '        "cross_hooks": ["mayskull_core_system", "mayskull_core_modules", "rag_system"],\n'
    '    },\n'
    '    "mayskull_pixel_synth": {\n'
    '        "id": "mayskull_pixel_synth",\n'
    '        "path": "layer_4_engines/mayskull_workspace/pixel_synth/",\n'
    '        "package": "mayskull_pixel_synth",\n'
    '        "layer_dir": "layer_4_engines",\n'
    '        "entry_classes": ["AgentChainBridge", "AgentAuthorityTier", "MotionValidatorAgent",\n'
    '                          "LoopQualityAgent", "MotionSelectorAgent", "AgentSpec",\n'
    '                          "AgentContext", "AgentDecision", "DecisionType", "InvocationPoint"],\n'
    '        "layer": 2,\n'
    '        "cross_hooks": ["visual_design_intel", "blender_agent_suite", "mayskull_core_system"],\n'
    '    },\n'
    '}\n'
    '\n'
    '\n'
    'class CognitiveStack:'
)

patch(BASE / "bootstrap.py", BOOT_ANCHOR, BOOT_REPLACE, "4 catalog entries M-285..M-288")

src = (BASE / "bootstrap.py").read_text(encoding="utf-8")
# Count actual dict entries by counting the "id": keys inside MODULE_CATALOG
# (Use a reliable marker: entries all have '"id"' as a key)
count = len([k for k in src.split('"id":') if k.strip()]) - 1  # -1 for the split prefix
print(f"  catalog size check: {count} 'id' fields found (expected 290 = 286 prev + 4 new)")

# ═══════════════════════════════════════════════════════════════════════════════
# 2 ─ integration_bridge.py — BL + BM stacks after BK
# ═══════════════════════════════════════════════════════════════════════════════
print("\n=== integration_bridge.py ===")

IB_ANCHOR = (
    '                      "BK-2: Unreal+Godot — UnrealCoreInfrastructureGenerator/UnrealGameplayAbilitySystemGenerator/AiEngine/CombatEngine"),\n'
    '        ],\n'
    '    },\n'
    '}\n'
    '\n'
    '\n'
    '# ---------------------------------------------------------------------------'
)

IB_REPLACE = (
    '                      "BK-2: Unreal+Godot — UnrealCoreInfrastructureGenerator/UnrealGameplayAbilitySystemGenerator/AiEngine/CombatEngine"),\n'
    '        ],\n'
    '    },\n'
    '\n'
    '    "BL": {\n'
    '        "name": "MaySkull Coding + Core System",\n'
    '        "description": "MaySkull workspace coding pipeline (23py/294KB) and core system layer (167py/1725KB) — AgentDispatcher/AgentRegistry/UserAuthManager/CodePlanner/CodeIntegrator, wired to codeskull backend and mayskull_core",\n'
    '        "layers": [2],\n'
    '        "steps": [\n'
    '            StackStep("coding_pipeline", "mayskull_coding_agents", 2,\n'
    '                      "BL-1: Coding agents — ArchitectureEnforcer/CodePlanner/CodeIntegrator/ExecutionPlan"),\n'
    '            StackStep("core_system", "mayskull_core_system", 2,\n'
    '                      "BL-2: Core system — AgentDispatcher/AgentRegistry/UserAuthManager/MaySkullRequest/MaySkullResponse"),\n'
    '        ],\n'
    '    },\n'
    '\n'
    '    "BM": {\n'
    '        "name": "MaySkull Services + PixelSynth",\n'
    '        "description": "MaySkull service layer (143py/2866KB) covering dashboard/forensics/ide/rag/intelligence + PixelSynth AI image synthesis stack (285py/4077KB) with agent authority, motion validation, and lora training",\n'
    '        "layers": [2],\n'
    '        "steps": [\n'
    '            StackStep("services_layer", "mayskull_services", 2,\n'
    '                      "BM-1: Services — AdaptiveDocumentChunker/AdvancedIntelligenceLayer/ChatRequest/PromptRequest"),\n'
    '            StackStep("pixel_synth", "mayskull_pixel_synth", 2,\n'
    '                      "BM-2: PixelSynth — AgentChainBridge/AgentAuthorityTier/MotionValidatorAgent/LoopQualityAgent"),\n'
    '        ],\n'
    '    },\n'
    '}\n'
    '\n'
    '\n'
    '# ---------------------------------------------------------------------------'
)

patch(BASE / "integration_bridge.py", IB_ANCHOR, IB_REPLACE, "stacks BL + BM")

src = (BASE / "integration_bridge.py").read_text(encoding="utf-8")
n_stacks = len(re.findall(r'^\s+"[A-Z]{1,3}":\s*\{', src, re.MULTILINE))
print(f"  stack count: {n_stacks}  (expected 65)")

# ═══════════════════════════════════════════════════════════════════════════════
# 3 ─ MODULE_REGISTRY.md
# ═══════════════════════════════════════════════════════════════════════════════
print("\n=== MODULE_REGISTRY.md ===")

reg_path = BASE / "MODULE_REGISTRY.md"

# 3a — header
patch(
    reg_path,
    "# Complete catalog of all 284 documented modules (286 catalog entries) with entry points, dependencies, and status.",
    "# Complete catalog of all 288 documented modules (290 catalog entries) with entry points, dependencies, and status.",
    "header counts → 288 documented / 290 catalog"
)
patch(
    reg_path,
    "# Generated: 2026-06-23 | Schema: BOOT.md v1.0.0 | Version: v3.20.0 | Phase 22: GameDev Engine Agents (blender/unity/unreal/godot/gamedev_system)",
    "# Generated: 2026-03-20 | Schema: BOOT.md v1.0.0 | Version: v3.21.0 | Phase 22 Group C: MaySkull Workspace (coding_agents/core_system/services/pixel_synth)",
    "header version v3.21.0"
)

# 3b — YAML blocks M-285..M-288 after M-284 block (inside existing ``` fence)
REG_YAML_ANCHOR = (
    '  cross_hooks: [gamedev_intelligence, gamedev_engines_suite, s_tier_llm_core_engine]\n'
    '```\n'
    '\n'
    '#### L21x'
)

REG_YAML_REPLACE = (
    '  cross_hooks: [gamedev_intelligence, gamedev_engines_suite, s_tier_llm_core_engine]\n'
    'M-285:\n'
    '  id: mayskull_coding_agents\n'
    '  layer: 2 | layer_4_engines\n'
    '  source: "23py/294KB — ArchitectureEnforcer/CodePlanner/CodeIntegrator/ExecutionPlan/FilePlan (codered/ prompts/ rules/)"\n'
    '  cross_hooks: [codeskull_agent_backend, mayskull_core_modules, s_tier_llm_core_engine]\n'
    'M-286:\n'
    '  id: mayskull_core_system\n'
    '  layer: 2 | layer_4_engines\n'
    '  source: "167py/1725KB — AgentDispatcher/AgentRegistry/UserAuthManager/MaySkullRequest/MaySkullResponse (routes/ skullvault/ auth/)"\n'
    '  cross_hooks: [mayskull_coding_agents, mayskull_core_modules, codeskull_agent_backend]\n'
    'M-287:\n'
    '  id: mayskull_services\n'
    '  layer: 2 | layer_4_engines\n'
    '  source: "143py/2866KB — AdaptiveDocumentChunker/AdvancedIntelligenceLayer/ChatRequest/PromptRequest (dashboard/ forensics/ ide/ rag/ intelligence/)"\n'
    '  cross_hooks: [mayskull_core_system, mayskull_core_modules, rag_system]\n'
    'M-288:\n'
    '  id: mayskull_pixel_synth\n'
    '  layer: 2 | layer_4_engines\n'
    '  source: "285py/4077KB — AgentChainBridge/AgentAuthorityTier/MotionValidatorAgent/LoopQualityAgent (engines/ pipeline/ lora/ cinematic/ retro/)"\n'
    '  cross_hooks: [visual_design_intel, blender_agent_suite, mayskull_core_system]\n'
    '```\n'
    '\n'
    '#### L21x'
)

patch(reg_path, REG_YAML_ANCHOR, REG_YAML_REPLACE, "YAML blocks M-285..M-288")

# 3c — L22x dep graph short refs line: append BL/BM short refs
patch(
    reg_path,
    "Short refs: `BLN` · `UNI` · `URG` · `GDS`\n",
    "Short refs: `BLN` · `UNI` · `URG` · `GDS`\n"
    "\n"
    "#### L22x-C — Phase 22 Group C Dependency Graph\n"
    "\n"
    "```\n"
    "[MaySkull Workspace L2]\n"
    "MCA(mayskull_coding_agents) ──► CSB(codeskull_agent_backend), MS_CORE(mayskull_core_modules)\n"
    "MCS(mayskull_core_system)   ──► MCA, MS_CORE\n"
    "MSV(mayskull_services)      ──► MCS, MS_CORE, RAG(rag_system)\n"
    "MPX(mayskull_pixel_synth)   ──► VDI(visual_design_intel), BLN(blender_agent_suite), MCS\n"
    "```\n"
    "\n"
    "Short refs: `MCA` · `MCS` · `MSV` · `MPX`\n",
    "L22x-C dep graph + short refs"
)

# 3d — lookup rows after M-284
patch(
    reg_path,
    "| M-284 | gamedev_system_core | 2 | gamedev_intelligence, gamedev_engines_suite, s_tier_llm_core_engine |\n",
    "| M-284 | gamedev_system_core | 2 | gamedev_intelligence, gamedev_engines_suite, s_tier_llm_core_engine |\n"
    "| M-285 | mayskull_coding_agents | 2 | codeskull_agent_backend, mayskull_core_modules, s_tier_llm_core_engine |\n"
    "| M-286 | mayskull_core_system | 2 | mayskull_coding_agents, mayskull_core_modules, codeskull_agent_backend |\n"
    "| M-287 | mayskull_services | 2 | mayskull_core_system, mayskull_core_modules, rag_system |\n"
    "| M-288 | mayskull_pixel_synth | 2 | visual_design_intel, blender_agent_suite, mayskull_core_system |\n",
    "lookup rows M-285..M-288"
)

# ═══════════════════════════════════════════════════════════════════════════════
# 4 ─ STACK.md
# ═══════════════════════════════════════════════════════════════════════════════
print("\n=== STACK.md ===")

stk_path = BASE / "STACK.md"

patch(
    stk_path,
    "<!-- v3.20.0 | 22-stage pipeline. 284 modules (286 catalog). 63 integration stacks. -->",
    "<!-- v3.21.0 | 22-stage pipeline. 288 modules (290 catalog). 65 integration stacks. -->",
    "header v3.21.0"
)

patch(
    stk_path,
    "| **BK** | Unity + Unreal/Godot Agent Suite | L2 | BK-1: Unity 34-sub-agent suite → BK-2: Unreal/Godot 46-subsystem stack |\n",
    "| **BK** | Unity + Unreal/Godot Agent Suite | L2 | BK-1: Unity 34-sub-agent suite → BK-2: Unreal/Godot 46-subsystem stack |\n"
    "| **BL** | MaySkull Coding + Core System | L2 | BL-1: ArchitectureEnforcer/CodePlanner/CodeIntegrator → BL-2: AgentDispatcher/AgentRegistry/UserAuthManager |\n"
    "| **BM** | MaySkull Services + PixelSynth | L2 | BM-1: AdaptiveDocumentChunker/IntelligenceLayer → BM-2: AgentChainBridge/MotionValidatorAgent/LoopQualityAgent |\n",
    "BL + BM stack rows"
)

patch(
    stk_path,
    "| GameDev Engine Agents (AME-Mined Ph22) | 4 (L22x: BLN \u00b7 UNI \u00b7 URG \u00b7 GDS) |\n",
    "| GameDev Engine Agents (AME-Mined Ph22) | 4 (L22x: BLN \u00b7 UNI \u00b7 URG \u00b7 GDS) |\n"
    "| MaySkull Workspace (AME-Mined Ph22-C) | 4 (L22x-C: MCA \u00b7 MCS \u00b7 MSV \u00b7 MPX) |\n",
    "Ph22-C layer row"
)

patch(
    stk_path,
    "| Total modules | 284 documented (286 catalog) across 33 layers, L0\u2013L17 + L7a + L2x + L3x + LS + L8x\u2013L22x |",
    "| Total modules | 288 documented (290 catalog) across 33 layers, L0\u2013L17 + L7a + L2x + L3x + LS + L8x\u2013L22x |",
    "total modules row"
)

patch(
    stk_path,
    "| Integration stacks | 63 (A\u2013BK cross-layer composites) |",
    "| Integration stacks | 65 (A\u2013BM cross-layer composites) |",
    "integration stacks row"
)

# ═══════════════════════════════════════════════════════════════════════════════
# 5 ─ Dry-run
# ═══════════════════════════════════════════════════════════════════════════════
print("\n=== Dry-run validation ===")

for mod in list(sys.modules.keys()):
    if mod in ("bootstrap", "integration_bridge"):
        del sys.modules[mod]

sys.path.insert(0, str(BASE))

try:
    import bootstrap as bs
    n = len(bs.MODULE_CATALOG)
    print(f"  MODULE_CATALOG entries: {n}  (expected 290)")
    print(f"  Last 4 keys: {list(bs.MODULE_CATALOG.keys())[-4:]}")
except Exception as e:
    print(f"  [FAIL] bootstrap: {e}"); sys.exit(1)

try:
    import integration_bridge as ib
    bridge = ib.IntegrationBridge()
    results = bridge.run_all_stacks(context={"query": "Phase 22-C dry-run"}, dry_run=True)
    total = len(results)
    passed = sum(1 for r in results.values() if r.success)
    bl = results.get("BL"); bm = results.get("BM")
    print(f"  dry-run: {passed}/{total} PASS")
    print(f"  BL: {bl.stack_name if bl else 'MISSING'} | pass={bl.success if bl else False}")
    print(f"  BM: {bm.stack_name if bm else 'MISSING'} | pass={bm.success if bm else False}")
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
# 6 ─ Update MEMORY.md
# ═══════════════════════════════════════════════════════════════════════════════
mem_path = BASE / "MEMORY.md"
mem = mem_path.read_text(encoding="utf-8")
mem = mem.replace(
    "| **Version** | v3.20.0 |",
    "| **Version** | v3.21.0 |"
).replace(
    "| **Catalog entries** | 286 (MODULE_CATALOG keys in bootstrap.py) |",
    "| **Catalog entries** | 290 (MODULE_CATALOG keys in bootstrap.py) |"
).replace(
    "| **Documented modules** | 284 (M-001..M-284, in MODULE_REGISTRY.md) |",
    "| **Documented modules** | 288 (M-001..M-288, in MODULE_REGISTRY.md) |"
).replace(
    "| **Integration stacks** | 63 (A–BK, in integration_bridge.py) |",
    "| **Integration stacks** | 65 (A–BM, in integration_bridge.py) |"
).replace(
    "| **Phases complete** | 22 (Phase 22 Group A done) |",
    "| **Phases complete** | 22 (Phase 22 Groups A+C done) |"
).replace(
    "### Group A — GameDev Engine Agents ✅ DONE (v3.20.0)",
    "### Group A — GameDev Engine Agents ✅ DONE (v3.20.0)\n\n### Group C — MaySkull Workspace ✅ DONE (v3.21.0)"
)
mem_path.write_text(mem, encoding="utf-8")
print("\n  [OK]   MEMORY.md updated to v3.21.0")

print(f"\n{'='*60}")
print(f"Phase 22 Group C — COMPLETE")
print(f"  M-285..M-288 registered")
print(f"  Stacks BL + BM added")
print(f"  Catalog: {n} entries")
print(f"  Dry-run: {passed}/{total} PASS")
print(f"  Version: v3.21.0")
print(f"{'='*60}")
