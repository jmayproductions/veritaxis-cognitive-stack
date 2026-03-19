"""
Chef Intelligence API Routes
Endpoints for chef training and culinary fundamentals
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))

from engines.chef_intelligence_engine import (
    ChefIntelligenceEngine,
    MiseEnPlace, HeatControl, HeatState, SeasoningStrategy, SeasoningPhase,
    Ingredient, IngredientRole, FreshnessLevel,
    FatStrategy, FatClass, AcidStrategy,
    CookingMethodSelection, TasteCalibration
)


router = APIRouter()
engine = ChefIntelligenceEngine()


# Request/Response Models
class MiseEnPlaceRequest(BaseModel):
    """Mise en place validation request
    
    All items should be prepared and positioned before applying heat.
    """
    ingredients_measured: bool = Field(..., description="Ingredients measured to required amounts")
    ingredients_positioned: bool = Field(..., description="Ingredients positioned in order of use")
    tools_ready: bool = Field(..., description="All cooking tools cleaned and ready")
    workspace_clear: bool = Field(..., description="Workspace organized and trash accessible")
    
    class Config:
        json_schema_extra = {
            "example": {
                "ingredients_measured": True,
                "ingredients_positioned": True,
                "tools_ready": True,
                "workspace_clear": False
            }
        }


class HeatControlRequest(BaseModel):
    """Heat control validation request
    
    Heat management is fundamental to cooking success.
    """
    pan_preheated: bool = Field(..., description="Pan preheated before adding food")
    heat_matches_food: bool = Field(..., description="Heat level matches food moisture/composition")
    moisture_content_considered: bool = Field(..., description="Moisture content factored into heat level")
    
    class Config:
        json_schema_extra = {
            "example": {
                "pan_preheated": True,
                "heat_matches_food": True,
                "moisture_content_considered": True
            }
        }


class SeasoningStrategyRequest(BaseModel):
    """Seasoning strategy validation request
    
    Professional cooks season repeatedly throughout cooking for better flavor integration.
    """
    phases: List[str] = Field(..., description="Seasoning phases (initial/mid_cook/finish). Recommended: at least 2 phases for layering")
    tasted_repeatedly: bool = Field(..., description="Food tasted repeatedly throughout cooking")
    
    class Config:
        json_schema_extra = {
            "example": {
                "phases": ["initial", "mid_cook", "finish"],
                "tasted_repeatedly": True
            }
        }


class KitchenFundamentalsRequest(BaseModel):
    """Complete kitchen fundamentals validation request"""
    mise: MiseEnPlaceRequest
    heat: HeatControlRequest
    seasoning: SeasoningStrategyRequest
    
    class Config:
        json_schema_extra = {
            "example": {
                "mise": {
                    "ingredients_measured": True,
                    "ingredients_positioned": True,
                    "tools_ready": True,
                    "workspace_clear": True
                },
                "heat": {
                    "pan_preheated": True,
                    "heat_matches_food": True,
                    "moisture_content_considered": True
                },
                "seasoning": {
                    "phases": ["initial", "mid_cook", "finish"],
                    "tasted_repeatedly": True
                }
            }
        }


class IngredientRequest(BaseModel):
    """Ingredient evaluation request"""
    name: str
    roles: List[str] = Field(..., description="Ingredient roles: structure/fat/acid/sweetness/aroma/umami/texture/finish")
    freshness: str = Field(..., description="Freshness level: peak/good/acceptable/compromised/reject")
    seasonal: bool
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Heirloom Tomato",
                "roles": ["acid", "sweetness", "aroma"],
                "freshness": "peak",
                "seasonal": True
            }
        }


class FatStrategyRequest(BaseModel):
    """Fat usage validation request"""
    fat_type: str = Field(..., description="Fat type: butter/olive_oil/animal_fat/neutral_oil")
    cooking_temperature: str = Field(..., description="Temperature: low/medium/high")
    
    class Config:
        json_schema_extra = {
            "example": {
                "fat_type": "butter",
                "cooking_temperature": "medium"
            }
        }


class AcidPlanningRequest(BaseModel):
    """Acid strategy planning request"""
    richness_level: str = Field(..., description="Dish richness: light/medium/heavy")
    cooking_time: str = Field(..., description="Cooking time: quick/medium/long")
    brightness_desired: bool = Field(..., description="Want bright finish?")
    
    class Config:
        json_schema_extra = {
            "example": {
                "richness_level": "heavy",
                "cooking_time": "long",
                "brightness_desired": False
            }
        }


class CookingMethodRequest(BaseModel):
    """Cooking method selection request"""
    ingredient_moisture: str = Field(..., description="Moisture content: low/medium/high")
    ingredient_structure: str = Field(..., description="Structure: delicate/tender/tough")
    desired_outcome: str = Field(..., description="Desired outcome: crisp/caramelized/tender/etc")
    
    class Config:
        json_schema_extra = {
            "example": {
                "ingredient_moisture": "medium",
                "ingredient_structure": "tender",
                "desired_outcome": "caramelized"
            }
        }


class PalateCalibrationRequest(BaseModel):
    """Palate proficiency assessment request"""
    can_taste_salt_levels: bool
    can_taste_acid_levels: bool
    can_taste_fat_levels: bool
    can_taste_sweetness_levels: bool
    can_detect_bitterness: bool
    tastes_repeatedly: bool
    
    class Config:
        json_schema_extra = {
            "example": {
                "can_taste_salt_levels": True,
                "can_taste_acid_levels": True,
                "can_taste_fat_levels": True,
                "can_taste_sweetness_levels": False,
                "can_detect_bitterness": True,
                "tastes_repeatedly": True
            }
        }


class KitchenFundamentalsResponse(BaseModel):
    """Kitchen fundamentals validation response"""
    fundamentals_solid: bool
    critical_issues: List[str]
    warnings: List[str]
    recommendations: List[str]


class IngredientEvaluationResponse(BaseModel):
    """Ingredient evaluation response"""
    usable: bool
    quality_level: str
    seasonal_advantage: bool
    roles_valid: bool
    recommendations: List[str]


class FatValidationResponse(BaseModel):
    """Fat usage validation response"""
    valid: bool
    issues: List[str]
    guidance: str


class AcidStrategyResponse(BaseModel):
    """Acid strategy response"""
    source: str
    timing: str
    amount: str
    expected_effect: str


class CookingMethodResponse(BaseModel):
    """Cooking method selection response"""
    recommended_method: str
    appropriate: bool
    reasoning: str
    alternatives: List[str]


class PalateAssessmentResponse(BaseModel):
    """Palate proficiency assessment response"""
    proficiency_score: float
    proficiency_level: str
    meets_minimum: bool
    message: str
    recommendations: List[str]


class KitchenSetupResponse(BaseModel):
    """Kitchen setup checklist response"""
    checklist: List[str]
    section_count: int


# Endpoints

@router.post("/fundamentals/validate", response_model=KitchenFundamentalsResponse)
async def validate_kitchen_fundamentals(request: KitchenFundamentalsRequest):
    """
    Validate kitchen fundamentals: mise en place, heat control, seasoning strategy
    
    Returns assessment with critical issues, warnings, and recommendations.
    """
    try:
        # Input validation
        if not request.seasoning.phases or len(request.seasoning.phases) == 0:
            raise ValueError("At least one seasoning phase must be specified")
        
        # Convert requests to engine format
        mise_obj = MiseEnPlace(
            ingredients_measured=request.mise.ingredients_measured,
            ingredients_positioned=request.mise.ingredients_positioned,
            tools_ready=request.mise.tools_ready,
            workspace_clear=request.mise.workspace_clear
        )
        
        heat_obj = HeatControl(
            current_state=HeatState.ACTIVE_COOK,  # Assume active cooking
            pan_preheated=request.heat.pan_preheated,
            moisture_content_considered=request.heat.moisture_content_considered,
            heat_matches_food=request.heat.heat_matches_food
        )
        
        # Convert seasoning phases
        phase_mapping = {
            "initial": SeasoningPhase.INITIAL,
            "mid_cook": SeasoningPhase.MID_COOK,
            "finish": SeasoningPhase.FINISH
        }
        phases = [phase_mapping.get(p.lower(), SeasoningPhase.INITIAL) for p in request.seasoning.phases]
        
        seasoning_obj = SeasoningStrategy(
            phases_used=phases,
            salt_timing=[],  # Not required for basic validation
            pepper_timing=[],  # Not required for basic validation
            tasted_repeatedly=request.seasoning.tasted_repeatedly
        )
        
        # Validate
        report = engine.validate_kitchen_fundamentals(mise_obj, heat_obj, seasoning_obj)
        
        return KitchenFundamentalsResponse(
            fundamentals_solid=report["fundamentals_solid"],
            critical_issues=report["critical_issues"],
            warnings=report["warnings"],
            recommendations=report["recommendations"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Validation failed: {str(e)}")


@router.post("/ingredient/evaluate", response_model=IngredientEvaluationResponse)
async def evaluate_ingredient(request: IngredientRequest):
    """
    Evaluate ingredient quality and usability
    
    Returns assessment with quality level, seasonal advantage, and recommendations.
    """
    try:
        # Input validation
        if not request.name or not request.name.strip():
            raise ValueError("Ingredient name is required")
        if not request.roles or len(request.roles) == 0:
            raise ValueError("At least one ingredient role must be specified")
        
        # Convert roles
        role_mapping = {
            "structure": IngredientRole.STRUCTURE,
            "fat": IngredientRole.FAT,
            "acid": IngredientRole.ACID,
            "sweetness": IngredientRole.SWEETNESS,
            "aroma": IngredientRole.AROMA,
            "umami": IngredientRole.UMAMI,
            "texture": IngredientRole.TEXTURE,
            "finish": IngredientRole.FINISH
        }
        roles = [role_mapping.get(r.lower(), IngredientRole.STRUCTURE) for r in request.roles]
        
        # Convert freshness
        freshness_mapping = {
            "peak": FreshnessLevel.PEAK,
            "good": FreshnessLevel.GOOD,
            "acceptable": FreshnessLevel.ACCEPTABLE,
            "compromised": FreshnessLevel.COMPROMISED,
            "reject": FreshnessLevel.REJECT
        }
        freshness = freshness_mapping.get(request.freshness.lower(), FreshnessLevel.GOOD)
        
        ingredient = Ingredient(
            name=request.name,
            roles=roles,
            freshness=freshness,
            seasonal=request.seasonal,
            preparation_required="whole"  # Default value
        )
        
        # Evaluate
        assessment = engine.evaluate_ingredient(ingredient)
        
        return IngredientEvaluationResponse(
            usable=assessment["usable"],
            quality_level=assessment["freshness"],
            seasonal_advantage=assessment["seasonal"],
            roles_valid=len(assessment["roles"]) > 0,
            recommendations=assessment["recommendations"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Evaluation failed: {str(e)}")


@router.post("/fat/validate", response_model=FatValidationResponse)
async def validate_fat_usage(request: FatStrategyRequest):
    """
    Validate fat usage for cooking temperature
    
    Returns validation with issues and guidance.
    """
    try:
        # Convert fat type
        fat_type_mapping = {
            "butter": FatClass.BUTTER,
            "olive_oil": FatClass.OLIVE_OIL,
            "animal_fat": FatClass.ANIMAL_FAT,
            "neutral_oil": FatClass.NEUTRAL_OIL
        }
        fat_type = fat_type_mapping.get(request.fat_type.lower(), FatClass.NEUTRAL_OIL)
        
        # Determine if temperature is appropriate
        temp = request.cooking_temperature.lower()
        temperature_appropriate = True
        purpose = f"{temp}_heat_cooking"
        
        if fat_type == FatClass.BUTTER and temp == "high":
            temperature_appropriate = False
            purpose = "high_heat_frying"  # Will trigger warning
        elif fat_type == FatClass.OLIVE_OIL and temp == "high":
            temperature_appropriate = False
            purpose = "high_heat_cooking"  # Will trigger warning
        
        fat_strategy = FatStrategy(
            fat_type=fat_type,
            purpose=purpose,
            temperature_appropriate=temperature_appropriate
        )
        
        # Validate
        validation = engine.validate_fat_usage(fat_strategy)
        
        return FatValidationResponse(
            valid=validation["valid"],
            issues=validation["issues"],
            guidance=validation["guidance"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Validation failed: {str(e)}")


@router.post("/acid/plan", response_model=AcidStrategyResponse)
async def plan_acid_strategy(request: AcidPlanningRequest):
    """
    Plan acid strategy for dish
    
    Returns acid source, timing, amount, and expected effect.
    """
    try:
        # Create dish profile
        dish_profile = {
            "richness": request.richness_level.lower(),
            "cooking_time": request.cooking_time.lower(),
            "desired_brightness": "high" if request.brightness_desired else "moderate"
        }
        
        # Plan strategy
        strategy = engine.plan_acid_strategy(dish_profile)
        
        return AcidStrategyResponse(
            source=strategy.acid_source,
            timing=strategy.timing,
            amount=strategy.amount,
            expected_effect=strategy.get_expected_effect()
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Planning failed: {str(e)}")


@router.post("/cooking-method/select", response_model=CookingMethodResponse)
async def select_cooking_method(request: CookingMethodRequest):
    """
    Select appropriate cooking method
    
    Returns recommended method with reasoning and alternatives.
    """
    try:
        # Create ingredient profile
        ingredient_profile = {
            "moisture": request.ingredient_moisture.lower(),
            "structure": request.ingredient_structure.lower()
        }
        
        # Select method
        selection = engine.select_cooking_method(ingredient_profile, request.desired_outcome.lower())
        
        # Check appropriateness
        is_appropriate, reasoning = selection.is_appropriate()
        
        # Get alternatives
        alternatives = []
        if is_appropriate:
            # If appropriate, suggest related methods
            all_methods = ["sauté", "roast", "braise", "steam", "grill", "poach", "deep_fry", "shallow_fry"]
            alternatives = [m for m in all_methods if m != selection.method.value][:3]
        
        return CookingMethodResponse(
            recommended_method=selection.method.value,
            appropriate=is_appropriate,
            reasoning=reasoning,
            alternatives=alternatives
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Selection failed: {str(e)}")


@router.post("/palate/assess", response_model=PalateAssessmentResponse)
async def assess_palate_proficiency(request: PalateCalibrationRequest):
    """
    Assess chef's palate proficiency
    
    Returns proficiency score, level, and training recommendations.
    """
    try:
        calibration = TasteCalibration(
            can_identify_salt_levels=request.can_taste_salt_levels,
            can_identify_acid_levels=request.can_taste_acid_levels,
            can_identify_fat_levels=request.can_taste_fat_levels,
            can_identify_sweetness_levels=request.can_taste_sweetness_levels,
            can_detect_bitterness=request.can_detect_bitterness,
            tastes_repeatedly=request.tastes_repeatedly
        )
        
        # Assess
        assessment = engine.assess_palate_proficiency(calibration)
        
        return PalateAssessmentResponse(
            proficiency_score=float(assessment["proficiency_score"].rstrip('%')) / 100,
            proficiency_level=assessment["level"],
            meets_minimum=assessment["meets_minimum"],
            message=assessment["message"],
            recommendations=assessment["training_recommendations"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Assessment failed: {str(e)}")


@router.get("/setup/checklist", response_model=KitchenSetupResponse)
async def get_kitchen_setup_checklist():
    """
    Get professional kitchen setup checklist
    
    Returns complete mise en place sequence.
    """
    try:
        checklist = engine.generate_kitchen_setup_checklist()
        
        return KitchenSetupResponse(
            checklist=checklist,
            section_count=4  # mise, heat, seasoning, professional
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Checklist generation failed: {str(e)}")


@router.get("/health")
async def chef_intelligence_health():
    """Chef intelligence engine health check"""
    try:
        return {
            "status": "operational",
            "engine": "ChefIntelligenceEngine",
            "features": [
                "Kitchen fundamentals validation",
                "Ingredient evaluation",
                "Fat usage validation",
                "Acid strategy planning",
                "Cooking method selection",
                "Palate proficiency assessment",
                "Professional checklists"
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")
