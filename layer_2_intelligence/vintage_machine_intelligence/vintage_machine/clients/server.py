# server.py
import os, math, datetime
from typing import List, Optional, Dict
from fastapi import FastAPI, HTTPException, Header
import httpx

# -------- CONFIG --------
EBAY_APP_ID = os.getenv("EBAY_APP_ID", "")   # eBay Production App ID (no OAuth needed)
REQUIRE_API_KEY = bool(os.getenv("REQUIRE_API_KEY", "false").lower() == "true")
SERVER_API_KEY = os.getenv("SERVER_API_KEY", "")  # optional simple auth for your server
FINDING_ENDPOINT = "https://svcs.ebay.com/services/search/FindingService/v1"
HTTP_TIMEOUT = 20.0
MAX_PER_PAGE = 100

app = FastAPI(title="Vintage Comps API", version="1.0.0")

def _trimmed_stats(values: List[float], trim: float = 0.10):
    vals = [float(v) for v in values if v and v > 0]
    if not vals:
        return {"median": None, "low": None, "high": None}
    vals.sort()
    n = len(vals)
    k = int(math.floor(n * trim))
    core = vals[k:n - k] if n - 2 * k > 0 else vals
    def pct(a, p):
        if not a: return None
        idx = (len(a)-1) * p
        lo, hi = int(math.floor(idx)), int(math.ceil(idx))
        if lo == hi: return a[lo]
        return a[lo] + (a[hi]-a[lo])*(idx-lo)
    return {"median": pct(core, 0.5), "low": pct(core, 0.25), "high": pct(core, 0.75)}

@app.get("/comps/sold")
async def comps_sold(
    query: str,
    days: int = 120,
    max_items: int = 250,
    currency: str = "USD",
    x_api_key: Optional[str] = Header(default=None)
):
    if REQUIRE_API_KEY and (not SERVER_API_KEY or x_api_key != SERVER_API_KEY):
        raise HTTPException(status_code=401, detail="Unauthorized")

    app_id = EBAY_APP_ID.strip()
    if not app_id:
        raise HTTPException(status_code=500, detail="Missing EBAY_APP_ID on server")

    per_page = min(MAX_PER_PAGE, 100)
    pages = max(1, (max_items + per_page - 1) // per_page)
    end_from = datetime.datetime.utcnow() - datetime.timedelta(days=days)

    common_params = {
        "OPERATION-NAME": "findCompletedItems",
        "SERVICE-VERSION": "1.13.0",
        "SECURITY-APPNAME": app_id,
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
    async with httpx.AsyncClient(timeout=HTTP_TIMEOUT) as client:
        page = 1
        while page <= pages and len(prices) < max_items:
            params = dict(common_params)
            params["paginationInput.pageNumber"] = str(page)
            r = await client.get(FINDING_ENDPOINT, params=params)
            if r.status_code >= 400:
                raise HTTPException(status_code=r.status_code, detail=f"eBay HTTP error on page {page}")
            data = r.json()
            resp = (data.get("findCompletedItemsResponse") or [{}])[0]
            items = (resp.get("searchResult") or [{}])[0].get("item", []) or []
            if not items:
                break
            for it in items:
                try:
                    st = (it.get("sellingStatus") or [{}])[0]
                    cp = (st.get("currentPrice") or [{}])[0]
                    val = float(cp.get("__value__", 0.0))
                    cur = cp.get("@currencyId", currency)
                    if val > 0 and cur == currency:
                        prices.append(val)
                        if len(prices) >= max_items:
                            break
                except Exception:
                    continue
            page += 1

    stats = _trimmed_stats(prices, trim=0.10)
    return {
        "prices": prices,
        "currency": currency,
        "stats": stats,
        "meta": {
            "query": query,
            "days": days,
            "count": len(prices),
            "source": "eBay Finding API",
        },
    }
