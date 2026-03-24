import pytesseract
import pdf2image
from pathlib import Path
import sys
import time

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
poppler_path = r'C:\poppler\poppler-24.08.0\Library\bin'

pdf_path = Path('Schoenberg_Arnold_Fundamentals_of_Musical_Composition_no_OCR.pdf')
output_path = Path('schoenberg_complete_extraction.txt')
progress_file = Path('extraction_progress.txt')

# Extract ALL 125 pages
start_page = 1
end_page = 125

print(f'='*60)
print(f'FULL PDF EXTRACTION: Pages {start_page}-{end_page}')
print(f'='*60)
print(f'Source: {pdf_path.name} (20.5 MB)')
print(f'Output: {output_path}')
print(f'Estimated time: 15-20 minutes')
print(f'Progress updates every 10 pages')
print()

start_time = time.time()

# Convert all pages to images (this takes a few minutes)
print(f'[PHASE 1] Converting {end_page} pages to images (150 DPI)...')
sys.stdout.flush()
pages = pdf2image.convert_from_path(
    str(pdf_path), 
    first_page=start_page, 
    last_page=end_page, 
    dpi=150,
    poppler_path=poppler_path
)
conversion_time = time.time() - start_time
print(f'✓ Converted {len(pages)} pages in {conversion_time:.1f}s')
print()
print(f'[PHASE 2] OCR text extraction starting...')
sys.stdout.flush()

extracted_text = []
for i, page in enumerate(pages, start_page):
    page_start = time.time()
    text = pytesseract.image_to_string(page, lang='eng')
    extracted_text.append(f'=== PAGE {i} ===\n\n{text}\n')
    
    # Progress update every 10 pages
    if i % 10 == 0 or i == end_page:
        elapsed = time.time() - start_time
        pages_done = i - start_page + 1
        rate = pages_done / elapsed
        remaining = (end_page - i) / rate if rate > 0 else 0
        
        print(f'[{i}/{end_page}] {len(text):5d} chars | '
              f'Elapsed: {elapsed/60:.1f}m | '
              f'ETA: {remaining/60:.1f}m | '
              f'Rate: {rate:.1f} pg/s')
        sys.stdout.flush()
        
        # Save progress to file
        with open(progress_file, 'w') as pf:
            pf.write(f'{i}/{end_page} pages completed ({i/end_page*100:.1f}%)\n')
            pf.write(f'Elapsed: {elapsed/60:.1f} minutes\n')
            pf.write(f'ETA: {remaining/60:.1f} minutes\n')

# Save final output
full_text = '\n'.join(extracted_text)
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(full_text)

total_time = time.time() - start_time
print()
print(f'='*60)
print(f'✅ EXTRACTION COMPLETE!')
print(f'='*60)
print(f'Output: {output_path}')
print(f'Pages: {len(extracted_text)}')
print(f'Characters: {len(full_text):,}')
print(f'File size: {len(full_text)/1024:.1f} KB')
print(f'Total time: {total_time/60:.1f} minutes')
print(f'Average: {len(extracted_text)/total_time:.2f} pages/second')
