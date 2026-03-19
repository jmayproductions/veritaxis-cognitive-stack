"""
YES_CHEF Line Cook Mode API
Service-time fault recovery with binary fixes
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Dict, List, Any
from enum import Enum

# Import engine
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent.parent))

from engines.line_cook_mode import (
    LineCookEngine,
    ServiceContext,
    ServiceState,
    Station,
    Priority,
    LineFix,
    ServiceMetrics
)

router = APIRouter()
engine = LineCookEngine()


# ============================================================
# ENUMS
# ============================================================

class ServiceStateEnum(str, Enum):
    """Service states"""
    PREP = "prep"
    SERVICE = "service"
    IN_THE_WEEDS = "in_the_weeds"
    POST_SERVICE = "post_service"


class StationEnum(str, Enum):
    """Kitchen stations"""
    GRILL = "grill"
    SAUTE = "sauté"
    GARDE_MANGER = "garde_manger"
    FRY = "fry"
    PASTRY = "pastry"
    EXPO = "expo"


class PriorityEnum(str, Enum):
    """Fix priority levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MODERATE = "moderate"
    LOW = "low"


# ============================================================
# REQUEST MODELS
# ============================================================

class FixRequest(BaseModel):
    """Request for line fix"""
    problem: str = Field(..., description="Problem to fix (e.g., 'overcooked', 'broken_sauce')")
    state: ServiceStateEnum = Field(..., description="Current service state")
    station: StationEnum = Field(..., description="Kitchen station")
    covers_pending: int = Field(..., ge=0, description="Number of orders waiting")
    time_to_pickup_seconds: Optional[int] = Field(None, ge=0, description="Seconds until plate goes out")
    ticket_number: Optional[str] = Field(None, description="Ticket identifier")
    cuisine: str = Field("contemporary", description="Cuisine context")

    class Config:
        json_schema_extra = {
            "example": {
                "problem": "overcooked",
                "state": "service",
                "station": "grill",
                "covers_pending": 12,
                "time_to_pickup_seconds": 45,
                "ticket_number": "T-105",
                "cuisine": "contemporary"
            }
        }


class BatchFixRequest(BaseModel):
    """Request for multiple fixes"""
    fixes: List[FixRequest] = Field(..., min_length=1, description="List of problems to fix")

    class Config:
        json_schema_extra = {
            "example": {
                "fixes": [
                    {
                        "problem": "overcooked",
                        "state": "service",
                        "station": "grill",
                        "covers_pending": 8,
                        "time_to_pickup_seconds": 30
                    },
                    {
                        "problem": "broken_sauce",
                        "state": "service",
                        "station": "sauté",
                        "covers_pending": 8,
                        "time_to_pickup_seconds": 60
                    }
                ]
            }
        }


# ============================================================
# RESPONSE MODELS
# ============================================================

class LineFixResponse(BaseModel):
    """Line fix response"""
    action: str = Field(..., description="What to do NOW")
    time_seconds: int = Field(..., description="How long it takes")
    priority: PriorityEnum = Field(..., description="Fix priority")
    do_not: Optional[str] = Field(None, description="Critical mistakes to avoid")

    class Config:
        json_schema_extra = {
            "example": {
                "action": "Slice thin, plate with sauce",
                "time_seconds": 30,
                "priority": "high",
                "do_not": "Send dry"
            }
        }


class BatchFixResponse(BaseModel):
    """Batch fix response"""
    fixes: List[LineFixResponse] = Field(..., description="List of fixes")
    total_time_seconds: int = Field(..., description="Total time for all fixes")
    critical_count: int = Field(..., description="Number of critical priority fixes")


class ServiceMetricsResponse(BaseModel):
    """Service metrics response"""
    total_fixes: int = Field(..., description="Total fixes applied")
    fixes_by_station: Dict[str, int] = Field(..., description="Fixes per station")
    fixes_by_failure: Dict[str, int] = Field(..., description="Fixes per failure type")
    common_failures: List[str] = Field(..., description="Most common failures")
    average_fix_time_seconds: float = Field(..., description="Average fix time")

    class Config:
        json_schema_extra = {
            "example": {
                "total_fixes": 15,
                "fixes_by_station": {"grill": 5, "sauté": 4, "garde_manger": 3},
                "fixes_by_failure": {"overcooked": 5, "broken_sauce": 3, "underseasoned": 2},
                "common_failures": ["overcooked", "broken_sauce", "underseasoned"],
                "average_fix_time_seconds": 42.5
            }
        }


class TrainingRecommendationsResponse(BaseModel):
    """Training recommendations response"""
    focus_areas: List[str] = Field(..., description="General areas needing attention")
    station_needs: Dict[str, Dict[str, Any]] = Field(..., description="Station-specific training needs")
    skill_gaps: List[str] = Field(..., description="Identified skill gaps")

    class Config:
        json_schema_extra = {
            "example": {
                "focus_areas": ["Consistency issues - mise en place review needed"],
                "station_needs": {
                    "grill": {
                        "total_issues": 5,
                        "recommendation": "Additional training needed for grill"
                    }
                },
                "skill_gaps": ["Heat control", "Emulsion technique"]
            }
        }


class StationFixesResponse(BaseModel):
    """Available fixes for a station"""
    station: StationEnum = Field(..., description="Kitchen station")
    available_fixes: Dict[str, Dict[str, Any]] = Field(..., description="Problem-to-fix mapping")
    fix_count: int = Field(..., description="Number of available fixes")


class ServiceLogResponse(BaseModel):
    """Service log entry"""
    timestamp: str = Field(..., description="When the fix was applied")
    problem: str = Field(..., description="What went wrong")
    station: str = Field(..., description="Which station")
    fix_time: int = Field(..., description="Fix duration in seconds")
    priority: str = Field(..., description="Fix priority")


class ServiceHistoryResponse(BaseModel):
    """Complete service history"""
    log: List[ServiceLogResponse] = Field(..., description="All fixes applied")
    total_entries: int = Field(..., description="Total log entries")


# ============================================================
# ENDPOINTS
# ============================================================

@router.post("/fix", response_model=LineFixResponse, tags=["Line Cook"])
def get_line_fix(request: FixRequest) -> LineFixResponse:
    """
    Get a line fix for a service-time problem.
    
    Provides immediate, actionable fixes optimized for speed and service state.
    Adapts to PREP → SERVICE → IN THE WEEDS → POST SERVICE contexts.
    """
    try:
        # Create service context
        context = ServiceContext(
            state=ServiceState(request.state.value),
            covers_pending=request.covers_pending,
            station=Station(request.station.value),
            time_to_pickup_seconds=request.time_to_pickup_seconds,
            ticket_number=request.ticket_number
        )
        
        # Get fix from engine
        fix = engine.fix(
            problem=request.problem,
            context=context,
            cuisine=request.cuisine
        )
        
        return LineFixResponse(
            action=fix.action,
            time_seconds=fix.time_seconds,
            priority=PriorityEnum(fix.priority.value),
            do_not=fix.do_not
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid request: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Fix generation failed: {str(e)}")


@router.post("/fix/batch", response_model=BatchFixResponse, tags=["Line Cook"])
def get_batch_fixes(request: BatchFixRequest) -> BatchFixResponse:
    """
    Get fixes for multiple problems at once.
    
    Useful for handling multiple issues across different stations simultaneously.
    Returns prioritized list of all fixes with total time calculation.
    """
    try:
        fixes = []
        total_time = 0
        critical_count = 0
        
        for fix_request in request.fixes:
            # Create context
            context = ServiceContext(
                state=ServiceState(fix_request.state.value),
                covers_pending=fix_request.covers_pending,
                station=Station(fix_request.station.value),
                time_to_pickup_seconds=fix_request.time_to_pickup_seconds,
                ticket_number=fix_request.ticket_number
            )
            
            # Get fix
            fix = engine.fix(
                problem=fix_request.problem,
                context=context,
                cuisine=fix_request.cuisine
            )
            
            # Convert to response
            fix_response = LineFixResponse(
                action=fix.action,
                time_seconds=fix.time_seconds,
                priority=PriorityEnum(fix.priority.value),
                do_not=fix.do_not
            )
            
            fixes.append(fix_response)
            total_time += fix.time_seconds
            
            if fix.priority == Priority.CRITICAL:
                critical_count += 1
        
        return BatchFixResponse(
            fixes=fixes,
            total_time_seconds=total_time,
            critical_count=critical_count
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid request: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch fix generation failed: {str(e)}")


@router.get("/metrics", response_model=ServiceMetricsResponse, tags=["Line Cook"])
def get_service_metrics() -> ServiceMetricsResponse:
    """
    Get service metrics and statistics.
    
    Returns comprehensive tracking of all fixes applied during service,
    including station breakdown, common failures, and performance metrics.
    """
    try:
        metrics = engine.get_metrics()
        
        return ServiceMetricsResponse(
            total_fixes=metrics.total_fixes,
            fixes_by_station=metrics.fixes_by_station,
            fixes_by_failure=metrics.fixes_by_failure,
            common_failures=metrics.common_failures,
            average_fix_time_seconds=metrics.average_fix_time_seconds
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Metrics retrieval failed: {str(e)}")


@router.get("/training", response_model=TrainingRecommendationsResponse, tags=["Line Cook"])
def get_training_recommendations() -> TrainingRecommendationsResponse:
    """
    Get training recommendations based on service data.
    
    Analyzes fix patterns to identify skill gaps, problem stations,
    and areas needing additional training. Best used POST SERVICE.
    """
    try:
        training = engine.training_mode()
        
        return TrainingRecommendationsResponse(
            focus_areas=training['focus_areas'],
            station_needs=training['station_needs'],
            skill_gaps=training['skill_gaps']
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Training analysis failed: {str(e)}")


@router.get("/station/{station}", response_model=StationFixesResponse, tags=["Line Cook"])
def get_station_fixes(station: StationEnum) -> StationFixesResponse:
    """
    Get all available fixes for a specific station.
    
    Returns complete problem-to-fix mapping for quick reference.
    Useful for station-specific training or pre-service prep.
    """
    try:
        # Convert enum to engine Station
        station_obj = Station(station.value)
        
        # Get station fixes from engine
        station_fixes = engine.STATION_FIXES.get(station_obj, {})
        
        if not station_fixes:
            raise HTTPException(
                status_code=404,
                detail=f"No fixes available for station: {station.value}"
            )
        
        return StationFixesResponse(
            station=station,
            available_fixes=station_fixes,
            fix_count=len(station_fixes)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Station lookup failed: {str(e)}")


@router.get("/history", response_model=ServiceHistoryResponse, tags=["Line Cook"])
def get_service_history() -> ServiceHistoryResponse:
    """
    Get complete service history log.
    
    Returns chronological record of all fixes applied during service.
    Useful for post-service review and pattern analysis.
    """
    try:
        log_entries = [
            ServiceLogResponse(
                timestamp=entry['timestamp'],
                problem=entry['problem'],
                station=entry['station'],
                fix_time=entry['fix_time'],
                priority=entry['priority']
            )
            for entry in engine.service_log
        ]
        
        return ServiceHistoryResponse(
            log=log_entries,
            total_entries=len(log_entries)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"History retrieval failed: {str(e)}")


@router.get("/health", tags=["Line Cook"])
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "engine": "line_cook_mode",
        "total_fixes": engine.metrics.total_fixes,
        "log_entries": len(engine.service_log)
    }
