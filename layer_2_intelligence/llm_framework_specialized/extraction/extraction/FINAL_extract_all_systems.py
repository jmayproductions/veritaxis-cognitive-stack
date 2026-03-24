"""
FINAL COMPREHENSIVE GAME SYSTEM EXTRACTOR
Uses proper state machine to handle all JSON edge cases.
"""

import json
from pathlib import Path
from collections import defaultdict

schema_path = Path("config/game_system_styles_schema.json")

print("="*80)
print("EXTRACTING ALL 96 GAME SYSTEMS (ROBUST PARSER)")
print("="*80 + "\n")

with open(schema_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Normalize line endings
content = content.replace('\r\n', '\n')

# Find all top-level objects using proper state tracking
systems = []
i = 0
while i < len(content):
    # Skip whitespace
    while i < len(content) and content[i] in ' \t\n':
        i += 1
    
    if i >= len(content) or content[i] != '{':
        break
    
    # Found start of object - track to find matching close
    start = i
    depth = 0
    in_string = False
    escape = False
    
    while i < len(content):
        char = content[i]
        
        if escape:
            escape = False
            i += 1
            continue
        
        if char == '\\' and in_string:
            escape = True
            i += 1
            continue
        
        if char == '"':
            in_string = not in_string
            i += 1
            continue
        
        if not in_string:
            if char == '{':
                depth += 1
            elif char == '}':
                depth -= 1
                if depth == 0:
                    # Found complete object
                    obj_text = content[start:i+1]
                    try:
                        obj = json.loads(obj_text)
                        if 'style_id' in obj:
                            systems.append(obj)
                            if len(systems) % 10 == 0:
                                print(f"  Parsed {len(systems)} systems...")
                    except json.JSONDecodeError as e:
                        print(f"  Warning: Failed to parse object at position {start}: {str(e)[:50]}")
                    
                    i += 1
                    break
        
        i += 1

print(f"\n✓ Extracted {len(systems)} total systems\n")

# Deduplicate
unique_systems = {}
for sys in systems:
    sid = sys.get('style_id')
    if sid:
        if sid not in unique_systems or len(sys) > len(unique_systems[sid]):
            unique_systems[sid] = sys

systems_with_specs = [s for s in unique_systems.values() if 'tech_specs_pixel_art' in s]

print(f"Unique systems: {len(unique_systems)}")
print(f"With pixel art specs: {len(systems_with_specs)}\n")

# Sort for display
sorted_systems = sorted(unique_systems.values(), key=lambda x: (x.get('era', 'ZZZ'), x.get('style_id', '')))

# Display all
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
    
    print(f"{i:3d}. {style_id:50s} {marker} {era:10s} {genre_str}")

# Extract detailed specs
print("\n" + "="*80)
print(f"DETAILED PIXEL ART SPECIFICATIONS ({len(systems_with_specs)} systems):")
print("="*80)

detailed_specs = []
for sys in sorted(systems_with_specs, key=lambda x: x.get('era', 'ZZZ')):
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
    
    name = detailed['style_id'].replace('_', ' ').upper()
    print(f"\n{name}:")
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
    print(f"  Recreation constraints: {len(detailed['pixel_art_recreation_notes'])}")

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
    with_specs_count = sum(1 for sid in systems_list if sid in [s['style_id'] for s in systems_with_specs])
    print(f"\n{era} ({len(systems_list)} systems, {with_specs_count} with pixel specs):")
    for sid in sorted(systems_list):
        marker = "[SPECS]" if sid in [s['style_id'] for s in systems_with_specs] else ""
        print(f"  - {sid:50s} {marker}")

# Save complete output
output = {
    'extraction_date': '2025-11-21',
    'source_file': str(schema_path),
    'total_systems': len(unique_systems),
    'systems_with_pixel_specs': len(systems_with_specs),
    'systems_style_only': len(unique_systems) - len(systems_with_specs),
    'all_systems': sorted_systems,
    'detailed_pixel_specs': detailed_specs,
    'system_ids_all': [s.get('style_id') for s in sorted_systems],
    'system_ids_with_specs': [s['style_id'] for s in systems_with_specs],
    'systems_by_era': {era: systems for era, systems in by_era.items()}
}

output_json = Path("COMPLETE_GAME_SYSTEMS_DATABASE.json")
with open(output_json, 'w', encoding='utf-8') as f:
    json.dump(output, f, indent=2)

# Create markdown reference
ref_md = Path("GAME_SYSTEMS_DATABASE.md")
with open(ref_md, 'w', encoding='utf-8') as f:
    f.write("# Game System Pixel Art Specifications Database\n\n")
    f.write(f"**Extracted:** 2025-11-21  \n")
    f.write(f"**Total Systems:** {len(unique_systems)}  \n")
    f.write(f"**With Pixel Art Specs:** {len(systems_with_specs)}  \n")
    f.write(f"**Style Only:** {len(unique_systems) - len(systems_with_specs)}  \n\n")
    
    f.write("---\n\n")
    f.write("## Systems with Pixel Art Specifications\n\n")
    
    for spec in detailed_specs:
        name = spec['style_id'].replace('_', ' ').title()
        f.write(f"### {name}\n\n")
        f.write(f"- **Era:** {spec['era']}\n")
        f.write(f"- **Genres:** {', '.join(spec['genre'])}\n")
        f.write(f"- **Resolution:** {spec['resolution']}\n")
        f.write(f"- **Colors Supported:** {spec['colors_supported']}\n")
        f.write(f"- **Simultaneous Colors:** {spec['simultaneous_colors']}\n")
        f.write(f"- **Sprite Limit:** {spec['sprite_limit']}\n")
        f.write(f"- **Tile Size:** {spec['tile_size']}\n")
        f.write(f"- **Background Layers:** {spec['background_layers']}\n")
        f.write(f"- **Scrolling:** {spec['scrolling']}\n")
        f.write(f"- **Recreation Constraints:** {len(spec['pixel_art_recreation_notes'])} rules\n\n")
    
    f.write("---\n\n")
    f.write("## All Systems by Era\n\n")
    
    for era in sorted(by_era.keys()):
        f.write(f"### {era}\n\n")
        for sid in sorted(by_era[era]):
            marker = "✓" if sid in output['system_ids_with_specs'] else "○"
            name = sid.replace('_', ' ').title()
            f.write(f"- {marker} {name}\n")
        f.write("\n")

print(f"\n" + "="*80)
print(f"✓ SAVED: {output_json} ({len(unique_systems)} systems)")
print(f"✓ SAVED: {ref_md} (markdown reference)")
print("="*80)
