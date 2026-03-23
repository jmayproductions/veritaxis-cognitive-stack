"""
Phase 28 Mining Script — S_TIER_LLM_CORE + gamedev + integrations + xcoder + telemetry
Model-agnostic inference layer modules: provider gateways, adapters, orchestration,
agent civilization systems, governance OS, self-evolution, distributed intelligence.
"""
import os, shutil

TARGET = r'S:\Stack Template\module_bench\thinking_module\thinking_types\layer_2_intelligence'
STIER   = r'S:\Stack Template\frameworks\S_TIER_LLM_CORE'
INTEG   = r'S:\Stack Template\frameworks\integrations'
XCODER  = r'S:\Stack Template\frameworks\xcoder'
STS     = r'S:\Stack Template\frameworks\system_telemetry_standard_sts001'
GAMEDEV = r'S:\Stack Template\gamedev'
RESULT  = r'S:\Stack Template\module_bench\thinking_module\thinking_types\phase28_result.txt'

results = []
def log(msg): results.append(msg); print(msg)

def ensure_init(path):
    os.makedirs(path, exist_ok=True)
    init = os.path.join(path, '__init__.py')
    if not os.path.exists(init):
        open(init, 'w').close()

def copy_flat(src, dst, exts=('.py', '.md', '.yaml', '.json')):
    """Copy matching files from src root only."""
    n = 0
    if not os.path.isdir(src): return 0
    for f in os.listdir(src):
        if not any(f.endswith(e) for e in exts): continue
        if f.startswith('__') or len(f) > 180: continue
        try:
            shutil.copy2(os.path.join(src, f), os.path.join(dst, f)); n += 1
        except: pass
    return n

def copy_recursive(src, dst, exts=('.py', '.md', '.yaml', '.json'), max_depth=3):
    """Recursively copy, prefixing subdir names to avoid collisions."""
    n = 0
    if not os.path.isdir(src): return 0
    for root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if not d.startswith(('.', '__')) and d != '__pycache__']
        rel = os.path.relpath(root, src)
        depth = 0 if rel == '.' else rel.count(os.sep) + 1
        if depth > max_depth: continue
        for f in files:
            if not any(f.endswith(e) for e in exts): continue
            if len(f) > 180: continue
            prefix = '' if rel == '.' else rel.replace(os.sep, '_').replace(' ', '_') + '__'
            dst_name = prefix + f
            if len(dst_name) > 200: continue
            try:
                shutil.copy2(os.path.join(root, f), os.path.join(dst, dst_name)); n += 1
            except Exception as e:
                log(f"  WARN {dst_name}: {e}")
    return n

def mine(mod_name, src, mode='recursive', max_depth=3):
    dst = os.path.join(TARGET, mod_name)
    ensure_init(dst)
    if mode == 'flat':
        n = copy_flat(src, dst)
    else:
        n = copy_recursive(src, dst, max_depth=max_depth)
    log(f"  {mod_name}: {n} files  [src: {src}]")
    return n

# ═══════════════════════════════════════════════════════════════════════════════
# BATCH 1: S_TIER special civilizational systems (model-agnostic meta-layers)
# ═══════════════════════════════════════════════════════════════════════════════
log("=== BATCH 1: S-Tier Civilizational Systems ===")

mine("stier_agent_civilization",   os.path.join(STIER, 'S_TIER_AGENT_CIVILIZATION'))
mine("stier_ai_governance",        os.path.join(STIER, 'S_TIER_AI_GOVERNANCE_CORE'))
mine("stier_deterministic_core",   os.path.join(STIER, 'S_TIER_DETERMINISTIC_CORE'))
mine("stier_distributed_intel",    os.path.join(STIER, 'S_TIER_DISTRIBUTED_INTELLIGENCE'))
mine("stier_self_evolution",       os.path.join(STIER, 'S_TIER_SELF_EVOLUTION'))
mine("stier_intelligence_testbed", os.path.join(STIER, 'S_TIER_INTELLIGENCE_TESTBED'))

# ═══════════════════════════════════════════════════════════════════════════════
# BATCH 2: S_TIER core runtime modules (sit directly on top of any LLM)
# ═══════════════════════════════════════════════════════════════════════════════
log("=== BATCH 2: S-Tier Core Runtime Modules ===")

mine("stier_governance_os",      os.path.join(STIER, 'governance'))
mine("stier_orchestration",      os.path.join(STIER, 'orchestration'), mode='flat')
mine("stier_reliability",        os.path.join(STIER, 'reliability'), mode='flat')
mine("stier_safety",             os.path.join(STIER, 'safety'), mode='flat')
mine("stier_memory",             os.path.join(STIER, 'memory'))
mine("stier_providers",          os.path.join(STIER, 'providers'), mode='flat')
mine("stier_agents_runtime",     os.path.join(STIER, 'agents'))
mine("stier_confidence",         os.path.join(STIER, 'confidence'))
mine("stier_economics",          os.path.join(STIER, 'economics'))
mine("stier_security",           os.path.join(STIER, 'security'))
mine("stier_observability",      os.path.join(STIER, 'observability'))
mine("stier_metrics",            os.path.join(STIER, 'metrics'))
mine("stier_registries",         os.path.join(STIER, 'registries'))
mine("stier_rag",                os.path.join(STIER, 'rag'))
mine("stier_tools",              os.path.join(STIER, 'tools'))
mine("stier_identity",           os.path.join(STIER, 'identity'))
mine("stier_enterprise",         os.path.join(STIER, 'enterprise'))
mine("stier_langchain_compat",   os.path.join(STIER, 'langchain_compat'))
mine("stier_adapters",           os.path.join(STIER, 'adapters'))
mine("stier_api",                os.path.join(STIER, 'api'), mode='flat')
mine("stier_hardening",          os.path.join(STIER, 'hardening'))
mine("stier_plugins",            os.path.join(STIER, 'plugins'))
mine("stier_profiling",          os.path.join(STIER, 'profiling'))

# ═══════════════════════════════════════════════════════════════════════════════
# BATCH 3: inference_adapters — frameworks/integrations/ (22 model adapters)
# ═══════════════════════════════════════════════════════════════════════════════
log("=== BATCH 3: Inference Adapters ===")
mine("inference_adapters", INTEG, mode='flat')

# ═══════════════════════════════════════════════════════════════════════════════
# BATCH 4: xcoder agent system
# ═══════════════════════════════════════════════════════════════════════════════
log("=== BATCH 4: XCoder Agent System ===")
mine("xcoder_agent", XCODER, mode='flat')

# ═══════════════════════════════════════════════════════════════════════════════
# BATCH 5: telemetry_standard — STS-001 event taxonomy
# ═══════════════════════════════════════════════════════════════════════════════
log("=== BATCH 5: Telemetry Standard STS-001 ===")
mine("telemetry_standard", STS)

# ═══════════════════════════════════════════════════════════════════════════════
# BATCH 6: gamedev agents (model-agnostic game intelligence layer)
# ═══════════════════════════════════════════════════════════════════════════════
log("=== BATCH 6: Gamedev Agent Systems ===")
mine("blender_agent",            os.path.join(GAMEDEV, 'blender_agent'), max_depth=2)
mine("gamemaker_agent",          os.path.join(GAMEDEV, 'gamemaker_agent'), max_depth=2)
mine("godot_agent",              os.path.join(GAMEDEV, 'godot_agent'), max_depth=2)
mine("unity_agent",              os.path.join(GAMEDEV, 'unity_agent'), max_depth=2)
mine("unreal_agent",             os.path.join(GAMEDEV, 'unreal_agent'), max_depth=2)
mine("game_design_intelligence", os.path.join(GAMEDEV, 'game_design_intelligence'), max_depth=2)
mine("sprite_sheet_parser",      os.path.join(GAMEDEV, 'sprite_sheet_parser'), max_depth=2)
mine("content_sanitization_mi",  os.path.join(GAMEDEV, 'content_sanitization_motion_intelligence'), max_depth=2)

# ═══════════════════════════════════════════════════════════════════════════════
# Count results
# ═══════════════════════════════════════════════════════════════════════════════
log("\n=== VERIFICATION ===")
phase28_mods = [
    "stier_agent_civilization", "stier_ai_governance", "stier_deterministic_core",
    "stier_distributed_intel", "stier_self_evolution", "stier_intelligence_testbed",
    "stier_governance_os", "stier_orchestration", "stier_reliability", "stier_safety",
    "stier_memory", "stier_providers", "stier_agents_runtime", "stier_confidence",
    "stier_economics", "stier_security", "stier_observability", "stier_metrics",
    "stier_registries", "stier_rag", "stier_tools", "stier_identity", "stier_enterprise",
    "stier_langchain_compat", "stier_adapters", "stier_api", "stier_hardening",
    "stier_plugins", "stier_profiling", "inference_adapters", "xcoder_agent",
    "telemetry_standard", "blender_agent", "gamemaker_agent", "godot_agent",
    "unity_agent", "unreal_agent", "game_design_intelligence", "sprite_sheet_parser",
    "content_sanitization_mi"
]
total_files = 0
exist_count = 0
for m in phase28_mods:
    p = os.path.join(TARGET, m)
    if os.path.isdir(p):
        files = [f for f in os.listdir(p) if not f.startswith('__') and not f.endswith('.pyc')]
        total_files += len(files)
        exist_count += 1
        log(f"  {m}: {len(files)} files")

log(f"\nTOTAL: {exist_count} new modules, {total_files} new files")
with open(RESULT, 'w', encoding='utf-8') as f: f.write('\n'.join(results))
print(f"\nDONE — {RESULT}")
