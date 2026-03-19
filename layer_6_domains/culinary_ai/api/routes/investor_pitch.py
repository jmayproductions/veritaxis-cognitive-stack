"""
Investor Pitch API Routes
Endpoints for generating investment-ready presentations
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))

from engines.investor_pitch_engine import (
    InvestorPitchEngine, ConceptInputs, TargetAudience, PitchDeck
)
from engines.menu_scoring_engine import (
    DishConcept, MenuConcept, TasteVector, DishRole,
    CuisineAnchor, ServiceStyle, CostLevel
)


router = APIRouter()
engine = InvestorPitchEngine()


# Request/Response Models
class TargetAudienceEnum(str, Enum):
    """Target audience options"""
    seed = "seed"
    angel = "angel"
    strategic = "strategic_partner"
    landlord = "landlord"
    bank = "bank"


class DishForPitchRequest(BaseModel):
    """Dish for menu in pitch"""
    name: str
    role: str = Field(..., description="Dish role: anchor/margin/crowd/reset/signature/supporting")
    cuisine: str = Field(..., description="Cuisine anchor")
    acid: int = Field(0, ge=0, le=10)
    fat: int = Field(0, ge=0, le=10)
    heat: int = Field(0, ge=0, le=10)
    umami: int = Field(0, ge=0, le=10)
    technique: str
    cost_level: str = Field(..., description="Cost: low/medium/high")
    station: str
    prep_time: int = Field(..., ge=0, description="Prep time in minutes")
    service_time: int = Field(..., ge=0, description="Service time in seconds")
    canon_compliant: bool = True
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Charred Octopus",
                "role": "signature",
                "cuisine": "greek",
                "acid": 8,
                "fat": 4,
                "heat": 2,
                "umami": 7,
                "technique": "grill",
                "cost_level": "high",
                "station": "grill",
                "prep_time": 90,
                "service_time": 120
            }
        }


class MenuForPitchRequest(BaseModel):
    """Menu for pitch generation"""
    name: str
    service_style: str = Field(..., description="Service style: casual/fine_dining/fast_casual/etc")
    cuisine_identity: Optional[str] = None
    dishes: List[DishForPitchRequest]
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Mediterranean Fire",
                "service_style": "casual",
                "cuisine_identity": "Greek-Turkish",
                "dishes": [
                    {
                        "name": "Charred Octopus",
                        "role": "signature",
                        "cuisine": "greek",
                        "acid": 8,
                        "fat": 4,
                        "heat": 2,
                        "umami": 7,
                        "technique": "grill",
                        "cost_level": "high",
                        "station": "grill",
                        "prep_time": 90,
                        "service_time": 120
                    }
                ]
            }
        }


class PitchGenerationRequest(BaseModel):
    """Complete pitch generation request"""
    concept_name: str
    cuisine_anchor: str
    service_style: str
    menu: Optional[MenuForPitchRequest] = None
    seat_count: Optional[int] = 40
    avg_ticket: Optional[float] = 28.0
    city: Optional[str] = None
    target_audience: TargetAudienceEnum = TargetAudienceEnum.seed
    concept_thesis: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "concept_name": "Fire & Herb Mediterranean",
                "cuisine_anchor": "Greek-Turkish",
                "service_style": "Shareable casual",
                "seat_count": 50,
                "avg_ticket": 32.0,
                "city": "Austin, TX",
                "target_audience": "seed"
            }
        }


class SlideResponse(BaseModel):
    """Single pitch deck slide"""
    slide_number: int
    title: str
    content: List[str]
    speaker_notes: Optional[str] = None


class PitchDeckResponse(BaseModel):
    """Complete pitch deck response"""
    concept_name: str
    slides: List[SlideResponse]
    one_pager: Optional[str] = None
    validation_passed: bool
    validation_issues: List[str]


# Endpoints

@router.post("/generate", response_model=PitchDeckResponse)
async def generate_pitch_deck(request: PitchGenerationRequest):
    """
    Generate complete investor pitch deck from concept
    
    Returns 9-slide deck with validation assessment.
    Provide menu for more detailed scoring, or minimal concept for quick generation.
    """
    try:
        # Input validation
        if not request.concept_name or not request.concept_name.strip():
            raise ValueError("Concept name is required")
        if not request.cuisine_anchor or not request.cuisine_anchor.strip():
            raise ValueError("Cuisine anchor is required")
        if not request.service_style or not request.service_style.strip():
            raise ValueError("Service style is required")
        # Convert menu if provided
        menu_concept = None
        if request.menu:
            # Convert dishes
            dishes = []
            for dish_req in request.menu.dishes:
                # Convert role
                role_mapping = {
                    "anchor": DishRole.ANCHOR,
                    "margin": DishRole.MARGIN,
                    "crowd": DishRole.CROWD,
                    "reset": DishRole.RESET,
                    "signature": DishRole.SIGNATURE,
                    "supporting": DishRole.SUPPORTING
                }
                role = role_mapping.get(dish_req.role.lower(), DishRole.SUPPORTING)
                
                # Convert cuisine
                cuisine_mapping = {
                    "french": CuisineAnchor.FRENCH,
                    "italian": CuisineAnchor.ITALIAN,
                    "chinese": CuisineAnchor.CHINESE,
                    "mexican": CuisineAnchor.MEXICAN,
                    "thai": CuisineAnchor.THAI,
                    "greek": CuisineAnchor.GREEK,
                    "turkish": CuisineAnchor.TURKISH,
                    "fusion": CuisineAnchor.FUSION
                }
                cuisine = cuisine_mapping.get(dish_req.cuisine.lower(), CuisineAnchor.FUSION)
                
                # Convert cost level
                cost_mapping = {
                    "low": CostLevel.LOW,
                    "medium": CostLevel.MEDIUM,
                    "high": CostLevel.HIGH
                }
                cost = cost_mapping.get(dish_req.cost_level.lower(), CostLevel.MEDIUM)
                
                taste_vector = TasteVector(
                    acid=dish_req.acid,
                    fat=dish_req.fat,
                    heat=dish_req.heat,
                    umami=dish_req.umami
                )
                
                dish = DishConcept(
                    name=dish_req.name,
                    role=role,
                    cuisine_anchor=cuisine,
                    taste_vector=taste_vector,
                    technique=dish_req.technique,
                    cost_level=cost,
                    station=dish_req.station,
                    prep_time_minutes=dish_req.prep_time,
                    service_time_seconds=int(dish_req.service_time * 60),  # Convert minutes to seconds
                    canon_compliant=dish_req.canon_compliant if hasattr(dish_req, 'canon_compliant') else True
                )
                dishes.append(dish)
            
            # Convert service style
            service_mapping = {
                "casual": ServiceStyle.CASUAL,
                "fine_dining": ServiceStyle.FINE_DINING,
                "fine dining": ServiceStyle.FINE_DINING,
                "fast_casual": ServiceStyle.FAST_CASUAL,
                "fast casual": ServiceStyle.FAST_CASUAL,
                "tasting": ServiceStyle.TASTING,
                "tasting_menu": ServiceStyle.TASTING,
                "shareable": ServiceStyle.SHAREABLE
            }
            service_style = service_mapping.get(
                request.service_style.lower().replace(" ", "_"),
                ServiceStyle.CASUAL
            )
            
            menu_concept = MenuConcept(
                name=request.menu.name,
                service_style=service_style,
                cuisine_identity=request.menu.cuisine_identity,
                dishes=dishes
            )
        
        # Convert target audience
        audience_mapping = {
            "seed": TargetAudience.SEED,
            "angel": TargetAudience.ANGEL,
            "strategic": TargetAudience.STRATEGIC,
            "landlord": TargetAudience.LANDLORD,
            "bank": TargetAudience.BANK
        }
        target = audience_mapping.get(request.target_audience.value.lower(), TargetAudience.SEED)
        
        # Create concept inputs
        inputs = ConceptInputs(
            concept_name=request.concept_name,
            cuisine_anchor=request.cuisine_anchor,
            service_style=request.service_style,
            menu=menu_concept,
            seat_count=request.seat_count,
            avg_ticket=request.avg_ticket,
            city=request.city,
            target_audience=target,
            concept_thesis=request.concept_thesis
        )
        
        # Generate pitch deck
        deck = engine.generate_pitch_deck(inputs)
        
        # Convert slides to response format
        slides_response = []
        for i, slide in enumerate(deck.slides):
            slides_response.append(SlideResponse(
                slide_number=i + 1,
                title=slide.title,
                content=slide.content,
                speaker_notes=slide.speaker_notes
            ))
        
        return PitchDeckResponse(
            concept_name=deck.concept_name,
            slides=slides_response,
            one_pager=deck.one_pager,
            validation_passed=deck.validation_passed,
            validation_issues=deck.validation_issues
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Pitch generation failed: {str(e)}")


@router.get("/audiences")
async def get_target_audiences():
    """
    Get available target audience types
    
    Returns list of investor audience options.
    """
    return {
        "audiences": [
            {"value": "seed", "label": "Seed Investors", "focus": "Early-stage, proof of concept"},
            {"value": "angel", "label": "Angel Investors", "focus": "Individual investors, personal connection"},
            {"value": "strategic_partner", "label": "Strategic Partners", "focus": "Industry alignment, mutual benefit"},
            {"value": "landlord", "label": "Landlord Pitch", "focus": "Location viability, traffic potential"},
            {"value": "bank", "label": "Bank Loan", "focus": "Financial stability, cash flow"}
        ]
    }


@router.get("/health")
async def investor_pitch_health():
    """Investor pitch engine health check"""
    try:
        return {
            "status": "operational",
            "engine": "InvestorPitchEngine",
            "features": [
                "9-slide deck generation",
                "Menu validation integration",
                "Audience-specific tailoring",
                "One-pager summaries",
                "Boardroom-safe language",
                "Concept rejection for weak ideas"
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")
