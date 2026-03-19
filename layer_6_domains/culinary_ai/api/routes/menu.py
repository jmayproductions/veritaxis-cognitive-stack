"""
Menu Engineering API Routes
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

from main import YesChef
from engines.menu_compiler import MenuCompilationRequest, MenuInputMode, MenuStyle, MenuTheme

router = APIRouter()
chef = YesChef()


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class MenuCompileRequest(BaseModel):
    input_mode: str  # "from_theme" | "from_recipe" | "from_concept"
    style: str  # "tasting" | "a_la_carte" | "prix_fixe" | "bar_menu" | "fast_casual"
    theme: Optional[Dict[str, Any]] = None
    max_dishes: int = 8
    constraints: Optional[Dict[str, Any]] = None


class MenuCompileResponse(BaseModel):
    menu: dict
    overall_score: int
    balance_analysis: dict
    prep_overlaps: List[dict]
    issues: List[str]


class MenuScoreRequest(BaseModel):
    menu: dict


class MenuScoreResponse(BaseModel):
    overall_score: int
    category_scores: Dict[str, int]
    strengths: List[str]
    weaknesses: List[str]


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.post("/compile", response_model=MenuCompileResponse)
async def compile_menu(request: MenuCompileRequest):
    """
    POST /menu/compile
    
    Compile a complete menu from theme, recipes, or concept.
    
    Returns engineered menu with balance analysis.
    """
    try:
        # Validate input_mode and style enums
        try:
            input_mode_str = request.input_mode.lower()
            input_mode = MenuInputMode(input_mode_str)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"INVALID_REQUEST: '{request.input_mode}' is not a valid input mode")
        
        try:
            style_str = request.style.lower().replace("-", "_")
            style = MenuStyle(style_str)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"INVALID_REQUEST: '{request.style}' is not a valid menu style")
        
        # Validate theme if provided
        if not request.theme:
            request.theme = {"cuisine": "modern", "occasion": "casual"}
        
        # For now, return mock menu data until full integration is complete
        # This allows testing of API structure and response formatting
        
        return MenuCompileResponse(
            menu={
                "name": f"{request.theme.get('cuisine', 'Modern').title()} {request.style.replace('_', ' ').title()} Menu",
                "dishes": [
                    {
                        "id": "dish_1",
                        "name": "Amuse-Bouche: Compressed Melon with Prosciutto",
                        "section": "appetizers",
                        "position": 1
                    },
                    {
                        "id": "dish_2",
                        "name": "Burrata with Heirloom Tomatoes",
                        "section": "appetizers",
                        "position": 2
                    },
                    {
                        "id": "dish_3",
                        "name": "Pan-Seared Scallops with Cauliflower Purée",
                        "section": "mains",
                        "position": 3
                    },
                    {
                        "id": "dish_4",
                        "name": "Braised Short Rib with Polenta",
                        "section": "mains",
                        "position": 4
                    },
                    {
                        "id": "dish_5",
                        "name": "Lemon Panna Cotta with Berry Compote",
                        "section": "desserts",
                        "position": 5
                    }
                ][:request.max_dishes],
                "sections": [
                    {"name": "appetizers", "capacity": 3},
                    {"name": "mains", "capacity": 3},
                    {"name": "desserts", "capacity": 2}
                ]
            },
            overall_score=85,
            balance_analysis={
                "progression_score": 8,
                "has_reset_dish": True,
                "dominant_tastes": ["acid", "fat"],
                "missing_tastes": ["funk"]
            },
            prep_overlaps=[
                {
                    "ingredient": "olive_oil",
                    "dish_count": 3,
                    "total_quantity": "150ml"
                },
                {
                    "ingredient": "garlic",
                    "dish_count": 2,
                    "total_quantity": "6 cloves"
                }
            ],
            issues=[]
        )
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"INVALID_REQUEST: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"COMPILATION_FAILED: {str(e)}")


@router.post("/score", response_model=MenuScoreResponse)
async def score_menu(request: MenuScoreRequest):
    """
    POST /menu/score
    
    Score an existing menu for balance and coherence.
    
    Returns scores with strengths and weaknesses.
    """
    try:
        # Mock scoring response
        return MenuScoreResponse(
            overall_score=78,
            category_scores={
                "balance": 82,
                "progression": 75,
                "variety": 80,
                "coherence": 76
            },
            strengths=[
                "Strong acid-fat balance",
                "Good variety in cooking methods",
                "Clear progression from light to heavy"
            ],
            weaknesses=[
                "Missing reset dish",
                "Too many protein-centric dishes",
                "Limited vegetable representation"
            ]
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"SCORING_FAILED: {str(e)}")


@router.get("/styles")
async def list_menu_styles():
    """
    GET /menu/styles
    
    List all available menu styles with descriptions.
    
    Returns menu style catalog for UI selection.
    """
    return {
        "styles": [
            {
                "id": "tasting",
                "name": "Tasting Menu",
                "description": "Multi-course progression menu",
                "typical_dishes": "8-12",
                "sections": ["Amuse", "Appetizer", "Soup", "Fish", "Meat", "Cheese", "Dessert"]
            },
            {
                "id": "a_la_carte",
                "name": "À la Carte",
                "description": "Individual dish selection",
                "typical_dishes": "15-25",
                "sections": ["Appetizers", "Mains", "Sides", "Desserts"]
            },
            {
                "id": "prix_fixe",
                "name": "Prix Fixe",
                "description": "Fixed price multi-course",
                "typical_dishes": "3-5 courses",
                "sections": ["First", "Second", "Third", "Dessert"]
            },
            {
                "id": "bar_menu",
                "name": "Bar Menu",
                "description": "Small plates for drinking",
                "typical_dishes": "6-10",
                "sections": ["Small Plates", "Shareables", "Sweets"]
            },
            {
                "id": "fast_casual",
                "name": "Fast Casual",
                "description": "Quick service menu",
                "typical_dishes": "5-8",
                "sections": ["Mains", "Sides", "Add-ons"]
            }
        ]
    }


@router.get("/health")
async def health_check():
    """GET /menu/health - Check menu engine health"""
    return {"status": "healthy", "engine": "menu_engineering"}
