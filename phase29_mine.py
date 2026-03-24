"""
Phase 29 Mining Script — Veritaxis Cognitive Stack
Sources:
  - frameworks/old_frameworks/* (archived agents, autonomous coding, meta, learning, ULSG, etc.)
  - frameworks/MaySkull_Core/ (MaySkull Core production modules)
  - frameworks/MaySkull/ (MaySkull distribution/integration)
  - frameworks/xcoder/ (Xcode/IDE agent)
  - frameworks/living_docs/ (living documentation framework)
  - frameworks/retrieval_augmented_generation_system/ (RAG pipeline)
  - frameworks/mayskull-edition/agents/ (new agent types: combat, religious-political, vintage)
  - frameworks/old_frameworks/llm_framework/ (full LLM framework tree)
  - frameworks/S_TIER_LLM_CORE/ (S-Tier core modules not previously mined)
  - frameworks/integrations/ (adapter layer)
  - frameworks/demo_scripts/ (reasoning demo scripts)
"""

import os
import shutil

DEST = r'S:\Stack Template\module_bench\thinking_module\thinking_types\layer_2_intelligence'
RESULT = r'S:\Stack Template\module_bench\thinking_module\thinking_types\phase29_result.txt'

def make_module(name, source_dir=None, skip=None):
    dest = os.path.join(DEST, name)
    os.makedirs(dest, exist_ok=True)
    skip_patterns = list(skip or []) + ['__pycache__', '*.pyc', '.pytest_cache', '.venv', '.git', 'htmlcov', '*.pdf', '*.zip']
    if source_dir and os.path.isdir(source_dir):
        shutil.copytree(source_dir, dest, dirs_exist_ok=True,
            ignore=shutil.ignore_patterns(*skip_patterns))
    init = os.path.join(dest, '__init__.py')
    if not os.path.exists(init):
        with open(init, 'w') as f:
            f.write(f'"""Layer 2: {name} — Veritaxis Cognitive Stack Phase 29"""\n')
    return dest

def count_files(d):
    c = 0
    for _, _, files in os.walk(d):
        c += len(files)
    return c

results = []

# ─── Group 1: old_frameworks archived agents ────────────────────────────────
OLD = r'S:\Stack Template\frameworks\old_frameworks'

modules_from_old = [
    ('autonomous_coding_agent_legacy', os.path.join(OLD, 'autonomous_coding_agent')),
    ('meta_framework_engine', os.path.join(OLD, 'meta_framework')),
    ('learning_loop_engine', os.path.join(OLD, 'learning_loop')),
    ('ulsg_engine', os.path.join(OLD, 'universal_logic_system_generator')),
    ('agent_role_boundary_engine', os.path.join(OLD, 'agent_role_boundary')),
    ('builder_handoff_engine', os.path.join(OLD, 'builder_handoff')),
    ('decision_os_engine', os.path.join(OLD, 'decision_operating_system')),
    ('doe_directive_engine', os.path.join(OLD, 'directive_orchestrative_executive (DOE)')),
    ('documentation_framework_engine', os.path.join(OLD, 'documentation_framework')),
    ('failsafe_system_engine', os.path.join(OLD, 'failsafe_system')),
    ('failure_first_architecture', os.path.join(OLD, 'failure-first architecture pack')),
    ('self_critique_engine', os.path.join(OLD, 'self_critique')),
    ('self_critique_learning_engine', os.path.join(OLD, 'self_critique_learning')),
    ('universal_ingestor_engine', os.path.join(OLD, 'universal_ingestor')),
    ('universal_pixel_art_engine', os.path.join(OLD, 'universal_pixel_art_system')),
    ('universal_system_scaffold', os.path.join(OLD, 'universal_system_scafffold')),
    ('logic_system_dumps', os.path.join(OLD, 'logic_system_dumps')),
    ('marketplace_licensing_engine', os.path.join(OLD, 'marketplace_licensing')),
    ('schoenberg_logic_engine', os.path.join(OLD, 'schoenberg_logic')),
    ('agent_framework_legacy', os.path.join(OLD, 'agent_framework')),
    ('thinking_module_legacy', os.path.join(OLD, 'thinking_module')),
]

for name, src in modules_from_old:
    try:
        d = make_module(name, src)
        fc = count_files(d)
        results.append(f"  OK {name}: {fc} files")
    except Exception as e:
        results.append(f"  FAIL {name}: {e}")

# --- Group 2: old_frameworks/llm_framework (full tree) ─────────────────────
LLM_FW = r'S:\Stack Template\frameworks\old_frameworks\llm_framework'
llm_subdirs = [
    ('llm_framework_core', os.path.join(LLM_FW, 'llm_framework')),
    ('llm_framework_agents', os.path.join(LLM_FW, 'agents')),
    ('llm_framework_api', os.path.join(LLM_FW, 'api')),
    ('llm_framework_applied', os.path.join(LLM_FW, 'applied_domains')),
    ('llm_framework_coding', os.path.join(LLM_FW, 'coding_agent')),
    ('llm_framework_confidence', os.path.join(LLM_FW, 'confidence')),
    ('llm_framework_core_mods', os.path.join(LLM_FW, 'core')),
    ('llm_framework_edge', os.path.join(LLM_FW, 'edge')),
    ('llm_framework_embeddings', os.path.join(LLM_FW, 'embeddings')),
    ('llm_framework_engineering', os.path.join(LLM_FW, 'engineering')),
    ('llm_framework_enterprise', os.path.join(LLM_FW, 'enterprise')),
    ('llm_framework_explainability', os.path.join(LLM_FW, 'explainability')),
    ('llm_framework_hitl', os.path.join(LLM_FW, 'hitl_forensics')),
    ('llm_framework_integration', os.path.join(LLM_FW, 'integration')),
    ('llm_framework_llm', os.path.join(LLM_FW, 'llm')),
    ('llm_framework_logic', os.path.join(LLM_FW, 'logic_formal')),
    ('llm_framework_math', os.path.join(LLM_FW, 'mathematics_advanced')),
    ('llm_framework_memory', os.path.join(LLM_FW, 'memory')),
    ('llm_framework_models', os.path.join(LLM_FW, 'models')),
    ('llm_framework_modules', os.path.join(LLM_FW, 'modules')),
    ('llm_framework_monitoring', os.path.join(LLM_FW, 'monitoring')),
    ('llm_framework_observability', os.path.join(LLM_FW, 'observability')),
    ('llm_framework_packs', os.path.join(LLM_FW, 'packs')),
    ('llm_framework_plugins', os.path.join(LLM_FW, 'plugins')),
    ('llm_framework_rag', os.path.join(LLM_FW, 'rag')),
    ('llm_framework_rag_enterprise', os.path.join(LLM_FW, 'rag_enterprise')),
    ('llm_framework_reasoning', os.path.join(LLM_FW, 'reasoning')),
    ('llm_framework_runtime', os.path.join(LLM_FW, 'runtime')),
    ('llm_framework_security', os.path.join(LLM_FW, 'security')),
    ('llm_framework_specialized', os.path.join(LLM_FW, 'specialized')),
    ('llm_framework_thinking', os.path.join(LLM_FW, 'thinking')),
    ('llm_framework_training', os.path.join(LLM_FW, 'training')),
    ('llm_framework_utils', os.path.join(LLM_FW, 'utils')),
    ('llm_framework_vertical_packs', os.path.join(LLM_FW, 'vertical_intelligence_packs')),
    ('llm_framework_adversarial', os.path.join(LLM_FW, 'adversarial')),
]

for name, src in llm_subdirs:
    try:
        d = make_module(name, src)
        fc = count_files(d)
        results.append(f"  OK {name}: {fc} files")
    except Exception as e:
        results.append(f"  FAIL {name}: {e}")

# --- Group 3: frameworks/MaySkull_Core production ───────────────────────────
MC = r'S:\Stack Template\frameworks\MaySkull_Core'
mc_modules = [
    ('mayskull_core_production', os.path.join(MC, 'mayskull')),
    ('mayskull_core_config', os.path.join(MC, 'config')),
    ('mayskull_core_docs', os.path.join(MC, 'docs')),
    ('mayskull_core_examples', os.path.join(MC, 'examples')),
    ('mayskull_core_scripts', os.path.join(MC, 'scripts')),
    ('mayskull_core_tests', os.path.join(MC, 'tests')),
    ('mayskull_core_k8s', os.path.join(MC, 'k8s')),
]

for name, src in mc_modules:
    try:
        d = make_module(name, src)
        fc = count_files(d)
        results.append(f"  OK {name}: {fc} files")
    except Exception as e:
        results.append(f"  FAIL {name}: {e}")

# --- Group 4: frameworks/MaySkull distribution ──────────────────────────────
MS = r'S:\Stack Template\frameworks\MaySkull'
ms_modules = [
    ('mayskull_distribution', os.path.join(MS, 'distribution')),
    ('mayskull_integration_pkg', os.path.join(MS, 'integration')),
]

for name, src in ms_modules:
    try:
        d = make_module(name, src)
        fc = count_files(d)
        results.append(f"  OK {name}: {fc} files")
    except Exception as e:
        results.append(f"  FAIL {name}: {e}")

# --- Group 5: frameworks/xcoder ─────────────────────────────────────────────
XC = r'S:\Stack Template\frameworks\xcoder'
try:
    d = make_module('xcoder_framework', XC, skip=['*.pdf'])
    fc = count_files(d)
    results.append(f"  ✓ xcoder_framework: {fc} files")
except Exception as e:
    results.append(f"  ✗ xcoder_framework: {e}")

# ─── Group 6: frameworks/living_docs ────────────────────────────────────────
LD = r'S:\Stack Template\frameworks\living_docs'
try:
    d = make_module('living_docs_framework', LD)
    fc = count_files(d)
    results.append(f"  ✓ living_docs_framework: {fc} files")
except Exception as e:
    results.append(f"  ✗ living_docs_framework: {e}")

# ─── Group 7: frameworks/retrieval_augmented_generation_system ──────────────
RAG = r'S:\Stack Template\frameworks\retrieval_augmented_generation_system'
try:
    d = make_module('rag_production_pipeline', RAG, skip=['*.pdf', 'vectorstore', '*.faiss', 'processing_log.json', 'ingestion_log.json'])
    fc = count_files(d)
    results.append(f"  ✓ rag_production_pipeline: {fc} files")
except Exception as e:
    results.append(f"  ✗ rag_production_pipeline: {e}")

# ─── Group 8: mayskull-edition/agents (new agent types) ─────────────────────
MEA = r'S:\Stack Template\frameworks\mayskull-edition\agents'
me_agents = [
    ('combat_animation_intelligence', os.path.join(MEA, 'combat_animation_intelligence')),
    ('comparative_religious_political_intel', os.path.join(MEA, 'comparative_religious_political_intelligence')),
    ('vintage_machine_intelligence', os.path.join(MEA, 'vintage_machine')),
    ('znie_agent', os.path.join(MEA, 'znie')),
    ('memoir_agent', os.path.join(MEA, 'MEMOIR')),
    ('mayskull_gamedev_system', os.path.join(MEA, 'gamedev_system')),
]

for name, src in me_agents:
    try:
        d = make_module(name, src)
        fc = count_files(d)
        results.append(f"  ✓ {name}: {fc} files")
    except Exception as e:
        results.append(f"  ✗ {name}: {e}")

# ─── Group 9: frameworks/S_TIER_LLM_CORE submodules (deeper content) ────────
STIER = r'S:\Stack Template\frameworks\S_TIER_LLM_CORE'
stier_subs = [
    ('stier_cognition', os.path.join(STIER, 'cognition')),
    ('stier_intelligence', os.path.join(STIER, 'intelligence')),
    ('stier_interfaces', os.path.join(STIER, 'interfaces')),
    ('stier_learning', os.path.join(STIER, 'learning')),
    ('stier_langchain_full', os.path.join(STIER, 'langchain_compat')),
    ('stier_utils', os.path.join(STIER, 'utils')),
    ('stier_diagnostics', os.path.join(STIER, 'diagnostics')),
]

for name, src in stier_subs:
    try:
        d = make_module(name, src)
        fc = count_files(d)
        results.append(f"  ✓ {name}: {fc} files")
    except Exception as e:
        results.append(f"  ✗ {name}: {e}")

# ─── Group 10: frameworks/integrations adapter layer ────────────────────────
try:
    d = make_module('frameworks_adapters', r'S:\Stack Template\frameworks\integrations')
    fc = count_files(d)
    results.append(f"  ✓ frameworks_adapters: {fc} files")
except Exception as e:
    results.append(f"  ✗ frameworks_adapters: {e}")

# ─── Group 11: frameworks/demo_scripts reasoning demos ──────────────────────
try:
    d = make_module('reasoning_demo_scripts', r'S:\Stack Template\frameworks\demo_scripts')
    fc = count_files(d)
    results.append(f"  ✓ reasoning_demo_scripts: {fc} files")
except Exception as e:
    results.append(f"  ✗ reasoning_demo_scripts: {e}")

# ─── Count ───────────────────────────────────────────────────────────────────
successes = [r for r in results if r.strip().startswith('✓')]
failures  = [r for r in results if r.strip().startswith('✗')]

total_files = 0
for r in successes:
    try:
        total_files += int(r.split(':')[-1].strip().split()[0])
    except:
        pass

output = f"""Phase 29 Mining Complete
========================
New modules: {len(successes)} successful, {len(failures)} failed
Total files copied: {total_files}

Results:
""" + '\n'.join(results)

if failures:
    output += '\n\nFAILED:\n' + '\n'.join(failures)

with open(RESULT, 'w', encoding='utf-8') as f:
    f.write(output)

print(output)
