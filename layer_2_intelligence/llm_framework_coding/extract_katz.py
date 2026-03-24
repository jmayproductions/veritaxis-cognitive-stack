import PyPDF2
import sys

def extract_pdf_text(pdf_path, start_page=0, end_page=None):
    try:
        with open(pdf_path, 'rb') as pdf_file:
            reader = PyPDF2.PdfReader(pdf_file)
            total_pages = len(reader.pages)
            print(f"Total pages: {total_pages}", file=sys.stderr)
            
            if end_page is None:
                end_page = total_pages
            
            full_text = ""
            for page_num in range(start_page, min(end_page, total_pages)):
                try:
                    page = reader.pages[page_num]
                    text = page.extract_text()
                    if text and text.strip():
                        full_text += f"\n\n--- PAGE {page_num + 1} ---\n\n{text}"
                except Exception as e:
                    print(f"Error on page {page_num}: {e}", file=sys.stderr)
            
            return full_text
    except Exception as e:
        print(f"Error opening PDF: {e}", file=sys.stderr)
        return ""

if __name__ == "__main__":
    text = extract_pdf_text("Bob_Katz.pdf", 0, 150)
    print(text[:50000])
