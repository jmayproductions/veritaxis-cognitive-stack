"""
Phase 22 Group A — Deep scan: GameDev Engine Layer
Targets: blender_agent, unity_agent, unreal_agent, godot_agent, gamedev_system
"""
import ast
from pathlib import Path

TARGETS = {
    "blender_agent": Path(r"S:\Stack Template\gamedev\blender_agent"),
    "unity_agent":   Path(r"S:\Stack Template\gamedev\unity_agent"),
    "unreal_agent":  Path(r"S:\Stack Template\gamedev\unreal_agent"),
    "godot_agent":   Path(r"S:\Stack Template\gamedev\godot_agent"),
    "gamedev_system": Path(r"S:\Stack Template\gamedev\gamedev_system"),
}

SKIP = {"__pycache__", ".git", "node_modules", "tests", "test"}

def get_classes(folder, max_files=40):
    classes = []
    try:
        for f in sorted(folder.rglob("*.py"))[:max_files]:
            if any(s in f.parts for s in SKIP):
                continue
            try:
                src = f.read_text(encoding="utf-8", errors="ignore")
                tree = ast.parse(src)
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef):
                        classes.append(node.name)
            except:
                pass
    except:
        pass
    return list(dict.fromkeys(classes))  # dedupe preserving order

def subdir_summary(folder):
    """Return list of (subdir_name, pycount, kb)"""
    result = []
    try:
        for d in sorted(folder.iterdir()):
            if d.is_dir() and d.name not in SKIP and not d.name.startswith("."):
                try:
                    pys = list(d.rglob("*.py"))
                    kb = sum(f.stat().st_size for f in pys) // 1024
                    if pys:
                        result.append((d.name, len(pys), kb))
                except:
                    pass
    except:
        pass
    return result

print("=" * 70)
print("PHASE 22 GROUP A — DEEP SCAN")
print("=" * 70)

for name, path in TARGETS.items():
    if not path.exists():
        print(f"\n[MISSING] {name}: {path}")
        continue

    pys = list(path.rglob("*.py"))
    kb = sum(f.stat().st_size for f in pys) // 1024
    print(f"\n{'─'*60}")
    print(f"TARGET: {name}  [{len(pys)}py / {kb}KB]")
    print(f"Path: {path}")

    subdirs = subdir_summary(path)
    if subdirs:
        print("  Subdirs:")
        for sname, spy, skb in subdirs:
            print(f"    {sname}/  [{spy}py/{skb}KB]")

    classes = get_classes(path, max_files=60)
    print(f"  Classes ({len(classes)} found): {', '.join(classes[:30])}")
    if len(classes) > 30:
        print(f"    ...+{len(classes)-30} more")

print()
print("=" * 70)
print("GAMEDEV_SYSTEM subdir breakdown")
print("=" * 70)
gds = Path(r"S:\Stack Template\gamedev\gamedev_system")
for sub in sorted(gds.iterdir()):
    if sub.is_dir() and sub.name not in SKIP:
        pys = list(sub.rglob("*.py"))
        kb = sum(f.stat().st_size for f in pys) // 1024
        cls = get_classes(sub, max_files=20)
        print(f"\n  {sub.name}/  [{len(pys)}py/{kb}KB]")
        print(f"  classes: {', '.join(cls[:12])}")
