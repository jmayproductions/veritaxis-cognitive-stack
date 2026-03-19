"""
Kitchen Copilot API Routes
RESTful endpoints for natural language recipe search and culinary assistance
"""
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

from services.kitchen_copilot import KitchenCopilot
from services.recipe_search import (
    RecipeSearchService,
    SearchMode,
    SearchFilters,
    SkillLevel,
    DietaryRestriction
)
from engines.rag_engine import RAGEngine

# Create router
router = APIRouter(prefix="/api/v1/copilot", tags=["Kitchen Copilot"])

# Initialize services (singleton pattern)
_copilot = None
_search_service = None


def get_copilot() -> KitchenCopilot:
    """Get or create Kitchen Copilot instance"""
    global _copilot
    if _copilot is None:
        _copilot = KitchenCopilot()
    return _copilot


def get_search_service() -> RecipeSearchService:
    """Get or create Recipe Search Service instance"""
    global _search_service
    if _search_service is None:
        rag = RAGEngine()
        _search_service = RecipeSearchService(rag)
    return _search_service


# Request/Response Models
class CopilotQueryRequest(BaseModel):
    """Request model for copilot chat"""
    query: str = Field(..., description="Natural language question or query", min_length=3)
    user_context: Optional[Dict[str, Any]] = Field(
        None,
        description="User preferences (skill_level, dietary_restrictions, etc.)"
    )
    
    class Config:
        schema_extra = {
            "example": {
                "query": "What can I make with chicken and garlic in under 30 minutes?",
                "user_context": {
                    "skill_level": "beginner",
                    "dietary_restrictions": ["dairy_free"]
                }
            }
        }


class RecipeSearchRequest(BaseModel):
    """Request model for advanced recipe search"""
    query: str = Field(..., description="Search query", min_length=1)
    mode: str = Field("semantic", description="Search mode (semantic, ingredient, technique, cuisine, hybrid)")
    max_time_minutes: Optional[int] = Field(None, description="Maximum cooking time in minutes")
    skill_level: Optional[str] = Field(None, description="Skill level (beginner, intermediate, advanced, professional)")
    dietary_restrictions: List[str] = Field(default_factory=list, description="Dietary restrictions")
    cuisine_type: Optional[str] = Field(None, description="Cuisine type (e.g., italian, chinese)")
    max_results: int = Field(10, description="Maximum number of results", ge=1, le=50)
    
    class Config:
        schema_extra = {
            "example": {
                "query": "pasta recipes",
                "mode": "semantic",
                "max_time_minutes": 45,
                "skill_level": "intermediate",
                "dietary_restrictions": ["vegetarian"],
                "cuisine_type": "italian",
                "max_results": 10
            }
        }


class IngredientSearchRequest(BaseModel):
    """Request model for ingredient-based search"""
    ingredients: List[str] = Field(..., description="List of available ingredients", min_items=1)
    dietary_restrictions: List[str] = Field(default_factory=list)
    max_time_minutes: Optional[int] = None
    max_results: int = Field(10, ge=1, le=50)
    
    class Config:
        schema_extra = {
            "example": {
                "ingredients": ["chicken breast", "garlic", "olive oil", "lemon"],
                "dietary_restrictions": [],
                "max_time_minutes": 45,
                "max_results": 10
            }
        }


class CopilotResponse(BaseModel):
    """Response model for copilot queries"""
    answer: str
    recipes: List[Dict[str, Any]]
    suggestions: List[str]
    metadata: Dict[str, Any]


class RecipeSearchResponse(BaseModel):
    """Response model for recipe searches"""
    results: List[Dict[str, Any]]
    count: int
    query: str
    filters_applied: Dict[str, Any]


# API Endpoints

@router.post("/ask", response_model=CopilotResponse)
async def ask_copilot(request: CopilotQueryRequest):
    """
    Ask Kitchen Copilot anything - natural language interface
    
    Examples:
    - "What can I make with chicken and rice?"
    - "Show me easy Italian recipes under 30 minutes"
    - "How do I properly sear a steak?"
    - "I'm vegan and have 45 minutes, what should I cook?"
    """
    try:
        copilot = get_copilot()
        response = copilot.ask(request.query, request.user_context)
        return response.to_dict()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Copilot error: {str(e)}")


@router.post("/search/recipes", response_model=RecipeSearchResponse)
async def search_recipes(request: RecipeSearchRequest):
    """
    Advanced recipe search with filters
    
    Supports multiple search modes:
    - semantic: Natural language search
    - ingredient: Search by ingredients
    - technique: Search by cooking technique
    - cuisine: Search by cuisine type
    - hybrid: Combination of multiple signals
    """
    try:
        service = get_search_service()
        
        # Build filters
        filters = SearchFilters(
            max_time_minutes=request.max_time_minutes,
            skill_level=SkillLevel(request.skill_level) if request.skill_level else None,
            dietary_restrictions=[DietaryRestriction(d) for d in request.dietary_restrictions],
            cuisine_type=request.cuisine_type
        )
        
        # Perform search
        results = service.search_recipes(
            query=request.query,
            mode=SearchMode(request.mode),
            filters=filters,
            max_results=request.max_results
        )
        
        return {
            "results": [r.to_dict() for r in results],
            "count": len(results),
            "query": request.query,
            "filters_applied": {
                "mode": request.mode,
                "max_time_minutes": request.max_time_minutes,
                "skill_level": request.skill_level,
                "dietary_restrictions": request.dietary_restrictions,
                "cuisine_type": request.cuisine_type
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")


@router.post("/search/by-ingredients", response_model=RecipeSearchResponse)
async def search_by_ingredients(request: IngredientSearchRequest):
    """
    Find recipes using specific ingredients
    
    Perfect for "what's in my fridge" scenarios
    """
    try:
        service = get_search_service()
        
        # Build filters
        filters = SearchFilters(
            max_time_minutes=request.max_time_minutes,
            dietary_restrictions=[DietaryRestriction(d) for d in request.dietary_restrictions]
        )
        
        # Join ingredients into search query
        ingredient_query = ", ".join(request.ingredients)
        
        # Perform ingredient search
        results = service.search_recipes(
            query=ingredient_query,
            mode=SearchMode.INGREDIENT,
            filters=filters,
            max_results=request.max_results
        )
        
        return {
            "results": [r.to_dict() for r in results],
            "count": len(results),
            "query": ingredient_query,
            "filters_applied": {
                "ingredients": request.ingredients,
                "dietary_restrictions": request.dietary_restrictions,
                "max_time_minutes": request.max_time_minutes
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingredient search error: {str(e)}")


@router.get("/suggestions")
async def get_suggestions(
    context: str = Query(..., description="Current context (e.g., 'dinner', 'breakfast', 'quick meal')")
):
    """
    Get smart recipe suggestions based on context
    
    Examples:
    - /suggestions?context=quick weeknight dinner
    - /suggestions?context=impressive date night
    - /suggestions?context=meal prep sunday
    """
    try:
        copilot = get_copilot()
        query = f"Suggest recipes for {context}"
        response = copilot.ask(query)
        
        return {
            "context": context,
            "suggestions": response.recipes[:5],  # Top 5 suggestions
            "explanation": response.answer
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Suggestion error: {str(e)}")


@router.get("/techniques")
async def search_techniques(
    query: str = Query(..., description="Technique to search for"),
    max_results: int = Query(5, ge=1, le=20)
):
    """
    Search cooking techniques database
    
    Examples:
    - /techniques?query=how to braise
    - /techniques?query=knife skills
    - /techniques?query=emulsion
    """
    try:
        copilot = get_copilot()
        response = copilot.ask(f"How do I {query}?")
        
        return {
            "query": query,
            "explanation": response.answer,
            "related_recipes": response.recipes[:max_results]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Technique search error: {str(e)}")


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Kitchen Copilot API",
        "version": "1.0.0"
    }


# Example queries endpoint for documentation
@router.get("/examples")
async def get_example_queries():
    """Get example queries to help users get started"""
    return {
        "recipe_search": [
            "Find Italian pasta recipes under 30 minutes",
            "Show me vegan dinner ideas",
            "Quick breakfast recipes for busy mornings"
        ],
        "ingredient_based": [
            "What can I make with chicken, garlic, and tomatoes?",
            "I have leftover rice and vegetables",
            "Using ground beef and pasta"
        ],
        "techniques": [
            "How do I properly sear a steak?",
            "What's the best way to caramelize onions?",
            "How to make a roux"
        ],
        "meal_planning": [
            "Plan a week of dinners",
            "Give me 5 meal prep recipes",
            "Suggest meals for the next 3 days"
        ],
        "substitutions": [
            "What can I use instead of butter?",
            "Substitute for heavy cream",
            "I'm out of eggs, what can I use?"
        ]
    }
