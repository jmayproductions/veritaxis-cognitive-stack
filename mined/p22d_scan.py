"""
Phase 22 Group D — Parmenion Duplicate Audit
=============================================
Scan S:\Parmenion\ for subdirectories with Python code.
Check against MODULE_CATALOG to identify already-registered vs. new targets.

KNOWN OVERLAPS (from MEMORY.md):
  - codeskull_agent_backend (already registered)
  - psych_module (already registered)
  - memoir_session_engine (already registered)

Run: py -3.11 p22d_scan.py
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

PARMENION = pathlib.Path(r"S:\Parmenion")
if not PARMENION.exists():
    print(f"Parmenion root not found: {PARMENION}")
    sys.exit(1)

# Get all subdirectories with .py files
candidates = []
for item in sorted(PARMENION.iterdir()):
    if not item.is_dir():
        continue
    if item.name.startswith('.') or item.name == '__pycache__':
        continue
    
    # Count py files (skip .venv)
    py_files = [f for f in item.rglob('*.py') 
                if '.venv' not in str(f) and 'site-packages' not in str(f) 
                and '__pycache__' not in str(f)]
    
    if py_files:
        total_size = sum(f.stat().st_size for f in py_files)
        candidates.append({
            'name': item.name,
            'path': item,
            'py_count': len(py_files),
            'size_kb': total_size // 1024
        })

print(f"Found {len(candidates)} subdirectories with Python code in Parmenion\n")

# Check against catalog
already_registered = []
new_targets = []

for c in candidates:
    name = c['name']
    found = False
    
    # Check if name or fragments appear in catalog
    for k, v in CATALOG.items():
        k_lower = k.lower()
        path_lower = v['path'].lower()
        name_lower = name.lower().replace('_', '').replace('-', '')
        k_norm = k_lower.replace('_', '').replace('-', '')
        
        # Match on key or path fragments
        if name_lower in k_norm or k_norm in name_lower:
            already_registered.append({
                'dir': name,
                'catalog_key': k,
                'path': v['path']
            })
            found = True
            break
        
        # Also check path fragments
        path_parts = [p.lower().replace('_', '').replace('-', '') 
                      for p in path_lower.split('/')]
        if any(name_lower in p or p in name_lower for p in path_parts):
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
for item in already_registered:
    print(f"  {item['dir']:<40} → {item['catalog_key']}")
    print(f"    path: {item['path']}")
print(f"\nTotal: {len(already_registered)} dirs already in catalog\n")

print("="*70)
print("NOT YET REGISTERED (potential new targets)")
print("="*70)
for c in sorted(new_targets, key=lambda x: -x['py_count']):
    print(f"  {c['name']:<40} {c['py_count']:>4}py / {c['size_kb']:>6}KB")
print(f"\nTotal: {len(new_targets)} new candidates\n")

# Filter by size/importance
significant = [c for c in new_targets if c['py_count'] >= 3 or c['size_kb'] >= 10]
trivial = [c for c in new_targets if c['py_count'] < 3 and c['size_kb'] < 10]

if significant:
    print("="*70)
    print("SIGNIFICANT CANDIDATES (≥3 py OR ≥10KB)")
    print("="*70)
    for c in sorted(significant, key=lambda x: -x['py_count']):
        print(f"  {c['name']:<40} {c['py_count']:>4}py / {c['size_kb']:>6}KB")
    print()

if trivial:
    print("="*70)
    print("TRIVIAL CANDIDATES (<3 py AND <10KB) — consider skipping")
    print("="*70)
    for c in sorted(trivial, key=lambda x: -c['py_count']):
        print(f"  {c['name']:<40} {c['py_count']:>4}py / {c['size_kb']:>6}KB")
    print()

print(f"Summary: {len(already_registered)} skip | {len(significant)} mine | {len(trivial)} trivial")
