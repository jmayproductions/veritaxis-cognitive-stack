"""
AGGRESSIVE JSON CLEANER AND EXTRACTOR
Fixes all malformed JSON constructs in the game systems file
"""

import json
import re
from pathlib import Path
from collections import defaultdict

schema_path = Path("config/game_system_styles_schema.json")

print("="*80)
print("EXTRACTING ALL GAME SYSTEMS - AGGRESSIVE JSON CLEANING")
print("="*80 + "\n")

with open(schema_path, 'r', encoding='utf-8') as f:
    content = f.read().replace('\r\n', '\n')

print(f"Original file size: {len(content):,} characters\n")

# Extract all objects first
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

print(f"Found {len(objects_raw)} JSON object candidates\n")

# Aggressive cleaning function
def clean_json(text):
    """Fix common JSON errors in game system schema"""
    fixed = text
    
    # Fix 1: Remove inline comments after numeric values: 54 (comment), → 54,
    fixed = re.sub(r'(\d+)\s+\([^)]+\)([,\s])', r'\1\2', fixed)
    
    # Fix 2: Remove inline comments after string values: "value (comment)", → "value",
    fixed = re.sub(r'(":\s*")([^"]+)\s+\([^)]+\)(["' + "'" + r',\s])', r'\1\2\3', fixed)
    
    # Fix 3: Fix missing opening quotes: 54 total from master palette" → "54 total from master palette"
    fixed = re.sub(r':\s*(\d+[^",\}]+)"', r': "\1"', fixed)
    
    # Fix 4: Fix lines ending with text then comma without closing quote
    # Pattern: ": word word word",  → ": "word word word",
    fixed = re.sub(r':\s*([a-zA-Z0-9][^",\}\{:]+)"([,\s])', r': "\1"\2', fixed)
    
    # Fix 5: Unicode quotes
    fixed = fixed.replace('"', '"').replace('"', '"')
    fixed = fixed.replace(''', "'").replace(''', "'")
    
    # Fix 6: Clean up any double quotes issues
    fixed = re.sub(r'""', r'"', fixed)
    
    return fixed

# Clean and parse
systems = []
parse_errors = []
fixed_objects = []

for idx, obj_text in enumerate(objects_raw, 1):
    # Clean the object
    cleaned = clean_json(obj_text)
    fixed_objects.append(cleaned)
    
    try:
        obj = json.loads(cleaned)
        if 'style_id' in obj:
            systems.append(obj)
            if len(systems) % 10 == 0:
                print(f"  Parsed {len(systems)} systems...")
    except json.JSONDecodeError as e:
        parse_errors.append({
            'index': idx,
            'style_id': re.search(r'"style_id"\s*:\s*"([^"]+)"', obj_text),
            'error': str(e)[:80],
            'snippet': obj_text[:150]
        })

print(f"\n✓ Successfully parsed {len(systems)} systems")
print(f"Parse errors: {len(parse_errors)}\n")

if parse_errors and len(parse_errors) < 10:
    print("Parse error details:")
    for err in parse_errors[:5]:
        sid = err['style_id'].group(1) if err['style_id'] else 'unknown'
        print(f"  - {sid}: {err['error']}")

# Deduplicate
unique_systems = {}
for sys in systems:
    sid = sys.get('style_id')
    if sid:
        if sid not in unique_systems or len(sys) > len(unique_systems[sid]):
            unique_systems[sid] = sys

systems_with_specs = [s for s in unique_systems.values() if 'tech_specs_pixel_art' in s]

print(f"\n✓ Unique systems: {len(unique_systems)}")
print(f"✓ With pixel art specs: {len(systems_with_specs)}\n")

# Sort
sorted_systems = sorted(unique_systems.values(), key=lambda x: (x.get('era', 'ZZZ'), x.get('style_id', '')))

# Display all
print("="*80)
print(f"ALL GAME SYSTEMS ({len(sorted_systems)} total):")
print("="*80)

for i, sys in enumerate(sorted_systems, 1):
    style_id = sys.get('style_id', 'unknown')
    has_specs = 'tech_specs_pixel_art' in sys
    era = sys.get('era', 'N/A')
    
    marker = "[✓ SPECS]" if has_specs else "[style]  "
    
    print(f"{i:3d}. {style_id:55s} {marker} {era}")

# Extract detailed specs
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
    print(f"\n{era} ({len(systems_list)} systems, {with_specs_count} with specs):")
    for sid in sorted(systems_list):
        marker = "[SPECS]" if sid in with_specs_ids else ""
        print(f"  - {sid:55s} {marker}")

# Save output
output = {
    'extraction_date': '2025-11-21',
    'source_file': str(schema_path),
    'total_systems': len(unique_systems),
    'systems_with_pixel_specs': len(systems_with_specs),
    'all_systems': sorted_systems,
    'detailed_pixel_specs': detailed_specs,
    'system_ids_all': [s.get('style_id') for s in sorted_systems],
    'system_ids_with_specs': [s['style_id'] for s in systems_with_specs],
    'systems_by_era': {era: list(systems) for era, systems in by_era.items()}
}

output_json = Path("GAME_SYSTEMS_DATABASE.json")
with open(output_json, 'w', encoding='utf-8') as f:
    json.dump(output, f, indent=2)

# Save cleaned JSON too
cleaned_json_path = Path("game_systems_cleaned.json")
with open(cleaned_json_path, 'w', encoding='utf-8') as f:
    f.write('[\n')
    for i, obj in enumerate(fixed_objects):
        if i > 0:
            f.write(',\n')
        f.write(obj)
    f.write('\n]')

print(f"\n" + "="*80)
print(f"✓ SAVED: {output_json}")
print(f"✓ SAVED: {cleaned_json_path} (cleaned source)")
print(f"\nFinal Summary:")
print(f"  - {len(unique_systems)} unique game systems extracted")
print(f"  - {len(systems_with_specs)} with detailed pixel art specifications")
print(f"  - {len(by_era)} eras represented")
print(f"  - {len(parse_errors)} objects could not be parsed (check cleaned file)")
print("="*80)
