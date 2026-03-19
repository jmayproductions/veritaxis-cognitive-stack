"""
YES_CHEF Canon Enforcement API Routes
Recipe validation against culinary canon and conflict resolution
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

from core.canon.enforcement import CanonEnforcementEngine
from core.schemas.canon import (
    CuisineAnchor,
    BalanceMethod,
    ConflictSeverity,
    ResolutionAction
)
from core.schemas.recipe import Recipe
from core.schemas.taste import TasteVector, TasteAxis, TasteAxisValue
from core.schemas.errors import FailureSeverity

router = APIRouter()
engine = CanonEnforcementEngine()


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class CuisineEnum(str, Enum):
    """Supported cuisines"""
    french = "french"
    italian = "italian"
    chinese = "chinese"
    mexican = "mexican"
    thai = "thai"
    turkish = "turkish"
    greek = "greek"


class BalanceMethodEnum(str, Enum):
    """Balance methods"""
    sequential = "sequential"
    simultaneous = "simultaneous"
    distributed = "distributed"
    dynamic = "dynamic"


class TasteAxisEnum(str, Enum):
    """Taste axes"""
    sweet = "sweet"
    acid = "acid"
    salt = "salt"
    bitter = "bitter"
    umami = "umami"
    fat = "fat"
    heat = "heat"


class SeverityEnum(str, Enum):
    """Violation severity"""
    soft = "soft"
    hard = "hard"


class IngredientRequest(BaseModel):
    """Ingredient for validation"""
    name: str
    quantity: float
    unit: str


class StepRequest(BaseModel):
    """Cooking step for validation"""
    step_number: int
    instruction: str
    timing_minutes: Optional[int] = None


class TasteAxisRequest(BaseModel):
    """Taste axis value"""
    axis: TasteAxisEnum
    preference_score: int = Field(..., ge=0, le=10, description="Preference score 0-10")
    tolerance_min: int = Field(default=0, ge=0, le=10, description="Minimum tolerance 0-10")
    tolerance_max: int = Field(default=10, ge=0, le=10, description="Maximum tolerance 0-10")


class RecipeValidationRequest(BaseModel):
    """Request to validate a recipe against canon"""
    recipe_name: str
    cuisine: CuisineEnum
    balance_method: BalanceMethodEnum
    ingredients: List[IngredientRequest]
    steps: List[StepRequest]
    taste_profile: List[TasteAxisRequest]
    fusion_secondary: Optional[CuisineEnum] = None


class ConflictResolutionRequest(BaseModel):
    """Request to resolve a canon conflict"""
    recipe_name: str
    cuisine: CuisineEnum
    violated_tenet_id: str
    user_preference_axis: TasteAxisEnum
    user_preference_score: int = Field(..., ge=0, le=10)


class ViolationResponse(BaseModel):
    """Canon violation details"""
    cuisine: str
    tenet_id: str
    violation_type: str
    description: str
    severity: SeverityEnum
    alternative: str
    explanation: str


class ValidationResponse(BaseModel):
    """Recipe validation result"""
    recipe_name: str
    cuisine: str
    is_valid: bool
    validation_passed: bool
    violations: List[ViolationResponse]
    hard_violations_count: int
    soft_violations_count: int
    recommendations: List[str]


class ConflictResolutionResponse(BaseModel):
    """Conflict resolution result"""
    conflict_severity: str
    resolution_action: str
    explanation: str
    alternative_path: Optional[Dict[str, Any]] = None
    can_proceed: bool


class CuisineTenetResponse(BaseModel):
    """Canon tenet details"""
    tenet_id: str
    cuisine: str
    description: str
    enforcement_level: str
    required: bool
    violation_consequence: str
    examples: List[str]


class HealthResponse(BaseModel):
    """Engine health status"""
    status: str
    loaded_cuisines: int
    available_cuisines: List[str]


# ============================================================================
# API ENDPOINTS
# ============================================================================

@router.post("/validate", response_model=ValidationResponse)
async def validate_recipe(request: RecipeValidationRequest):
    """
    Validate recipe against culinary canon.
    
    Checks:
    - Balance method matches cuisine requirements
    - Hard tenets (foundational rules)
    - Required taste axes present
    - Ingredient count constraints
    - Process requirements
    """
    try:
        # Convert enums to core types
        cuisine_anchor = CuisineAnchor[request.cuisine.value.upper()]
        balance_method = BalanceMethod[request.balance_method.value.upper()]
        
        # Build taste vector (fill in defaults for missing axes)
        from datetime import datetime
        
        taste_axes_dict = {}
        for axis_req in request.taste_profile:
            axis = TasteAxis[axis_req.axis.value.upper()]
            taste_axes_dict[axis] = TasteAxisValue(
                axis=axis,
                preference_score=axis_req.preference_score,
                tolerance_min=axis_req.tolerance_min,
                tolerance_max=axis_req.tolerance_max
            )
        
        # Fill in any missing axes with neutral defaults (preference_score=5)
        taste_axes_list = []
        for axis in TasteAxis:
            if axis in taste_axes_dict:
                taste_axes_list.append(taste_axes_dict[axis])
            else:
                taste_axes_list.append(TasteAxisValue(
                    axis=axis,
                    preference_score=5,  # Neutral
                    tolerance_min=3,
                    tolerance_max=7
                ))
        
        taste_vector = TasteVector(
            axes=taste_axes_list,
            calibration_timestamp=datetime.utcnow()
        )
        
        # Build recipe object (minimal for validation)
        from core.schemas.recipe import IngredientWithAmount, RecipeStep
        
        ingredients = [
            IngredientWithAmount(
                ingredient=ing.name,
                amount=f"{ing.quantity} {ing.unit}",
                preparation=None
            )
            for ing in request.ingredients
        ]
        
        steps = [
            RecipeStep(
                step_number=step.step_number,
                instruction=step.instruction,
                timing=f"{step.timing_minutes} minutes" if step.timing_minutes else None
            )
            for step in request.steps
        ]
        
        recipe = Recipe(
            recipe_id="temp_validation",
            name=request.recipe_name,
            cuisine_anchor=cuisine_anchor,
            balance_method=balance_method,
            target_taste_vector=taste_vector,
            ingredients=ingredients,
            steps=steps
        )
        
        # Validate
        fusion_secondary = None
        if request.fusion_secondary:
            fusion_secondary = CuisineAnchor[request.fusion_secondary.value.upper()]
        
        is_valid, violations = engine.validate_recipe(recipe, fusion_secondary)
        
        # Convert violations to response format
        violation_responses = [
            ViolationResponse(
                cuisine=v.cuisine,
                tenet_id=v.tenet_id,
                violation_type=v.violation_type,
                description=v.description,
                severity=SeverityEnum.hard if v.severity == FailureSeverity.HARD else SeverityEnum.soft,
                alternative=v.alternative,
                explanation=v.explanation
            )
            for v in violations
        ]
        
        # Count severity types
        hard_count = sum(1 for v in violations if v.severity == FailureSeverity.HARD)
        soft_count = len(violations) - hard_count
        
        # Generate recommendations
        recommendations = []
        if hard_count > 0:
            recommendations.append(f"Recipe has {hard_count} hard violation(s) that must be fixed")
        if soft_count > 0:
            recommendations.append(f"Recipe has {soft_count} soft violation(s) - consider addressing for authenticity")
        if is_valid:
            recommendations.append(f"Recipe passes {request.cuisine.value} canon validation")
        
        return ValidationResponse(
            recipe_name=request.recipe_name,
            cuisine=request.cuisine.value,
            is_valid=is_valid,
            validation_passed=is_valid,
            violations=violation_responses,
            hard_violations_count=hard_count,
            soft_violations_count=soft_count,
            recommendations=recommendations
        )
        
    except KeyError as e:
        raise HTTPException(status_code=400, detail=f"Invalid enum value: {str(e)}")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Validation failed: {str(e)}")


@router.post("/resolve-conflict", response_model=ConflictResolutionResponse)
async def resolve_conflict(request: ConflictResolutionRequest):
    """
    Resolve conflict between user preference and canon.
    
    Hierarchy: culinary_canon > technique_integrity > balance_method > taste_preference
    
    Returns resolution strategy and alternative paths.
    """
    try:
        # Load tenet
        from core.schemas.recipe import IngredientWithAmount, RecipeStep
        
        cuisine_anchor = CuisineAnchor[request.cuisine.value.upper()]
        tenets = engine.load_canon(cuisine_anchor)
        
        violated_tenet = None
        for tenet in tenets:
            if tenet.tenet_id == request.violated_tenet_id:
                violated_tenet = tenet
                break
        
        if not violated_tenet:
            raise HTTPException(
                status_code=404,
                detail=f"Tenet '{request.violated_tenet_id}' not found for {request.cuisine.value} cuisine"
            )
        
        # Build minimal recipe for conflict resolution
        from core.schemas.recipe import Recipe
        
        # Build user preference taste vector (fill all axes with the requested one prominent)
        from datetime import datetime
        
        axis = TasteAxis[request.user_preference_axis.value.upper()]
        
        # Fill all axes (required by TasteVector)
        taste_axes_list = []
        for taste_axis in TasteAxis:
            if taste_axis == axis:
                # User's preference for this axis
                taste_axes_list.append(TasteAxisValue(
                    axis=taste_axis,
                    preference_score=request.user_preference_score,
                    tolerance_min=max(0, request.user_preference_score - 2),
                    tolerance_max=min(10, request.user_preference_score + 2)
                ))
            else:
                # Neutral default for other axes
                taste_axes_list.append(TasteAxisValue(
                    axis=taste_axis,
                    preference_score=5,
                    tolerance_min=3,
                    tolerance_max=7
                ))
        
        user_preference = TasteVector(
            axes=taste_axes_list,
            calibration_timestamp=datetime.utcnow()
        )
        
        recipe = Recipe(
            recipe_id="temp_conflict_resolution",
            name=request.recipe_name,
            cuisine_anchor=cuisine_anchor,
            balance_method=BalanceMethod.SEQUENTIAL,  # Default
            target_taste_vector=user_preference,
            ingredients=[IngredientWithAmount(ingredient="temp", amount="1 unit")],  # Dummy for validation
            steps=[RecipeStep(step_number=1, instruction="temp")]  # Dummy for validation
        )
        
        # Resolve conflict
        resolution = engine.resolve_preference_conflict(
            recipe=recipe,
            user_preference=user_preference,
            violated_tenet=violated_tenet
        )
        
        # Determine if can proceed
        can_proceed = resolution.resolution_action != ResolutionAction.REJECT_AND_REFRAME
        
        return ConflictResolutionResponse(
            conflict_severity=resolution.conflict_severity.value,
            resolution_action=resolution.resolution_action.value,
            explanation=resolution.explanation,
            alternative_path=resolution.alternative_path,
            can_proceed=can_proceed
        )
        
    except KeyError as e:
        raise HTTPException(status_code=400, detail=f"Invalid enum value: {str(e)}")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Conflict resolution failed: {str(e)}")


@router.get("/tenets/{cuisine}", response_model=List[CuisineTenetResponse])
async def get_cuisine_tenets(cuisine: CuisineEnum):
    """
    Get all canon tenets for a specific cuisine.
    
    Returns foundational rules, enforcement levels, and examples.
    """
    try:
        cuisine_anchor = CuisineAnchor[cuisine.value.upper()]
        tenets = engine.load_canon(cuisine_anchor)
        
        return [
            CuisineTenetResponse(
                tenet_id=tenet.tenet_id,
                cuisine=tenet.cuisine_anchor.value,
                description=tenet.description,
                enforcement_level=tenet.enforcement_level,
                required=tenet.required,
                violation_consequence=tenet.violation_consequence,
                examples=tenet.examples
            )
            for tenet in tenets
        ]
        
    except KeyError:
        raise HTTPException(
            status_code=404,
            detail=f"Cuisine '{cuisine.value}' not found"
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to load tenets: {str(e)}")


@router.get("/cuisines")
async def get_available_cuisines():
    """
    Get list of all supported cuisines with their balance methods.
    """
    from core.canon.tenets import get_balance_method
    
    cuisines = {}
    for cuisine in CuisineAnchor:
        balance = get_balance_method(cuisine)
        cuisines[cuisine.value] = {
            "cuisine": cuisine.value,
            "balance_method": balance.value,
            "description": _get_cuisine_description(cuisine)
        }
    
    return {
        "cuisines": cuisines,
        "total_count": len(cuisines)
    }


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Engine health check"""
    return HealthResponse(
        status="operational",
        loaded_cuisines=len(engine.loaded_cuisines),
        available_cuisines=[c.value for c in CuisineAnchor]
    )


# ============================================================================
# HELPERS
# ============================================================================

def _get_cuisine_description(cuisine: CuisineAnchor) -> str:
    """Get brief description of cuisine approach"""
    descriptions = {
        CuisineAnchor.FRENCH: "Sequential balance through sauce and technique",
        CuisineAnchor.ITALIAN: "Ingredient truth with minimal components",
        CuisineAnchor.CHINESE: "Dynamic balance through wok hei and timing",
        CuisineAnchor.MEXICAN: "Layered process building depth",
        CuisineAnchor.THAI: "Simultaneous balance of sweet, sour, salty, spicy",
        CuisineAnchor.TURKISH: "Distributed balance across meze courses",
        CuisineAnchor.GREEK: "Sequential balance with olive oil foundation"
    }
    return descriptions.get(cuisine, "Culinary tradition")
