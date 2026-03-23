"""
Phase 22 Group A — GameDev Engine Agents Registration
======================================================
Registers M-281..M-284 (blender_agent_suite, unity_agent_suite,
unreal_godot_agent_suite, gamedev_system_core) into all 4 system files.
Adds stacks BJ + BK. Stamps v3.20.0.

Run: py -3.11 p22a_register.py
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
# 1 ─ bootstrap.py  (insert 4 catalog entries before MODULE_CATALOG closing })
# ═══════════════════════════════════════════════════════════════════════════════
print("=== bootstrap.py ===")

BOOT_ANCHOR = (
    '        "cross_hooks": ["gamedev_engines_suite", "visual_design_intel"],\n'
    '    },\n'
    '}\n'
    '\n'
    '\n'
    'class CognitiveStack:'
)

BOOT_REPLACE = (
    '        "cross_hooks": ["gamedev_engines_suite", "visual_design_intel"],\n'
    '    },\n'
    '\n'
    '    # ── Phase 22: GameDev Engine Agents ──────────────────────────────────────\n'
    '    "blender_agent_suite": {\n'
    '        "id": "blender_agent_suite",\n'
    '        "path": "layer_4_engines/gamedev/blender_agent/",\n'
    '        "package": "blender_agent_suite",\n'
    '        "layer_dir": "layer_4_engines",\n'
    '        "entry_classes": ["EngineType", "JobStatus", "IntentRequest", "ExportRequest",\n'
    '                          "SpriteRequest", "TerrainRequest", "DatasetRequest", "JobResponse"],\n'
    '        "layer": 2,\n'
    '        "cross_hooks": ["gamedev_intelligence", "visual_design_intel", "combat_animation_intel"],\n'
    '    },\n'
    '    "unity_agent_suite": {\n'
    '        "id": "unity_agent_suite",\n'
    '        "path": "layer_4_engines/gamedev/unity_agent/",\n'
    '        "package": "unity_agent_suite",\n'
    '        "layer_dir": "layer_4_engines",\n'
    '        "entry_classes": ["Unity6Engine", "UnityAdvancedMechanicsEngine", "Unity6AnimationGenerator",\n'
    '                          "Unity6GraphicsGenerator", "Unity6PhysicsGenerator", "Unity6RenderingGenerator",\n'
    '                          "MechanicsConfig", "MechanicsResult"],\n'
    '        "layer": 2,\n'
    '        "cross_hooks": ["gamedev_engines_suite", "gamedev_intelligence", "physics_math_intel"],\n'
    '    },\n'
    '    "unreal_godot_agent_suite": {\n'
    '        "id": "unreal_godot_agent_suite",\n'
    '        "path": "layer_4_engines/gamedev/unreal_agent/",\n'
    '        "package": "unreal_godot_agent_suite",\n'
    '        "layer_dir": "layer_4_engines",\n'
    '        "entry_classes": ["UnrealCoreInfrastructureGenerator", "UnrealGameplayAbilitySystemGenerator",\n'
    '                          "AiEngine", "CombatEngine", "AudioEngine", "CameraEngine"],\n'
    '        "layer": 2,\n'
    '        "cross_hooks": ["gamedev_engines_suite", "unity_agent_suite", "physics_math_intel"],\n'
    '    },\n'
    '    "gamedev_system_core": {\n'
    '        "id": "gamedev_system_core",\n'
    '        "path": "layer_4_engines/gamedev/gamedev_system/",\n'
    '        "package": "gamedev_system_core",\n'
    '        "layer_dir": "layer_4_engines",\n'
    '        "entry_classes": ["GameMakerImplementationEngine", "GMLScript", "GMLGenerator",\n'
    '                          "ProjectScaffolder", "ObjectPattern", "ObjectMapping",\n'
    '                          "ObjectMapper", "GmAiEngine"],\n'
    '        "layer": 2,\n'
    '        "cross_hooks": ["gamedev_intelligence", "gamedev_engines_suite", "s_tier_llm_core_engine"],\n'
    '    },\n'
    '}\n'
    '\n'
    '\n'
    'class CognitiveStack:'
)

patch(BASE / "bootstrap.py", BOOT_ANCHOR, BOOT_REPLACE, "4 catalog entries M-281..M-284")

# Verify count
src = (BASE / "bootstrap.py").read_text(encoding="utf-8")
count = src.count('"id":')
print(f"  catalog entry count: {count}  (expected 286)")

# ═══════════════════════════════════════════════════════════════════════════════
# 2 ─ integration_bridge.py  (insert BJ + BK stacks before closing })
# ═══════════════════════════════════════════════════════════════════════════════
print("\n=== integration_bridge.py ===")

IB_ANCHOR = (
    '                      "BI-1: Sprite sheet parser — PixelArtIdentitySystem/SpriteSheetMaker/AnimationEditor"),\n'
    '        ],\n'
    '    },\n'
    '}\n'
    '\n'
    '\n'
    '# ---------------------------------------------------------------------------'
)

IB_REPLACE = (
    '                      "BI-1: Sprite sheet parser — PixelArtIdentitySystem/SpriteSheetMaker/AnimationEditor"),\n'
    '        ],\n'
    '    },\n'
    '\n'
    '    "BJ": {\n'
    '        "name": "GameDev Extended Engines",\n'
    '        "description": "Extended GameDev engine layer — Blender AI pipeline (121py/2099KB) + GameDev System core (706py/4748KB) covering engines/ and intelligence/",\n'
    '        "layers": [2],\n'
    '        "steps": [\n'
    '            StackStep("blender_pipeline", "blender_agent_suite", 2,\n'
    '                      "BJ-1: Blender AI — EngineType/JobStatus/IntentRequest/ExportRequest/SpriteRequest/TerrainRequest"),\n'
    '            StackStep("gamedev_system", "gamedev_system_core", 2,\n'
    '                      "BJ-2: GameDev System — GameMakerImplementationEngine/GMLGenerator/ProjectScaffolder/GmAiEngine"),\n'
    '        ],\n'
    '    },\n'
    '\n'
    '    "BK": {\n'
    '        "name": "Unity + Unreal/Godot Agent Suite",\n'
    '        "description": "Multi-engine agent suite — Unity (285py/3679KB, 34 sub-agents) + Unreal/Godot (211py/356KB, 46 Unreal subsystems + Godot engine layer)",\n'
    '        "layers": [2],\n'
    '        "steps": [\n'
    '            StackStep("unity_suite", "unity_agent_suite", 2,\n'
    '                      "BK-1: Unity agents — Unity6Engine/UnityAdvancedMechanicsEngine/Unity6AnimationGenerator/Unity6PhysicsGenerator"),\n'
    '            StackStep("unreal_godot", "unreal_godot_agent_suite", 2,\n'
    '                      "BK-2: Unreal+Godot — UnrealCoreInfrastructureGenerator/UnrealGameplayAbilitySystemGenerator/AiEngine/CombatEngine"),\n'
    '        ],\n'
    '    },\n'
    '}\n'
    '\n'
    '\n'
    '# ---------------------------------------------------------------------------'
)

patch(BASE / "integration_bridge.py", IB_ANCHOR, IB_REPLACE, "stacks BJ + BK")

# Verify stack count
src = (BASE / "integration_bridge.py").read_text(encoding="utf-8")
n_stacks = len(re.findall(r'^\s+"[A-Z]{1,3}":\s*\{', src, re.MULTILINE))
print(f"  stack count: {n_stacks}  (expected 63)")

# ═══════════════════════════════════════════════════════════════════════════════
# 3 ─ MODULE_REGISTRY.md
# ═══════════════════════════════════════════════════════════════════════════════
print("\n=== MODULE_REGISTRY.md ===")

reg_path = BASE / "MODULE_REGISTRY.md"

# 3a ─ header: documented + catalog counts + version
patch(
    reg_path,
    "# Complete catalog of all 280 documented modules (282 catalog entries) with entry points, dependencies, and status.",
    "# Complete catalog of all 284 documented modules (286 catalog entries) with entry points, dependencies, and status.",
    "header documented/catalog counts"
)

patch(
    reg_path,
    "# Generated: 2026-03-20 | Schema: BOOT.md v1.0.0 | Version: v3.19.0 | Phase 21: Intel Suite + MaySkull Core + S-Tier LLM + Veritaxis + Old Frameworks + GameDev Extras",
    "# Generated: 2026-06-23 | Schema: BOOT.md v1.0.0 | Version: v3.20.0 | Phase 22: GameDev Engine Agents (blender/unity/unreal/godot/gamedev_system)",
    "header version v3.20.0"
)

# 3b ─ YAML blocks M-281..M-284 (inserted before ``` fence after M-280)
REG_YAML_ANCHOR = (
    '  cross_hooks: [gamedev_engines_suite, visual_design_intel]\n'
    '```\n'
    '\n'
    '#### L21x'
)

REG_YAML_REPLACE = (
    '  cross_hooks: [gamedev_engines_suite, visual_design_intel]\n'
    'M-281:\n'
    '  id: blender_agent_suite\n'
    '  layer: 2 | layer_4_engines\n'
    '  source: "121py/2099KB — EngineType/JobStatus/IntentRequest/ExportRequest/SpriteRequest/TerrainRequest"\n'
    '  cross_hooks: [gamedev_intelligence, visual_design_intel, combat_animation_intel]\n'
    'M-282:\n'
    '  id: unity_agent_suite\n'
    '  layer: 2 | layer_4_engines\n'
    '  source: "285py/3679KB — Unity6Engine/UnityAdvancedMechanicsEngine/Unity6AnimationGenerator/Unity6PhysicsGenerator (34 sub-agents)"\n'
    '  cross_hooks: [gamedev_engines_suite, gamedev_intelligence, physics_math_intel]\n'
    'M-283:\n'
    '  id: unreal_godot_agent_suite\n'
    '  layer: 2 | layer_4_engines\n'
    '  source: "211py/356KB — UnrealCoreInfrastructureGenerator/UnrealGameplayAbilitySystemGenerator/AiEngine/CombatEngine (46 Unreal + Godot)"\n'
    '  cross_hooks: [gamedev_engines_suite, unity_agent_suite, physics_math_intel]\n'
    'M-284:\n'
    '  id: gamedev_system_core\n'
    '  layer: 2 | layer_4_engines\n'
    '  source: "706py/4748KB — GameMakerImplementationEngine/GMLGenerator/ProjectScaffolder/GmAiEngine (engines/ + intelligence/)"\n'
    '  cross_hooks: [gamedev_intelligence, gamedev_engines_suite, s_tier_llm_core_engine]\n'
    '```\n'
    '\n'
    '#### L21x'
)

patch(reg_path, REG_YAML_ANCHOR, REG_YAML_REPLACE, "YAML blocks M-281..M-284")

# 3c ─ L22x dep graph (insert after L21x short-refs line, before M-259 lookup row)
REG_L22X_ANCHOR = (
    'Short refs: `CAI` `RPI` `CSI` `GDI` `PMI` `VDI` | `MS_CORE` `MS_SCR` | `ST_ENG` `ST_AGV` `ST_MEM` `ST_CIV` | `FW_INT` `XCOD` | `VX_AGT` `VX_INT` `VX_RAG` | `OF_DOS` `OF_LGI` `OF_AGT` `OF_COG` | `SPRT`\n'
    '\n'
    '| M-259 |'
)

REG_L22X_REPLACE = (
    'Short refs: `CAI` `RPI` `CSI` `GDI` `PMI` `VDI` | `MS_CORE` `MS_SCR` | `ST_ENG` `ST_AGV` `ST_MEM` `ST_CIV` | `FW_INT` `XCOD` | `VX_AGT` `VX_INT` `VX_RAG` | `OF_DOS` `OF_LGI` `OF_AGT` `OF_COG` | `SPRT`\n'
    '\n'
    '#### L22x — Phase 22 Dependency Graph\n'
    '\n'
    '```\n'
    '[GameDev Engine Layer L2]\n'
    'BLN(blender_agent_suite)    ──► VDI(visual_design_intel), CAI(combat_animation_intel)\n'
    'UNI(unity_agent_suite)      ──► GDE(gamedev_engines_suite), PMI(physics_math_intel)\n'
    'URG(unreal_godot_suite)     ──► GDE, UNI(unity_agent_suite)\n'
    'GDS(gamedev_system_core)    ──► GDI(gamedev_intelligence), GDE, STE(s_tier_llm_core_engine)\n'
    '```\n'
    '\n'
    'Short refs: `BLN` · `UNI` · `URG` · `GDS`\n'
    '\n'
    '| M-259 |'
)

patch(reg_path, REG_L22X_ANCHOR, REG_L22X_REPLACE, "L22x dep graph")

# 3d ─ lookup rows M-281..M-284 (after M-280 row)
REG_LOOKUP_ANCHOR = (
    '| M-280 | sprite_sheet_parser | 2 | gamedev_engines_suite, visual_design_intel |\n'
)

REG_LOOKUP_REPLACE = (
    '| M-280 | sprite_sheet_parser | 2 | gamedev_engines_suite, visual_design_intel |\n'
    '| M-281 | blender_agent_suite | 2 | gamedev_intelligence, visual_design_intel, combat_animation_intel |\n'
    '| M-282 | unity_agent_suite | 2 | gamedev_engines_suite, gamedev_intelligence, physics_math_intel |\n'
    '| M-283 | unreal_godot_agent_suite | 2 | gamedev_engines_suite, unity_agent_suite, physics_math_intel |\n'
    '| M-284 | gamedev_system_core | 2 | gamedev_intelligence, gamedev_engines_suite, s_tier_llm_core_engine |\n'
)

patch(reg_path, REG_LOOKUP_ANCHOR, REG_LOOKUP_REPLACE, "lookup rows M-281..M-284")

# ═══════════════════════════════════════════════════════════════════════════════
# 4 ─ STACK.md
# ═══════════════════════════════════════════════════════════════════════════════
print("\n=== STACK.md ===")

stk_path = BASE / "STACK.md"

# 4a ─ header line update
patch(
    stk_path,
    "<!-- v3.19.0 | 21-stage pipeline. 280 modules (282 catalog). 61 integration stacks. -->",
    "<!-- v3.20.0 | 22-stage pipeline. 284 modules (286 catalog). 63 integration stacks. -->",
    "header v3.20.0"
)

# 4b ─ BJ + BK stack table rows after BI
STK_ROW_ANCHOR = (
    '| **BI** | Sprite Sheet Parser | L2 | BI-1: pixel art identity/SpriteSheetMaker/AnimationEditor |\n'
)

STK_ROW_REPLACE = (
    '| **BI** | Sprite Sheet Parser | L2 | BI-1: pixel art identity/SpriteSheetMaker/AnimationEditor |\n'
    '| **BJ** | GameDev Extended Engines | L2 | BJ-1: Blender AI pipeline → BJ-2: GameDev System core (engines/intelligence) |\n'
    '| **BK** | Unity + Unreal/Godot Agent Suite | L2 | BK-1: Unity 34-sub-agent suite → BK-2: Unreal/Godot 46-subsystem stack |\n'
)

patch(stk_path, STK_ROW_ANCHOR, STK_ROW_REPLACE, "BJ + BK stack rows")

# 4c ─ Ph22 layer row after Ph21
STK_PH21_ANCHOR = (
    '| Intel Suite + MaySkull Core + S-Tier LLM + Veritaxis + Old Frameworks + GameDev Extras (AME-Mined Ph21) | 22 (L21x: CAI \u00b7 RPI \u00b7 CSI \u00b7 GDI \u00b7 PMI \u00b7 VDI \u00b7 MSC \u00b7 MSS \u00b7 STE \u00b7 STG \u00b7 STM \u00b7 STC \u00b7 FWI \u00b7 XCD \u00b7 VXA \u00b7 VXI \u00b7 VXR \u00b7 OFD \u00b7 OFL \u00b7 OFA \u00b7 OFC \u00b7 SPRT) |\n'
)

STK_PH21_REPLACE = (
    '| Intel Suite + MaySkull Core + S-Tier LLM + Veritaxis + Old Frameworks + GameDev Extras (AME-Mined Ph21) | 22 (L21x: CAI \u00b7 RPI \u00b7 CSI \u00b7 GDI \u00b7 PMI \u00b7 VDI \u00b7 MSC \u00b7 MSS \u00b7 STE \u00b7 STG \u00b7 STM \u00b7 STC \u00b7 FWI \u00b7 XCD \u00b7 VXA \u00b7 VXI \u00b7 VXR \u00b7 OFD \u00b7 OFL \u00b7 OFA \u00b7 OFC \u00b7 SPRT) |\n'
    '| GameDev Engine Agents (AME-Mined Ph22) | 4 (L22x: BLN \u00b7 UNI \u00b7 URG \u00b7 GDS) |\n'
)

patch(stk_path, STK_PH21_ANCHOR, STK_PH21_REPLACE, "Ph22 layer row")

# 4d ─ total modules row
patch(
    stk_path,
    "| Total modules | 280 documented (282 catalog) across 32 layers, L0\u2013L17 + L7a + L2x + L3x + LS + L8x\u2013L21x |",
    "| Total modules | 284 documented (286 catalog) across 33 layers, L0\u2013L17 + L7a + L2x + L3x + LS + L8x\u2013L22x |",
    "total modules row"
)

# 4e ─ integration stacks row
patch(
    stk_path,
    "| Integration stacks | 61 (A\u2013BI cross-layer composites) |",
    "| Integration stacks | 63 (A\u2013BK cross-layer composites) |",
    "integration stacks row"
)

# ═══════════════════════════════════════════════════════════════════════════════
# 5 ─ Dry-run validation
# ═══════════════════════════════════════════════════════════════════════════════
print("\n=== Dry-run validation ===")

import sys
sys.path.insert(0, str(BASE))

# Re-import fresh
import importlib
for mod in list(sys.modules.keys()):
    if mod in ("bootstrap", "integration_bridge"):
        del sys.modules[mod]

try:
    import bootstrap as bs
    catalog_len = len(bs.MODULE_CATALOG)
    print(f"  bootstrap.MODULE_CATALOG entries: {catalog_len}  (expected 286)")
except Exception as e:
    print(f"  [FAIL] bootstrap import: {e}")
    sys.exit(1)

try:
    import integration_bridge as ib
    bridge = ib.IntegrationBridge()
    results = bridge.run_all_stacks(context={"query": "Phase 22 dry-run"}, dry_run=True)
    total = len(results)
    passed = sum(1 for r in results.values() if r.success)
    print(f"  dry-run: {passed}/{total} PASS")
    if passed != total:
        for sid, r in results.items():
            if not r.success:
                print(f"    FAIL stack {sid}: {r.errors}")
        sys.exit(1)
except Exception as e:
    print(f"  [FAIL] dry-run: {e}")
    import traceback; traceback.print_exc()
    sys.exit(1)

print(f"\n{'='*60}")
print(f"Phase 22 Group A — COMPLETE")
print(f"  M-281..M-284 registered")
print(f"  Stacks BJ + BK added")
print(f"  Catalog: {catalog_len} entries")
print(f"  Dry-run: {passed}/{total} PASS")
print(f"  Version: v3.20.0")
print(f"{'='*60}")
