"""Group B duplicate audit — S:\Stack Template\frameworks\old_frameworks\ vs catalog"""
import sys, pathlib
sys.path.insert(0, r'S:\Stack Template\module_bench\thinking_module\thinking_types')
for m in ['bootstrap', 'integration_bridge']:
    if m in sys.modules:
        del sys.modules[m]
import bootstrap as bs

CAT = bs.MODULE_CATALOG
ROOT = pathlib.Path(r'S:\Stack Template\frameworks\old_frameworks')

print('=== Group B: old_frameworks subdir audit ===\n')
for d in sorted(ROOT.iterdir()):
    if not d.is_dir():
        continue
    pycount = len(list(d.rglob('*.py')))
    kb = sum(f.stat().st_size for f in d.rglob('*.py')) // 1024
    # check for any catalog match on name or path fragment
    needle = d.name.lower().replace('-', '_').replace(' ', '_').replace('+', 'p')
    hits = {k: v['path'] for k, v in CAT.items()
            if needle[:12] in k.lower() or needle[:12] in v.get('path', '').lower()
            or d.name.lower()[:12] in v.get('path', '').lower()}
    flag = '  ✅ REGISTERED: ' + str(list(hits.keys())) if hits else '  ❌ NOT YET REGISTERED'
    print(f'{d.name:<50s}  {pycount:5d}py  {kb:7d}KB{flag}')
    if hits:
        for k, p in hits.items():
            print(f'   └─ {k} → {p}')
