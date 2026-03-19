"""
Pytest configuration and shared fixtures
"""

import pytest
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture(scope="session")
def test_data_dir():
    """Return path to test data directory"""
    return Path(__file__).parent / "test_data"


@pytest.fixture(scope="session")
def sample_recipes():
    """Sample recipes for testing"""
    from core.schemas.recipe import Recipe, IngredientWithAmount
    from core.schemas.taste import TasteVector
    from core.schemas.canon import CuisineAnchor
    
    return [
        Recipe(
            name="Simple Marinara",
            cuisine=CuisineAnchor.ITALIAN,
            ingredients=[
                IngredientWithAmount(name="tomatoes", amount="500g"),
                IngredientWithAmount(name="olive oil", amount="50g"),
                IngredientWithAmount(name="garlic", amount="10g")
            ],
            taste_profile=TasteVector(
                acid=7, sweet=4, salt=5, heat=2,
                umami=6, fat=5, bitter=2, tangy=6,
                funk=1, aromatic_intensity=7
            ),
            technique="simmer",
            cook_time_minutes=30
        )
    ]


@pytest.fixture(scope="function")
def reset_engines():
    """Reset engine states between tests"""
    yield
    # Add any cleanup here if needed
