"""Group B class scan — new-only dirs"""
import ast, pathlib

BASE = pathlib.Path(r'S:\Stack Template\frameworks\old_frameworks')

# Confirmed NOT yet registered — grouped into 4 modules
GROUPS = {
    'old_frameworks_scaffold': [
        BASE / 'universal_system_scafffold',
    ],
    'old_frameworks_llm_logic': [
        BASE / 'llm_logic',
    ],
    'old_frameworks_agent_extras': [
        BASE / 'agent_framework',
        BASE / 'agent_role_boundary',
        BASE / 'directive_orchestrative_executive (DOE)',
        BASE / 'learning_loop',
    ],
    'old_frameworks_toolchain': [
        BASE / 'documentation_framework',
        BASE / 'builder_handoff',
        BASE / 'schoenberg_logic',
        BASE / 'marketplace_licensing',
        BASE / 'universal_pixel_art_system',
    ],
}

def top_classes(dirs, limit=10):
    seen, results = set(), []
    for root in dirs:
        for f in sorted(root.rglob('*.py'))[:60]:
            try:
                src = f.read_text(encoding='utf-8', errors='ignore')
                tree = ast.parse(src)
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef) and node.name not in seen:
                        seen.add(node.name)
                        results.append(node.name)
            except Exception:
                pass
    return results[:limit]

for name, dirs in GROUPS.items():
    total_py = sum(len(list(d.rglob('*.py'))) for d in dirs)
    total_kb = sum(sum(f.stat().st_size for f in d.rglob('*.py')) for d in dirs) // 1024
    subdirs = [d.name for d in dirs]
    classes = top_classes(dirs)
    print(f'{name}: {total_py}py/{total_kb}KB')
    print(f'  dirs: {subdirs}')
    print(f'  classes: {classes}')
    print()
