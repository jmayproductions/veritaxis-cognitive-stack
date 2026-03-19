"""
YES_CHEF Core Schemas - Recipe & Dish
Data structures for recipes, ingredients, and dish composition.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Union
from .taste import TasteAxis, TasteVector
from .canon import CuisineAnchor, BalanceMethod, Technique


@dataclass
class IngredientWithAmount:
    """An ingredient with quantity specification."""
    ingredient: Union[str, 'Ingredient']  # Can be string name or Ingredient object
    amount: str  # E.g., "2 cups", "100g", "1 tbsp"
    axis_contribution: Optional[str] = None  # E.g., "acid", "fat", "umami"
    preparation: Optional[str] = None  # E.g., "diced", "minced", "toasted"


@dataclass
class RecipeStep:
    """A single step in a recipe."""
    step_number: int
    instruction: str
    technique: Optional[Technique] = None
    timing: Optional[str] = None
    duration_estimate_minutes: int = 5
    critical: bool = False  # Whether this step is critical for success


@dataclass
class FixAction:
    """A surgical correction for an off-target dish."""
    action_type: str  # "add", "reduce", "adjust_technique"
    target: str  # What to add/reduce/adjust
    specific_options: List[str] = field(default_factory=list)
    dosage: Optional[str] = None  # "micro", "small", "moderate"
    urgency: str = "normal"  # "immediate", "normal", "optional"


@dataclass
class FailureMode:
    """A known failure pattern for a dish."""
    failure_type: str
    symptoms: List[str]
    likely_causes: List[str]
    diagnostic_questions: List[str] = field(default_factory=list)


@dataclass
class Recipe:
    """Complete recipe with technique, balance, and adjustment logic."""
    recipe_id: str
    name: str
    cuisine_anchor: CuisineAnchor
    balance_method: BalanceMethod
    
    ingredients: List[IngredientWithAmount]
    steps: List[RecipeStep]
    
    # Optional fields
    technique: Optional[Technique] = None
    target_taste_vector: Optional[TasteVector] = None
    
    # Adjustment and failure handling
    adjustment_logic: Dict[str, FixAction] = field(default_factory=dict)
    failure_modes: List[FailureMode] = field(default_factory=list)
    
    # Metadata
    prep_time_minutes: Optional[int] = None
    cook_time_minutes: Optional[int] = None
    total_time_minutes: Optional[int] = None
    serves: Optional[int] = None
    difficulty: Optional[str] = None  # "beginner", "intermediate", "advanced"
    
    def __post_init__(self):
        """Validate recipe structure."""
        if not self.ingredients:
            raise ValueError("Recipe must have at least one ingredient")
        if not self.steps:
            raise ValueError("Recipe must have at least one step")


@dataclass
class Symptom:
    """A reported issue with a dish."""
    symptom_id: str
    description: str
    category: str  # "taste", "texture", "aroma", "appearance"


class DishRole(str):
    """Role a dish plays in a menu."""
    ANCHOR = "anchor"
    HERO = "hero"
    MARGIN_ANCHOR = "margin_anchor"
    RESET = "reset"
    OPENER = "opener"
    CLOSER = "closer"
    VEG_OPTION = "veg_option"


@dataclass
class Diagnosis:
    """Result of diagnosing a dish failure."""
    failure_layer: str  # technique, balance, texture, aroma, seasoning
    failure_type: str
    root_cause: str
    investigation_complete: bool


@dataclass
class FixRecommendation:
    """Complete fix recommendation for a failed dish."""
    diagnosis: Diagnosis
    primary_fix: FixAction
    secondary_fix: Optional[FixAction] = None
    forbidden_actions: List[str] = field(default_factory=list)
    explanation: str = ""
    canon_rationale: Optional[str] = None
