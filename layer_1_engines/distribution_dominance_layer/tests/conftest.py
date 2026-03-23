"""Shared fixtures for DDL tests."""
import pytest
from typing import Any, Dict, List


@pytest.fixture
def ddl_balanced():
    from layer_1_engines.distribution_dominance_layer import DistributionDominanceLayer
    return DistributionDominanceLayer(mode="balanced")


@pytest.fixture
def ddl_aggressive():
    from layer_1_engines.distribution_dominance_layer import DistributionDominanceLayer
    return DistributionDominanceLayer(mode="aggressive")


@pytest.fixture
def ddl_precision():
    from layer_1_engines.distribution_dominance_layer import DistributionDominanceLayer
    return DistributionDominanceLayer(mode="precision")


@pytest.fixture
def culinary_products() -> List[Dict[str, Any]]:
    return [
        {
            "product_id":       "prod_001",
            "name":             "AI Recipe Optimiser Pro",
            "product_type":     "saas_feature",
            "description":      "AI-powered recipe generation and cost optimisation for restaurants.",
            "target_user":      "chefs and restaurant owners",
            "use_case":         "Automate recipe costing and menu planning",
            "market_fit_score": 0.82,
            "build_complexity": 0.45,
        },
    ]


@pytest.fixture
def culinary_audience() -> Dict[str, Any]:
    return {
        "niche":   "culinary",
        "pain_points": ["food waste", "inconsistent recipes"],
        "desires":     ["consistent results", "scale without hiring"],
    }
