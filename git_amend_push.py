"""Amend the last commit to remove the hardcoded API key, then push."""
import subprocess, os

REPO = r'S:\Stack Template\module_bench\thinking_module\thinking_types'
RESULT = os.path.join(REPO, 'git_amend_push_result.txt')
lines = []

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=REPO)
    lines.append(f"CMD: {' '.join(cmd)}")
    lines.append(f"RC:  {r.returncode}")
    lines.append((r.stdout + r.stderr).strip()[:1500])
    lines.append('---')
    return r.returncode

# Stage the fix
run(['git', 'add', 'layer_2_intelligence/logic_forge/logic_forge_FINAL.py'])

# Amend the commit (no edit, keep same message)
run(['git', 'commit', '--amend', '--no-edit'])

# Push
run(['git', 'push', 'origin', 'master'])

# Final log
run(['git', 'log', '--oneline', '-3'])

with open(RESULT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))
print("DONE")
