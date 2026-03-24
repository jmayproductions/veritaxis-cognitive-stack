"""Extract text from ULSG PDF document"""
import pdfplumber
import json

pdf_path = r"S:\Stack Template\Modules\UNIVERSAL LOGIC SYSTEM GENERATOR (GPT-Compatible Scaffold).pdf"
output_path = r"S:\Stack Template\Modules\ULSG\ulsg_extracted_content.txt"
json_path = r"S:\Stack Template\Modules\ULSG\ulsg_extracted_content.json"

print(f"Extracting PDF: {pdf_path}")

extracted_text = []
metadata = {
    "source": pdf_path,
    "pages": 0,
    "extraction_method": "pdfplumber"
}

try:
    with pdfplumber.open(pdf_path) as pdf:
        metadata["pages"] = len(pdf.pages)
        print(f"Total pages: {len(pdf.pages)}")
        
        for page_num, page in enumerate(pdf.pages, 1):
            text = page.extract_text()
            if text:
                extracted_text.append(f"\n{'='*80}\nPAGE {page_num}\n{'='*80}\n")
                extracted_text.append(text)
                print(f"Extracted page {page_num}/{len(pdf.pages)}")
    
    # Save as text file
    full_text = "\n".join(extracted_text)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(full_text)
    
    # Save as JSON
    output_data = {
        "metadata": metadata,
        "content": full_text,
        "page_count": metadata["pages"]
    }
    
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ Extraction complete!")
    print(f"✓ Text saved to: {output_path}")
    print(f"✓ JSON saved to: {json_path}")
    print(f"✓ Total characters extracted: {len(full_text)}")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
