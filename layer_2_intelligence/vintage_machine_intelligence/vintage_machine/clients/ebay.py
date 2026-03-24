# ebay.py
"""
eBay client helpers for comps & pricing (Sandbox-ready).

- SOLD comps via Finding API (findCompletedItems) — uses EBAY_APP_ID (no OAuth)
- Optional Browse API stubs (OAuth) for active listings
- Trimmed stats (low/median/high) for quick pricing
- Sandbox forced (EBAY_ENV="sandbox")

Hardcoded for your sandbox App ID so it works without environment variables.
"""

from __future__ import annotations
import math
import datetime
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import httpx

# ---------- Endpoints ----------
FINDING_ENDPOINT_PROD = "https://svcs.ebay.com/services/search/FindingService/v1"
FINDING_ENDPOINT_SBX = "https://svcs.sandbox.ebay.com/services/search/FindingService/v1"
BROWSE_BASE = "https://api.ebay.com/buy/browse/v1"

# ---------- Hardcoded Sandbox Credentials ----------
EBAY_APP_ID = "JordanMa-GrandmaM-SBX-c815b7b88-0729d905"
EBAY_OAUTH_TOKEN = "PASTE-YOUR-SANDBOX-OAUTH-TOKEN-HERE"
DEFAULT_MARKETPLACE = "EBAY_US"
EBAY_ENV = "sandbox"  # Force sandbox mode

HTTP_TIMEOUT = 20.0
MAX_PER_PAGE_FINDING = 100
MAX_PER_PAGE_BROWSE = 200

# ---------- Helpers ----------
def _pct(a: List[float], p: float) -> float:
    if not a:
        return float("nan")
    idx = (len(a) - 1) * p
    lo, hi = int(math.floor(idx)), int(math.ceil(idx))
    if lo == hi:
        return a[lo]
    return a[lo] + (a[hi] - a[lo]) * (idx - lo)

def _trimmed_stats(values: List[float], trim: float = 0.1) -> Dict[str, Optional[float]]:
    vals = [float(v) for v in values if v and v > 0]
    if not vals:
        return {"median": None, "low": None, "high": None}
    vals.sort()
    n = len(vals)
    k = int(math.floor(n * trim))
    core = vals[k:n - k] if n - 2 * k > 0 else vals
    return {
        "median": float(_pct(core, 0.5)),
        "low": float(_pct(core, 0.25)),
        "high": float(_pct(core, 0.75)),
    }

@dataclass
class CompsResult:
    prices: List[float]
    currency: str
    stats: Dict[str, Optional[float]]
    meta: Dict[str, object]

def _finding_endpoint() -> str:
    return FINDING_ENDPOINT_SBX if EBAY_ENV == "sandbox" or "SBX" in EBAY_APP_ID else FINDING_ENDPOINT_PROD

# ---------- SOLD comps ----------
def get_sold_prices_finding(
    query: str,
    days: int = 90,
    max_items: int = 300,
    currency: str = "USD",
    app_id: Optional[str] = None,
) -> CompsResult:
    app = (app_id or EBAY_APP_ID).strip()
    if not app:
        print("[EBAY COMPS] ❌ Missing EBAY_APP_ID — cannot fetch live comps.")
        return CompsResult([], currency, {"median": None, "low": None, "high": None}, {"error": "Missing EBAY_APP_ID"})

    endpoint = _finding_endpoint()
    per_page = min(MAX_PER_PAGE_FINDING, 100)
    pages = max(1, (max_items + per_page - 1) // per_page)
    end_from = datetime.datetime.utcnow() - datetime.timedelta(days=days)

    # Debug
    masked = app[:10] + "****"
    print(f"[EBAY COMPS] App ID: {masked}")
    print(f"[EBAY COMPS] Endpoint: {endpoint}")
    print(f"[EBAY COMPS] Query: {query!r} | Window: {days} days | Target: {max_items}")

    common_params = {
        "OPERATION-NAME": "findCompletedItems",
        "SERVICE-VERSION": "1.13.0",
        "SECURITY-APPNAME": app,
        "RESPONSE-DATA-FORMAT": "JSON",
        "REST-PAYLOAD": "true",
        "keywords": query,
        "paginationInput.entriesPerPage": str(per_page),
        "itemFilter(0).name": "SoldItemsOnly",
        "itemFilter(0).value": "true",
        "itemFilter(1).name": "EndTimeFrom",
        "itemFilter(1).value": end_from.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
    }

    prices: List[float] = []
    with httpx.Client(timeout=HTTP_TIMEOUT) as client:
        page = 1
        while page <= pages and len(prices) < max_items:
            params = dict(common_params)
            params["paginationInput.pageNumber"] = str(page)
            r = client.get(endpoint, params=params)

            if r.status_code >= 400:
                print(f"[EBAY COMPS] ❌ HTTP {r.status_code} on page {page}")
                break

            try:
                data = r.json()
            except Exception:
                print("[EBAY COMPS] ❌ Non-JSON response")
                break

            resp = (data.get("findCompletedItemsResponse") or [{}])[0]
            sr = (resp.get("searchResult") or [{}])[0]
            items = sr.get("item", []) or []

            print(f"[EBAY COMPS] Page {page}: {len(items)} items")

            for it in items:
                try:
                    st = (it.get("sellingStatus") or [{}])[0]
                    cp = (st.get("currentPrice") or [{}])[0]
                    val = float(cp.get("__value__", 0.0))
                    cur = cp.get("@currencyId", currency)
                    if val > 0 and (not currency or cur == currency):
                        prices.append(val)
                        if len(prices) >= max_items:
                            break
                except Exception:
                    continue

            if not items:
                break
            page += 1

    stats = _trimmed_stats(prices, trim=0.1)

    if prices:
        print(f"[EBAY COMPS] ✅ Found {len(prices)} prices")
        print(f"[EBAY COMPS] Range: {min(prices):.2f}–{max(prices):.2f} {currency}")
        print(f"[EBAY COMPS] Stats: {stats}")
    else:
        print("[EBAY COMPS] ⚠️ No sold prices found.")

    return CompsResult(prices, currency, stats, {"query": query, "days": days, "count": len(prices), "endpoint": endpoint})

# ---------- OPTIONAL: Active listings via Browse API ----------
def _browse_headers() -> Dict[str, str]:
    headers = {
        "Content-Type": "application/json",
        "X-EBAY-C-MARKETPLACE-ID": DEFAULT_MARKETPLACE,
    }
    if EBAY_OAUTH_TOKEN:
        headers["Authorization"] = f"Bearer {EBAY_OAUTH_TOKEN}"
    return headers

def get_active_prices_browse(query: str, limit: int = 50) -> Tuple[List[float], Dict[str, object]]:
    if not EBAY_OAUTH_TOKEN:
        return [], {"error": "Missing EBAY_OAUTH_TOKEN"}

    url = f"{BROWSE_BASE}/item_summary/search"
    params = {"q": query, "limit": str(min(limit, MAX_PER_PAGE_BROWSE))}
    prices: List[float] = []

    with httpx.Client(timeout=HTTP_TIMEOUT) as client:
        r = client.get(url, headers=_browse_headers(), params=params)
        if r.status_code >= 400:
            return [], {"error": f"HTTP {r.status_code}"}
        try:
            data = r.json()
        except Exception:
            return [], {"error": "Non-JSON response"}

    for item in data.get("itemSummaries", []) or []:
        try:
            price_obj = item.get("price") or {}
            value = float(price_obj.get("value", 0.0))
            currency = price_obj.get("currency", "")
            if value > 0 and (not currency or currency == "USD"):
                prices.append(value)
        except Exception:
            continue

    return prices, {"count": len(prices), "endpoint": url}

__all__ = ["CompsResult", "get_sold_prices_finding", "get_active_prices_browse"]
