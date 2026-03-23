"""
Asset Generator — Stage 5.

Produces deployment assets: landing page, product description, ad creative, sales script.
"""
from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional

from ..models import (
    AssetType, DeploymentAsset, MELMode, OfferStack, PricingModel, ProductDefinition,
)


class AssetGenerator:
    """Generate deployment-ready copy assets for each product."""

    def generate(
        self,
        products: List[ProductDefinition],
        offer_stacks: List[OfferStack],
        pricing_models: List[PricingModel],
        mode: MELMode,
        context: Dict[str, Any],
    ) -> List[DeploymentAsset]:
        offer_by_product   = {o.product_id: o  for o in offer_stacks}
        pricing_by_product = {pm.product_id: pm for pm in pricing_models}
        assets: List[DeploymentAsset] = []

        for product in products:
            offer   = offer_by_product.get(product.product_id)
            pricing = pricing_by_product.get(product.product_id)

            assets.append(self._landing_page(product, offer, pricing))
            assets.append(self._product_description(product, offer))
            assets.append(self._ad_creative(product, offer))
            if mode in (MELMode.SCALABLE, MELMode.HYBRID):
                assets.append(self._sales_script(product, offer, pricing))

        return assets

    # ── private asset builders ─────────────────────────────────────────────────

    def _landing_page(
        self,
        product: ProductDefinition,
        offer: Optional[OfferStack],
        pricing: Optional[PricingModel],
    ) -> DeploymentAsset:
        headline = offer.headline if offer else f"Introducing {product.name}"
        sub      = offer.sub_headline if offer else product.description

        bonus_lines = ""
        if offer and offer.bonuses:
            bonus_lines = "\n".join(
                f"  ✓ {b.name}: {b.description}" for b in offer.bonuses
            )

        tiers_section = ""
        if pricing:
            tiers_section = "\n\nPRICING:\n" + "\n".join(
                f"  {t.name.upper()}: ${t.price:.0f}/{t.billing}"
                f"  —  {', '.join(t.features[:2])}"
                for t in pricing.tiers
            )

        guarantee_line = ""
        if offer and offer.guarantee:
            guarantee_line = f"\n\n✅ {offer.guarantee.name}: {offer.guarantee.description}"

        urgency_line = ""
        if offer and offer.urgency:
            urgency_line = f"\n\n⚡ {offer.urgency.name}: {offer.urgency.description}"

        content = (
            f"# {headline}\n\n"
            f"{sub}\n\n"
            f"## What You Get:\n"
            f"  • {product.name}: {product.use_case}\n"
            f"{bonus_lines}"
            f"{tiers_section}"
            f"{guarantee_line}"
            f"{urgency_line}\n\n"
            f"[CTA: Get {product.name} Now →]"
        )
        return DeploymentAsset(
            asset_id   = str(uuid.uuid4())[:8],
            asset_type = AssetType.LANDING_PAGE,
            product_id = product.product_id,
            content    = content,
            metadata   = {"word_count": len(content.split())},
        )

    def _product_description(
        self,
        product: ProductDefinition,
        offer: Optional[OfferStack],
    ) -> DeploymentAsset:
        content = (
            f"{product.name}\n"
            f"{'─' * min(len(product.name), 60)}\n"
            f"{product.description}\n\n"
            f"Perfect for: {product.target_user}\n"
            f"Use case: {product.use_case}\n"
        )
        return DeploymentAsset(
            asset_id   = str(uuid.uuid4())[:8],
            asset_type = AssetType.PRODUCT_DESCRIPTION,
            product_id = product.product_id,
            content    = content,
        )

    def _ad_creative(
        self,
        product: ProductDefinition,
        offer: Optional[OfferStack],
    ) -> DeploymentAsset:
        hook = f"Attention {product.target_user}:"
        body = offer.sub_headline if offer else product.use_case
        cta  = f"Try {product.name} free →"
        content = f"{hook}\n{body}\n\n{cta}"
        return DeploymentAsset(
            asset_id   = str(uuid.uuid4())[:8],
            asset_type = AssetType.AD_CREATIVE,
            product_id = product.product_id,
            content    = content,
        )

    def _sales_script(
        self,
        product: ProductDefinition,
        offer: Optional[OfferStack],
        pricing: Optional[PricingModel],
    ) -> DeploymentAsset:
        entry_price = "contact for pricing"
        if pricing:
            paid = [t for t in pricing.tiers if t.price > 0]
            if paid:
                entry_price = f"${paid[0].price:.0f}/{paid[0].billing}"

        bonus_names = ""
        if offer and offer.bonuses:
            bonus_names = ", ".join(b.name for b in offer.bonuses[:2])

        objection_urgency = (
            offer.urgency.description
            if offer and offer.urgency
            else "Take your time — we offer a full refund if it is not right for you."
        )

        content = (
            f"SALES SCRIPT — {product.name}\n\n"
            f"OPENER:\n"
            f"  \"Are you a {product.target_user} looking to {product.use_case.lower()}?\"\n\n"
            f"PROBLEM:\n"
            f"  \"Most {product.target_user} spend hours on manual work that "
            f"{product.name} handles automatically.\"\n\n"
            f"SOLUTION:\n"
            f"  {product.description}\n\n"
            f"OFFER:\n"
            f"  {offer.headline if offer else product.name} — {entry_price}\n\n"
            f"CLOSE:\n"
            f"  \"Ready to start? It takes 5 minutes to set up.\"\n\n"
            f"OBJECTION HANDLING:\n"
            f"  - \"Is it worth it?\" → "
            f"\"You get {bonus_names or 'full value'} — that alone covers the cost.\"\n"
            f"  - \"I need to think about it\" → \"{objection_urgency}\"\n"
        )
        return DeploymentAsset(
            asset_id   = str(uuid.uuid4())[:8],
            asset_type = AssetType.SALES_SCRIPT,
            product_id = product.product_id,
            content    = content,
        )
