import pytesseract
import pdf2image
from pathlib import Path
import sys

# Configure paths
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
poppler_path = r'C:\poppler\poppler-24.08.0\Library\bin'

pdf_path = Path('Schoenberg_Arnold_Fundamentals_of_Musical_Composition_no_OCR.pdf')
output_path = Path('schoenberg_ocr_extracted.txt')

print(f'PDF: {pdf_path.name} ({pdf_path.stat().st_size / 1024 / 1024:.1f} MB)')
print(f'Converting first 10 pages to images (150 DPI for speed)...')
sys.stdout.flush()

pages = pdf2image.convert_from_path(
    str(pdf_path), 
    first_page=1, 
    last_page=10, 
    dpi=150,
    poppler_path=poppler_path
)
print(f'Converted {len(pages)} pages to images')
sys.stdout.flush()

extracted_text = []
for i, page in enumerate(pages, 1):
    print(f'OCR page {i}/{len(pages)}...', end=' ', flush=True)
    text = pytesseract.image_to_string(page, lang='eng')
    extracted_text.append(f'=== PAGE {i} ===\n\n{text}\n')
    print(f'Done ({len(text)} chars)')
    sys.stdout.flush()

full_text = '\n'.join(extracted_text)
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(full_text)

print(f'\n Extraction complete!')
print(f'Saved to: {output_path}')
print(f'Total: {len(full_text):,} characters')
print(f'\n--- PREVIEW (first 800 chars) ---')
print(full_text[:800])
