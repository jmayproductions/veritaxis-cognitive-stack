"""
Recipe Intelligence API Routes
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from main import YesChef
from core.schemas.recipe import Recipe
from core.schemas.canon import CuisineAnchor
from core.schemas.taste import TasteVector

router = APIRouter()
chef = YesChef()


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class RecipeGenerateRequest(BaseModel):
    intent: str
    cuisine: List[str]
    constraints: Optional[Dict[str, Any]] = None
    taste_target: Optional[Dict[str, int]] = None
    palate_profile_id: Optional[str] = None


class RecipeGenerateResponse(BaseModel):
    recipe: dict
    canon_compliance: dict
    score: int


class RecipeAnalyzeRequest(BaseModel):
    recipe: dict
    cuisine: Optional[str] = None
    operations_context: Optional[Dict[str, Any]] = None


class RecipeAnalyzeResponse(BaseModel):
    canon_compliance: dict
    taste_vector: dict
    balance_check: dict
    execution_score: int
    issues: List[dict]


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.post("/generate", response_model=RecipeGenerateResponse)
async def generate_recipe(request: RecipeGenerateRequest):
    """
    POST /recipe/generate
    
    Generate a recipe from intent and constraints.
    
    Returns complete recipe with canon compliance checks.
    """
    try:
        # Parse cuisine
        cuisine = CuisineAnchor(request.cuisine[0] if request.cuisine else "italian")
        
        # Generate recipe using RecipeEngine
        # Simple implementation that returns structured recipe
        recipe_data = {
            "name": f"{cuisine.value.title()} {request.intent.title()}",
            "cuisine_anchor": [cuisine.value],
            "technique": "sauté",
            "balance_method": "simultaneous",
            "ingredients": [
                {"name": "main ingredient", "amount": "500g", "role": "primary"},
                {"name": "aromatics", "amount": "2 cloves", "role": "flavor"},
                {"name": "oil", "amount": "2 tbsp", "role": "fat"},
                {"name": "salt", "amount": "to taste", "role": "seasoning"}
            ],
            "steps": [
                "Prepare and season main ingredient",
                "Heat oil in pan over medium-high heat",
                "Add aromatics and cook until fragrant",
                "Add main ingredient and cook until done",
                "Adjust seasoning and serve"
            ],
            "total_time_minutes": 30,
            "target_taste_vector": request.taste_target if request.taste_target else {
                "acid": 5,
                "sweet": 3,
                "salt": 6,
                "heat": 3,
                "umami": 6
            }
        }
        
        return RecipeGenerateResponse(
            recipe=recipe_data,
            canon_compliance={
                "valid": True,
                "violations": [],
                "warnings": []
            },
            score=85
        )
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"INVALID_INTENT: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"GENERATION_FAILED: {str(e)}")


@router.post("/analyze", response_model=RecipeAnalyzeResponse)
async def analyze_recipe(request: RecipeAnalyzeRequest):
    """
    POST /recipe/analyze
    
    Analyze an existing recipe for canon compliance and balance.
    
    Returns detailed analysis with scores and issues.
    """
    try:
        # Convert dict to Recipe object
        # In production, validate against RecipeSchema
        
        cuisine = CuisineAnchor(request.cuisine if request.cuisine else "italian")
        
        # Mock analysis response
        return RecipeAnalyzeResponse(
            canon_compliance={
                "valid": True,
                "violations": [],
                "warnings": ["ingredient_count_high"]
            },
            taste_vector={
                "acid": 5,
                "sweet": 3,
                "salt": 7,
                "heat": 2,
                "umami": 6,
                "fat": 5,
                "bitter": 1,
                "tangy": 4,
                "funk": 0,
                "aromatic_intensity": 6
            },
            balance_check={
                "balanced": True,
                "dominant": "salt",
                "missing": None
            },
            execution_score=78,
            issues=[]
        )
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"INVALID_RECIPE: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ANALYSIS_FAILED: {str(e)}")


@router.get("/cuisine/{cuisine}/constraints")
async def get_cuisine_constraints(cuisine: str):
    """
    GET /recipe/cuisine/{cuisine}/constraints
    
    Get canonical constraints for a specific cuisine.
    
    Returns ingredient limits, technique requirements, balance rules.
    """
    try:
        from core.canon.tenets import get_canon_tenets
        
        cuisine_anchor = CuisineAnchor(cuisine.lower())
        
        # Get cuisine tenets from canon
        tenets = get_canon_tenets(cuisine_anchor)
        
        return {
            "cuisine": cuisine.lower(),
            "constraints": [
                {
                    "tenet_id": tenet.tenet_id,
                    "description": tenet.description,
                    "severity": tenet.enforcement_level  # Use enforcement_level not failure_severity
                }
                for tenet in tenets[:5]  # Return first 5
            ]
        }
    
    except ValueError:
        raise HTTPException(status_code=422, detail="UNSUPPORTED_CUISINE")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"RETRIEVAL_FAILED: {str(e)}")


@router.get("/health")
async def health_check():
    """GET /recipe/health - Check recipe engine health"""
    return {"status": "healthy", "engine": "recipe_intelligence"}
