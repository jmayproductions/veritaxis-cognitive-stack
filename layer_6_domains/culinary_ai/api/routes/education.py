"""
Education Mode API Routes
Progressive skill building with technique mastery tracking
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from enum import Enum

from engines.education_mode import (
    EducationEngine,
    SkillLevel,
    TechniqueCategory,
    MasteryLevel,
    Technique,
    LearnerProfile,
    LearningPath
)

router = APIRouter()
engine = EducationEngine()


# ============================================================================
# ENUMS FOR API
# ============================================================================

class SkillLevelEnum(str, Enum):
    """Skill level options"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class TechniqueCategoryEnum(str, Enum):
    """Technique category options"""
    HEAT_CONTROL = "heat_control"
    KNIFE_SKILLS = "knife_skills"
    SEASONING = "seasoning"
    SAUCE_WORK = "sauce_work"
    PROTEIN_COOKING = "protein_cooking"
    VEGETABLE_PREP = "vegetable_prep"
    FLAVOR_BUILDING = "flavor_building"
    PLATING = "plating"


class MasteryLevelEnum(int, Enum):
    """Mastery level options"""
    UNKNOWN = 0
    EXPOSED = 1
    ATTEMPTED = 2
    PRACTICING = 3
    COMPETENT = 4
    MASTERED = 5


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class CreateLearnerRequest(BaseModel):
    """Request to create a new learner"""
    name: str = Field(..., description="Learner name")
    starting_level: SkillLevelEnum = Field(
        SkillLevelEnum.BEGINNER,
        description="Starting skill level"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Alice",
                "starting_level": "beginner"
            }
        }


class AssessTechniqueRequest(BaseModel):
    """Request to assess a technique attempt"""
    learner_name: str = Field(..., description="Learner name")
    technique_name: str = Field(..., description="Technique name")
    success: bool = Field(..., description="Whether the attempt was successful")
    notes: Optional[str] = Field(None, description="Additional notes")
    
    class Config:
        json_schema_extra = {
            "example": {
                "learner_name": "Alice",
                "technique_name": "knife_grip",
                "success": True,
                "notes": "Good progress on pinch grip"
            }
        }


class TechniqueResponse(BaseModel):
    """Technique information"""
    name: str
    category: str
    required_level: str
    description: str
    key_principles: List[str]
    common_mistakes: List[str]
    success_indicators: List[str]
    prerequisites: List[str]
    practice_exercises: List[str]


class LearnerProfileResponse(BaseModel):
    """Learner profile information"""
    name: str
    current_level: str
    technique_mastery: Dict[str, int]
    completed_exercises: List[str]
    common_failures: List[str]
    focus_areas: List[str]
    sessions_logged: int


class LearningPathResponse(BaseModel):
    """Learning path recommendation"""
    current_technique: str
    next_techniques: List[str]
    prerequisites_needed: List[str]
    estimated_sessions: int
    rationale: str


class AssessmentResponse(BaseModel):
    """Result of technique assessment"""
    learner_name: str
    technique_name: str
    success: bool
    previous_mastery: int
    new_mastery: int
    mastery_level_name: str


class AvailableTechniquesResponse(BaseModel):
    """List of available techniques"""
    total_techniques: int
    by_category: Dict[str, int]
    by_level: Dict[str, int]
    techniques: List[str]


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.post("/learner/create", response_model=LearnerProfileResponse)
async def create_learner(request: CreateLearnerRequest):
    """
    Create a new learner profile
    
    Initializes tracking for technique mastery and learning progress.
    """
    try:
        # Convert enum
        starting_level = SkillLevel(request.starting_level.value)
        
        # Create learner
        profile = engine.create_learner(request.name, starting_level)
        
        return LearnerProfileResponse(
            name=profile.name,
            current_level=profile.current_level.value,
            technique_mastery={k: v.value for k, v in profile.technique_mastery.items()},
            completed_exercises=profile.completed_exercises,
            common_failures=profile.common_failures,
            focus_areas=profile.focus_areas,
            sessions_logged=profile.sessions_logged
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to create learner: {str(e)}"
        )


@router.get("/learner/{learner_name}", response_model=LearnerProfileResponse)
async def get_learner(learner_name: str):
    """
    Get learner profile
    
    Returns current progress, mastery levels, and session history.
    """
    try:
        if learner_name not in engine.learner_profiles:
            raise HTTPException(
                status_code=404,
                detail=f"Learner '{learner_name}' not found"
            )
        
        profile = engine.learner_profiles[learner_name]
        
        return LearnerProfileResponse(
            name=profile.name,
            current_level=profile.current_level.value,
            technique_mastery={k: v.value for k, v in profile.technique_mastery.items()},
            completed_exercises=profile.completed_exercises,
            common_failures=profile.common_failures,
            focus_areas=profile.focus_areas,
            sessions_logged=profile.sessions_logged
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get learner: {str(e)}"
        )


@router.post("/assess", response_model=AssessmentResponse)
async def assess_technique(request: AssessTechniqueRequest):
    """
    Assess a technique attempt
    
    Updates mastery level based on success/failure.
    Tracks common failures for targeted improvement.
    """
    try:
        if request.learner_name not in engine.learner_profiles:
            raise HTTPException(
                status_code=404,
                detail=f"Learner '{request.learner_name}' not found"
            )
        
        if request.technique_name not in engine.TECHNIQUE_LIBRARY:
            raise HTTPException(
                status_code=404,
                detail=f"Technique '{request.technique_name}' not found"
            )
        
        profile = engine.learner_profiles[request.learner_name]
        previous_mastery = profile.technique_mastery.get(
            request.technique_name,
            MasteryLevel.UNKNOWN
        )
        
        # Perform assessment
        new_mastery = engine.assess_technique(
            request.learner_name,
            request.technique_name,
            request.success,
            request.notes
        )
        
        return AssessmentResponse(
            learner_name=request.learner_name,
            technique_name=request.technique_name,
            success=request.success,
            previous_mastery=previous_mastery.value,
            new_mastery=new_mastery.value,
            mastery_level_name=new_mastery.name
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Assessment failed: {str(e)}"
        )


@router.get("/path/{learner_name}", response_model=LearningPathResponse)
async def get_learning_path(learner_name: str):
    """
    Get personalized learning path
    
    Recommends next technique based on:
    - Current skill level
    - Prerequisites met
    - Mastery progress
    - Common failure patterns
    """
    try:
        if learner_name not in engine.learner_profiles:
            raise HTTPException(
                status_code=404,
                detail=f"Learner '{learner_name}' not found"
            )
        
        path = engine.generate_learning_path(learner_name)
        
        return LearningPathResponse(
            current_technique=path.current_technique,
            next_techniques=path.next_techniques,
            prerequisites_needed=path.prerequisites_needed,
            estimated_sessions=path.estimated_sessions,
            rationale=path.rationale
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate learning path: {str(e)}"
        )


@router.get("/technique/{technique_name}", response_model=TechniqueResponse)
async def get_technique(technique_name: str):
    """
    Get technique lesson
    
    Returns complete lesson with:
    - Key principles
    - Common mistakes
    - Success indicators
    - Practice exercises
    - Prerequisites
    """
    try:
        if technique_name not in engine.TECHNIQUE_LIBRARY:
            raise HTTPException(
                status_code=404,
                detail=f"Technique '{technique_name}' not found"
            )
        
        technique = engine.TECHNIQUE_LIBRARY[technique_name]
        
        return TechniqueResponse(
            name=technique.name,
            category=technique.category.value,
            required_level=technique.required_level.value,
            description=technique.description,
            key_principles=technique.key_principles,
            common_mistakes=technique.common_mistakes,
            success_indicators=technique.success_indicators,
            prerequisites=technique.prerequisites,
            practice_exercises=technique.practice_exercises
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get technique: {str(e)}"
        )


@router.get("/techniques", response_model=AvailableTechniquesResponse)
async def list_techniques():
    """
    List all available techniques
    
    Returns technique inventory grouped by category and level.
    """
    try:
        techniques = engine.TECHNIQUE_LIBRARY
        
        # Count by category
        by_category: Dict[str, int] = {}
        for tech in techniques.values():
            cat = tech.category.value
            by_category[cat] = by_category.get(cat, 0) + 1
        
        # Count by level
        by_level: Dict[str, int] = {}
        for tech in techniques.values():
            level = tech.required_level.value
            by_level[level] = by_level.get(level, 0) + 1
        
        return AvailableTechniquesResponse(
            total_techniques=len(techniques),
            by_category=by_category,
            by_level=by_level,
            techniques=list(techniques.keys())
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list techniques: {str(e)}"
        )


@router.get("/health")
async def health_check():
    """
    Health check for education engine
    
    Verifies the education system is operational.
    """
    return {
        "status": "operational",
        "engine": "EducationEngine",
        "total_techniques": len(engine.TECHNIQUE_LIBRARY),
        "active_learners": len(engine.learner_profiles),
        "categories": len(set(t.category for t in engine.TECHNIQUE_LIBRARY.values()))
    }
