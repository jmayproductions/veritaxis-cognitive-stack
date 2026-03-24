"""
Tenant Resource Quotas - Enforce resource limits per tenant.

Prevents resource exhaustion and ensures fair usage across tenants.
"""

from typing import Dict, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import threading

from security.tenant_context import TenantContext


@dataclass
class ResourceQuota:
    """Resource quota configuration."""
    # LLM usage limits
    max_tokens_per_day: int = 1_000_000
    max_requests_per_day: int = 10_000
    
    # RAG limits
    max_documents: int = 100_000
    max_storage_mb: int = 10_000
    
    # Compute limits
    max_concurrent_requests: int = 10
    max_request_duration_seconds: int = 300
    
    # API limits (redundant with rate limiting, but good to track)
    max_api_calls_per_hour: int = 1000


@dataclass
class ResourceUsage:
    """Current resource usage for a tenant."""
    tokens_used_today: int = 0
    requests_today: int = 0
    documents_count: int = 0
    storage_mb: float = 0.0
    concurrent_requests: int = 0
    api_calls_this_hour: int = 0
    
    last_reset: datetime = None
    
    def __post_init__(self):
        if self.last_reset is None:
            self.last_reset = datetime.utcnow()


class QuotaExceededError(Exception):
    """Resource quota exceeded."""
    def __init__(self, tenant_id: str, resource: str, limit: int, current: int):
        self.tenant_id = tenant_id
        self.resource = resource
        self.limit = limit
        self.current = current
        super().__init__(
            f"Quota exceeded for tenant {tenant_id}: "
            f"{resource} limit is {limit}, current usage is {current}"
        )


class ResourceQuotaManager:
    """
    Manages resource quotas and usage tracking per tenant.
    
    Features:
    - Token usage tracking
    - Document storage limits
    - Concurrent request limits
    - Automatic daily/hourly resets
    
    Example:
        manager = ResourceQuotaManager()
        
        # Set quota for tenant
        manager.set_quota("tenant-123", ResourceQuota(
            max_tokens_per_day=500_000,
            max_documents=50_000
        ))
        
        # Check before LLM call
        manager.check_token_quota("tenant-123", requested_tokens=1000)
        
        # Record usage after call
        manager.record_token_usage("tenant-123", tokens_used=1234)
    """
    
    def __init__(self):
        """Initialize quota manager."""
        self._quotas: Dict[str, ResourceQuota] = {}
        self._usage: Dict[str, ResourceUsage] = {}
        self._lock = threading.Lock()
        self._default_quota = ResourceQuota()
    
    def set_quota(self, tenant_id: str, quota: ResourceQuota):
        """
        Set resource quota for a tenant.
        
        Args:
            tenant_id: Tenant identifier
            quota: Resource quota configuration
        """
        with self._lock:
            self._quotas[tenant_id] = quota
    
    def get_quota(self, tenant_id: str) -> ResourceQuota:
        """Get quota for tenant (or default)."""
        return self._quotas.get(tenant_id, self._default_quota)
    
    def get_usage(self, tenant_id: str) -> ResourceUsage:
        """Get current usage for tenant."""
        with self._lock:
            if tenant_id not in self._usage:
                self._usage[tenant_id] = ResourceUsage()
            
            # Check if daily reset needed
            usage = self._usage[tenant_id]
            now = datetime.utcnow()
            
            if now.date() > usage.last_reset.date():
                # Reset daily counters
                usage.tokens_used_today = 0
                usage.requests_today = 0
                usage.last_reset = now
            
            # Reset hourly counter
            if now - usage.last_reset >= timedelta(hours=1):
                usage.api_calls_this_hour = 0
                usage.last_reset = now
            
            return usage
    
    def check_token_quota(
        self,
        tenant_id: str,
        requested_tokens: int
    ) -> bool:
        """
        Check if token quota allows request.
        
        Args:
            tenant_id: Tenant identifier
            requested_tokens: Number of tokens requested
            
        Returns:
            True if within quota
            
        Raises:
            QuotaExceededError: If quota exceeded
        """
        quota = self.get_quota(tenant_id)
        usage = self.get_usage(tenant_id)
        
        projected = usage.tokens_used_today + requested_tokens
        
        if projected > quota.max_tokens_per_day:
            raise QuotaExceededError(
                tenant_id=tenant_id,
                resource="tokens_per_day",
                limit=quota.max_tokens_per_day,
                current=usage.tokens_used_today
            )
        
        return True
    
    def record_token_usage(self, tenant_id: str, tokens_used: int):
        """
        Record token usage for a tenant.
        
        Args:
            tenant_id: Tenant identifier
            tokens_used: Number of tokens consumed
        """
        with self._lock:
            usage = self.get_usage(tenant_id)
            usage.tokens_used_today += tokens_used
    
    def check_request_quota(self, tenant_id: str) -> bool:
        """
        Check if request quota allows another request.
        
        Args:
            tenant_id: Tenant identifier
            
        Returns:
            True if within quota
            
        Raises:
            QuotaExceededError: If quota exceeded
        """
        quota = self.get_quota(tenant_id)
        usage = self.get_usage(tenant_id)
        
        # Check daily requests
        if usage.requests_today >= quota.max_requests_per_day:
            raise QuotaExceededError(
                tenant_id=tenant_id,
                resource="requests_per_day",
                limit=quota.max_requests_per_day,
                current=usage.requests_today
            )
        
        # Check concurrent requests
        if usage.concurrent_requests >= quota.max_concurrent_requests:
            raise QuotaExceededError(
                tenant_id=tenant_id,
                resource="concurrent_requests",
                limit=quota.max_concurrent_requests,
                current=usage.concurrent_requests
            )
        
        return True
    
    def start_request(self, tenant_id: str):
        """
        Record start of a request.
        
        Args:
            tenant_id: Tenant identifier
        """
        with self._lock:
            usage = self.get_usage(tenant_id)
            usage.requests_today += 1
            usage.concurrent_requests += 1
            usage.api_calls_this_hour += 1
    
    def end_request(self, tenant_id: str):
        """
        Record end of a request.
        
        Args:
            tenant_id: Tenant identifier
        """
        with self._lock:
            usage = self.get_usage(tenant_id)
            usage.concurrent_requests = max(0, usage.concurrent_requests - 1)
    
    def check_storage_quota(
        self,
        tenant_id: str,
        additional_documents: int = 0,
        additional_mb: float = 0.0
    ) -> bool:
        """
        Check if storage quota allows additional data.
        
        Args:
            tenant_id: Tenant identifier
            additional_documents: Number of documents to add
            additional_mb: Storage size to add (MB)
            
        Returns:
            True if within quota
            
        Raises:
            QuotaExceededError: If quota exceeded
        """
        quota = self.get_quota(tenant_id)
        usage = self.get_usage(tenant_id)
        
        # Check document count
        if usage.documents_count + additional_documents > quota.max_documents:
            raise QuotaExceededError(
                tenant_id=tenant_id,
                resource="documents",
                limit=quota.max_documents,
                current=usage.documents_count
            )
        
        # Check storage size
        if usage.storage_mb + additional_mb > quota.max_storage_mb:
            raise QuotaExceededError(
                tenant_id=tenant_id,
                resource="storage_mb",
                limit=quota.max_storage_mb,
                current=int(usage.storage_mb)
            )
        
        return True
    
    def record_storage(
        self,
        tenant_id: str,
        documents_added: int,
        mb_added: float
    ):
        """
        Record storage usage.
        
        Args:
            tenant_id: Tenant identifier
            documents_added: Number of documents added
            mb_added: Storage added (MB)
        """
        with self._lock:
            usage = self.get_usage(tenant_id)
            usage.documents_count += documents_added
            usage.storage_mb += mb_added
    
    def get_quota_status(self, tenant_id: str) -> Dict[str, any]:
        """
        Get quota status for a tenant.
        
        Args:
            tenant_id: Tenant identifier
            
        Returns:
            Dict with quota limits and current usage
        """
        quota = self.get_quota(tenant_id)
        usage = self.get_usage(tenant_id)
        
        return {
            "tenant_id": tenant_id,
            "tokens": {
                "limit": quota.max_tokens_per_day,
                "used": usage.tokens_used_today,
                "remaining": max(0, quota.max_tokens_per_day - usage.tokens_used_today),
                "percent": (usage.tokens_used_today / quota.max_tokens_per_day) * 100
            },
            "requests": {
                "limit": quota.max_requests_per_day,
                "used": usage.requests_today,
                "remaining": max(0, quota.max_requests_per_day - usage.requests_today),
                "percent": (usage.requests_today / quota.max_requests_per_day) * 100
            },
            "storage": {
                "documents": {
                    "limit": quota.max_documents,
                    "used": usage.documents_count,
                    "remaining": max(0, quota.max_documents - usage.documents_count),
                },
                "size_mb": {
                    "limit": quota.max_storage_mb,
                    "used": usage.storage_mb,
                    "remaining": max(0, quota.max_storage_mb - usage.storage_mb),
                }
            },
            "concurrent_requests": {
                "limit": quota.max_concurrent_requests,
                "current": usage.concurrent_requests,
            }
        }


class TenantQuotaManager:
    """
    Tenant-aware quota manager with automatic tenant detection.
    
    Integrates with TenantContext for seamless quota enforcement.
    """
    
    def __init__(self, manager: Optional[ResourceQuotaManager] = None):
        """
        Initialize tenant quota manager.
        
        Args:
            manager: Optional resource quota manager instance
        """
        self.manager = manager or ResourceQuotaManager()
    
    def check_token_quota(self, requested_tokens: int) -> bool:
        """Check token quota for current tenant."""
        tenant = TenantContext.require()
        return self.manager.check_token_quota(tenant.tenant_id, requested_tokens)
    
    def record_token_usage(self, tokens_used: int):
        """Record token usage for current tenant."""
        tenant = TenantContext.require()
        self.manager.record_token_usage(tenant.tenant_id, tokens_used)
    
    def check_request_quota(self) -> bool:
        """Check request quota for current tenant."""
        tenant = TenantContext.require()
        return self.manager.check_request_quota(tenant.tenant_id)
    
    def start_request(self):
        """Start request for current tenant."""
        tenant = TenantContext.require()
        self.manager.start_request(tenant.tenant_id)
    
    def end_request(self):
        """End request for current tenant."""
        tenant = TenantContext.require()
        self.manager.end_request(tenant.tenant_id)
    
    def get_quota_status(self) -> Dict[str, any]:
        """Get quota status for current tenant."""
        tenant = TenantContext.require()
        return self.manager.get_quota_status(tenant.tenant_id)


# Global quota manager
_global_quota_manager: Optional[TenantQuotaManager] = None


def get_quota_manager() -> TenantQuotaManager:
    """Get global quota manager instance."""
    global _global_quota_manager
    if _global_quota_manager is None:
        _global_quota_manager = TenantQuotaManager()
    return _global_quota_manager


def set_quota_manager(manager: TenantQuotaManager):
    """Set global quota manager instance."""
    global _global_quota_manager
    _global_quota_manager = manager


__all__ = [
    'ResourceQuota',
    'ResourceUsage',
    'ResourceQuotaManager',
    'TenantQuotaManager',
    'QuotaExceededError',
    'get_quota_manager',
    'set_quota_manager',
]
