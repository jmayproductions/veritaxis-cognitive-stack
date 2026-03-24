import pytesseract
import pdf2image
from pathlib import Path
import sys

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
poppler_path = r'C:\poppler\poppler-24.08.0\Library\bin'

pdf_path = Path('Schoenberg_Arnold_Fundamentals_of_Musical_Composition_no_OCR.pdf')
output_path = Path('schoenberg_full_extraction.txt')

# Extract pages 1-40 (intro + first few chapters)
start_page = 1
end_page = 40

print(f'Extracting pages {start_page}-{end_page} from {pdf_path.name}')
print(f'This will take several minutes...')
sys.stdout.flush()

pages = pdf2image.convert_from_path(
    str(pdf_path), 
    first_page=start_page, 
    last_page=end_page, 
    dpi=150,
    poppler_path=poppler_path
)
print(f'Converted {len(pages)} pages to images. Starting OCR...')
sys.stdout.flush()

extracted_text = []
for i, page in enumerate(pages, start_page):
    progress = f'[{i}/{end_page}]'
    print(f'{progress} OCR processing...', end=' ', flush=True)
    text = pytesseract.image_to_string(page, lang='eng')
    extracted_text.append(f'=== PAGE {i} ===\n\n{text}\n')
    print(f'{len(text)} chars')
    sys.stdout.flush()

full_text = '\n'.join(extracted_text)
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(full_text)

print(f'\n✅ SUCCESS! Extracted {len(extracted_text)} pages')
print(f'Output: {output_path}')
print(f'Total: {len(full_text):,} characters')
