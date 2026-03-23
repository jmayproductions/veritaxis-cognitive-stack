"""
Policy Registry - Programmatic policy and governance management.

Manages policies for:
- Access control (RBAC, ABAC)
- Rate limiting
- Content safety and moderation
- Data privacy and PII protection
- Compliance (GDPR, HIPAA, SOC2)
- Audit and logging
- Cost budgets
- Resource quotas
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Set
import yaml

from .base import Registry


class PolicyType(Enum):
    """Types of policies."""
    ACCESS_CONTROL = "access_control"
    RATE_LIMIT = "rate_limit"
    CONTENT_SAFETY = "content_safety"
    DATA_PRIVACY = "data_privacy"
    COMPLIANCE = "compliance"
    AUDIT = "audit"
    COST_BUDGET = "cost_budget"
    RESOURCE_QUOTA = "resource_quota"


class EnforcementLevel(Enum):
    """Policy enforcement levels."""
    ADVISORY = "advisory"         # Log warning only
    SOFT = "soft"                 # Log and allow with degradation
    HARD = "hard"                 # Block and raise exception
    STRICT = "strict"             # Block, raise, and trigger alert


class ActionType(Enum):
    """Actions that can be controlled by policies."""
    READ = "read"
    WRITE = "write"
    EXECUTE = "execute"
    DELETE = "delete"
    ADMIN = "admin"
    CREATE = "create"
    UPDATE = "update"
    INVOKE = "invoke"


class ComplianceFramework(Enum):
    """Compliance frameworks."""
    GDPR = "gdpr"
    HIPAA = "hipaa"
    SOC2 = "soc2"
    ISO27001 = "iso27001"
    PCI_DSS = "pci_dss"
    CCPA = "ccpa"
    FERPA = "ferpa"


@dataclass
class RateLimitSpec:
    """Rate limit specification."""
    max_requests: int
    time_window_seconds: int
    burst_size: Optional[int] = None
    per_user: bool = True
    per_ip: bool = False
    
    
@dataclass
class AccessRule:
    """Access control rule."""
    principal: str                    # User, role, or group
    resource: str                     # Resource pattern (glob)
    actions: List[ActionType]         # Allowed actions
    conditions: Optional[Dict[str, Any]] = None  # Additional conditions
    deny: bool = False               # Deny instead of allow


@dataclass
class ContentFilter:
    """Content filtering specification."""
    filter_id: str
    description: str
    categories: List[str]            # e.g., ["hate", "violence", "sexual"]
    threshold: float                 # Confidence threshold (0-1)
    action: str                      # "block", "flag", "redact"
    

@dataclass
class PrivacyRule:
    """Data privacy rule."""
    data_type: str                   # e.g., "pii", "phi", "financial"
    detection_method: str            # e.g., "regex", "ml", "lookup"
    action: str                      # "redact", "encrypt", "block"
    retention_days: Optional[int] = None


@dataclass
class ComplianceRequirement:
    """Compliance requirement."""
    framework: ComplianceFramework
    requirement_id: str
    description: str
    controls: List[str]              # Control IDs
    validation_method: str           # How to validate compliance
    

@dataclass
class AuditSpec:
    """Audit specification."""
    log_level: str                   # "minimal", "standard", "detailed"
    include_inputs: bool
    include_outputs: bool
    include_metadata: bool
    retention_days: int
    pii_redaction: bool
    

@dataclass
class CostBudget:
    """Cost budget specification."""
    max_daily_cost: float
    max_monthly_cost: float
    currency: str = "USD"
    alert_threshold: float = 0.8    # Alert at 80% of budget
    enforcement: EnforcementLevel = EnforcementLevel.SOFT
    

@dataclass
class ResourceQuota:
    """Resource quota specification."""
    resource_type: str              # "compute", "storage", "bandwidth"
    max_amount: float
    unit: str                       # "requests", "tokens", "GB", "minutes"
    time_window: str                # "daily", "monthly", "total"
    

@dataclass
class PolicyInfo:
    """Policy information."""
    policy_id: str
    type: PolicyType
    name: str
    description: str
    version: str
    enforcement: EnforcementLevel
    enabled: bool
    
    # Type-specific configurations
    rate_limit: Optional[RateLimitSpec] = None
    access_rules: Optional[List[AccessRule]] = None
    content_filters: Optional[List[ContentFilter]] = None
    privacy_rules: Optional[List[PrivacyRule]] = None
    compliance: Optional[List[ComplianceRequirement]] = None
    audit: Optional[AuditSpec] = None
    cost_budget: Optional[CostBudget] = None
    resource_quota: Optional[ResourceQuota] = None
    
    # Metadata
    owner: Optional[str] = None
    applies_to: List[str] = field(default_factory=list)  # Resources this policy applies to
    exceptions: List[str] = field(default_factory=list)  # Exceptions to this policy
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    

class PolicyRegistry(Registry[PolicyInfo]):
    """Registry for policies and governance rules."""
    
    def __init__(self):
        super().__init__(name="PolicyRegistry")
        self._enabled_policies: Set[str] = set()
        
    def register_policy(
        self,
        policy_id: str,
        type: PolicyType,
        name: str,
        description: str,
        version: str,
        enforcement: EnforcementLevel,
        enabled: bool = True,
        rate_limit: Optional[RateLimitSpec] = None,
        access_rules: Optional[List[AccessRule]] = None,
        content_filters: Optional[List[ContentFilter]] = None,
        privacy_rules: Optional[List[PrivacyRule]] = None,
        compliance: Optional[List[ComplianceRequirement]] = None,
        audit: Optional[AuditSpec] = None,
        cost_budget: Optional[CostBudget] = None,
        resource_quota: Optional[ResourceQuota] = None,
        owner: Optional[str] = None,
        applies_to: Optional[List[str]] = None,
        exceptions: Optional[List[str]] = None,
        tags: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Register a new policy."""
        policy = PolicyInfo(
            policy_id=policy_id,
            type=type,
            name=name,
            description=description,
            version=version,
            enforcement=enforcement,
            enabled=enabled,
            rate_limit=rate_limit,
            access_rules=access_rules,
            content_filters=content_filters,
            privacy_rules=privacy_rules,
            compliance=compliance,
            audit=audit,
            cost_budget=cost_budget,
            resource_quota=resource_quota,
            owner=owner,
            applies_to=applies_to or [],
            exceptions=exceptions or [],
            tags=tags or [],
            metadata=metadata or {},
            created_at=datetime.now(),
        )
        
        self.register(
            key=policy_id,
            value=policy,
            tags=tags or [],
            metadata=metadata or {},
        )
        
        if enabled:
            self._enabled_policies.add(policy_id)
            
    def get_policy(self, policy_id: str) -> Optional[PolicyInfo]:
        """Get a policy by ID."""
        return self.get(policy_id)
        
    def list_policies(
        self,
        type: Optional[PolicyType] = None,
        enforcement: Optional[EnforcementLevel] = None,
        enabled_only: bool = False,
        tags: Optional[List[str]] = None,
    ) -> List[PolicyInfo]:
        """List policies with optional filtering."""
        # Get all policy objects (values, not keys)
        policies = [entry.value for entry in self.entries()]
        
        if type:
            policies = [p for p in policies if p.type == type]
            
        if enforcement:
            policies = [p for p in policies if p.enforcement == enforcement]
            
        if enabled_only:
            policies = [p for p in policies if p.enabled]
            
        if tags:
            policies = [
                p for p in policies
                if any(tag in p.tags for tag in tags)
            ]
            
        return policies
        
    def find_by_type(self, type: PolicyType) -> List[PolicyInfo]:
        """Find policies by type."""
        return [entry.value for entry in self.entries() if entry.value.type == type]
        
    def find_by_enforcement(self, enforcement: EnforcementLevel) -> List[PolicyInfo]:
        """Find policies by enforcement level."""
        return [entry.value for entry in self.entries() if entry.value.enforcement == enforcement]
        
    def find_by_tag(self, tag: str) -> List[PolicyInfo]:
        """Find policies by tag."""
        return [entry.value for entry in self.entries() if tag in entry.value.tags]
        
    def find_applicable_policies(
        self,
        resource: str,
        enabled_only: bool = True,
    ) -> List[PolicyInfo]:
        """Find policies that apply to a given resource."""
        import fnmatch
        
        policies = [entry.value for entry in self.entries()]
        if enabled_only:
            policies = [p for p in policies if p.enabled]
            
        applicable = []
        for policy in policies:
            # Check if resource matches any applies_to pattern
            if any(fnmatch.fnmatch(resource, pattern) for pattern in policy.applies_to):
                # Check if resource is not in exceptions
                if not any(fnmatch.fnmatch(resource, exc) for exc in policy.exceptions):
                    applicable.append(policy)
                    
        return applicable
        
    def enable_policy(self, policy_id: str) -> None:
        """Enable a policy."""
        policy = self.get(policy_id)
        if policy:
            policy.enabled = True
            policy.updated_at = datetime.now()
            self._enabled_policies.add(policy_id)
            
    def disable_policy(self, policy_id: str) -> None:
        """Disable a policy."""
        policy = self.get(policy_id)
        if policy:
            policy.enabled = False
            policy.updated_at = datetime.now()
            self._enabled_policies.discard(policy_id)
            
    def is_policy_enabled(self, policy_id: str) -> bool:
        """Check if a policy is enabled."""
        return policy_id in self._enabled_policies
        
    def get_compliance_policies(
        self,
        framework: Optional[ComplianceFramework] = None,
    ) -> List[PolicyInfo]:
        """Get compliance policies, optionally filtered by framework."""
        policies = self.find_by_type(PolicyType.COMPLIANCE)
        
        if framework:
            policies = [
                p for p in policies
                if p.compliance and any(req.framework == framework for req in p.compliance)
            ]
            
        return policies
        
    def validate_compliance(self, framework: ComplianceFramework) -> Dict[str, Any]:
        """Validate compliance with a framework."""
        policies = self.get_compliance_policies(framework)
        
        total_requirements = sum(
            len(p.compliance) for p in policies if p.compliance
        )
        enabled_requirements = sum(
            len(p.compliance) for p in policies if p.compliance and p.enabled
        )
        
        return {
            "framework": framework.value,
            "total_policies": len(policies),
            "enabled_policies": len([p for p in policies if p.enabled]),
            "total_requirements": total_requirements,
            "enabled_requirements": enabled_requirements,
            "compliance_rate": enabled_requirements / total_requirements if total_requirements > 0 else 0,
            "policies": [
                {
                    "policy_id": p.policy_id,
                    "name": p.name,
                    "enabled": p.enabled,
                    "requirements": len(p.compliance) if p.compliance else 0,
                }
                for p in policies
            ],
        }
        
    def load_from_yaml(self, yaml_path: Path) -> None:
        """Load policies from YAML file."""
        with open(yaml_path, 'r') as f:
            data = yaml.safe_load(f)
            
        # Load policies
        for policy_dict in data.get('policies', []):
            policy_id = policy_dict['policy_id']
            type = PolicyType(policy_dict['type'])
            enforcement = EnforcementLevel(policy_dict['enforcement'])
            
            # Parse type-specific configurations
            rate_limit = None
            if 'rate_limit' in policy_dict:
                rl = policy_dict['rate_limit']
                rate_limit = RateLimitSpec(**rl)
                
            access_rules = None
            if 'access_rules' in policy_dict:
                access_rules = [
                    AccessRule(
                        principal=r['principal'],
                        resource=r['resource'],
                        actions=[ActionType(a) for a in r['actions']],
                        conditions=r.get('conditions'),
                        deny=r.get('deny', False),
                    )
                    for r in policy_dict['access_rules']
                ]
                
            content_filters = None
            if 'content_filters' in policy_dict:
                content_filters = [
                    ContentFilter(**f)
                    for f in policy_dict['content_filters']
                ]
                
            privacy_rules = None
            if 'privacy_rules' in policy_dict:
                privacy_rules = [
                    PrivacyRule(**r)
                    for r in policy_dict['privacy_rules']
                ]
                
            compliance = None
            if 'compliance' in policy_dict:
                compliance = [
                    ComplianceRequirement(
                        framework=ComplianceFramework(req['framework']),
                        requirement_id=req['requirement_id'],
                        description=req['description'],
                        controls=req['controls'],
                        validation_method=req['validation_method'],
                    )
                    for req in policy_dict['compliance']
                ]
                
            audit = None
            if 'audit' in policy_dict:
                audit = AuditSpec(**policy_dict['audit'])
                
            cost_budget = None
            if 'cost_budget' in policy_dict:
                cb = policy_dict['cost_budget']
                cost_budget = CostBudget(
                    max_daily_cost=cb['max_daily_cost'],
                    max_monthly_cost=cb['max_monthly_cost'],
                    currency=cb.get('currency', 'USD'),
                    alert_threshold=cb.get('alert_threshold', 0.8),
                    enforcement=EnforcementLevel(cb.get('enforcement', 'soft')),
                )
                
            resource_quota = None
            if 'resource_quota' in policy_dict:
                resource_quota = ResourceQuota(**policy_dict['resource_quota'])
                
            self.register_policy(
                policy_id=policy_id,
                type=type,
                name=policy_dict['name'],
                description=policy_dict['description'],
                version=policy_dict['version'],
                enforcement=enforcement,
                enabled=policy_dict.get('enabled', True),
                rate_limit=rate_limit,
                access_rules=access_rules,
                content_filters=content_filters,
                privacy_rules=privacy_rules,
                compliance=compliance,
                audit=audit,
                cost_budget=cost_budget,
                resource_quota=resource_quota,
                owner=policy_dict.get('owner'),
                applies_to=policy_dict.get('applies_to', []),
                exceptions=policy_dict.get('exceptions', []),
                tags=policy_dict.get('tags', []),
                metadata=policy_dict.get('metadata', {}),
            )
            
    def export_to_dict(self) -> Dict[str, Any]:
        """Export all policies to a dictionary."""
        return {
            "policies": [
                {
                    "policy_id": policy.policy_id,
                    "type": policy.type.value,
                    "name": policy.name,
                    "description": policy.description,
                    "version": policy.version,
                    "enforcement": policy.enforcement.value,
                    "enabled": policy.enabled,
                    "owner": policy.owner,
                    "applies_to": policy.applies_to,
                    "exceptions": policy.exceptions,
                    "tags": policy.tags,
                    "metadata": policy.metadata,
                }
                for policy in [entry.value for entry in self.entries()]
            ]
        }


# Singleton accessor
_policy_registry: Optional[PolicyRegistry] = None


def get_policy_registry() -> PolicyRegistry:
    """Get the global policy registry instance."""
    global _policy_registry
    if _policy_registry is None:
        _policy_registry = PolicyRegistry()
        
        # Try to load from default YAML
        yaml_path = Path(__file__).parent / "policy_registry.yaml"
        if yaml_path.exists():
            _policy_registry.load_from_yaml(yaml_path)
            
    return _policy_registry


def reset_policy_registry() -> None:
    """Reset the global policy registry (for testing)."""
    global _policy_registry
    _policy_registry = None
