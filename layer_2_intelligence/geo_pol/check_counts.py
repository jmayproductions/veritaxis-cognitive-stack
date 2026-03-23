"""Check for duplicates and count by entity type."""

import sys
from pathlib import Path
from collections import Counter

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from layer_2_intelligence.geo_pol.nations_registry import REGISTRY
from layer_2_intelligence.geo_pol.models.entity import EntityType

all_entities = list(REGISTRY.values())

# Count by entity type
by_type = {}
for entity in all_entities:
    if hasattr(entity, 'entity_type'):
        etype = str(entity.entity_type)
        by_type[etype] = by_type.get(etype, 0) + 1

print("Entities by type:")
for etype, count in sorted(by_type.items()):
    print(f"  {etype}: {count}")

# Get country entities
countries = [e for e in all_entities if hasattr(e, 'entity_type') and e.entity_type == EntityType.COUNTRY]
print(f"\nTotal COUNTRY entities: {len(countries)}")

# Check for duplicates
names = [e.name for e in countries if hasattr(e, 'name')]
name_counts = Counter(names)
duplicates = [(name, count) for name, count in name_counts.items() if count > 1]

if duplicates:
    print("\nDuplicate country names:")
    for name, count in duplicates:
        print(f"  {name}: appears {count} times")
else:
    print("\n✓ No duplicate country names")

print(f"\nUnique country names: {len(set(names))}")
print(f"Total registry entries: {len(REGISTRY)}")
print(f"Total entity objects: {len(all_entities)}")
