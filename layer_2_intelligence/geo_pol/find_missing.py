"""Find which nation from the expected 111 is missing."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from layer_2_intelligence.geo_pol.nations_registry import REGISTRY

# Original 42 expected nations
original_42 = [
    "United States", "China", "Russia", "Israel", "Iran", "Saudi Arabia",
    "Turkey", "Germany", "United Kingdom", "France", "Ukraine", "India",
    "Pakistan", "North Korea", "Brazil", "South Africa", "Qatar", "UAE",
    "Afghanistan", "Albania", "Andorra", "Argentina", "Austria", "Bahamas",
    "Bahrain", "Bangladesh", "Barbados", "Belarus", "Belgium", "Belize",
    "Benin", "Bhutan", "Bolivia", "Bosnia and Herzegovina", "Botswana", "Brunei",
    "Mexico", "Nigeria", "Philippines", "Singapore", "Taiwan", "Vietnam"
]

# New 69 nations
new_69 = [
    "Bulgaria", "Burkina Faso", "Burundi", "Cabo Verde", "Cambodia", "Cameroon",
    "Central African Republic", "Chad", "Chile", "Colombia", "Comoros",
    "Costa Rica", "Croatia", "Czech Republic", "Democratic Republic of the Congo",
    "Denmark", "Djibouti", "Dominica", "Dominican Republic", "Ecuador", "Egypt",
    "El Salvador", "Equatorial Guinea", "Eritrea", "Estonia", "Eswatini", "Fiji",
    "Finland", "Gabon", "Georgia", "Ghana", "Greece", "Grenada", "Guatemala",
    "Guinea", "Guinea-Bissau", "Guyana", "Haiti", "Honduras", "Indonesia",
    "Iraq", "Ireland", "Italy", "Ivory Coast", "Jamaica", "Japan", "Jordan",
    "Kazakhstan", "Kenya", "Kiribati", "Kuwait", "Kyrgyzstan", "Laos", "Latvia",
    "Lebanon", "Lesotho", "Liberia", "Libya", "Liechtenstein",
    "Netherlands", "Poland", "Portugal", "South Korea", "Spain", "The Gambia",
    "Antigua and Barbuda", "Armenia", "Australia", "Azerbaijan"
]

all_expected = original_42 + new_69

print(f"Expected total: {len(all_expected)}")
print(f"Expected original: {len(original_42)}")
print(f"Expected new: {len(new_69)}")

# Get current nations
current_nations = set(e.name for e in REGISTRY.values() if hasattr(e, 'name') and hasattr(e, 'entity_type') and str(e.entity_type) == 'EntityType.COUNTRY')

print(f"\nCurrent nations: {len(current_nations)}")

# Find missing
missing = sorted([n for n in all_expected if n not in current_nations])

if missing:
    print(f"\nMissing nations ({len(missing)}):")
    for n in missing:
        in_orig = "ORIGINAL" if n in original_42 else "NEW"
        print(f"  - {n} ({in_orig})")
else:
    print("\n✓ All expected nations present!")

# Find extra (shouldn't be any)
extra = sorted([n for n in current_nations if n not in all_expected])
if extra:
    print(f"\nUnexpected nations in registry ({len(extra)}):")
    for n in extra:
        print(f"  +{n}")
