"""
Offer Builder — Stage 4.

Builds irresistible offer stacks: core + bonuses + guarantee + urgency.
"""
from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional, Tuple

from ..models import (
    MELMode, OfferComponent, OfferStack, PricingModel, ProductDefinition,
)


_BONUS_TEMPLATES: Dict[str, List[Tuple[str, str]]] = {
    "saas_feature": [
        ("Onboarding Call",      "60-minute live setup session with our team"),
        ("Quick-Start Templates","10 pre-built templates to launch in minutes"),
        ("Priority Queue",       "Your requests processed first — always"),
    ],
    "digital_download": [
        ("Bonus PDF Guide",      "Step-by-step implementation guide"),
        ("Template Library",     "50+ ready-to-use templates"),
        ("Video Walkthrough",    "15-minute setup and usage walkthrough"),
    ],
    "api_service": [
        ("API Sandbox",          "Full test environment with sample data"),
        ("SDK Starter Kit",      "Python + JS SDKs with working examples"),
        ("Integration Recipes",  "20 pre-built integration patterns"),
    ],
    "agent_pack": [
        ("Agent Configurator",   "Custom persona and tone settings panel"),
        ("Prompt Library",       "100+ battle-tested prompts included"),
        ("Update Subscription",  "Free updates for 12 months"),
    ],
    "consulting_offer": [
        ("Implementation Plan",  "Written 90-day roadmap delivered post-call"),
        ("Resource Toolkit",     "Frameworks, templates, and checklists"),
        ("Follow-up Session",    "30-min check-in at day 30"),
    ],
}

_GUARANTEES = [
    OfferComponent("guarantee", "7-Day Money-Back Guarantee",
                   "If you are not satisfied in 7 days, get a full refund — no questions asked.",
                   "Zero risk"),
    OfferComponent("guarantee", "30-Day Results Guarantee",
                   "See measurable results in 30 days or we work with you until you do.",
                   "Results-backed confidence"),
]

_URGENCY_TRIGGERS = [
    OfferComponent("urgency", "Founding Member Pricing",
                   "Lock in this rate forever — price rises when we hit 100 customers.",
                   "Permanent price certainty"),
    OfferComponent("urgency", "Limited Seats Available",
                   "Only 50 spots at this tier — secure yours now.",
                   "Scarcity-driven value"),
]


class OfferBuilder:
    """Compose offer stacks for each product."""

    def build(
        self,
        products: List[ProductDefinition],
        pricing_models: List[PricingModel],
        mode: MELMode,
        market_context: Dict[str, Any],
        context: Dict[str, Any],
    ) -> List[OfferStack]:
        pricing_by_product = {pm.product_id: pm for pm in pricing_models}
        return [
            self._build_stack(p, pricing_by_product.get(p.product_id), mode, market_context)
            for p in products
        ]

    # ── private helpers ────────────────────────────────────────────────────────

    def _build_stack(
        self,
        product: ProductDefinition,
        pricing: Optional[PricingModel],
        mode: MELMode,
        market_context: Dict[str, Any],
    ) -> OfferStack:
        core = OfferComponent(
            component_type = "core",
            name           = product.name,
            description    = product.description,
            value_add      = product.use_case,
        )

        type_key = product.product_type.value
        templates = _BONUS_TEMPLATES.get(type_key, _BONUS_TEMPLATES["digital_download"])
        n_bonuses = 3 if mode == MELMode.SCALABLE else 2
        bonuses = [
            OfferComponent("bonus", name, desc, "Adds value")
            for name, desc in templates[:n_bonuses]
        ]

        guarantee = _GUARANTEES[0]
        urgency   = _URGENCY_TRIGGERS[0] if mode in (MELMode.FAST_CASH, MELMode.HYBRID) else None

        headline, sub = self._copy(product, pricing, market_context)
        clarity       = self._clarity(product, bonuses, guarantee)

        return OfferStack(
            offer_id      = str(uuid.uuid4())[:8],
            product_id    = product.product_id,
            core          = core,
            bonuses       = bonuses,
            guarantee     = guarantee,
            urgency       = urgency,
            headline      = headline,
            sub_headline  = sub,
            clarity_score = clarity,
        )

    def _copy(
        self,
        product: ProductDefinition,
        pricing: Optional[PricingModel],
        market_context: Dict[str, Any],
    ) -> Tuple[str, str]:
        price_hint = ""
        if pricing:
            paid = [t for t in pricing.tiers if t.price > 0]
            if paid:
                t = paid[0]
                price_hint = f" — from ${t.price:.0f}/{t.billing}"

        headline = f"The {product.name}: Built for {product.target_user}{price_hint}"
        sub      = f"{product.use_case}. No setup headache. Results from day one."
        return headline, sub

    def _clarity(
        self,
        product: ProductDefinition,
        bonuses: List[OfferComponent],
        guarantee: Optional[OfferComponent],
    ) -> float:
        score = 0.5
        if len(product.description) > 20:
            score += 0.1
        score += 0.1 * min(len(bonuses), 3)
        if guarantee:
            score += 0.1
        return round(min(score, 1.0), 4)
