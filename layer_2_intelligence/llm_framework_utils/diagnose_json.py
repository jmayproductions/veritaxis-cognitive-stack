import json

# Read file
with open('config/game_system_styles_schema.json', 'rb') as f:
    raw = f.read()

print(f"File size: {len(raw)} bytes")
print(f"First 50 bytes: {raw[:50]}")

# Decode
content = raw.decode('utf-8')

# Try splitting different ways
split1 = content.split('}\n{')
print(f"\nSplit by '}}\\n{{': {len(split1)} parts")

# Try parsing first few objects manually
lines = content.split('\n')
obj_starts = [i for i, line in enumerate(lines) if line.strip().startswith('{')] 
print(f"Lines starting with '{{': {len(obj_starts)}")

# Find complete objects by tracking braces
objects = []
current = []
depth = 0

for line in lines:
    stripped = line.strip()
    if stripped:
        current.append(line)
        # Count braces (simplified - doesn't handle strings)
        depth += line.count('{') - line.count('}')
        
        if depth == 0 and current:
            # Try to parse this object
            obj_text = '\n'.join(current)
            try:
                obj = json.loads(obj_text)
                if 'style_id' in obj:
                    objects.append(obj)
            except (json.JSONDecodeError, KeyError, TypeError):
                pass
            current = []

print(f"Successfully parsed: {len(objects)} objects")
print(f"\nFirst 10 system IDs:")
for i, obj in enumerate(objects[:10], 1):
    sid = obj.get('style_id', 'unknown')
    has_specs = 'tech_specs_pixel_art' in obj
    print(f"  {i}. {sid} {'[SPECS]' if has_specs else ''}")
