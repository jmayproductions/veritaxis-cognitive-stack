import PyPDF2
import sys

def extract_pdf_text(pdf_path, output_file, start_page=0, end_page=None):
    try:
        with open(pdf_path, 'rb') as pdf_file:
            reader = PyPDF2.PdfReader(pdf_file)
            total_pages = len(reader.pages)
            print(f"Total pages: {total_pages}")
            
            if end_page is None:
                end_page = total_pages
            
            with open(output_file, 'w', encoding='utf-8') as out:
                for page_num in range(start_page, min(end_page, total_pages)):
                    try:
                        page = reader.pages[page_num]
                        text = page.extract_text()
                        if text and text.strip():
                            out.write(f"\n\n--- PAGE {page_num + 1} ---\n\n{text}")
                            print(f"Processed page {page_num + 1}/{total_pages}")
                    except Exception as e:
                        print(f"Error on page {page_num}: {e}")
            
            print(f"Extraction complete! Saved to {output_file}")
    except Exception as e:
        print(f"Error opening PDF: {e}")

if __name__ == "__main__":
    extract_pdf_text("Guide_to_Digital_Signal_Process.pdf", "dsp_pdf_content.txt")
