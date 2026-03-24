"""
ULTIMATE GAME SYSTEM EXTRACTOR - Handles malformed JSON with inline comments
Strips invalid JSON constructs before parsing
"""

import json
import re
from pathlib import Path
from collections import defaultdict

schema_path = Path("config/game_system_styles_schema.json")

print("="*80)
print("EXTRACTING ALL GAME SYSTEMS - HANDLING MALFORMED JSON")
print("="*80 + "\n")

with open(schema_path, 'r', encoding='utf-8') as f:
    content = f.read().replace('\r\n', '\n')

# Find all objects
objects_raw = []
i = 0
while i < len(content):
    while i < len(content) and content[i] in ' \t\n':
        i += 1
    
    if i >= len(content) or content[i] != '{':
        break
    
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
                    obj_text = content[start:i+1]
                    objects_raw.append(obj_text)
                    i += 1
                    break
        
        i += 1

print(f"Found {len(objects_raw)} object candidates\n")

# Clean and parse each object
systems = []
parse_errors = []

for idx, obj_text in enumerate(objects_raw, 1):
    # Fix common JSON errors
    fixed = obj_text
    
    # Remove inline comments after values: number (comment), or string (comment),
    # Pattern: value followed by space and parenthesized text before comma
    fixed = re.sub(r'(\d+)\s*\([^)]+\)\s*,', r'\1,', fixed)
    fixed = re.sub(r'(")',  r'"', fixed)  # Fix unicode quotes
    fixed = re.sub(r'(")', r'"', fixed)
    fixed = re.sub(r'(\')', r"'", fixed)  # Fix unicode apostrophes
    fixed = re.sub(r'(\')', r"'", fixed)
    
    try:
        obj = json.loads(fixed)
        if 'style_id' in obj:
            systems.append(obj)
            if len(systems) % 10 == 0:
                print(f"  Parsed {len(systems)} systems...")
    except json.JSONDecodeError as e:
        parse_errors.append((idx, obj_text[:100], str(e)[:60]))

print(f"\n✓ Successfully parsed {len(systems)} systems")
if parse_errors:
    print(f"Parse errors: {len(parse_errors)}")
    print(f"\nFirst 3 errors:")
    for i, (idx, text, err) in enumerate(parse_errors[:3], 1):
        print(f"  {i}. Object #{idx}: {err}")

# Deduplicate
unique_systems = {}
for sys in systems:
    sid = sys.get('style_id')
    if sid:
        if sid not in unique_systems or len(sys) > len(unique_systems[sid]):
            unique_systems[sid] = sys

systems_with_specs = [s for s in unique_systems.values() if 'tech_specs_pixel_art' in s]

print(f"\nUnique systems: {len(unique_systems)}")
print(f"With pixel art specs: {len(systems_with_specs)}\n")

# Sort
sorted_systems = sorted(unique_systems.values(), key=lambda x: (x.get('era', 'ZZZ'), x.get('style_id', '')))

# Display
print("="*80)
print(f"ALL GAME SYSTEMS ({len(sorted_systems)} total):")
print("="*80)

for i, sys in enumerate(sorted_systems, 1):
    style_id = sys.get('style_id', 'unknown')
    has_specs = 'tech_specs_pixel_art' in sys
    era = sys.get('era', 'N/A')
    
    marker = "[✓ PIXEL SPECS]" if has_specs else "[style only]   "
    
    print(f"{i:3d}. {style_id:50s} {marker} {era}")

# Extract detailed pixel art specs
print("\n" + "="*80)
print(f"PIXEL ART TECHNICAL SPECIFICATIONS ({len(systems_with_specs)} systems):")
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
        'audio': specs.get('audio'),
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
    if isinstance(detailed['pixel_art_recreation_notes'], list):
        print(f"  Recreation constraints: {len(detailed['pixel_art_recreation_notes'])} rules")
    elif detailed['pixel_art_recreation_notes']:
        print(f"  Recreation notes: {detailed['pixel_art_recreation_notes'][:80]}...")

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
    with_specs_ids = [s['style_id'] for s in systems_with_specs]
    with_specs_count = sum(1 for sid in systems_list if sid in with_specs_ids)
    print(f"\n{era} ({len(systems_list)} total, {with_specs_count} with pixel specs):")
    for sid in sorted(systems_list):
        marker = "[SPECS]" if sid in with_specs_ids else ""
        print(f"  - {sid:50s} {marker}")

# Save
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

output_json = Path("GAME_SYSTEMS_COMPLETE.json")
with open(output_json, 'w', encoding='utf-8') as f:
    json.dump(output, f, indent=2)

# Markdown reference
ref_md = Path("GAME_SYSTEMS_REFERENCE.md")
with open(ref_md, 'w', encoding='utf-8') as f:
    f.write("# Game System Pixel Art Specifications\n\n")
    f.write(f"**Extracted:** 2025-11-21  \n")
    f.write(f"**Total Systems:** {len(unique_systems)}  \n")
    f.write(f"**With Pixel Specs:** {len(systems_with_specs)}  \n\n")
    
    f.write("---\n\n")
    f.write("## Systems with Pixel Art Specifications\n\n")
    
    for spec in detailed_specs:
        name = spec['style_id'].replace('_', ' ').title()
        f.write(f"### {name}\n\n")
        f.write(f"- **Era:** {spec['era']}\n")
        f.write(f"- **Resolution:** {spec['resolution']}\n")
        f.write(f"- **Colors:** {spec['colors_supported']}\n")
        f.write(f"- **Simultaneous:** {spec['simultaneous_colors']}\n")
        f.write(f"- **Sprites:** {spec['sprite_limit']}\n")
        f.write(f"- **Tiles:** {spec['tile_size']}\n")
        f.write(f"- **Layers:** {spec['background_layers']}\n")
        f.write(f"- **Scrolling:** {spec['scrolling']}\n\n")
    
    f.write("---\n\n")
    f.write("## All Systems by Era\n\n")
    
    for era in sorted(by_era.keys()):
        f.write(f"### {era}\n\n")
        for sid in sorted(by_era[era]):
            marker = "✓" if sid in output['system_ids_with_specs'] else "○"
            f.write(f"- {marker} {sid}\n")
        f.write("\n")

print(f"\n" + "="*80)
print(f"✓ SAVED: {output_json}")
print(f"✓ SAVED: {ref_md}")
print(f"\nSummary:")
print(f"  - {len(unique_systems)} unique game systems")
print(f"  - {len(systems_with_specs)} with detailed pixel art specifications")
print(f"  - {len(by_era)} eras represented")
print("="*80)
