"""
Tenant Context Propagation - Core Module

Provides thread-safe tenant context with automatic enforcement.
Makes accidental bypass structurally impossible.

Key Features:
- Async-safe context storage via contextvars
- Mandatory tenant context for data operations
- Automatic audit logging
- Type-safe tenant identity
"""

from contextvars import ContextVar, Token
from typing import Optional, TypeVar, Callable, Any, TYPE_CHECKING
from dataclasses import dataclass, field
from datetime import datetime
import functools
import inspect
import hashlib
import traceback
import json

if TYPE_CHECKING:
    from ..enterprise.reliability.gde.tenants import TenantProfile

# Thread-local (async-safe) storage
_tenant_context: ContextVar[Optional['TenantIdentity']] = ContextVar(
    'tenant_context',
    default=None
)


@dataclass(frozen=True)
class TenantIdentity:
    """
    Immutable cryptographic tenant identity.
    
    Attributes:
        tenant_id: Unique tenant identifier (UUID)
        tenant_hash: SHA-256 hash for verification
        isolation_key: Per-tenant AES-256 encryption key
        tier: Subscription tier (free, pro, enterprise)
        namespace: Kubernetes namespace for physical isolation
        shard_id: Consistent hash shard assignment
        created_at: Tenant creation timestamp
        auth_signature: Ed25519 signature for authenticity
        profile: Optional reference to TenantProfile
    """
    tenant_id: str
    tenant_hash: bytes
    isolation_key: bytes
    tier: str
    namespace: str
    shard_id: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)
    auth_signature: Optional[bytes] = None
    profile: Optional[Any] = None  # TenantProfile reference
    
    def __post_init__(self):
        """Validate on construction."""
        if not self.tenant_id or len(self.tenant_id) < 8:
            raise ValueError("Invalid tenant_id: must be at least 8 characters")
        
        if len(self.isolation_key) != 32:
            raise ValueError("isolation_key must be 32 bytes (AES-256)")
        
        if self.tier not in ['free', 'pro', 'premium', 'enterprise']:
            raise ValueError(f"Invalid tier: {self.tier}")
    
    def derive_resource_key(self, resource_type: str) -> bytes:
        """
        Derive resource-specific encryption key using HKDF pattern.
        
        Args:
            resource_type: Type of resource (memory, rag, cache, etc.)
            
        Returns:
            32-byte derived key
        """
        import hmac
        
        # Simple HKDF-like derivation
        info = f"{resource_type}:{self.tenant_id}".encode()
        derived = hmac.new(
            self.isolation_key,
            info,
            hashlib.sha256
        ).digest()
        
        return derived
    
    def verify_signature(self, public_key: bytes) -> bool:
        """
        Verify tenant identity signature using Ed25519.
        
        Args:
            public_key: Ed25519 public key (32 bytes)
            
        Returns:
            True if signature is valid, False otherwise (fail-closed)
        """
        if self.auth_signature is None:
            return False
        
        try:
            from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
            
            # Load public key from raw bytes
            key = Ed25519PublicKey.from_public_bytes(public_key)
            
            # Verify signature against tenant_id bytes
            key.verify(self.auth_signature, self.tenant_id.encode('utf-8'))
            
            return True
        except Exception:
            # Fail closed: any exception means verification failed
            return False
    
    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            'tenant_id': self.tenant_id,
            'tenant_hash': self.tenant_hash.hex(),
            'tier': self.tier,
            'namespace': self.namespace,
            'shard_id': self.shard_id,
            'created_at': self.created_at.isoformat()
        }
    
    @classmethod
    def from_profile(cls, profile: 'TenantProfile', isolation_key: bytes) -> 'TenantIdentity':
        """
        Create TenantIdentity from existing TenantProfile.
        
        Args:
            profile: TenantProfile from GDE system
            isolation_key: Encryption key for tenant
            
        Returns:
            TenantIdentity instance
        """
        # Generate tenant hash
        tenant_hash = hashlib.sha256(
            f"{profile.tenant_id}:{profile.tier.value}".encode()
        ).digest()
        
        # Determine namespace based on tier
        if profile.tier.value == 'enterprise':
            namespace = f"tenant-{profile.tenant_id}"
        else:
            namespace = f"tenant-shared-{profile.tier.value}"
        
        # Calculate shard ID
        shard_id = int(hashlib.sha256(profile.tenant_id.encode()).hexdigest(), 16) % 256
        
        return cls(
            tenant_id=profile.tenant_id,
            tenant_hash=tenant_hash,
            isolation_key=isolation_key,
            tier=profile.tier.value,
            namespace=namespace,
            shard_id=shard_id,
            profile=profile
        )


class TenantContextError(Exception):
    """Base exception for tenant context violations."""
    pass


class TenantContextMissingError(TenantContextError):
    """Raised when operation requires tenant context but none exists."""
    
    def __init__(self, operation: str, stack_trace: str):
        self.operation = operation
        self.stack_trace = stack_trace
        super().__init__(
            f"[SECURITY ERROR] Operation '{operation}' requires tenant context but none was set.\n"
            f"All data operations MUST have tenant context.\n"
            f"Stack trace:\n{stack_trace}"
        )


class TenantContextViolationError(TenantContextError):
    """Raised when tenant context is violated or tampered with."""
    pass


class TenantContext:
    """
    Tenant context manager with automatic enforcement.
    
    Design Principles:
    - Explicit activation required (no ambient defaults)
    - Automatic cleanup via context manager
    - Validation on every access
    - Audit trail of context usage
    
    Example:
        >>> tenant = TenantIdentity(...)
        >>> with TenantContext.activate(tenant):
        ...     # All operations have tenant context
        ...     data = database.query(...)
    """
    
    @classmethod
    def _current_unsafe_for_testing_only(cls) -> Optional[TenantIdentity]:
        """
        UNSAFE: Get current tenant context without enforcement.
        
        WARNING: This method can return None, leading to cross-tenant data leakage.
        DO NOT USE in production code. For testing only.
        
        For all production operations, use require() which enforces tenant context.
        
        Returns:
            Current TenantIdentity or None
        """
        return _tenant_context.get()
    
    @classmethod
    def require(cls) -> TenantIdentity:
        """
        Get current tenant context or raise TenantContextMissingError.
        
        THIS IS THE PRIMARY API FOR ALL DATA OPERATIONS.
        
        Returns:
            Current TenantIdentity
            
        Raises:
            TenantContextMissingError: If no tenant context is active
            
        Example:
            >>> def query_documents(query: str):
            ...     tenant = TenantContext.require()  # Enforced!
            ...     return db.query(
            ...         "SELECT * FROM docs WHERE tenant_id = ?",
            ...         tenant.tenant_id
            ...     )
        """
        tenant = _tenant_context.get()
        
        if tenant is None:
            # Capture stack trace for debugging
            stack = ''.join(traceback.format_stack())
            
            # Get calling function name
            frame = inspect.currentframe()
            if frame and frame.f_back:
                operation = f"{frame.f_back.f_code.co_filename}:{frame.f_back.f_lineno}"
            else:
                operation = "unknown"
            
            # Log security violation
            _audit_log.record_security_violation(
                violation_type="missing_tenant_context",
                operation=operation,
                stack_trace=stack
            )
            
            raise TenantContextMissingError(operation, stack)
        
        # Audit context access
        frame = inspect.currentframe()
        if frame and frame.f_back:
            operation_name = frame.f_back.f_code.co_name
            _audit_log.record_tenant_context_access(
                tenant_id=tenant.tenant_id,
                operation=operation_name
            )
        
        return tenant
    
    @classmethod
    def set(cls, tenant: TenantIdentity) -> Token:
        """
        Set tenant context. Returns token for manual reset.
        
        Prefer using activate() context manager instead.
        
        Args:
            tenant: TenantIdentity to activate
            
        Returns:
            Token for resetting context
            
        Raises:
            TypeError: If tenant is not TenantIdentity instance
        """
        if not isinstance(tenant, TenantIdentity):
            raise TypeError(f"tenant must be TenantIdentity instance, got {type(tenant)}")
        
        token = _tenant_context.set(tenant)
        
        # Log context activation
        frame = inspect.currentframe()
        if frame and frame.f_back:
            caller = frame.f_back.f_code.co_name
            _audit_log.record_tenant_context_set(
                tenant_id=tenant.tenant_id,
                caller=caller
            )
        
        return token
    
    @classmethod
    def reset(cls, token: Token):
        """
        Reset to previous context state.
        
        Args:
            token: Token returned by set()
        """
        _tenant_context.reset(token)
    
    @classmethod
    def activate(cls, tenant: TenantIdentity):
        """
        Context manager for safe tenant scope activation.
        
        Args:
            tenant: TenantIdentity to activate
            
        Returns:
            Context manager
            
        Example:
            >>> with TenantContext.activate(tenant):
            ...     # All operations in this block have tenant context
            ...     documents = rag.search("query")
            ...     memory.store(session_id, data)
        """
        return _TenantContextManager(tenant)
    
    @classmethod
    def clear(cls):
        """Clear current tenant context (for testing only)."""
        token = _tenant_context.set(None)
        return token


class _TenantContextManager:
    """Internal context manager implementation."""
    
    def __init__(self, tenant: TenantIdentity):
        self.tenant = tenant
        self.token: Optional[Token] = None
    
    def __enter__(self) -> TenantIdentity:
        self.token = TenantContext.set(self.tenant)
        return self.tenant
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.token is not None:
            TenantContext.reset(self.token)
        return False


# ============================================================================
# Decorator: Automatic Tenant Context Enforcement
# ============================================================================

def requires_tenant(func: Callable) -> Callable:
    """
    Decorator that enforces tenant context exists before function execution.
    
    Applied to ANY function that accesses tenant data.
    
    Example:
        >>> @requires_tenant
        ... def get_user_documents(user_id: str):
        ...     tenant = TenantContext.require()
        ...     return db.query(...)
    
    If tenant context is missing, raises TenantContextMissingError BEFORE
    the function body executes, preventing any accidental data access.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        # Pre-flight check: tenant context MUST exist
        TenantContext.require()
        
        # Execute function
        return func(*args, **kwargs)
    
    # Mark function as requiring tenant context (for static analysis)
    wrapper.__requires_tenant__ = True
    
    return wrapper


def provides_tenant(tenant_param: str = 'tenant'):
    """
    Decorator that automatically extracts tenant from parameter and activates context.
    
    Example:
        >>> @provides_tenant(tenant_param='tenant')
        ... def handle_request(tenant: TenantIdentity, query: str):
        ...     # Tenant context automatically active here
        ...     return search_documents(query)
    
    The decorated function's tenant parameter is used to activate context
    for the entire function scope.
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Extract tenant from parameters
            sig = inspect.signature(func)
            bound_args = sig.bind(*args, **kwargs)
            bound_args.apply_defaults()
            
            if tenant_param not in bound_args.arguments:
                raise ValueError(
                    f"Function {func.__name__} decorated with @provides_tenant "
                    f"but has no parameter '{tenant_param}'"
                )
            
            tenant = bound_args.arguments[tenant_param]
            
            if not isinstance(tenant, TenantIdentity):
                raise TypeError(
                    f"Parameter '{tenant_param}' must be TenantIdentity, "
                    f"got {type(tenant)}"
                )
            
            # Activate context for function scope
            with TenantContext.activate(tenant):
                return func(*args, **kwargs)
        
        wrapper.__provides_tenant__ = True
        return wrapper
    
    return decorator


# ============================================================================
# Audit Logging
# ============================================================================

class TenantContextAuditLog:
    """Audit logger for tenant context operations."""
    
    def __init__(self):
        self.log_entries = []  # In-memory for now, can be backed by file/DB
    
    def record_tenant_context_set(self, tenant_id: str, caller: str):
        """Log context activation."""
        entry = {
            "event": "tenant_context_set",
            "tenant_id": tenant_id,
            "caller": caller,
            "timestamp": datetime.utcnow().isoformat()
        }
        self._write_log(entry)
    
    def record_tenant_context_access(self, tenant_id: str, operation: str):
        """Log context access."""
        entry = {
            "event": "tenant_context_access",
            "tenant_id": tenant_id,
            "operation": operation,
            "timestamp": datetime.utcnow().isoformat()
        }
        self._write_log(entry)
    
    def record_security_violation(
        self, 
        violation_type: str, 
        operation: str,
        stack_trace: str
    ):
        """Log security violation (missing context, etc.)."""
        entry = {
            "event": "security_violation",
            "violation_type": violation_type,
            "operation": operation,
            "stack_trace": stack_trace,
            "timestamp": datetime.utcnow().isoformat(),
            "severity": "CRITICAL"
        }
        self._write_log(entry)
    
    def _write_log(self, entry: dict):
        """Write to audit log backend."""
        self.log_entries.append(entry)
        
        # Also print to stderr for immediate visibility
        import sys
        print(f"[AUDIT] {json.dumps(entry)}", file=sys.stderr)
    
    def get_logs(self, tenant_id: Optional[str] = None, limit: int = 100) -> list:
        """Retrieve audit logs."""
        logs = self.log_entries
        
        if tenant_id:
            logs = [log for log in logs if log.get('tenant_id') == tenant_id]
        
        return logs[-limit:]
    
    def clear_logs(self):
        """Clear audit logs (for testing only)."""
        self.log_entries.clear()


# Global audit log instance
_audit_log = TenantContextAuditLog()


# ============================================================================
# Utility Functions
# ============================================================================

def create_tenant_identity(
    tenant_id: str,
    tier: str = 'free',
    isolation_key: Optional[bytes] = None
) -> TenantIdentity:
    """
    Create a TenantIdentity with sensible defaults.
    
    Args:
        tenant_id: Unique tenant identifier
        tier: Subscription tier
        isolation_key: Optional encryption key (generated if not provided)
        
    Returns:
        TenantIdentity instance
    """
    import secrets
    
    if isolation_key is None:
        isolation_key = secrets.token_bytes(32)
    
    tenant_hash = hashlib.sha256(f"{tenant_id}:{tier}".encode()).digest()
    
    namespace = f"tenant-{tier}-{tenant_id[:8]}"
    shard_id = int(hashlib.sha256(tenant_id.encode()).hexdigest(), 16) % 256
    
    return TenantIdentity(
        tenant_id=tenant_id,
        tenant_hash=tenant_hash,
        isolation_key=isolation_key,
        tier=tier,
        namespace=namespace,
        shard_id=shard_id
    )


def get_audit_log() -> TenantContextAuditLog:
    """Get global audit log instance."""
    return _audit_log


__all__ = [
    'TenantIdentity',
    'TenantContext',
    'TenantContextError',
    'TenantContextMissingError',
    'TenantContextViolationError',
    'requires_tenant',
    'provides_tenant',
    'create_tenant_identity',
    'get_audit_log',
]
