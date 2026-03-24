"""
Prometheus metrics exporter for LLM Framework.

Provides production-grade metrics for monitoring and alerting.
"""

from typing import Dict, Any, Optional, List
from prometheus_client import (
    Counter,
    Histogram,
    Gauge,
    Info,
    CollectorRegistry,
    generate_latest,
    CONTENT_TYPE_LATEST,
)
import time
from dataclasses import dataclass
from datetime import datetime


# Metric registry
registry = CollectorRegistry()


# Request metrics
http_requests_total = Counter(
    'llm_framework_http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status'],
    registry=registry
)

http_request_duration_seconds = Histogram(
    'llm_framework_http_request_duration_seconds',
    'HTTP request latency in seconds',
    ['method', 'endpoint'],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0),
    registry=registry
)


# LLM operation metrics
llm_requests_total = Counter(
    'llm_framework_llm_requests_total',
    'Total LLM API requests',
    ['model', 'tenant_id', 'status'],
    registry=registry
)

llm_request_duration_seconds = Histogram(
    'llm_framework_llm_request_duration_seconds',
    'LLM request latency in seconds',
    ['model'],
    buckets=(0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0, 60.0),
    registry=registry
)

llm_tokens_total = Counter(
    'llm_framework_llm_tokens_total',
    'Total tokens processed',
    ['model', 'token_type'],  # token_type: prompt, completion
    registry=registry
)


# RAG operation metrics
rag_index_operations_total = Counter(
    'llm_framework_rag_index_operations_total',
    'Total RAG indexing operations',
    ['tenant_id', 'collection', 'status'],
    registry=registry
)

rag_search_operations_total = Counter(
    'llm_framework_rag_search_operations_total',
    'Total RAG search operations',
    ['tenant_id', 'collection', 'status'],
    registry=registry
)

rag_search_duration_seconds = Histogram(
    'llm_framework_rag_search_duration_seconds',
    'RAG search latency in seconds',
    ['collection'],
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0),
    registry=registry
)

rag_documents_indexed_total = Counter(
    'llm_framework_rag_documents_indexed_total',
    'Total documents indexed',
    ['tenant_id', 'collection'],
    registry=registry
)


# Security metrics
security_pii_detections_total = Counter(
    'llm_framework_security_pii_detections_total',
    'Total PII detections',
    ['pii_type', 'tenant_id'],
    registry=registry
)

security_content_moderation_total = Counter(
    'llm_framework_security_content_moderation_total',
    'Total content moderation checks',
    ['violation_type', 'tenant_id', 'flagged'],
    registry=registry
)

security_input_validation_failures_total = Counter(
    'llm_framework_security_input_validation_failures_total',
    'Total input validation failures',
    ['reason', 'tenant_id'],
    registry=registry
)

security_tenant_context_violations_total = Counter(
    'llm_framework_security_tenant_context_violations_total',
    'Total tenant context violations',
    ['operation'],
    registry=registry
)


# Tenant metrics
tenant_active_sessions = Gauge(
    'llm_framework_tenant_active_sessions',
    'Number of active tenant sessions',
    ['tenant_id'],
    registry=registry
)

tenant_requests_total = Counter(
    'llm_framework_tenant_requests_total',
    'Total requests per tenant',
    ['tenant_id', 'operation_type'],
    registry=registry
)


# System metrics
system_cpu_usage_percent = Gauge(
    'llm_framework_system_cpu_usage_percent',
    'CPU usage percentage',
    registry=registry
)

system_memory_usage_bytes = Gauge(
    'llm_framework_system_memory_usage_bytes',
    'Memory usage in bytes',
    registry=registry
)

system_gpu_usage_percent = Gauge(
    'llm_framework_system_gpu_usage_percent',
    'GPU usage percentage',
    ['device'],
    registry=registry
)

system_gpu_memory_usage_bytes = Gauge(
    'llm_framework_system_gpu_memory_usage_bytes',
    'GPU memory usage in bytes',
    ['device'],
    registry=registry
)


# Component health
component_health_status = Gauge(
    'llm_framework_component_health_status',
    'Component health status (1=healthy, 0.5=degraded, 0=unhealthy)',
    ['component'],
    registry=registry
)

component_last_check_timestamp = Gauge(
    'llm_framework_component_last_check_timestamp',
    'Last health check timestamp',
    ['component'],
    registry=registry
)


# Application info
app_info = Info(
    'llm_framework_app',
    'Application information',
    registry=registry
)
app_info.info({
    'version': '7.0.0',
    'python_version': '3.11',
    'build_date': datetime.utcnow().isoformat()
})


@dataclass
class MetricsSnapshot:
    """Snapshot of current metrics."""
    timestamp: datetime
    http_requests: int
    llm_requests: int
    rag_operations: int
    pii_detections: int
    active_sessions: int


class PrometheusExporter:
    """
    Prometheus metrics exporter.
    
    Usage:
        exporter = PrometheusExporter()
        exporter.record_http_request("GET", "/api/query", 200, 0.123)
        exporter.record_llm_request("gpt-4", "tenant-123", "success", 1.5, 100, 50)
    """
    
    def __init__(self):
        self.registry = registry
    
    # HTTP metrics
    def record_http_request(
        self,
        method: str,
        endpoint: str,
        status: int,
        duration: float
    ):
        """Record HTTP request metrics."""
        http_requests_total.labels(
            method=method,
            endpoint=endpoint,
            status=str(status)
        ).inc()
        
        http_request_duration_seconds.labels(
            method=method,
            endpoint=endpoint
        ).observe(duration)
    
    # LLM metrics
    def record_llm_request(
        self,
        model: str,
        tenant_id: str,
        status: str,
        duration: float,
        prompt_tokens: int = 0,
        completion_tokens: int = 0
    ):
        """Record LLM request metrics."""
        llm_requests_total.labels(
            model=model,
            tenant_id=tenant_id,
            status=status
        ).inc()
        
        llm_request_duration_seconds.labels(
            model=model
        ).observe(duration)
        
        if prompt_tokens > 0:
            llm_tokens_total.labels(
                model=model,
                token_type='prompt'
            ).inc(prompt_tokens)
        
        if completion_tokens > 0:
            llm_tokens_total.labels(
                model=model,
                token_type='completion'
            ).inc(completion_tokens)
    
    # RAG metrics
    def record_rag_index(
        self,
        tenant_id: str,
        collection: str,
        num_documents: int,
        status: str = 'success'
    ):
        """Record RAG indexing operation."""
        rag_index_operations_total.labels(
            tenant_id=tenant_id,
            collection=collection,
            status=status
        ).inc()
        
        if status == 'success':
            rag_documents_indexed_total.labels(
                tenant_id=tenant_id,
                collection=collection
            ).inc(num_documents)
    
    def record_rag_search(
        self,
        tenant_id: str,
        collection: str,
        duration: float,
        status: str = 'success'
    ):
        """Record RAG search operation."""
        rag_search_operations_total.labels(
            tenant_id=tenant_id,
            collection=collection,
            status=status
        ).inc()
        
        rag_search_duration_seconds.labels(
            collection=collection
        ).observe(duration)
    
    # Security metrics
    def record_pii_detection(
        self,
        pii_type: str,
        tenant_id: str
    ):
        """Record PII detection."""
        security_pii_detections_total.labels(
            pii_type=pii_type,
            tenant_id=tenant_id
        ).inc()
    
    def record_content_moderation(
        self,
        violation_type: str,
        tenant_id: str,
        flagged: bool
    ):
        """Record content moderation check."""
        security_content_moderation_total.labels(
            violation_type=violation_type,
            tenant_id=tenant_id,
            flagged=str(flagged)
        ).inc()
    
    def record_input_validation_failure(
        self,
        reason: str,
        tenant_id: str
    ):
        """Record input validation failure."""
        security_input_validation_failures_total.labels(
            reason=reason,
            tenant_id=tenant_id
        ).inc()
    
    def record_tenant_context_violation(
        self,
        operation: str
    ):
        """Record tenant context violation."""
        security_tenant_context_violations_total.labels(
            operation=operation
        ).inc()
    
    # Tenant metrics
    def set_active_sessions(
        self,
        tenant_id: str,
        count: int
    ):
        """Set number of active sessions for tenant."""
        tenant_active_sessions.labels(
            tenant_id=tenant_id
        ).set(count)
    
    def record_tenant_request(
        self,
        tenant_id: str,
        operation_type: str
    ):
        """Record tenant request."""
        tenant_requests_total.labels(
            tenant_id=tenant_id,
            operation_type=operation_type
        ).inc()
    
    # System metrics
    def update_system_metrics(
        self,
        cpu_percent: float,
        memory_bytes: int,
        gpu_metrics: Optional[List[Dict[str, Any]]] = None
    ):
        """Update system resource metrics."""
        system_cpu_usage_percent.set(cpu_percent)
        system_memory_usage_bytes.set(memory_bytes)
        
        if gpu_metrics:
            for gpu in gpu_metrics:
                device = gpu.get('device', 'cuda:0')
                system_gpu_usage_percent.labels(device=device).set(
                    gpu.get('usage_percent', 0)
                )
                system_gpu_memory_usage_bytes.labels(device=device).set(
                    gpu.get('memory_bytes', 0)
                )
    
    # Component health
    def set_component_health(
        self,
        component: str,
        status: str  # 'healthy', 'degraded', 'unhealthy'
    ):
        """Set component health status."""
        status_value = {
            'healthy': 1.0,
            'degraded': 0.5,
            'unhealthy': 0.0
        }.get(status, 0.0)
        
        component_health_status.labels(
            component=component
        ).set(status_value)
        
        component_last_check_timestamp.labels(
            component=component
        ).set(time.time())
    
    # Export metrics
    def export_metrics(self) -> bytes:
        """
        Export metrics in Prometheus format.
        
        Returns:
            Metrics in Prometheus text format
        """
        return generate_latest(self.registry)
    
    def get_content_type(self) -> str:
        """Get Prometheus content type."""
        return CONTENT_TYPE_LATEST


# Global exporter instance
_exporter: Optional[PrometheusExporter] = None


def get_prometheus_exporter() -> PrometheusExporter:
    """Get global Prometheus exporter instance."""
    global _exporter
    if _exporter is None:
        _exporter = PrometheusExporter()
    return _exporter


__all__ = [
    'PrometheusExporter',
    'get_prometheus_exporter',
    'registry',
]
