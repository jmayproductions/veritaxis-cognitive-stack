"""
FastAPI endpoints for health checks and monitoring.

Provides HTTP endpoints for health, readiness, and metrics.
"""

from fastapi import APIRouter, Response, status
from fastapi.responses import JSONResponse
from typing import Dict, Any

from llm_framework.monitoring import get_health_checker, HealthStatus

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/")
@router.get("/health")
async def health_check() -> Dict[str, Any]:
    """
    Health check endpoint.
    
    Returns overall system health status including all components.
    
    Returns:
        Health status with component details
    """
    checker = get_health_checker()
    health = await checker.check_health()
    
    status_code = {
        HealthStatus.HEALTHY: status.HTTP_200_OK,
        HealthStatus.DEGRADED: status.HTTP_200_OK,  # Still operational
        HealthStatus.UNHEALTHY: status.HTTP_503_SERVICE_UNAVAILABLE,
    }[health.status]
    
    return JSONResponse(
        status_code=status_code,
        content=health.to_dict()
    )


@router.get("/ready")
@router.get("/readiness")
async def readiness_check() -> Dict[str, Any]:
    """
    Readiness check endpoint (for Kubernetes).
    
    Returns whether the service is ready to accept traffic.
    
    Returns:
        Readiness status
    """
    checker = get_health_checker()
    is_ready = checker.check_readiness()
    
    if is_ready:
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"status": "ready"}
        )
    else:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "not_ready"}
        )


@router.get("/live")
@router.get("/liveness")
async def liveness_check() -> Dict[str, Any]:
    """
    Liveness check endpoint (for Kubernetes).
    
    Returns whether the service is alive.
    
    Returns:
        Liveness status
    """
    checker = get_health_checker()
    is_alive = checker.check_liveness()
    
    if is_alive:
        return {"status": "alive"}
    else:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "dead"}
        )


@router.get("/version")
async def version_info() -> Dict[str, str]:
    """
    Get version information.
    
    Returns:
        Version details
    """
    checker = get_health_checker()
    return {
        "version": checker.version,
        "framework": "llm_framework",
    }


@router.get("/metrics")
async def metrics() -> Response:
    """
    Prometheus metrics endpoint.
    
    Returns metrics in Prometheus text format.
    
    Returns:
        Metrics in Prometheus format
    """
    # TODO: Implement Prometheus metrics exporter
    # For now, return placeholder
    metrics_text = """
# HELP llm_requests_total Total number of LLM requests
# TYPE llm_requests_total counter
llm_requests_total 0

# HELP llm_request_duration_seconds LLM request duration
# TYPE llm_request_duration_seconds histogram
llm_request_duration_seconds_bucket{le="0.1"} 0
llm_request_duration_seconds_bucket{le="0.5"} 0
llm_request_duration_seconds_bucket{le="1.0"} 0
llm_request_duration_seconds_bucket{le="+Inf"} 0
llm_request_duration_seconds_sum 0
llm_request_duration_seconds_count 0

# HELP llm_errors_total Total number of LLM errors
# TYPE llm_errors_total counter
llm_errors_total 0
""".strip()
    
    return Response(
        content=metrics_text,
        media_type="text/plain; version=0.0.4"
    )


# Export router for inclusion in main app
__all__ = ["router"]
