import json
from pathlib import Path
from datetime import datetime

# Read the extracted text
with open('schoenberg_full_extraction.txt', 'r', encoding='utf-8') as f:
    content = f.read()

# Extract key sections
table_of_contents = content[content.find('CONTENTS'):content.find('INTRODUCTION')]
introduction = content[content.find('INTRODUCTION'):content.find('EDITORâS PREFACE')]

# Parse the structure
chapters = []
lines = table_of_contents.split('\n')
current_chapter = None

for line in lines:
    line = line.strip()
    if line and not line.startswith('page') and not line.startswith('CONTENTS'):
        if line.isupper() or (line and line[0].isupper() and not line[0].isdigit()):
            if 'I.' in line or 'II.' in line or 'III.' in line or 'IV.' in line or 'V.' in line:
                chapters.append(line)

# Create structured output
output = {
    'extraction_metadata': {
        'source': 'Schoenberg_Arnold_Fundamentals_of_Musical_Composition_no_OCR.pdf',
        'extraction_date': datetime.now().isoformat(),
        'pages_extracted': 40,
        'extraction_method': 'OCR (Tesseract + Poppler)',
        'file_size_kb': len(content) / 1024
    },
    'document_structure': {
        'title': 'Fundamentals of Musical Composition',
        'author': 'Arnold Schoenberg',
        'editors': ['Gerald Strang', 'Leonard Stein'],
        'publisher': 'Faber and Faber',
        'publication_year': 1967,
        'main_sections': [
            'PART I: CONSTRUCTION OF THEMES',
            'PART II: SMALL FORMS',  
            'PART III: LARGE FORMS'
        ]
    },
    'chapters_extracted': chapters[:15],  # First 15 chapters
    'total_characters': len(content),
    'preview': content[:2000]
}

# Save as JSON
output_file = Path('schoenberg_extraction_metadata.json')
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(output, f, indent=2, ensure_ascii=False)

print(f' Analysis complete: {output_file}')
print(f'Extracted {len(chapters)} chapter headings')
print(f'Total content: {len(content):,} characters')
