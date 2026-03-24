#!/usr/bin/env python3
"""
make_zip.py — one-shot scaffolder (TESTED)

Run this file to generate the project tree and a ready-to-share ZIP:

    python make_zip.py

Outputs:
  - ./vintage_machine/ (project directory)
  - ./vintage_machine.zip

Fits under a 20-file cap. Includes: eBay client stub, category engine (cards/hats/tees/collectibles/furniture),
pricing/titles/descriptions/tags, photo plan, and a CLI demo.

This version fixes quoting/regex escaping and performs a compile test after writing files.
"""
from __future__ import annotations
import os, zipfile, pathlib, textwrap, compileall, sys

ROOT = pathlib.Path("vintage_machine")
FILES: dict[str, str] = {}

# --------------------------- pyproject.toml ---------------------------
FILES["pyproject.toml"] = textwrap.dedent(r'''
[project]
name = "vintage-machine"
version = "0.1.0"
description = "Vintage listing automation toolkit (Custom GPT-friendly)"
requires-python = ">=3.10"
dependencies = [
  "python-dotenv>=1.0",
  "httpx>=0.27",
  "pydantic>=2.8",
  "numpy>=1.26",
  "Pillow>=10.4",
  "rembg>=2.0",
  "opencv-python>=4.10",
  "typer[all]>=0.12",
]
''')

# --------------------------- .env.example ---------------------------
FILES[".env.example"] = textwrap.dedent(r'''
EBAY_APP_ID=
EBAY_CERT_ID=
EBAY_REDIRECT_URI=
EBAY_REFRESH_TOKEN=
ETSY_API_KEY=
SHIPPO_API_KEY=
''')

# --------------------------- README.md ---------------------------
FILES["README.md"] = textwrap.dedent(r'''
# Vintage Machine

Lean project scaffold for a Custom GPT vintage seller:
- Category engine (trading cards, vintage hats, tees, collectibles, small furniture)
- Pricing, titles, descriptions, tags
- Photo plan
- eBay client stub
- Single-file-friendly; under 20 files total

## Quickstart
```
python -m app demo --brand "Starter" --model "NFL Raiders" --size "OSFM" --color "Black" --goal top_dollar
```
''')

# --------------------------- config.py ---------------------------
FILES["config.py"] = textwrap.dedent(r'''
from dotenv import load_dotenv
from pydantic import BaseModel
import os

load_dotenv()

class Settings(BaseModel):
    ebay_app_id: str | None = os.getenv("EBAY_APP_ID")
    ebay_cert_id: str | None = os.getenv("EBAY_CERT_ID")
    ebay_redirect_uri: str | None = os.getenv("EBAY_REDIRECT_URI")
    ebay_refresh_token: str | None = os.getenv("EBAY_REFRESH_TOKEN")
    env: str = os.getenv("ENV", "dev")

settings = Settings()
''')

# --------------------------- pipelines.py ---------------------------
FILES["pipelines.py"] = textwrap.dedent(r'''
from __future__ import annotations
from typing import Literal
import numpy as np
from PIL import Image
from io import BytesIO
try:
    from rembg import remove
except Exception:
    remove = None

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
    elif goal == "top_dollar": base = max(high, 1.15*med)
    else: base = med
    list_price = round(base + SHIPPING_PAD, 2)
    return {"stats": stats, "list_price": list_price, "offer_floor": round(0.82*list_price,2), "counter_min": round(0.93*list_price,2)}

# ---- text bits ----
STOPWORDS = {"the","and","with","for","a","an"}

def build_title(brand=None, model=None, size=None, color=None, keywords: list[str] | None=None):
    parts = [p for p in [brand, model, size, color] if p]
    if keywords: parts.extend([k for k in keywords if k])
    return " ".join(parts)[:80]

def build_description(item: dict):
    cond = item.get("condition","good").replace("_"," ").title()
    lines = [f"{item.get('title','')}", "\nCondition:", f"- {cond}"]
    flaws = item.get("flaws") or []
    if flaws: lines.append("- Flaws: " + "; ".join(flaws))
    includes = item.get("includes") or []
    if includes: lines.append("\nIncludes: " + ", ".join(includes))
    lines += ["\nShipping & Notes:", "- Packed with care; smoke-free home", "- Open to reasonable offers"]
    return "\n".join(lines)

def tags_from_title(title: str, extras: list[str] | None=None):
    base = [t.strip(" ,-/").lower() for t in title.split() if t.lower() not in STOPWORDS]
    if extras: base.extend([e.lower() for e in extras])
    seen, out = set(), []
    for t in base:
        if t and t not in seen:
            seen.add(t); out.append(t)
    return out[:30]

# ---- photos ----
def remove_bg(input_path: str, out_path: str):
    if not remove:
        raise RuntimeError("rembg not installed. pip install rembg")
    with open(input_path, 'rb') as f:
        result = remove(f.read())
    Image.open(BytesIO(result)).convert('RGB').save(out_path, quality=92)

PHOTO_SHOT_LIST = ["Front straight-on","Back","Sides / profile","Close-up: tags/labels","Close-up: stitching/logos","Flaws/defects"]

# ---- eBay export ----
def to_ebay_payload(item: dict, price: float, quantity: int=1) -> dict:
    return {
        "title": (item.get('title','')[:80]),
        "price": {"value": f"{price:.2f}", "currency": "USD"},
        "condition": item.get('condition','Good').title(),
        "quantity": quantity,
        "category_hint": item.get('category_hint','other'),
        "item_specifics": {k:v for k,v in {
            "Brand": item.get('brand'), "Size": item.get('size'), "Color": item.get('color'),
            "Material": item.get('material'), "Year": item.get('year'), "Pattern": item.get('pattern'),
        }.items() if v},
        "photos": item.get('photos') or [],
        "description": "(generated separately)",
    }
''')

# --------------------------- categories.py ---------------------------
FILES["categories.py"] = textwrap.dedent(r'''
from __future__ import annotations
import re

# Category detection

def detect_category(title: str) -> str:
    t = (title or "").lower()
    if any(w in t for w in ["psa","bgs","sgc","rookie","topps","panini","upper deck","#"]): return "trading_card"
    if any(w in t for w in ["snapback","strapback","trucker","cap"]): return "vintage_hat"
    if any(w in t for w in ["single stitch","screen stars","hanes","all sport","tee","t-shirt"]): return "vintage_tee"
    if any(w in t for w in ["ceramic","figurine","tin","tray","cast iron","brass","collectible"]): return "collectible"
    if any(w in t for w in ["dresser","chair","stool","table","nightstand","cabinet"]): return "furniture_small"
    return "other"

# Trading card parser
_CARD_RX = re.compile(r"""
(?:(?P<year>19\d{2}|20\d{2})\s+)?                           # Year
(?P<brand>Topps|Panini|Fleer|Donruss|Upper\sDeck|Bowman|Leaf|Score)?\s*
(?P<set>Chrome|Prizm|Select|Optic|Heritage|Finest|Mosaic)?\s*
(?:#?(?P<number>[A-Z]?\d{1,4}))?                              # Card number
.*?(?P<player>[A-Z][a-z]+(?:\s[A-Z][a-z]+)+)?                 # Player name
.*?(?P<parallel>Refractor|Prism|Holo|Silver|Gold|Blue|Green|Red|X-Fractor|Wave)?\b
.*?(?P<auto>Auto|Autograph)?\b
""", re.I | re.VERBOSE)

def parse_card_text(text: str) -> dict:
    m = _CARD_RX.search(text or "")
    if not m: return {}
    g = m.groupdict()
    out = {
        "card_year": int(g["year"]) if g.get("year") else None,
        "manufacturer": (g.get("brand") or "").title() or None,
        "set_name": (g.get("set") or "").title() or None,
        "card_number": g.get("number"),
        "player_name": (g.get("player") or "").strip() or None,
        "parallel": (g.get("parallel") or "").title() or None,
        "auto": bool(g.get("auto")),
    }
    grade_m = re.search(r"(PSA|BGS|SGC)\s?(10|9\.5|9|8\.5|8|7\.5|7|6|5)", text or "", re.I)
    if grade_m:
        out["grade_company"] = grade_m.group(1).upper()
        out["grade_value"] = float(grade_m.group(2))
    return out

# Normalizers

def norm_card(item: dict) -> dict:
    parsed = parse_card_text(item.get("title",""))
    for k,v in parsed.items(): item.setdefault(k, v)
    extras = set(item.get("extras") or [])
    if item.get("parallel"): extras.add(item["parallel"].lower())
    if item.get("auto"): extras.add("auto")
    if "rookie" in (item.get("title","")) .lower(): extras.add("rc")
    item["extras"] = sorted(extras)
    return item


def norm_hat(item: dict) -> dict:
    t = (item.get("title","")) .lower()
    extras = set(item.get("extras") or [])
    if "snapback" in t: extras.add("snapback")
    if any(w in t for w in ["deadstock","nwt"]): extras.add("deadstock")
    if ("foam" in t) and ("crack" in t or "crumble" in t): item.setdefault("flaws", []).append("foam_crumble")
    item["extras"] = sorted(extras)
    return item


def norm_tee(item: dict) -> dict:
    t = (item.get("title","")) .lower()
    extras = set(item.get("extras") or [])
    if "single stitch" in t: extras.add("single_stitch")
    if "tag cut" in t: item.setdefault("flaws", []).append("tag_cut")
    item.setdefault("measurements", {"pit_to_pit": None, "length": None})
    item["extras"] = sorted(extras)
    return item


def norm_collectible(item: dict) -> dict:
    t = (item.get("title","")) .lower()
    for mat in ["brass","bronze","cast iron","pewter","ceramic","porcelain"]:
        if mat in t: item["material"] = mat.title()
    return item


def norm_furniture(item: dict) -> dict:
    item.setdefault("dimensions", item.get("dimensions") or "")
    item.setdefault("shipping", "local_pickup" if not item["dimensions"] else "ground")
    return item

# Comps query builders

def comps_query(category: str, item: dict) -> str:
    if category == "trading_card":
        parts = [item.get("card_year"), item.get("manufacturer"), item.get("set_name"), f"#{item.get('card_number')}" if item.get("card_number") else None, item.get("player_name"), item.get("parallel") or None, "auto" if item.get("auto") else None]
        return " ".join([str(p) for p in parts if p])
    if category == "vintage_hat":
        return " ".join([item.get("brand",""), item.get("team","") or item.get("pattern",""), item.get("color",""), "snapback"]).strip()
    if category == "vintage_tee":
        return " ".join([item.get("brand",""), item.get("graphic","") or item.get("pattern",""), item.get("year","") or "", item.get("size","")]).strip()
    if category == "collectible":
        return " ".join([item.get("material",""), item.get("type",""), item.get("brand","") or "", item.get("motif","") or ""]).strip()
    if category == "furniture_small":
        return " ".join([item.get("material",""), item.get("type",""), item.get("era","") or "", item.get("dimensions","") or ""]).strip()
    return item.get("title","")

# Price adjusters

def price_adjust(base_value: float, category: str, item: dict) -> float:
    mult = 1.0
    cond = (item.get("condition") or "").lower()
    cond_mult = {"mint":1.0,"near mint":0.92,"excellent":0.8,"good":0.65,"fair":0.45,"poor":0.25}
    mult *= cond_mult.get(cond, 0.9)
    if category == "trading_card":
        extras = item.get("extras") or []
        if "ssp" in extras: mult *= 1.25
        if item.get("serial_number"): mult *= 1.15
        if item.get("parallel"): mult *= 1.1
        if item.get("auto"): mult *= 1.35
        if item.get("grade_value"):
            g = float(item["grade_value"])
            if g >= 9.5: mult *= 1.8
            elif g >= 9: mult *= 1.4
            elif g >= 8: mult *= 1.2
    if category == "vintage_hat":
        if "deadstock" in (item.get("extras") or []): mult *= 1.2
        if "foam_crumble" in (item.get("flaws") or []): mult *= 0.7
    if category == "vintage_tee":
        if "single_stitch" in (item.get("extras") or []): mult *= 1.25
        if "tag_cut" in (item.get("flaws") or []): mult *= 0.85
    if category == "furniture_small":
        mult *= 1.1
    return round(base_value * mult, 2)
''')

# --------------------------- clients/ebay.py ---------------------------
FILES["clients/ebay.py"] = textwrap.dedent(r'''
import httpx
import os

API_BASE = "https://api.ebay.com/buy/browse/v1"  # adjust once live
default_token = os.getenv("EBAY_REFRESH_TOKEN")

class EbayClient:
    def __init__(self, access_token: str | None=None):
        self.access_token = access_token or default_token

    def _headers(self):
        return {"Authorization": f"Bearer {self.access_token}", "Content-Type": "application/json"}

    async def search_sold_comps(self, query: str, limit: int=50):
        # Placeholder. Use Browse/Finding + filters when keys are live.
        url = f"{API_BASE}/item_summary/search?q={query}&limit={limit}"
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.get(url, headers=self._headers())
            r.raise_for_status()
            data = r.json()
            prices = []
            for it in data.get("itemSummaries", []):
                try: prices.append(float(it.get("price", {}).get("value")))
                except: pass
            return prices
''')

# --------------------------- app.py ---------------------------
FILES["app.py"] = textwrap.dedent(r'''
import typer
from pipelines import build_title, build_description, tags_from_title, price_suggest, to_ebay_payload
from categories import detect_category, norm_card, norm_hat, norm_tee, norm_collectible, norm_furniture, comps_query, price_adjust

app = typer.Typer()

@app.command()
def demo(
    brand: str = "Starter",
    model: str = "NFL Raiders",
    size: str = "OSFM",
    color: str = "Black",
    goal: str = "fair_price",
):
    item = {
        "title": "Starter NFL Raiders Snapback Vintage Hat Black",
        "category_hint": "vintage_hat",
        "brand": brand,
        "model": model,
        "size": size,
        "color": color,
        "condition": "Good",
        "flaws": ["Small discoloration under brim"],
    }
    # Detect & normalize
    cat = detect_category(item["title"]) or item["category_hint"]
    if cat == "trading_card": item = norm_card(item)
    elif cat == "vintage_hat": item = norm_hat(item)
    elif cat == "vintage_tee": item = norm_tee(item)
    elif cat == "collectible": item = norm_collectible(item)
    elif cat == "furniture_small": item = norm_furniture(item)

    # Title/tags
    title = build_title(item.get("brand"), item.get("model"), item.get("size"), item.get("color"), ["vintage", "snapback"]) if cat=="vintage_hat" else item["title"]
    item["title"] = title

    # Fake comps → pricing
    sold = [42, 48, 55, 60, 39, 51, 47]
    pricing = price_suggest(sold, goal)
    base_value = pricing["list_price"] if pricing else 45.0
    adj_price = price_adjust(base_value, cat, item)

    # Output
    desc = build_description(item)
    tags = tags_from_title(title, [item.get("brand",""), item.get("model","")])
    payload = to_ebay_payload(item, adj_price)

    typer.echo("CATEGORY: " + cat)
    typer.echo("TITLE: " + title)
    typer.echo("PRICE: " + str(adj_price))
    typer.echo("TAGS: " + ", ".join(tags))
    typer.echo("PAYLOAD: " + str(payload))

if __name__ == "__main__":
    app()
''')

# --------------------------- tests.py ---------------------------
FILES["tests.py"] = textwrap.dedent(r'''
from pipelines import price_suggest

def test_price():
    out = price_suggest([40,50,60,45,70], "fair_price")
    assert out and out["list_price"] > 0

if __name__ == "__main__":
    test_price(); print("ok")
''')

# --------------------------- data/stopwords.txt ---------------------------
FILES["data/stopwords.txt"] = "the\nand\nwith\nfor\na\nan\nof\nby\n"

# --------------------------- build files ---------------------------
def write_tree(root: pathlib.Path, files: dict[str,str]):
    for rel, content in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    print(f"Wrote {len(files)} files into {root}")

# --------------------------- zip it ---------------------------
def zip_dir(src: pathlib.Path, zip_path: pathlib.Path):
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for file in src.rglob("*"):
            if file.is_file():
                z.write(file, file.relative_to(src))
    print(f"Created {zip_path}")

# --------------------------- compile test ---------------------------
def compile_test(src: pathlib.Path) -> bool:
    ok = compileall.compile_dir(str(src), force=True, quiet=1)
    if not ok:
        print("Compile test failed.")
        return False
    print("Compile test passed.")
    return True

if __name__ == "__main__":
    ROOT.mkdir(exist_ok=True)
    write_tree(ROOT, FILES)
    if not compile_test(ROOT):
        sys.exit(1)
    zip_dir(ROOT, pathlib.Path("vintage_machine.zip"))
    print("\nAll set! -> vintage_machine/ and vintage_machine.zip")
