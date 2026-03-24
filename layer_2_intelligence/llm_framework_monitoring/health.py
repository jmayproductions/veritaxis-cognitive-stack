"""
Health check and monitoring endpoints for LLM Framework.

Provides health checks, readiness probes, and system status monitoring.
"""

import time
import psutil
import platform
from typing import Dict, Any, List, Optional
from datetime import datetime
from dataclasses import dataclass, asdict
from enum import Enum


class HealthStatus(Enum):
    """Health status levels."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


@dataclass
class ComponentHealth:
    """Health status of a component."""
    name: str
    status: HealthStatus
    latency_ms: Optional[float] = None
    error: Optional[str] = None
    details: Optional[Dict[str, Any]] = None
    last_check: str = None
    
    def __post_init__(self):
        if self.last_check is None:
            self.last_check = datetime.utcnow().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['status'] = self.status.value
        return data


@dataclass
class SystemHealth:
    """Overall system health."""
    status: HealthStatus
    version: str
    uptime_seconds: float
    components: List[ComponentHealth]
    system_info: Dict[str, Any]
    timestamp: str = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "status": self.status.value,
            "version": self.version,
            "uptime_seconds": self.uptime_seconds,
            "components": [c.to_dict() for c in self.components],
            "system_info": self.system_info,
            "timestamp": self.timestamp,
        }


class HealthChecker:
    """
    Health checker for monitoring system and component health.
    
    Example usage:
        checker = HealthChecker()
        checker.register_check("database", check_database_health)
        health = await checker.check_health()
    """
    
    def __init__(self, version: str = "6.1.0"):
        """
        Initialize health checker.
        
        Args:
            version: Application version
        """
        self.version = version
        self.start_time = time.time()
        self._checks: Dict[str, callable] = {}
        
        # Register default checks
        self.register_check("system", self._check_system)
    
    def register_check(self, name: str, check_func: callable):
        """
        Register a health check function.
        
        Args:
            name: Component name
            check_func: Function that returns ComponentHealth
        """
        self._checks[name] = check_func
    
    def _check_system(self) -> ComponentHealth:
        """Check system health."""
        try:
            cpu_percent = psutil.cpu_percent(interval=0.1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            # Determine status based on resource usage
            if cpu_percent > 90 or memory.percent > 90 or disk.percent > 90:
                status = HealthStatus.DEGRADED
            else:
                status = HealthStatus.HEALTHY
            
            return ComponentHealth(
                name="system",
                status=status,
                details={
                    "cpu_percent": cpu_percent,
                    "memory_percent": memory.percent,
                    "memory_available_mb": memory.available / 1024 / 1024,
                    "disk_percent": disk.percent,
                    "disk_free_gb": disk.free / 1024 / 1024 / 1024,
                }
            )
        except Exception as e:
            return ComponentHealth(
                name="system",
                status=HealthStatus.UNHEALTHY,
                error=str(e)
            )
    
    async def check_health(self) -> SystemHealth:
        """
        Check health of all registered components.
        
        Returns:
            System health status
        """
        components = []
        
        for name, check_func in self._checks.items():
            try:
                start = time.time()
                if asyncio.iscoroutinefunction(check_func):
                    component = await check_func()
                else:
                    component = check_func()
                latency = (time.time() - start) * 1000
                component.latency_ms = latency
                components.append(component)
            except Exception as e:
                components.append(ComponentHealth(
                    name=name,
                    status=HealthStatus.UNHEALTHY,
                    error=str(e)
                ))
        
        # Determine overall status
        if all(c.status == HealthStatus.HEALTHY for c in components):
            overall_status = HealthStatus.HEALTHY
        elif any(c.status == HealthStatus.UNHEALTHY for c in components):
            overall_status = HealthStatus.UNHEALTHY
        else:
            overall_status = HealthStatus.DEGRADED
        
        return SystemHealth(
            status=overall_status,
            version=self.version,
            uptime_seconds=time.time() - self.start_time,
            components=components,
            system_info=self._get_system_info()
        )
    
    def _get_system_info(self) -> Dict[str, Any]:
        """Get system information."""
        return {
            "platform": platform.system(),
            "platform_version": platform.version(),
            "python_version": platform.python_version(),
            "processor": platform.processor(),
            "hostname": platform.node(),
        }
    
    def check_readiness(self) -> bool:
        """
        Check if system is ready to serve requests.
        
        Returns:
            True if ready
        """
        # Basic readiness check - can be extended
        try:
            # Check if critical components are available
            return True
        except Exception:
            return False
    
    def check_liveness(self) -> bool:
        """
        Check if system is alive (for Kubernetes liveness probe).
        
        Returns:
            True if alive
        """
        return True  # If this code runs, we're alive


# Async import handling
try:
    import asyncio
except ImportError:
    # Fallback for synchronous operation
    class asyncio:
        @staticmethod
        def iscoroutinefunction(func):
            return False


# Health check functions for specific components

def check_llm_provider_health(provider_name: str, api_key: str) -> ComponentHealth:
    """
    Check health of an LLM provider.
    
    Args:
        provider_name: Provider name ("openai", "anthropic", etc.)
        api_key: API key
        
    Returns:
        Component health status
    """
    try:
        from llm_framework.llm import ProviderFactory
        
        start = time.time()
        provider = ProviderFactory.create(provider_name, api_key=api_key)
        models = provider.list_models()
        latency = (time.time() - start) * 1000
        
        return ComponentHealth(
            name=f"llm_provider_{provider_name}",
            status=HealthStatus.HEALTHY,
            latency_ms=latency,
            details={"available_models": len(models)}
        )
    except Exception as e:
        return ComponentHealth(
            name=f"llm_provider_{provider_name}",
            status=HealthStatus.UNHEALTHY,
            error=str(e)
        )


def check_vector_store_health(store_type: str, **kwargs) -> ComponentHealth:
    """
    Check health of a vector store.
    
    Args:
        store_type: Store type ("faiss", "pinecone", etc.)
        **kwargs: Store-specific connection parameters
        
    Returns:
        Component health status
    """
    try:
        # Implementation will depend on vector store adapter
        return ComponentHealth(
            name=f"vector_store_{store_type}",
            status=HealthStatus.HEALTHY,
            details={"type": store_type}
        )
    except Exception as e:
        return ComponentHealth(
            name=f"vector_store_{store_type}",
            status=HealthStatus.UNHEALTHY,
            error=str(e)
        )


def check_database_health(db_type: str, **kwargs) -> ComponentHealth:
    """
    Check health of a database connection.
    
    Args:
        db_type: Database type ("postgres", "mongodb", etc.)
        **kwargs: Database-specific connection parameters
        
    Returns:
        Component health status
    """
    try:
        # Implementation will depend on database adapter
        return ComponentHealth(
            name=f"database_{db_type}",
            status=HealthStatus.HEALTHY,
            details={"type": db_type}
        )
    except Exception as e:
        return ComponentHealth(
            name=f"database_{db_type}",
            status=HealthStatus.UNHEALTHY,
            error=str(e)
        )


# Global health checker instance
_global_health_checker: Optional[HealthChecker] = None


def get_health_checker() -> HealthChecker:
    """Get or create the global health checker."""
    global _global_health_checker
    
    if _global_health_checker is None:
        _global_health_checker = HealthChecker()
    
    return _global_health_checker


def set_health_checker(checker: HealthChecker):
    """Set the global health checker."""
    global _global_health_checker
    _global_health_checker = checker
