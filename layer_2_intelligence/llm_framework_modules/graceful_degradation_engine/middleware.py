"""
FastAPI Middleware for Graceful Degradation

Centralized degradation logic with per-request enforcement.
Provides deterministic behavior under load with explicit user signaling.
"""

from typing import Callable, Optional, Dict, Any
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from gde.engine import GracefulDegradationEngine
from gde.config import StrategyType, Severity, SubscriptionTier, Priority


class GracefulDegradationMiddleware(BaseHTTPMiddleware):
    """
    FastAPI middleware for graceful degradation.
    
    Intercepts requests, evaluates system state, applies degradation strategies,
    and enriches request state for downstream handlers.
    
    Usage:
        app = FastAPI()
        engine = GracefulDegradationEngine(config)
        app.add_middleware(
            GracefulDegradationMiddleware,
            engine=engine,
            extract_request_data=custom_extractor
        )
    """
    
    def __init__(
        self,
        app,
        engine: GracefulDegradationEngine,
        extract_request_data: Optional[Callable[[Request], Dict[str, Any]]] = None,
        extract_user_id: Optional[Callable[[Request], Optional[str]]] = None,
        extract_subscription_tier: Optional[Callable[[Request], SubscriptionTier]] = None,
    ):
        """
        Initialize middleware.
        
        Args:
            app: FastAPI application
            engine: GracefulDegradationEngine instance
            extract_request_data: Function to extract LLM request payload from HTTP request
            extract_user_id: Function to extract user ID from request
            extract_subscription_tier: Function to extract subscription tier from request
        """
        super().__init__(app)
        self.engine = engine
        self.extract_request_data = extract_request_data or self._default_extract_request_data
        self.extract_user_id = extract_user_id or self._default_extract_user_id
        self.extract_subscription_tier = extract_subscription_tier or self._default_extract_tier
    
    async def dispatch(self, request: Request, call_next):
        """
        Process request through degradation engine.
        
        Flow:
        1. Extract request metadata
        2. Evaluate degradation via engine
        3. Apply strategy (reject, modify, queue, warn)
        4. Enrich request.state for downstream handlers
        5. Return response or continue
        """
        
        # Generate request ID
        request_id = request.headers.get("X-Request-ID", f"req_{id(request)}")
        
        # Extract request data
        try:
            request_payload = await self.extract_request_data(request)
        except Exception as e:
            # Failed to parse request - let it through for normal error handling
            return await call_next(request)
        
        # Extract context
        user_id = self.extract_user_id(request)
        subscription_tier = self.extract_subscription_tier(request)
        
        # Build context kwargs
        context_kwargs = {
            "subscription_tier": subscription_tier,
            "priority": self._infer_priority(request),
            "estimated_tokens": int(request.headers.get("X-Estimated-Tokens", 0)),
            "estimated_cost_usd": float(request.headers.get("X-Estimated-Cost", 0.0)),
            "accept_async": request.headers.get("X-Accept-Async", "false").lower() == "true",
            "allow_fallback": request.headers.get("X-Allow-Fallback", "true").lower() == "true",
        }
        
        # Evaluate degradation
        result = self.engine.handle_request(
            request_id=request_id,
            request_payload=request_payload,
            user_id=user_id,
            context_kwargs=context_kwargs
        )
        
        # Enrich request state
        request.state.degradation_result = result
        request.state.degraded = result.get("degraded", False)
        request.state.degradation_info = result.get("degradation_info")
        
        # Handle different result types
        
        # HARD STOP - Service unavailable (fail-secure, all models down, etc.)
        if not result["success"] and result.get("error") in ["hard_stop", "auth_fail_secure", "audit_fail_secure"]:
            return JSONResponse(
                status_code=503,
                content={
                    "error": "Service temporarily unavailable due to system constraints",
                    "degraded": True,
                    "request_id": request_id,
                    "retry_after": 60
                },
                headers={
                    "X-Degraded": "hard_stop",
                    "X-Request-ID": request_id,
                    "Retry-After": "60"
                }
            )
        
        # REJECTION - Cost limit, queue full, overload shedding
        if not result["success"] and result.get("response"):
            response_data = result["response"]
            status_code = response_data.get("http_status", 503)
            
            return JSONResponse(
                status_code=status_code,
                content={
                    **response_data,
                    "request_id": request_id
                },
                headers={
                    "X-Degraded": "rejected",
                    "X-Request-ID": request_id,
                    "Retry-After": str(response_data.get("retry_after", 60))
                }
            )
        
        # QUEUED - Request queued for async processing
        if result.get("response", {}).get("status") == "queued":
            response_data = result["response"]
            return JSONResponse(
                status_code=202,
                content={
                    **response_data,
                    "request_id": request_id
                },
                headers={
                    "X-Degraded": "queued",
                    "X-Request-ID": request_id,
                    "X-Queue-Position": str(response_data.get("queue_position", 0))
                }
            )
        
        # CACHE HIT - Returning cached response
        if result.get("response", {}).get("cache_hit"):
            return JSONResponse(
                status_code=200,
                content={
                    **result["response"],
                    "request_id": request_id,
                    "warning": "Response served from cache due to degradation"
                },
                headers={
                    "X-Degraded": "cache_hit",
                    "X-Request-ID": request_id,
                    "X-Cache": "HIT"
                }
            )
        
        # MODIFIED REQUEST - Continue with degraded request
        if result.get("modified_request"):
            # Store modified request for downstream handler
            request.state.modified_request = result["modified_request"]
            request.state.original_request = request_payload
        
        # Continue to endpoint handler
        response = await call_next(request)
        
        # Add degradation headers if applicable
        if result.get("degraded"):
            info = result.get("degradation_info", {})
            response.headers["X-Degraded"] = "true"
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Degradation-Severity"] = str(info.get("severity", ""))
            
            strategies = info.get("degradations_applied", [])
            if strategies:
                response.headers["X-Degradation-Strategies"] = ",".join(strategies)
            
            # Add user-visible warning header
            response.headers["X-Degradation-Warning"] = self._get_warning_message(info)
        
        return response
    
    @staticmethod
    def _default_extract_request_data(request: Request) -> Dict[str, Any]:
        """Default request data extractor - override for custom logic"""
        return {}
    
    @staticmethod
    def _default_extract_user_id(request: Request) -> Optional[str]:
        """Default user ID extractor - override for custom auth"""
        return request.headers.get("X-User-ID")
    
    @staticmethod
    def _default_extract_tier(request: Request) -> SubscriptionTier:
        """Default subscription tier extractor - override for custom logic"""
        tier_str = request.headers.get("X-Subscription-Tier", "free").upper()
        try:
            return SubscriptionTier[tier_str]
        except KeyError:
            return SubscriptionTier.FREE
    
    @staticmethod
    def _infer_priority(request: Request) -> Priority:
        """Infer request priority from headers"""
        priority_str = request.headers.get("X-Priority", "normal").upper()
        try:
            return Priority[priority_str]
        except KeyError:
            return Priority.NORMAL
    
    @staticmethod
    def _get_warning_message(degradation_info: Dict) -> str:
        """Generate user-facing warning message"""
        severity = degradation_info.get("severity")
        strategies = degradation_info.get("degradations_applied", [])
        
        if not strategies:
            return "Service operating normally"
        
        # Severity-based messages
        if severity == "0":  # P0
            return "Critical: Service degraded, guaranteed SLA affected"
        elif severity == "1":  # P1
            return "Warning: Service degraded, quality reduced"
        elif severity == "2":  # P2
            return "Notice: Service degraded, marginal impact"
        elif severity == "3":  # P3
            return "Info: Internal adjustments, no visible impact"
        else:
            return "Service operating with adjustments"
