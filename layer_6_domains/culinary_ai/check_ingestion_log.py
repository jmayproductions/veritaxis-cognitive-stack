"""Check what was ingested"""
import json
from pathlib import Path

log_path = Path('data/.ingestion_log.json')
if log_path.exists():
    with open(log_path) as f:
        log = json.load(f)
    
    print(f'Total files tracked: {len(log)}\n')
    
    pdf_count = sum(1 for f in log.keys() if f.endswith('.pdf'))
    json_count = sum(1 for f in log.keys() if f.endswith('.json'))
    
    print(f'PDFs: {pdf_count}')
    print(f'JSONs: {json_count}\n')
    
    total_recipes = sum(info.get('recipes_extracted', 0) for info in log.values())
    total_techniques = sum(info.get('techniques_extracted', 0) for info in log.values())
    
    print(f'Total recipes extracted: {total_recipes}')
    print(f'Total techniques extracted: {total_techniques}\n')
    
    print('Sample files:')
    for i, (file, info) in enumerate(list(log.items())[:10]):
        print(f'{i+1}. {Path(file).name}')
        print(f'   Recipes: {info.get("recipes_extracted", 0)}, Techniques: {info.get("techniques_extracted", 0)}')
else:
    print('No ingestion log found')
