"""
Phase 22 Group E — Extracted Libs Duplicate Audit
==================================================
Scan S:\Parmenion\extracted\ for unzipped reference libraries.
Check against MODULE_CATALOG to identify already-registered vs. new targets.

Expected candidates:
  - crewAI
  - semantic-kernel
  - autogen
  - haystack
  - langgraph
  - lobe-chat / lobe-ui / lobe-icons
  - langchain
  - LLaVA
  - llm-reasoners
  - continue
  - vscode

Run: py -3.11 p22e_scan.py
"""
import pathlib, sys

BASE = pathlib.Path(__file__).parent
sys.path.insert(0, str(BASE))

try:
    import bootstrap as bs
    CATALOG = bs.MODULE_CATALOG
except Exception as e:
    print(f"Failed to import bootstrap: {e}")
    sys.exit(1)

EXTRACTED = pathlib.Path(r"S:\Parmenion\extracted")
if not EXTRACTED.exists():
    print(f"Extracted root not found: {EXTRACTED}")
    sys.exit(1)

# Get all subdirectories with .py files
candidates = []
for item in sorted(EXTRACTED.iterdir()):
    if not item.is_dir():
        continue
    if item.name.startswith('.') or item.name == '__pycache__':
        continue
    
    # Count py files (skip .venv, node_modules, build artifacts)
    SKIP = {'.venv', 'site-packages', '__pycache__', 'node_modules', '.git', 
            'build', 'dist', '.next', '.pytest_cache', '.mypy_cache'}
    py_files = [f for f in item.rglob('*.py') 
                if not any(s in str(f) for s in SKIP)]
    
    if py_files:
        total_size = sum(f.stat().st_size for f in py_files)
        candidates.append({
            'name': item.name,
            'path': item,
            'py_count': len(py_files),
            'size_kb': total_size // 1024
        })

print(f"Found {len(candidates)} subdirectories with Python code in extracted/\n")

# Check against catalog
already_registered = []
new_targets = []

for c in candidates:
    name = c['name']
    found = False
    
    # Normalize name for matching
    name_norm = name.lower().replace('_', '').replace('-', '').replace('.', '')
    
    for k, v in CATALOG.items():
        k_lower = k.lower()
        path_lower = v['path'].lower()
        k_norm = k_lower.replace('_', '').replace('-', '').replace('.', '')
        
        # Match on key fragments
        if name_norm in k_norm or k_norm in name_norm:
            already_registered.append({
                'dir': name,
                'catalog_key': k,
                'path': v['path']
            })
            found = True
            break
        
        # Check path fragments
        path_parts = [p.lower().replace('_', '').replace('-', '').replace('.', '') 
                      for p in path_lower.split('/') if p]
        if any(name_norm in p or p in name_norm for p in path_parts):
            already_registered.append({
                'dir': name,
                'catalog_key': k,
                'path': v['path']
            })
            found = True
            break
    
    if not found:
        new_targets.append(c)

# Report
print("="*70)
print("ALREADY REGISTERED (SKIP)")
print("="*70)
for item in sorted(already_registered, key=lambda x: x['dir']):
    print(f"  {item['dir']:<40} → {item['catalog_key']}")
    print(f"    catalog path: {item['path']}")
print(f"\nTotal: {len(already_registered)} dirs already in catalog\n")

print("="*70)
print("NOT YET REGISTERED (potential new targets)")
print("="*70)
for c in sorted(new_targets, key=lambda x: -x['py_count']):
    print(f"  {c['name']:<40} {c['py_count']:>5}py / {c['size_kb']:>8}KB")
print(f"\nTotal: {len(new_targets)} new candidates\n")

# Categorize by size
massive = [c for c in new_targets if c['py_count'] >= 500 or c['size_kb'] >= 5000]
large = [c for c in new_targets if 100 <= c['py_count'] < 500 or 1000 <= c['size_kb'] < 5000]
medium = [c for c in new_targets if 20 <= c['py_count'] < 100 or 200 <= c['size_kb'] < 1000]
small = [c for c in new_targets if c['py_count'] < 20 and c['size_kb'] < 200]

if massive:
    print("="*70)
    print("MASSIVE (≥500py OR ≥5MB) — DEFER, cherry-pick later")
    print("="*70)
    for c in sorted(massive, key=lambda x: -x['py_count']):
        print(f"  {c['name']:<40} {c['py_count']:>5}py / {c['size_kb']:>8}KB")
    print()

if large:
    print("="*70)
    print("LARGE (100-499py OR 1-5MB) — bundle/cherry-pick")
    print("="*70)
    for c in sorted(large, key=lambda x: -x['py_count']):
        print(f"  {c['name']:<40} {c['py_count']:>5}py / {c['size_kb']:>8}KB")
    print()

if medium:
    print("="*70)
    print("MEDIUM (20-99py OR 200KB-1MB) — good candidates")
    print("="*70)
    for c in sorted(medium, key=lambda x: -x['py_count']):
        print(f"  {c['name']:<40} {c['py_count']:>5}py / {c['size_kb']:>8}KB")
    print()

if small:
    print("="*70)
    print("SMALL (<20py AND <200KB)")
    print("="*70)
    for c in sorted(small, key=lambda x: -x['py_count']):
        print(f"  {c['name']:<40} {c['py_count']:>5}py / {c['size_kb']:>8}KB")
    print()

print(f"Summary: {len(already_registered)} skip | {len(massive)} defer | "
      f"{len(large)} large | {len(medium)} medium | {len(small)} small")
