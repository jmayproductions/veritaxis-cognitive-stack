# supplemental.py
from __future__ import annotations
from typing import Dict, List, Union, Optional
import os
import uuid

# Optional deps (we won't crash if they're missing)
try:
    import cv2
except Exception:
    cv2 = None

import numpy as np
from PIL import Image, ImageOps

try:
    import pytesseract
except Exception:
    pytesseract = None

from categories import (
    detect_category, norm_card, norm_hat, norm_tee, norm_collectible, norm_furniture, comps_query
)
from pipelines import (
    build_title, build_description, tags_from_title, price_suggest, price_adjust,
    remove_bg, to_ebay_payload, PHOTO_SHOT_LIST
)

# ---------- Data container ----------
class ListingPack:
    def __init__(self):
        self.category: str = ""
        self.titles: Dict[str, str] = {}              # {"default": "...", "etsy": "...", ...}
        self.descriptions: Dict[str, str] = {}        # {"default": "..."}
        self.price_suggestions: Dict[str, float] = {} # {"list_price": float, "stats": {...}, ...}
        self.tags: List[str] = []
        self.processed_images: List[str] = []
        self.sku: str = ""
        self.photo_plan: List[str] = PHOTO_SHOT_LIST
        self.platform_specific: Dict = {}             # freeform: comps_query, extras, etc.
        self.ebay_payload: Dict = {}

# ---------- Helpers ----------
def _safe_mkdir(path: str) -> None:
    os.makedirs(path, exist_ok=True)

def _normalize_str(s: Optional[str]) -> str:
    return (s or "").strip()

def _guess_title_from_filename(path: str) -> str:
    base = os.path.splitext(os.path.basename(path))[0]
    base = base.replace("_", " ").replace("-", " ")
    return base[:80]

def _detect_color_basic(image_np: Optional[np.ndarray]) -> str:
    """
    Simple dominant color guess. Works even if cv2 is missing (via PIL->np).
    """
    if image_np is None or image_np.size == 0:
        return "Unknown"
    mean = image_np.mean(axis=(0, 1))
    if mean.max() < 45:
        return "Black"
    red_like = (mean[0] if mean[0] > mean[-1] else mean[-1])
    if red_like > (mean.mean() + 35):
        return "Red"
    return "Unknown"

def _load_image_np(image_path: str) -> Optional[np.ndarray]:
    if not os.path.isfile(image_path):
        return None
    try:
        if cv2 is not None:
            img = cv2.imread(image_path)
            return img
        im = Image.open(image_path)
        im = ImageOps.exif_transpose(im)  # fix orientation from EXIF
        return np.array(im)
    except Exception:
        return None

def _ocr_text(image_path: str) -> str:
    if pytesseract is None:
        return ""
    try:
        im = Image.open(image_path)
        im = ImageOps.exif_transpose(im)  # correct orientation
        text = pytesseract.image_to_string(im)
        return (text or "").strip()
    except Exception:
        return ""

def extract_image_features(image_path: str) -> Dict:
    """
    Extract minimal details from an image using OCR + simple color detection.
    Never raises on optional-lib failures; returns best-effort fields.
    """
    ocr_text = _ocr_text(image_path)
    arr = _load_image_np(image_path)
    color = _detect_color_basic(arr)
    title_seed = (ocr_text.splitlines()[0] if ocr_text else "") or _guess_title_from_filename(image_path)
    return {
        "title": title_seed[:80] if title_seed else "",
        "raw_ocr": ocr_text,
        "color": color
    }

def process_images(image_path: str, output_dir: str, try_remove_bg: bool = True) -> List[str]:
    """
    Remove background if rembg is available; otherwise copy + normalize orientation.
    Returns a list with the processed image path (single image for now).
    """
    _safe_mkdir(output_dir)
    out_path = os.path.join(output_dir, "clean.jpg")

    if try_remove_bg:
        try:
            remove_bg(image_path, out_path)
            return [out_path]
        except Exception:
            pass

    try:
        im = Image.open(image_path)
        im = ImageOps.exif_transpose(im)
        im.convert("RGB").save(out_path, format="JPEG", quality=92, optimize=True)
        return [out_path]
    except Exception:
        return [image_path] if os.path.isfile(image_path) else []

def _seed_title(item: Dict) -> str:
    brand = _normalize_str(item.get("brand"))
    model = _normalize_str(item.get("model"))
    size  = _normalize_str(item.get("size"))
    color = _normalize_str(item.get("color"))
    extras = item.get("title_extras", []) or []
    if any([brand, model, size, color]):
        return build_title(brand, model, size, color, extras if isinstance(extras, list) else [])
    return _normalize_str(item.get("title"))

def _sku_from(title: str, category: str) -> str:
    # deterministic but compact
    base = f"{category}|{title}".encode("utf-8", errors="ignore")
    short = abs(hash(base)) % 100_000
    return f"VM-{category[:3].upper()}-{short:05d}"

# ---------- Main builders ----------
def build_full_listing(input_data: Union[str, Dict], goal: str = "top_dollar") -> ListingPack:
    """
    Build a complete ListingPack from either:
      - a photo path (str), or
      - a text dict of item details (brand/model/size/color/title/etc.)
    LIVE eBay SOLD comps are used if EBAY_APP_ID is set.
    """
    listing = ListingPack()

    # 1) Gather item data
    if isinstance(input_data, str):
        photo_path = input_data
        item_data: Dict = extract_image_features(photo_path)
        item_data["image_path"] = photo_path
    elif isinstance(input_data, dict):
        item_data = input_data.copy()
    else:
        raise ValueError("Input must be a file path or an item detail dict")

    # 2) Detect category
    raw_title_source = item_data.get("title") or item_data.get("raw_ocr", "")
    cat = detect_category(raw_title_source) or _normalize_str(item_data.get("category_hint")) or "other"
    listing.category = cat

    # 3) Normalize per category
    if cat == "trading_card":
        item_data = norm_card(item_data)
    elif cat == "vintage_hat":
        item_data = norm_hat(item_data)
    elif cat == "vintage_tee":
        item_data = norm_tee(item_data)
    elif cat == "collectible":
        item_data = norm_collectible(item_data)
    elif cat == "furniture_small":
        item_data = norm_furniture(item_data)

    # 4) Title + tags
    title = _seed_title(item_data) or (_guess_title_from_filename(input_data) if isinstance(input_data, str) else "Vintage Item")
    item_data["title"] = title
    listing.titles["default"] = title
    listing.tags = tags_from_title(title, [item_data.get("brand", ""), item_data.get("model", ""), item_data.get("color", "")])

    # 5) Pricing (LIVE comps via eBay Finding API)
    sold_prices: List[float] = []
    try:
        from ebay import get_sold_prices_finding
        cq = comps_query(item_data)  # accepts dict in our categories.py implementation
        if not cq:
            # fallback to title text
            cq = title
        listing.platform_specific["comps_query"] = cq
        res = get_sold_prices_finding(cq, days=120, max_items=250)
        sold_prices = res.prices or []
        listing.platform_specific["comps_stats"] = {
            "currency": res.currency,
            "stats": res.stats,
            "count": len(sold_prices),
            "days": 120,
            "source": "eBay Finding API",
        }
    except Exception as e:
        listing.platform_specific["comps_error"] = f"{e}"

    pricing = None
    if sold_prices:
        pricing = price_suggest(sold_prices, goal)
    else:
        # graceful fallback so the pipeline still returns a listing
        pricing = price_suggest([42, 48, 55, 60, 39, 51, 47], goal)

    if pricing:
        adj_price = price_adjust(pricing["list_price"], cat, item_data)
        pricing["list_price"] = adj_price
        listing.price_suggestions = pricing

    # 6) Description
    listing.descriptions["default"] = build_description(item_data)

    # 7) Photo processing
    if isinstance(input_data, str) and os.path.isfile(input_data):
        listing.processed_images = process_images(input_data, "processed_images", try_remove_bg=True)
    elif isinstance(input_data, dict) and input_data.get("image_path") and os.path.isfile(input_data["image_path"]):
        listing.processed_images = process_images(input_data["image_path"], "processed_images", try_remove_bg=True)

    # 8) SKU
    listing.sku = _sku_from(title, cat)

    # 9) eBay payload (for convenience)
    if pricing:
        item_for_payload = item_data.copy()
        if listing.processed_images:
            item_for_payload["photos"] = listing.processed_images
        try:
            listing.ebay_payload = to_ebay_payload(item_for_payload, pricing["list_price"])
        except Exception:
            listing.ebay_payload = {"title": title, "price": pricing["list_price"]}

    return listing


# ---------- Orchestrator (optional: trends + policy + crosslist) ----------
def build_and_post_listing(input_data: Union[str, Dict],
                           goal: str = "top_dollar",
                           google_kw: Optional[List[str]] = None,
                           recalls_cache_seconds: int = 3600) -> Dict:
    """
    Build a full listing, optionally blend trends, run policy scan, and (optionally) crosslist.
    Returns:
      { "listing": ListingPack, "policy_results": {...}, "post_results": {...} }
    """
    listing = build_full_listing(input_data, goal=goal)

    # Try trends (fail-soft)
    try:
        from trends import gather_trends, boost_listing_with_trends
        seed_terms = google_kw or [listing.category] + listing.tags[:3]
        trend_bundle = gather_trends(keywords=[t for t in seed_terms if t], top_n=20)
        blended = trend_bundle.get("blended") or []
        if blended:
            boost_listing_with_trends(listing, blended, max_tags=20)
    except Exception:
        pass

    # Policy scan (fail-soft)
    policy_results = {}
    try:
        from policy_check import policy_scan
        policy_results = policy_scan(listing, recalls_cache_seconds=recalls_cache_seconds)
    except Exception:
        policy_results = {"blocked": False, "score": 100, "guidance": ["policy check unavailable"]}

    # Crosslist stubs (fail-soft, optional)
    post_results = {}
    try:
        from crosslist import post_to_etsy
        # Only draft to Etsy if safe
        if not policy_results.get("blocked"):
            post_results["etsy"] = post_to_etsy(listing)
        else:
            post_results["etsy"] = {"ok": False, "reason": "blocked by policy"}
    except Exception:
        post_results["etsy"] = {"ok": False, "error": "crosslist unavailable"}

    return {"listing": listing, "policy_results": policy_results, "post_results": post_results}
