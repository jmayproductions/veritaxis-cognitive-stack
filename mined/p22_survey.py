"""
Phase 22 Survey — find all unmined targets not yet in MODULE_CATALOG
"""
import os
import ast
from pathlib import Path

WORKDIR = Path(r'S:\Stack Template\module_bench\thinking_module\thinking_types')

# Load registered module paths from bootstrap
import sys
sys.path.insert(0, str(WORKDIR))
from bootstrap import MODULE_CATALOG

registered_ids = set(MODULE_CATALOG.keys())
registered_paths = {v.get('path', '') for v in MODULE_CATALOG.values()}

print(f"Registered modules: {len(registered_ids)}")
print(f"Registered paths: {len(registered_paths)}")
print()

# Scan roots — everything NOT already mined
SCAN_ROOTS = [
    Path(r'S:\MaySkull'),
    Path(r'S:\Parmenion'),
    Path(r'S:\dev\Veritaxis\omnicopilot'),
    Path(r'S:\dev\Veritaxis\core'),
    Path(r'S:\dev\Veritaxis\agents'),
    Path(r'S:\Stack Template\frameworks'),
    Path(r'S:\Stack Template\gamedev'),
    Path(r'S:\Stack Template\module_bench\thinking_module\thinking_types'),
    Path(r'S:\Knowledge_base'),
]

SKIP_DIRS = {
    '__pycache__', '.git', 'node_modules', '.venv', 'venv', 'env',
    'dist', 'build', '.next', '.nuxt', 'site-packages',
    'thinking_types',  # the cognitive stack itself
}

def count_py(folder):
    try:
        py_files = list(folder.rglob('*.py'))
        total_kb = sum(f.stat().st_size for f in py_files if f.exists()) // 1024
        return len(py_files), total_kb
    except:
        return 0, 0

def scan_top_level_dirs(root, max_depth=3):
    """Scan top-level subdirs of root, return (path, pycount, kb)"""
    results = []
    if not root.exists():
        return results
    try:
        for d in sorted(root.iterdir()):
            if d.is_dir() and d.name not in SKIP_DIRS and not d.name.startswith('.'):
                py, kb = count_py(d)
                if py >= 2:
                    results.append((d, py, kb))
    except PermissionError:
        pass
    return results

print("=" * 70)
print("UNMINED TARGETS SURVEY")
print("=" * 70)

for root in SCAN_ROOTS:
    if not root.exists():
        print(f"\n[MISSING] {root}")
        continue
    
    # Count top-level
    py_total, kb_total = count_py(root)
    print(f"\n{'─'*60}")
    print(f"ROOT: {root}  [{py_total}py / {kb_total}KB]")
    
    subdirs = scan_top_level_dirs(root)
    if not subdirs:
        # Try going one level deeper
        try:
            for d in sorted(root.iterdir()):
                if d.is_dir() and d.name not in SKIP_DIRS and not d.name.startswith('.'):
                    py, kb = count_py(d)
                    if py >= 2:
                        print(f"  {d.name}/  [{py}py/{kb}KB]")
        except:
            pass
    else:
        for d, py, kb in subdirs:
            # Check if already registered
            rel = str(d).replace('\\', '/')
            already = any(p in rel for p in registered_paths)
            marker = '[MINED]' if already else '[NEW]  '
            print(f"  {marker} {d.name}/  [{py}py/{kb}KB]")
            # Sub-drill for large dirs
            if py > 30 and not already:
                try:
                    for sub in sorted(d.iterdir()):
                        if sub.is_dir() and sub.name not in SKIP_DIRS and not sub.name.startswith('.'):
                            spy, skb = count_py(sub)
                            if spy >= 3:
                                print(f"           {sub.name}/  [{spy}py/{skb}KB]")
                except:
                    pass

print()
print("=" * 70)
print("QUICK CLASS PEEK — new high-value targets")
print("=" * 70)

def peek_classes(folder, limit=8):
    classes = []
    try:
        for f in sorted(folder.rglob('*.py'))[:15]:
            try:
                src = f.read_text(encoding='utf-8', errors='ignore')
                tree = ast.parse(src)
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef):
                        classes.append(node.name)
            except:
                pass
    except:
        pass
    return classes[:limit]

# Spot-check key NEW targets
PEEK_TARGETS = [
    Path(r'S:\MaySkull'),
    Path(r'S:\Parmenion\CodeSkull_IDE'),
    Path(r'S:\Parmenion\MaySkull_Core'),
    Path(r'S:\dev\Veritaxis\omnicopilot\backend\core'),
    Path(r'S:\dev\Veritaxis\agents'),
    Path(r'S:\Stack Template\gamedev\blender_agent'),
    Path(r'S:\Stack Template\gamedev\godot_agent'),
    Path(r'S:\Stack Template\gamedev\gamemaker_agent'),
    Path(r'S:\Stack Template\frameworks\mayskull-edition'),
]

for tgt in PEEK_TARGETS:
    if tgt.exists():
        py, kb = count_py(tgt)
        cls = peek_classes(tgt)
        print(f"\n{tgt.name}/  [{py}py/{kb}KB]")
        if cls:
            print(f"  classes: {', '.join(cls)}")
