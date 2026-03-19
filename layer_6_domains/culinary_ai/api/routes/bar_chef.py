"""
YES_CHEF Bar Chef API Routes
Production cocktail intelligence & bar systems
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

from engines.bar_chef_engine import (
    BarChefEngine,
    CocktailStructure,
    CocktailMethod,
    IceType,
    AcidType,
    ServiceStyle
)

router = APIRouter()
engine = BarChefEngine()


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class CocktailMethodEnum(str, Enum):
    """Cocktail preparation methods"""
    shaken = "shaken"
    stirred = "stirred"
    built = "built"
    blended = "blended"
    frozen_machine = "frozen_machine"


class AcidTypeEnum(str, Enum):
    """Acid source types"""
    fresh_citrus = "fresh_citrus"
    stable_acid = "stable_acid"
    verjus = "verjus"
    shrub = "shrub"
    wine_acid = "wine_acid"


class IceTypeEnum(str, Enum):
    """Ice types"""
    large_cube = "large_cube"
    kold_draft = "kold_draft"
    crushed = "crushed"
    machine_flake = "machine_flake"
    sphere = "sphere"


class ServiceStyleEnum(str, Enum):
    """Service styles"""
    made_to_order = "made_to_order"
    batched_bottled = "batched_bottled"
    draft_system = "draft_system"
    frozen_machine = "frozen_machine"


class CocktailDesignRequest(BaseModel):
    """Request to design a cocktail"""
    name: str = Field(..., description="Cocktail name")
    base_spirit: str = Field(..., description="Base spirit (vodka, gin, rum, tequila, whiskey)")
    base_abv: float = Field(..., description="Base spirit ABV percentage (e.g., 40 for 40%)")
    base_oz: float = Field(..., description="Ounces of base spirit (typically 1.5-2.0)")
    acid_oz: float = Field(..., description="Ounces of acid (typically 0.75-1.0)")
    sweet_oz: float = Field(..., description="Ounces of sweetener (typically 0.5-0.75)")
    method: CocktailMethodEnum = Field(..., description="Preparation method")
    acid_type: AcidTypeEnum = Field(default=AcidTypeEnum.fresh_citrus, description="Type of acid")
    sweet_component: str = Field(default="simple_syrup", description="Sweetener type")


class BatchCocktailRequest(BaseModel):
    """Request to create batch formula"""
    cocktail_name: str
    base_spirit: str
    base_abv: float
    base_oz: float
    acid_oz: float
    sweet_oz: float
    servings: int = Field(..., description="Number of servings to batch", ge=10, le=1000)
    acid_type: AcidTypeEnum = Field(default=AcidTypeEnum.stable_acid, description="Must use stable acid for batching")


class FrozenMachineRequest(BaseModel):
    """Request for frozen cocktail machine specs"""
    cocktail_name: str
    base_spirit: str
    base_abv: float
    base_oz: float
    acid_oz: float
    sweet_oz: float
    target_brix: float = Field(default=14.0, description="Target Brix (sugar content) for optimal texture", ge=10.0, le=18.0)


class DraftSystemRequest(BaseModel):
    """Request for draft cocktail system specs"""
    cocktail_name: str
    base_spirit: str
    base_abv: float
    base_oz: float
    acid_oz: float
    sweet_oz: float
    keg_size_gallons: float = Field(default=5.0, description="Keg size in gallons", ge=1.0, le=15.5)
    target_carbonation_volumes: float = Field(default=2.5, description="CO2 volumes", ge=0.0, le=4.0)


class CocktailResponse(BaseModel):
    """Cocktail analysis response"""
    name: str
    structure: Dict[str, Any]
    analysis: Dict[str, Any]
    method_notes: List[str]


class BatchFormulaResponse(BaseModel):
    """Batch cocktail formula"""
    cocktail_name: str
    servings: int
    total_volume_oz: float
    total_volume_ml: float
    ingredient_amounts: Dict[str, Any]
    pre_dilution_spec: Dict[str, Any]
    storage_notes: List[str]
    shelf_life_days: int


class FrozenMachineResponse(BaseModel):
    """Frozen machine specifications"""
    cocktail_name: str
    total_base_volume_oz: float
    water_to_add_oz: float
    final_abv: float
    brix_target: float
    machine_settings: Dict[str, Any]
    validation: Dict[str, Any]


class DraftSystemResponse(BaseModel):
    """Draft system specifications"""
    cocktail_name: str
    keg_size_gallons: float
    total_servings: int
    pre_carbonated_volume_gallons: float
    ingredient_amounts_gallons: Dict[str, float]
    carbonation_spec: Dict[str, Any]
    serving_pressure_psi: float
    shelf_life_days: int


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.post("/design", response_model=CocktailResponse)
async def design_cocktail(request: CocktailDesignRequest):
    """
    Design a cocktail with structural theory.
    
    Returns balanced cocktail with dilution calculations, final ABV, and balance checks.
    """
    try:
        # Convert enums to engine types
        method = CocktailMethod[request.method.value.upper()]
        acid_type = AcidType[request.acid_type.value.upper()]
        
        # Design cocktail
        cocktail = engine.design_cocktail(
            name=request.name,
            base_spirit=request.base_spirit,
            base_abv=request.base_abv,
            base_oz=request.base_oz,
            acid_oz=request.acid_oz,
            sweet_oz=request.sweet_oz,
            method=method,
            acid_type=acid_type,
            sweet_component=request.sweet_component
        )
        
        # Analyze
        analysis = engine.analyze_cocktail(cocktail)
        
        # Get method notes
        dilution_profile = engine.dilution_profiles.get(method)
        method_notes = []
        if dilution_profile:
            if dilution_profile.shake_time_seconds:
                method_notes.append(f"Shake for {dilution_profile.shake_time_seconds} seconds with {dilution_profile.ice_type.value}")
            if dilution_profile.stir_time_seconds:
                method_notes.append(f"Stir for {dilution_profile.stir_time_seconds} seconds with {dilution_profile.ice_type.value}")
        
        return CocktailResponse(
            name=request.name,
            structure={
                "base_spirit": cocktail.base_spirit,
                "base_oz": cocktail.base_oz,
                "base_abv": f"{cocktail.base_abv}%",
                "acid_type": cocktail.acid_type.value,
                "acid_oz": cocktail.acid_oz,
                "sweet_component": cocktail.sweet_component,
                "sweet_oz": cocktail.sweet_oz
            },
            analysis=analysis,
            method_notes=method_notes
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Cocktail design failed: {str(e)}")


@router.post("/batch", response_model=BatchFormulaResponse)
async def create_batch_formula(request: BatchCocktailRequest):
    """
    Create batch production formula for cocktails.
    
    Converts single-serve to batch with proper acid replacement and pre-dilution.
    Validates stable acid usage for shelf stability.
    """
    try:
        # Validate stable acid for batching
        if request.acid_type == AcidTypeEnum.fresh_citrus:
            raise HTTPException(
                status_code=400,
                detail="Fresh citrus cannot be batched. Use stable_acid for batch production."
            )
        
        # Convert to engine types (enum value "stable_acid" → enum name "STABLE_ACID")
        acid_type = AcidType[request.acid_type.value.upper()]
        
        # Create base cocktail
        cocktail = engine.design_cocktail(
            name=request.cocktail_name,
            base_spirit=request.base_spirit,
            base_abv=request.base_abv,
            base_oz=request.base_oz,
            acid_oz=request.acid_oz,
            sweet_oz=request.sweet_oz,
            method=CocktailMethod.SHAKEN,  # Default for analysis
            acid_type=acid_type
        )
        
        # Generate batch formula
        batch_formula = engine.create_batch_formula(
            cocktail=cocktail,
            batch_size=request.servings,
            cocktail_name=request.cocktail_name
        )
        
        # Calculate batch volumes
        volumes = batch_formula.calculate_batch_volumes()
        
        # Calculate total volume
        total_oz = sum(volumes.values())
        total_ml = total_oz * 29.5735  # oz to ml
        
        # Convert volumes to ml
        volumes_ml = {k.replace("_oz", "_ml"): v * 29.5735 for k, v in volumes.items()}
        
        # Determine shelf life
        shelf_life = 5 if batch_formula.stable_acid_replacement else 1
        
        return BatchFormulaResponse(
            cocktail_name=request.cocktail_name,
            servings=batch_formula.batch_size_servings,
            total_volume_oz=round(total_oz, 2),
            total_volume_ml=round(total_ml, 2),
            ingredient_amounts={
                **{k: round(v, 2) for k, v in volumes.items()},
                **{k: round(v, 2) for k, v in volumes_ml.items()}
            },
            pre_dilution_spec={
                "dilution_percent": round(cocktail.target_dilution_percent, 1) if batch_formula.pre_dilution_added else 0,
                "pre_dilution_note": "Pre-dilution included" if batch_formula.pre_dilution_added else "Dilute per serving"
            },
            storage_notes=[
                "Refrigerate in sealed container",
                "Stable acid replacement" if batch_formula.stable_acid_replacement else "Fresh citrus - use within 24h",
                "Sweetness reduced 5% for batch"
            ],
            shelf_life_days=shelf_life
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Batch formula generation failed: {str(e)}")


@router.post("/frozen-machine", response_model=FrozenMachineResponse)
async def calculate_frozen_machine_specs(request: FrozenMachineRequest):
    """
    Calculate frozen cocktail machine specifications.
    
    Returns Brix-validated formula with water calculations for optimal texture.
    Ensures ABV is within machine operational range (5-15%).
    """
    try:
        acid_type = AcidType.STABLE_ACID  # Always use stable acid for frozen machines
        
        # Create base cocktail
        cocktail = engine.design_cocktail(
            name=request.cocktail_name,
            base_spirit=request.base_spirit,
            base_abv=request.base_abv,
            base_oz=request.base_oz,
            acid_oz=request.acid_oz,
            sweet_oz=request.sweet_oz,
            method=CocktailMethod.FROZEN_MACHINE,
            acid_type=acid_type
        )
        
        # Calculate frozen machine specs
        frozen_spec = engine.calculate_frozen_machine_specs(
            cocktail=cocktail,
            target_brix=request.target_brix,
            cocktail_name=request.cocktail_name
        )
        
        # Calculate totals
        total_volume = frozen_spec.base_spirit_oz + frozen_spec.sweet_oz + frozen_spec.acid_oz + frozen_spec.water_oz
        alcohol_volume = frozen_spec.base_spirit_oz * (frozen_spec.base_spirit_abv / 100.0)
        final_abv = (alcohol_volume / total_volume) * 100.0
        
        total_sugar_oz = frozen_spec.sweet_oz * (frozen_spec.sweet_brix / 100.0)
        final_brix = (total_sugar_oz / total_volume) * 100.0
        
        # Validate
        valid, issues = frozen_spec.validate_frozen_specs()
        
        return FrozenMachineResponse(
            cocktail_name=request.cocktail_name,
            total_base_volume_oz=round(total_volume, 2),
            water_to_add_oz=round(frozen_spec.water_oz, 2),
            final_abv=round(final_abv, 2),
            brix_target=request.target_brix,  # Echo the requested target
            machine_settings={
                "freeze_temp_f": 27,  # Standard frozen machine temp
                "auger_speed": "medium"  # Standard setting
            },
            validation={
                "abv_safe": 5 <= final_abv <= 15,
                "brix_safe": 10 <= final_brix <= 18,
                "warnings": issues
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Frozen machine calculation failed: {str(e)}")


@router.post("/draft-system", response_model=DraftSystemResponse)
async def calculate_draft_system_specs(request: DraftSystemRequest):
    """
    Calculate draft cocktail system specifications.
    
    Returns keg formula with carbonation specs, serving pressure, and shelf life.
    Optimizes for consistency and proper carbonation levels.
    """
    try:
        acid_type = AcidType.STABLE_ACID  # Always use stable acid for draft systems
        
        # Create base cocktail
        cocktail = engine.design_cocktail(
            name=request.cocktail_name,
            base_spirit=request.base_spirit,
            base_abv=request.base_abv,
            base_oz=request.base_oz,
            acid_oz=request.acid_oz,
            sweet_oz=request.sweet_oz,
            method=CocktailMethod.STIRRED,  # Draft is like pre-stirred
            acid_type=acid_type
        )
        
        # Calculate draft system specs
        draft_spec = engine.calculate_draft_system_specs(
            cocktail=cocktail,
            keg_size_gallons=request.keg_size_gallons,
            carbonation_volumes=request.target_carbonation_volumes,
            cocktail_name=request.cocktail_name
        )
        
        return DraftSystemResponse(
            cocktail_name=draft_spec["cocktail_name"],
            keg_size_gallons=draft_spec["keg_size_gallons"],
            total_servings=draft_spec["total_servings"],
            pre_carbonated_volume_gallons=draft_spec["keg_size_gallons"],  # Kegs are filled to capacity
            ingredient_amounts_gallons={
                "base_spirit": round(draft_spec["batch_formula"]["base_spirit_oz"] / 128, 3),
                "acid": round(draft_spec["batch_formula"]["acid_oz"] / 128, 3),
                "sweet": round(draft_spec["batch_formula"]["sweet_oz"] / 128, 3),
                "water": round(draft_spec["batch_formula"]["water_oz"] / 128, 3)
            },
            carbonation_spec={
                "co2_volumes": draft_spec["carbonation_volumes"],
                "temp_f": draft_spec["storage_temp_f"],
                "psi_required": draft_spec["serving_pressure_psi"]
            },
            serving_pressure_psi=draft_spec["serving_pressure_psi"],
            shelf_life_days=draft_spec["shelf_life_days"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Draft system calculation failed: {str(e)}")


@router.get("/dilution-profiles")
async def get_dilution_profiles():
    """
    Get standard dilution profiles for each cocktail method.
    
    Returns target dilution percentages, ice types, and timing for each method.
    """
    try:
        profiles = {}
        for method, profile in engine.dilution_profiles.items():
            profiles[method.value] = profile.to_dict()
        
        return {
            "dilution_profiles": profiles,
            "notes": [
                "Shaken cocktails: ~20% dilution in 12 seconds",
                "Stirred cocktails: ~25% dilution in 30 seconds",
                "Built cocktails: ~15% dilution (minimal stirring)",
                "Frozen machines: ~35% dilution (machine creates ice)"
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve dilution profiles: {str(e)}")


@router.get("/cocktail-theory")
async def get_cocktail_theory():
    """
    Get core cocktail theory axioms and failure modes.
    
    Returns fundamental principles and common cocktail failures.
    """
    try:
        return {
            "axioms": engine.cocktail_axioms,
            "failure_modes": engine.failure_modes,
            "structural_pillars": [
                "Base Spirit: The foundation (40-60% of pre-dilution volume)",
                "Acid: Balance and brightness (citrus, stable acid, verjus)",
                "Sweet: Counterbalance to acid (simple syrup, agave, honey)",
                "Bitter: Complexity and depth (optional, bitters)",
                "Dilution: The fifth ingredient (ice melt, pre-dilution)"
            ],
            "production_principles": [
                "Consistency beats creativity under volume",
                "One perfect drink → 1,000 identical drinks",
                "Batching requires acid replacement and pre-dilution",
                "Ice is a variable, not a constant",
                "Measure everything in volume and weight"
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve cocktail theory: {str(e)}")


@router.get("/health")
async def health_check():
    """Bar Chef API health check"""
    try:
        return {
            "status": "operational",
            "engine": "BarChefEngine",
            "version": "1.0.0",
            "features": [
                "cocktail_design",
                "batch_production",
                "frozen_machine_specs",
                "draft_system_specs",
                "dilution_science",
                "structural_theory"
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")
