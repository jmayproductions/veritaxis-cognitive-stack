"""
YES_CHEF Core Schemas - Ingredients
Data structures for ingredients and their taste contributions.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from enum import Enum
from core.schemas.taste import TasteAxis
from core.schemas.canon import CuisineAnchor


class IngredientRole(Enum):
    """The functional role an ingredient plays in a dish."""
    BASE = "base"                    # Foundation (rice, pasta, potato)
    PROTEIN = "protein"              # Main protein source
    AROMATIC = "aromatic"            # Aromatics (onion, garlic, ginger)
    ACID = "acid"                    # Acid source (lemon, vinegar)
    FAT = "fat"                      # Fat source (butter, oil)
    SWEETENER = "sweetener"          # Sweet element (sugar, honey)
    SEASONING = "seasoning"          # Seasoning (salt, pepper)
    HEAT = "heat"                    # Heat source (chili, spice)
    UMAMI = "umami"                  # Umami boost (soy sauce, fish sauce)
    TEXTURE = "texture"              # Texture element (nuts, crispy)
    FINISH = "finish"                # Final touch (herbs, garnish)
    BINDER = "binder"                # Binding agent (egg, flour)
    LIQUID = "liquid"                # Liquid (stock, wine)
    BITTER = "bitter"                # Bitter element (coffee, dark chocolate)


@dataclass
class Ingredient:
    """An ingredient with its taste axis contributions and metadata."""
    ingredient_id: str
    name: str
    axis_contributions: Dict[TasteAxis, int]  # 0-10 scale
    cuisine_affiliations: List[CuisineAnchor] = field(default_factory=list)
    technique_requirements: List[str] = field(default_factory=list)
    role_affinities: List[IngredientRole] = field(default_factory=list)
    
    def __post_init__(self):
        """Validate axis contributions are in 0-10 range."""
        for axis, value in self.axis_contributions.items():
            if not (0 <= value <= 10):
                raise ValueError(f"Axis contribution for {axis} must be 0-10, got {value}")


@dataclass
class DishIngredient:
    """An ingredient as used in a specific dish."""
    ingredient: Ingredient
    role: IngredientRole
    quantity_descriptor: Optional[str] = None  # "primary", "supporting", "micro"
    preparation: Optional[str] = None          # "toasted", "bloomed", "charred"


# Common ingredient database
INGREDIENT_DATABASE: Dict[str, Ingredient] = {
    # ACIDS
    "lemon": Ingredient(
        ingredient_id="lemon",
        name="Lemon",
        axis_contributions={
            TasteAxis.ACID: 9,
            TasteAxis.SWEET: 2,
            TasteAxis.AROMATIC_INTENSITY: 7,
            TasteAxis.BITTER: 1,
        },
        cuisine_affiliations=[CuisineAnchor.ITALIAN, CuisineAnchor.GREEK, CuisineAnchor.TURKISH],
        role_affinities=[IngredientRole.ACID, IngredientRole.FINISH]
    ),
    "red_wine_vinegar": Ingredient(
        ingredient_id="red_wine_vinegar",
        name="Red Wine Vinegar",
        axis_contributions={
            TasteAxis.ACID: 8,
            TasteAxis.SWEET: 1,
            TasteAxis.AROMATIC_INTENSITY: 5,
        },
        cuisine_affiliations=[CuisineAnchor.FRENCH, CuisineAnchor.ITALIAN],
        role_affinities=[IngredientRole.ACID, IngredientRole.SEASONING]
    ),
    "lime": Ingredient(
        ingredient_id="lime",
        name="Lime",
        axis_contributions={
            TasteAxis.ACID: 9,
            TasteAxis.SWEET: 1,
            TasteAxis.AROMATIC_INTENSITY: 8,
            TasteAxis.BITTER: 2,
        },
        cuisine_affiliations=[CuisineAnchor.THAI, CuisineAnchor.MEXICAN],
        role_affinities=[IngredientRole.ACID, IngredientRole.FINISH]
    ),
    
    # FATS
    "butter": Ingredient(
        ingredient_id="butter",
        name="Butter",
        axis_contributions={
            TasteAxis.FAT: 10,
            TasteAxis.SWEET: 2,
            TasteAxis.AROMATIC_INTENSITY: 5,
            TasteAxis.UMAMI: 2,
        },
        cuisine_affiliations=[CuisineAnchor.FRENCH],
        role_affinities=[IngredientRole.FAT, IngredientRole.FINISH]
    ),
    "olive_oil": Ingredient(
        ingredient_id="olive_oil",
        name="Olive Oil",
        axis_contributions={
            TasteAxis.FAT: 9,
            TasteAxis.AROMATIC_INTENSITY: 6,
            TasteAxis.BITTER: 3,
        },
        cuisine_affiliations=[CuisineAnchor.ITALIAN, CuisineAnchor.GREEK, CuisineAnchor.TURKISH],
        role_affinities=[IngredientRole.FAT, IngredientRole.FINISH]
    ),
    
    # AROMATICS
    "garlic": Ingredient(
        ingredient_id="garlic",
        name="Garlic",
        axis_contributions={
            TasteAxis.AROMATIC_INTENSITY: 9,
            TasteAxis.HEAT: 3,
            TasteAxis.SWEET: 2,
            TasteAxis.UMAMI: 3,
        },
        cuisine_affiliations=[CuisineAnchor.ITALIAN, CuisineAnchor.CHINESE, CuisineAnchor.THAI],
        role_affinities=[IngredientRole.AROMATIC],
        technique_requirements=["bloomed_in_oil"]
    ),
    "ginger": Ingredient(
        ingredient_id="ginger",
        name="Ginger",
        axis_contributions={
            TasteAxis.AROMATIC_INTENSITY: 8,
            TasteAxis.HEAT: 4,
            TasteAxis.SWEET: 2,
        },
        cuisine_affiliations=[CuisineAnchor.CHINESE, CuisineAnchor.THAI],
        role_affinities=[IngredientRole.AROMATIC]
    ),
    "onion": Ingredient(
        ingredient_id="onion",
        name="Onion",
        axis_contributions={
            TasteAxis.AROMATIC_INTENSITY: 6,
            TasteAxis.SWEET: 4,
            TasteAxis.UMAMI: 2,
        },
        role_affinities=[IngredientRole.AROMATIC, IngredientRole.BASE]
    ),
    
    # UMAMI
    "soy_sauce": Ingredient(
        ingredient_id="soy_sauce",
        name="Soy Sauce",
        axis_contributions={
            TasteAxis.UMAMI: 10,
            TasteAxis.SALT: 9,
            TasteAxis.FUNK: 5,
        },
        cuisine_affiliations=[CuisineAnchor.CHINESE],
        role_affinities=[IngredientRole.UMAMI, IngredientRole.SEASONING]
    ),
    "fish_sauce": Ingredient(
        ingredient_id="fish_sauce",
        name="Fish Sauce",
        axis_contributions={
            TasteAxis.UMAMI: 10,
            TasteAxis.SALT: 8,
            TasteAxis.FUNK: 8,
        },
        cuisine_affiliations=[CuisineAnchor.THAI],
        role_affinities=[IngredientRole.UMAMI, IngredientRole.SEASONING]
    ),
    "parmesan": Ingredient(
        ingredient_id="parmesan",
        name="Parmesan",
        axis_contributions={
            TasteAxis.UMAMI: 9,
            TasteAxis.SALT: 7,
            TasteAxis.FAT: 6,
            TasteAxis.FUNK: 4,
        },
        cuisine_affiliations=[CuisineAnchor.ITALIAN],
        role_affinities=[IngredientRole.UMAMI, IngredientRole.FINISH]
    ),
    
    # HEAT
    "chili_flakes": Ingredient(
        ingredient_id="chili_flakes",
        name="Chili Flakes",
        axis_contributions={
            TasteAxis.HEAT: 7,
            TasteAxis.AROMATIC_INTENSITY: 5,
        },
        cuisine_affiliations=[CuisineAnchor.ITALIAN, CuisineAnchor.TURKISH],
        role_affinities=[IngredientRole.HEAT, IngredientRole.SEASONING]
    ),
    "thai_chili": Ingredient(
        ingredient_id="thai_chili",
        name="Thai Chili",
        axis_contributions={
            TasteAxis.HEAT: 9,
            TasteAxis.AROMATIC_INTENSITY: 6,
        },
        cuisine_affiliations=[CuisineAnchor.THAI],
        role_affinities=[IngredientRole.HEAT]
    ),
    
    # SWEETENERS
    "sugar": Ingredient(
        ingredient_id="sugar",
        name="Sugar",
        axis_contributions={
            TasteAxis.SWEET: 10,
        },
        role_affinities=[IngredientRole.SWEETENER, IngredientRole.SEASONING]
    ),
    "palm_sugar": Ingredient(
        ingredient_id="palm_sugar",
        name="Palm Sugar",
        axis_contributions={
            TasteAxis.SWEET: 8,
            TasteAxis.AROMATIC_INTENSITY: 3,
            TasteAxis.FUNK: 2,
        },
        cuisine_affiliations=[CuisineAnchor.THAI],
        role_affinities=[IngredientRole.SWEETENER]
    ),
    
    # SEASONING
    "salt": Ingredient(
        ingredient_id="salt",
        name="Salt",
        axis_contributions={
            TasteAxis.SALT: 10,
        },
        role_affinities=[IngredientRole.SEASONING]
    ),
    "black_pepper": Ingredient(
        ingredient_id="black_pepper",
        name="Black Pepper",
        axis_contributions={
            TasteAxis.HEAT: 4,
            TasteAxis.AROMATIC_INTENSITY: 6,
        },
        role_affinities=[IngredientRole.SEASONING]
    ),
    
    # HERBS (FINISH)
    "basil": Ingredient(
        ingredient_id="basil",
        name="Basil",
        axis_contributions={
            TasteAxis.AROMATIC_INTENSITY: 8,
            TasteAxis.SWEET: 2,
        },
        cuisine_affiliations=[CuisineAnchor.ITALIAN, CuisineAnchor.THAI],
        role_affinities=[IngredientRole.FINISH, IngredientRole.AROMATIC]
    ),
    "cilantro": Ingredient(
        ingredient_id="cilantro",
        name="Cilantro",
        axis_contributions={
            TasteAxis.AROMATIC_INTENSITY: 9,
        },
        cuisine_affiliations=[CuisineAnchor.THAI, CuisineAnchor.MEXICAN],
        role_affinities=[IngredientRole.FINISH]
    ),
    "parsley": Ingredient(
        ingredient_id="parsley",
        name="Parsley",
        axis_contributions={
            TasteAxis.AROMATIC_INTENSITY: 5,
            TasteAxis.BITTER: 2,
        },
        cuisine_affiliations=[CuisineAnchor.FRENCH, CuisineAnchor.ITALIAN],
        role_affinities=[IngredientRole.FINISH]
    ),
}


def get_ingredient(ingredient_id: str) -> Optional[Ingredient]:
    """Retrieve an ingredient from the database."""
    return INGREDIENT_DATABASE.get(ingredient_id)


def search_ingredients_by_role(role: IngredientRole, cuisine: Optional[CuisineAnchor] = None) -> List[Ingredient]:
    """Find ingredients by role, optionally filtered by cuisine."""
    results = []
    for ing in INGREDIENT_DATABASE.values():
        if role in ing.role_affinities:
            if cuisine is None or cuisine in ing.cuisine_affiliations:
                results.append(ing)
    return results


def search_ingredients_by_axis(axis: TasteAxis, min_intensity: int = 5, cuisine: Optional[CuisineAnchor] = None) -> List[Ingredient]:
    """Find ingredients that contribute to a specific taste axis."""
    results = []
    for ing in INGREDIENT_DATABASE.values():
        if ing.axis_contributions.get(axis, 0) >= min_intensity:
            if cuisine is None or cuisine in ing.cuisine_affiliations:
                results.append(ing)
    return results
