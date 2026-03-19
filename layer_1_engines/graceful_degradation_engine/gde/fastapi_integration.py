"""
FastAPI Integration Helpers

Plug-and-play setup for FastAPI applications with pre-configured signal collectors
and request extractors.
"""

from typing import Dict, Any, Optional
from fastapi import FastAPI, Request
from gde.middleware import GracefulDegradationMiddleware
from gde.engine import GracefulDegradationEngine
from gde.config import EngineConfig, SubscriptionTier


def attach_graceful_degradation(
    app: FastAPI,
    engine: Optional[GracefulDegradationEngine] = None,
    config: Optional[EngineConfig] = None,
    extract_request_data = None,
    extract_user_id = None,
    extract_subscription_tier = None,
) -> GracefulDegradationEngine:
    """
    Attach graceful degradation middleware to FastAPI app.
    
    Usage:
        app = FastAPI()
        engine = attach_graceful_degradation(app)
        
    Or with custom config:
        config = EngineConfig.default_config()
        engine = attach_graceful_degradation(app, config=config)
    
    Args:
        app: FastAPI application instance
        engine: Pre-configured GracefulDegradationEngine (optional)
        config: EngineConfig for creating new engine (optional)
        extract_request_data: Custom request data extractor
        extract_user_id: Custom user ID extractor
        extract_subscription_tier: Custom tier extractor
    
    Returns:
        GracefulDegradationEngine instance
    """
    
    # Create engine if not provided
    if engine is None:
        if config is None:
            config = EngineConfig.default_config()
        engine = GracefulDegradationEngine(config)
    
    # Add middleware
    app.add_middleware(
        GracefulDegradationMiddleware,
        engine=engine,
        extract_request_data=extract_request_data or llm_request_extractor,
        extract_user_id=extract_user_id or bearer_token_user_extractor,
        extract_subscription_tier=extract_subscription_tier or header_tier_extractor,
    )
    
    return engine


async def llm_request_extractor(request: Request) -> Dict[str, Any]:
    """
    Extract LLM API request payload from FastAPI request.
    
    Supports:
    - JSON body for POST requests
    - Query params for GET requests
    - Standard OpenAI-compatible format
    """
    
    if request.method == "POST":
        try:
            body = await request.json()
            return body
        except Exception:
            return {}
    
    # GET request - extract from query params
    return dict(request.query_params)


def bearer_token_user_extractor(request: Request) -> Optional[str]:
    """
    Extract user ID from Bearer token.
    
    Looks for:
    1. X-User-ID header
    2. User claim in JWT token
    3. Falls back to None
    """
    
    # Check explicit header
    user_id = request.headers.get("X-User-ID")
    if user_id:
        return user_id
    
    # Check Authorization header
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        # In production, decode JWT and extract user_id claim
        # For now, return token hash as user ID
        token = auth_header[7:]
        return f"user_{hash(token) % 1000000}"
    
    return None


def header_tier_extractor(request: Request) -> SubscriptionTier:
    """
    Extract subscription tier from X-Subscription-Tier header.
    
    Falls back to FREE if not specified or invalid.
    """
    
    tier_str = request.headers.get("X-Subscription-Tier", "free").upper()
    
    tier_mapping = {
        "FREE": SubscriptionTier.FREE,
        "BASIC": SubscriptionTier.BASIC,
        "PREMIUM": SubscriptionTier.PREMIUM,
        "ENTERPRISE": SubscriptionTier.ENTERPRISE,
    }
    
    return tier_mapping.get(tier_str, SubscriptionTier.FREE)


def create_health_endpoint(engine: GracefulDegradationEngine):
    """
    Create health check endpoint function.
    
    Usage:
        @app.get("/_health")
        async def health():
            return health_check(engine)
    """
    async def health_check():
        return engine.health_check()
    
    return health_check


def create_metrics_endpoint(engine: GracefulDegradationEngine):
    """
    Create metrics endpoint function.
    
    Usage:
        @app.get("/_metrics")
        async def metrics():
            return metrics_check(engine)
    """
    async def metrics_check():
        return engine.get_metrics()
    
    return metrics_check


def create_circuit_breaker_endpoint(engine: GracefulDegradationEngine):
    """
    Create circuit breaker status endpoint function.
    
    Usage:
        @app.get("/_circuits")
        async def circuits():
            return circuit_status(engine)
    """
    async def circuit_status():
        return engine.get_circuit_breaker_status()
    
    return circuit_status


def add_observability_endpoints(app: FastAPI, engine: GracefulDegradationEngine, prefix: str = "/_gde"):
    """
    Add all observability endpoints to the FastAPI app.
    
    Adds:
    - GET {prefix}/health - Health check
    - GET {prefix}/metrics - Metrics snapshot
    - GET {prefix}/circuits - Circuit breaker status
    
    Usage:
        add_observability_endpoints(app, engine)
    """
    
    @app.get(f"{prefix}/health")
    async def health():
        """Graceful Degradation Engine health check"""
        return engine.health_check()
    
    @app.get(f"{prefix}/metrics")
    async def metrics():
        """Graceful Degradation Engine metrics"""
        return engine.get_metrics()
    
    @app.get(f"{prefix}/circuits")
    async def circuits():
        """Circuit breaker status"""
        return engine.get_circuit_breaker_status()
    
    return app
