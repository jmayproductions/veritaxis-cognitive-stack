"""
Phase 22 Group G — Omni-builder Duplicate Audit
================================================
Scan S:\dev\Veritaxis\omnicopilot\ for subdirectories with Python code.
Check against MODULE_CATALOG to identify already-registered vs. new targets.

Run: py -3.11 p22g_scan.py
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

OMNI = pathlib.Path(r"S:\dev\Veritaxis\omnicopilot")
if not OMNI.exists():
    print(f"Omnicopilot root not found: {OMNI}")
    sys.exit(1)

# Get all subdirectories with .py files
candidates = []
SKIP = {'.venv', 'site-packages', '__pycache__', 'node_modules', '.git', 
        'build', 'dist', '.next', '.pytest_cache', '.mypy_cache'}

for item in sorted(OMNI.iterdir()):
    if not item.is_dir():
        continue
    if item.name.startswith('.') or item.name == '__pycache__':
        continue
    
    # Count py files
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

print(f"Found {len(candidates)} subdirectories with Python code in omnicopilot/\n")

# Also check root-level py files
root_py = [f for f in OMNI.glob('*.py') if f.is_file()]
if root_py:
    root_size = sum(f.stat().st_size for f in root_py)
    candidates.append({
        'name': '<root>',
        'path': OMNI,
        'py_count': len(root_py),
        'size_kb': root_size // 1024
    })
    print(f"Found {len(root_py)} Python files at omnicopilot root\n")

# Check against catalog
already_registered = []
new_targets = []

for c in candidates:
    name = c['name']
    found = False
    
    # Normalize name for matching
    name_norm = name.lower().replace('_', '').replace('-', '').replace('.', '')
    
    # Special handling for root
    if name == '<root>':
        # Check if omnicopilot itself is registered
        for k, v in CATALOG.items():
            if 'omnicopilot' in k.lower() or 'omnicopilot' in v['path'].lower():
                already_registered.append({
                    'dir': name,
                    'catalog_key': k,
                    'path': v['path']
                })
                found = True
                break
    else:
        # Check subdirectories
        for k, v in CATALOG.items():
            k_lower = k.lower()
            path_lower = v['path'].lower()
            k_norm = k_lower.replace('_', '').replace('-', '').replace('.', '')
            
            # Match on key or path fragments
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
large = [c for c in new_targets if c['py_count'] >= 50 or c['size_kb'] >= 500]
medium = [c for c in new_targets if 10 <= c['py_count'] < 50 or 100 <= c['size_kb'] < 500]
small = [c for c in new_targets if c['py_count'] < 10 and c['size_kb'] < 100]

if large:
    print("="*70)
    print("LARGE (≥50py OR ≥500KB)")
    print("="*70)
    for c in sorted(large, key=lambda x: -x['py_count']):
        print(f"  {c['name']:<40} {c['py_count']:>5}py / {c['size_kb']:>8}KB")
    print()

if medium:
    print("="*70)
    print("MEDIUM (10-49py OR 100-500KB)")
    print("="*70)
    for c in sorted(medium, key=lambda x: -x['py_count']):
        print(f"  {c['name']:<40} {c['py_count']:>5}py / {c['size_kb']:>8}KB")
    print()

if small:
    print("="*70)
    print("SMALL (<10py AND <100KB) — consider skipping")
    print("="*70)
    for c in sorted(small, key=lambda x: -x['py_count']):
        print(f"  {c['name']:<40} {c['py_count']:>5}py / {c['size_kb']:>8}KB")
    print()

print(f"Summary: {len(already_registered)} skip | {len(large)} large | {len(medium)} medium | {len(small)} small")
