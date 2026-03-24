import pytesseract
import pdf2image
from pathlib import Path
import sys
import time
import json

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
poppler_path = r'C:\poppler\poppler-24.08.0\Library\bin'

pdf_path = Path('Schoenberg_Arnold_Fundamentals_of_Musical_Composition_no_OCR.pdf')
output_path = Path('schoenberg_complete_extraction.txt')
checkpoint_file = Path('extraction_checkpoint.json')

# Check for existing checkpoint
start_page = 1
extracted_text = []
if checkpoint_file.exists():
    with open(checkpoint_file, 'r') as f:
        checkpoint = json.load(f)
        start_page = checkpoint['last_page'] + 1
        extracted_text = checkpoint['extracted_text']
        print(f'📁 Resuming from page {start_page} (found checkpoint)')

end_page = 125

print(f'{'='*60}')
print(f'FULL PDF EXTRACTION: Pages {start_page}-{end_page}')
print(f'{'='*60}')
print(f'Will save checkpoint every 25 pages')
print()

start_time = time.time()

# Convert pages in batches of 25
batch_size = 25
for batch_start in range(start_page, end_page + 1, batch_size):
    batch_end = min(batch_start + batch_size - 1, end_page)
    
    print(f'\n[BATCH] Pages {batch_start}-{batch_end}')
    pages = pdf2image.convert_from_path(
        str(pdf_path), 
        first_page=batch_start, 
        last_page=batch_end, 
        dpi=150,
        poppler_path=poppler_path
    )
    print(f'  Converted {len(pages)} pages to images')
    
    for i, page in enumerate(pages, batch_start):
        try:
            text = pytesseract.image_to_string(page, lang='eng', timeout=30)
            extracted_text.append(f'=== PAGE {i} ===\n\n{text}\n')
            
            if i % 5 == 0:
                print(f'  [{i}/{end_page}] {len(text):5d} chars', end='\r')
                sys.stdout.flush()
        except Exception as e:
            print(f'\n  ⚠️ Error on page {i}: {e}')
            extracted_text.append(f'=== PAGE {i} ===\n\n[OCR ERROR]\n')
    
    print(f'  [{batch_end}/{end_page}] Batch complete                    ')
    
    # Save checkpoint
    with open(checkpoint_file, 'w') as f:
        json.dump({'last_page': batch_end, 'extracted_text': extracted_text}, f)
    print(f'  💾 Checkpoint saved')

# Save final output
full_text = '\n'.join(extracted_text)
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(full_text)

checkpoint_file.unlink()  # Remove checkpoint file

total_time = time.time() - start_time
print(f'\n{'='*60}')
print(f'✅ EXTRACTION COMPLETE!')
print(f'{'='*60}')
print(f'Output: {output_path}')
print(f'Pages: {len(extracted_text)}')
print(f'Characters: {len(full_text):,}')
print(f'File size: {len(full_text)/1024:.1f} KB')
print(f'Total time: {total_time/60:.1f} minutes')
