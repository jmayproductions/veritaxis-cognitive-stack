# crosslist.py
"""
Cross‑listing helpers for Etsy / Poshmark / Mercari.

What’s improved:
- Robust Etsy v3 draft creation with proper headers (supports OAuth Bearer + x-api-key).
- Optional Etsy image upload step (if listing_id returned and images present).
- Safer payload shaping: trims title to 140, caps tags to 13, coalesces description.
- Returns consistent result dicts: {"ok": bool, "platform": str, "data": ..., "error": ...}
- Playwright stubs accept env creds + headless toggle, but remain optional.
- Graceful fallbacks if env vars missing (never crash your pipeline).
"""

from __future__ import annotations
import os
import json
import time
from typing import Dict, List, Optional

import requests

from supplemental import ListingPack

# Optional Playwright import for browser automations
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None


# ========================
#  Environment / Config
# ========================

ETSY_API_KEY = os.getenv("ETSY_API_KEY")                # required by Etsy v3 for app id
ETSY_ACCESS_TOKEN = os.getenv("ETSY_ACCESS_TOKEN")      # strongly recommended: OAuth bearer
ETSY_SHOP_ID = os.getenv("ETSY_SHOP_ID")                # numeric shop id (string ok)
ETSY_TAXONOMY_ID = int(os.getenv("ETSY_TAXONOMY_ID", "1234"))  # TODO: map properly
ETSY_SHIPPING_PROFILE_ID = os.getenv("ETSY_SHIPPING_PROFILE_ID", "0")  # set in your shop

# Poshmark / Mercari creds (optional for automation)
POSH_EMAIL = os.getenv("POSH_EMAIL")
POSH_PASSWORD = os.getenv("POSH_PASSWORD")
MERCARI_EMAIL = os.getenv("MERCARI_EMAIL")
MERCARI_PASSWORD = os.getenv("MERCARI_PASSWORD")

# Timeouts
HTTP_TIMEOUT = 20


# ========================
#  Utilities
# ========================

def _limit(s: Optional[str], n: int) -> str:
    s = s or ""
    return s[:n]

def _etsy_headers() -> Dict[str, str]:
    """
    Etsy v3 generally expects OAuth Bearer; x-api-key alone may not be sufficient.
    We send both if available.
    """
    headers = {"Content-Type": "application/json"}
    if ETSY_API_KEY:
        headers["x-api-key"] = ETSY_API_KEY
    if ETSY_ACCESS_TOKEN:
        headers["Authorization"] = f"Bearer {ETSY_ACCESS_TOKEN}"
    return headers

def _etsy_img_headers() -> Dict[str, str]:
    headers = {}
    if ETSY_API_KEY:
        headers["x-api-key"] = ETSY_API_KEY
    if ETSY_ACCESS_TOKEN:
        headers["Authorization"] = f"Bearer {ETSY_ACCESS_TOKEN}"
    # Content-Type is set by requests when sending files/multipart
    return headers

def _safe_tags(tags: List[str], cap: int = 13) -> List[str]:
    seen = set()
    out: List[str] = []
    for t in (tags or []):
        t = (t or "").strip()
        if not t:
            continue
        t = _limit(t, 20)  # Etsy tag length guidance
        if t.lower() not in seen:
            seen.add(t.lower())
            out.append(t)
        if len(out) >= cap:
            break
    return out

def _desc_from_listing(listing: ListingPack) -> str:
    # Prefer platform-specific, then default
    return (
        listing.descriptions.get("etsy")
        or listing.descriptions.get("default")
        or ""
    ).strip()


# ========================
#  Etsy API Integration
# ========================

def _etsy_create_draft(listing: ListingPack) -> Dict:
    """
    Create a draft listing on Etsy (v3 application API).
    Returns Etsy response JSON or error dict.
    """
    if not ETSY_SHOP_ID:
        return {"ok": False, "error": "Missing ETSY_SHOP_ID"}

    # Strongly recommend having ETSY_ACCESS_TOKEN; warn if absent
    if not ETSY_ACCESS_TOKEN and not ETSY_API_KEY:
        return {"ok": False, "error": "Missing Etsy credentials (ETSY_ACCESS_TOKEN or ETSY_API_KEY)"}

    url = f"https://openapi.etsy.com/v3/application/shops/{ETSY_SHOP_ID}/listings"

    title = _limit(listing.titles.get("etsy") or listing.titles.get("default") or "", 140)
    description = _limit(_desc_from_listing(listing), 10000)
    tags = _safe_tags(listing.tags, cap=13)

    payload = {
        "title": title,
        "description": description,
        "price": float(listing.price_suggestions.get("list_price", 0.0) or 0.0),
        "quantity": 1,
        "who_made": "i_did",           # adjust if you resell
        "when_made": "before_2004",    # vintage rule of thumb; refine per item
        "taxonomy_id": ETSY_TAXONOMY_ID,
        "tags": tags,
        "materials": [],
        "shipping_profile_id": int(ETSY_SHIPPING_PROFILE_ID or 0),
        "shop_section_id": None,
        "state": "draft",
        # Optional shipping settings can be added if you do manual shipping instead of profile
    }

    try:
        resp = requests.post(url, headers=_etsy_headers(), json=payload, timeout=HTTP_TIMEOUT)
        if resp.status_code >= 400:
            return {"ok": False, "status": resp.status_code, "error": _limit(resp.text, 2000)}
        data = resp.json()
        return {"ok": True, "data": data}
    except Exception as e:
        return {"ok": False, "error": f"Etsy draft error: {e}"}

def _etsy_upload_images(listing_id: str, image_paths: List[str]) -> Dict:
    """
    Upload one or more images to an Etsy listing (draft).
    """
    if not ETSY_SHOP_ID:
        return {"ok": False, "error": "Missing ETSY_SHOP_ID"}
    if not image_paths:
        return {"ok": True, "data": []}

    # Endpoint: POST /v3/application/shops/{shop_id}/listings/{listing_id}/images
    url = f"https://openapi.etsy.com/v3/application/shops/{ETSY_SHOP_ID}/listings/{listing_id}/images"

    results = []
    try:
        for idx, path in enumerate(image_paths, start=1):
            if not os.path.isfile(path):
                results.append({"ok": False, "file": path, "error": "File not found"})
                continue
            with open(path, "rb") as f:
                files = {"image": (os.path.basename(path), f, "image/jpeg")}
                data = {"rank": idx}
                r = requests.post(url, headers=_etsy_img_headers(), files=files, data=data, timeout=HTTP_TIMEOUT)
                if r.status_code >= 400:
                    results.append({"ok": False, "file": path, "status": r.status_code, "error": _limit(r.text, 1000)})
                else:
                    results.append({"ok": True, "file": path, "data": r.json()})
            # small delay to be nice to the API
            time.sleep(0.2)
        ok = all(x.get("ok") for x in results if isinstance(x, dict))
        return {"ok": ok, "data": results}
    except Exception as e:
        return {"ok": False, "error": f"Etsy image upload error: {e}"}

def post_to_etsy(listing: ListingPack) -> Dict:
    """
    Create a draft listing on Etsy and upload images if present.
    """
    draft = _etsy_create_draft(listing)
    if not draft.get("ok"):
        return {"platform": "etsy", "ok": False, "error": draft.get("error"), "status": draft.get("status")}

    data = draft.get("data") or {}
    # v3 responds with listing id under "listing_id" or inside "results"
    listing_id = str(data.get("listing_id") or data.get("listingId") or data.get("data", {}).get("listing_id") or "")

    uploads = None
    if listing_id and (listing.processed_images or []):
        uploads = _etsy_upload_images(listing_id, listing.processed_images)

    return {
        "platform": "etsy",
        "ok": True,
        "data": {
            "draft": data,
            "image_uploads": uploads,
        },
    }


# ========================
#  Poshmark Automation
# ========================

def post_to_poshmark(listing: ListingPack, headless: bool = True) -> Dict:
    """
    Automate Poshmark draft creation with Playwright.
    NOTE: Selectors and flow are placeholders; you must complete them with your account flow.
    """
    if not sync_playwright:
        return {"platform": "poshmark", "ok": False, "error": "Playwright not installed. `pip install playwright` + `playwright install`"}

    if not POSH_EMAIL or not POSH_PASSWORD:
        return {"platform": "poshmark", "ok": False, "error": "Missing POSH_EMAIL/POSH_PASSWORD env vars"}

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=headless)
            page = browser.new_page()
            page.goto("https://poshmark.com/login", wait_until="domcontentloaded")
            # TODO: Implement actual login
            # page.fill("input[name='login_form[username_email]']", POSH_EMAIL)
            # page.fill("input[name='login_form[password]']", POSH_PASSWORD)
            # page.click("button[type='submit']")
            # page.wait_for_url("**/feed")

            # TODO: Navigate to sell page and fill fields
            # page.goto("https://poshmark.com/create-listing")
            # page.fill("input[name='title']", listing.titles.get("poshmark") or listing.titles.get("default",""))
            # page.fill("textarea[name='description']", listing.descriptions.get("poshmark") or listing.descriptions.get("default",""))
            # Upload images if desired with input[type='file']
            # page.set_input_files("input[type='file']", listing.processed_images)

            browser.close()
        return {"platform": "poshmark", "ok": True, "data": {"status": "stub_completed"}}
    except Exception as e:
        return {"platform": "poshmark", "ok": False, "error": f"Playwright error: {e}"}


# ========================
#  Mercari Automation
# ========================

def post_to_mercari(listing: ListingPack, headless: bool = True) -> Dict:
    """
    Automate Mercari draft creation with Playwright.
    NOTE: Selectors and flow are placeholders; you must complete them with your account flow.
    """
    if not sync_playwright:
        return {"platform": "mercari", "ok": False, "error": "Playwright not installed. `pip install playwright` + `playwright install`"}

    if not MERCARI_EMAIL or not MERCARI_PASSWORD:
        return {"platform": "mercari", "ok": False, "error": "Missing MERCARI_EMAIL/MERCARI_PASSWORD env vars"}

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=headless)
            page = browser.new_page()
            page.goto("https://www.mercari.com/login/", wait_until="domcontentloaded")
            # TODO: Implement actual login flow and listing creation

            browser.close()
        return {"platform": "mercari", "ok": True, "data": {"status": "stub_completed"}}
    except Exception as e:
        return {"platform": "mercari", "ok": False, "error": f"Playwright error: {e}"}


# ========================
#  Multi-Platform Posting
# ========================

def post_to_all_available(listing: ListingPack) -> Dict[str, Dict]:
    """
    Try posting to Etsy, Poshmark, and Mercari.
    Each result is namespaced and never raises uncaught exceptions.
    """
    results: Dict[str, Dict] = {}
    try:
        results["etsy"] = post_to_etsy(listing)
    except Exception as e:
        results["etsy"] = {"platform": "etsy", "ok": False, "error": f"internal error: {e}"}

    try:
        results["poshmark"] = post_to_poshmark(listing)
    except Exception as e:
        results["poshmark"] = {"platform": "poshmark", "ok": False, "error": f"internal error: {e}"}

    try:
        results["mercari"] = post_to_mercari(listing)
    except Exception as e:
        results["mercari"] = {"platform": "mercari", "ok": False, "error": f"internal error: {e}"}

    return results
