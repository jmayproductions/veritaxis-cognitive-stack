"""
Phase 22 Group E — Extracted Libs Class Extraction
===================================================
Extract classes from 5 medium-tier reference libraries:
  1. LLaVA-main          — 58py/292KB  (multimodal vision-language)
  2. n8n-master          — 52py/157KB  (workflow automation)
  3. continue-main       — 51py/243KB  (VS Code AI coding assistant)
  4. claude-code-main    — 24py/78KB   (Claude Code reference impl)

Run: py -3.11 p22e_classes.py
"""
import ast, pathlib

EXTRACTED = pathlib.Path(r"S:\Parmenion\extracted")

TARGETS = [
    ("LLaVA-main", "extracted_llava"),
    ("n8n-master", "extracted_n8n"),
    ("continue-main", "extracted_continue"),
    ("claude-code-main", "extracted_claude_code"),
]

SKIP = {'.venv', 'site-packages', '__pycache__', 'node_modules', '.git', 
        'build', 'dist', '.next', '.pytest_cache', '.mypy_cache', 'test', 
        'tests', 'examples', 'docs', 'benchmarks'}

def extract_classes(root: pathlib.Path, limit=15):
    """Extract class names from Python files, dedupe, return top N."""
    py_files = [f for f in root.rglob('*.py') 
                if not any(s in str(f) for s in SKIP)]
    
    seen, results = set(), []
    for f in sorted(py_files):
        if len(results) >= limit:
            break
        try:
            src = f.read_text(encoding='utf-8', errors='ignore')
            tree = ast.parse(src)
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef) and node.name not in seen:
                    # Skip private/test classes
                    if node.name.startswith('_') or 'Test' in node.name:
                        continue
                    seen.add(node.name)
                    results.append(node.name)
                    if len(results) >= limit:
                        break
        except:
            pass
    
    return results[:limit]

print("="*70)
print("Class extraction for 4 extracted reference libraries")
print("="*70)

all_results = {}
for dir_name, module_id in TARGETS:
    root = EXTRACTED / dir_name
    if not root.exists():
        print(f"\n{module_id}:")
        print(f"  [NOT FOUND] {root}")
        continue
    
    classes = extract_classes(root, limit=12)
    all_results[module_id] = classes
    
    print(f"\n{module_id} ({dir_name}):")
    print(f"  Classes: {classes[:12]}")
    print(f"  Count: {len(classes)}")

# Generate registration data
print("\n" + "="*70)
print("REGISTRATION DATA")
print("="*70)

MODULE_DATA = {
    "extracted_llava": {
        "id": "extracted_llava",
        "path": "layer_4_engines/extracted/LLaVA-main/",
        "layer": 1,
        "layer_dir": "layer_4_engines",
        "desc": "LLaVA multimodal vision-language model reference (58py/292KB)",
        "cross_hooks": ["mayskull_multimodal_core", "visual_design_intel", "s_tier_llm_core_engine"],
    },
    "extracted_n8n": {
        "id": "extracted_n8n",
        "path": "layer_4_engines/extracted/n8n-master/",
        "layer": 2,
        "layer_dir": "layer_4_engines",
        "desc": "n8n workflow automation reference (52py/157KB)",
        "cross_hooks": ["workflow_orchestration", "old_frameworks_agent_stack", "itt_engine"],
    },
    "extracted_continue": {
        "id": "extracted_continue",
        "path": "layer_5_platforms/extracted/continue-main/",
        "layer": 2,
        "layer_dir": "layer_5_platforms",
        "desc": "Continue VS Code AI assistant reference (51py/243KB)",
        "cross_hooks": ["vscode_mayskull_bridge", "codeskull_agent_backend", "mayskull_core"],
    },
    "extracted_claude_code": {
        "id": "extracted_claude_code",
        "path": "layer_5_platforms/extracted/claude-code-main/",
        "layer": 2,
        "layer_dir": "layer_5_platforms",
        "desc": "Claude Code reference implementation (24py/78KB)",
        "cross_hooks": ["vscode_mayskull_bridge", "codeskull_agent_backend", "s_tier_agents_governance"],
    },
}

for module_id, data in MODULE_DATA.items():
    classes = all_results.get(module_id, [])
    print(f"\n{module_id}:")
    print(f"  id: {data['id']}")
    print(f"  path: {data['path']}")
    print(f"  layer: {data['layer']} | {data['layer_dir']}")
    print(f"  entry_classes: {classes[:10]}")
    print(f"  cross_hooks: {data['cross_hooks']}")
