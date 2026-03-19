"""
FastAPI Chat Service Example

Demonstrates using the Graceful Degradation Engine as middleware in a
FastAPI-based LLM chat service.

Run:
    pip install fastapi uvicorn
    python examples/fastapi_chat_service.py
    
Test:
    curl -X POST http://localhost:8000/chat \
      -H "Content-Type: application/json" \
      -H "X-User-ID: user_alice" \
      -H "X-Subscription-Tier: premium" \
      -d '{"messages": [{"role": "user", "content": "Hello!"}]}'
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Optional
import uvicorn

from gde.fastapi_integration import (
    attach_graceful_degradation,
    add_observability_endpoints
)
from gde.config import EngineConfig


# Pydantic models
class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: List[Message]
    model: Optional[str] = "gpt-4"
    max_tokens: Optional[int] = 1000
    temperature: Optional[float] = 0.7


class ChatResponse(BaseModel):
    response: str
    model: str
    degraded: bool
    degradation_info: Optional[Dict] = None


# Create FastAPI app
app = FastAPI(
    title="LLM Chat Service with Graceful Degradation",
    description="Production-ready chat API with automatic degradation under load",
    version="1.2.0"
)

# Configure and attach graceful degradation
config = EngineConfig.default_config()
engine = attach_graceful_degradation(app, config=config)

# Add observability endpoints
add_observability_endpoints(app, engine, prefix="/_gde")


@app.post("/chat", response_model=ChatResponse)
async def chat(request: Request, chat_request: ChatRequest):
    """
    Chat endpoint with automatic graceful degradation.
    
    The middleware has already evaluated system state and applied any
    necessary degradations. Check request.state for degradation info.
    """
    
    # Check if request was degraded by middleware
    degraded = getattr(request.state, "degraded", False)
    degradation_info = getattr(request.state, "degradation_info", None)
    
    # Get modified request if available
    if hasattr(request.state, "modified_request"):
        # Use modified request (truncated, reduced tokens, etc.)
        modified = request.state.modified_request
        chat_request = ChatRequest(**modified)
    
    # Simulate LLM call (in production, call actual LLM API)
    if degraded:
        strategies = degradation_info.get("degradations_applied", [])
        
        # Handle different degradation strategies
        if "context_truncate" in strategies:
            response_text = "Response using truncated context. Full conversation history not available."
            model_used = chat_request.model
        
        elif "model_switch_fallback" in strategies:
            response_text = "Response from fallback model (lower quality)."
            model_used = "gpt-3.5-turbo"
        
        elif "output_length_reduce" in strategies:
            response_text = "Brief response due to system constraints."
            model_used = chat_request.model
        
        elif "feature_disable_optional" in strategies:
            response_text = "Response with reduced features (no formatting, no tools)."
            model_used = chat_request.model
        
        else:
            response_text = "Response with degraded capabilities."
            model_used = chat_request.model
    
    else:
        # Normal operation - full capabilities
        response_text = f"Full capability response to: {chat_request.messages[-1].content}"
        model_used = chat_request.model
    
    return ChatResponse(
        response=response_text,
        model=model_used,
        degraded=degraded,
        degradation_info=degradation_info
    )


@app.get("/")
async def root():
    """Root endpoint with service info"""
    return {
        "service": "LLM Chat with Graceful Degradation",
        "version": "1.2.0",
        "status": "operational",
        "endpoints": {
            "chat": "POST /chat",
            "health": "GET /_gde/health",
            "metrics": "GET /_gde/metrics",
            "circuits": "GET /_gde/circuits"
        }
    }


@app.get("/health")
async def health_check():
    """Application health check"""
    gde_health = engine.health_check()
    
    return {
        "service": "healthy",
        "degradation_engine": gde_health
    }


# Exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions with degradation info"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "degraded": getattr(request.state, "degraded", False)
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions"""
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc),
            "degraded": getattr(request.state, "degraded", False)
        }
    )


if __name__ == "__main__":
    print("=" * 80)
    print(" FastAPI Chat Service with Graceful Degradation")
    print("=" * 80)
    print()
    print("Starting server on http://localhost:8000")
    print()
    print("Endpoints:")
    print("  POST   /chat          - Chat with LLM (with degradation)")
    print("  GET    /              - Service info")
    print("  GET    /health        - Health check")
    print("  GET    /_gde/health   - Degradation engine health")
    print("  GET    /_gde/metrics  - Degradation engine metrics")
    print("  GET    /_gde/circuits - Circuit breaker status")
    print()
    print("Example curl:")
    print('  curl -X POST http://localhost:8000/chat \\')
    print('    -H "Content-Type: application/json" \\')
    print('    -H "X-User-ID: user_alice" \\')
    print('    -H "X-Subscription-Tier: premium" \\')
    print('    -d \'{"messages": [{"role": "user", "content": "Hello!"}]}\'')
    print()
    print("=" * 80)
    print()
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
