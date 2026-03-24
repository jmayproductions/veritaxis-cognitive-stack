import pdfplumber

def extract_text_from_pdf(pdf_path, output_path):
    with pdfplumber.open(pdf_path) as pdf:
        with open(output_path, 'w', encoding='utf-8') as output_file:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    output_file.write(text + '\n')

if __name__ == "__main__":
    pdf_path = "S:/dev/pixelloop/Pixel Logic - A Guide to Pixel Art.pdf"
    output_path = "S:/dev/pixelloop/docs/extracted_pixel_logic_manual.txt"
    extract_text_from_pdf(pdf_path, output_path)
    print(f"Text extracted and saved to {output_path}")
