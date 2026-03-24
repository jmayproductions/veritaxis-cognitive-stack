# categories.py
"""
Category detection & normalization utilities for Vintage Machine.
"""

import re
from typing import Dict, Optional

# Basic keyword mapping for primary categories
CATEGORY_KEYWORDS = {
    "trading_card": [
        "card", "pokemon", "yugioh", "magic the gathering", "mtg", "sports card",
        "rookie card", "panini", "topps", "fleer", "bowman"
    ],
    "vintage_hat": [
        "hat", "snapback", "fitted cap", "baseball cap", "trucker hat", "beanie"
    ],
    "vintage_tee": [
        "t-shirt", "tee", "band shirt", "concert shirt", "graphic tee"
    ],
    "collectible": [
        "figurine", "statue", "collectible", "bobblehead", "toy", "lego", "funko"
    ],
    "furniture_small": [
        "chair", "table", "stool", "lamp", "side table", "bench"
    ],
}


def detect_category(text: str) -> Optional[str]:
    """
    Detect category based on keywords in text.
    Returns category key or None if no match.
    """
    text_lower = text.lower()
    for cat, keywords in CATEGORY_KEYWORDS.items():
        for kw in keywords:
            if re.search(rf"\b{re.escape(kw)}\b", text_lower):
                return cat
    return None


# ------------------------
# Normalization templates
# ------------------------
def norm_card(item: Dict) -> Dict:
    """
    Normalize trading card fields.
    """
    defaults = {
        "category": "trading_card",
        "brand": item.get("brand") or "Unbranded",
        "model": item.get("model") or "Card",
        "condition": item.get("condition") or "Good",
        "size": None,
    }
    return {**defaults, **item}


def norm_hat(item: Dict) -> Dict:
    """
    Normalize vintage hat fields.
    """
    defaults = {
        "category": "vintage_hat",
        "brand": item.get("brand") or "Unknown",
        "size": item.get("size") or "OSFM",
        "condition": item.get("condition") or "Good",
    }
    return {**defaults, **item}


def norm_tee(item: Dict) -> Dict:
    """
    Normalize vintage tee fields.
    """
    defaults = {
        "category": "vintage_tee",
        "brand": item.get("brand") or "Unknown",
        "size": item.get("size") or "L",
        "condition": item.get("condition") or "Good",
    }
    return {**defaults, **item}


def norm_collectible(item: Dict) -> Dict:
    """
    Normalize collectible fields.
    """
    defaults = {
        "category": "collectible",
        "brand": item.get("brand") or "Unknown",
        "condition": item.get("condition") or "Good",
    }
    return {**defaults, **item}


def norm_furniture(item: Dict) -> Dict:
    """
    Normalize small furniture fields.
    """
    defaults = {
        "category": "furniture_small",
        "material": item.get("material") or "Wood",
        "condition": item.get("condition") or "Good",
    }
    return {**defaults, **item}


# ------------------------
# Comps and price tweaks
# ------------------------
def comps_query(item: Dict) -> str:
    """
    Build a search query for comps.
    """
    parts = [item.get("brand", ""), item.get("model", ""), item.get("category", "")]
    return " ".join([p for p in parts if p]).strip()


def price_adjust(price: float, category: str, item: Dict) -> float:
    """
    Adjust base price based on category and item attributes.
    """
    if category == "trading_card" and item.get("condition", "").lower() == "mint":
        price *= 1.25
    elif category == "vintage_hat" and "deadstock" in item.get("condition", "").lower():
        price *= 1.15
    elif category == "vintage_tee" and "single stitch" in item.get("description", "").lower():
        price *= 1.2
    elif category == "collectible" and "limited" in item.get("description", "").lower():
        price *= 1.3
    elif category == "furniture_small" and item.get("material", "").lower() == "solid wood":
        price *= 1.2
    return round(price, 2)
