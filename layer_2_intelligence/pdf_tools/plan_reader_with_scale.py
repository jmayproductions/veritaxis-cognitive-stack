#!/usr/bin/env python3
"""
Plan Reader with Pip-Compile bootstrap, OCR scale detection, and polygon area at true units.

What this script does
---------------------
1) **Bootstraps dependencies** using pip-tools:
   - Ensures `pip-tools` is installed
   - Compiles `requirements.in` → `requirements.txt`
   - Installs from `requirements.txt`

2) **Converts a PDF sheet to an image** at a known DPI (default 300), runs OCR to
   detect a printed scale like `SCALE 1/4" = 1'-0"`, and converts pixels↔units.

3) **Computes area of (possibly overlapping) polygons** given in image pixel
   coordinates by unioning them and returning the result in square feet or meters.

Usage examples
--------------
# A) One-time dependency setup (creates requirements.txt and installs)
python plan_reader_with_scale.py --setup-deps

# B) Detect scale from a PDF and compute sample polygon area at true units
python plan_reader_with_scale.py --pdf plan.pdf --dpi 300 --sample-polygons --units ft

# C) Use your own polygons JSON (relative to PDF first page image at `--dpi`)
python plan_reader_with_scale.py --pdf plan.pdf --polygons polygons.json --units m

Polygons JSON shape
-------------------
{
  "polygons": [
    [[x1,y1], [x2,y2], ..., [xN,yN]],   # polygon 1 in pixel coords
    [[...], ...]                        # polygon 2 ... (overlap allowed)
  ]
}

Notes
-----
- OCR scale detection supports common formats like: `SCALE 1/8" = 1'-0"`, `Scale 3/16"=1'-0"`.
- If scale text is not found you can pass `--scale-in-per-ft 0.25` (meaning 1/4" per 1')
  to override. The script will still use your `--dpi`.
- For PDFs without a printed scale, you can also pass `--pixels-per-foot` directly.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from fractions import Fraction
from typing import List, Tuple, Optional

# ---------------------------
# Bootstrap: pip-compile flow
# ---------------------------

DEFAULT_REQUIREMENTS_IN = """
# Core image/PDF/OCR stack
pdf2image
pillow
pytesseract
opencv-python
numpy
shapely

# Optional: for Windows poppler binaries help
# (On macOS: `brew install poppler`; on Ubuntu: `apt-get install poppler-utils tesseract-ocr`)
# poppler-utils
""".strip() + "\n"


def run(cmd: List[str], check: bool = True) -> subprocess.CompletedProcess:
    print("$", " ".join(cmd))
    return subprocess.run(cmd, check=check)


def ensure_pip_tools() -> None:
    try:
        import piptools  # type: ignore
        return
    except Exception:
        print("pip-tools not found; installing...")
        run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], check=True)
        run([sys.executable, "-m", "pip", "install", "pip-tools"], check=True)


def compile_and_install(requirements_in: str = "requirements.in",
                        requirements_txt: str = "requirements.txt") -> None:
    if not os.path.exists(requirements_in):
        print(f"{requirements_in} missing; creating a sensible default...")
        with open(requirements_in, "w", encoding="utf-8") as f:
            f.write(DEFAULT_REQUIREMENTS_IN)
    ensure_pip_tools()
    # Compile lockfile
    run([sys.executable, "-m", "piptools", "compile", requirements_in, "-o", requirements_txt], check=True)
    # Install from the compiled lockfile
    run([sys.executable, "-m", "pip", "install", "-r", requirements_txt], check=True)


# ---------------------------
# PDF → image + OCR scale detection
# ---------------------------

@dataclass
class ScaleResult:
    pixels_per_foot: float
    dpi: int
    scale_in_per_ft: float  # e.g., 0.25 for 1/4" = 1'-0"
    raw_text: str


def pdf_to_images(pdf_path: str, dpi: int = 300) -> List[str]:
    from pdf2image import convert_from_path  # imported post-setup
    pages = convert_from_path(pdf_path, dpi=dpi)
    out_dir = os.path.join(os.path.dirname(pdf_path) or ".", "_images")
    os.makedirs(out_dir, exist_ok=True)
    out_paths = []
    for i, pg in enumerate(pages):
        pth = os.path.join(out_dir, f"page_{i+1}.png")
        pg.save(pth, "PNG")
        out_paths.append(pth)
    return out_paths


SCALE_PATTERNS = [
    # Examples: SCALE 1/4" = 1'-0"   |   Scale 3/16"=1'-0"
    re.compile(r"SCALE\s*([0-9]+\s*/\s*[0-9]+)\s*\"?\s*=\s*1\s*['’]-?0\s*\"?", re.IGNORECASE),
    re.compile(r"Scale\s*([0-9]+\s*/\s*[0-9]+)\s*\"?\s*=\s*1\s*['’]-?0\s*\"?", re.IGNORECASE),
]


def ocr_image(image_path: str) -> str:
    import pytesseract  # imported post-setup
    from PIL import Image
    text = pytesseract.image_to_string(Image.open(image_path))
    return text


def parse_scale_from_text(text: str) -> Optional[float]:
    """Return inches-per-foot (float) if found, e.g., 0.25 for 1/4" = 1'-0"."""
    for pat in SCALE_PATTERNS:
        m = pat.search(text)
        if m:
            frac = m.group(1).replace(" ", "")  # like 1/8
            try:
                val = float(Fraction(frac))
                return val
            except Exception:
                continue
    return None


def detect_scale_from_pdf_first_page(pdf_path: str, dpi: int = 300) -> Optional[ScaleResult]:
    images = pdf_to_images(pdf_path, dpi=dpi)
    if not images:
        return None
    text = ocr_image(images[0])
    in_per_ft = parse_scale_from_text(text)
    if in_per_ft is None:
        return None
    ppf = dpi * in_per_ft  # pixels per foot = dpi * inches-per-foot
    return ScaleResult(pixels_per_foot=ppf, dpi=dpi, scale_in_per_ft=in_per_ft, raw_text=text)


# ---------------------------
# Polygon union + true-area
# ---------------------------

from math import isclose

def area_sqft_from_polygons(polygons_px: List[List[Tuple[float, float]]], pixels_per_foot: float) -> float:
    from shapely.geometry import Polygon
    from shapely.ops import unary_union

    polys = [Polygon(coords) for coords in polygons_px if len(coords) >= 3]
    if not polys:
        return 0.0
    merged = unary_union(polys)

    # Pixel area → square feet. Each axis scaled by (1 / pixels_per_foot)
    # So area scales by (1 / ppf^2)
    px_area = merged.area
    sq_ft = px_area / (pixels_per_foot ** 2)
    return float(sq_ft)


def sqft_to_sqm(area_sqft: float) -> float:
    return area_sqft * 0.09290304


# ---------------------------
# Helpers: sample polygons
# ---------------------------

def make_sample_polygons(img_width: int = 3000, img_height: int = 2000) -> List[List[Tuple[float, float]]]:
    """Two overlapping rectangles forming a multi-section shape in pixel coords."""
    # Rect A (left)
    A = [(200, 300), (1400, 300), (1400, 1200), (200, 1200)]
    # Rect B (right, overlapping A by ~200 px)
    B = [(1200, 700), (2600, 700), (2600, 1700), (1200, 1700)]
    return [A, B]


# ---------------------------
# CLI
# ---------------------------

def main() -> None:
    ap = argparse.ArgumentParser(description="Plan reader with pip-compile, OCR scale detection, and polygon area at true units.")
    ap.add_argument("--setup-deps", action="store_true", help="Compile requirements.in → requirements.txt and install.")
    ap.add_argument("--requirements-in", default="requirements.in", help="Path to requirements.in")
    ap.add_argument("--requirements-txt", default="requirements.txt", help="Path to requirements.txt output")

    ap.add_argument("--pdf", type=str, help="PDF plan to read (first page used for scale)")
    ap.add_argument("--dpi", type=int, default=300, help="DPI for PDF-to-image conversion (affects scale)")

    ap.add_argument("--polygons", type=str, help="JSON path with {\"polygons\": [[[x,y],...], ...]} in pixel coords")
    ap.add_argument("--sample-polygons", action="store_true", help="Use built-in overlapping rectangles as sample")

    ap.add_argument("--units", choices=["ft", "m"], default="ft", help="Output area units (square)")

    scale = ap.add_mutually_exclusive_group()
    scale.add_argument("--scale-in-per-ft", type=float, help="Override inches-per-foot scale (e.g., 0.25 for 1/4\"=1'-0\")")
    scale.add_argument("--pixels-per-foot", type=float, help="Override pixels-per-foot directly")

    args = ap.parse_args()

    if args.setup_deps:
        compile_and_install(args.requirements_in, args.requirements_txt)
        print("Dependency setup complete.")
        return

    # Validate polygons input selection
    if not args.sample_polygons and not args.polygons:
        ap.error("Please provide --sample-polygons or --polygons <file.json> (and optionally --pdf for scale detection).")

    # Determine pixels-per-foot
    ppf: Optional[float] = None
    raw_text = ""

    if args.pixels_per_foot:
        ppf = float(args.pixels_per_foot)
        print(f"Using user-provided pixels-per-foot = {ppf}")

    elif args.scale_in_per_ft is not None:
        ppf = args.dpi * float(args.scale_in_per_ft)
        print(f"Using override scale {args.scale_in_per_ft}\" per foot @ {args.dpi} dpi → {ppf:.3f} px/ft")

    elif args.pdf:
        s = detect_scale_from_pdf_first_page(args.pdf, dpi=args.dpi)
        if s is not None:
            ppf = s.pixels_per_foot
            raw_text = s.raw_text
            print(f"Detected scale: {s.scale_in_per_ft}\" per foot @ {s.dpi} dpi → {ppf:.3f} px/ft")
        else:
            print("Could not auto-detect SCALE from first page OCR. You can pass --scale-in-per-ft or --pixels-per-foot.")

    if ppf is None:
        ap.error("No pixels-per-foot could be determined. Provide --pdf with printed SCALE, or pass an override.")

    # Load polygons
    if args.sample_polygons:
        polys = make_sample_polygons()
        print("Using built-in sample polygons (two overlapping rectangles).")
    else:
        with open(args.polygons, "r", encoding="utf-8") as f:
            data = json.load(f)
        polys = [[(float(x), float(y)) for x, y in poly] for poly in data.get("polygons", [])]
        if not polys:
            print("No polygons found in file.")
            sys.exit(1)

    area_ft2 = area_sqft_from_polygons(polys, ppf)
    if args.units == "ft":
        print(f"Area (unioned): {area_ft2:.2f} square feet")
    else:
        print(f"Area (unioned): {sqft_to_sqm(area_ft2):.2f} square meters")

    # Optional dump for debugging
    out = {
        "pixels_per_foot": ppf,
        "units": args.units,
        "area_sqft": area_ft2,
        "area_sqm": sqft_to_sqm(area_ft2),
        "ocr_excerpt": raw_text[:500] if raw_text else "",
    }
    with open("plan_reader_output.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print("Wrote plan_reader_output.json")


if __name__ == "__main__":
    main()
