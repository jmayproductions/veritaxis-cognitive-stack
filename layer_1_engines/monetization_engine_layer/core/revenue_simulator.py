"""
Revenue Simulator — Stage 7.

Estimates revenue across pessimistic / realistic / optimistic scenarios.
Break-even is computed against a build-cost proxy derived from complexity.
"""
from __future__ import annotations

import uuid
from typing import Any, Dict, List

from ..models import (
    MELMode, PricingModel, ProductDefinition, RevenueProjection, RevenueScenario,
)


_TRAFFIC: Dict[MELMode, Dict[str, int]] = {
    MELMode.FAST_CASH: {"pessimistic": 100,  "realistic": 500,  "optimistic": 2_000},
    MELMode.SCALABLE:  {"pessimistic": 200,  "realistic": 1_000, "optimistic": 5_000},
    MELMode.HYBRID:    {"pessimistic": 150,  "realistic": 750,  "optimistic": 3_000},
}

_CONVERSION: Dict[str, float] = {
    "pessimistic": 0.01,
    "realistic":   0.025,
    "optimistic":  0.05,
}

_BUILD_COST_BASE = 500.0   # baseline hours × notional rate


class RevenueSimulator:
    """Model revenue potential for each product."""

    def simulate(
        self,
        products: List[ProductDefinition],
        pricing_models: List[PricingModel],
        mode: MELMode,
        market_context: Dict[str, Any],
        context: Dict[str, Any],
    ) -> List[RevenueProjection]:
        pricing_by_product = {pm.product_id: pm for pm in pricing_models}
        traffic_base       = _TRAFFIC.get(mode, _TRAFFIC[MELMode.HYBRID])
        projections: List[RevenueProjection] = []

        for product in products:
            pricing = pricing_by_product.get(product.product_id)
            arpu    = pricing.estimated_arpu if pricing else 29.0

            scenarios: List[RevenueScenario] = []
            for label in ("pessimistic", "realistic", "optimistic"):
                visitors    = traffic_base[label]
                conv        = _CONVERSION[label]
                customers   = max(1, int(visitors * conv))
                monthly_rev = round(customers * arpu, 2)
                scenarios.append(RevenueScenario(
                    label            = label,
                    monthly_visitors = visitors,
                    conversion_rate  = conv,
                    arpu             = arpu,
                    monthly_revenue  = monthly_rev,
                    annual_revenue   = round(monthly_rev * 12, 2),
                ))

            build_cost      = _BUILD_COST_BASE * product.build_complexity
            realistic_month = scenarios[1].monthly_revenue
            break_even      = round(build_cost / max(realistic_month, 0.01), 2)

            projections.append(RevenueProjection(
                projection_id        = str(uuid.uuid4())[:8],
                product_id           = product.product_id,
                scenarios            = scenarios,
                break_even_months    = break_even,
                recommended_scenario = "realistic",
            ))

        return projections
