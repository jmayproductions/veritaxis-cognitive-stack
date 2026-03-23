"""
Enterprise Features Module
===========================

Enterprise-grade features for production deployments:
- Multi-tenancy with tenant isolation
- Resource quotas and enforcement
- Usage tracking and billing integration
- RBAC and access control
- SSO integration
- API key management
- SLA monitoring
- Disaster recovery
- Compliance and reporting
"""

from S_TIER_LLM_CORE.enterprise.tenant_manager import (
    # Enums
    TenantStatus,
    TenantTier,
    ResourceType as TenantResourceType,
    QuotaEnforcementMode,
    
    # Data structures
    ResourceQuota,
    TenantMetadata,
    Tenant,
    
    # Manager
    TenantManager,
)

from S_TIER_LLM_CORE.enterprise.rbac import (
    # Enums
    ResourceType as RBACResourceType,
    Action,
    Effect,
    StandardRole,
    
    # Core classes
    Permission,
    Policy,
    Role,
    RoleAssignment,
    
    # Manager
    RBACManager,
)

from S_TIER_LLM_CORE.enterprise.sso import (
    # Enums
    ProviderType,
    TokenType,
    SessionStatus,
    
    # Configuration
    SAMLConfig,
    OAuth2Config,
    SSOProvider,
    
    # Data structures
    SSOToken,
    SSOSession,
    UserProfile,
    
    # Manager
    SSOManager,
)

from S_TIER_LLM_CORE.enterprise.api_keys import (
    # Enums
    APIKeyStatus,
    APIKeyScope,
    RotationPolicy,
    
    # Data structures
    RateLimitConfig,
    APIKeyMetadata,
    APIKey,
    UsageRecord,
    
    # Manager
    APIKeyManager,
)

from S_TIER_LLM_CORE.enterprise.billing import (
    # Enums
    BillingCycle,
    InvoiceStatus,
    PaymentStatus,
    UsageMetricType,
    
    # Pricing
    PricingTier,
    PricingPlan,
    
    # Usage tracking
    UsageRecord as BillingUsageRecord,
    UsageAggregate,
    
    # Invoicing
    InvoiceLineItem,
    Invoice,
    
    # Payments
    Payment,
    
    # Manager
    BillingManager,
)

from S_TIER_LLM_CORE.enterprise.sla_monitor import (
    # Enums
    SLAMetricType,
    SLAStatus,
    ViolationSeverity,
    ComplianceStatus,
    AlertChannel,
    
    # SLA definitions
    SLATarget,
    SLA,
    
    # Measurements and violations
    MetricMeasurement,
    SLAViolation,
    
    # Alerts and reporting
    AlertConfig,
    ComplianceReport,
    
    # Manager
    SLAMonitor,
)

from S_TIER_LLM_CORE.enterprise.disaster_recovery import (
    # Enums
    BackupType,
    BackupStatus,
    RecoveryStatus,
    FailoverStatus,
    RecoveryPriority,
    TestType,
    
    # Backup
    BackupConfig,
    BackupRecord,
    
    # Recovery
    RecoveryPlan,
    RecoveryOperation,
    
    # Failover
    FailoverConfig,
    FailoverEvent,
    
    # Testing
    DRTest,
    
    # Manager
    DisasterRecoveryManager,
)

from S_TIER_LLM_CORE.enterprise.performance import (
    # Enums
    CacheStrategy,
    CacheLevel,
    PoolStatus,
    QueryOptimizationLevel,
    
    # Caching
    Cache,
    CacheEntry,
    CacheStats,
    
    # Query optimization
    QueryOptimizer,
    QueryCacheKey,
    QueryStats,
    
    # Connection pooling
    ConnectionPool,
    PoolConfig,
    Connection,
    
    # Manager
    PerformanceManager,
)

from S_TIER_LLM_CORE.enterprise.compliance import (
    # Enums
    AuditEventType,
    AuditSeverity,
    ComplianceFramework,
    ComplianceStatus as ComplianceComplianceStatus,
    DataClassification,
    RetentionStatus,
    
    # Audit trail
    AuditEvent,
    
    # Compliance requirements
    ComplianceRequirement,
    ComplianceCheck,
    
    # Data retention
    DataRetentionPolicy,
    DataRecord,
    
    # Reporting
    ComplianceReport as ComplianceComplianceReport,
    
    # Manager
    ComplianceManager,
)


__all__ = [
    # Tenant Management
    "TenantStatus",
    "TenantTier",
    "TenantResourceType",
    "QuotaEnforcementMode",
    "ResourceQuota",
    "TenantMetadata",
    "Tenant",
    "TenantManager",
    
    # RBAC
    "RBACResourceType",
    "Action",
    "Effect",
    "StandardRole",
    "Permission",
    "Policy",
    "Role",
    "RoleAssignment",
    "RBACManager",
    
    # SSO
    "ProviderType",
    "TokenType",
    "SessionStatus",
    "SAMLConfig",
    "OAuth2Config",
    "SSOProvider",
    "SSOToken",
    "SSOSession",
    "UserProfile",
    "SSOManager",
    
    # API Keys
    "APIKeyStatus",
    "APIKeyScope",
    "RotationPolicy",
    "RateLimitConfig",
    "APIKeyMetadata",
    "APIKey",
    "UsageRecord",
    "APIKeyManager",
    
    # Billing
    "BillingCycle",
    "InvoiceStatus",
    "PaymentStatus",
    "UsageMetricType",
    "PricingTier",
    "PricingPlan",
    "BillingUsageRecord",
    "UsageAggregate",
    "InvoiceLineItem",
    "Invoice",
    "Payment",
    "BillingManager",
    
    # SLA Monitoring
    "SLAMetricType",
    "SLAStatus",
    "ViolationSeverity",
    "ComplianceStatus",
    "AlertChannel",
    "SLATarget",
    "SLA",
    "MetricMeasurement",
    "SLAViolation",
    "AlertConfig",
    "ComplianceReport",
    "SLAMonitor",
    
    # Disaster Recovery
    "BackupType",
    "BackupStatus",
    "RecoveryStatus",
    "FailoverStatus",
    "RecoveryPriority",
    "TestType",
    "BackupConfig",
    "BackupRecord",
    "RecoveryPlan",
    "RecoveryOperation",
    "FailoverConfig",
    "FailoverEvent",
    "DRTest",
    "DisasterRecoveryManager",
    
    # Performance Optimization
    "CacheStrategy",
    "CacheLevel",
    "PoolStatus",
    "QueryOptimizationLevel",
    "Cache",
    "CacheEntry",
    "CacheStats",
    "QueryOptimizer",
    "QueryCacheKey",
    "QueryStats",
    "ConnectionPool",
    "PoolConfig",
    "Connection",
    "PerformanceManager",
    
    # Compliance and Reporting
    "AuditEventType",
    "AuditSeverity",
    "ComplianceFramework",
    "ComplianceComplianceStatus",
    "DataClassification",
    "RetentionStatus",
    "AuditEvent",
    "ComplianceRequirement",
    "ComplianceCheck",
    "DataRetentionPolicy",
    "DataRecord",
    "ComplianceComplianceReport",
    "ComplianceManager",
]
