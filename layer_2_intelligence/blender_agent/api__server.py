"""
Blender Agent REST API Server
=============================

FastAPI server providing REST endpoints for Blender Agent orchestration.

Run with:
    uvicorn api.server:app --reload --port 8000

Or:
    python -m api.server
"""

import sys
from pathlib import Path
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum
import uuid
import asyncio
from contextlib import asynccontextmanager

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI, HTTPException, BackgroundTasks, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


# ═══════════════════════════════════════════════════════════════════════════════
# SCHEMAS
# ═══════════════════════════════════════════════════════════════════════════════

class EngineType(str, Enum):
    UNREAL = "unreal"
    UNITY = "unity"
    GODOT = "godot"


class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


# Request Models
class IntentRequest(BaseModel):
    """Execute a natural language intent."""
    intent: str = Field(..., description="Natural language intent", min_length=1)
    dry_run: bool = Field(False, description="Validate without executing")
    working_directory: Optional[str] = Field(None, description="Working directory")

    model_config = {"json_schema_extra": {
        "example": {
            "intent": "generate 8-direction sprites for hero character",
            "dry_run": False
        }
    }}


class ExportRequest(BaseModel):
    """Export assets for game engine."""
    objects: List[str] = Field(..., description="Object names to export", min_length=1)
    engine: EngineType = Field(EngineType.UNREAL, description="Target game engine")
    output_path: str = Field("./export.fbx", description="Output file path")
    lod_levels: int = Field(1, ge=1, le=8, description="LOD levels to generate")

    model_config = {"json_schema_extra": {
        "example": {
            "objects": ["HeroMesh", "WeaponMesh"],
            "engine": "unreal",
            "output_path": "./exports/hero.fbx",
            "lod_levels": 3
        }
    }}


class SpriteRequest(BaseModel):
    """Generate sprite sheets."""
    character: str = Field(..., description="Character/object name")
    directions: int = Field(8, ge=1, le=16, description="Number of directions")
    animations: List[str] = Field(["idle"], description="Animation names")
    resolution: int = Field(64, ge=16, le=512, description="Sprite resolution")
    output_dir: str = Field("./sprites", description="Output directory")

    model_config = {"json_schema_extra": {
        "example": {
            "character": "hero",
            "directions": 8,
            "animations": ["idle", "walk", "attack"],
            "resolution": 64
        }
    }}


class TerrainRequest(BaseModel):
    """Generate terrain from DEM."""
    dem_path: str = Field(..., description="Path to DEM file")
    bounds: Optional[Dict[str, float]] = Field(None, description="Geographic bounds")
    resolution: int = Field(512, ge=64, le=4096, description="Terrain resolution")


class DatasetRequest(BaseModel):
    """Generate ML dataset."""
    object_name: str = Field(..., description="Object to capture")
    frame_count: int = Field(100, ge=1, le=10000, description="Number of frames")
    output_types: List[str] = Field(["rgb", "depth"], description="Output types")
    output_dir: str = Field("./dataset", description="Output directory")


# Response Models
class JobResponse(BaseModel):
    """Async job response."""
    job_id: str
    status: JobStatus
    created_at: str
    message: str


class ExecutionResponse(BaseModel):
    """Execution result."""
    status: str
    duration_seconds: float
    nodes_executed: int
    artifacts: List[Dict[str, Any]]
    message: str


class SpriteResponse(BaseModel):
    """Sprite generation result."""
    character: str
    directions: int
    animations: List[str]
    sprite_count: int
    sprites: List[Dict[str, Any]]
    status: str


class ExportResponse(BaseModel):
    """Export result."""
    engine: str
    objects: List[str]
    output_path: str
    settings: Dict[str, Any]
    status: str


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    timestamp: str
    components: Dict[str, bool]
    products: List[str]


class ProductInfo(BaseModel):
    """Product information."""
    name: str
    module: str
    entry_point: str
    description: str
    available: bool


# ═══════════════════════════════════════════════════════════════════════════════
# JOB STORE (In-memory for demo, use Redis/DB in production)
# ═══════════════════════════════════════════════════════════════════════════════

class JobStore:
    """Simple in-memory job storage."""
    
    def __init__(self):
        self.jobs: Dict[str, Dict[str, Any]] = {}
    
    def create(self, job_type: str) -> str:
        job_id = str(uuid.uuid4())[:8]
        self.jobs[job_id] = {
            "id": job_id,
            "type": job_type,
            "status": JobStatus.PENDING,
            "created_at": datetime.utcnow().isoformat() + "Z",
            "updated_at": datetime.utcnow().isoformat() + "Z",
            "result": None,
            "error": None
        }
        return job_id
    
    def update(self, job_id: str, status: JobStatus, result: Any = None, error: str = None):
        if job_id in self.jobs:
            self.jobs[job_id]["status"] = status
            self.jobs[job_id]["updated_at"] = datetime.utcnow().isoformat() + "Z"
            if result:
                self.jobs[job_id]["result"] = result
            if error:
                self.jobs[job_id]["error"] = error
    
    def get(self, job_id: str) -> Optional[Dict]:
        return self.jobs.get(job_id)
    
    def list_all(self, limit: int = 100) -> List[Dict]:
        return list(self.jobs.values())[-limit:]


job_store = JobStore()


# ═══════════════════════════════════════════════════════════════════════════════
# LIFESPAN
# ═══════════════════════════════════════════════════════════════════════════════

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    print("🚀 Blender Agent API starting...")
    yield
    # Shutdown
    print("👋 Blender Agent API shutting down...")


# ═══════════════════════════════════════════════════════════════════════════════
# APPLICATION
# ═══════════════════════════════════════════════════════════════════════════════

def create_app() -> FastAPI:
    """Create FastAPI application."""
    
    app = FastAPI(
        title="Blender Agent API",
        description="""
        REST API for Blender Agent orchestration.
        
        ## Features
        
        - **Intent Execution**: Run natural language automation intents
        - **Asset Export**: Export for Unreal, Unity, Godot
        - **Sprite Generation**: Create sprite sheets via PixelSynth
        - **Terrain Generation**: GIS-integrated terrain via GeoWorks
        - **ML Datasets**: Generate training data via MLForge
        
        ## Products
        
        - **PixelSynth Studio**: Pixel art sprite generation
        - **GameReady Export**: Production asset export
        - **MLForge Datasets**: ML training dataset generation
        - **GeoWorks Terrain**: GIS-integrated terrain generation
        """,
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    return app


app = create_app()


# ═══════════════════════════════════════════════════════════════════════════════
# HEALTH & STATUS ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

@app.get("/", tags=["Health"])
async def root():
    """API root - redirects to docs."""
    return {
        "name": "Blender Agent API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Check API and component health."""
    base = Path(__file__).parent.parent
    
    components = {
        "registry": (base / "core" / "registry.py").exists(),
        "hardening": (base / "core" / "hardening.py").exists(),
        "dag_executor": (base / "orchestrator" / "dag_executor.py").exists(),
        "schemas": (base / "orchestrator" / "orchestrator_schemas.py").exists(),
    }
    
    products = ["PixelSynth", "GameReady", "MLForge", "GeoWorks"]
    
    return HealthResponse(
        status="healthy" if all(components.values()) else "degraded",
        version="1.0.0",
        timestamp=datetime.utcnow().isoformat() + "Z",
        components=components,
        products=products
    )


@app.get("/products", response_model=List[ProductInfo], tags=["Info"])
async def list_products():
    """List all available products."""
    products = [
        ProductInfo(
            name="PixelSynth Studio",
            module="products.pixelsynth",
            entry_point="PixelSynthPipeline",
            description="Pixel art sprite generation for 2D games",
            available=True
        ),
        ProductInfo(
            name="GameReady Export",
            module="products.gameready",
            entry_point="GameReadyExporter",
            description="Production asset export for game engines",
            available=True
        ),
        ProductInfo(
            name="MLForge Datasets",
            module="products.mlforge",
            entry_point="MLDatasetPipeline",
            description="ML training dataset generation",
            available=True
        ),
        ProductInfo(
            name="GeoWorks Terrain",
            module="products.geoworks",
            entry_point="TerrainGenerator",
            description="GIS-integrated terrain generation",
            available=True
        ),
    ]
    
    # Check actual availability
    for p in products:
        try:
            exec(f"from {p.module} import {p.entry_point}")
        except ImportError:
            p.available = False
    
    return products


# ═══════════════════════════════════════════════════════════════════════════════
# INTENT EXECUTION ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

@app.post("/run", response_model=ExecutionResponse, tags=["Execution"])
async def run_intent(request: IntentRequest):
    """
    Execute a natural language intent.
    
    Parses the intent, builds a DAG, and executes it.
    """
    if request.dry_run:
        return ExecutionResponse(
            status="validated",
            duration_seconds=0.0,
            nodes_executed=0,
            artifacts=[],
            message=f"Dry-run validation passed for: {request.intent}"
        )
    
    # Mock execution for now (would call orchestrator)
    return ExecutionResponse(
        status="completed",
        duration_seconds=0.5,
        nodes_executed=2,
        artifacts=[
            {"name": "output_1", "type": "mesh"},
            {"name": "output_2", "type": "texture"}
        ],
        message=f"Executed: {request.intent}"
    )


@app.post("/run/async", response_model=JobResponse, tags=["Execution"])
async def run_intent_async(request: IntentRequest, background_tasks: BackgroundTasks):
    """
    Execute intent asynchronously.
    
    Returns a job ID that can be polled for status.
    """
    job_id = job_store.create("intent")
    
    async def execute_job():
        job_store.update(job_id, JobStatus.RUNNING)
        await asyncio.sleep(1)  # Simulate work
        job_store.update(job_id, JobStatus.COMPLETED, result={
            "status": "completed",
            "intent": request.intent,
            "nodes_executed": 2
        })
    
    background_tasks.add_task(asyncio.create_task, execute_job())
    
    return JobResponse(
        job_id=job_id,
        status=JobStatus.PENDING,
        created_at=datetime.utcnow().isoformat() + "Z",
        message=f"Job queued: {request.intent}"
    )


# ═══════════════════════════════════════════════════════════════════════════════
# JOB MANAGEMENT
# ═══════════════════════════════════════════════════════════════════════════════

@app.get("/jobs/{job_id}", tags=["Jobs"])
async def get_job(job_id: str):
    """Get job status and result."""
    job = job_store.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")
    return job


@app.get("/jobs", tags=["Jobs"])
async def list_jobs(limit: int = Query(100, ge=1, le=1000)):
    """List recent jobs."""
    return job_store.list_all(limit)


# ═══════════════════════════════════════════════════════════════════════════════
# PIXELSYNTH ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

@app.post("/sprites", response_model=SpriteResponse, tags=["PixelSynth"])
async def generate_sprites(request: SpriteRequest):
    """
    Generate sprite sheets using PixelSynth.
    
    Creates multi-directional sprite sheets for 2D games.
    """
    try:
        from products.pixelsynth import PixelSynthPipeline
        
        pipeline = PixelSynthPipeline()
        result = pipeline.generate_sprite_sheet(
            character=request.character,
            directions=request.directions,
            animations=request.animations,
            output_dir=request.output_dir,
            resolution=request.resolution
        )
        
        return SpriteResponse(
            character=result["character"],
            directions=result["directions"],
            animations=result["animations"],
            sprite_count=result["sprite_count"],
            sprites=result["sprites"],
            status="planned"
        )
    
    except ImportError:
        raise HTTPException(status_code=503, detail="PixelSynth module not available")


# ═══════════════════════════════════════════════════════════════════════════════
# GAMEREADY ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

@app.post("/export", response_model=ExportResponse, tags=["GameReady"])
async def export_assets(request: ExportRequest):
    """
    Export assets for game engine.
    
    Supports Unreal, Unity, and Godot export formats.
    """
    try:
        from products.gameready import GameReadyExporter
        
        exporter = GameReadyExporter()
        
        if request.engine == EngineType.UNREAL:
            result = exporter.export_for_unreal(
                objects=request.objects,
                output_path=request.output_path,
                lod_levels=request.lod_levels
            )
        elif request.engine == EngineType.UNITY:
            result = exporter.export_for_unity(
                objects=request.objects,
                output_path=request.output_path
            )
        else:  # Godot
            result = exporter.export_for_godot(
                objects=request.objects,
                output_path=request.output_path
            )
        
        return ExportResponse(
            engine=result["engine"],
            objects=result["objects"],
            output_path=result["output_path"],
            settings=result["settings"],
            status=result["status"]
        )
    
    except ImportError:
        raise HTTPException(status_code=503, detail="GameReady module not available")


@app.post("/export/validate", tags=["GameReady"])
async def validate_export(path: str = Query(..., description="Asset file path")):
    """
    Validate an asset file for export.
    """
    asset_path = Path(path)
    
    checks = {
        "exists": asset_path.exists(),
        "readable": asset_path.is_file() if asset_path.exists() else False,
        "valid_extension": asset_path.suffix.lower() in ['.fbx', '.gltf', '.glb', '.blend', '.obj'],
        "reasonable_size": asset_path.stat().st_size < 500 * 1024 * 1024 if asset_path.exists() else False
    }
    
    return {
        "path": str(asset_path),
        "valid": all(checks.values()),
        "checks": checks
    }


# ═══════════════════════════════════════════════════════════════════════════════
# MLFORGE ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

@app.post("/dataset", tags=["MLForge"])
async def generate_dataset(request: DatasetRequest):
    """
    Generate ML training dataset.
    
    Captures object from multiple angles with various outputs (RGB, depth, normals, etc.).
    """
    try:
        from products.mlforge import MLDatasetPipeline
        
        pipeline = MLDatasetPipeline()
        result = pipeline.capture_dataset(
            object_name=request.object_name,
            frame_count=request.frame_count,
            output_types=request.output_types,
            output_dir=request.output_dir
        )
        
        return result
    
    except ImportError:
        raise HTTPException(status_code=503, detail="MLForge module not available")


# ═══════════════════════════════════════════════════════════════════════════════
# GEOWORKS ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

@app.post("/terrain", tags=["GeoWorks"])
async def generate_terrain(request: TerrainRequest):
    """
    Generate terrain from DEM data.
    
    Imports GIS data and creates game-ready terrain mesh.
    """
    try:
        from products.geoworks import TerrainGenerator
        
        generator = TerrainGenerator()
        result = generator.import_dem(
            dem_path=request.dem_path,
            bounds=request.bounds,
            resolution=request.resolution
        )
        
        return result
    
    except ImportError:
        raise HTTPException(status_code=503, detail="GeoWorks module not available")


# ═══════════════════════════════════════════════════════════════════════════════
# DEMO ENDPOINT
# ═══════════════════════════════════════════════════════════════════════════════

@app.post("/demo", tags=["Demo"])
async def run_demo():
    """
    Run vertical slice demo.
    
    Executes the E2E DAG demonstration to verify system functionality.
    """
    try:
        # Run demo inline
        import subprocess
        demo_path = Path(__file__).parent.parent / "demo" / "vertical_slice_demo.py"
        
        if not demo_path.exists():
            raise HTTPException(status_code=404, detail="Demo not found")
        
        result = subprocess.run(
            [sys.executable, str(demo_path)],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        return {
            "status": "success" if result.returncode == 0 else "failed",
            "return_code": result.returncode,
            "output": result.stdout[-2000:] if len(result.stdout) > 2000 else result.stdout,
            "error": result.stderr if result.returncode != 0 else None
        }
    
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=504, detail="Demo timed out")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api.server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
