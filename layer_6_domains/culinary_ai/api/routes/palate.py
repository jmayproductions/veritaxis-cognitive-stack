"""
Palate & Calibration API Routes
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List
import uuid

from main import YesChef
from core.schemas.canon import CuisineAnchor

router = APIRouter()

# Initialize YesChef instance
chef = YesChef()


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class CalibrationStartRequest(BaseModel):
    user_id: str
    cuisine_context: Optional[List[str]] = None
    calibration_depth: str = "standard"  # quick | standard | comprehensive


class CalibrationStartResponse(BaseModel):
    session_id: str
    total_questions: int
    current_question: int
    question: dict


class CalibrationAnswerRequest(BaseModel):
    session_id: str
    question_id: str
    answer: str


class CalibrationAnswerResponse(BaseModel):
    session_id: str
    progress: float
    next_question: Optional[dict] = None
    complete: bool


class PalateProfileResponse(BaseModel):
    taste_vector: dict
    cuisine_affinities: dict
    balance_tolerance: str
    completeness: float


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.post("/calibrate/start", response_model=CalibrationStartResponse)
async def start_calibration(request: CalibrationStartRequest):
    """
    POST /palate/calibrate/start
    
    Initialize a new palate calibration session.
    
    Returns session ID and first question.
    """
    try:
        result = chef.start_calibration(
            user_id=request.user_id,
            depth=request.calibration_depth
        )
        
        return CalibrationStartResponse(
            session_id=result["session_id"],
            total_questions=result["total_questions"],
            current_question=result["current_question"],
            question=result["question"]
        )
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"INVALID_REQUEST: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"INTERNAL_ERROR: {str(e)}")


@router.post("/calibrate/answer", response_model=CalibrationAnswerResponse)
async def submit_answer(request: CalibrationAnswerRequest):
    """
    POST /palate/calibrate/answer
    
    Submit an answer to a calibration question.
    
    Returns next question or completion status.
    """
    try:
        result = chef.submit_answer(
            session_id=request.session_id,
            question_id=request.question_id,
            answer=request.answer
        )
        
        # Convert progress to percentage (0-100)
        progress = result["progress"] * 100 if result["progress"] < 1.0 else 100.0
        
        return CalibrationAnswerResponse(
            session_id=request.session_id,
            progress=progress,
            next_question=result.get("question"),  # Engine returns "question" not "next_question"
            complete=result["complete"]
        )
    
    except KeyError:
        raise HTTPException(status_code=404, detail="SESSION_NOT_FOUND")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"INVALID_ANSWER: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"INTERNAL_ERROR: {str(e)}")


@router.get("/profile/{user_id}", response_model=PalateProfileResponse)
async def get_palate_profile(user_id: str):
    """
    GET /palate/profile/{user_id}
    
    Retrieve computed palate profile for a user.
    
    Returns full taste vector and cuisine affinities.
    """
    try:
        # In production, this would retrieve from database
        # For now, return mock data
        return PalateProfileResponse(
            taste_vector={
                "acid": {"preference": 6, "tolerance": [4, 8]},
                "sweet": {"preference": 3, "tolerance": [2, 5]},
                "salt": {"preference": 7, "tolerance": [5, 9]},
                "heat": {"preference": 4, "tolerance": [2, 6]},
                "umami": {"preference": 8, "tolerance": [6, 10]},
                "fat": {"preference": 5, "tolerance": [3, 7]},
                "bitter": {"preference": 2, "tolerance": [1, 4]},
                "tangy": {"preference": 5, "tolerance": [3, 7]},
                "funk": {"preference": 3, "tolerance": [1, 5]},
                "aromatic_intensity": {"preference": 7, "tolerance": [5, 9]}
            },
            cuisine_affinities={
                "italian": 0.9,
                "thai": 0.7,
                "japanese": 0.8,
                "french": 0.6,
                "mexican": 0.5
            },
            balance_tolerance="moderate",
            completeness=0.95
        )
    
    except Exception as e:
        raise HTTPException(status_code=404, detail="PROFILE_NOT_FOUND")


@router.put("/profile/{user_id}/override")
async def override_palate_profile(user_id: str, overrides: dict):
    """
    PUT /palate/profile/{user_id}/override
    
    Manually adjust specific taste axes.
    
    For advanced users or chefs to fine-tune preferences.
    """
    try:
        # Validate overrides
        valid_axes = ["acid", "sweet", "salt", "heat", "umami", "fat", "bitter", "tangy", "funk", "aromatic_intensity"]
        
        for axis in overrides.keys():
            if axis not in valid_axes:
                raise HTTPException(status_code=400, detail=f"INVALID_AXIS: {axis}")
        
        # In production, update database
        return {
            "updated": True,
            "user_id": user_id,
            "overrides": overrides
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"UPDATE_FAILED: {str(e)}")

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "engine": "palate_calibration"
    }