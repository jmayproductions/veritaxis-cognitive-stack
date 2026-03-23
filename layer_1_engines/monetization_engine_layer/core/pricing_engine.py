"""
Pricing Engine — Stage 3.

Generates optimal pricing models: tiered, usage-based, or value-based.
"""
from __future__ import annotations

import uuid
from typing import Any, Dict, List

from ..models import (
    MELMode, MonetizationMode, PricingModel, PricingStrategy,
    PricingTier, ProductDefinition, ProductType,
)


_MARKET_BASELINES: Dict[ProductType, Dict[str, float]] = {
    ProductType.SAAS_FEATURE:     {"free": 0,   "pro": 29,   "enterprise": 199},
    ProductType.DIGITAL_DOWNLOAD: {"starter": 9, "standard": 29, "premium": 79},
    ProductType.API_SERVICE:      {"free": 0,   "growth": 49, "enterprise": 299},
    ProductType.AGENT_PACK:       {"basic": 19, "full": 49,  "unlimited": 99},
    ProductType.CONSULTING_OFFER: {"session": 150, "retainer": 1500, "project": 5000},
}

_MODE_STRATEGY: Dict[MELMode, PricingStrategy] = {
    MELMode.FAST_CASH: PricingStrategy.VALUE_BASED,
    MELMode.SCALABLE:  PricingStrategy.TIERED,
    MELMode.HYBRID:    PricingStrategy.TIERED,
}

_MONETIZATION_BILLING: Dict[MonetizationMode, str] = {
    MonetizationMode.SUBSCRIPTION: "monthly",
    MonetizationMode.ONE_TIME:     "one_time",
    MonetizationMode.LICENSING:    "annual",
    MonetizationMode.HYBRID:       "monthly",
}

_PRICE_FLOOR   = 1.0
_PRICE_CEILING = 10_000.0


class PricingEngine:
    """Generate pricing models for a list of products."""

    def price(
        self,
        products: List[ProductDefinition],
        mode: MELMode,
        monetization_mode: MonetizationMode,
        market_context: Dict[str, Any],
        context: Dict[str, Any],
    ) -> List[PricingModel]:
        strategy = _MODE_STRATEGY.get(mode, PricingStrategy.TIERED)
        billing  = _MONETIZATION_BILLING.get(monetization_mode, "monthly")

        # price_sensitivity: 0 = budget, 1 = premium; default mid-market
        sensitivity = float(market_context.get("price_sensitivity", 0.5))
        multiplier  = 0.7 + sensitivity * 0.6   # 0.70 – 1.30×

        models: List[PricingModel] = []
        for product in products:
            baselines = _MARKET_BASELINES.get(
                product.product_type,
                {"starter": 9, "pro": 29, "enterprise": 99},
            )
            tiers = self._build_tiers(product, baselines, billing, multiplier)
            arpu  = self._compute_arpu(tiers)

            models.append(PricingModel(
                model_id          = str(uuid.uuid4())[:8],
                product_id        = product.product_id,
                strategy          = strategy,
                tiers             = tiers,
                recommended_entry = tiers[1].name if len(tiers) > 1 else tiers[0].name,
                rationale         = self._rationale(product, strategy, mode, market_context),
                estimated_arpu    = arpu,
            ))

        return models

    # ── private helpers ────────────────────────────────────────────────────────

    def _build_tiers(
        self,
        product: ProductDefinition,
        baselines: Dict[str, float],
        billing: str,
        multiplier: float,
    ) -> List[PricingTier]:
        tiers: List[PricingTier] = []
        items = list(baselines.items())
        for idx, (tier_name, base_price) in enumerate(items):
            price = round(base_price * multiplier, 2) if base_price > 0 else 0.0
            tiers.append(PricingTier(
                name     = tier_name,
                price    = price,
                billing  = billing,
                features = self._features(tier_name, product, idx, len(items)),
                limits   = self._limits(idx, len(items)),
            ))
        return tiers

    def _features(
        self,
        tier_name: str,
        product: ProductDefinition,
        idx: int,
        total: int,
    ) -> List[str]:
        base = [f"Access to {product.name}"]
        if idx >= 1:
            base += ["Priority support", "Advanced features"]
        if idx >= 2:
            base += ["Custom integrations", "Dedicated account manager", "SLA guarantee"]
        return base

    def _limits(self, idx: int, total: int) -> Dict[str, Any]:
        if idx == 0:
            return {"requests_per_month": 100,  "seats": 1,  "storage_gb": 1}
        if idx == 1:
            return {"requests_per_month": 5000, "seats": 5,  "storage_gb": 20}
        return  {"requests_per_month": -1,   "seats": -1, "storage_gb": -1}   # unlimited

    def _compute_arpu(self, tiers: List[PricingTier]) -> float:
        paid = sorted([t.price for t in tiers if t.price > 0])
        if not paid:
            return 9.0
        arpu = paid[0]
        arpu = max(arpu, _PRICE_FLOOR)
        if arpu > _PRICE_CEILING:
            arpu = _PRICE_CEILING
        return round(arpu, 2)

    def _rationale(
        self,
        product: ProductDefinition,
        strategy: PricingStrategy,
        mode: MELMode,
        market_context: Dict[str, Any],
    ) -> str:
        niche = market_context.get("niche", "target market")
        return (
            f"{strategy.value} pricing for {product.product_type.value} "
            f"targeting {niche}. "
            f"Optimised for {mode.value} mode with "
            f"{product.market_fit_score:.0%} market fit."
        )
