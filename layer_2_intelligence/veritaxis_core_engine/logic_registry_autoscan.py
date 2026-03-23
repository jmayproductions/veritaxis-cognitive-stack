import json
import os

from pathlib import Path

# Where your logic files live
logic_dir = Path("logic")
registry_path = logic_dir / "logic_registry.json"

# Step 1: Load or initialize registry
if registry_path.exists():
    with registry_path.open("r", encoding="utf-8") as f:
        registry = json.load(f)
else:
    registry = {}

# Step 2: Scan all .md files recursively
found_files = list(logic_dir.rglob("*.md"))
added, updated, skipped = [], [], []

for file_path in found_files:
    # Derive key from filename (without extension)
    key = file_path.stem
    rel_path = str(file_path.as_posix())

    # Handle naming collision: skip if identical, update if different
    if key in registry:
        if registry[key] != rel_path:
            print(f"[~] Updating: {key}")
            updated.append(key)
        else:
            skipped.append(key)
            continue
    else:
        print(f"[+] Registering: {key}")
        added.append(key)

    registry[key] = rel_path

# Step 3: Save final registry
registry_path.parent.mkdir(parents=True, exist_ok=True)
with registry_path.open("w", encoding="utf-8") as f:
    json.dump(registry, f, indent=2)

print(f"\n✅ Done. {len(added)} added, {len(updated)} updated, {len(skipped)} skipped.")
