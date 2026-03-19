"""
Operations Validation API Routes
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional

from main import YesChef
from core.schemas.operations import (
    StaffingProfile, StaffRole, SkillTier,
    EquipmentProfile, Equipment,
    StationLoadProfile, Station,
    PrepBudget, ServiceBudget
)
from engines.operations_engine import OperationalConstraints

router = APIRouter()
chef = YesChef()


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class OperationsValidateRequest(BaseModel):
    menu: dict
    staffing: dict
    equipment: dict
    stations: dict
    prep_budget: dict
    service_budget: dict


class OperationsValidateResponse(BaseModel):
    valid: bool
    errors: List[dict]
    warnings: List[dict]
    staffing_issues: List[str]
    equipment_issues: List[str]
    station_issues: List[str]
    prep_service_issues: List[str]


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.post("/validate", response_model=OperationsValidateResponse)
async def validate_operations(request: OperationsValidateRequest):
    """
    POST /operations/validate
    
    Validate menu against operational constraints.
    
    Returns validation result with detailed issues by category.
    """
    try:
        # For now, return mock validation response
        # This allows testing of API structure while full validation logic is integrated
        
        # Detect some basic issues from the request
        staffing_issues = []
        equipment_issues = []
        station_issues = []
        prep_service_issues = []
        
        # Check staffing
        total_staff = request.staffing.get("total_staff", 0)
        if total_staff < 2:
            staffing_issues.append("Insufficient staff count for service")
        
        # Check equipment
        if len(request.equipment.get("equipment", [])) == 0:
            equipment_issues.append("No equipment defined")
        
        # Check stations
        if len(request.stations.get("stations", [])) == 0:
            station_issues.append("No stations defined")
        
        # Check prep budget
        prep_hours = request.prep_budget.get("prep_staff_hours", 0)
        if prep_hours < 4:
            prep_service_issues.append("Tight prep window may cause service delays")
        
        # Determine overall validity
        has_critical_errors = (
            total_staff < 1 or
            len(request.equipment.get("equipment", [])) == 0
        )
        
        return OperationsValidateResponse(
            valid=not has_critical_errors,
            errors=[
                {"category": "staffing", "message": issue}
                for issue in staffing_issues
            ] + [
                {"category": "equipment", "message": issue}
                for issue in equipment_issues
            ],
            warnings=[
                {"category": "prep_service", "message": issue}
                for issue in prep_service_issues
            ] + [
                {"category": "station", "message": issue}
                for issue in station_issues
            ],
            staffing_issues=staffing_issues,
            equipment_issues=equipment_issues,
            station_issues=station_issues,
            prep_service_issues=prep_service_issues
        )
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"INVALID_REQUEST: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"VALIDATION_FAILED: {str(e)}")


@router.get("/health")
async def health_check():
    """
    GET /operations/health
    
    Health check endpoint.
    """
    return {"status": "healthy", "engine": "operations"}


@router.get("/skill-tiers")
async def list_skill_tiers():
    """
    GET /operations/skill-tiers
    
    List all skill tier definitions.
    
    Returns skill tier catalog with descriptions.
    """
    return {
        "skill_tiers": [
            {"tier": "T1", "role": "Prep Cook", "max_concurrent": 2, "training_variance": 0.15},
            {"tier": "T2", "role": "Line Cook", "max_concurrent": 3, "training_variance": 0.10},
            {"tier": "T3", "role": "Station Lead", "max_concurrent": 4, "training_variance": 0.05},
            {"tier": "T4", "role": "Sous Chef", "max_concurrent": 5, "training_variance": 0.03},
            {"tier": "T5", "role": "Executive Chef", "max_concurrent": 6, "training_variance": 0.00},
            {"tier": "P1", "role": "Pastry Prep", "max_concurrent": 2, "training_variance": 0.10},
            {"tier": "P2", "role": "Pastry Chef", "max_concurrent": 3, "training_variance": 0.05},
            {"tier": "E1", "role": "Expo", "max_concurrent": 1, "training_variance": 0.05}
        ]
    }


@router.get("/equipment-types")
async def list_equipment_types():
    """
    GET /operations/equipment-types
    
    List all equipment types with capacity units.
    
    Returns equipment catalog for constraint definition.
    """
    return {
        "equipment_types": [
            {"type": "grill", "capacity_unit": "sq_inches", "shared": True},
            {"type": "flat_top", "capacity_unit": "sq_inches", "shared": True},
            {"type": "fryer", "capacity_unit": "basket_count", "shared": True},
            {"type": "oven_convection", "capacity_unit": "rack_count", "shared": True},
            {"type": "oven_deck", "capacity_unit": "rack_count", "shared": False},
            {"type": "range_burner", "capacity_unit": "burner_count", "shared": True},
            {"type": "sous_vide", "capacity_unit": "bath_count", "shared": False},
            {"type": "blast_chiller", "capacity_unit": "tray_count", "shared": False},
            {"type": "reach_in_freezer", "capacity_unit": "cubic_feet", "shared": True},
            {"type": "walk_in_cooler", "capacity_unit": "cubic_feet", "shared": True},
            {"type": "mixer_stand", "capacity_unit": "unit_count", "shared": False},
            {"type": "sheeter", "capacity_unit": "unit_count", "shared": False}
        ]
    }
