"""
YES_CHEF Core Schemas Package
All canonical data structures for the YES_CHEF system.
"""

# Taste & Palate
from .taste import (
    TasteAxis,
    TasteAxisValue,
    ToleranceBand,
    TasteVector,
    CalibrationQuestion,
    CalibrationResponse,
    PreferenceEvent,
    PalateProfile
)

# Canon & Enforcement
from .canon import (
    CuisineAnchor,
    BalanceMethod,
    FixHierarchyLayer,
    FixHierarchy,
    CuisineTenet,
    CuisineTasteInterpretation,
    ConflictSeverity,
    ResolutionAction,
    ConflictResolution,
    Technique,
    TechniqueRequirement
)

# Recipe & Dish
from .recipe import (
    IngredientWithAmount,
    RecipeStep,
    FixAction,
    FailureMode,
    Recipe,
    Symptom,
    DishRole,
    Diagnosis,
    FixRecommendation
)

# Ingredients
from .ingredient import (
    IngredientRole,
    Ingredient,
    DishIngredient,
    INGREDIENT_DATABASE,
    get_ingredient,
    search_ingredients_by_role,
    search_ingredients_by_axis
)

# Menu Engineering
from .menu import (
    MenuItem,
    MenuSection,
    MenuSkeleton,
    Menu,
    MenuScore,
    AxisCoverageMap,
    PrepOverlapAnalysis,
    StationLoadMap,
    ConceptProfile
)

# Pastry Ratio
from .pastry import (
    RatioClass,
    RatioSpecification,
    IngredientRole,
    TemperatureConstraint,
    TextureLayer,
    PastryRecipe,
    PastryFailure
)

# Operations
from .operations import (
    SkillTier,
    StaffRole,
    StaffingProfile,
    Equipment,
    EquipmentProfile,
    Station,
    StationLoadProfile,
    TaskClassification,
    PrepBudget,
    ServiceBudget,
    OperationsValidationResult
)

# Errors & Failures
from .errors import (
    FailureSeverity,
    ErrorCategory,
    ErrorCode,
    ValidationError,
    CanonViolation,
    OperationalIssue,
    SystemError,
    ErrorCodes
)

__all__ = [
    # Taste
    "TasteAxis", "TasteAxisValue", "ToleranceBand", "TasteVector",
    "CalibrationQuestion", "CalibrationResponse", "PreferenceEvent", "PalateProfile",
    
    # Canon
    "CuisineAnchor", "BalanceMethod", "FixHierarchyLayer", "FixHierarchy",
    "CuisineTenet", "CuisineTasteInterpretation", "ConflictSeverity", "ResolutionAction",
    "ConflictResolution", "Technique", "TechniqueRequirement",
    
    # Recipe
    "Ingredient", "IngredientWithAmount", "RecipeStep", "FixAction", "FailureMode",
    "Recipe", "Symptom", "DishRole", "Diagnosis", "FixRecommendation",
    
    # Menu
    "MenuItem", "MenuSection", "MenuSkeleton", "Menu", "MenuScore",
    "AxisCoverageMap", "PrepOverlapAnalysis", "StationLoadMap", "ConceptProfile",
    
    # Pastry
    "RatioClass", "RatioSpecification", "IngredientRole", "TemperatureConstraint",
    "TextureLayer", "PastryRecipe", "PastryFailure",
    
    # Operations
    "SkillTier", "StaffRole", "StaffingProfile", "Equipment", "EquipmentProfile",
    "Station", "StationLoadProfile", "TaskClassification", "PrepBudget",
    "ServiceBudget", "OperationsValidationResult",
    
    # Errors
    "FailureSeverity", "ErrorCategory", "ErrorCode", "ValidationError",
    "CanonViolation", "OperationalIssue", "SystemError", "ErrorCodes"
]
