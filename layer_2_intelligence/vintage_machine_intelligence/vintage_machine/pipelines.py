
from __future__ import annotations
from typing import Literal
import numpy as np
from PIL import Image
from io import BytesIO
import os

# ---- Vendor tool imports ----
from config import ENABLE_BG_REMOVAL, ENABLE_LABEL_OCR, ENABLE_PHOTO_CAPTION, ENABLE_TREND_KEYWORDS
from vendors.wrappers import remove_bg, read_label, describe_image, get_trending_terms

PricingGoal = Literal["sell_fast", "fair_price", "top_dollar"]

# ---- pricing ----
def trimmed_stats(values: list[float], trim: float = 0.1):
    vals = [v for v in values if v and v > 0]
    if not vals: return {"median": None, "low": None, "high": None}
    arr = np.array(sorted(vals))
    n, k = len(arr), int(len(arr)*trim)
    core = arr[k:n-k] if n-2*k > 0 else arr
    return {"median": float(np.median(core)), "low": float(np.percentile(core,25)), "high": float(np.percentile(core,75))}

MARKET_FEE = 0.13
SHIPPING_PAD = 5.0

def price_suggest(sold_prices: list[float], goal: PricingGoal):
    stats = trimmed_stats(sold_prices)
    med, low, high = stats["median"], stats["low"], stats["high"]
    if med is None: return None
    if goal == "sell_fast": base = max(low, 0.92*med)
    elif goal == "fair_price": base = med
    elif goal == "top_dollar": base = high
    else: base = med
    list_price = round(base*(1+MARKET_FEE) + SHIPPING_PAD, 2)
    offer_floor = round(list_price * 0.85, 2)
    counter_floor = round(list_price * 0.9, 2)
    return {
        "list_price": list_price,
        "offer_floor": offer_floor,
        "counter_floor": counter_floor,
        "stats": stats
    }

# ---- listing pipeline ----
def build_full_listing(listing: dict):
    # Background removal
    if ENABLE_BG_REMOVAL and 'photos' in listing:
        for i, photo_path in enumerate(listing['photos']):
            try:
                processed = remove_bg(photo_path)
                out_path = photo_path.replace(".jpg", "_nobg.jpg")
                with open(out_path, "wb") as f:
                    f.write(processed)
                listing['photos'][i] = out_path
            except Exception as e:
                print(f"[BG REMOVAL] Error processing {photo_path}: {e}")

    # OCR label reading
    if ENABLE_LABEL_OCR and 'photos' in listing:
        ocr_results = []
        for photo_path in listing['photos']:
            try:
                texts = read_label(photo_path)
                ocr_results.extend(texts)
            except Exception as e:
                print(f"[OCR] Error on {photo_path}: {e}")
        if ocr_results:
            listing['description'] += "\n\n[Label OCR]: " + ", ".join(set(ocr_results))

    # AI photo caption
    if ENABLE_PHOTO_CAPTION and listing.get('photos'):
        try:
            caption = describe_image(listing['photos'][0])
            if caption:
                listing['description'] = caption + "\n\n" + listing['description']
        except Exception as e:
            print(f"[PHOTO CAPTION] Error: {e}")

    # Trending keywords
    if ENABLE_TREND_KEYWORDS and listing.get('category'):
        try:
            hot_terms = get_trending_terms(listing['category'])
            if hot_terms:
                listing.setdefault('tags', []).extend(hot_terms)
        except Exception as e:
            print(f"[TRENDS] Error fetching trends: {e}")

    return listing
