"""
API Key Management
==================

Enterprise API key management with rotation, scoping, and usage tracking.

Features:
- API key generation and validation
- Key rotation and lifecycle management
- Scope-based access control
- Usage tracking and rate limiting
- Key expiration and revocation
- Audit logging
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Any, Set
from uuid import uuid4
import hashlib
import secrets
import threading
from collections import defaultdict


# ═══════════════════════════════════════════════════════════════════════════
# ENUMS & CONSTANTS
# ═══════════════════════════════════════════════════════════════════════════

class APIKeyStatus(Enum):
    """API key status."""
    ACTIVE = "active"
    EXPIRED = "expired"
    REVOKED = "revoked"
    SUSPENDED = "suspended"


class APIKeyScope(Enum):
    """API key access scope."""
    FULL_ACCESS = "full_access"
    READ_ONLY = "read_only"
    WRITE_ONLY = "write_only"
    MODEL_ACCESS = "model_access"
    WORKFLOW_ACCESS = "workflow_access"
    AGENT_ACCESS = "agent_access"
    ADMIN_ACCESS = "admin_access"
    BILLING_ACCESS = "billing_access"


class RotationPolicy(Enum):
    """Key rotation policy."""
    MANUAL = "manual"
    AUTOMATIC_30_DAYS = "automatic_30_days"
    AUTOMATIC_60_DAYS = "automatic_60_days"
    AUTOMATIC_90_DAYS = "automatic_90_days"
    AUTOMATIC_180_DAYS = "automatic_180_days"


# ═══════════════════════════════════════════════════════════════════════════
# API KEY DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class RateLimitConfig:
    """Rate limit configuration for API keys."""
    requests_per_second: Optional[int] = None
    requests_per_minute: Optional[int] = None
    requests_per_hour: Optional[int] = None
    requests_per_day: Optional[int] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "requests_per_second": self.requests_per_second,
            "requests_per_minute": self.requests_per_minute,
            "requests_per_hour": self.requests_per_hour,
            "requests_per_day": self.requests_per_day,
        }


@dataclass
class APIKeyMetadata:
    """API key metadata."""
    key_id: str
    name: str
    description: Optional[str] = None
    
    # Ownership
    user_id: Optional[str] = None
    tenant_id: Optional[str] = None
    
    # Scopes
    scopes: Set[APIKeyScope] = field(default_factory=set)
    
    # Status
    status: APIKeyStatus = APIKeyStatus.ACTIVE
    
    # Lifecycle
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    last_used_at: Optional[datetime] = None
    
    # Rotation
    rotation_policy: RotationPolicy = RotationPolicy.MANUAL
    next_rotation_at: Optional[datetime] = None
    
    # Rate limiting
    rate_limit: Optional[RateLimitConfig] = None
    
    # Restrictions
    allowed_ips: Set[str] = field(default_factory=set)
    allowed_origins: Set[str] = field(default_factory=set)
    
    # Metadata
    tags: Set[str] = field(default_factory=set)
    custom_data: Dict[str, Any] = field(default_factory=dict)
    
    def is_active(self) -> bool:
        """Check if key is active."""
        if self.status != APIKeyStatus.ACTIVE:
            return False
        
        if self.expires_at and datetime.now() > self.expires_at:
            return False
        
        return True
    
    def is_expired(self) -> bool:
        """Check if key is expired."""
        if self.expires_at is None:
            return False
        return datetime.now() > self.expires_at
    
    def needs_rotation(self) -> bool:
        """Check if key needs rotation."""
        if self.next_rotation_at is None:
            return False
        return datetime.now() > self.next_rotation_at
    
    def has_scope(self, scope: APIKeyScope) -> bool:
        """Check if key has specific scope."""
        return scope in self.scopes or APIKeyScope.FULL_ACCESS in self.scopes
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "key_id": self.key_id,
            "name": self.name,
            "description": self.description,
            "user_id": self.user_id,
            "tenant_id": self.tenant_id,
            "scopes": [s.value for s in self.scopes],
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "last_used_at": self.last_used_at.isoformat() if self.last_used_at else None,
            "rotation_policy": self.rotation_policy.value,
            "next_rotation_at": self.next_rotation_at.isoformat() if self.next_rotation_at else None,
            "is_active": self.is_active(),
            "needs_rotation": self.needs_rotation(),
        }


@dataclass
class APIKey:
    """API key with hashed value."""
    metadata: APIKeyMetadata
    key_hash: str  # SHA-256 hash of the actual key
    prefix: str  # Visible prefix (e.g., "sk_live_abc123...")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            **self.metadata.to_dict(),
            "prefix": self.prefix,
        }


@dataclass
class UsageRecord:
    """API key usage record."""
    record_id: str
    key_id: str
    
    # Request details
    timestamp: datetime
    endpoint: Optional[str] = None
    method: Optional[str] = None
    status_code: Optional[int] = None
    
    # Context
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    
    # Metrics
    response_time_ms: Optional[float] = None
    tokens_used: Optional[int] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "record_id": self.record_id,
            "key_id": self.key_id,
            "timestamp": self.timestamp.isoformat(),
            "endpoint": self.endpoint,
            "method": self.method,
            "status_code": self.status_code,
            "ip_address": self.ip_address,
            "user_agent": self.user_agent,
            "response_time_ms": self.response_time_ms,
            "tokens_used": self.tokens_used,
        }


# ═══════════════════════════════════════════════════════════════════════════
# API KEY MANAGER
# ═══════════════════════════════════════════════════════════════════════════

class APIKeyManager:
    """
    API Key Manager.
    
    Manages API keys with rotation, scoping, rate limiting, and usage tracking.
    
    Features:
    - Secure key generation and storage (hashed)
    - Key rotation (manual and automatic)
    - Scope-based access control
    - Rate limiting per key
    - Usage tracking and analytics
    - IP/origin restrictions
    - Key expiration
    
    Example:
        ```python
        api_keys = APIKeyManager()
        
        # Create API key
        key, metadata = api_keys.create_key(
            name="Production API Key",
            user_id="user_123",
            scopes={APIKeyScope.MODEL_ACCESS, APIKeyScope.WORKFLOW_ACCESS},
            expires_in_days=90
        )
        
        # Validate key
        validated = api_keys.validate_key(key)
        
        # Track usage
        api_keys.record_usage(
            key_id=metadata.key_id,
            endpoint="/api/v1/models",
            status_code=200
        )
        
        # Rotate key
        new_key = api_keys.rotate_key(metadata.key_id)
        ```
    """
    
    def __init__(
        self,
        key_prefix: str = "sk_live_",
        default_expiry_days: int = 90
    ):
        """
        Initialize API key manager.
        
        Args:
            key_prefix: Prefix for generated keys
            default_expiry_days: Default key expiry in days
        """
        self._keys: Dict[str, APIKey] = {}
        self._key_hash_index: Dict[str, str] = {}  # hash -> key_id
        self._lock = threading.RLock()
        
        self._key_prefix = key_prefix
        self._default_expiry_days = default_expiry_days
        
        # Usage tracking
        self._usage_records: List[UsageRecord] = []
        self._usage_counters: Dict[str, Dict[str, int]] = defaultdict(lambda: {
            "total_requests": 0,
            "successful_requests": 0,
            "failed_requests": 0,
            "total_tokens": 0,
        })
        
        # Rate limiting tracking
        self._rate_limit_windows: Dict[str, Dict[str, List[datetime]]] = defaultdict(lambda: {
            "second": [],
            "minute": [],
            "hour": [],
            "day": [],
        })
        
        # Statistics
        self._total_keys_created = 0
        self._total_keys_rotated = 0
        self._total_requests = 0
    
    # ═══════════════════════════════════════════════════════════════════════
    # KEY MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════
    
    def create_key(
        self,
        name: str,
        user_id: Optional[str] = None,
        tenant_id: Optional[str] = None,
        scopes: Optional[Set[APIKeyScope]] = None,
        description: Optional[str] = None,
        expires_in_days: Optional[int] = None,
        rotation_policy: RotationPolicy = RotationPolicy.MANUAL,
        rate_limit: Optional[RateLimitConfig] = None,
        allowed_ips: Optional[Set[str]] = None,
        allowed_origins: Optional[Set[str]] = None
    ) -> tuple[str, APIKeyMetadata]:
        """
        Create new API key.
        
        Args:
            name: Key name
            user_id: Owner user ID
            tenant_id: Owner tenant ID
            scopes: Access scopes
            description: Key description
            expires_in_days: Days until expiry (default: 90)
            rotation_policy: Automatic rotation policy
            rate_limit: Rate limit configuration
            allowed_ips: Allowed IP addresses
            allowed_origins: Allowed origins
        
        Returns:
            Tuple of (actual_key, metadata)
        """
        with self._lock:
            key_id = f"key_{uuid4().hex[:16]}"
            
            # Generate secure random key
            actual_key = self._generate_key()
            key_hash = self._hash_key(actual_key)
            prefix = actual_key[:len(self._key_prefix) + 8] + "..."
            
            # Calculate expiration
            expires_at = None
            if expires_in_days is None:
                expires_in_days = self._default_expiry_days
            if expires_in_days > 0:
                expires_at = datetime.now() + timedelta(days=expires_in_days)
            
            # Calculate next rotation
            next_rotation_at = None
            if rotation_policy != RotationPolicy.MANUAL:
                rotation_days = self._get_rotation_days(rotation_policy)
                next_rotation_at = datetime.now() + timedelta(days=rotation_days)
            
            # Create metadata
            metadata = APIKeyMetadata(
                key_id=key_id,
                name=name,
                description=description,
                user_id=user_id,
                tenant_id=tenant_id,
                scopes=scopes or {APIKeyScope.READ_ONLY},
                expires_at=expires_at,
                rotation_policy=rotation_policy,
                next_rotation_at=next_rotation_at,
                rate_limit=rate_limit,
                allowed_ips=allowed_ips or set(),
                allowed_origins=allowed_origins or set(),
            )
            
            # Store key
            api_key = APIKey(
                metadata=metadata,
                key_hash=key_hash,
                prefix=prefix,
            )
            
            self._keys[key_id] = api_key
            self._key_hash_index[key_hash] = key_id
            
            self._total_keys_created += 1
            
            return actual_key, metadata
    
    def get_key(self, key_id: str) -> Optional[APIKey]:
        """Get API key by ID."""
        with self._lock:
            return self._keys.get(key_id)
    
    def list_keys(
        self,
        user_id: Optional[str] = None,
        tenant_id: Optional[str] = None,
        status: Optional[APIKeyStatus] = None,
        active_only: bool = True
    ) -> List[APIKey]:
        """
        List API keys.
        
        Args:
            user_id: Filter by user ID
            tenant_id: Filter by tenant ID
            status: Filter by status
            active_only: Only return active keys
        
        Returns:
            List of API keys
        """
        with self._lock:
            keys = list(self._keys.values())
            
            if user_id:
                keys = [k for k in keys if k.metadata.user_id == user_id]
            
            if tenant_id:
                keys = [k for k in keys if k.metadata.tenant_id == tenant_id]
            
            if status:
                keys = [k for k in keys if k.metadata.status == status]
            
            if active_only:
                keys = [k for k in keys if k.metadata.is_active()]
            
            return keys
    
    def revoke_key(self, key_id: str) -> bool:
        """
        Revoke API key.
        
        Args:
            key_id: Key ID to revoke
        
        Returns:
            True if revoked, False if not found
        """
        with self._lock:
            key = self.get_key(key_id)
            if not key:
                return False
            
            key.metadata.status = APIKeyStatus.REVOKED
            key.metadata.updated_at = datetime.now()
            
            return True
    
    def delete_key(self, key_id: str) -> bool:
        """
        Delete API key permanently.
        
        Args:
            key_id: Key ID to delete
        
        Returns:
            True if deleted, False if not found
        """
        with self._lock:
            key = self.get_key(key_id)
            if not key:
                return False
            
            # Remove from indices
            del self._key_hash_index[key.key_hash]
            del self._keys[key_id]
            
            return True
    
    # ═══════════════════════════════════════════════════════════════════════
    # KEY VALIDATION
    # ═══════════════════════════════════════════════════════════════════════
    
    def validate_key(
        self,
        key_value: str,
        required_scope: Optional[APIKeyScope] = None,
        ip_address: Optional[str] = None,
        origin: Optional[str] = None
    ) -> Optional[APIKeyMetadata]:
        """
        Validate API key.
        
        Args:
            key_value: Actual key value
            required_scope: Required scope for this request
            ip_address: Client IP address
            origin: Request origin
        
        Returns:
            Key metadata if valid, None otherwise
        """
        with self._lock:
            # Hash and lookup key
            key_hash = self._hash_key(key_value)
            key_id = self._key_hash_index.get(key_hash)
            
            if not key_id:
                return None
            
            key = self.get_key(key_id)
            if not key:
                return None
            
            # Check if key is active
            if not key.metadata.is_active():
                return None
            
            # Check scope
            if required_scope and not key.metadata.has_scope(required_scope):
                return None
            
            # Check IP restrictions
            if key.metadata.allowed_ips and ip_address:
                if ip_address not in key.metadata.allowed_ips:
                    return None
            
            # Check origin restrictions
            if key.metadata.allowed_origins and origin:
                if origin not in key.metadata.allowed_origins:
                    return None
            
            # Update last used
            key.metadata.last_used_at = datetime.now()
            
            return key.metadata
    
    # ═══════════════════════════════════════════════════════════════════════
    # KEY ROTATION
    # ═══════════════════════════════════════════════════════════════════════
    
    def rotate_key(
        self,
        key_id: str,
        grace_period_days: int = 7
    ) -> tuple[str, APIKeyMetadata]:
        """
        Rotate API key.
        
        Creates a new key with same settings and marks old key for expiration.
        
        Args:
            key_id: Key ID to rotate
            grace_period_days: Days before old key expires
        
        Returns:
            Tuple of (new_key, new_metadata)
        
        Raises:
            ValueError: If key not found
        """
        with self._lock:
            old_key = self.get_key(key_id)
            if not old_key:
                raise ValueError(f"Key {key_id} not found")
            
            # Create new key with same settings
            new_key_value, new_metadata = self.create_key(
                name=f"{old_key.metadata.name} (rotated)",
                user_id=old_key.metadata.user_id,
                tenant_id=old_key.metadata.tenant_id,
                scopes=old_key.metadata.scopes.copy(),
                description=f"Rotated from {key_id}",
                rotation_policy=old_key.metadata.rotation_policy,
                rate_limit=old_key.metadata.rate_limit,
                allowed_ips=old_key.metadata.allowed_ips.copy(),
                allowed_origins=old_key.metadata.allowed_origins.copy(),
            )
            
            # Mark old key for expiration (grace period)
            old_key.metadata.expires_at = datetime.now() + timedelta(days=grace_period_days)
            old_key.metadata.updated_at = datetime.now()
            
            # Update next rotation for new key if automatic
            if old_key.metadata.rotation_policy != RotationPolicy.MANUAL:
                rotation_days = self._get_rotation_days(old_key.metadata.rotation_policy)
                new_metadata.next_rotation_at = datetime.now() + timedelta(days=rotation_days)
            
            self._total_keys_rotated += 1
            
            return new_key_value, new_metadata
    
    def get_keys_needing_rotation(self) -> List[APIKey]:
        """Get all keys that need rotation."""
        with self._lock:
            return [k for k in self._keys.values() if k.metadata.needs_rotation()]
    
    # ═══════════════════════════════════════════════════════════════════════
    # USAGE TRACKING
    # ═══════════════════════════════════════════════════════════════════════
    
    def record_usage(
        self,
        key_id: str,
        endpoint: Optional[str] = None,
        method: Optional[str] = None,
        status_code: Optional[int] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        response_time_ms: Optional[float] = None,
        tokens_used: Optional[int] = None
    ) -> UsageRecord:
        """
        Record API key usage.
        
        Args:
            key_id: Key ID
            endpoint: API endpoint
            method: HTTP method
            status_code: Response status code
            ip_address: Client IP
            user_agent: Client user agent
            response_time_ms: Response time in milliseconds
            tokens_used: Tokens consumed
        
        Returns:
            Usage record
        """
        with self._lock:
            record = UsageRecord(
                record_id=f"usage_{uuid4().hex[:12]}",
                key_id=key_id,
                timestamp=datetime.now(),
                endpoint=endpoint,
                method=method,
                status_code=status_code,
                ip_address=ip_address,
                user_agent=user_agent,
                response_time_ms=response_time_ms,
                tokens_used=tokens_used,
            )
            
            self._usage_records.append(record)
            
            # Update counters
            counters = self._usage_counters[key_id]
            counters["total_requests"] += 1
            
            if status_code and 200 <= status_code < 300:
                counters["successful_requests"] += 1
            elif status_code and status_code >= 400:
                counters["failed_requests"] += 1
            
            if tokens_used:
                counters["total_tokens"] += tokens_used
            
            self._total_requests += 1
            
            return record
    
    def get_key_usage(
        self,
        key_id: str,
        since: Optional[datetime] = None,
        until: Optional[datetime] = None
    ) -> List[UsageRecord]:
        """
        Get usage records for key.
        
        Args:
            key_id: Key ID
            since: Start time filter
            until: End time filter
        
        Returns:
            List of usage records
        """
        with self._lock:
            records = [r for r in self._usage_records if r.key_id == key_id]
            
            if since:
                records = [r for r in records if r.timestamp >= since]
            
            if until:
                records = [r for r in records if r.timestamp <= until]
            
            return records
    
    def get_key_statistics(self, key_id: str) -> Dict[str, Any]:
        """Get usage statistics for key."""
        with self._lock:
            key = self.get_key(key_id)
            if not key:
                return {}
            
            counters = self._usage_counters[key_id]
            
            return {
                "key_id": key_id,
                "key_name": key.metadata.name,
                "status": key.metadata.status.value,
                "is_active": key.metadata.is_active(),
                "created_at": key.metadata.created_at.isoformat(),
                "last_used_at": key.metadata.last_used_at.isoformat() if key.metadata.last_used_at else None,
                "total_requests": counters["total_requests"],
                "successful_requests": counters["successful_requests"],
                "failed_requests": counters["failed_requests"],
                "total_tokens": counters["total_tokens"],
            }
    
    # ═══════════════════════════════════════════════════════════════════════
    # RATE LIMITING
    # ═══════════════════════════════════════════════════════════════════════
    
    def check_rate_limit(self, key_id: str) -> bool:
        """
        Check if key is within rate limits.
        
        Args:
            key_id: Key ID
        
        Returns:
            True if within limits, False if exceeded
        """
        with self._lock:
            key = self.get_key(key_id)
            if not key or not key.metadata.rate_limit:
                return True
            
            rate_limit = key.metadata.rate_limit
            windows = self._rate_limit_windows[key_id]
            now = datetime.now()
            
            # Clean old timestamps and check limits
            if rate_limit.requests_per_second:
                windows["second"] = [t for t in windows["second"] if (now - t).total_seconds() < 1]
                if len(windows["second"]) >= rate_limit.requests_per_second:
                    return False
            
            if rate_limit.requests_per_minute:
                windows["minute"] = [t for t in windows["minute"] if (now - t).total_seconds() < 60]
                if len(windows["minute"]) >= rate_limit.requests_per_minute:
                    return False
            
            if rate_limit.requests_per_hour:
                windows["hour"] = [t for t in windows["hour"] if (now - t).total_seconds() < 3600]
                if len(windows["hour"]) >= rate_limit.requests_per_hour:
                    return False
            
            if rate_limit.requests_per_day:
                windows["day"] = [t for t in windows["day"] if (now - t).total_seconds() < 86400]
                if len(windows["day"]) >= rate_limit.requests_per_day:
                    return False
            
            # Record this request
            windows["second"].append(now)
            windows["minute"].append(now)
            windows["hour"].append(now)
            windows["day"].append(now)
            
            return True
    
    # ═══════════════════════════════════════════════════════════════════════
    # STATISTICS
    # ═══════════════════════════════════════════════════════════════════════
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get global API key statistics."""
        with self._lock:
            active_keys = len([k for k in self._keys.values() if k.metadata.is_active()])
            expired_keys = len([k for k in self._keys.values() if k.metadata.is_expired()])
            revoked_keys = len([k for k in self._keys.values() if k.metadata.status == APIKeyStatus.REVOKED])
            keys_needing_rotation = len(self.get_keys_needing_rotation())
            
            return {
                "total_keys": len(self._keys),
                "active_keys": active_keys,
                "expired_keys": expired_keys,
                "revoked_keys": revoked_keys,
                "keys_needing_rotation": keys_needing_rotation,
                "total_keys_created": self._total_keys_created,
                "total_keys_rotated": self._total_keys_rotated,
                "total_requests": self._total_requests,
                "total_usage_records": len(self._usage_records),
            }
    
    # ═══════════════════════════════════════════════════════════════════════
    # INTERNAL HELPERS
    # ═══════════════════════════════════════════════════════════════════════
    
    def _generate_key(self) -> str:
        """Generate secure random API key."""
        random_part = secrets.token_urlsafe(48)
        return f"{self._key_prefix}{random_part}"
    
    def _hash_key(self, key: str) -> str:
        """Hash API key using SHA-256."""
        return hashlib.sha256(key.encode()).hexdigest()
    
    def _get_rotation_days(self, policy: RotationPolicy) -> int:
        """Get rotation period in days for policy."""
        rotation_map = {
            RotationPolicy.AUTOMATIC_30_DAYS: 30,
            RotationPolicy.AUTOMATIC_60_DAYS: 60,
            RotationPolicy.AUTOMATIC_90_DAYS: 90,
            RotationPolicy.AUTOMATIC_180_DAYS: 180,
        }
        return rotation_map.get(policy, 0)


# ═══════════════════════════════════════════════════════════════════════════
# EXPORTS
# ═══════════════════════════════════════════════════════════════════════════

__all__ = [
    # Enums
    "APIKeyStatus",
    "APIKeyScope",
    "RotationPolicy",
    
    # Data structures
    "RateLimitConfig",
    "APIKeyMetadata",
    "APIKey",
    "UsageRecord",
    
    # Manager
    "APIKeyManager",
]
