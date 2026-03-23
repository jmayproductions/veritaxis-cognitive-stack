import json
import os

# Path to logic registry
registry_path = os.path.join("logic", "logic_registry.json")

# Define all logic modules you want to ensure are registered
logic_entries = {
    "ESA-100+": "logic/ethics/esa_schema.md",
    "NPRS": "logic/narrative/nprs_schema.md",
    "Politigon": "logic/politigon/politigon_logic.md",
    "CrossSystemIndices": "logic/politigon/cross_system_indices.md",
    "GeoIsraelNarrativeCore": "logic/geopolitics/israel_narrative_core.md",
    "CyberEthicsFramework": "logic/cybersecurity/cyber_ethics_framework.md",
    "PixelArtCoreLogic": "logic/pixelart/pixelart_core_logic.md"
}

# Load or initialize the registry
if os.path.exists(registry_path):
    with open(registry_path, "r", encoding="utf-8") as f:
        registry = json.load(f)
else:
    registry = {}

# Track updates
added, updated, skipped = [], [], []

# Apply entries
for name, path in logic_entries.items():
    if name in registry:
        if registry[name] != path:
            print(f"[~] Overwriting logic entry: {name}")
            updated.append(name)
        else:
            skipped.append(name)
            continue
    else:
        print(f"[+] Adding new logic entry: {name}")
        added.append(name)
    registry[name] = path

# Ensure directory exists
os.makedirs(os.path.dirname(registry_path), exist_ok=True)

# Save the updated registry
with open(registry_path, "w", encoding="utf-8") as f:
    json.dump(registry, f, indent=2)

print(f"\n✅ Update complete: {len(added)} added, {len(updated)} updated, {len(skipped)} skipped.")
