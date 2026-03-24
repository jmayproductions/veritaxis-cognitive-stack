"""Phase 29 Git Push Script"""
import subprocess
import os

REPO = r'S:\Stack Template\module_bench\thinking_module\thinking_types'
RESULT = os.path.join(REPO, 'phase29_push_result.txt')

def run(cmd, cwd=REPO):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, shell=True)
    return r.returncode, r.stdout.strip(), r.stderr.strip()

lines = []

# Status check
rc, out, err = run('git status --short')
lines.append(f'== git status == RC={rc}')
lines.append(out[:2000] if out else '(clean)')

# Add all
rc, out, err = run('git add -A')
lines.append(f'== git add -A == RC={rc}')
if err:
    lines.append(f'STDERR: {err[:500]}')

# Commit
msg = 'feat: Phase 29 - 81 new modules (278 total) | v2.3.0'
rc, out, err = run(f'git commit -m "{msg}"')
lines.append(f'== git commit == RC={rc}')
lines.append(out[:1000] if out else '')
if err:
    lines.append(f'STDERR: {err[:500]}')

# Push
rc, out, err = run('git push origin master')
lines.append(f'== git push == RC={rc}')
lines.append(out[:1000] if out else '')
if err:
    lines.append(f'PUSH STDERR: {err[:1000]}')

# Final log
rc2, out2, err2 = run('git log --oneline -3')
lines.append(f'== git log == RC={rc2}')
lines.append(out2)

result_text = '\n'.join(lines)
with open(RESULT, 'w', encoding='utf-8') as f:
    f.write(result_text)

print(result_text)
