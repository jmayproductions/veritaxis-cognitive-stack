import PyPDF2
import os
import re

def extract_text_from_pdf(pdf_path):
    """
    Extract text content from a PDF file.

    Args:
        pdf_path (str): Path to the PDF file.

    Returns:
        str: Extracted text content.
    """
    text_content = ""
    try:
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                text_content += page.extract_text() + "\n"
    except Exception as e:
        print(f"Error reading {pdf_path}: {e}")
    return text_content

if __name__ == "__main__":
    # Define the paths to the PDF files
    pdf_files = [
        "s:\\dev\\spritesheetparser\\2104.14553v2.pdf",
        "s:\\dev\\spritesheetparser\\ANIMATION LOGIC_ (7).pdf",
        "s:\\dev\\spritesheetparser\\Art Logic 2.pdf",
        "s:\\dev\\spritesheetparser\\ArtAniLogic (3).pdf",
        "s:\\dev\\spritesheetparser\\Davies R. The Complete Guide To Isometric Pixel Art. Special Edition 2008.pdf",
        "s:\\dev\\spritesheetparser\\Pixel Logic - A Guide to Pixel Art.pdf",
        "s:\\dev\\spritesheetparser\\spritesheet_ingestor\\Dawe J., Humphries M. Make YourOwn Pixel Art 2019.pdf",
        "s:\\dev\\spritesheetparser\\Xu_APES_Articulated_Part_Extraction_From_Sprite_Sheets_CVPR_2022_paper.pdf"
    ]

    # Extract and save content for each PDF
    for pdf_path in pdf_files:
        if os.path.exists(pdf_path):
            print(f"Extracting content from: {pdf_path}")
            content = extract_text_from_pdf(pdf_path)

            # Generate a unique output file name
            sanitized_name = re.sub(r'[^a-zA-Z0-9]', '_', os.path.basename(pdf_path).replace('.pdf', ''))
            output_path = os.path.join(
                os.path.dirname(pdf_path), f"{sanitized_name}_content.txt"
            )

            with open(output_path, "w", encoding="utf-8") as output_file:
                output_file.write(content)
            print(f"Content saved to: {output_path}")
        else:
            print(f"File not found: {pdf_path}")
