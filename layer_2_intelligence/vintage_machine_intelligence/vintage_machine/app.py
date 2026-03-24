# app.py
from __future__ import annotations
import json
from typing import Optional, List

import typer

from pipelines import (
    build_title,
    build_description,
    tags_from_title,
    price_suggest,
    PHOTO_SHOT_LIST,
)
from categories import (
    detect_category,
    norm_card,
    norm_hat,
    norm_tee,
    norm_collectible,
    norm_furniture,
    comps_query,
    price_adjust,  # kept for demo parity
)
from supplemental import (
    build_full_listing,
    build_and_post_listing,
)

app = typer.Typer(help="Vintage Machine — CLI tools for vintage listing workflows.")


# ----------------------------
# Utilities
# ----------------------------
def _echo(obj, as_json: bool = True):
    if as_json:
        typer.echo(json.dumps(obj, indent=2, ensure_ascii=False))
    else:
        if isinstance(obj, (dict, list)):
            typer.echo(json.dumps(obj, indent=2, ensure_ascii=False))
        else:
            typer.echo(str(obj))


# ----------------------------
# Commands
# ----------------------------
@app.command(help="Quick demo using a vintage hat example.")
def demo(
    brand: str = typer.Option("Starter", help="Brand"),
    model: str = typer.Option("NFL Raiders", help="Model / pattern"),
    size: str = typer.Option("OSFM", help="Size"),
    color: str = typer.Option("Black", help="Color"),
    goal: str = typer.Option("fair_price", help="sell_fast | fair_price | top_dollar"),
    json_out: bool = typer.Option(True, "--json/--no-json", help="Output as JSON"),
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

    # Detect & normalize category
    cat = detect_category(item["title"]) or item["category_hint"]
    if cat == "trading_card":
        item = norm_card(item)
    elif cat == "vintage_hat":
        item = norm_hat(item)
    elif cat == "vintage_tee":
        item = norm_tee(item)
    elif cat == "collectible":
        item = norm_collectible(item)
    elif cat == "furniture_small":
        item = norm_furniture(item)

    # Title/tags
    title = (
        build_title(
            item.get("brand"), item.get("model"), item.get("size"), item.get("color"), ["vintage", "snapback"]
        )
        if cat == "vintage_hat"
        else item["title"]
    )
    item["title"] = title

    # Placeholder comps → pricing
    sold = [42, 48, 55, 60, 39, 51, 47]
    pricing = price_suggest(sold, goal)
    base_value = pricing["list_price"] if pricing else 45.0
    adj_price = price_adjust(base_value, cat, item)

    # Output
    desc = build_description(item)
    tags = tags_from_title(title, [item.get("brand", ""), item.get("model", "")])

    out = {
        "CATEGORY": cat,
        "TITLE": title,
        "PRICE": adj_price,
        "TAGS": tags,
        "DESCRIPTION": desc,
    }
    _echo(out, json_out)


@app.command("full-list", help="Generate a full Listing Pack from a text description.")
def full_list(
    text: str = typer.Argument(..., help='e.g.  "80s Starter Raiders satin jacket L black minor sleeve wear"'),
    goal: str = typer.Option("top_dollar", help="sell_fast | fair_price | top_dollar"),
    json_out: bool = typer.Option(True, "--json/--no-json", help="Output as JSON"),
):
    item = {"title": text}
    listing = build_full_listing(item, goal=goal)
    _echo(
        {
            "category": listing.category,
            "titles": listing.titles,
            "descriptions": listing.descriptions,
            "price_suggestions": listing.price_suggestions,
            "tags": listing.tags,
            "photo_plan": listing.photo_plan,
            "sku": listing.sku,
            "ebay_payload": listing.ebay_payload,
            "platform_specific": listing.platform_specific,
        },
        json_out,
    )


@app.command("photo-list", help="Generate a full Listing Pack from a photo (no posting).")
def photo_list(
    photo_path: str = typer.Argument(..., help="Path to a product photo"),
    goal: str = typer.Option("top_dollar", help="sell_fast | fair_price | top_dollar"),
    json_out: bool = typer.Option(True, "--json/--no-json"),
):
    listing = build_full_listing(photo_path, goal=goal)
    _echo(
        {
            "category": listing.category,
            "titles": listing.titles,
            "descriptions": listing.descriptions,
            "price_suggestions": listing.price_suggestions,
            "tags": listing.tags,
            "processed_images": listing.processed_images,
            "photo_plan": listing.photo_plan,
            "sku": listing.sku,
            "ebay_payload": listing.ebay_payload,
            "platform_specific": listing.platform_specific,
        },
        json_out,
    )


@app.command("photo-post", help="Build listing from a photo, blend trends, policy-scan, and crosslist (draft/automation).")
def photo_post(
    photo_path: str = typer.Argument(..., help="Path to a product photo"),
    goal: str = typer.Option("top_dollar", help="sell_fast | fair_price | top_dollar"),
    json_out: bool = typer.Option(True, "--json/--no-json"),
):
    result = build_and_post_listing(photo_path, goal=goal)
    _echo(
        {
            "category": result["listing"].category,
            "titles": result["listing"].titles,
            "tags": result["listing"].tags,
            "price_suggestions": result["listing"].price_suggestions,
            "policy_results": result["policy_results"],
            "post_results": result["post_results"],
            "sku": result["listing"].sku,
        },
        json_out,
    )


@app.command(help="Pricing advice only from a list of sold prices (comma-separated).")
def price(
    sold: str = typer.Argument(..., help="Comma-separated sold prices, e.g. 40,50,60,45"),
    goal: str = typer.Option("fair_price", help="sell_fast | fair_price | top_dollar"),
    json_out: bool = typer.Option(True, "--json/--no-json"),
):
    try:
        sold_list = [float(x.strip()) for x in sold.split(",") if x.strip()]
    except Exception:
        raise typer.BadParameter("Could not parse sold prices. Use comma-separated numbers.")
    advice = price_suggest(sold_list, goal)
    _echo(advice or {"error": "insufficient data"}, json_out)


@app.command(help="Show recommended photo shots.")
def photos(json_out: bool = typer.Option(True, "--json/--no-json")):
    _echo({"photo_plan": PHOTO_SHOT_LIST}, json_out)


@app.command(help="Run policy scan using a quick Listing Pack from text or a photo path.")
def policy(
    input_value: str = typer.Argument(..., help="Either a text description or a path to a photo"),
    goal: str = typer.Option("top_dollar", help="sell_fast | fair_price | top_dollar"),
    json_out: bool = typer.Option(True, "--json/--no-json"),
):
    # Build the listing from either text or photo
    if any(input_value.lower().endswith(ext) for ext in (".jpg", ".jpeg", ".png", ".webp")):
        listing = build_full_listing(input_value, goal=goal)
    else:
        listing = build_full_listing({"title": input_value}, goal=goal)

    # Lazy import to avoid circulars if users run partial installs
    from policy_check import policy_scan  # local import

    results = policy_scan(listing)
    _echo({"policy_results": results, "titles": listing.titles, "tags": listing.tags}, json_out)


if __name__ == "__main__":
    app()
