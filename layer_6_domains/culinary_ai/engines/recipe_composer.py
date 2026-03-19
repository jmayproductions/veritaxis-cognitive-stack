"""
YES_CHEF Engine - Recipe Composer
Constructs structural elements of recipes with technique sequences and ingredient mappings.
"""

from typing import List, Dict, Optional
from dataclasses import dataclass, field
from core.schemas.taste import TasteVector, TasteAxis
from core.schemas.canon import CuisineAnchor, BalanceMethod, Technique
from core.schemas.recipe import Recipe, RecipeStep, IngredientWithAmount
from core.schemas.ingredient import (
    Ingredient, DishIngredient, IngredientRole,
    search_ingredients_by_role, search_ingredients_by_axis
)
from core.canon.tenets import get_balance_method


@dataclass
class RecipeStructure:
    """Intermediate structure before final recipe generation."""
    technique_sequence: List[Technique]
    ingredients: List[DishIngredient]
    balance_application: BalanceMethod
    finish_specification: str


class RecipeComposer:
    """
    Constructs the structural elements of a recipe: technique sequence,
    ingredient list with axis mappings, balance method application, and finish logic.
    
    Does not handle conflict resolution or adjustment generation.
    """
    
    def __init__(self):
        """Initialize recipe composer."""
        pass
    
    def compose(
        self,
        cuisine_anchor: CuisineAnchor,
        target_taste_vector: TasteVector,
        dish_type: str = "protein",
        technique_requirements: Optional[List[Technique]] = None
    ) -> RecipeStructure:
        """
        Compose a recipe structure based on taste target and constraints.
        
        Args:
            cuisine_anchor: Cuisine tradition to follow
            target_taste_vector: Target taste profile
            dish_type: Type of dish (protein, vegetable, sauce, soup, grain, dessert)
            technique_requirements: Optional required techniques
            
        Returns:
            RecipeStructure with technique sequence, ingredients, balance method, finish
        """
        
        # Get balance method for this cuisine
        balance_method = get_balance_method(cuisine_anchor)
        
        # Select technique sequence appropriate for cuisine and dish type
        technique_sequence = self._select_techniques(
            cuisine_anchor, 
            dish_type, 
            technique_requirements
        )
        
        # Map ingredients to meet target taste vector
        ingredients = self._map_ingredients(
            target_taste_vector,
            cuisine_anchor,
            dish_type
        )
        
        # Define finish specification
        finish_spec = self._define_finish(cuisine_anchor, dish_type)
        
        return RecipeStructure(
            technique_sequence=technique_sequence,
            ingredients=ingredients,
            balance_application=balance_method,
            finish_specification=finish_spec
        )
    
    def _select_techniques(
        self,
        cuisine: CuisineAnchor,
        dish_type: str,
        requirements: Optional[List[Technique]]
    ) -> List[Technique]:
        """Select appropriate technique sequence for cuisine and dish type."""
        
        # Start with required techniques if provided
        if requirements:
            return requirements
        
        # Default technique sequences by cuisine and dish type
        technique_map = {
            CuisineAnchor.FRENCH: {
                "protein": [Technique.SAUTE, Technique.REDUCTION],
                "sauce": [Technique.REDUCTION, Technique.SAUCE_EMULSION],
                "vegetable": [Technique.SAUTE, Technique.ROAST],
            },
            CuisineAnchor.ITALIAN: {
                "protein": [Technique.PAN_FRY, Technique.ROAST],
                "sauce": [Technique.SAUCE_EMULSION],
                "grain": [Technique.SAUTE],
            },
            CuisineAnchor.CHINESE: {
                "protein": [Technique.WOK_HEI, Technique.SAUTE],
                "vegetable": [Technique.WOK, Technique.SAUTE],
                "sauce": [Technique.SAUTE],
            },
            CuisineAnchor.THAI: {
                "protein": [Technique.WOK, Technique.SAUTE],
                "sauce": [Technique.SAUTE],
                "soup": [Technique.BOIL, Technique.SAUTE],
            },
            CuisineAnchor.MEXICAN: {
                "protein": [Technique.GRILL, Technique.BRAISE],
                "sauce": [Technique.ROAST, Technique.SAUTE],
                "grain": [Technique.SAUTE, Technique.BOIL],
            },
            CuisineAnchor.TURKISH: {
                "protein": [Technique.GRILL_HIGH_HEAT, Technique.ROAST],
                "vegetable": [Technique.ROAST, Technique.GRILL],
            },
            CuisineAnchor.GREEK: {
                "protein": [Technique.GRILL, Technique.ROAST],
                "vegetable": [Technique.ROAST, Technique.GRILL],
            },
        }
        
        return technique_map.get(cuisine, {}).get(dish_type, [Technique.SAUTE])
    
    def _map_ingredients(
        self,
        target: TasteVector,
        cuisine: CuisineAnchor,
        dish_type: str
    ) -> List[DishIngredient]:
        """Map ingredients from database to meet target taste vector."""
        
        ingredients: List[DishIngredient] = []
        
        # Always need fat for cooking
        fat_options = search_ingredients_by_role(IngredientRole.FAT, cuisine)
        if fat_options:
            ingredients.append(DishIngredient(
                ingredient=fat_options[0],
                role=IngredientRole.FAT,
                quantity_descriptor="primary"
            ))
        
        # Add aromatics if aromatic_intensity > 0
        aromatic_target = next(
            (ax.preference_score for ax in target.axes if ax.axis == TasteAxis.AROMATIC_INTENSITY),
            0
        )
        if aromatic_target > 3:
            aromatic_options = search_ingredients_by_role(IngredientRole.AROMATIC, cuisine)
            if aromatic_options:
                ingredients.append(DishIngredient(
                    ingredient=aromatic_options[0],
                    role=IngredientRole.AROMATIC,
                    quantity_descriptor="supporting",
                    preparation="bloomed_in_oil"
                ))
        
        # Add acid if acid target > 0
        acid_target = next(
            (ax.preference_score for ax in target.axes if ax.axis == TasteAxis.ACID),
            0
        )
        if acid_target > 2:
            acid_options = search_ingredients_by_axis(TasteAxis.ACID, min_intensity=7, cuisine=cuisine)
            if acid_options:
                ingredients.append(DishIngredient(
                    ingredient=acid_options[0],
                    role=IngredientRole.ACID,
                    quantity_descriptor="micro"
                ))
        
        # Add umami if umami target > 0
        umami_target = next(
            (ax.preference_score for ax in target.axes if ax.axis == TasteAxis.UMAMI),
            0
        )
        if umami_target > 4:
            umami_options = search_ingredients_by_role(IngredientRole.UMAMI, cuisine)
            if umami_options:
                ingredients.append(DishIngredient(
                    ingredient=umami_options[0],
                    role=IngredientRole.UMAMI,
                    quantity_descriptor="supporting"
                ))
        
        # Add heat if heat target > 0
        heat_target = next(
            (ax.preference_score for ax in target.axes if ax.axis == TasteAxis.HEAT),
            0
        )
        if heat_target > 3:
            heat_options = search_ingredients_by_role(IngredientRole.HEAT, cuisine)
            if heat_options:
                ingredients.append(DishIngredient(
                    ingredient=heat_options[0],
                    role=IngredientRole.HEAT,
                    quantity_descriptor="micro"
                ))
        
        # Add sweet if sweet target > 0
        sweet_target = next(
            (ax.preference_score for ax in target.axes if ax.axis == TasteAxis.SWEET),
            0
        )
        if sweet_target > 2:
            sweet_options = search_ingredients_by_role(IngredientRole.SWEETENER, cuisine)
            if sweet_options:
                ingredients.append(DishIngredient(
                    ingredient=sweet_options[0],
                    role=IngredientRole.SWEETENER,
                    quantity_descriptor="micro"
                ))
        
        # Always add salt
        ingredients.append(DishIngredient(
            ingredient=search_ingredients_by_role(IngredientRole.SEASONING)[0],  # salt
            role=IngredientRole.SEASONING,
            quantity_descriptor="to_taste"
        ))
        
        # Add finish herb if aromatic intensity warrants it
        if aromatic_target > 5:
            finish_options = search_ingredients_by_role(IngredientRole.FINISH, cuisine)
            if finish_options:
                ingredients.append(DishIngredient(
                    ingredient=finish_options[0],
                    role=IngredientRole.FINISH,
                    quantity_descriptor="garnish"
                ))
        
        return ingredients
    
    def _define_finish(self, cuisine: CuisineAnchor, dish_type: str) -> str:
        """Define the finish specification for this cuisine/dish type."""
        
        finish_map = {
            CuisineAnchor.FRENCH: "Finish with cold butter, swirl to emulsify, check seasoning",
            CuisineAnchor.ITALIAN: "Finish with high-quality olive oil, fresh herbs, salt",
            CuisineAnchor.CHINESE: "Finish with sesame oil, white pepper if needed",
            CuisineAnchor.THAI: "Balance acid/sweet/salt/heat, finish with fresh herbs",
            CuisineAnchor.MEXICAN: "Finish with lime, cilantro, check salt",
            CuisineAnchor.TURKISH: "Finish with olive oil, sumac or fresh herbs",
            CuisineAnchor.GREEK: "Finish with olive oil, lemon, oregano",
        }
        
        return finish_map.get(cuisine, "Taste and adjust seasoning")
    
    def structure_to_recipe(
        self,
        structure: RecipeStructure,
        name: str,
        cuisine: CuisineAnchor,
        target_taste_vector: Optional[TasteVector] = None
    ) -> Recipe:
        """Convert a RecipeStructure to a full Recipe object."""
        
        # Convert DishIngredients to IngredientWithAmount
        recipe_ingredients: List[IngredientWithAmount] = []
        for dish_ing in structure.ingredients:
            recipe_ingredients.append(IngredientWithAmount(
                ingredient=dish_ing.ingredient.name,
                amount=dish_ing.quantity_descriptor or "as needed",
                axis_contribution=dish_ing.role.value
            ))
        
        # Build technique sequence as steps
        steps: List[RecipeStep] = []
        for i, technique in enumerate(structure.technique_sequence, 1):
            steps.append(RecipeStep(
                step_number=i,
                instruction=f"Apply {technique.value} technique",
                technique=technique,
                duration_estimate_minutes=5
            ))
        
        # Add finish step
        steps.append(RecipeStep(
            step_number=len(steps) + 1,
            instruction=structure.finish_specification,
            technique=None,  # Finish is not a specific technique
            duration_estimate_minutes=2
        ))
        
        # Calculate total time
        total_time = sum(step.duration_estimate_minutes for step in steps)
        
        return Recipe(
            recipe_id=name.lower().replace(" ", "_"),
            name=name,
            cuisine_anchor=cuisine,
            balance_method=structure.balance_application,
            ingredients=recipe_ingredients,
            steps=steps,
            total_time_minutes=total_time,
            target_taste_vector=target_taste_vector,
            technique=structure.technique_sequence[0] if structure.technique_sequence else None
        )
