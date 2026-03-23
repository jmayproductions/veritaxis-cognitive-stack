"""
Funnel Builder — Stage 5.

Constructs attention-to-revenue funnel systems for each product.
Three funnel types:
  lead_magnet_email        — hook → lead magnet → email sequence → offer
  content_landing_checkout — content → landing page → checkout
  viral_product            — viral content → product → testimonials
"""
from __future__ import annotations

import uuid
from typing import Any, Dict, List

from ..models import FunnelStep, FunnelSystem, FunnelType, GrowthMode


def _get(obj: Any, key: str, default: Any = "") -> Any:
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


_FUNNEL_TEMPLATES: Dict[FunnelType, List[Dict[str, str]]] = {
    FunnelType.LEAD_MAGNET_EMAIL: [
        {"name": "Hook Content",    "platform": "tiktok/twitter",   "action": "capture",  "desc": "Viral hook drives awareness"},
        {"name": "Lead Magnet",     "platform": "landing_page",     "action": "capture",  "desc": "Free resource captures email"},
        {"name": "Email Nurture",   "platform": "email",            "action": "nurture",  "desc": "5-email welcome sequence"},
        {"name": "Offer Email",     "platform": "email",            "action": "convert",  "desc": "Primary offer with deadline"},
        {"name": "Upsell",          "platform": "post_purchase",    "action": "upsell",   "desc": "Higher-tier offer post-purchase"},
    ],
    FunnelType.CONTENT_LANDING_CHECKOUT: [
        {"name": "Content Piece",   "platform": "seo/social",       "action": "capture",  "desc": "Educational content drives intent"},
        {"name": "Landing Page",    "platform": "web",              "action": "nurture",  "desc": "Product pitch with social proof"},
        {"name": "Checkout",        "platform": "stripe/gumroad",   "action": "convert",  "desc": "Frictionless payment capture"},
        {"name": "Confirmation",    "platform": "email",            "action": "nurture",  "desc": "Welcome and onboarding sequence"},
    ],
    FunnelType.VIRAL_PRODUCT: [
        {"name": "Viral Hook",      "platform": "tiktok/instagram", "action": "capture",  "desc": "Controversial or shocking content"},
        {"name": "Product Reveal",  "platform": "social/bio_link",  "action": "nurture",  "desc": "Product showcased in-context"},
        {"name": "Testimonial Loop","platform": "social",           "action": "convert",  "desc": "User results fuel more sharing"},
    ],
}

_MODE_FUNNEL_PRIORITY: Dict[GrowthMode, List[FunnelType]] = {
    GrowthMode.AGGRESSIVE: [FunnelType.VIRAL_PRODUCT, FunnelType.LEAD_MAGNET_EMAIL, FunnelType.CONTENT_LANDING_CHECKOUT],
    GrowthMode.BALANCED:   [FunnelType.LEAD_MAGNET_EMAIL, FunnelType.CONTENT_LANDING_CHECKOUT],
    GrowthMode.PRECISION:  [FunnelType.CONTENT_LANDING_CHECKOUT],
}

_CVR_BY_FUNNEL: Dict[FunnelType, float] = {
    FunnelType.LEAD_MAGNET_EMAIL:        0.035,
    FunnelType.CONTENT_LANDING_CHECKOUT: 0.025,
    FunnelType.VIRAL_PRODUCT:            0.015,
}


class FunnelBuilder:
    """Build funnel systems for each product."""

    def build(
        self,
        products: List[Any],
        mode: GrowthMode,
        context: Dict[str, Any],
    ) -> List[FunnelSystem]:
        funnel_types = _MODE_FUNNEL_PRIORITY.get(mode, [FunnelType.CONTENT_LANDING_CHECKOUT])
        domain       = context.get("domain", "general")
        funnels: List[FunnelSystem] = []

        for product in products:
            prod_name   = _get(product, "name",        "Product")
            target_user = _get(product, "target_user", "professionals")
            prod_id     = _get(product, "product_id",  str(uuid.uuid4())[:8])

            for ftype in funnel_types:
                template = _FUNNEL_TEMPLATES[ftype]
                steps    = [
                    FunnelStep(
                        step_number = i + 1,
                        name        = s["name"],
                        description = s["desc"],
                        platform    = s["platform"],
                        action      = s["action"],
                    )
                    for i, s in enumerate(template)
                ]
                entry_hook = (
                    f"Stop losing revenue to manual {domain} work. "
                    f"{prod_name} fixes it automatically."
                )
                funnels.append(FunnelSystem(
                    funnel_id       = str(uuid.uuid4())[:8],
                    product_id      = prod_id,
                    funnel_type     = ftype,
                    steps           = steps,
                    headline        = f"The {prod_name} Funnel for {target_user}",
                    entry_hook      = entry_hook,
                    conversion_goal = f"Convert {target_user} → paying customers",
                    estimated_cvr   = _CVR_BY_FUNNEL[ftype],
                ))

        return funnels
