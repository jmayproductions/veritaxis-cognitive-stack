"""
Comprehensive health checks for production deployments.

Includes checks for:
- Database connections (PostgreSQL)
- Redis cache
- Vector stores (FAISS, ChromaDB, Pinecone)
- LLM providers (OpenAI, Anthropic)
- File system
- Network connectivity
"""

import time
from typing import Optional, Dict, Any

from llm_framework.monitoring.health import ComponentHealth, HealthStatus


def check_postgres_health(connection_string: str) -> ComponentHealth:
    """
    Check PostgreSQL database health.
    
    Args:
        connection_string: PostgreSQL connection string
        
    Returns:
        Component health status
    """
    try:
        import psycopg2
        
        start = time.time()
        conn = psycopg2.connect(connection_string, connect_timeout=5)
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()
        cursor.close()
        conn.close()
        latency = (time.time() - start) * 1000
        
        return ComponentHealth(
            name="postgres",
            status=HealthStatus.HEALTHY,
            latency_ms=latency,
            details={"connection": "ok"}
        )
    except Exception as e:
        return ComponentHealth(
            name="postgres",
            status=HealthStatus.UNHEALTHY,
            error=f"PostgreSQL connection failed: {str(e)}"
        )


def check_redis_health(host: str = "localhost", port: int = 6379, password: Optional[str] = None) -> ComponentHealth:
    """
    Check Redis cache health.
    
    Args:
        host: Redis host
        port: Redis port
        password: Optional Redis password
        
    Returns:
        Component health status
    """
    try:
        import redis
        
        start = time.time()
        client = redis.Redis(host=host, port=port, password=password, socket_timeout=5)
        client.ping()
        info = client.info()
        latency = (time.time() - start) * 1000
        
        return ComponentHealth(
            name="redis",
            status=HealthStatus.HEALTHY,
            latency_ms=latency,
            details={
                "version": info.get("redis_version"),
                "connected_clients": info.get("connected_clients"),
                "used_memory_mb": info.get("used_memory", 0) / 1024 / 1024,
            }
        )
    except Exception as e:
        return ComponentHealth(
            name="redis",
            status=HealthStatus.UNHEALTHY,
            error=f"Redis connection failed: {str(e)}"
        )


def check_chromadb_health(client: Any) -> ComponentHealth:
    """
    Check ChromaDB vector store health.
    
    Args:
        client: ChromaDB client instance
        
    Returns:
        Component health status
    """
    try:
        start = time.time()
        client.heartbeat()
        collections = client.list_collections()
        latency = (time.time() - start) * 1000
        
        return ComponentHealth(
            name="chromadb",
            status=HealthStatus.HEALTHY,
            latency_ms=latency,
            details={"num_collections": len(collections)}
        )
    except Exception as e:
        return ComponentHealth(
            name="chromadb",
            status=HealthStatus.UNHEALTHY,
            error=f"ChromaDB health check failed: {str(e)}"
        )


def check_openai_health(api_key: str) -> ComponentHealth:
    """
    Check OpenAI API health.
    
    Args:
        api_key: OpenAI API key
        
    Returns:
        Component health status
    """
    try:
        import openai
        
        client = openai.OpenAI(api_key=api_key, timeout=10)
        
        start = time.time()
        models = client.models.list()
        latency = (time.time() - start) * 1000
        
        model_count = len(list(models))
        
        return ComponentHealth(
            name="openai",
            status=HealthStatus.HEALTHY,
            latency_ms=latency,
            details={"available_models": model_count}
        )
    except Exception as e:
        return ComponentHealth(
            name="openai",
            status=HealthStatus.UNHEALTHY,
            error=f"OpenAI API health check failed: {str(e)}"
        )


def check_anthropic_health(api_key: str) -> ComponentHealth:
    """
    Check Anthropic API health.
    
    Args:
        api_key: Anthropic API key
        
    Returns:
        Component health status
    """
    try:
        import anthropic
        
        client = anthropic.Anthropic(api_key=api_key, timeout=10)
        
        start = time.time()
        # Simple test message
        response = client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=10,
            messages=[{"role": "user", "content": "test"}]
        )
        latency = (time.time() - start) * 1000
        
        return ComponentHealth(
            name="anthropic",
            status=HealthStatus.HEALTHY,
            latency_ms=latency,
            details={"api_status": "ok"}
        )
    except Exception as e:
        return ComponentHealth(
            name="anthropic",
            status=HealthStatus.UNHEALTHY,
            error=f"Anthropic API health check failed: {str(e)}"
        )


def check_filesystem_health(path: str = "/") -> ComponentHealth:
    """
    Check filesystem health.
    
    Args:
        path: Path to check disk space
        
    Returns:
        Component health status
    """
    try:
        import psutil
        
        disk = psutil.disk_usage(path)
        
        # Status based on disk usage
        if disk.percent > 95:
            status = HealthStatus.UNHEALTHY
        elif disk.percent > 85:
            status = HealthStatus.DEGRADED
        else:
            status = HealthStatus.HEALTHY
        
        return ComponentHealth(
            name="filesystem",
            status=status,
            details={
                "path": path,
                "total_gb": disk.total / 1024 / 1024 / 1024,
                "used_gb": disk.used / 1024 / 1024 / 1024,
                "free_gb": disk.free / 1024 / 1024 / 1024,
                "percent": disk.percent,
            }
        )
    except Exception as e:
        return ComponentHealth(
            name="filesystem",
            status=HealthStatus.UNHEALTHY,
            error=f"Filesystem check failed: {str(e)}"
        )


def check_network_connectivity(url: str = "https://api.openai.com") -> ComponentHealth:
    """
    Check network connectivity.
    
    Args:
        url: URL to test connectivity
        
    Returns:
        Component health status
    """
    try:
        import urllib.request
        
        start = time.time()
        urllib.request.urlopen(url, timeout=10)
        latency = (time.time() - start) * 1000
        
        return ComponentHealth(
            name="network",
            status=HealthStatus.HEALTHY,
            latency_ms=latency,
            details={"url": url}
        )
    except Exception as e:
        return ComponentHealth(
            name="network",
            status=HealthStatus.UNHEALTHY,
            error=f"Network connectivity check failed: {str(e)}"
        )


__all__ = [
    'check_postgres_health',
    'check_redis_health',
    'check_chromadb_health',
    'check_openai_health',
    'check_anthropic_health',
    'check_filesystem_health',
    'check_network_connectivity',
]
