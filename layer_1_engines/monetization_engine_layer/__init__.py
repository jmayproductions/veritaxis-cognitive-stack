"""
Monetization Engine Layer (MEL v1.0)

Domain: Automated Productization & Revenue Systems

Converts outputs from AME / ASC / AEE / CLM into monetizable products,
pricing models, deployment offers, and revenue projections.

Usage:
    from layer_1_engines.monetization_engine_layer import MonetizationEngineLayer

    mel = MonetizationEngineLayer(mode="fast_cash", monetization_mode="one_time")
    result = mel.monetize(
        outputs=clm_result.stats,
        market_context={"niche": "culinary", "price_sensitivity": 0.6},
        distribution_channels=["gumroad", "stripe"],
    )
    print(mel.report(result))
"""
from __future__ import annotations

import logging
import time
import uuid
from typing import Any, Dict, List, Optional

from .models import (
    DistributionChannel, FailSafeEvent, MELMode, MELResult,
    MonetizationMode, ProductType,
)
from .core import (
    AssetGenerator, DistributionRouter, MELMemory, OfferBuilder,
    PricingEngine, Productizer, RevenueSimulator, ValueExtractor,
)

__version__ = "1.0.0"
logger = logging.getLogger(__name__)


class MonetizationEngineLayer:
    """
    7-stage Automated Monetization Pipeline.

    Stages:
        1. Value Extractor       — identify monetizable value units
        2. Productizer           — group units into product definitions
        3. Pricing Engine        — generate tiered / value-based pricing
        4. Offer Builder         — compose core + bonuses + guarantee + urgency
        5. Asset Generator       — produce landing page, ad copy, sales script
        6. Distribution Router   — assign channels (Gumroad / Stripe / Web / Social)
        7. Revenue Simulator     — pessimistic / realistic / optimistic projections

    Modes:
        fast_cash  — prioritise quick digital downloads, low build time
        scalable   — SaaS + subscriptions, long-term recurring revenue
        hybrid     — blend of both
    """

    def __init__(
        self,
        mode:               str = "fast_cash",
        monetization_mode:  str = "one_time",
        memory_path:        Optional[str] = None,
    ) -> None:
        self._mode               = MELMode(mode)
        self._monetization_mode  = MonetizationMode(monetization_mode)

        self.extractor    = ValueExtractor()
        self.productizer  = Productizer()
        self.pricing      = PricingEngine()
        self.offers       = OfferBuilder()
        self.assets       = AssetGenerator()
        self.router       = DistributionRouter()
        self.simulator    = RevenueSimulator()
        self.memory       = MELMemory(persist_path=memory_path)

    # ── Main entry point ───────────────────────────────────────────────────────

    def monetize(
        self,
        outputs:               Any,
        market_context:        Optional[Dict[str, Any]] = None,
        user_profile:          Optional[Dict[str, Any]] = None,
        distribution_channels: Optional[List[str]]      = None,
        context:               Optional[Dict[str, Any]] = None,
    ) -> MELResult:
        """
        Run the full 7-stage MEL pipeline.

        Args:
            outputs:               engine output (dict/list/str) from AME/ASC/AEE/CLM
            market_context:        audience, niche, competitors, price_sensitivity
            user_profile:          skills, brand, positioning
            distribution_channels: list of channel strings (stripe/gumroad/web_app/social_funnel)
            context:               extra metadata (domain, source_engine, etc.)

        Returns:
            MELResult containing products, pricing, offers, assets, routes, projections
        """
        t0     = time.perf_counter()
        run_id = str(uuid.uuid4())[:8]

        mktx   = market_context        or {}
        _user  = user_profile          or {}
        chans  = distribution_channels or [ch.value for ch in DistributionChannel]
        ctx    = {
            **(context or {}),
            "source_engine": "MEL",
            "domain":        mktx.get("niche", "general"),
        }

        logger.info(
            "MEL [%s]: mode=%s mon=%s niche=%s",
            run_id, self._mode.value, self._monetization_mode.value,
            ctx["domain"],
        )

        failsafe_events: List[FailSafeEvent] = []

        # ── Stage 1: Value Extraction ──────────────────────────────────────────
        value_units = self.extractor.extract(outputs, ctx)

        # Fail-safe: low_value_guard
        avg_value = sum(u.estimated_value for u in value_units) / max(len(value_units), 1)
        if avg_value < 0.3:
            failsafe_events.append(FailSafeEvent(
                trigger     = "low_value_guard",
                action      = "enhance_productization",
                description = f"Low avg value ({avg_value:.2f}) — boosting units by +0.20",
            ))
            for u in value_units:
                u.estimated_value = round(min(u.estimated_value + 0.20, 1.0), 4)

        # ── Stage 2: Productization ────────────────────────────────────────────
        products = self.productizer.productize(
            value_units, self._mode, self._monetization_mode, mktx, ctx
        )

        # ── Stage 3: Pricing Engine ────────────────────────────────────────────
        pricing_models = self.pricing.price(
            products, self._mode, self._monetization_mode, mktx, ctx
        )

        # Fail-safe: pricing_mismatch
        for pm in pricing_models:
            paid = [t for t in pm.tiers if t.price > 0]
            if paid:
                entry = paid[0].price
                if entry < 1.0 or (entry > 10_000 and pm.product_id not in {
                    p.product_id for p in products
                    if p.product_type == ProductType.CONSULTING_OFFER
                }):
                    failsafe_events.append(FailSafeEvent(
                        trigger     = "pricing_mismatch",
                        action      = "rebalance_tiers",
                        description = f"Entry price ${entry:.2f} outside normal range",
                        product_id  = pm.product_id,
                    ))

        # ── Stage 4: Offer Builder ─────────────────────────────────────────────
        offer_stacks = self.offers.build(
            products, pricing_models, self._mode, mktx, ctx
        )

        # Fail-safe: offer_clarity_check
        for offer in offer_stacks:
            if offer.clarity_score < 0.5:
                failsafe_events.append(FailSafeEvent(
                    trigger     = "offer_clarity_check",
                    action      = "simplify_messaging",
                    description = f"Clarity score {offer.clarity_score:.2f} below threshold",
                    product_id  = offer.product_id,
                ))

        # ── Stage 5: Asset Generator ───────────────────────────────────────────
        deployment_assets = self.assets.generate(
            products, offer_stacks, pricing_models, self._mode, ctx
        )

        # ── Stage 6: Distribution Router ───────────────────────────────────────
        routes = self.router.route(
            products, self._mode, self._monetization_mode, chans, ctx
        )

        # ── Stage 7: Revenue Simulator ─────────────────────────────────────────
        projections = self.simulator.simulate(
            products, pricing_models, self._mode, mktx, ctx
        )

        # Update memory
        for p in products:
            self.memory.record_product(p.product_id, p.name, p.product_type.value, p.market_fit_score)
        for pm in pricing_models:
            self.memory.record_pricing_test(pm.product_id, pm.strategy.value, pm.estimated_arpu)
        for proj in projections:
            for s in proj.scenarios:
                self.memory.record_revenue(proj.product_id, s.label, s.monthly_revenue, s.annual_revenue)
        self.memory.save()

        duration_ms = int((time.perf_counter() - t0) * 1_000)
        stats = {
            "run_id":           run_id,
            "mode":             self._mode.value,
            "monetization_mode": self._monetization_mode.value,
            "duration_ms":      duration_ms,
            "value_units":      len(value_units),
            "products":         len(products),
            "pricing_models":   len(pricing_models),
            "offer_stacks":     len(offer_stacks),
            "assets":           len(deployment_assets),
            "routes":           len(routes),
            "projections":      len(projections),
            "failsafe_events":  len(failsafe_events),
        }

        logger.info(
            "MEL [%s]: done in %dms — products=%d failsafes=%d",
            run_id, duration_ms, len(products), len(failsafe_events),
        )

        return MELResult(
            run_id              = run_id,
            mode                = self._mode,
            monetization_mode   = self._monetization_mode,
            value_units         = value_units,
            product_definitions = products,
            pricing_models      = pricing_models,
            offer_stacks        = offer_stacks,
            deployment_assets   = deployment_assets,
            distribution_routes = routes,
            revenue_projections = projections,
            failsafe_events     = failsafe_events,
            stats               = stats,
        )

    # ── Reporting ──────────────────────────────────────────────────────────────

    def report(self, result: MELResult) -> str:
        """Render a human-readable monetization report."""
        lines = [
            f"MEL MONETIZATION REPORT — run_id={result.run_id}",
            f"Mode:       {result.mode.value}  |  Billing: {result.monetization_mode.value}",
            f"Products:   {len(result.product_definitions)}",
            "",
            "PRODUCTS:",
        ]
        for p in result.product_definitions:
            fit = f"{p.market_fit_score * 100:.0f}%"
            lines.append(
                f"  ► [{p.product_type.value:16s}] fit={fit}  {p.name[:45]}"
            )
            lines.append(f"       {p.description[:70]}")

        lines += ["", "PRICING:"]
        for pm in result.pricing_models:
            tier_str = "  |  ".join(
                f"{t.name} ${t.price:.0f}/{t.billing}" for t in pm.tiers
            )
            lines.append(
                f"  {pm.strategy.value:12s} ARPU=${pm.estimated_arpu:.0f}  "
                f"{tier_str[:70]}"
            )

        lines += ["", "REVENUE PROJECTIONS:"]
        for proj in result.revenue_projections:
            for s in proj.scenarios:
                label = f"{s.label:12s}"
                lines.append(
                    f"  {label} ${s.monthly_revenue:>8,.0f}/mo  "
                    f"${s.annual_revenue:>10,.0f}/yr  "
                    f"(conv={s.conversion_rate:.1%})"
                )
            lines.append(
                f"  Break-even: {proj.break_even_months:.1f} months"
            )

        lines += ["", "DISTRIBUTION:"]
        for r in result.distribution_routes:
            rec = "★" if r.recommended else " "
            lines.append(
                f"  {rec} [{r.channel.value:14s}] reach={r.expected_reach:6s} "
                f"complexity={r.setup_complexity:.1f}  {r.rationale[:55]}"
            )

        if result.failsafe_events:
            lines += ["", f"FAIL-SAFE EVENTS ({len(result.failsafe_events)}):"]
            for e in result.failsafe_events:
                lines.append(f"  [{e.trigger}] {e.action}: {e.description[:70]}")

        lines += [
            "",
            f"Assets generated: {len(result.deployment_assets)}  |  "
            f"Duration: {result.stats['duration_ms']}ms",
        ]
        return "\n".join(lines)


__all__ = [
    "MonetizationEngineLayer",
    "MELMode",
    "MonetizationMode",
    "MELResult",
]


def get_mel_agent() -> Dict[str, Any]:
    return {
        "id":      "monetization_engine_layer",
        "name":    "Monetization Engine Layer",
        "version": __version__,
        "capabilities": [
            "value_extraction", "productization", "tiered_pricing",
            "offer_building", "asset_generation", "distribution_routing",
            "revenue_simulation", "fail_safe_guards",
        ],
        "engine": MonetizationEngineLayer,
    }
