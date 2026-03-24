"""
Tenant-Aware Cache Layer

Provides caching with mandatory tenant context and automatic key namespacing.
Impossible to cache or retrieve data without tenant context.
"""

from typing import Optional, Any, Callable, Dict
import functools
import hashlib
import pickle
import time
from datetime import datetime
from .tenant_context import (
    TenantContext,
    TenantIdentity,
    requires_tenant,
    get_audit_log
)


class TenantCache:
    """
    Tenant-aware cache with automatic key namespacing.
    
    Impossible to cache or retrieve data without tenant context.
    
    Features:
    - Automatic tenant-scoped key generation
    - Per-tenant encryption
    - TTL enforcement
    - Audit logging
    
    Example:
        >>> cache = TenantCache()
        >>> with TenantContext.activate(tenant):
        ...     cache.set("user_profile", data, ttl=300)
        ...     value = cache.get("user_profile")
    """
    
    def __init__(self, redis_client: Optional[Any] = None, encryption_service: Optional[Any] = None):
        """
        Initialize cache.
        
        Args:
            redis_client: Optional Redis client
            encryption_service: Optional encryption service
        """
        self.redis = redis_client
        self.encryption = encryption_service
        self._memory_cache: Dict[str, tuple] = {}  # Fallback: (value, expiry)
    
    @requires_tenant
    def get(self, key: str) -> Optional[Any]:
        """
        Get cached value with tenant namespace.
        
        Tenant context required - no cross-tenant cache access possible.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found
        """
        tenant = TenantContext.require()
        
        # Generate tenant-specific cache key
        cache_key = self._make_key(tenant, key)
        
        # Fetch from cache
        if self.redis:
            encrypted_value = self.redis.get(cache_key)
        else:
            # Fallback: in-memory cache
            cached = self._memory_cache.get(cache_key)
            if cached:
                value, expiry = cached
                if expiry > time.time():
                    encrypted_value = value
                else:
                    # Expired
                    del self._memory_cache[cache_key]
                    encrypted_value = None
            else:
                encrypted_value = None
        
        if encrypted_value is None:
            self._audit_cache_miss(tenant.tenant_id, key)
            return None
        
        # Decrypt if encryption service available
        if self.encryption:
            decryption_key = tenant.derive_resource_key("cache")
            plaintext = self.encryption.decrypt(encrypted_value, decryption_key)
            value = pickle.loads(plaintext)
        else:
            value = pickle.loads(encrypted_value)
        
        self._audit_cache_hit(tenant.tenant_id, key)
        return value
    
    @requires_tenant
    def set(
        self, 
        key: str, 
        value: Any, 
        ttl: int = 300
    ):
        """
        Set cached value with tenant isolation.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time-to-live in seconds (default: 5 minutes)
        """
        tenant = TenantContext.require()
        
        # Serialize
        plaintext = pickle.dumps(value)
        
        # Encrypt if encryption service available
        if self.encryption:
            encryption_key = tenant.derive_resource_key("cache")
            ciphertext = self.encryption.encrypt(plaintext, encryption_key)
        else:
            ciphertext = plaintext
        
        # Generate tenant-specific key
        cache_key = self._make_key(tenant, key)
        
        # Store in cache
        if self.redis:
            self.redis.set(cache_key, ciphertext, ex=ttl)
        else:
            # Fallback: in-memory cache
            expiry = time.time() + ttl
            self._memory_cache[cache_key] = (ciphertext, expiry)
        
        self._audit_cache_set(tenant.tenant_id, key, ttl, len(ciphertext))
    
    @requires_tenant
    def delete(self, key: str) -> bool:
        """
        Delete cached value.
        
        Args:
            key: Cache key
            
        Returns:
            True if deleted, False if not found
        """
        tenant = TenantContext.require()
        
        cache_key = self._make_key(tenant, key)
        
        if self.redis:
            deleted = self.redis.delete(cache_key) > 0
        else:
            deleted = cache_key in self._memory_cache
            if deleted:
                del self._memory_cache[cache_key]
        
        audit_log = get_audit_log()
        audit_log._write_log({
            'event': 'cache_delete',
            'tenant_id': tenant.tenant_id,
            'key': key,
            'deleted': deleted,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        return deleted
    
    @requires_tenant
    def invalidate_pattern(self, pattern: str) -> int:
        """
        Invalidate all cache keys matching pattern.
        
        Automatically scoped to tenant namespace.
        
        Args:
            pattern: Pattern to match (e.g., "user_*")
            
        Returns:
            Number of keys deleted
        """
        tenant = TenantContext.require()
        
        # Prefix pattern with tenant namespace
        tenant_pattern = f"cache:{tenant.tenant_id}:*{pattern}*"
        
        if self.redis:
            # Scan and delete
            deleted = 0
            cursor = 0
            while True:
                cursor, keys = self.redis.scan(
                    cursor,
                    match=tenant_pattern,
                    count=1000
                )
                if keys:
                    deleted += self.redis.delete(*keys)
                if cursor == 0:
                    break
        else:
            # Fallback: in-memory invalidation
            prefix = f"cache:{tenant.tenant_id}:"
            keys_to_delete = [
                k for k in self._memory_cache.keys()
                if k.startswith(prefix) and pattern in k
            ]
            for k in keys_to_delete:
                del self._memory_cache[k]
            deleted = len(keys_to_delete)
        
        audit_log = get_audit_log()
        audit_log._write_log({
            'event': 'cache_invalidation',
            'tenant_id': tenant.tenant_id,
            'pattern': pattern,
            'num_deleted': deleted,
            'timestamp': datetime.utcnow().isoformat()
        })
        
        return deleted
    
    @requires_tenant
    def clear_tenant_cache(self) -> int:
        """
        Clear all cache entries for current tenant.
        
        Returns:
            Number of entries cleared
        """
        tenant = TenantContext.require()
        return self.invalidate_pattern("*")
    
    def _make_key(self, tenant: TenantIdentity, key: str) -> str:
        """
        Generate collision-resistant cache key.
        
        Format: cache:{tenant_id}:{key_hash}:{key}
        """
        key_hash = hashlib.sha256(
            f"{tenant.tenant_hash.hex()}:{key}".encode()
        ).hexdigest()[:16]
        
        return f"cache:{tenant.tenant_id}:{key_hash}:{key}"
    
    def _audit_cache_hit(self, tenant_id: str, key: str):
        """Log cache hit."""
        audit_log = get_audit_log()
        audit_log._write_log({
            'event': 'cache_hit',
            'tenant_id': tenant_id,
            'key': key,
            'timestamp': datetime.utcnow().isoformat()
        })
    
    def _audit_cache_miss(self, tenant_id: str, key: str):
        """Log cache miss."""
        audit_log = get_audit_log()
        audit_log._write_log({
            'event': 'cache_miss',
            'tenant_id': tenant_id,
            'key': key,
            'timestamp': datetime.utcnow().isoformat()
        })
    
    def _audit_cache_set(self, tenant_id: str, key: str, ttl: int, size_bytes: int):
        """Log cache set."""
        audit_log = get_audit_log()
        audit_log._write_log({
            'event': 'cache_set',
            'tenant_id': tenant_id,
            'key': key,
            'ttl': ttl,
            'size_bytes': size_bytes,
            'timestamp': datetime.utcnow().isoformat()
        })


# ============================================================================
# Cache Decorator with Tenant Context
# ============================================================================

def tenant_cached(
    ttl: int = 300,
    key_prefix: Optional[str] = None,
    cache_instance: Optional[TenantCache] = None
):
    """
    Decorator for caching function results with tenant isolation.
    
    Example:
        >>> @tenant_cached(ttl=600)
        ... def expensive_computation(user_id: str):
        ...     # Function result cached per tenant
        ...     return compute(user_id)
    
    Cache key automatically includes:
    - Tenant ID (isolation)
    - Function name
    - Arguments
    
    Args:
        ttl: Time-to-live in seconds
        key_prefix: Optional key prefix
        cache_instance: Optional cache instance (uses global if None)
    """
    # Use global cache if none provided
    if cache_instance is None:
        cache_instance = _global_cache
    
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        @requires_tenant
        def wrapper(*args, **kwargs):
            tenant = TenantContext.require()
            
            # Generate cache key from function signature
            cache_key = _generate_cache_key(
                func.__name__,
                key_prefix,
                args,
                kwargs
            )
            
            # Try cache first
            cached_value = cache_instance.get(cache_key)
            if cached_value is not None:
                return cached_value
            
            # Cache miss - execute function
            result = func(*args, **kwargs)
            
            # Store in cache
            cache_instance.set(cache_key, result, ttl=ttl)
            
            return result
        
        wrapper.__cached__ = True
        wrapper.__cache_ttl__ = ttl
        return wrapper
    
    return decorator


def _generate_cache_key(
    func_name: str,
    prefix: Optional[str],
    args: tuple,
    kwargs: dict
) -> str:
    """Generate deterministic cache key from function call."""
    # Serialize arguments
    args_str = f"{args}:{sorted(kwargs.items())}"
    
    # Hash for fixed length
    args_hash = hashlib.md5(args_str.encode()).hexdigest()[:12]
    
    if prefix:
        return f"{prefix}:{func_name}:{args_hash}"
    else:
        return f"{func_name}:{args_hash}"


# ============================================================================
# Cache Statistics
# ============================================================================

class CacheStats:
    """Track cache statistics per tenant."""
    
    def __init__(self):
        self._stats: Dict[str, Dict[str, int]] = {}
    
    def record_hit(self, tenant_id: str):
        """Record cache hit."""
        if tenant_id not in self._stats:
            self._stats[tenant_id] = {'hits': 0, 'misses': 0, 'sets': 0}
        self._stats[tenant_id]['hits'] += 1
    
    def record_miss(self, tenant_id: str):
        """Record cache miss."""
        if tenant_id not in self._stats:
            self._stats[tenant_id] = {'hits': 0, 'misses': 0, 'sets': 0}
        self._stats[tenant_id]['misses'] += 1
    
    def record_set(self, tenant_id: str):
        """Record cache set."""
        if tenant_id not in self._stats:
            self._stats[tenant_id] = {'hits': 0, 'misses': 0, 'sets': 0}
        self._stats[tenant_id]['sets'] += 1
    
    def get_stats(self, tenant_id: str) -> Dict[str, Any]:
        """Get statistics for tenant."""
        stats = self._stats.get(tenant_id, {'hits': 0, 'misses': 0, 'sets': 0})
        
        total_requests = stats['hits'] + stats['misses']
        hit_rate = stats['hits'] / total_requests if total_requests > 0 else 0.0
        
        return {
            **stats,
            'total_requests': total_requests,
            'hit_rate': hit_rate
        }
    
    def clear_stats(self, tenant_id: Optional[str] = None):
        """Clear statistics."""
        if tenant_id:
            self._stats.pop(tenant_id, None)
        else:
            self._stats.clear()


# Global cache instance
_global_cache = TenantCache()
_global_stats = CacheStats()


def get_cache() -> TenantCache:
    """Get global cache instance."""
    return _global_cache


def get_cache_stats() -> CacheStats:
    """Get global cache statistics."""
    return _global_stats


__all__ = [
    'TenantCache',
    'tenant_cached',
    'CacheStats',
    'get_cache',
    'get_cache_stats',
]
