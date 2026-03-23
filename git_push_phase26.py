"""
Phase 26 git operations — runs cleanly via subprocess, no PS prompt pollution.
Writes results to git_push_phase26_result.txt
"""
import subprocess
import sys
import os

REPO = r'S:\Stack Template\module_bench\thinking_module\thinking_types'
RESULT = os.path.join(REPO, 'git_push_phase26_result.txt')

lines = []

def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=REPO, **kw)
    out = (r.stdout + r.stderr).strip()
    lines.append(f"CMD: {' '.join(cmd)}")
    lines.append(f"RC:  {r.returncode}")
    lines.append(out[:2000] if out else '(no output)')
    lines.append('---')
    return r.returncode, out

# 1. Check current HEAD
rc, out = run(['git', 'log', '--oneline', '-3'])
lines.append(f"HEAD LOG: {out[:300]}")
lines.append('---')

# 2. Check what's tracked in layer_2_intelligence
rc, out = run(['git', 'ls-files', 'layer_2_intelligence'])
tracked_count = len([l for l in out.splitlines() if l.strip()])
lines.append(f"TRACKED in layer_2_intelligence: {tracked_count} files")
lines.append('---')

# 3. Force-add layer_2_intelligence
rc, out = run(['git', 'add', '-f', 'layer_2_intelligence/'])
lines.append(f"git add layer_2_intelligence: RC={rc}")
lines.append('---')

# 4. Add everything else
rc, out = run(['git', 'add', '-A'])
lines.append(f"git add -A: RC={rc}")
lines.append('---')

# 5. Check staged count
rc, out = run(['git', 'diff', '--cached', '--stat'])
staged_lines = [l for l in out.splitlines() if 'file' in l or 'insertion' in l or 'deletion' in l]
lines.append(f"STAGED STAT: {chr(10).join(staged_lines[-3:])}")
lines.append('---')

# 6. Commit
commit_msg = (
    "feat: Phase 26 - 11 new modules + v2.0 doc refresh (114 modules)\n\n"
    "New modules: kinematic_intelligence (6f), influence_ops (8f), rag_infrastructure (6f),\n"
    "social_media_intel (5f), risk_audit_engine (7f), logic_forge (4f), llm_dev_toolkit (3f),\n"
    "religious_media_analysis (2f), data_visualization_engine (14f), production_ops (16f),\n"
    "neural_puppet_system (6f) -- 77 files total\n\n"
    "Doc refresh: BOOT.md README.md MEMORY.md START_HERE.md INDEX.md NEXT_STEPS.md\n"
    "MINING_ROADMAP.md CLAUDE.md STACK_INDEX.md updated to v2.0.0 (114 modules)\n"
    "Registry expanded: 103 -> 114 modules"
)
rc, out = run(['git', 'commit', '-m', commit_msg])
lines.append(f"COMMIT RC={rc}: {out[:500]}")
lines.append('---')

# 7. Push
rc, out = run(['git', 'push', 'origin', 'master'])
lines.append(f"PUSH RC={rc}: {out[:500]}")
lines.append('---')

# 8. Final HEAD
rc, out = run(['git', 'log', '--oneline', '-3'])
lines.append(f"FINAL HEAD: {out[:300]}")
lines.append('---')

# Write results
with open(RESULT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

print(f"DONE — results written to {RESULT}")
