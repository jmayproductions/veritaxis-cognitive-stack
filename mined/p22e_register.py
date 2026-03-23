"""
Phase 22 Group E — Extracted Libs Registration
===============================================
Registers M-293..M-296:
  M-293  extracted_llava        — LLaVA-main/
  M-294  extracted_n8n          — n8n-master/
  M-295  extracted_continue     — continue-main/
  M-296  extracted_claude_code  — claude-code-main/

Adds stacks BP + BQ. Stamps v3.23.0.
DEFERRED: langchain-master, haystack-main (too massive)
SKIPPED: lmstudio, langgraph, chroma, open-webui, sentence-transformers (large tier)

Run: py -3.11 p22e_register.py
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
    '        "cross_hooks": ["old_frameworks_cognition", "old_frameworks_agent_stack", "living_docs"],\n'
    '    },\n'
    '}\n'
    '\n'
    '\n'
    'class CognitiveStack:'
)

BOOT_REPLACE = (
    '        "cross_hooks": ["old_frameworks_cognition", "old_frameworks_agent_stack", "living_docs"],\n'
    '    },\n'
    '\n'
    '    # ── Phase 22 Group E: Extracted Reference Libraries ──────────────────────\n'
    '    "extracted_llava": {\n'
    '        "id": "extracted_llava",\n'
    '        "path": "layer_4_engines/extracted/LLaVA-main/",\n'
    '        "package": "extracted_llava",\n'
    '        "layer_dir": "layer_4_engines",\n'
    '        "entry_classes": ["SeparatorStyle", "Conversation", "EvalAIAnswerProcessor",\n'
    '                          "TextVQAAccuracyEvaluator", "STVQAAccuracyEvaluator",\n'
    '                          "STVQAANLSEvaluator", "LlavaConfig", "LlavaLlamaModel",\n'
    '                          "LlavaLlamaForCausalLM", "CustomDataset"],\n'
    '        "layer": 1,\n'
    '        "cross_hooks": ["mayskull_multimodal_core", "visual_design_intel", "s_tier_llm_core_engine"],\n'
    '    },\n'
    '    "extracted_n8n": {\n'
    '        "id": "extracted_n8n",\n'
    '        "path": "layer_4_engines/extracted/n8n-master/",\n'
    '        "package": "extracted_n8n",\n'
    '        "layer_dir": "layer_4_engines",\n'
    '        "entry_classes": ["HealthCheckConfig", "SecurityConfig", "SentryConfig",\n'
    '                          "TaskRunnerConfig", "ConfigurationError", "InvalidPipeMsgContentError",\n'
    '                          "SecurityViolationError", "TaskCancelledError", "TaskKilledError"],\n'
    '        "layer": 2,\n'
    '        "cross_hooks": ["workflow_orchestration", "old_frameworks_agent_stack", "itt_engine"],\n'
    '    },\n'
    '    "extracted_continue": {\n'
    '        "id": "extracted_continue",\n'
    '        "path": "layer_5_platforms/extracted/continue-main/",\n'
    '        "package": "extracted_continue",\n'
    '        "layer_dir": "layer_5_platforms",\n'
    '        "entry_classes": ["Item", "RandomBody", "DefaultApi", "ApiClient",\n'
    '                          "ApiResponse", "HostSettingVariable", "HostSetting",\n'
    '                          "Configuration", "OpenApiException", "ApiTypeError"],\n'
    '        "layer": 2,\n'
    '        "cross_hooks": ["vscode_mayskull_bridge", "codeskull_agent_backend", "mayskull_core"],\n'
    '    },\n'
    '    "extracted_claude_code": {\n'
    '        "id": "extracted_claude_code",\n'
    '        "path": "layer_5_platforms/extracted/claude-code-main/",\n'
    '        "package": "extracted_claude_code",\n'
    '        "layer_dir": "layer_5_platforms",\n'
    '        "entry_classes": ["Condition", "Rule", "RuleEngine"],\n'
    '        "layer": 2,\n'
    '        "cross_hooks": ["vscode_mayskull_bridge", "codeskull_agent_backend", "s_tier_agents_governance"],\n'
    '    },\n'
    '}\n'
    '\n'
    '\n'
    'class CognitiveStack:'
)

patch(BASE / "bootstrap.py", BOOT_ANCHOR, BOOT_REPLACE, "4 catalog entries M-293..M-296")

src = (BASE / "bootstrap.py").read_text(encoding="utf-8")
sys.path.insert(0, str(BASE))
for m in list(sys.modules): 
    if m in ("bootstrap", "integration_bridge"): del sys.modules[m]
import bootstrap as bs
print(f"  MODULE_CATALOG entries: {len(bs.MODULE_CATALOG)}  (expected 298)")

# ═══════════════════════════════════════════════════════════════════════════════
# 2 ─ integration_bridge.py — BP + BQ stacks after BO
# ═══════════════════════════════════════════════════════════════════════════════
print("\n=== integration_bridge.py ===")

IB_ANCHOR = (
    '                      "BO-2: Toolchain — LiveDocumentationEngine/DecisionTracker/SystemDocumentation/AnomalyType"),\n'
    '        ],\n'
    '    },\n'
    '}\n'
    '\n'
    '\n'
    '# ---------------------------------------------------------------------------'
)

IB_REPLACE = (
    '                      "BO-2: Toolchain — LiveDocumentationEngine/DecisionTracker/SystemDocumentation/AnomalyType"),\n'
    '        ],\n'
    '    },\n'
    '\n'
    '    "BP": {\n'
    '        "name": "Extracted Reference Engines (LLaVA + n8n)",\n'
    '        "description": "LLaVA multimodal vision-language reference (58py/292KB) + n8n workflow automation reference (52py/157KB)",\n'
    '        "layers": [1, 2],\n'
    '        "steps": [\n'
    '            StackStep("llava", "extracted_llava", 1,\n'
    '                      "BP-1: LLaVA — SeparatorStyle/Conversation/LlavaConfig/LlavaLlamaForCausalLM"),\n'
    '            StackStep("n8n", "extracted_n8n", 2,\n'
    '                      "BP-2: n8n workflow — HealthCheckConfig/SecurityConfig/TaskRunnerConfig/ConfigurationError"),\n'
    '        ],\n'
    '    },\n'
    '\n'
    '    "BQ": {\n'
    '        "name": "Extracted IDE References (Continue + Claude Code)",\n'
    '        "description": "Continue VS Code AI assistant reference (51py/243KB) + Claude Code reference impl (24py/78KB)",\n'
    '        "layers": [2],\n'
    '        "steps": [\n'
    '            StackStep("continue", "extracted_continue", 2,\n'
    '                      "BQ-1: Continue — DefaultApi/ApiClient/Configuration/HostSetting"),\n'
    '            StackStep("claude_code", "extracted_claude_code", 2,\n'
    '                      "BQ-2: Claude Code — Condition/Rule/RuleEngine"),\n'
    '        ],\n'
    '    },\n'
    '}\n'
    '\n'
    '\n'
    '# ---------------------------------------------------------------------------'
)

patch(BASE / "integration_bridge.py", IB_ANCHOR, IB_REPLACE, "stacks BP + BQ")

src = (BASE / "integration_bridge.py").read_text(encoding="utf-8")
n_stacks = len(re.findall(r'^\s+"[A-Z]{1,3}":\s*\{', src, re.MULTILINE))
print(f"  stack count: {n_stacks}  (expected 69)")

# ═══════════════════════════════════════════════════════════════════════════════
# 3 ─ MODULE_REGISTRY.md
# ═══════════════════════════════════════════════════════════════════════════════
print("\n=== MODULE_REGISTRY.md ===")

reg_path = BASE / "MODULE_REGISTRY.md"

patch(
    reg_path,
    "# Complete catalog of all 292 documented modules (294 catalog entries) with entry points, dependencies, and status.",
    "# Complete catalog of all 296 documented modules (298 catalog entries) with entry points, dependencies, and status.",
    "header counts → 296 documented / 298 catalog"
)
patch(
    reg_path,
    "# Generated: 2026-03-20 | Schema: BOOT.md v1.0.0 | Version: v3.22.0 | Phase 22 Group B: Old Frameworks new-only (scaffold/llm_logic/agent_extras/toolchain)",
    "# Generated: 2026-03-20 | Schema: BOOT.md v1.0.0 | Version: v3.23.0 | Phase 22 Group E: Extracted reference libraries (LLaVA/n8n/continue/claude-code)",
    "header version v3.23.0"
)

# YAML blocks
REG_YAML_ANCHOR = (
    '  cross_hooks: [old_frameworks_cognition, old_frameworks_agent_stack, living_docs]\n'
    '```\n'
    '\n'
    '#### L21x'
)

REG_YAML_REPLACE = (
    '  cross_hooks: [old_frameworks_cognition, old_frameworks_agent_stack, living_docs]\n'
    'M-293:\n'
    '  id: extracted_llava\n'
    '  layer: 1 | layer_4_engines\n'
    '  source: "58py/292KB — LLaVA multimodal vision-language model (SeparatorStyle/Conversation/LlavaConfig/LlavaLlamaForCausalLM)"\n'
    '  cross_hooks: [mayskull_multimodal_core, visual_design_intel, s_tier_llm_core_engine]\n'
    'M-294:\n'
    '  id: extracted_n8n\n'
    '  layer: 2 | layer_4_engines\n'
    '  source: "52py/157KB — n8n workflow automation reference (HealthCheckConfig/SecurityConfig/TaskRunnerConfig/ConfigurationError)"\n'
    '  cross_hooks: [workflow_orchestration, old_frameworks_agent_stack, itt_engine]\n'
    'M-295:\n'
    '  id: extracted_continue\n'
    '  layer: 2 | layer_5_platforms\n'
    '  source: "51py/243KB — Continue VS Code AI assistant reference (DefaultApi/ApiClient/Configuration/HostSetting)"\n'
    '  cross_hooks: [vscode_mayskull_bridge, codeskull_agent_backend, mayskull_core]\n'
    'M-296:\n'
    '  id: extracted_claude_code\n'
    '  layer: 2 | layer_5_platforms\n'
    '  source: "24py/78KB — Claude Code reference implementation (Condition/Rule/RuleEngine)"\n'
    '  cross_hooks: [vscode_mayskull_bridge, codeskull_agent_backend, s_tier_agents_governance]\n'
    '```\n'
    '\n'
    '#### L21x'
)

patch(reg_path, REG_YAML_ANCHOR, REG_YAML_REPLACE, "YAML blocks M-293..M-296")

# L22x-E dep graph
patch(
    reg_path,
    "Short refs: `SCF` · `LML` · `AGX` · `TCH`\n",
    "Short refs: `SCF` · `LML` · `AGX` · `TCH`\n"
    "\n"
    "#### L22x-E — Phase 22 Group E Dependency Graph\n"
    "\n"
    "```\n"
    "[Extracted Reference Libraries L1→L2]\n"
    "LLV(extracted_llava)         ──► MMC(mayskull_multimodal_core), VDI(visual_design_intel), STE(s_tier_llm_core_engine)\n"
    "N8N(extracted_n8n)           ──► WFO(workflow_orchestration), OF_AGT(old_frameworks_agent_stack), ITT(itt_engine)\n"
    "CTN(extracted_continue)      ──► VSB(vscode_mayskull_bridge), CAB(codeskull_agent_backend), MC(mayskull_core)\n"
    "CCD(extracted_claude_code)   ──► VSB, CAB, SAG(s_tier_agents_governance)\n"
    "```\n"
    "\n"
    "Short refs: `LLV` · `N8N` · `CTN` · `CCD`\n",
    "L22x-E dep graph + short refs"
)

# lookup rows
patch(
    reg_path,
    "| M-292 | old_frameworks_toolchain | 2 | old_frameworks_cognition, old_frameworks_agent_stack, living_docs |\n",
    "| M-292 | old_frameworks_toolchain | 2 | old_frameworks_cognition, old_frameworks_agent_stack, living_docs |\n"
    "| M-293 | extracted_llava | 1 | mayskull_multimodal_core, visual_design_intel, s_tier_llm_core_engine |\n"
    "| M-294 | extracted_n8n | 2 | workflow_orchestration, old_frameworks_agent_stack, itt_engine |\n"
    "| M-295 | extracted_continue | 2 | vscode_mayskull_bridge, codeskull_agent_backend, mayskull_core |\n"
    "| M-296 | extracted_claude_code | 2 | vscode_mayskull_bridge, codeskull_agent_backend, s_tier_agents_governance |\n",
    "lookup rows M-293..M-296"
)

# ═══════════════════════════════════════════════════════════════════════════════
# 4 ─ STACK.md
# ═══════════════════════════════════════════════════════════════════════════════
print("\n=== STACK.md ===")

stk_path = BASE / "STACK.md"

patch(
    stk_path,
    "<!-- v3.22.0 | 22-stage pipeline. 292 modules (294 catalog). 67 integration stacks. -->",
    "<!-- v3.23.0 | 22-stage pipeline. 296 modules (298 catalog). 69 integration stacks. -->",
    "header v3.23.0"
)

patch(
    stk_path,
    "| **BO** | Old Frameworks Agent Extras + Toolchain | L2 | BO-1: AgentRoleBoundary/EscalationRule/ModelTier → BO-2: LiveDocumentationEngine/DecisionTracker |\n",
    "| **BO** | Old Frameworks Agent Extras + Toolchain | L2 | BO-1: AgentRoleBoundary/EscalationRule/ModelTier → BO-2: LiveDocumentationEngine/DecisionTracker |\n"
    "| **BP** | Extracted Reference Engines (LLaVA + n8n) | L1-L2 | BP-1: LLaVA vision-language model → BP-2: n8n workflow automation |\n"
    "| **BQ** | Extracted IDE References (Continue + Claude) | L2 | BQ-1: Continue VS Code assistant → BQ-2: Claude Code reference impl |\n",
    "BP + BQ stack rows"
)

patch(
    stk_path,
    "| Old Frameworks New-Only (AME-Mined Ph22-B) | 4 (L22x-B: SCF · LML · AGX · TCH) |\n",
    "| Old Frameworks New-Only (AME-Mined Ph22-B) | 4 (L22x-B: SCF · LML · AGX · TCH) |\n"
    "| Extracted Reference Libs (AME-Mined Ph22-E) | 4 (L22x-E: LLV · N8N · CTN · CCD) |\n",
    "Ph22-E layer row"
)

patch(
    stk_path,
    "| Total modules | 292 documented (294 catalog) across 33 layers, L0–L17 + L7a + L2x + L3x + LS + L8x–L22x |",
    "| Total modules | 296 documented (298 catalog) across 33 layers, L0–L17 + L7a + L2x + L3x + LS + L8x–L22x |",
    "total modules row"
)

patch(
    stk_path,
    "| Integration stacks | 67 (A–BO cross-layer composites) |",
    "| Integration stacks | 69 (A–BQ cross-layer composites) |",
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
    print(f"  MODULE_CATALOG entries: {n}  (expected 298)")
    print(f"  Last 4 keys: {list(bs2.MODULE_CATALOG.keys())[-4:]}")
except Exception as e:
    print(f"  [FAIL] bootstrap: {e}"); sys.exit(1)

try:
    import integration_bridge as ib
    bridge = ib.IntegrationBridge()
    results = bridge.run_all_stacks(context={"query": "Phase 22-E dry-run"}, dry_run=True)
    total = len(results)
    passed = sum(1 for r in results.values() if r.success)
    bp = results.get("BP"); bq = results.get("BQ")
    print(f"  dry-run: {passed}/{total} PASS")
    print(f"  BP: {bp.stack_name if bp else 'MISSING'} | pass={bp.success if bp else False}")
    print(f"  BQ: {bq.stack_name if bq else 'MISSING'} | pass={bq.success if bq else False}")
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
mem = mem.replace("| **Version** | v3.22.0 |", "| **Version** | v3.23.0 |")
mem = mem.replace("| **Catalog entries** | 294 (MODULE_CATALOG keys in bootstrap.py) |",
                  "| **Catalog entries** | 298 (MODULE_CATALOG keys in bootstrap.py) |")
mem = mem.replace("| **Documented modules** | 292 (M-001..M-292, in MODULE_REGISTRY.md) |",
                  "| **Documented modules** | 296 (M-001..M-296, in MODULE_REGISTRY.md) |")
mem = mem.replace("| **Integration stacks** | 67 (A–BO, in integration_bridge.py) |",
                  "| **Integration stacks** | 69 (A–BQ, in integration_bridge.py) |")
mem = mem.replace("| **Phases complete** | 22 (Phase 22 Groups A+B+C done) |",
                  "| **Phases complete** | 22 (Phase 22 Groups A+B+C+E done) |")
mem = mem.replace(
    "### Group E — Extracted Mega-Libs",
    "### Group E — Extracted Reference Libraries ✅ DONE (v3.23.0)\n"
    "Registered: M-293 extracted_llava, M-294 extracted_n8n, "
    "M-295 extracted_continue, M-296 extracted_claude_code → stacks BP + BQ\n"
    "Deferred: langchain-master (2413py), haystack-main (530py)\n"
    "Skipped (large tier): lmstudio, langgraph, chroma, open-webui, sentence-transformers\n\n"
    "### Group E — Extracted Mega-Libs (original notes)"
)
mem_path.write_text(mem, encoding="utf-8")
print("  [OK]   MEMORY.md updated to v3.23.0")

print(f"\n{'='*60}")
print(f"Phase 22 Group E — COMPLETE")
print(f"  M-293..M-296 registered")
print(f"  Stacks BP + BQ added")
print(f"  Catalog: {n} entries")
print(f"  Dry-run: {passed}/{total} PASS")
print(f"  Version: v3.23.0")
print(f"{'='*60}")
