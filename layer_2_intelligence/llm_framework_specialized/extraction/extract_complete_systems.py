"""
ROBUST GAME SYSTEM EXTRACTOR - Split by object boundaries.
"""

import json
from pathlib import Path
from collections import defaultdict

schema_path = Path("config/game_system_styles_schema.json")

print("="*80)
print("EXTRACTING ALL GAME SYSTEMS")
print("="*80 + "\n")

with open(schema_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Split by }{ pattern (where objects are separated)
# Add back the braces
raw_objects = content.replace('}\n{', '}|||SPLIT|||{').split('|||SPLIT|||')

print(f"Found {len(raw_objects)} object candidates\n")

all_systems = []
parse_errors = []

for i, obj_text in enumerate(raw_objects, 1):
    obj_text = obj_text.strip()
    
    # Ensure it starts with { and ends with }
    if not obj_text.startswith('{'):
        obj_text = '{' + obj_text
    if not obj_text.endswith('}'):
        obj_text = obj_text + '}'
    
    try:
        obj = json.loads(obj_text)
        if 'style_id' in obj:
            all_systems.append(obj)
            if i % 10 == 0:
                print(f"  Parsed {i} objects...")
    except json.JSONDecodeError as e:
        parse_errors.append(i)

print(f"\n✓ Successfully parsed {len(all_systems)} systems")
print(f"Parse errors: {len(parse_errors)}\n")

# Deduplicate by style_id
unique_systems = {}
for sys in all_systems:
    sid = sys.get('style_id')
    if sid:
        if sid in unique_systems:
            # Keep the one with more data
            if len(sys) > len(unique_systems[sid]):
                unique_systems[sid] = sys
        else:
            unique_systems[sid] = sys

print(f"Unique systems: {len(unique_systems)}")

# Filter systems with pixel art specs
systems_with_specs = [s for s in unique_systems.values() if 'tech_specs_pixel_art' in s]
print(f"With pixel art specs: {len(systems_with_specs)}\n")

# Sort by era then name
sorted_systems = sorted(unique_systems.values(), key=lambda x: (x.get('era', 'unknown'), x.get('style_id', '')))

# List all
print("="*80)
print("ALL GAME SYSTEMS:")
print("="*80)

for i, sys in enumerate(sorted_systems, 1):
    style_id = sys.get('style_id', 'unknown')
    has_specs = 'tech_specs_pixel_art' in sys
    era = sys.get('era', 'N/A')
    genre = sys.get('genre', [])
    
    marker = "[✓ SPECS]" if has_specs else "[style]  "
    genre_str = ', '.join(genre[:2]) if genre else ''
    
    print(f"{i:3d}. {style_id:45s} {marker} {era:10s} {genre_str}")

# Extract detailed specs
print("\n" + "="*80)
print(f"SYSTEMS WITH PIXEL ART SPECIFICATIONS ({len(systems_with_specs)} total):")
print("="*80)

detailed_specs = []
for sys in sorted(systems_with_specs, key=lambda x: x.get('era', 'unknown')):
    specs = sys['tech_specs_pixel_art']
    detailed = {
        'style_id': sys.get('style_id'),
        'era': sys.get('era'),
        'genre': sys.get('genre', []),
        'resolution': specs.get('resolution'),
        'colors_supported': specs.get('colors_supported'),
        'simultaneous_colors': specs.get('simultaneous_colors'),
        'sprite_limit': specs.get('sprite_limit'),
        'tile_size': specs.get('tile_size'),
        'background_layers': specs.get('background_layers'),
        'scrolling': specs.get('scrolling'),
        'palette': specs.get('palette', {}),
        'pixel_art_recreation_notes': specs.get('pixel_art_recreation_notes', [])
    }
    detailed_specs.append(detailed)
    
    print(f"\n{detailed['style_id'].upper()}:")
    print(f"  Era: {detailed['era']}")
    print(f"  Resolution: {detailed['resolution']}")
    print(f"  Colors: {detailed['colors_supported']}")
    print(f"  Simultaneous: {detailed['simultaneous_colors']}")
    print(f"  Sprites: {detailed['sprite_limit']}")
    print(f"  Tiles: {detailed['tile_size']}")
    print(f"  Layers: {detailed['background_layers']}")
    print(f"  Scrolling: {detailed['scrolling']}")
    if detailed['palette']:
        print(f"  Palette colors: {len(detailed['palette'])}")
    print(f"  Recreation rules: {len(detailed['pixel_art_recreation_notes'])}")

# Group by era
by_era = defaultdict(list)
for sys in sorted_systems:
    era = sys.get('era', 'unknown')
    by_era[era].append(sys.get('style_id'))

print("\n" + "="*80)
print("SYSTEMS BY ERA:")
print("="*80)
for era in sorted(by_era.keys()):
    systems_list = by_era[era]
    with_specs = [sid for sid in systems_list if sid in [s['style_id'] for s in systems_with_specs]]
    print(f"\n{era} ({len(systems_list)} systems, {len(with_specs)} with specs):")
    for sid in sorted(systems_list):
        marker = "[SPECS]" if sid in [s['style_id'] for s in systems_with_specs] else ""
        print(f"  - {sid:45s} {marker}")

# Save everything
output = {
    'parse_date': '2025-11-21',
    'source_file': str(schema_path),
    'total_systems': len(unique_systems),
    'systems_with_specs': len(systems_with_specs),
    'all_systems': sorted_systems,
    'detailed_pixel_specs': detailed_specs,
    'system_ids': [s.get('style_id') for s in sorted_systems],
    'system_ids_with_specs': [s['style_id'] for s in systems_with_specs],
    'systems_by_era': {era: systems for era, systems in by_era.items()}
}

output_path = Path("ALL_GAME_SYSTEMS_COMPLETE.json")
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(output, f, indent=2)

# Quick reference
ref_path = Path("GAME_SYSTEMS_REFERENCE.txt")
with open(ref_path, 'w', encoding='utf-8') as f:
    f.write("GAME SYSTEM PIXEL ART SPECIFICATIONS\n")
    f.write("="*80 + "\n\n")
    f.write(f"Total Systems: {len(unique_systems)}\n")
    f.write(f"With Pixel Art Specs: {len(systems_with_specs)}\n")
    f.write(f"Style Only: {len(unique_systems) - len(systems_with_specs)}\n\n")
    
    f.write("="*80 + "\n")
    f.write("SYSTEMS WITH PIXEL ART SPECIFICATIONS\n")
    f.write("="*80 + "\n")
    for spec in detailed_specs:
        f.write(f"\n{spec['style_id'].upper()}\n")
        f.write(f"  Era: {spec['era']}\n")
        f.write(f"  Resolution: {spec['resolution']}\n")
        f.write(f"  Colors: {spec['colors_supported']}\n")
        f.write(f"  Simultaneous: {spec['simultaneous_colors']}\n")
        f.write(f"  Sprites: {spec['sprite_limit']}\n")
        f.write(f"  Tiles: {spec['tile_size']}\n")
        f.write(f"  Layers: {spec['background_layers']}\n")
        f.write(f"  Scrolling: {spec['scrolling']}\n")
        f.write(f"  Recreation rules: {len(spec['pixel_art_recreation_notes'])}\n")
    
    f.write("\n\n" + "="*80 + "\n")
    f.write("ALL SYSTEMS BY ERA\n")
    f.write("="*80 + "\n")
    for era in sorted(by_era.keys()):
        f.write(f"\n{era}:\n")
        for sid in sorted(by_era[era]):
            marker = "[SPECS]" if sid in output['system_ids_with_specs'] else ""
            f.write(f"  - {sid:45s} {marker}\n")

print(f"\n" + "="*80)
print(f"✓ SAVED: {output_path}")
print(f"✓ SAVED: {ref_path}")
print(f"\nTotal: {len(unique_systems)} systems")
print(f"With specs: {len(systems_with_specs)} systems")
print(f"Eras: {len(by_era)}")
print("="*80)
