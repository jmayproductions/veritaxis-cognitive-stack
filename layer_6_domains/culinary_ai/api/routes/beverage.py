"""
Beverage Pairing API Routes
Endpoints for beverage intelligence and pairing recommendations
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))

from engines.beverage_pairing_engine import (
    BeveragePairingEngine,
    DishConcept, TasteProfile, CulinaryCulture,
    ServiceTiming, PairingDriver
)


router = APIRouter()
engine = BeveragePairingEngine()


# Request/Response Models
class ServiceTimingEnum(str, Enum):
    """Service timing options"""
    aperitif = "aperitif"
    first_round = "first_round"
    mid_meal = "mid_meal"
    late_meal = "late_meal"
    digestif = "digestif"


class CulturalContextEnum(str, Enum):
    """Cultural context options"""
    mediterranean = "mediterranean"
    east_asian = "east_asian"
    latin = "latin"
    middle_eastern = "middle_eastern"
    american_bar = "american_bar"
    european_fine = "european_fine"


class TasteProfileRequest(BaseModel):
    """Taste profile for dish"""
    salty: int = Field(..., ge=0, le=3, description="Salty level (0-3)")
    fatty: int = Field(..., ge=0, le=3, description="Fatty level (0-3)")
    acidic: int = Field(..., ge=0, le=3, description="Acidic level (0-3)")
    spicy: int = Field(..., ge=0, le=3, description="Spicy level (0-3)")
    umami: int = Field(..., ge=0, le=3, description="Umami level (0-3)")
    bitter: int = Field(..., ge=0, le=3, description="Bitter level (0-3)")
    sweet: int = Field(..., ge=0, le=3, description="Sweet level (0-3)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "salty": 2,
                "fatty": 2,
                "acidic": 1,
                "spicy": 0,
                "umami": 2,
                "bitter": 0,
                "sweet": 0
            }
        }


class DishRequest(BaseModel):
    """Dish for pairing"""
    name: str = Field(..., description="Dish name")
    taste_profile: TasteProfileRequest
    temperature: str = Field(..., description="Serving temp: hot/cold/room_temp")
    texture: str = Field(..., description="Texture: crispy/creamy/chewy/etc")
    cultural_context: Optional[CulturalContextEnum] = Field(None, description="Cultural context")
    course_position: str = Field("appetizer", description="Course: appetizer/main/dessert")
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Grilled Salmon",
                "taste_profile": {
                    "salty": 2,
                    "fatty": 3,
                    "acidic": 1,
                    "spicy": 0,
                    "umami": 2,
                    "bitter": 0,
                    "sweet": 0
                },
                "temperature": "hot",
                "texture": "crispy",
                "course_position": "main"
            }
        }


class PairingRequest(BaseModel):
    """Complete pairing request"""
    dish: DishRequest
    timing: ServiceTimingEnum = Field(ServiceTimingEnum.first_round, description="Service timing")
    max_recommendations: int = Field(3, ge=1, le=10, description="Max recommendations")
    
    class Config:
        json_schema_extra = {
            "example": {
                "dish": {
                    "name": "Grilled Salmon",
                    "taste_profile": {
                        "salty": 2,
                        "fatty": 3,
                        "acidic": 1,
                        "spicy": 0,
                        "umami": 2,
                        "bitter": 0,
                        "sweet": 0
                    },
                    "temperature": "hot",
                    "texture": "crispy"
                },
                "timing": "first_round",
                "max_recommendations": 3
            }
        }


class MenuPairingRequest(BaseModel):
    """Multiple dishes for menu pairing"""
    dishes: List[DishRequest] = Field(..., min_length=1, description="List of dishes")
    timing: ServiceTimingEnum = Field(ServiceTimingEnum.first_round, description="Service timing")
    
    class Config:
        json_schema_extra = {
            "example": {
                "dishes": [
                    {
                        "name": "Oysters",
                        "taste_profile": {
                            "salty": 3,
                            "fatty": 1,
                            "acidic": 2,
                            "spicy": 0,
                            "umami": 3,
                            "bitter": 0,
                            "sweet": 0
                        },
                        "temperature": "cold",
                        "texture": "slippery"
                    }
                ]
            }
        }


class BeverageRecommendation(BaseModel):
    """Single beverage recommendation"""
    name: str
    category: str
    abv_level: str
    reasoning: str
    timing: str
    upsell_potential: str
    carbonation: bool
    sweetness: int
    acidity: int
    body: str
    temperature: str


class PairingResponse(BaseModel):
    """Pairing response with recommendations"""
    dish_name: str
    primary_pairing: BeverageRecommendation
    alternatives: List[BeverageRecommendation]
    low_abv_option: Optional[BeverageRecommendation] = None
    non_alcoholic_option: Optional[BeverageRecommendation] = None
    order_flow_notes: List[str]


class MenuPairingResponse(BaseModel):
    """Menu-level pairing response"""
    menu_size: int
    pairings: List[PairingResponse]
    beverage_program_summary: Optional[str] = None


# Endpoints

@router.post("/pair", response_model=PairingResponse)
async def pair_beverage(request: PairingRequest):
    """
    Generate beverage pairing for a single dish
    
    Returns primary pairing, alternatives, low-ABV, and non-alcoholic options.
    """
    try:
        # Convert request to engine format
        taste_profile = TasteProfile(
            salty=request.dish.taste_profile.salty,
            fatty=request.dish.taste_profile.fatty,
            acidic=request.dish.taste_profile.acidic,
            spicy=request.dish.taste_profile.spicy,
            umami=request.dish.taste_profile.umami,
            bitter=request.dish.taste_profile.bitter,
            sweet=request.dish.taste_profile.sweet
        )
        
        # Convert cultural context if provided
        cultural_context = None
        if request.dish.cultural_context:
            cultural_context = CulinaryCulture[request.dish.cultural_context.value.upper()]
        
        dish_concept = DishConcept(
            name=request.dish.name,
            taste_profile=taste_profile,
            temperature=request.dish.temperature,
            texture=request.dish.texture,
            cultural_context=cultural_context,
            course_position=request.dish.course_position
        )
        
        # Convert timing
        timing = ServiceTiming[request.timing.value.upper()]
        
        # Generate pairing
        pairing_strategy = engine.generate_pairing(
            dish=dish_concept,
            timing=timing
        )
        
        # Convert to response format
        def rec_to_model(rec) -> BeverageRecommendation:
            return BeverageRecommendation(
                name=rec.name,
                category=rec.category.value,
                abv_level=rec.abv_level.value,
                reasoning=rec.reasoning,
                timing=rec.timing.value,
                upsell_potential=rec.upsell_potential,
                carbonation=rec.characteristics.carbonation,
                sweetness=rec.characteristics.sweetness,
                acidity=rec.characteristics.acidity,
                body=rec.characteristics.body,
                temperature=rec.characteristics.temperature
            )
        
        return PairingResponse(
            dish_name=request.dish.name,
            primary_pairing=rec_to_model(pairing_strategy.primary_pairing),
            alternatives=[rec_to_model(alt) for alt in pairing_strategy.alternatives],
            low_abv_option=rec_to_model(pairing_strategy.low_abv_option) if pairing_strategy.low_abv_option else None,
            non_alcoholic_option=rec_to_model(pairing_strategy.non_alcoholic_option) if pairing_strategy.non_alcoholic_option else None,
            order_flow_notes=pairing_strategy.order_flow_notes
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Pairing generation failed: {str(e)}")


@router.post("/pair/menu", response_model=MenuPairingResponse)
async def pair_menu(request: MenuPairingRequest):
    """
    Generate beverage pairings for an entire menu
    
    Returns pairing recommendations for each dish plus program-level insights.
    """
    try:
        pairings = []
        
        # Convert timing
        timing = ServiceTiming[request.timing.value.upper()]
        
        for dish_req in request.dishes:
            # Convert to taste profile
            taste_profile = TasteProfile(
                salty=dish_req.taste_profile.salty,
                fatty=dish_req.taste_profile.fatty,
                acidic=dish_req.taste_profile.acidic,
                spicy=dish_req.taste_profile.spicy,
                umami=dish_req.taste_profile.umami,
                bitter=dish_req.taste_profile.bitter,
                sweet=dish_req.taste_profile.sweet
            )
            
            # Convert cultural context if provided
            cultural_context = None
            if dish_req.cultural_context:
                cultural_context = CulinaryCulture[dish_req.cultural_context.value.upper()]
            
            dish_concept = DishConcept(
                name=dish_req.name,
                taste_profile=taste_profile,
                temperature=dish_req.temperature,
                texture=dish_req.texture,
                cultural_context=cultural_context,
                course_position=dish_req.course_position
            )
            
            # Generate pairing
            pairing_strategy = engine.generate_pairing(
                dish=dish_concept,
                timing=timing
            )
            
            # Convert to response
            def rec_to_model(rec) -> BeverageRecommendation:
                return BeverageRecommendation(
                    name=rec.name,
                    category=rec.category.value,
                    abv_level=rec.abv_level.value,
                    reasoning=rec.reasoning,
                    timing=rec.timing.value,
                    upsell_potential=rec.upsell_potential,
                    carbonation=rec.characteristics.carbonation,
                    sweetness=rec.characteristics.sweetness,
                    acidity=rec.characteristics.acidity,
                    body=rec.characteristics.body,
                    temperature=rec.characteristics.temperature
                )
            
            pairings.append(PairingResponse(
                dish_name=dish_req.name,
                primary_pairing=rec_to_model(pairing_strategy.primary_pairing),
                alternatives=[rec_to_model(alt) for alt in pairing_strategy.alternatives],
                low_abv_option=rec_to_model(pairing_strategy.low_abv_option) if pairing_strategy.low_abv_option else None,
                non_alcoholic_option=rec_to_model(pairing_strategy.non_alcoholic_option) if pairing_strategy.non_alcoholic_option else None,
                order_flow_notes=pairing_strategy.order_flow_notes
            ))
        
        # Generate program summary
        categories = set()
        for pairing_resp in pairings:
            categories.add(pairing_resp.primary_pairing.category)
            for alt in pairing_resp.alternatives:
                categories.add(alt.category)
        
        program_summary = f"Beverage program spans {len(categories)} categories: {', '.join(sorted(categories))}"
        
        return MenuPairingResponse(
            menu_size=len(request.dishes),
            pairings=pairings,
            beverage_program_summary=program_summary
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Menu pairing failed: {str(e)}")


@router.get("/categories")
async def get_beverage_categories():
    """
    Get available beverage categories and timing options
    
    Returns list of options the engine can use.
    """
    return {
        "categories": [
            "beer",
            "sparkling_wine",
            "still_wine",
            "fortified_wine",
            "cocktail",
            "spirit_highball",
            "non_alcoholic",
            "coffee",
            "tea"
        ],
        "timing_options": [
            "aperitif",
            "first_round",
            "mid_meal",
            "late_meal",
            "digestif"
        ],
        "cultural_contexts": [
            "mediterranean",
            "east_asian",
            "latin",
            "middle_eastern",
            "american_bar",
            "european_fine"
        ]
    }


@router.get("/health")
async def beverage_health():
    """Beverage engine health check"""
    return {
        "status": "operational",
        "engine": "BeveragePairingEngine",
        "features": [
            "Single dish pairing",
            "Menu-level pairing",
            "Revenue impact analysis",
            "Seasonal adaptation",
            "Service style optimization"
        ]
    }
