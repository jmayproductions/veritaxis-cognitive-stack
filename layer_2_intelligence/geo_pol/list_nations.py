"""List all nations in registry to find missing one."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from layer_2_intelligence.geo_pol.nations_registry import REGISTRY

nations = sorted(set(e.name for e in REGISTRY.values() if hasattr(e, 'name')))

print(f"Total unique nations: {len(nations)}\n")
print("All nations:")
for i, nation in enumerate(nations, 1):
    print(f"{i:3d}. {nation}")

# Expected 69 new nations
expected_new = [
    "Afghanistan", "Albania", "Andorra", "Antigua and Barbuda", "Argentina",
    "Armenia", "Australia", "Austria", "Azerbaijan", "Bahamas", "Bahrain",
    "Bangladesh", "Barbados", "Belarus", "Belgium", "Belize", "Benin",
    "Bhutan", "Bolivia", "Botswana", "Brunei", "Bulgaria", "Burkina Faso",
    "Burundi", "Cabo Verde", "Cambodia", "Cameroon", "Central African Republic",
    "Chad", "Chile", "Colombia", "Comoros", "Costa Rica", "Croatia",
    "Czech Republic", "Democratic Republic of the Congo", "Denmark", "Djibouti",
    "Dominica", "Dominican Republic", "Ecuador", "Egypt", "El Salvador",
    "Equatorial Guinea", "Eritrea", "Estonia", "Eswatini", "Fiji", "Finland",
    "Gabon", "Georgia", "Ghana", "Greece", "Grenada", "Guatemala", "Guinea",
    "Guinea-Bissau", "Guyana", "Haiti", "Honduras", "Indonesia", "Iraq",
    "Ireland", "Italy", "Ivory Coast", "Jamaica", "Japan", "Jordan",
    "Kazakhstan", "Kenya", "Kiribati", "Kuwait", "Kyrgyzstan", "Laos", "Latvia ",
    "Lebanon", "Lesotho", "Liberia", "Libya", "Liechtenstein", "Netherlands",
    "Poland", "Portugal", "South Korea", "Spain", "The Gambia"
]

print(f"\n\nExpected new nations: {len(expected_new)}")
current_nations = set(nations)
missing = [n for n in expected_new if n not in current_nations]

if missing:
    print(f"\nMissing nations ({len(missing)}):")
    for n in missing:
        print(f"  - {n}")
else:
    print("\n✓ All expected new nations present")
