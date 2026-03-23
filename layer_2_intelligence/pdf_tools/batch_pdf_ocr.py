# batch_pdf_ocr.py

from pdf2image import convert_from_path
import os
import json
from preprocess_ocr import preprocess_image
from dimension_parser import extract_text_with_boxes, parse_all_dimensions, find_best_scale

def pdf_to_images(pdf_path, output_folder, dpi=300):
    os.makedirs(output_folder, exist_ok=True)
    pages = convert_from_path(pdf_path, dpi=dpi)
    image_paths = []
    for i, page in enumerate(pages):
        img_path = os.path.join(output_folder, f"page_{i+1}.png")
        page.save(img_path, 'PNG')
        image_paths.append(img_path)
    return image_paths

def batch_process(pdf_path, output_folder="output"):
    images_folder = os.path.join(output_folder, "images")
    json_folder = os.path.join(output_folder, "json")
    os.makedirs(images_folder, exist_ok=True)
    os.makedirs(json_folder, exist_ok=True)

    for idx, img_path in enumerate(pdf_to_images(pdf_path, images_folder)):
        pre_img = preprocess_image(img_path)
        
        # 1. Raw OCR with bounding boxes
        ocr_data = extract_text_with_boxes(pre_img)

        # 2. Normalized dimensions (inches) & scale detection
        dims = parse_all_dimensions(ocr_data)
        scale_note, scale_factor = find_best_scale(dims, ocr_data)

        out_data = {
            "page_number": idx + 1,
            "ocr_boxes": ocr_data,
            "dimensions_in_inches": dims,
            "scale_note": scale_note,
            "scale_factor": scale_factor
        }

        with open(os.path.join(json_folder, f"page_{idx+1}.json"), "w") as f:
            json.dump(out_data, f, indent=2)

if __name__ == "__main__":
    import sys
    batch_process(sys.argv[1])
