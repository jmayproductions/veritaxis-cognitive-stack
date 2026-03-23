"""
PixelLoRA SaaS Commercial Backend
FastAPI-based REST API for commercial pixel art asset generation service
Integrates with your master LoRA collection and subscription management
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import uuid
import json
import asyncio
from pathlib import Path

# Initialize FastAPI app
app = FastAPI(
    title="PixelLoRA SaaS API",
    description="AI-powered pixel art asset generation service",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Security
security = HTTPBearer()

# Enums for type safety
class ConsoleEra(str, Enum):
    ATARI_2600 = "Atari 2600 (4-color)"
    NES = "NES (16-color)"
    SNES = "SNES (54-color)" 
    PS1 = "PS1 (256-color)"

class AssetCategory(str, Enum):
    CHARACTER = "Character"
    ARCHITECTURE = "Architecture"
    VFX_EFFECTS = "VFX/Effects"
    GENERAL = "General"

class AnimationType(str, Enum):
    IDLE = "Idle"
    WALK = "Walk"
    RUN = "Run"
    ATTACK = "Attack"
    DEATH = "Death"
    SPECIAL = "Special"

class UserTier(str, Enum):
    HOBBYIST = "hobbyist"
    INDIE_DEV = "indie_developer"
    STUDIO_PRO = "studio_pro"
    ENTERPRISE = "enterprise"

class JobStatus(str, Enum):
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

# Pydantic models
class User(BaseModel):
    user_id: str
    email: str
    tier: UserTier
    generations_used: int = 0
    generations_limit: int
    created_at: datetime
    subscription_expires: datetime

class GenerationRequest(BaseModel):
    prompt: str
    asset_category: AssetCategory
    console_era: ConsoleEra
    animation_types: List[AnimationType]
    reference_image_url: Optional[str] = None
    custom_settings: Optional[Dict[str, Any]] = None

class GenerationJob(BaseModel):
    job_id: str
    user_id: str
    request: GenerationRequest
    status: JobStatus
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result_urls: Optional[List[str]] = None
    error_message: Optional[str] = None
    estimated_completion: Optional[datetime] = None

class GenerationResult(BaseModel):
    job_id: str
    status: JobStatus
    assets: Optional[List[Dict[str, Any]]] = None
    metadata: Optional[Dict[str, Any]] = None
    download_urls: Optional[List[str]] = None

# In-memory storage (replace with database in production)
users_db = {}
jobs_db = {}
job_queue = asyncio.Queue()

# Tier limits configuration
TIER_LIMITS = {
    UserTier.HOBBYIST: {
        "monthly_generations": 50,
        "max_resolution": 64,
        "max_animations": 2,
        "batch_size": 1,
        "priority": 3
    },
    UserTier.INDIE_DEV: {
        "monthly_generations": 200,
        "max_resolution": 256,
        "max_animations": 6,
        "batch_size": 10,
        "priority": 2
    },
    UserTier.STUDIO_PRO: {
        "monthly_generations": 1000,
        "max_resolution": 512,
        "max_animations": 6,
        "batch_size": 100,
        "priority": 1
    },
    UserTier.ENTERPRISE: {
        "monthly_generations": -1,  # Unlimited
        "max_resolution": 1024,
        "max_animations": 6,
        "batch_size": 1000,
        "priority": 0
    }
}

# Mock LoRA model selection (integrate with your LoRACollectionManager)
LORA_MODEL_MAPPING = {
    AssetCategory.CHARACTER: {
        "model_name": "animation_master_r256_loss0.2284_20250927.pth",
        "quality_grade": "A",
        "final_loss": 0.2284
    },
    AssetCategory.ARCHITECTURE: {
        "model_name": "architecture_master_r192_loss0.0767_20250927.pth", 
        "quality_grade": "A+",
        "final_loss": 0.0767
    },
    AssetCategory.VFX_EFFECTS: {
        "model_name": "vfx_master_r256_loss0.5563_20250927.pth",
        "quality_grade": "C", 
        "final_loss": 0.5563
    },
    AssetCategory.GENERAL: {
        "model_name": "character_master_r256_loss0.3505_20250927.pth",
        "quality_grade": "B",
        "final_loss": 0.3505
    }
}

# Authentication and authorization
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
    """Extract and validate user from JWT token."""
    # TODO: Implement proper JWT validation
    # For now, mock user authentication
    token = credentials.credentials
    
    # Mock user lookup (replace with JWT decode and database lookup)
    if token == "demo_hobbyist":
        return User(
            user_id="demo_user_1",
            email="demo@example.com", 
            tier=UserTier.HOBBYIST,
            generations_used=5,
            generations_limit=50,
            created_at=datetime.now() - timedelta(days=30),
            subscription_expires=datetime.now() + timedelta(days=30)
        )
    elif token == "demo_indie":
        return User(
            user_id="demo_user_2", 
            email="indie@example.com",
            tier=UserTier.INDIE_DEV,
            generations_used=45,
            generations_limit=200,
            created_at=datetime.now() - timedelta(days=15),
            subscription_expires=datetime.now() + timedelta(days=45)
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"}
        )

async def check_user_limits(user: User, request: GenerationRequest) -> bool:
    """Verify user hasn't exceeded their tier limits."""
    limits = TIER_LIMITS[user.tier]
    
    # Check monthly generation limit
    if limits["monthly_generations"] != -1:  # -1 = unlimited
        if user.generations_used >= limits["monthly_generations"]:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Monthly generation limit ({limits['monthly_generations']}) exceeded"
            )
    
    # Check animation count limit
    if len(request.animation_types) > limits["max_animations"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Too many animations requested. Tier limit: {limits['max_animations']}"
        )
    
    # Check subscription expiry
    if datetime.now() > user.subscription_expires:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="Subscription expired. Please renew to continue generating assets."
        )
    
    return True

# API Endpoints

@app.get("/")
async def root():
    """API status and information."""
    return {
        "service": "PixelLoRA SaaS API",
        "version": "1.0.0",
        "status": "operational",
        "timestamp": datetime.now().isoformat(),
        "available_endpoints": {
            "generate": "/generate/character-set",
            "status": "/generation/{job_id}/status", 
            "download": "/generation/{job_id}/download",
            "user_info": "/user/profile",
            "usage": "/user/usage"
        }
    }

@app.post("/generate/character-set", response_model=Dict[str, Any])
async def generate_character_set(
    request: GenerationRequest,
    background_tasks: BackgroundTasks,
    user: User = Depends(get_current_user)
):
    """Generate a complete character asset set from text prompt."""
    
    # Validate user limits
    await check_user_limits(user, request)
    
    # Create generation job
    job_id = str(uuid.uuid4())
    job = GenerationJob(
        job_id=job_id,
        user_id=user.user_id,
        request=request,
        status=JobStatus.QUEUED,
        created_at=datetime.now(),
        estimated_completion=datetime.now() + timedelta(minutes=5)  # Estimate based on tier
    )
    
    jobs_db[job_id] = job
    
    # Queue the job for background processing
    background_tasks.add_task(process_generation_job, job_id)
    
    # Update user usage
    users_db[user.user_id] = user
    user.generations_used += 1
    
    return {
        "job_id": job_id,
        "status": JobStatus.QUEUED,
        "estimated_completion": job.estimated_completion,
        "selected_model": LORA_MODEL_MAPPING[request.asset_category]["model_name"],
        "model_quality": LORA_MODEL_MAPPING[request.asset_category]["quality_grade"],
        "message": "Generation job queued successfully"
    }

@app.get("/generation/{job_id}/status", response_model=GenerationResult)
async def get_generation_status(job_id: str, user: User = Depends(get_current_user)):
    """Get the status of a generation job."""
    
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs_db[job_id]
    
    # Verify job belongs to user
    if job.user_id != user.user_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return GenerationResult(
        job_id=job_id,
        status=job.status,
        assets=None if job.status != JobStatus.COMPLETED else _create_demo_assets(job),
        metadata=_create_job_metadata(job) if job.status == JobStatus.COMPLETED else None,
        download_urls=job.result_urls
    )

@app.get("/generation/{job_id}/download")
async def download_assets(job_id: str, user: User = Depends(get_current_user)):
    """Download generated assets as a zip file."""
    
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs_db[job_id]
    
    if job.user_id != user.user_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    if job.status != JobStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Job not completed yet")
    
    # TODO: Implement actual file download
    return {
        "message": "Download ready",
        "job_id": job_id,
        "download_urls": job.result_urls or [],
        "format": "ZIP archive with PNG sequences, GIFs, and JSON metadata"
    }

@app.get("/user/profile")
async def get_user_profile(user: User = Depends(get_current_user)):
    """Get current user profile and subscription info."""
    limits = TIER_LIMITS[user.tier]
    
    return {
        "user_id": user.user_id,
        "email": user.email,
        "tier": user.tier,
        "subscription_expires": user.subscription_expires,
        "generations_used": user.generations_used,
        "generations_remaining": limits["monthly_generations"] - user.generations_used if limits["monthly_generations"] != -1 else "unlimited",
        "tier_limits": limits
    }

@app.get("/user/usage")
async def get_usage_statistics(user: User = Depends(get_current_user)):
    """Get user's generation history and usage statistics."""
    
    user_jobs = [job for job in jobs_db.values() if job.user_id == user.user_id]
    
    completed_jobs = [job for job in user_jobs if job.status == JobStatus.COMPLETED]
    failed_jobs = [job for job in user_jobs if job.status == JobStatus.FAILED]
    
    return {
        "total_generations": len(user_jobs),
        "completed": len(completed_jobs),
        "failed": len(failed_jobs),
        "current_month_usage": user.generations_used,
        "recent_jobs": [
            {
                "job_id": job.job_id,
                "created_at": job.created_at,
                "status": job.status,
                "prompt": job.request.prompt[:50] + "..." if len(job.request.prompt) > 50 else job.request.prompt
            }
            for job in sorted(user_jobs, key=lambda x: x.created_at, reverse=True)[:10]
        ]
    }

@app.get("/models/available")
async def get_available_models():
    """Get information about available LoRA models."""
    return {
        "models": LORA_MODEL_MAPPING,
        "selection_strategy": "automatic_based_on_category",
        "model_performance": {
            "architecture_master": "Best performing (0.0767 loss, Grade A+)",
            "animation_master": "Excellent quality (0.2284 loss, Grade A)", 
            "character_master": "Good quality (0.3505 loss, Grade B)",
            "vfx_master": "Functional (0.5563 loss, Grade C)"
        }
    }

# Background processing
async def process_generation_job(job_id: str):
    """Process a generation job in the background."""
    
    job = jobs_db[job_id]
    job.status = JobStatus.PROCESSING
    job.started_at = datetime.now()
    
    try:
        # TODO: Integrate with your beast_mode_trainer.py here
        # For now, simulate processing time
        await asyncio.sleep(30)  # Simulate generation time
        
        # Mock successful completion
        job.status = JobStatus.COMPLETED
        job.completed_at = datetime.now()
        job.result_urls = [
            f"/downloads/{job_id}/sprites.zip",
            f"/downloads/{job_id}/animations.zip",
            f"/downloads/{job_id}/metadata.json"
        ]
        
    except Exception as e:
        job.status = JobStatus.FAILED
        job.error_message = str(e)
        job.completed_at = datetime.now()

def _create_demo_assets(job: GenerationJob) -> List[Dict[str, Any]]:
    """Create demo asset data for completed jobs."""
    selected_model = LORA_MODEL_MAPPING[job.request.asset_category]
    
    assets = []
    for animation in job.request.animation_types:
        assets.append({
            "animation_type": animation,
            "file_format": "PNG sequence + GIF",
            "resolution": "64x64" if job.request.console_era == ConsoleEra.NES else "128x128",
            "frame_count": 8,
            "model_used": selected_model["model_name"],
            "quality_grade": selected_model["quality_grade"]
        })
    
    return assets

def _create_job_metadata(job: GenerationJob) -> Dict[str, Any]:
    """Create metadata for completed job."""
    return {
        "generation_settings": {
            "prompt": job.request.prompt,
            "console_era": job.request.console_era,
            "asset_category": job.request.asset_category,
            "model_used": LORA_MODEL_MAPPING[job.request.asset_category]["model_name"]
        },
        "processing_info": {
            "started_at": job.started_at,
            "completed_at": job.completed_at,
            "processing_time_seconds": (job.completed_at - job.started_at).total_seconds() if job.started_at and job.completed_at else None
        },
        "beast_mode_integration": "Ready for full pipeline integration"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)