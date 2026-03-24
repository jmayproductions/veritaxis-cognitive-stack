"""
Security Headers Middleware - Production-grade HTTP security.

Implements security headers to protect against common web vulnerabilities.
"""

from typing import Callable, Dict, Optional
from fastapi import Request, Response
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
import secrets


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """
    Adds security headers to all HTTP responses.
    
    Headers added:
    - X-Content-Type-Options: nosniff
    - X-Frame-Options: DENY
    - X-XSS-Protection: 1; mode=block
    - Strict-Transport-Security: max-age=31536000; includeSubDomains
    - Content-Security-Policy: strict CSP policy
    - Referrer-Policy: strict-origin-when-cross-origin
    - Permissions-Policy: restrictive permissions
    """
    
    def __init__(
        self,
        app: ASGIApp,
        enable_hsts: bool = True,
        enable_csp: bool = True,
        csp_policy: Optional[str] = None
    ):
        """
        Initialize security headers middleware.
        
        Args:
            app: ASGI application
            enable_hsts: Enable HTTP Strict Transport Security
            enable_csp: Enable Content Security Policy
            csp_policy: Custom CSP policy (uses default if None)
        """
        super().__init__(app)
        self.enable_hsts = enable_hsts
        self.enable_csp = enable_csp
        self.csp_policy = csp_policy or self._default_csp_policy()
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Add security headers to response."""
        response = await call_next(request)
        
        # X-Content-Type-Options: Prevent MIME type sniffing
        response.headers["X-Content-Type-Options"] = "nosniff"
        
        # X-Frame-Options: Prevent clickjacking
        response.headers["X-Frame-Options"] = "DENY"
        
        # X-XSS-Protection: Enable XSS filtering (legacy browsers)
        response.headers["X-XSS-Protection"] = "1; mode=block"
        
        # Strict-Transport-Security: Force HTTPS
        if self.enable_hsts:
            response.headers["Strict-Transport-Security"] = (
                "max-age=31536000; includeSubDomains; preload"
            )
        
        # Content-Security-Policy: Restrict resource loading
        if self.enable_csp:
            response.headers["Content-Security-Policy"] = self.csp_policy
        
        # Referrer-Policy: Control referrer information
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        # Permissions-Policy: Restrict browser features
        response.headers["Permissions-Policy"] = (
            "geolocation=(), microphone=(), camera=(), "
            "payment=(), usb=(), magnetometer=(), gyroscope=(), "
            "accelerometer=(), ambient-light-sensor=()"
        )
        
        # X-Permitted-Cross-Domain-Policies: Restrict cross-domain policies
        response.headers["X-Permitted-Cross-Domain-Policies"] = "none"
        
        # Remove potentially sensitive headers
        response.headers.pop("Server", None)
        response.headers.pop("X-Powered-By", None)
        
        return response
    
    def _default_csp_policy(self) -> str:
        """Generate default Content Security Policy."""
        return (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: https:; "
            "font-src 'self' data:; "
            "connect-src 'self'; "
            "frame-ancestors 'none'; "
            "base-uri 'self'; "
            "form-action 'self'; "
            "upgrade-insecure-requests"
        )


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Rate limiting middleware for FastAPI.
    
    Integrates with TenantRateLimiter to enforce rate limits.
    """
    
    def __init__(self, app: ASGIApp):
        """Initialize rate limit middleware."""
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Check rate limits before processing request."""
        from llm_framework.security.rate_limiter import get_rate_limiter, RateLimitViolation
        from llm_framework.security.tenant_identity import TenantContext
        
        # Try to get tenant from request
        tenant_id = request.headers.get("X-Tenant-ID")
        
        if tenant_id:
            from llm_framework.security.tenant_identity import TenantIdentity
            
            tenant = TenantIdentity(tenant_id=tenant_id)
            
            with TenantContext.activate(tenant):
                try:
                    # Check rate limit
                    rate_limiter = get_rate_limiter()
                    rate_limiter.check_rate_limit(operation=request.url.path)
                    
                    # Process request
                    response = await call_next(request)
                    
                    # Add rate limit headers
                    remaining = rate_limiter.get_remaining()
                    response.headers["X-RateLimit-Limit"] = str(
                        rate_limiter.default_config.requests_per_minute
                    )
                    response.headers["X-RateLimit-Remaining"] = str(
                        remaining.get("per_minute", 0)
                    )
                    
                    return response
                    
                except RateLimitViolation as e:
                    # Rate limit exceeded
                    return Response(
                        content=str(e),
                        status_code=429,
                        headers={
                            "Retry-After": str(e.retry_after_seconds),
                            "X-RateLimit-Limit": str(e.limit),
                            "X-RateLimit-Remaining": "0",
                        }
                    )
        
        # No tenant ID, allow request (will be caught by tenant enforcement)
        return await call_next(request)


class CorrelationIDMiddleware(BaseHTTPMiddleware):
    """
    Adds correlation IDs to requests for distributed tracing.
    
    Extracts or generates correlation IDs and adds to request context.
    """
    
    def __init__(self, app: ASGIApp):
        """Initialize correlation ID middleware."""
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Add correlation ID to request."""
        from llm_framework.observability.request_tracing import (
            extract_correlation_id,
            get_tracer,
        )
        
        # Extract or generate correlation ID
        correlation_id = extract_correlation_id(dict(request.headers))
        
        if not correlation_id:
            correlation_id = self._generate_correlation_id()
        
        # Start trace
        tracer = get_tracer()
        
        with tracer.start_trace(
            operation=f"{request.method} {request.url.path}",
            trace_id=correlation_id
        ) as trace:
            # Add request metadata
            trace.set_metadata("method", request.method)
            trace.set_metadata("path", request.url.path)
            trace.set_metadata("client_host", request.client.host if request.client else None)
            
            # Process request
            response = await call_next(request)
            
            # Add correlation ID to response
            response.headers["X-Correlation-ID"] = correlation_id
            response.headers["X-Request-ID"] = correlation_id
            
            return response
    
    def _generate_correlation_id(self) -> str:
        """Generate random correlation ID."""
        return secrets.token_urlsafe(16)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """
    Logs all HTTP requests with structured logging.
    
    Includes timing, status codes, and correlation IDs.
    """
    
    def __init__(self, app: ASGIApp):
        """Initialize request logging middleware."""
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Log request and response."""
        import time
        import logging
        from llm_framework.observability.request_tracing import get_correlation_id
        
        logger = logging.getLogger("llm_framework.api")
        
        # Record start time
        start_time = time.time()
        
        # Get correlation ID
        correlation_id = get_correlation_id()
        
        # Log request
        logger.info(
            f"Request started",
            extra={
                "correlation_id": correlation_id,
                "method": request.method,
                "path": request.url.path,
                "client": request.client.host if request.client else None,
            }
        )
        
        # Process request
        try:
            response = await call_next(request)
            
            # Calculate duration
            duration_ms = (time.time() - start_time) * 1000
            
            # Log response
            logger.info(
                f"Request completed",
                extra={
                    "correlation_id": correlation_id,
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": response.status_code,
                    "duration_ms": duration_ms,
                }
            )
            
            # Add timing header
            response.headers["X-Response-Time"] = f"{duration_ms:.2f}ms"
            
            return response
            
        except Exception as e:
            # Log error
            duration_ms = (time.time() - start_time) * 1000
            
            logger.error(
                f"Request failed",
                extra={
                    "correlation_id": correlation_id,
                    "method": request.method,
                    "path": request.url.path,
                    "duration_ms": duration_ms,
                    "error": str(e),
                    "error_type": type(e).__name__,
                }
            )
            
            raise


def configure_cors(
    app,
    allow_origins: list = None,
    allow_credentials: bool = True,
    allow_methods: list = None,
    allow_headers: list = None
):
    """
    Configure CORS middleware.
    
    Args:
        app: FastAPI application
        allow_origins: List of allowed origins (default: localhost only)
        allow_credentials: Allow credentials
        allow_methods: Allowed HTTP methods
        allow_headers: Allowed headers
    """
    if allow_origins is None:
        allow_origins = [
            "http://localhost:3000",
            "http://localhost:8000",
            "http://127.0.0.1:3000",
            "http://127.0.0.1:8000",
        ]
    
    if allow_methods is None:
        allow_methods = ["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"]
    
    if allow_headers is None:
        allow_headers = [
            "Content-Type",
            "Authorization",
            "X-Tenant-ID",
            "X-Correlation-ID",
            "X-Request-ID",
        ]
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allow_origins,
        allow_credentials=allow_credentials,
        allow_methods=allow_methods,
        allow_headers=allow_headers,
        expose_headers=["X-Correlation-ID", "X-Request-ID", "X-Response-Time"],
    )


def add_security_middleware(app, enable_hsts: bool = False, enable_rate_limiting: bool = True):
    """
    Add all security middleware to FastAPI app.
    
    Args:
        app: FastAPI application
        enable_hsts: Enable HSTS (requires HTTPS in production)
        enable_rate_limiting: Enable rate limiting
    """
    # Order matters - outermost middleware added first
    
    # 1. Security headers (outermost)
    app.add_middleware(
        SecurityHeadersMiddleware,
        enable_hsts=enable_hsts,
        enable_csp=True
    )
    
    # 2. Request logging
    app.add_middleware(RequestLoggingMiddleware)
    
    # 3. Correlation ID tracking
    app.add_middleware(CorrelationIDMiddleware)
    
    # 4. Rate limiting
    if enable_rate_limiting:
        app.add_middleware(RateLimitMiddleware)
    
    # 5. CORS (innermost, closest to routes)
    configure_cors(app)


__all__ = [
    'SecurityHeadersMiddleware',
    'RateLimitMiddleware',
    'CorrelationIDMiddleware',
    'RequestLoggingMiddleware',
    'configure_cors',
    'add_security_middleware',
]
