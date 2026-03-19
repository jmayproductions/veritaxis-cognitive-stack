"""
YES_CHEF Engine - Recipe Generation
Orchestrates recipe generation by coordinating canon, palate profiles, and composition.
"""

from typing import Optional, List, Dict
from dataclasses import dataclass
from core.schemas.taste import PalateProfile, TasteVector, TasteAxis
from core.schemas.canon import CuisineAnchor, Technique
from core.schemas.recipe import Recipe
from core.schemas.errors import ValidationError, ErrorCodes, FailureSeverity
from core.canon.enforcement import CanonEnforcementEngine
from core.canon.interpretations import get_taste_interpretation
from engines.recipe_composer import RecipeComposer, RecipeStructure


@dataclass
class RecipeGenerationRequest:
    """Request structure for recipe generation."""
    cuisine_anchor: CuisineAnchor
    palate_profile: PalateProfile
    dish_type: str = "protein"  # protein, vegetable, sauce, soup, grain, dessert
    dish_name: Optional[str] = None
    constraints: Optional[Dict] = None  # available_ingredients, equipment, time


@dataclass
class RecipeGenerationResult:
    """Result of recipe generation."""
    recipe: Recipe
    canon_compliance: bool
    violations: List[str]
    adjustment_notes: List[str]


class RecipeEngine:
    """
    Orchestrates recipe generation by coordinating culinary canon, cuisine interpretation,
    recipe composer, and adjustment logic.
    
    Ensures all generated recipes include:
    - Technique declaration
    - Cuisine anchor
    - Balance method
    - Target taste vector
    - Adjustment knobs
    """
    
    def __init__(self):
        """Initialize recipe engine."""
        self.canon_engine = CanonEnforcementEngine()
        self.composer = RecipeComposer()
    
    def generate_recipe(self, request: RecipeGenerationRequest) -> RecipeGenerationResult:
        """
        Generate a recipe from a palate profile and constraints.
        
        Args:
            request: RecipeGenerationRequest with cuisine, palate, dish type, etc.
            
        Returns:
            RecipeGenerationResult with recipe and validation info
            
        Raises:
            ValidationError: If inputs are invalid or recipe cannot be generated
        """
        
        # Validate inputs
        self._validate_request(request)
        
        # Load canon for cuisine context
        self.canon_engine.load_canon(request.cuisine_anchor)
        
        # Convert palate profile to target taste vector for this cuisine
        target_taste_vector = self._apply_palate_to_cuisine(
            request.palate_profile,
            request.cuisine_anchor
        )
        
        # Get technique requirements from constraints if any
        technique_requirements = None
        if request.constraints and "required_techniques" in request.constraints:
            technique_requirements = request.constraints["required_techniques"]
        
        # Compose recipe structure
        structure = self.composer.compose(
            cuisine_anchor=request.cuisine_anchor,
            target_taste_vector=target_taste_vector,
            dish_type=request.dish_type,
            technique_requirements=technique_requirements
        )
        
        # Convert to full recipe
        dish_name = request.dish_name or f"{request.cuisine_anchor.value.capitalize()} {request.dish_type.capitalize()}"
        recipe = self.composer.structure_to_recipe(
            structure=structure,
            name=dish_name,
            cuisine=request.cuisine_anchor,
            target_taste_vector=target_taste_vector
        )
        
        # Validate against canon
        is_valid, violations = self.canon_engine.validate_recipe(recipe)
        
        # If violations exist, try to regenerate with constraints
        if not is_valid:
            hard_violations = [v for v in violations if v.severity == FailureSeverity.HARD]
            if hard_violations:
                raise ValidationError(
                    error_code=ErrorCodes.CANON_VIOLATION,
                    message=f"Generated recipe violates canon: {[v.description for v in hard_violations]}",
                    severity=FailureSeverity.HARD,
                    context={"violations": [v.description for v in hard_violations]}
                )
        
        # Generate adjustment notes
        adjustment_notes = self._generate_adjustment_notes(recipe, target_taste_vector)
        
        return RecipeGenerationResult(
            recipe=recipe,
            canon_compliance=is_valid,
            violations=[v.description for v in violations],
            adjustment_notes=adjustment_notes
        )
    
    def _validate_request(self, request: RecipeGenerationRequest) -> None:
        """Validate recipe generation request."""
        
        valid_dish_types = ["protein", "vegetable", "sauce", "soup", "grain", "dessert"]
        if request.dish_type not in valid_dish_types:
            raise ValidationError(
                error_code=ErrorCodes.INVALID_RECIPE_SCHEMA,
                field_name="dish_type",
                message=f"Invalid dish type: {request.dish_type}. Valid options: {valid_dish_types}",
                severity=FailureSeverity.HARD
            )
        
        if not request.palate_profile:
            raise ValidationError(
                error_code=ErrorCodes.MISSING_REQUIRED_FIELD,
                field_name="palate_profile",
                message="Palate profile is required for recipe generation",
                severity=FailureSeverity.HARD
            )
    
    def _apply_palate_to_cuisine(
        self,
        palate_profile: PalateProfile,
        cuisine: CuisineAnchor
    ) -> TasteVector:
        """
        Convert a general palate profile to a cuisine-specific taste vector.
        
        Uses cuisine interpretations to express user preferences in culturally
        appropriate ways.
        """
        
        # Start with user's base taste vector
        taste_vector = palate_profile.taste_vector
        
        # Get cuisine interpretations for each axis
        # Adjust preferences based on what's required/optional in this cuisine
        adjusted_axes = []
        for axis_value in taste_vector.axes:
            interpretation = get_taste_interpretation(cuisine, axis_value.axis)
            
            if interpretation:
                # If axis is required in this cuisine, ensure minimum presence
                if interpretation.required and axis_value.preference_score < 3:
                    axis_value.preference_score = 5
                    axis_value.tolerance_min = 3
                    axis_value.tolerance_max = 7
                
                # If axis can be removed and user prefers low, set to 0
                if interpretation.removal_allowed and axis_value.preference_score < 2:
                    axis_value.preference_score = 0
            
            adjusted_axes.append(axis_value)
        
        taste_vector.axes = adjusted_axes
        return taste_vector
    
    def _generate_adjustment_notes(
        self,
        recipe: Recipe,
        target_vector: TasteVector
    ) -> List[str]:
        """Generate adjustment guidance for the recipe."""
        
        notes = []
        
        # Check which axes are represented in ingredients
        represented_axes = set()
        for ing in recipe.ingredients:
            if hasattr(ing, 'axis_contribution'):
                represented_axes.add(ing.axis_contribution)
        
        # Note any target axes that are underrepresented
        for axis_value in target_vector.axes:
            if axis_value.preference_score > 5:
                axis_name = axis_value.axis.value
                if axis_name not in represented_axes:
                    notes.append(f"Consider boosting {axis_name} to match palate preference ({axis_value.preference_score}/10)")
        
        # Add balance method note
        notes.append(f"Balance method: {recipe.balance_method.value} - apply throughout cooking")
        
        # Add cuisine-specific adjustment note
        if recipe.cuisine_anchor == CuisineAnchor.THAI:
            notes.append("Continuously taste and adjust acid/sweet/salt/heat during cooking")
        elif recipe.cuisine_anchor == CuisineAnchor.FRENCH:
            notes.append("Build sauce layer by layer, tasting between additions")
        elif recipe.cuisine_anchor == CuisineAnchor.ITALIAN:
            notes.append("Use restraint - each ingredient should be identifiable")
        
        return notes


# Convenience function for quick recipe generation
def generate_recipe_quick(
    cuisine: CuisineAnchor,
    palate_profile: PalateProfile,
    dish_type: str = "protein",
    dish_name: Optional[str] = None
) -> Recipe:
    """
    Quick recipe generation with minimal parameters.
    
    Args:
        cuisine: Cuisine tradition
        palate_profile: User's taste profile
        dish_type: Type of dish
        dish_name: Optional name for the dish
        
    Returns:
        Generated Recipe
    """
    engine = RecipeEngine()
    request = RecipeGenerationRequest(
        cuisine_anchor=cuisine,
        palate_profile=palate_profile,
        dish_type=dish_type,
        dish_name=dish_name
    )
    result = engine.generate_recipe(request)
    return result.recipe
