"""Group C duplicate scan + S:\MaySkull directory map"""
import sys, pathlib
sys.path.insert(0, r'S:\Stack Template\module_bench\thinking_module\thinking_types')
for m in ['bootstrap', 'integration_bridge']:
    if m in sys.modules:
        del sys.modules[m]
import bootstrap as bs

CAT = bs.MODULE_CATALOG

print('=== S:\\MaySkull directory overview ===')
mroot = pathlib.Path(r'S:\MaySkull')
for d in sorted(mroot.iterdir()):
    if d.is_dir():
        pycount = len(list(d.rglob('*.py')))
        kb = sum(f.stat().st_size for f in d.rglob('*.py')) // 1024
        print(f'  {d.name:<35s}  {pycount:4d}py  {kb:6d}KB')

print()
print('=== Catalog entries whose path contains mayskull/coding_agent/pixel_synth ===')
for k in sorted(CAT.keys()):
    p = CAT[k].get('path', '').lower()
    if any(x in p for x in ['mayskull', 'coding_agent', 'core_system', 'pixel_synth', 'vscode_mode', 'services']):
        print(f'  {k:<45s}  {CAT[k]["path"]}')

print()
print('=== Checking specific Group C targets ===')
checks = [
    ('S:\\MaySkull\\coding_agents',  'coding_agents'),
    ('S:\\MaySkull\\core_system',    'core_system'),
    ('S:\\MaySkull\\codebase',       'codebase'),
    ('S:\\MaySkull\\services',       'services'),
    ('S:\\MaySkull\\pixel_synth',    'pixel_synth'),
]
for phys, keyword in checks:
    hit = [k for k,v in CAT.items() if keyword in v.get('path','').lower() or keyword in k.lower()]
    status = 'REGISTERED: ' + str(hit) if hit else 'NOT YET REGISTERED'
    exists = pathlib.Path(phys).exists()
    print(f'  {phys:<40s}  exists={exists}  {status}')
