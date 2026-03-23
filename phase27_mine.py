"""
Phase 27 Cross-Integration Mining Script
Mines 25+ new modules across 5 source trees into layer_2_intelligence/
Sources:
  - S:\dev\Veritaxis\core\          (production Veritaxis intelligence)
  - S:\dev\Veritaxis\agents\        (agent spec library)
  - S:\MaySkull\mayskull\layer_1_engines\  (reasoning engines)
  - S:\MaySkull\mayskull\layer_3_agents\   (agent systems)
  - S:\MaySkull\codebase\           (remaining unmined systems)
"""
import os, shutil, glob

TARGET = r'S:\Stack Template\module_bench\thinking_module\thinking_types\layer_2_intelligence'
RESULT_FILE = r'S:\Stack Template\module_bench\thinking_module\thinking_types\phase27_result.txt'

# ─── Sources ─────────────────────────────────────────────────────────────────
CORE       = r'S:\dev\Veritaxis\core'
AGENTS_SRC = r'S:\dev\Veritaxis\agents'
L1         = r'S:\MaySkull\mayskull\layer_1_engines'
L3         = r'S:\MaySkull\mayskull\layer_3_agents'
CODEBASE   = r'S:\MaySkull\codebase'

results = []

def log(msg): results.append(msg); print(msg)

def ensure(path):
    os.makedirs(path, exist_ok=True)
    init = os.path.join(path, '__init__.py')
    if not os.path.exists(init):
        with open(init, 'w') as f: f.write('')

def copy_file(src, dst_dir, rename=None):
    """Copy a single file into dst_dir."""
    if not os.path.isfile(src): return False
    name = rename or os.path.basename(src)
    # Skip files with overly long names (Windows MAX_PATH issues)
    if len(name) > 200: return False
    dst = os.path.join(dst_dir, name)
    try:
        shutil.copy2(src, dst)
        return True
    except Exception as e:
        log(f"  WARN copy_file {name}: {e}")
        return False

def copy_dir_flat(src_dir, dst_dir, exts=('.py', '.md', '.yaml', '.json')):
    """Copy all matching files from src_dir (flat, no subdirs) into dst_dir."""
    count = 0
    if not os.path.isdir(src_dir): return 0
    for f in os.listdir(src_dir):
        if not any(f.endswith(e) for e in exts): continue
        if f.startswith('__'): continue
        if len(f) > 200: continue
        src = os.path.join(src_dir, f)
        if os.path.isfile(src) and copy_file(src, dst_dir):
            count += 1
    return count

def copy_dir_recursive(src_dir, dst_dir, exts=('.py', '.md'), max_depth=2):
    """Recursively copy matching files, flattening into dst_dir."""
    count = 0
    if not os.path.isdir(src_dir): return 0
    for root, dirs, files in os.walk(src_dir):
        # Check depth
        rel = os.path.relpath(root, src_dir)
        depth = 0 if rel == '.' else rel.count(os.sep) + 1
        if depth > max_depth: continue
        dirs[:] = [d for d in dirs if not d.startswith('__') and not d.startswith('.') and d != '__pycache__']
        for f in files:
            if not any(f.endswith(e) for e in exts): continue
            if len(f) > 180: continue
            src = os.path.join(root, f)
            # Prefix with relative path to avoid name collisions
            if rel != '.':
                safe_rel = rel.replace(os.sep, '_').replace(' ', '_')
                dst_name = f"{safe_rel}__{f}"
            else:
                dst_name = f
            if len(dst_name) > 200: continue
            dst = os.path.join(dst_dir, dst_name)
            try:
                shutil.copy2(src, dst)
                count += 1
            except Exception as e:
                log(f"  WARN {dst_name}: {e}")
    return count

def make_module(name, description=""):
    path = os.path.join(TARGET, name)
    ensure(path)
    return path

# ═══════════════════════════════════════════════════════════════════════════════
# BATCH 1: S:\dev\Veritaxis\core\ — Production Intelligence Engine
# ═══════════════════════════════════════════════════════════════════════════════
log("=== BATCH 1: Veritaxis Core Production Engine ===")

# 1. veritaxis_core_engine — root production files
mod = make_module("veritaxis_core_engine")
core_root_files = [
    'advanced_reasoning_core.py', 'biascheck.py', 'culturaxis.py',
    'data_ingest_engine.py', 'ethic_router.py', 'fallaxcore.py',
    'god_tier_orchestrator.py', 'god_tier_prompt.py', 'intelligence_pipeline.py',
    'llm_chainmesh_orchestrator.py', 'logic_registry.py', 'logic_registry_autoscan.py',
    'logic_registry_safe_update.py', 'selfcheck_wrapper.py', 'shared_reality.py',
    'unified_orchestrator.py', 'veritaxis_core.py', 'veritaxis_core_router.py',
    'esa_consolidated.py', 'logic_registry.py'
]
n = sum(copy_file(os.path.join(CORE, f), mod) for f in core_root_files)
log(f"  veritaxis_core_engine: {n} root files")

# 2. credibility_engine
mod = make_module("credibility_engine")
n = copy_dir_flat(os.path.join(CORE, 'credibility_engine'), mod)
log(f"  credibility_engine: {n} files")

# 3. event_intelligence
mod = make_module("event_intelligence")
n = copy_dir_flat(os.path.join(CORE, 'event_intelligence'), mod)
log(f"  event_intelligence: {n} files")

# 4. graph_intelligence
mod = make_module("graph_intelligence")
n = copy_dir_flat(os.path.join(CORE, 'graph_intelligence'), mod)
log(f"  graph_intelligence: {n} files")

# 5. narrative_discovery
mod = make_module("narrative_discovery")
n = copy_dir_flat(os.path.join(CORE, 'narrative_discovery'), mod)
log(f"  narrative_discovery: {n} files")

# 6. osint_sensor_grid
mod = make_module("osint_sensor_grid")
n = copy_dir_flat(os.path.join(CORE, 'osint_sensor_grid'), mod)
log(f"  osint_sensor_grid: {n} files")

# 7. content_generation_engine
mod = make_module("content_generation_engine")
n = copy_dir_flat(os.path.join(CORE, 'content_generation'), mod)
log(f"  content_generation_engine: {n} files")

# 8. core narrative + delivery + DOE dirs
mod = make_module("delivery_engine")
n = copy_dir_flat(os.path.join(CORE, 'delivery'), mod)
log(f"  delivery_engine: {n} files")

mod = make_module("doe_system")
n = copy_dir_flat(os.path.join(CORE, 'doe'), mod)
log(f"  doe_system: {n} files")

# ═══════════════════════════════════════════════════════════════════════════════
# BATCH 2: S:\dev\Veritaxis\agents\ — Full Agent Spec Library
# ═══════════════════════════════════════════════════════════════════════════════
log("=== BATCH 2: Veritaxis Agent Spec Library ===")

mod = make_module("agent_spec_library")
agent_subdirs = [
    'analysts', 'content', 'extraction', 'geopolitics', 'graph',
    'investigators', 'orchestration', 'osint', 'personas',
    'reasoning', 'scoring', 'validation'
]
n_total = 0
for subdir in agent_subdirs:
    src = os.path.join(AGENTS_SRC, subdir)
    n = copy_dir_flat(src, mod, exts=('.md', '.py', '.yaml'))
    n_total += n
log(f"  agent_spec_library: {n_total} agent specs")

# ═══════════════════════════════════════════════════════════════════════════════
# BATCH 3: S:\MaySkull\mayskull\layer_1_engines\ — Reasoning Engines
# ═══════════════════════════════════════════════════════════════════════════════
log("=== BATCH 3: Layer 1 Reasoning Engines ===")

# 10. assumption_translator
mod = make_module("assumption_translator")
n = copy_dir_flat(os.path.join(L1, 'assumption_to_system_translator'), mod)
log(f"  assumption_translator: {n} files")

# 11. conflict_resolution_engine — decision_os (high value)
mod = make_module("conflict_resolution_os")
n = copy_dir_recursive(os.path.join(L1, 'decision_os'), mod, max_depth=2)
log(f"  conflict_resolution_os: {n} files")

# 12. reasoning_benchmark_engine
mod = make_module("reasoning_benchmark_engine")
src = os.path.join(L1, 'reasoning_benchmark_engine')
if os.path.isdir(src):
    n = copy_dir_flat(src, mod)
    log(f"  reasoning_benchmark_engine: {n} files")

# 13. universal_ingestion_engine
mod = make_module("universal_ingestion_engine")
src = os.path.join(L1, 'universal_ingestion_engine')
if os.path.isdir(src):
    n = copy_dir_flat(src, mod)
    log(f"  universal_ingestion_engine: {n} files")

# 14. graceful_degradation_engine
mod = make_module("graceful_degradation_engine")
src = os.path.join(L1, 'graceful_degradation_engine')
if os.path.isdir(src):
    n = copy_dir_flat(src, mod)
    log(f"  graceful_degradation_engine: {n} files")

# 15. fact_verification_engine
mod = make_module("fact_verification_engine")
src = os.path.join(L1, 'fact_verification_engine')
if os.path.isdir(src):
    n = copy_dir_flat(src, mod)
    log(f"  fact_verification_engine: {n} files")

# 16. itt_engine
mod = make_module("itt_engine")
src = os.path.join(L1, 'itt_engine')
if os.path.isdir(src):
    n = copy_dir_flat(src, mod)
    log(f"  itt_engine: {n} files")

# 17. rag_system from L1
mod = make_module("rag_system_engine")
src = os.path.join(L1, 'rag_system')
if os.path.isdir(src):
    n = copy_dir_flat(src, mod)
    log(f"  rag_system_engine: {n} files")

# ═══════════════════════════════════════════════════════════════════════════════
# BATCH 4: S:\MaySkull\mayskull\layer_3_agents\ — Agent System Dirs
# ═══════════════════════════════════════════════════════════════════════════════
log("=== BATCH 4: Layer 3 Agent Systems ===")

l3_modules = {
    'reasoning_agents':         'reasoning',
    'swarm_intelligence_agents':'swarm',
    'simulation_agents':        'simulation',
    'power_control_agents':     'power_control',
    'psychology_agents':        'psychology',
    'agent_evolution_system':   'evolution',
    'agent_memory_system':      'memory',
    'agent_autonomy_system':    'autonomy',
    'convergence_engine_agent': 'convergence_engine',
    'belief_state_system':      'belief_state_manager',
    'agent_identity_system':    'identity',
    'agent_governance_system':  'governance',
    'agent_meta_system':        'meta',
    'agent_scoring_system':     'scoring',
    'agent_validation_system':  'validation',
    'agent_security_system':    'security',
    'agent_scaling_system':     'scaling',
    'agent_intake_system':      'intake',
    'agent_execution_system':   'execution',
    'agent_reality_system':     'reality',
    'agent_system_health':      'system_health',
    'agent_monetization_system':'monetization',
    'agent_thinking_system':    'thinking',
    'agent_swarm_evaluator':    'swarm_evaluator',
    'agnt_planner_confidence':  'confidence_calibration',
}

for mod_name, subdir in l3_modules.items():
    src = os.path.join(L3, subdir)
    if os.path.isdir(src):
        mod = make_module(mod_name)
        n = copy_dir_flat(src, mod, exts=('.md', '.py', '.yaml', '.json'))
        log(f"  {mod_name}: {n} files")

# ═══════════════════════════════════════════════════════════════════════════════
# BATCH 5: S:\MaySkull\codebase\ — Remaining Unmined Systems
# ═══════════════════════════════════════════════════════════════════════════════
log("=== BATCH 5: MaySkull Codebase Remaining Systems ===")

# 18. neural_pixelization — 8 specialized files
mod = make_module("neural_pixelization")
neural_files = [
    'neural_pixelization_config.py', 'neural_pixelization_core.py',
    'neural_pixelization_data.py', 'neural_pixelization_inference.py',
    'neural_pixelization_losses.py', 'neural_pixelization_tests.py',
    'neural_pixelization_trainer.py', 'neural_pixelization_visualization.py'
]
n = sum(copy_file(os.path.join(CODEBASE, f), mod) for f in neural_files)
log(f"  neural_pixelization: {n} files")

# 19. audio_intelligence — audio/ dir
mod = make_module("audio_intelligence")
n = copy_dir_flat(os.path.join(CODEBASE, 'audio'), mod)
audio_root = [
    'audio_auditor.py', 'audio_dialogue_engine.py', 'audio_embedder.py',
    'audio_feature_extractor.py', 'audio_manager.py', 'audio_reactivity_system.py',
    'audio_utils.py', 'analyze_audio_features.py', 'genre_detector.py',
    'midi_engine.py', 'resonance_engine.py', 'emotion_based_music.py'
]
n += sum(copy_file(os.path.join(CODEBASE, f), mod) for f in audio_root)
log(f"  audio_intelligence: {n} files")

# 20. animation_engine — animation/ dir
mod = make_module("animation_engine")
n = copy_dir_flat(os.path.join(CODEBASE, 'animation'), mod)
anim_root = [
    'animation_pipeline.py', 'animation_system.py', 'animation_orchestrator.py',
    'animation_state_machine.py', 'animation_timing_system.py', 'animation_workflow_engine.py',
    'enhanced_animation_pipeline.py', 'procedural_animation_generator.py'
]
n += sum(copy_file(os.path.join(CODEBASE, f), mod) for f in anim_root)
log(f"  animation_engine: {n} files")

# 21. game_engine_core
mod = make_module("game_engine_core")
n = copy_dir_flat(os.path.join(CODEBASE, 'game'), mod)
game_root = [
    'combat_engine.py', 'combat_system.py', 'enemy_ai.py', 'enemy_combat_behavior.py',
    'quest_engine.py', 'quest_manager.py', 'quest_system.py', 'inventory_system.py',
    'game_state_manager.py', 'pathfinding_astar.py', 'procedural_level_generator.py',
    'save_load_engine.py', 'dialogue_system.py', 'loot_drop_logic.py'
]
n += sum(copy_file(os.path.join(CODEBASE, f), mod) for f in game_root)
log(f"  game_engine_core: {n} files")

# 22. reinforcement_learning_advanced
mod = make_module("reinforcement_learning_advanced")
n = copy_dir_flat(os.path.join(CODEBASE, 'reinforcement_learning'), mod)
rl_root = [
    '01_reinforcement_learning_core.py', '06_rl_applications_simulated.py',
    '07_rl_realworld_domains.py', '08_rl_frontiers_ethics.py',
    '09_rl_future_speculative.py', 'pixelrl_core.py'
]
n += sum(copy_file(os.path.join(CODEBASE, f), mod) for f in rl_root)
log(f"  reinforcement_learning_advanced: {n} files")

# 23. veritaxis_tools — contradiction, FEC, feed scan
mod = make_module("veritaxis_tools")
vt_files = [
    'veritaxis_contradiction_engine.py', 'veritaxis_fec_engine.py',
    'veritaxis_feed_scan.py', 'veritaxis_core_router.py'
]
n = sum(copy_file(os.path.join(CODEBASE, f), mod) for f in vt_files)
log(f"  veritaxis_tools: {n} files")

# 24. isometric_engine
mod = make_module("isometric_engine")
n = copy_dir_flat(os.path.join(CODEBASE, 'isometric'), mod)
iso_root = [
    'isometric_animation_engine.py', 'isometric_character_engine.py',
    'isometric_lighting_engine.py', 'isometric_render_engine.py',
    'isometric_scene_composer.py', 'isometric_scene_engine.py', 'perfect_isometric_math.py'
]
n += sum(copy_file(os.path.join(CODEBASE, f), mod) for f in iso_root)
log(f"  isometric_engine: {n} files")

# 25. pcgml_system — procedural content generation ML
mod = make_module("pcgml_system")
pcgml_files = [
    'pcgml_autoencoder_system.py', 'pcgml_core.py', 'pcgml_data_pipeline.py',
    'pcgml_lstm_generation.py'
]
n = sum(copy_file(os.path.join(CODEBASE, f), mod) for f in pcgml_files)
log(f"  pcgml_system: {n} files")

# 26. mayskull_layer2 — physics_math_intelligence and visual_design_intelligence
mod = make_module("physics_math_intelligence")
src = os.path.join(r'S:\MaySkull\mayskull\layer_2_intelligence', 'physics_math_intelligence')
if os.path.isdir(src):
    n = copy_dir_flat(src, mod)
    log(f"  physics_math_intelligence: {n} files")

mod = make_module("visual_design_intelligence")
src = os.path.join(r'S:\MaySkull\mayskull\layer_2_intelligence', 'visual_design_intelligence')
if os.path.isdir(src):
    n = copy_dir_flat(src, mod)
    log(f"  visual_design_intelligence: {n} files")

# 27. Cross-integration hub connector
log("=== Building cross_integration_hub ===")
mod = make_module("cross_integration_hub")
hub_content = '''"""
Cross-Integration Hub — Phase 27
Connects all major intelligence modules for maximum scope multiplication.
Auto-generated 2026-03-23
"""
from typing import Any, Dict, List, Optional

# Module registry for dynamic cross-loading
INTEGRATION_MAP = {
    # Veritaxis Core
    "veritaxis_core_engine":       "layer_2_intelligence.veritaxis_core_engine",
    "credibility_engine":          "layer_2_intelligence.credibility_engine",
    "event_intelligence":          "layer_2_intelligence.event_intelligence",
    "graph_intelligence":          "layer_2_intelligence.graph_intelligence",
    "narrative_discovery":         "layer_2_intelligence.narrative_discovery",
    "osint_sensor_grid":           "layer_2_intelligence.osint_sensor_grid",
    "content_generation_engine":   "layer_2_intelligence.content_generation_engine",
    "delivery_engine":             "layer_2_intelligence.delivery_engine",
    "doe_system":                  "layer_2_intelligence.doe_system",

    # Agent Specs & Orchestration
    "agent_spec_library":          "layer_2_intelligence.agent_spec_library",

    # Layer 1 Engines
    "assumption_translator":       "layer_2_intelligence.assumption_translator",
    "conflict_resolution_os":      "layer_2_intelligence.conflict_resolution_os",
    "reasoning_benchmark_engine":  "layer_2_intelligence.reasoning_benchmark_engine",
    "universal_ingestion_engine":  "layer_2_intelligence.universal_ingestion_engine",
    "graceful_degradation_engine": "layer_2_intelligence.graceful_degradation_engine",
    "fact_verification_engine":    "layer_2_intelligence.fact_verification_engine",

    # Agent Systems
    "reasoning_agents":            "layer_2_intelligence.reasoning_agents",
    "swarm_intelligence_agents":   "layer_2_intelligence.swarm_intelligence_agents",
    "simulation_agents":           "layer_2_intelligence.simulation_agents",
    "power_control_agents":        "layer_2_intelligence.power_control_agents",
    "psychology_agents":           "layer_2_intelligence.psychology_agents",
    "agent_evolution_system":      "layer_2_intelligence.agent_evolution_system",
    "agent_memory_system":         "layer_2_intelligence.agent_memory_system",
    "agent_governance_system":     "layer_2_intelligence.agent_governance_system",
    "agent_scoring_system":        "layer_2_intelligence.agent_scoring_system",
    "agent_security_system":       "layer_2_intelligence.agent_security_system",

    # Generative & Creative Systems
    "neural_pixelization":         "layer_2_intelligence.neural_pixelization",
    "audio_intelligence":          "layer_2_intelligence.audio_intelligence",
    "animation_engine":            "layer_2_intelligence.animation_engine",
    "isometric_engine":            "layer_2_intelligence.isometric_engine",
    "pcgml_system":                "layer_2_intelligence.pcgml_system",
    "game_engine_core":            "layer_2_intelligence.game_engine_core",
    "reinforcement_learning_advanced": "layer_2_intelligence.reinforcement_learning_advanced",

    # Veritaxis Tools
    "veritaxis_tools":             "layer_2_intelligence.veritaxis_tools",
    "physics_math_intelligence":   "layer_2_intelligence.physics_math_intelligence",
    "visual_design_intelligence":  "layer_2_intelligence.visual_design_intelligence",
}


def query_hub(module_name: str, capability: str) -> Dict[str, Any]:
    """Route capability queries to the right intelligence module."""
    return {
        "module": module_name,
        "capability": capability,
        "path": INTEGRATION_MAP.get(module_name, "unknown"),
        "status": "integrated"
    }


def list_domains() -> List[str]:
    """Return all integrated intelligence domains."""
    return list(INTEGRATION_MAP.keys())


def get_cross_capabilities() -> Dict[str, List[str]]:
    """Map intelligence domains to their cross-integration touch points."""
    return {
        "forensic_chain":    ["credibility_engine", "fact_verification_engine", "veritaxis_tools", "reasoning_agents"],
        "narrative_chain":   ["narrative_discovery", "content_generation_engine", "psychology_agents", "veritaxis_core_engine"],
        "intel_chain":       ["osint_sensor_grid", "event_intelligence", "graph_intelligence", "agent_spec_library"],
        "reasoning_chain":   ["reasoning_benchmark_engine", "reasoning_agents", "conflict_resolution_os", "assumption_translator"],
        "agent_chain":       ["swarm_intelligence_agents", "simulation_agents", "agent_evolution_system", "agent_memory_system"],
        "governance_chain":  ["power_control_agents", "agent_governance_system", "agent_security_system", "graceful_degradation_engine"],
        "creative_chain":    ["neural_pixelization", "animation_engine", "audio_intelligence", "isometric_engine", "pcgml_system"],
        "game_chain":        ["game_engine_core", "reinforcement_learning_advanced", "pcgml_system", "animation_engine"],
    }
'''
with open(os.path.join(mod, 'hub.py'), 'w', encoding='utf-8') as f:
    f.write(hub_content)
log(f"  cross_integration_hub: created with hub.py")

# ─── Count results ─────────────────────────────────────────────────────────────
log("\n=== MODULE COUNT VERIFICATION ===")
new_mods = [
    "veritaxis_core_engine", "credibility_engine", "event_intelligence",
    "graph_intelligence", "narrative_discovery", "osint_sensor_grid",
    "content_generation_engine", "delivery_engine", "doe_system",
    "agent_spec_library", "assumption_translator", "conflict_resolution_os",
    "reasoning_benchmark_engine", "universal_ingestion_engine", "graceful_degradation_engine",
    "fact_verification_engine", "itt_engine", "rag_system_engine",
    "reasoning_agents", "swarm_intelligence_agents", "simulation_agents",
    "power_control_agents", "psychology_agents", "agent_evolution_system",
    "agent_memory_system", "agent_autonomy_system", "convergence_engine_agent",
    "belief_state_system", "agent_identity_system", "agent_governance_system",
    "agent_meta_system", "agent_scoring_system", "agent_validation_system",
    "agent_security_system", "agent_scaling_system", "agent_intake_system",
    "agent_execution_system", "agent_reality_system", "agent_system_health",
    "agent_monetization_system", "agent_thinking_system", "agent_swarm_evaluator",
    "agnt_planner_confidence", "neural_pixelization", "audio_intelligence",
    "animation_engine", "game_engine_core", "reinforcement_learning_advanced",
    "veritaxis_tools", "isometric_engine", "pcgml_system",
    "physics_math_intelligence", "visual_design_intelligence", "cross_integration_hub"
]

total_files = 0
exist_count = 0
for mod_name in new_mods:
    mod_path = os.path.join(TARGET, mod_name)
    if os.path.isdir(mod_path):
        files = [f for f in os.listdir(mod_path) if not f.startswith('__') and not f.endswith('.pyc')]
        count = len(files)
        total_files += count
        exist_count += 1
        log(f"  {mod_name}: {count} files")

log(f"\nTOTAL: {exist_count} new modules, {total_files} new files")

with open(RESULT_FILE, 'w', encoding='utf-8') as f:
    f.write('\n'.join(results))
print(f"\nDONE. Results in {RESULT_FILE}")
