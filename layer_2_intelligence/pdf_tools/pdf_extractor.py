import PyPDF2
import sys
import os

def extract_pdf_text(pdf_path):
    """Extract text from PDF file."""
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            
            for page_num, page in enumerate(pdf_reader.pages, 1):
                text += f"\n--- PAGE {page_num} ---\n"
                try:
                    page_text = page.extract_text()
                    text += page_text
                except Exception as e:
                    text += f"Error extracting page {page_num}: {e}\n"
            
            return text
    except Exception as e:
        return f"Error reading PDF: {e}"

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python pdf_extractor.py <pdf_path>")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    
    if not os.path.exists(pdf_path):
        print(f"File not found: {pdf_path}")
        sys.exit(1)
    
    # Extract text
    text = extract_pdf_text(pdf_path)
    
    # Create output filename
    base_name = os.path.splitext(os.path.basename(pdf_path))[0]
    output_path = os.path.join(os.path.dirname(pdf_path), f"{base_name}_extracted.txt")
    
    # Save extracted text
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
        
        print(f"Text extracted successfully!")
        print(f"Input: {pdf_path}")
        print(f"Output: {output_path}")
        print(f"Characters extracted: {len(text)}")
        
    except Exception as e:
        print(f"Error saving file: {e}")