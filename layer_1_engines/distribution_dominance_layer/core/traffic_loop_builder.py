"""
Traffic Loop Builder — Stage 7.

Builds the three compounding growth loops:
  content_loop — content → audience → engagement → more content
  seo_loop     — blog → ranking → traffic → authority → more ranking
  product_loop — product → users → testimonials → more sales
"""
from __future__ import annotations

import uuid
from typing import Any, Dict, List

from ..models import GrowthMode, LoopType, Platform, TrafficLoop


_LOOP_DEFINITIONS: Dict[LoopType, Dict[str, Any]] = {
    LoopType.CONTENT_LOOP: {
        "description": (
            "Publish content → build audience → audience engages → "
            "algorithm boosts reach → larger audience → more content ideas"
        ),
        "steps": [
            "Publish hook content on primary platforms",
            "Audience engagement triggers algorithm distribution",
            "Reach compounds — new followers fuel next post",
            "Repurpose top content across secondary platforms",
            "Engagement data informs next content batch",
        ],
        "compounding_factor_by_mode": {
            GrowthMode.AGGRESSIVE: 1.8,
            GrowthMode.BALANCED:   1.4,
            GrowthMode.PRECISION:  1.2,
        },
        "time_to_results_days_by_mode": {
            GrowthMode.AGGRESSIVE: 14,
            GrowthMode.BALANCED:   30,
            GrowthMode.PRECISION:  60,
        },
    },
    LoopType.SEO_LOOP: {
        "description": (
            "Publish keyword-targeted blog posts → rank in search → "
            "organic traffic → domain authority rises → rank more keywords"
        ),
        "steps": [
            "Identify high-intent low-competition keywords for the domain",
            "Publish 1,500+ word authoritative posts targeting those keywords",
            "Internal links between posts build topical authority",
            "Rankings drive traffic → traffic signals boost rankings further",
            "Domain authority enables ranking for harder keywords over time",
        ],
        "compounding_factor_by_mode": {
            GrowthMode.AGGRESSIVE: 1.5,
            GrowthMode.BALANCED:   1.6,
            GrowthMode.PRECISION:  1.7,    # precision = higher quality = better SEO
        },
        "time_to_results_days_by_mode": {
            GrowthMode.AGGRESSIVE: 60,
            GrowthMode.BALANCED:   90,
            GrowthMode.PRECISION:  120,
        },
    },
    LoopType.PRODUCT_LOOP: {
        "description": (
            "Sell product → users get results → collect testimonials → "
            "testimonials drive more sales → larger user base → stronger proof"
        ),
        "steps": [
            "First users onboard and get measurable results",
            "Capture results as testimonials and case studies",
            "Testimonials featured prominently in all content and ads",
            "Social proof reduces friction → conversion rate rises",
            "Larger user base generates more testimonials → loop accelerates",
        ],
        "compounding_factor_by_mode": {
            GrowthMode.AGGRESSIVE: 1.6,
            GrowthMode.BALANCED:   1.5,
            GrowthMode.PRECISION:  1.4,
        },
        "time_to_results_days_by_mode": {
            GrowthMode.AGGRESSIVE: 30,
            GrowthMode.BALANCED:   45,
            GrowthMode.PRECISION:  60,
        },
    },
}

_MODE_LOOPS: Dict[GrowthMode, List[LoopType]] = {
    GrowthMode.AGGRESSIVE: [LoopType.CONTENT_LOOP, LoopType.PRODUCT_LOOP, LoopType.SEO_LOOP],
    GrowthMode.BALANCED:   [LoopType.CONTENT_LOOP, LoopType.SEO_LOOP,     LoopType.PRODUCT_LOOP],
    GrowthMode.PRECISION:  [LoopType.SEO_LOOP,     LoopType.PRODUCT_LOOP],
}


class TrafficLoopBuilder:
    """Instantiate compounding traffic loops for the current growth mode."""

    def build(
        self,
        mode: GrowthMode,
        platforms: List[Platform],
        context: Dict[str, Any],
    ) -> List[TrafficLoop]:
        loop_types = _MODE_LOOPS.get(mode, list(LoopType))
        loops: List[TrafficLoop] = []

        for ltype in loop_types:
            defn = _LOOP_DEFINITIONS[ltype]
            compound = defn["compounding_factor_by_mode"].get(mode, 1.4)
            days     = defn["time_to_results_days_by_mode"].get(mode, 45)

            loops.append(TrafficLoop(
                loop_id                = str(uuid.uuid4())[:8],
                loop_type              = ltype,
                description            = defn["description"],
                steps                  = list(defn["steps"]),
                compounding_factor     = compound,
                time_to_results_days   = days,
            ))

        return loops
