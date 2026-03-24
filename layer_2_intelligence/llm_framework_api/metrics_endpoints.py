"""
FastAPI endpoints for Prometheus metrics.

Exposes /metrics endpoint for Prometheus scraping.
"""

from fastapi import APIRouter, Response
from llm_framework.monitoring.prometheus_exporter import get_prometheus_exporter

router = APIRouter(tags=["monitoring"])


@router.get("/metrics")
async def metrics_endpoint():
    """
    Prometheus metrics endpoint.
    
    Returns metrics in Prometheus text format for scraping.
    
    Returns:
        Prometheus metrics
    """
    exporter = get_prometheus_exporter()
    
    return Response(
        content=exporter.export_metrics(),
        media_type=exporter.get_content_type()
    )


__all__ = ['router']
