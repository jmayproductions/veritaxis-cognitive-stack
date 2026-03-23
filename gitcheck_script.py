import subprocess, sys, os

repo = r'S:\Stack Template\module_bench\thinking_module\thinking_types'
out_path = r'S:\Stack Template\module_bench\thinking_module\thinking_types\gitcheck.txt'

def run(args):
    return subprocess.run(args, capture_output=True, text=True, cwd=repo)

# Step 1: git add layer_2_intelligence
print("Adding layer_2_intelligence...")
r_add = run(['git', 'add', 'layer_2_intelligence'])
print(f"  add exit: {r_add.returncode}, err: {r_add.stderr[:100]}")

# Step 2: Check staged count
r_staged = run(['git', 'diff', '--cached', '--name-only'])
staged_files = r_staged.stdout.strip().splitlines()
print(f"  staged: {len(staged_files)} files")

# Step 3: HEAD vs origin
r_head = run(['git', 'rev-parse', 'HEAD'])
r_origin = run(['git', 'rev-parse', 'origin/master'])

# Step 4: Write results
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(f"ADD_EXIT: {r_add.returncode}\n")
    f.write(f"ADD_ERR: {r_add.stderr[:200]}\n")
    f.write(f"STAGED_NEW_FILES: {len(staged_files)}\n")
    if staged_files:
        f.write("FIRST_10_STAGED:\n")
        for sf in staged_files[:10]:
            f.write(f"  {sf}\n")
    f.write(f"HEAD: {r_head.stdout.strip()}\n")
    f.write(f"ORIGIN: {r_origin.stdout.strip()}\n")
    f.write(f"PUSHED: {r_head.stdout.strip() == r_origin.stdout.strip()}\n")

print(f"Written to {out_path}")

