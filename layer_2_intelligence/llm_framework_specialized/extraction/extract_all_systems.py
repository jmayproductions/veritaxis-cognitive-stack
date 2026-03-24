"""
ULTIMATE GAME SYSTEM PARSER - Extract ALL systems regardless of JSON validity.
Uses regex + line-based parsing to capture every system.
"""

import json
import re
from pathlib import Path
from collections import defaultdict

schema_path = Path("config/game_system_styles_schema.json")

print("="*80)
print("ULTIMATE GAME SYSTEM PARSER - EXTRACTING ALL 96 SYSTEMS")
print("="*80)

with open(schema_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find all style_id entries
style_ids = []
style_id_lines = []

for i, line in enumerate(lines, 1):
    if '"style_id"' in line:
        match = re.search(r'"style_id"\s*:\s*"([^"]+)"', line)
        if match:
            style_ids.append(match.group(1))
            style_id_lines.append(i)

print(f"\n✓ Found {len(style_ids)} systems\n")

# Group systems by tracking line numbers
system_boundaries = []
for i in range(len(style_id_lines)):
    start_line = style_id_lines[i] - 1  # style_id comes after opening brace
    if i < len(style_id_lines) - 1:
        end_line = style_id_lines[i + 1] - 3  # Before next system's opening brace
    else:
        end_line = len(lines)
    system_boundaries.append((start_line, end_line, style_ids[i]))

# Parse each system
all_systems = []
systems_with_specs = []
parse_errors = []

for start, end, style_id in system_boundaries:
    # Extract lines for this system
    system_lines = lines[start:end+1]
    system_text = ''.join(system_lines)
    
    # Try to parse as JSON
    try:
        # Find the complete object (starts with { ends with })
        match = re.search(r'\{.*?\n\}', system_text, re.DOTALL)
        if match:
            obj = json.loads(match.group())
            all_systems.append(obj)
            
            if 'tech_specs_pixel_art' in obj:
                systems_with_specs.append(obj)
        else:
            parse_errors.append(style_id)
    except (json.JSONDecodeError, KeyError, TypeError) as e:
        parse_errors.append(style_id)

print(f"Successfully parsed: {len(all_systems)}/{len(style_ids)}")
print(f"With pixel art specs: {len(systems_with_specs)}")

if parse_errors:
    print(f"\nParse errors ({len(parse_errors)}): {', '.join(parse_errors[:10])}")
    if len(parse_errors) > 10:
        print(f"  ... and {len(parse_errors) - 10} more")

# List all systems
print("\n" + "="*80)
print("ALL GAME SYSTEMS:")
print("="*80)

# Deduplicate
unique_systems = {}
for sys in all_systems:
    sid = sys.get('style_id')
    if sid:
        unique_systems[sid] = sys

sorted_systems = sorted(unique_systems.values(), key=lambda x: (x.get('era', 'unknown'), x.get('style_id', '')))

for i, sys in enumerate(sorted_systems, 1):
    style_id = sys.get('style_id', 'unknown')
    has_specs = 'tech_specs_pixel_art' in sys
    era = sys.get('era', 'N/A')
    genre = sys.get('genre', [])
    
    marker = "[✓ PIXEL SPECS]" if has_specs else "[style only]   "
    genre_str = ', '.join(genre[:2]) if genre else 'N/A'
    
    print(f"{i:3d}. {style_id:50s} {marker} {era:10s} {genre_str}")

# Extract ALL detailed specs
print("\n" + "="*80)
print(f"DETAILED PIXEL ART SPECIFICATIONS ({len(systems_with_specs)} systems):")
print("="*80)

detailed_specs = []
for sys in systems_with_specs:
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
    
    print(f"\n{detailed['style_id'].upper().replace('_', ' ')}:")
    print(f"  Era: {detailed['era']}")
    print(f"  Resolution: {detailed['resolution']}")
    print(f"  Colors: {detailed['colors_supported']}")
    print(f"  Simultaneous: {detailed['simultaneous_colors']}")
    print(f"  Sprites: {detailed['sprite_limit']}")
    print(f"  Tiles: {detailed['tile_size']}")
    print(f"  Layers: {detailed['background_layers']}")
    print(f"  Scrolling: {detailed['scrolling']}")
    palette_size = len(detailed['palette']) if detailed['palette'] else 0
    if palette_size > 0:
        print(f"  Palette entries: {palette_size}")
    notes_count = len(detailed['pixel_art_recreation_notes'])
    print(f"  Recreation constraints: {notes_count}")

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
    print(f"\n{era} ({len(systems_list)} systems):")
    for style_id in sorted(systems_list):
        print(f"  - {style_id}")

# Save complete data
output = {
    'parse_date': '2025-11-21',
    'source_file': str(schema_path),
    'total_systems_found': len(style_ids),
    'total_systems_parsed': len(unique_systems),
    'systems_with_pixel_specs': len(systems_with_specs),
    'parse_errors': parse_errors,
    'all_systems': sorted_systems,
    'detailed_pixel_specs': detailed_specs,
    'system_ids': [s.get('style_id') for s in sorted_systems],
    'system_ids_with_specs': [s['style_id'] for s in systems_with_specs],
    'systems_by_era': {era: systems for era, systems in by_era.items()}
}

output_path = Path("COMPLETE_GAME_SYSTEMS.json")
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(output, f, indent=2)

print(f"\n" + "="*80)
print(f"✓ COMPLETE EXTRACTION SAVED: {output_path}")
print(f"  - {len(unique_systems)} total systems")
print(f"  - {len(systems_with_specs)} with pixel art specs")
print(f"  - {len(by_era)} eras")
print(f"  - {len(parse_errors)} unparseable entries")
print("="*80)

# Create quick reference
quick_ref_path = Path("SYSTEMS_QUICK_REFERENCE.txt")
with open(quick_ref_path, 'w', encoding='utf-8') as f:
    f.write("GAME SYSTEM QUICK REFERENCE\n")
    f.write("="*80 + "\n\n")
    f.write(f"Total Systems: {len(unique_systems)}\n")
    f.write(f"With Pixel Art Specs: {len(systems_with_specs)}\n\n")
    
    f.write("SYSTEMS WITH PIXEL ART SPECIFICATIONS:\n")
    f.write("-"*80 + "\n")
    for spec in detailed_specs:
        f.write(f"\n{spec['style_id']}\n")
        f.write(f"  Resolution: {spec['resolution']}\n")
        f.write(f"  Colors: {spec['colors_supported']} (simultaneous: {spec['simultaneous_colors']})\n")
        f.write(f"  Sprites: {spec['sprite_limit']}\n")
        f.write(f"  Tiles: {spec['tile_size']}\n")
        f.write(f"  Layers: {spec['background_layers']}\n")
    
    f.write("\n\n" + "="*80 + "\n")
    f.write("ALL SYSTEMS BY ERA:\n")
    f.write("="*80 + "\n")
    for era in sorted(by_era.keys()):
        f.write(f"\n{era}:\n")
        for sid in sorted(by_era[era]):
            marker = "[SPECS]" if sid in output['system_ids_with_specs'] else ""
            f.write(f"  - {sid} {marker}\n")

print(f"✓ Quick reference saved: {quick_ref_path}")
