"""
Fix My Dish API Routes
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict

from main import YesChef
from core.schemas.canon import CuisineAnchor

router = APIRouter()
chef = YesChef()


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class FixDiagnoseRequest(BaseModel):
    dish_name: str
    symptoms: List[str]
    cuisine: str
    technique: Optional[str] = None
    available_ingredients: Optional[List[str]] = None
    service_context: Optional[str] = "prep"  # prep | service | in_the_weeds


class FixDiagnoseResponse(BaseModel):
    diagnosis: dict
    primary_fix: dict
    secondary_fix: Optional[dict] = None
    forbidden_actions: List[str]
    explanation: str
    canon_rationale: Optional[str] = None


class FixValidateRequest(BaseModel):
    proposed_fix: str
    cuisine: str
    current_symptoms: List[str]


class FixValidateResponse(BaseModel):
    valid: bool
    confidence: float
    reasoning: str
    alternatives: List[str]


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.post("/diagnose", response_model=FixDiagnoseResponse)
async def diagnose_dish(request: FixDiagnoseRequest):
    """
    POST /fix/diagnose
    
    Diagnose a dish failure and provide surgical fix.
    
    Returns diagnosis with primary/secondary fixes and forbidden actions.
    """
    try:
        # Parse cuisine
        cuisine = CuisineAnchor(request.cuisine)
        
        # Normalize symptom names (remove "too_" prefix if present)
        normalized_symptoms = []
        for symptom in request.symptoms:
            # Map common variations to canonical names
            symptom_map = {
                "too_flat": "flat",
                "too_boring": "boring",
                "too_dry": "dry",
                "too_mushy": "mushy",
                "too_wet": "wet",
                "wet": "wet",  # Not in valid list, needs mapping
                "bland": "flat",  # Bland maps to flat
                "tough": "overcooked",  # Tough maps to overcooked
            }
            normalized = symptom_map.get(symptom, symptom)
            normalized_symptoms.append(normalized)
        
        # Diagnose using Fix My Dish engine
        result = chef.diagnose_dish(
            symptoms=normalized_symptoms,
            cuisine=cuisine,
            cooking_method=None
        )
        
        return FixDiagnoseResponse(
            diagnosis={
                "failure_type": result.diagnosis.failure_type,
                "cause": result.diagnosis.root_cause,
                "tier": result.diagnosis.failure_layer
            },
            primary_fix={
                "action": result.primary_fix.action_type,
                "specifics": ", ".join(result.primary_fix.specific_options) if result.primary_fix.specific_options else result.primary_fix.target,
                "dosage": result.primary_fix.dosage if result.primary_fix.dosage else "moderate",
                "urgency": result.primary_fix.urgency
            },
            secondary_fix=None,
            forbidden_actions=result.forbidden_actions,
            explanation=result.explanation,
            canon_rationale=result.canon_rationale
        )
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"INVALID_DISH_SCHEMA: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DIAGNOSIS_FAILED: {str(e)}")


@router.post("/validate-fix", response_model=FixValidateResponse)
async def validate_fix(request: FixValidateRequest):
    """
    POST /fix/validate-fix
    
    Validate a proposed fix before application.
    
    Returns validation result with confidence and reasoning.
    """
    try:
        cuisine = CuisineAnchor(request.cuisine)
        
        # Validate fix
        result = chef.validate_fix(
            fix_action=request.proposed_fix,
            cuisine=cuisine
        )
        
        return FixValidateResponse(
            valid=result["valid"],
            confidence=result.get("confidence", 0.8),
            reasoning=result.get("reasoning", "Fix aligns with culinary canon"),
            alternatives=result.get("alternatives", [])
        )
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"INVALID_FIX: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"VALIDATION_FAILED: {str(e)}")


@router.get("/symptoms")
async def list_symptoms():
    """
    GET /fix/symptoms
    
    List all recognizable dish failure symptoms.
    
    Returns categorized symptoms for UI dropdowns.
    """
    return {
        "symptoms": {
            "balance": [
                "too_flat",
                "too_heavy",
                "too_sharp",
                "muddy"
            ],
            "texture": [
                "too_dry",
                "too_wet",
                "mushy",
                "tough"
            ],
            "seasoning": [
                "too_salty",
                "not_salty_enough",
                "bland",
                "overseasoned"
            ],
            "aroma": [
                "no_aroma",
                "burnt_smell",
                "off_aroma"
            ]
        }
    }


@router.get("/health")
async def health_check():
    """GET /fix/health - Check fix engine health"""
    return {"status": "healthy", "engine": "fix_my_dish"}
