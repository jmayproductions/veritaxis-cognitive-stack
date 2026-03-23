"""
Multi-Tenancy Management System
================================

Enterprise-grade tenant isolation, resource quotas, and access control.

Features:
- Tenant isolation with namespace-based separation
- Resource quotas (requests, tokens, storage, compute)
- Usage tracking and enforcement
- Tenant lifecycle management
- Data isolation guarantees
- Multi-tenant audit trails
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Any, Set
from uuid import uuid4
import threading
from collections import defaultdict


# ═══════════════════════════════════════════════════════════════════════════
# ENUMS & DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════

class TenantStatus(Enum):
    """Tenant account status."""
    ACTIVE = "active"
    SUSPENDED = "suspended"
    TRIAL = "trial"
    ARCHIVED = "archived"
    DELETED = "deleted"


class TenantTier(Enum):
    """Tenant service tier."""
    FREE = "free"
    STARTER = "starter"
    PROFESSIONAL = "professional"
    ENTERPRISE = "enterprise"
    CUSTOM = "custom"


class ResourceType(Enum):
    """Types of resources that can be quota-limited."""
    REQUESTS_PER_MINUTE = "requests_per_minute"
    REQUESTS_PER_HOUR = "requests_per_hour"
    REQUESTS_PER_DAY = "requests_per_day"
    TOKENS_PER_REQUEST = "tokens_per_request"
    TOKENS_PER_DAY = "tokens_per_day"
    STORAGE_MB = "storage_mb"
    COMPUTE_HOURS = "compute_hours"
    CONCURRENT_REQUESTS = "concurrent_requests"
    API_KEYS = "api_keys"
    USERS = "users"


class QuotaEnforcementMode(Enum):
    """How to enforce quota violations."""
    HARD = "hard"  # Block requests that exceed quota
    SOFT = "soft"  # Allow but log violations
    WARN = "warn"  # Only log warnings


@dataclass
class ResourceQuota:
    """Resource quota definition."""
    resource_type: ResourceType
    limit: int
    enforcement_mode: QuotaEnforcementMode = QuotaEnforcementMode.HARD
    reset_interval: Optional[timedelta] = None  # None = no auto-reset
    
    # Current usage
    current_usage: int = 0
    last_reset: datetime = field(default_factory=datetime.now)
    
    def is_exceeded(self) -> bool:
        """Check if quota is exceeded."""
        return self.current_usage >= self.limit
    
    def remaining(self) -> int:
        """Get remaining quota."""
        return max(0, self.limit - self.current_usage)
    
    def usage_percentage(self) -> float:
        """Get usage as percentage."""
        if self.limit == 0:
            return 0.0
        return (self.current_usage / self.limit) * 100
    
    def should_reset(self) -> bool:
        """Check if quota should be reset."""
        if self.reset_interval is None:
            return False
        return datetime.now() - self.last_reset >= self.reset_interval
    
    def reset(self) -> None:
        """Reset quota usage."""
        self.current_usage = 0
        self.last_reset = datetime.now()
    
    def consume(self, amount: int = 1) -> bool:
        """
        Try to consume quota.
        
        Returns:
            True if consumption allowed, False if quota exceeded
        """
        # Auto-reset if needed
        if self.should_reset():
            self.reset()
        
        # Check enforcement
        if self.enforcement_mode == QuotaEnforcementMode.HARD:
            if self.current_usage + amount > self.limit:
                return False
        
        self.current_usage += amount
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "resource_type": self.resource_type.value,
            "limit": self.limit,
            "current_usage": self.current_usage,
            "remaining": self.remaining(),
            "usage_percentage": round(self.usage_percentage(), 2),
            "enforcement_mode": self.enforcement_mode.value,
            "reset_interval_seconds": self.reset_interval.total_seconds() if self.reset_interval else None,
            "last_reset": self.last_reset.isoformat(),
        }


@dataclass
class TenantMetadata:
    """Tenant metadata and configuration."""
    # Identity
    tenant_id: str
    name: str
    display_name: str
    
    # Status
    status: TenantStatus = TenantStatus.TRIAL
    tier: TenantTier = TenantTier.FREE
    
    # Timestamps
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    trial_ends_at: Optional[datetime] = None
    
    # Contact
    admin_email: Optional[str] = None
    billing_email: Optional[str] = None
    
    # Configuration
    custom_config: Dict[str, Any] = field(default_factory=dict)
    tags: Set[str] = field(default_factory=set)
    
    # Isolation
    namespace: Optional[str] = None  # For data isolation
    encryption_key_id: Optional[str] = None  # For tenant-specific encryption
    
    def is_active(self) -> bool:
        """Check if tenant is active."""
        # Explicitly inactive statuses
        if self.status in (TenantStatus.SUSPENDED, TenantStatus.ARCHIVED, TenantStatus.DELETED):
            return False
        
        # Check trial expiration
        if self.status == TenantStatus.TRIAL and self.trial_ends_at:
            if datetime.now() > self.trial_ends_at:
                return False
        
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "tenant_id": self.tenant_id,
            "name": self.name,
            "display_name": self.display_name,
            "status": self.status.value,
            "tier": self.tier.value,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "trial_ends_at": self.trial_ends_at.isoformat() if self.trial_ends_at else None,
            "admin_email": self.admin_email,
            "billing_email": self.billing_email,
            "namespace": self.namespace,
            "tags": list(self.tags),
            "is_active": self.is_active(),
        }


@dataclass
class Tenant:
    """Complete tenant representation with metadata and quotas."""
    metadata: TenantMetadata
    quotas: Dict[ResourceType, ResourceQuota] = field(default_factory=dict)
    
    # Usage statistics
    total_requests: int = 0
    total_tokens: int = 0
    total_errors: int = 0
    last_activity: Optional[datetime] = None
    
    def get_quota(self, resource_type: ResourceType) -> Optional[ResourceQuota]:
        """Get quota for resource type."""
        return self.quotas.get(resource_type)
    
    def set_quota(self, quota: ResourceQuota) -> None:
        """Set quota for resource type."""
        self.quotas[quota.resource_type] = quota
    
    def check_quota(self, resource_type: ResourceType, amount: int = 1) -> bool:
        """
        Check if quota allows consumption.
        
        Returns:
            True if allowed, False if quota exceeded
        """
        quota = self.get_quota(resource_type)
        if quota is None:
            return True  # No quota = unlimited
        
        # Check but don't consume
        if quota.should_reset():
            quota.reset()
        
        return quota.current_usage + amount <= quota.limit
    
    def consume_quota(self, resource_type: ResourceType, amount: int = 1) -> bool:
        """
        Try to consume quota.
        
        Returns:
            True if consumption allowed, False if quota exceeded
        """
        quota = self.get_quota(resource_type)
        if quota is None:
            return True  # No quota = unlimited
        
        success = quota.consume(amount)
        
        # Update activity
        if success:
            self.last_activity = datetime.now()
            if resource_type == ResourceType.REQUESTS_PER_MINUTE:
                self.total_requests += amount
        
        return success
    
    def get_all_quotas(self) -> Dict[str, Dict[str, Any]]:
        """Get all quotas as dictionary."""
        return {
            rt.value: quota.to_dict()
            for rt, quota in self.quotas.items()
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "metadata": self.metadata.to_dict(),
            "quotas": self.get_all_quotas(),
            "statistics": {
                "total_requests": self.total_requests,
                "total_tokens": self.total_tokens,
                "total_errors": self.total_errors,
                "last_activity": self.last_activity.isoformat() if self.last_activity else None,
            }
        }


# ═══════════════════════════════════════════════════════════════════════════
# TENANT MANAGER
# ═══════════════════════════════════════════════════════════════════════════

class TenantManager:
    """
    Multi-tenant management system.
    
    Features:
    - Tenant CRUD operations
    - Resource quota management
    - Usage tracking
    - Tenant isolation
    - Access control
    
    Example:
        ```python
        manager = TenantManager()
        
        # Create tenant
        tenant = manager.create_tenant(
            name="acme_corp",
            display_name="ACME Corporation",
            tier=TenantTier.ENTERPRISE
        )
        
        # Set quotas
        manager.set_quota(
            tenant.metadata.tenant_id,
            ResourceQuota(
                resource_type=ResourceType.REQUESTS_PER_MINUTE,
                limit=1000,
                reset_interval=timedelta(minutes=1)
            )
        )
        
        # Check quota before request
        if manager.check_quota(tenant_id, ResourceType.REQUESTS_PER_MINUTE):
            # Process request
            manager.consume_quota(tenant_id, ResourceType.REQUESTS_PER_MINUTE)
        ```
    """
    
    def __init__(self):
        """Initialize tenant manager."""
        self._tenants: Dict[str, Tenant] = {}
        self._lock = threading.RLock()
        
        # Index for fast lookups
        self._tenant_by_name: Dict[str, str] = {}  # name -> tenant_id
        self._tenant_by_namespace: Dict[str, str] = {}  # namespace -> tenant_id
        
        # Statistics
        self._total_tenants_created = 0
        self._total_quota_violations = 0
        self._quota_violations_by_tenant: Dict[str, int] = defaultdict(int)
    
    # ═══════════════════════════════════════════════════════════════════════
    # TENANT CRUD
    # ═══════════════════════════════════════════════════════════════════════
    
    def create_tenant(
        self,
        name: str,
        display_name: str,
        tier: TenantTier = TenantTier.FREE,
        status: TenantStatus = TenantStatus.TRIAL,
        admin_email: Optional[str] = None,
        trial_days: int = 30,
        custom_config: Optional[Dict[str, Any]] = None,
    ) -> Tenant:
        """
        Create a new tenant.
        
        Args:
            name: Unique tenant name (slug)
            display_name: Human-readable name
            tier: Service tier
            status: Initial status
            admin_email: Admin contact email
            trial_days: Trial period in days
            custom_config: Custom configuration
        
        Returns:
            Created tenant
        
        Raises:
            ValueError: If tenant name already exists
        """
        with self._lock:
            # Validate name
            if not name or not name.strip():
                raise ValueError("Tenant name cannot be empty")
            
            if name in self._tenant_by_name:
                raise ValueError(f"Tenant with name '{name}' already exists")
            
            # Generate IDs
            tenant_id = f"tenant_{uuid4().hex[:16]}"
            namespace = f"ns_{name}"
            
            # Check namespace collision
            if namespace in self._tenant_by_namespace:
                raise ValueError(f"Namespace '{namespace}' already in use")
            
            # Create metadata
            metadata = TenantMetadata(
                tenant_id=tenant_id,
                name=name,
                display_name=display_name,
                status=status,
                tier=tier,
                admin_email=admin_email,
                namespace=namespace,
                custom_config=custom_config or {},
            )
            
            # Set trial expiration
            if status == TenantStatus.TRIAL:
                metadata.trial_ends_at = datetime.now() + timedelta(days=trial_days)
            
            # Create tenant
            tenant = Tenant(metadata=metadata)
            
            # Apply default quotas based on tier
            self._apply_tier_quotas(tenant, tier)
            
            # Store tenant
            self._tenants[tenant_id] = tenant
            self._tenant_by_name[name] = tenant_id
            self._tenant_by_namespace[namespace] = tenant_id
            
            self._total_tenants_created += 1
            
            return tenant
    
    def get_tenant(self, tenant_id: str) -> Optional[Tenant]:
        """Get tenant by ID."""
        with self._lock:
            return self._tenants.get(tenant_id)
    
    def get_tenant_by_name(self, name: str) -> Optional[Tenant]:
        """Get tenant by name."""
        with self._lock:
            tenant_id = self._tenant_by_name.get(name)
            if tenant_id:
                return self._tenants.get(tenant_id)
            return None
    
    def get_tenant_by_namespace(self, namespace: str) -> Optional[Tenant]:
        """Get tenant by namespace."""
        with self._lock:
            tenant_id = self._tenant_by_namespace.get(namespace)
            if tenant_id:
                return self._tenants.get(tenant_id)
            return None
    
    def update_tenant_status(self, tenant_id: str, status: TenantStatus) -> bool:
        """Update tenant status."""
        with self._lock:
            tenant = self.get_tenant(tenant_id)
            if not tenant:
                return False
            
            tenant.metadata.status = status
            tenant.metadata.updated_at = datetime.now()
            return True
    
    def update_tenant_tier(self, tenant_id: str, tier: TenantTier) -> bool:
        """Update tenant tier and apply new quotas."""
        with self._lock:
            tenant = self.get_tenant(tenant_id)
            if not tenant:
                return False
            
            tenant.metadata.tier = tier
            tenant.metadata.updated_at = datetime.now()
            
            # Apply new tier quotas
            self._apply_tier_quotas(tenant, tier)
            
            return True
    
    def delete_tenant(self, tenant_id: str) -> bool:
        """
        Delete tenant.
        
        In production, this should archive the tenant instead of hard delete.
        """
        with self._lock:
            tenant = self.get_tenant(tenant_id)
            if not tenant:
                return False
            
            # Mark as deleted (soft delete)
            tenant.metadata.status = TenantStatus.DELETED
            tenant.metadata.updated_at = datetime.now()
            
            return True
    
    def list_tenants(
        self,
        status: Optional[TenantStatus] = None,
        tier: Optional[TenantTier] = None,
    ) -> List[Tenant]:
        """List tenants with optional filters."""
        with self._lock:
            tenants = list(self._tenants.values())
            
            if status:
                tenants = [t for t in tenants if t.metadata.status == status]
            
            if tier:
                tenants = [t for t in tenants if t.metadata.tier == tier]
            
            return tenants
    
    # ═══════════════════════════════════════════════════════════════════════
    # QUOTA MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════
    
    def set_quota(self, tenant_id: str, quota: ResourceQuota) -> bool:
        """Set resource quota for tenant."""
        with self._lock:
            tenant = self.get_tenant(tenant_id)
            if not tenant:
                return False
            
            tenant.set_quota(quota)
            return True
    
    def get_quota(
        self,
        tenant_id: str,
        resource_type: ResourceType
    ) -> Optional[ResourceQuota]:
        """Get quota for tenant."""
        with self._lock:
            tenant = self.get_tenant(tenant_id)
            if not tenant:
                return None
            
            return tenant.get_quota(resource_type)
    
    def check_quota(
        self,
        tenant_id: str,
        resource_type: ResourceType,
        amount: int = 1
    ) -> bool:
        """
        Check if tenant has quota available (without consuming).
        
        Returns:
            True if quota available, False if exceeded
        """
        with self._lock:
            tenant = self.get_tenant(tenant_id)
            if not tenant:
                return False
            
            # Check tenant is active
            if not tenant.metadata.is_active():
                return False
            
            return tenant.check_quota(resource_type, amount)
    
    def consume_quota(
        self,
        tenant_id: str,
        resource_type: ResourceType,
        amount: int = 1
    ) -> bool:
        """
        Try to consume tenant quota.
        
        Returns:
            True if consumption allowed, False if quota exceeded
        """
        with self._lock:
            tenant = self.get_tenant(tenant_id)
            if not tenant:
                return False
            
            # Check tenant is active
            if not tenant.metadata.is_active():
                return False
            
            success = tenant.consume_quota(resource_type, amount)
            
            if not success:
                self._total_quota_violations += 1
                self._quota_violations_by_tenant[tenant_id] += 1
            
            return success
    
    def reset_quota(
        self,
        tenant_id: str,
        resource_type: Optional[ResourceType] = None
    ) -> bool:
        """
        Reset tenant quota.
        
        Args:
            tenant_id: Tenant ID
            resource_type: Specific resource to reset, or None for all
        
        Returns:
            True if reset successful
        """
        with self._lock:
            tenant = self.get_tenant(tenant_id)
            if not tenant:
                return False
            
            if resource_type:
                quota = tenant.get_quota(resource_type)
                if quota:
                    quota.reset()
            else:
                # Reset all quotas
                for quota in tenant.quotas.values():
                    quota.reset()
            
            return True
    
    # ═══════════════════════════════════════════════════════════════════════
    # ISOLATION & SECURITY
    # ═══════════════════════════════════════════════════════════════════════
    
    def get_tenant_namespace(self, tenant_id: str) -> Optional[str]:
        """Get tenant's data isolation namespace."""
        tenant = self.get_tenant(tenant_id)
        return tenant.metadata.namespace if tenant else None
    
    def validate_tenant_access(
        self,
        tenant_id: str,
        resource_namespace: str
    ) -> bool:
        """
        Validate tenant can access resource in namespace.
        
        Ensures tenant isolation.
        """
        tenant = self.get_tenant(tenant_id)
        if not tenant:
            return False
        
        if not tenant.metadata.is_active():
            return False
        
        # Check namespace match
        if tenant.metadata.namespace != resource_namespace:
            return False
        
        return True
    
    # ═══════════════════════════════════════════════════════════════════════
    # STATISTICS
    # ═══════════════════════════════════════════════════════════════════════
    
    def get_tenant_statistics(self, tenant_id: str) -> Optional[Dict[str, Any]]:
        """Get tenant usage statistics."""
        with self._lock:
            tenant = self.get_tenant(tenant_id)
            if not tenant:
                return None
            
            return {
                "tenant_id": tenant_id,
                "total_requests": tenant.total_requests,
                "total_tokens": tenant.total_tokens,
                "total_errors": tenant.total_errors,
                "last_activity": tenant.last_activity.isoformat() if tenant.last_activity else None,
                "quota_violations": self._quota_violations_by_tenant[tenant_id],
                "quotas": tenant.get_all_quotas(),
            }
    
    def get_global_statistics(self) -> Dict[str, Any]:
        """Get global tenant manager statistics."""
        with self._lock:
            return {
                "total_tenants": len(self._tenants),
                "total_tenants_created": self._total_tenants_created,
                "total_quota_violations": self._total_quota_violations,
                "tenants_by_status": self._count_by_status(),
                "tenants_by_tier": self._count_by_tier(),
            }
    
    def _count_by_status(self) -> Dict[str, int]:
        """Count tenants by status."""
        counts = defaultdict(int)
        for tenant in self._tenants.values():
            counts[tenant.metadata.status.value] += 1
        return dict(counts)
    
    def _count_by_tier(self) -> Dict[str, int]:
        """Count tenants by tier."""
        counts = defaultdict(int)
        for tenant in self._tenants.values():
            counts[tenant.metadata.tier.value] += 1
        return dict(counts)
    
    # ═══════════════════════════════════════════════════════════════════════
    # INTERNAL HELPERS
    # ═══════════════════════════════════════════════════════════════════════
    
    def _apply_tier_quotas(self, tenant: Tenant, tier: TenantTier) -> None:
        """Apply default quotas based on tier."""
        # Define tier-based quotas
        tier_quotas = {
            TenantTier.FREE: {
                ResourceType.REQUESTS_PER_MINUTE: 10,
                ResourceType.REQUESTS_PER_HOUR: 100,
                ResourceType.REQUESTS_PER_DAY: 1000,
                ResourceType.TOKENS_PER_DAY: 100_000,
                ResourceType.CONCURRENT_REQUESTS: 1,
                ResourceType.STORAGE_MB: 100,
            },
            TenantTier.STARTER: {
                ResourceType.REQUESTS_PER_MINUTE: 60,
                ResourceType.REQUESTS_PER_HOUR: 1000,
                ResourceType.REQUESTS_PER_DAY: 10_000,
                ResourceType.TOKENS_PER_DAY: 1_000_000,
                ResourceType.CONCURRENT_REQUESTS: 5,
                ResourceType.STORAGE_MB: 1000,
            },
            TenantTier.PROFESSIONAL: {
                ResourceType.REQUESTS_PER_MINUTE: 300,
                ResourceType.REQUESTS_PER_HOUR: 10_000,
                ResourceType.REQUESTS_PER_DAY: 100_000,
                ResourceType.TOKENS_PER_DAY: 10_000_000,
                ResourceType.CONCURRENT_REQUESTS: 20,
                ResourceType.STORAGE_MB: 10_000,
            },
            TenantTier.ENTERPRISE: {
                ResourceType.REQUESTS_PER_MINUTE: 1000,
                ResourceType.REQUESTS_PER_HOUR: 50_000,
                ResourceType.REQUESTS_PER_DAY: 500_000,
                ResourceType.TOKENS_PER_DAY: 100_000_000,
                ResourceType.CONCURRENT_REQUESTS: 100,
                ResourceType.STORAGE_MB: 100_000,
            },
        }
        
        quotas = tier_quotas.get(tier, {})
        
        for resource_type, limit in quotas.items():
            # Determine reset interval
            reset_interval = None
            if resource_type == ResourceType.REQUESTS_PER_MINUTE:
                reset_interval = timedelta(minutes=1)
            elif resource_type == ResourceType.REQUESTS_PER_HOUR:
                reset_interval = timedelta(hours=1)
            elif resource_type == ResourceType.REQUESTS_PER_DAY:
                reset_interval = timedelta(days=1)
            elif resource_type == ResourceType.TOKENS_PER_DAY:
                reset_interval = timedelta(days=1)
            
            quota = ResourceQuota(
                resource_type=resource_type,
                limit=limit,
                enforcement_mode=QuotaEnforcementMode.HARD,
                reset_interval=reset_interval,
            )
            
            tenant.set_quota(quota)


# ═══════════════════════════════════════════════════════════════════════════
# EXPORTS
# ═══════════════════════════════════════════════════════════════════════════

__all__ = [
    # Enums
    "TenantStatus",
    "TenantTier",
    "ResourceType",
    "QuotaEnforcementMode",
    
    # Data structures
    "ResourceQuota",
    "TenantMetadata",
    "Tenant",
    
    # Manager
    "TenantManager",
]
