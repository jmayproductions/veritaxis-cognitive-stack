"""Group C class scan — S:\MaySkull targets"""
import ast, pathlib

TARGETS = {
    'coding_agents': r'S:\MaySkull\coding_agents',
    'core_system':   r'S:\MaySkull\core_system',
    'services':      r'S:\MaySkull\services',
    'pixel_synth':   r'S:\MaySkull\pixel_synth',
}

def top_classes(root, limit=10):
    root = pathlib.Path(root)
    seen, results = set(), []
    for f in sorted(root.rglob('*.py'))[:80]:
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

for name, path in TARGETS.items():
    p = pathlib.Path(path)
    pycount = len(list(p.rglob('*.py')))
    kb = sum(f.stat().st_size for f in p.rglob('*.py')) // 1024
    classes = top_classes(path)
    # also list immediate subdirs
    subdirs = [d.name for d in sorted(p.iterdir()) if d.is_dir() and not d.name.startswith('.')]
    print(f'{name}: {pycount}py/{kb}KB')
    print(f'  subdirs: {subdirs}')
    print(f'  classes: {classes}')
    print()
