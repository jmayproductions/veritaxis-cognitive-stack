#!/usr/bin/env python3
"""
Production LoRA API Service - Enterprise REST API for A-grade Models

High-performance FastAPI service with authentication, rate limiting,
monitoring, and comprehensive production features.
"""

import os
import asyncio
import time
import uuid
import json
import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Any
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends, status, BackgroundTasks
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, validator
import uvicorn

from production_model_system import (
    ProductionModelRegistry, 
    PredictionRequest, 
    PredictionResponse,
    ModelMetadata
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ProductionAPI")

# Global model registry
model_registry: Optional[ProductionModelRegistry] = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown"""
    global model_registry
    
    # Startup
    logger.info("🚀 Starting Production LoRA API Service")
    model_registry = ProductionModelRegistry()
    logger.info(f"📊 Loaded {len(model_registry.list_models())} production models")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down Production LoRA API Service")

# Create FastAPI app
app = FastAPI(
    title="Production LoRA API",
    description="Enterprise-grade API for A-grade LoRA model inference",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Authentication
security = HTTPBearer()

# Rate limiting storage
rate_limit_storage: Dict[str, List[float]] = {}

class PredictionRequestAPI(BaseModel):
    """API request model for predictions"""
    visual_features: List[float] = Field(..., min_items=1536, max_items=1536)
    semantic_features: List[float] = Field(..., min_items=64, max_items=64)
    movement_features: List[float] = Field(..., min_items=32, max_items=32)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    @validator('visual_features', 'semantic_features', 'movement_features')
    def validate_features(cls, v):
        """Validate feature values"""
        if not all(isinstance(x, (int, float)) for x in v):
            raise ValueError("All features must be numeric")
        if any(not (-100 <= x <= 100) for x in v):
            raise ValueError("Feature values must be between -100 and 100")
        return v

class PredictionResponseAPI(BaseModel):
    """API response model for predictions"""
    request_id: str
    prediction: List[float]
    confidence: float = Field(..., ge=0.0, le=1.0)
    processing_time_ms: float
    model_id: str
    model_version: str
    timestamp: str
    status: str

class HealthCheckResponse(BaseModel):
    """Health check response model"""
    status: str
    timestamp: str
    models_healthy: int
    models_total: int
    uptime_seconds: float
    system_info: Dict[str, Any]

class ModelInfoResponse(BaseModel):
    """Model information response"""
    model_id: str
    name: str
    version: str
    architecture: str
    training_sensitivity: float
    validation_grade: str
    created_at: str
    tags: List[str]
    performance_metrics: Dict[str, float]

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """Simple authentication - replace with proper auth in production"""
    # For demo purposes, accept any token that starts with "prod_"
    if not credentials.credentials.startswith("prod_"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return credentials.credentials

async def check_rate_limit(user_token: str, limit: int = 100, window: int = 60):
    """Rate limiting - 100 requests per minute by default"""
    current_time = time.time()
    
    if user_token not in rate_limit_storage:
        rate_limit_storage[user_token] = []
    
    # Clean old requests outside the window
    rate_limit_storage[user_token] = [
        timestamp for timestamp in rate_limit_storage[user_token]
        if current_time - timestamp < window
    ]
    
    # Check if limit exceeded
    if len(rate_limit_storage[user_token]) >= limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Max {limit} requests per {window} seconds"
        )
    
    # Add current request
    rate_limit_storage[user_token].append(current_time)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Production LoRA API Service",
        "version": "1.0.0",
        "status": "operational",
        "docs": "/docs"
    }

@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """Comprehensive health check"""
    global model_registry
    
    if model_registry is None:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    # Check all models
    health_results = model_registry.health_check_all()
    healthy_models = sum(1 for result in health_results.values() 
                        if result.get('status') == 'healthy')
    
    import psutil
    
    return HealthCheckResponse(
        status="healthy" if healthy_models > 0 else "degraded",
        timestamp=datetime.now(timezone.utc).isoformat(),
        models_healthy=healthy_models,
        models_total=len(health_results),
        uptime_seconds=time.time() - app.extra.get('start_time', time.time()) 
                     if hasattr(app, 'extra') else 0,
        system_info={
            "cpu_usage": psutil.cpu_percent(),
            "memory_usage": psutil.virtual_memory().percent,
            "disk_usage": psutil.disk_usage('/').percent if os.name != 'nt' else psutil.disk_usage('C:').percent,
            "gpu_available": False,  # Implement GPU detection if needed
        }
    )

@app.get("/models", response_model=List[ModelInfoResponse])
async def list_models(user: str = Depends(get_current_user)):
    """List all available models"""
    global model_registry
    
    if model_registry is None:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    models = model_registry.list_models()
    
    return [
        ModelInfoResponse(
            model_id=model.model_id,
            name=model.name,
            version=model.version,
            architecture=model.architecture,
            training_sensitivity=model.training_sensitivity,
            validation_grade=model.validation_grade,
            created_at=model.created_at,
            tags=model.tags,
            performance_metrics=model.performance_metrics
        )
        for model in models
    ]

@app.get("/models/{model_id}", response_model=ModelInfoResponse)
async def get_model_info(model_id: str, user: str = Depends(get_current_user)):
    """Get specific model information"""
    global model_registry
    
    if model_registry is None:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    model_wrapper = model_registry.get_model(model_id)
    if not model_wrapper:
        raise HTTPException(status_code=404, detail="Model not found")
    
    metadata = model_wrapper.metadata
    
    return ModelInfoResponse(
        model_id=metadata.model_id,
        name=metadata.name,
        version=metadata.version,
        architecture=metadata.architecture,
        training_sensitivity=metadata.training_sensitivity,
        validation_grade=metadata.validation_grade,
        created_at=metadata.created_at,
        tags=metadata.tags,
        performance_metrics=metadata.performance_metrics
    )

@app.post("/models/{model_id}/predict", response_model=PredictionResponseAPI)
async def predict(
    model_id: str,
    request: PredictionRequestAPI,
    background_tasks: BackgroundTasks,
    user: str = Depends(get_current_user)
):
    """Make prediction with specified model"""
    global model_registry
    
    # Rate limiting
    await check_rate_limit(user)
    
    if model_registry is None:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    # Get model
    model_wrapper = model_registry.get_model(model_id)
    if not model_wrapper:
        raise HTTPException(status_code=404, detail="Model not found")
    
    # Create prediction request
    prediction_request = PredictionRequest(
        request_id=str(uuid.uuid4()),
        visual_features=request.visual_features,
        semantic_features=request.semantic_features,
        movement_features=request.movement_features,
        metadata=request.metadata,
        timestamp=datetime.now(timezone.utc).isoformat()
    )
    
    # Make prediction
    response = model_wrapper.predict(prediction_request)
    
    # Log prediction (background task)
    background_tasks.add_task(
        log_prediction,
        user, model_id, prediction_request.request_id, response.status
    )
    
    if response.status == "error":
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {response.error_message}"
        )
    
    return PredictionResponseAPI(
        request_id=response.request_id,
        prediction=response.prediction,
        confidence=response.confidence,
        processing_time_ms=response.processing_time_ms,
        model_id=response.model_id,
        model_version=response.model_version,
        timestamp=response.timestamp,
        status=response.status
    )

@app.get("/models/{model_id}/health")
async def model_health(model_id: str, user: str = Depends(get_current_user)):
    """Check specific model health"""
    global model_registry
    
    if model_registry is None:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    model_wrapper = model_registry.get_model(model_id)
    if not model_wrapper:
        raise HTTPException(status_code=404, detail="Model not found")
    
    return model_wrapper.health_check()

@app.get("/models/{model_id}/metrics")
async def model_metrics(model_id: str, user: str = Depends(get_current_user)):
    """Get model performance metrics"""
    global model_registry
    
    if model_registry is None:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    model_wrapper = model_registry.get_model(model_id)
    if not model_wrapper:
        raise HTTPException(status_code=404, detail="Model not found")
    
    return model_wrapper.get_metrics()

@app.post("/models/{model_id}/predict/batch")
async def batch_predict(
    model_id: str,
    requests: List[PredictionRequestAPI],
    background_tasks: BackgroundTasks,
    user: str = Depends(get_current_user)
):
    """Batch prediction endpoint"""
    global model_registry
    
    # Enhanced rate limiting for batch requests
    await check_rate_limit(user, limit=10, window=60)
    
    if len(requests) > 100:  # Batch size limit
        raise HTTPException(
            status_code=400,
            detail="Batch size cannot exceed 100 requests"
        )
    
    if model_registry is None:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    model_wrapper = model_registry.get_model(model_id)
    if not model_wrapper:
        raise HTTPException(status_code=404, detail="Model not found")
    
    # Process batch
    responses = []
    for req in requests:
        prediction_request = PredictionRequest(
            request_id=str(uuid.uuid4()),
            visual_features=req.visual_features,
            semantic_features=req.semantic_features,
            movement_features=req.movement_features,
            metadata=req.metadata,
            timestamp=datetime.now(timezone.utc).isoformat()
        )
        
        response = model_wrapper.predict(prediction_request)
        responses.append(response)
    
    # Log batch prediction
    background_tasks.add_task(
        log_batch_prediction,
        user, model_id, len(requests), len([r for r in responses if r.status == "success"])
    )
    
    return responses

async def log_prediction(user: str, model_id: str, request_id: str, status: str):
    """Background task to log predictions"""
    log_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "user": user,
        "model_id": model_id,
        "request_id": request_id,
        "status": status
    }
    
    # Write to log file (in production, use proper logging service)
    with open("prediction_logs.jsonl", "a") as f:
        f.write(json.dumps(log_entry) + "\n")

async def log_batch_prediction(user: str, model_id: str, total_requests: int, successful: int):
    """Background task to log batch predictions"""
    log_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "user": user,
        "model_id": model_id,
        "type": "batch",
        "total_requests": total_requests,
        "successful": successful,
        "failed": total_requests - successful
    }
    
    with open("prediction_logs.jsonl", "a") as f:
        f.write(json.dumps(log_entry) + "\n")

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler"""
    logger.error(f"HTTP Exception: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status_code": exc.status_code
        }
    )

# Store app start time for uptime calculation
app.extra = {"start_time": time.time()}

if __name__ == "__main__":
    print("🚀 Starting Production LoRA API Service")
    print("=" * 50)
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🔍 Health Check: http://localhost:8000/health")
    print("🔑 Authentication: Bearer token starting with 'prod_'")
    print("📈 Rate Limits: 100 requests/minute per user")
    print("💡 Example token: prod_demo_token_12345")
    
    uvicorn.run(
        "production_api_service:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )