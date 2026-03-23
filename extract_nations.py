"""
Extract nation names from nations.md for Phase 25-B Group 5
"""
import re
from pathlib import Path

# Read nations.md
nations_path = Path(__file__).parent / "nations.md"
with open(nations_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Extract nation names
pattern = r'Geopolitical Logic System for:\s*([A-Za-z\s\-&\'\.]+?)(?:\s*â•'|$)'
matches = re.findall(pattern, content, re.IGNORECASE)
nations = sorted(set([m.strip() for m in matches if m.strip()]))

print(f"Total unique nations found: {len(nations)}\n")
print("=" * 60)

# Existing nations in registry
existing = [
    "United States", "Russia", "China", "Israel", "Iran", 
    "Saudi Arabia", "Turkey", "Germany", "United Kingdom", "France",
    "Ukraine", "India", "North Korea", "Pakistan", "Qatar", 
    "UAE", "Brazil", "South Africa"
]

print(f"\nExisting in registry: {len(existing)}")
print(f"Missing: {len(nations) - len(existing)}")
print("\n" + "=" * 60)
print("\nAll nations extracted:")
print("=" * 60)

for i, nation in enumerate(nations, 1):
    status = "✅" if nation in existing or nation.upper() in [e.upper() for e in existing] else "❌"
    print(f"{i:3d}. {status} {nation}")

# Save to file
output_path = Path(__file__).parent / "nations_extracted.txt"
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(f"Total: {len(nations)}\n")
    f.write(f"Existing: {len(existing)}\n")
    f.write(f"Missing: {len(nations) - len(existing)}\n\n")
    for nation in nations:
        status = "EXISTS" if nation in existing or nation.upper() in [e.upper() for e in existing] else "MISSING"
        f.write(f"{status}\t{nation}\n")

print(f"\n\nSaved to: {output_path}")
