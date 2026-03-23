"""Shared fixtures for MEL tests."""
import pytest
from typing import Any, Dict


@pytest.fixture
def mel_fast():
    from layer_1_engines.monetization_engine_layer import MonetizationEngineLayer
    return MonetizationEngineLayer(mode="fast_cash", monetization_mode="one_time")


@pytest.fixture
def mel_scalable():
    from layer_1_engines.monetization_engine_layer import MonetizationEngineLayer
    return MonetizationEngineLayer(mode="scalable", monetization_mode="subscription")


@pytest.fixture
def mel_hybrid():
    from layer_1_engines.monetization_engine_layer import MonetizationEngineLayer
    return MonetizationEngineLayer(mode="hybrid", monetization_mode="hybrid")


@pytest.fixture
def culinary_context() -> Dict[str, Any]:
    return {
        "niche":             "culinary",
        "price_sensitivity": 0.6,
        "competitors":       ["ChefAI", "RecipeBot"],
    }


@pytest.fixture
def culinary_outputs() -> Dict[str, Any]:
    return {
        "recipe_engine":      "AI recipe generation and optimisation system",
        "workflow_automator": "automated kitchen workflow management",
        "knowledge_base":     "curated culinary knowledge database",
        "template_pack":      "50 professional recipe templates",
    }
