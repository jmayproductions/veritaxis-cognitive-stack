"""Check techniques JSON"""
import json
from pathlib import Path

tech_file = Path('data/techniques/ys1.json')
if tech_file.exists():
    with open(tech_file, encoding='utf-8') as f:
        data = json.load(f)
    
    print(f'Technique JSON found: {tech_file.name}')
    print(f'Size: {tech_file.stat().st_size / 1024:.1f} KB\n')
    
    if isinstance(data, list):
        print(f'Number of techniques: {len(data)}\n')
        if len(data) > 0:
            print('Sample techniques:')
            for i, tech in enumerate(data[:3]):
                print(f'{i+1}. Name: {tech.get("name", "N/A")}')
                print(f'   Category: {tech.get("category", "N/A")}')
                print(f'   Description: {str(tech.get("description", ""))[:80]}...')
                print()
    elif isinstance(data, dict):
        print(f'Structure: dict with keys {list(data.keys())}')
else:
    print('Technique JSON not found')
