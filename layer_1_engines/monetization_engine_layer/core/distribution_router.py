"""
Distribution Router — Stage 6.

Routes each product to the optimal distribution channels.
"""
from __future__ import annotations

import uuid
from typing import Any, Dict, List

from ..models import (
    DistributionChannel, DistributionRoute, MELMode, MonetizationMode,
    ProductDefinition, ProductType,
)


_PRODUCT_CHANNEL_MAP: Dict[ProductType, List[DistributionChannel]] = {
    ProductType.SAAS_FEATURE:     [DistributionChannel.WEB_APP,      DistributionChannel.STRIPE],
    ProductType.DIGITAL_DOWNLOAD: [DistributionChannel.GUMROAD,      DistributionChannel.SOCIAL_FUNNEL],
    ProductType.API_SERVICE:      [DistributionChannel.WEB_APP,       DistributionChannel.STRIPE],
    ProductType.AGENT_PACK:       [DistributionChannel.GUMROAD,       DistributionChannel.WEB_APP],
    ProductType.CONSULTING_OFFER: [DistributionChannel.SOCIAL_FUNNEL, DistributionChannel.STRIPE],
}

_MONETIZATION_BOOST: Dict[MonetizationMode, DistributionChannel] = {
    MonetizationMode.SUBSCRIPTION: DistributionChannel.STRIPE,
    MonetizationMode.ONE_TIME:     DistributionChannel.GUMROAD,
    MonetizationMode.LICENSING:    DistributionChannel.STRIPE,
    MonetizationMode.HYBRID:       DistributionChannel.WEB_APP,
}

_COMPLEXITY: Dict[DistributionChannel, float] = {
    DistributionChannel.GUMROAD:       0.1,
    DistributionChannel.SOCIAL_FUNNEL: 0.2,
    DistributionChannel.STRIPE:        0.4,
    DistributionChannel.WEB_APP:       0.8,
}

_REACH: Dict[DistributionChannel, str] = {
    DistributionChannel.GUMROAD:       "medium",
    DistributionChannel.SOCIAL_FUNNEL: "high",
    DistributionChannel.STRIPE:        "medium",
    DistributionChannel.WEB_APP:       "low",
}

_RATIONALE: Dict[DistributionChannel, str] = {
    DistributionChannel.GUMROAD:       "Fastest path to sales. Minimal setup, immediate payouts.",
    DistributionChannel.STRIPE:        "Recurring revenue infrastructure with full payment control.",
    DistributionChannel.WEB_APP:       "Full-control SaaS delivery — own the customer relationship.",
    DistributionChannel.SOCIAL_FUNNEL: "Audience-first distribution. Best for organic and viral reach.",
}


class DistributionRouter:
    """Assign distribution routes to products."""

    def route(
        self,
        products: List[ProductDefinition],
        mode: MELMode,
        monetization_mode: MonetizationMode,
        distribution_channels: List[str],
        context: Dict[str, Any],
    ) -> List[DistributionRoute]:
        allowed = self._parse_channels(distribution_channels)
        boost   = _MONETIZATION_BOOST.get(monetization_mode)
        routes: List[DistributionRoute] = []

        for product in products:
            preferred  = _PRODUCT_CHANNEL_MAP.get(product.product_type, list(DistributionChannel))
            candidates = [ch for ch in preferred if ch in allowed] or list(allowed)

            # Move the monetization-preferred channel to the front
            if boost and boost in candidates:
                candidates = [boost] + [c for c in candidates if c != boost]

            for idx, channel in enumerate(candidates[:3]):  # max 3 routes per product
                routes.append(DistributionRoute(
                    route_id         = str(uuid.uuid4())[:8],
                    product_id       = product.product_id,
                    channel          = channel,
                    rationale        = _RATIONALE.get(channel, "Standard distribution channel."),
                    setup_complexity = _COMPLEXITY.get(channel, 0.5),
                    expected_reach   = _REACH.get(channel, "medium"),
                    recommended      = (idx == 0),
                ))

        return routes

    # ── private ────────────────────────────────────────────────────────────────

    def _parse_channels(self, raw: List[str]) -> set:
        channels = set()
        for ch in raw:
            try:
                channels.add(DistributionChannel(ch))
            except ValueError:
                pass
        return channels or set(DistributionChannel)
