"""
Universal Phase Mining Template — p23+_scan.py
==============================================
Reusable scanning template for future Phase 23+ mining groups.

USAGE:
  py -3.11 p23x_scan.py <workspace_root> <group_name> [--skip-subdirs] [--min-py 3]

EXAMPLE:
  py -3.11 p23a_scan.py "S:\MaySkull\codebase" "MaySkull-Codebase" --min-py 10

This script:
1. Recursively scans workspace_root for Python files
2. Identifies subdirectories with code
3. Checks against catalog for duplicates
4. Categorizes by size/importance
5. Outputs summary for decision-making
"""
import pathlib, sys, argparse

def scan_workspace(root: pathlib.Path, skip_subdirs: set = None, min_py: int = 1):
    """
    Scan workspace and return list of candidates.
    
    Args:
        root: Root directory to scan
        skip_subdirs: Set of subdirectory names to skip (e.g., {'.venv', 'tests'})
        min_py: Minimum number of .py files to consider (default 1)
    
    Returns:
        List of dicts: {'name', 'path', 'py_count', 'size_kb', 'py_files'}
    """
    if skip_subdirs is None:
        skip_subdirs = {'.venv', 'site-packages', '__pycache__', 'node_modules', 
                        '.git', 'build', 'dist', '.next', '.pytest_cache', '.mypy_cache',
                        'tests', 'test', 'examples', 'docs', 'benchmarks', 'data'}
    
    candidates = []
    
    for item in sorted(root.iterdir()):
        if not item.is_dir():
            continue
        if item.name.startswith('.') or item.name in skip_subdirs:
            continue
        
        # Count py files
        py_files = []
        for f in item.rglob('*.py'):
            if not any(s in str(f) for s in {'venv', 'site-packages', '__pycache__'}):
                py_files.append(f)
        
        if len(py_files) >= min_py:
            total_size = sum(f.stat().st_size for f in py_files)
            candidates.append({
                'name': item.name,
                'path': item,
                'py_count': len(py_files),
                'size_kb': total_size // 1024,
                'py_files': py_files
            })
    
    return candidates

def check_catalog(candidates, catalog):
    """Check candidates against catalog for duplicates."""
    already_registered = []
    new_targets = []
    
    for c in candidates:
        name = c['name']
        found = False
        name_norm = name.lower().replace('_', '').replace('-', '').replace('.', '')
        
        for k, v in catalog.items():
            k_norm = k.lower().replace('_', '').replace('-', '').replace('.', '')
            path_norm = v['path'].lower().replace('_', '').replace('-', '')
            
            if name_norm in k_norm or k_norm in name_norm:
                already_registered.append({
                    'dir': name,
                    'catalog_key': k,
                    'catalog_path': v['path']
                })
                found = True
                break
            
            # Path fragment check
            path_parts = [p.lower().replace('_', '').replace('-', '') 
                         for p in path_norm.split('/') if p]
            if any(name_norm in p or p in name_norm for p in path_parts):
                already_registered.append({
                    'dir': name,
                    'catalog_key': k,
                    'catalog_path': v['path']
                })
                found = True
                break
        
        if not found:
            new_targets.append(c)
    
    return already_registered, new_targets

def report(group_name, already_registered, new_targets):
    """Print formatted report."""
    print(f"\n{'='*70}")
    print(f"PHASE 23+ GROUP SCAN: {group_name}")
    print(f"{'='*70}")
    
    print(f"\nALREADY REGISTERED: {len(already_registered)}")
    for item in sorted(already_registered, key=lambda x: x['dir']):
        print(f"  {item['dir']:<50} → {item['catalog_key']}")
    
    print(f"\nNEW TARGETS: {len(new_targets)}")
    for c in sorted(new_targets, key=lambda x: -x['py_count']):
        print(f"  {c['name']:<50} {c['py_count']:>5}py / {c['size_kb']:>8}KB")
    
    # Categorize
    massive = [c for c in new_targets if c['py_count'] >= 500 or c['size_kb'] >= 5000]
    large = [c for c in new_targets if 100 <= c['py_count'] < 500 or 1000 <= c['size_kb'] < 5000]
    medium = [c for c in new_targets if 20 <= c['py_count'] < 100 or 200 <= c['size_kb'] < 1000]
    small = [c for c in new_targets if c['py_count'] < 20 and c['size_kb'] < 200]
    
    if massive:
        print(f"\nMASSIVE (≥500py OR ≥5MB): {len(massive)} — defer or cherry-pick")
        for c in sorted(massive, key=lambda x: -x['py_count']):
            print(f"  {c['name']:<50} {c['py_count']:>5}py")
    
    if large:
        print(f"\nLARGE (100-499py OR 1-5MB): {len(large)}")
        for c in sorted(large, key=lambda x: -x['py_count']):
            print(f"  {c['name']:<50} {c['py_count']:>5}py")
    
    if medium:
        print(f"\nMEDIUM (20-99py OR 200KB-1MB): {len(medium)} — good candidates")
        for c in sorted(medium, key=lambda x: -c['py_count']):
            print(f"  {c['name']:<50} {c['py_count']:>5}py")
    
    if small:
        print(f"\nSMALL (<20py AND <200KB): {len(small)}")
        for c in sorted(small, key=lambda x: -c['py_count']):
            print(f"  {c['name']:<50} {c['py_count']:>5}py")
    
    print(f"\n{'='*70}")
    print(f"Summary: {len(already_registered)} skip | {len(massive)} massive | "
          f"{len(large)} large | {len(medium)} medium | {len(small)} small")
    print(f"{'='*70}\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Universal workspace scanning template")
    parser.add_argument("workspace_root", help="Root directory to scan")
    parser.add_argument("--group-name", default="Custom Group", help="Display name for group")
    parser.add_argument("--skip-subdirs", nargs='+', default=[], help="Additional subdirs to skip")
    parser.add_argument("--min-py", type=int, default=1, help="Minimum Python files threshold")
    
    args = parser.parse_args()
    
    root = pathlib.Path(args.workspace_root)
    if not root.exists():
        print(f"[ERROR] Root not found: {root}")
        sys.exit(1)
    
    # Load catalog
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    try:
        import bootstrap
        catalog = bootstrap.MODULE_CATALOG
    except Exception as e:
        print(f"[ERROR] Failed to load catalog: {e}")
        sys.exit(1)
    
    # Scan
    skip = {'.venv', 'site-packages', '__pycache__', 'node_modules', '.git', 
            'build', 'dist', '.next', '.pytest_cache', '.mypy_cache', 
            'tests', 'test', 'examples', 'docs', 'benchmarks', 'data'}
    if args.skip_subdirs:
        skip.update(args.skip_subdirs)
    
    candidates = scan_workspace(root, skip_subdirs=skip, min_py=args.min_py)
    already_reg, new_tgt = check_catalog(candidates, catalog)
    
    # Report
    report(args.group_name, already_reg, new_tgt)
