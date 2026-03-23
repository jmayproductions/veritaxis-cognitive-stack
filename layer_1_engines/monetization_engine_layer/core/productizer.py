"""
Productizer — Stage 2.

Converts value units into typed, named product definitions.
"""
from __future__ import annotations

import uuid
from typing import Any, Dict, List

from ..models import (
    MELMode, MonetizationMode, ProductDefinition, ProductType, ValueUnit,
)


_CATEGORY_PRODUCT_MAP: Dict[str, ProductType] = {
    "tool":             ProductType.SAAS_FEATURE,
    "knowledge_system": ProductType.DIGITAL_DOWNLOAD,
    "workflow":         ProductType.API_SERVICE,
    "asset":            ProductType.DIGITAL_DOWNLOAD,
}

_MODE_PREFERRED: Dict[MELMode, List[ProductType]] = {
    MELMode.FAST_CASH: [ProductType.DIGITAL_DOWNLOAD, ProductType.AGENT_PACK],
    MELMode.SCALABLE:  [ProductType.SAAS_FEATURE, ProductType.API_SERVICE],
    MELMode.HYBRID:    [ProductType.SAAS_FEATURE, ProductType.DIGITAL_DOWNLOAD, ProductType.AGENT_PACK],
}

_TARGET_USER_HINTS: Dict[str, str] = {
    "chef":      "chefs and restaurants",
    "culinary":  "culinary professionals",
    "recipe":    "food businesses",
    "legal":     "legal professionals",
    "finance":   "finance teams",
    "marketing": "marketing teams",
    "saas":      "SaaS founders",
    "agent":     "AI developers",
    "research":  "researchers and analysts",
    "real estate": "real estate professionals",
}

_TYPE_SUFFIX: Dict[ProductType, str] = {
    ProductType.SAAS_FEATURE:     "Pro",
    ProductType.DIGITAL_DOWNLOAD: "Pack",
    ProductType.API_SERVICE:      "API",
    ProductType.AGENT_PACK:       "Agent Bundle",
    ProductType.CONSULTING_OFFER: "Consulting",
}

_TYPE_DESCRIPTION: Dict[ProductType, str] = {
    ProductType.SAAS_FEATURE:     "cloud-based SaaS tool",
    ProductType.DIGITAL_DOWNLOAD: "downloadable digital product",
    ProductType.API_SERVICE:      "API service",
    ProductType.AGENT_PACK:       "AI agent bundle",
    ProductType.CONSULTING_OFFER: "consulting offer",
}

_TYPE_COMPLEXITY: Dict[ProductType, float] = {
    ProductType.DIGITAL_DOWNLOAD:  0.2,
    ProductType.AGENT_PACK:        0.3,
    ProductType.CONSULTING_OFFER:  0.15,
    ProductType.API_SERVICE:       0.5,
    ProductType.SAAS_FEATURE:      0.6,
}


class Productizer:
    """Group value units into product definitions."""

    def productize(
        self,
        value_units: List[ValueUnit],
        mode: MELMode,
        monetization_mode: MonetizationMode,
        market_context: Dict[str, Any],
        context: Dict[str, Any],
    ) -> List[ProductDefinition]:
        preferred = _MODE_PREFERRED.get(mode, list(ProductType))
        domain    = context.get("domain", market_context.get("niche", "general"))

        # Group units by category
        by_category: Dict[str, List[ValueUnit]] = {}
        for u in value_units:
            by_category.setdefault(u.category, []).append(u)

        products: List[ProductDefinition] = []
        seen: set = set()

        for category, units in by_category.items():
            ptype = self._pick_type(category, preferred, monetization_mode)
            target = self._detect_target(domain, units)
            key = (ptype, target)

            if key in seen:
                # Merge units into existing product
                if products:
                    products[-1].value_units.extend(u.unit_id for u in units)
                continue
            seen.add(key)

            top_unit = max(units, key=lambda u: u.estimated_value)
            avg_val  = sum(u.estimated_value for u in units) / len(units)

            products.append(ProductDefinition(
                product_id       = str(uuid.uuid4())[:8],
                name             = self._name(top_unit, ptype, domain),
                product_type     = ptype,
                description      = self._description(units, ptype, domain),
                target_user      = target,
                use_case         = self._use_case(units, domain),
                value_units      = [u.unit_id for u in units],
                scope            = "broad" if len(units) > 3 else "narrow",
                build_complexity = round(min(_TYPE_COMPLEXITY.get(ptype, 0.4) + len(units) * 0.04, 1.0), 4),
                market_fit_score = round(min(avg_val + 0.1, 1.0), 4),
                metadata         = {"category": category, "unit_count": len(units)},
            ))

        if not products:
            products.append(self._fallback(value_units, mode, domain))

        return products

    # ── private helpers ────────────────────────────────────────────────────────

    def _pick_type(
        self,
        category: str,
        preferred: List[ProductType],
        monetization_mode: MonetizationMode,
    ) -> ProductType:
        natural = _CATEGORY_PRODUCT_MAP.get(category, ProductType.DIGITAL_DOWNLOAD)

        # Hard overrides from monetization mode
        if monetization_mode == MonetizationMode.SUBSCRIPTION:
            return ProductType.SAAS_FEATURE
        if monetization_mode == MonetizationMode.ONE_TIME and natural == ProductType.SAAS_FEATURE:
            return ProductType.DIGITAL_DOWNLOAD

        return natural if natural in preferred else preferred[0]

    def _detect_target(self, domain: str, units: List[ValueUnit]) -> str:
        text = domain.lower() + " " + " ".join(u.name.lower() for u in units)
        for kw, user in _TARGET_USER_HINTS.items():
            if kw in text:
                return user
        return "businesses and professionals"

    def _name(self, unit: ValueUnit, ptype: ProductType, domain: str) -> str:
        base   = unit.name.replace("Intelligence System", "").replace("System", "").strip()
        suffix = _TYPE_SUFFIX.get(ptype, "")
        return f"{base} {suffix}".strip()

    def _description(self, units: List[ValueUnit], ptype: ProductType, domain: str) -> str:
        type_desc = _TYPE_DESCRIPTION.get(ptype, "product")
        names = ", ".join(u.name for u in units[:3])
        ellipsis = "..." if len(units) > 3 else "."
        return (
            f"A {type_desc} for the {domain} domain, "
            f"combining {len(units)} value unit(s): {names}{ellipsis}"
        )

    def _use_case(self, units: List[ValueUnit], domain: str) -> str:
        top = units[0] if units else None
        if not top:
            return f"Automate {domain} workflows"
        return f"Use {top.name} to automate and optimise {domain} operations"

    def _fallback(
        self,
        value_units: List[ValueUnit],
        mode: MELMode,
        domain: str,
    ) -> ProductDefinition:
        ptype = ProductType.DIGITAL_DOWNLOAD if mode == MELMode.FAST_CASH else ProductType.SAAS_FEATURE
        return ProductDefinition(
            product_id       = str(uuid.uuid4())[:8],
            name             = f"{domain.title()} Intelligence Pack",
            product_type     = ptype,
            description      = f"A comprehensive {domain} intelligence product.",
            target_user      = "businesses and professionals",
            use_case         = f"Leverage AI intelligence for {domain} optimisation",
            value_units      = [u.unit_id for u in value_units],
            scope            = "broad",
            build_complexity = 0.4,
            market_fit_score = 0.6,
        )
