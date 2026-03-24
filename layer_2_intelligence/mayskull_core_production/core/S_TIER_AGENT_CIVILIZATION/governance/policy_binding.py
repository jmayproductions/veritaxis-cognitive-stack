# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Policy Binding
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class BindingType(str, Enum):
    """Types of policy bindings."""
    MANDATORY = "mandatory"
    OPTIONAL = "optional"
    CONDITIONAL = "conditional"
    INHERITED = "inherited"
    OVERRIDDEN = "overridden"


class BindingStatus(str, Enum):
    """Status of a policy binding."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"
    EXPIRED = "expired"
    REVOKED = "revoked"


@dataclass
class PolicyContext:
    """Context for policy evaluation."""
    agent_id: str
    role_id: str
    action: str
    resource: Optional[str] = None
    domain: Optional[str] = None
    attributes: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class PolicyBinding:
    """Binding between a policy and a target."""
    binding_id: str
    policy_id: str
    target_type: str  # agent, role, domain
    target_id: str
    binding_type: BindingType
    status: BindingStatus = BindingStatus.ACTIVE
    priority: int = 50
    conditions: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class PolicyBindingEngine:
    """
    Engine for managing policy bindings.
    
    Provides:
    - Binding creation
    - Binding resolution
    - Inheritance management
    """
    
    def __init__(self):
        self._bindings: Dict[str, PolicyBinding] = {}
        self._by_policy: Dict[str, List[str]] = {}
        self._by_target: Dict[str, List[str]] = {}
        self._inheritance: Dict[str, List[str]] = {}  # target -> parents
    
    def create_binding(
        self,
        policy_id: str,
        target_type: str,
        target_id: str,
        binding_type: BindingType = BindingType.MANDATORY,
        priority: int = 50,
        conditions: Optional[Dict[str, Any]] = None,
    ) -> PolicyBinding:
        """Create a new policy binding."""
        binding = PolicyBinding(
            binding_id=str(uuid.uuid4()),
            policy_id=policy_id,
            target_type=target_type,
            target_id=target_id,
            binding_type=binding_type,
            priority=priority,
            conditions=conditions or {},
        )
        
        self._bindings[binding.binding_id] = binding
        
        if policy_id not in self._by_policy:
            self._by_policy[policy_id] = []
        self._by_policy[policy_id].append(binding.binding_id)
        
        target_key = f"{target_type}:{target_id}"
        if target_key not in self._by_target:
            self._by_target[target_key] = []
        self._by_target[target_key].append(binding.binding_id)
        
        return binding
    
    def get_binding(self, binding_id: str) -> Optional[PolicyBinding]:
        """Get a binding by ID."""
        return self._bindings.get(binding_id)
    
    def get_bindings_for_policy(self, policy_id: str) -> List[PolicyBinding]:
        """Get all bindings for a policy."""
        binding_ids = self._by_policy.get(policy_id, [])
        return [
            self._bindings[bid] for bid in binding_ids 
            if bid in self._bindings
        ]
    
    def get_bindings_for_target(
        self,
        target_type: str,
        target_id: str,
        include_inherited: bool = True,
    ) -> List[PolicyBinding]:
        """Get all bindings for a target."""
        target_key = f"{target_type}:{target_id}"
        binding_ids = self._by_target.get(target_key, [])
        
        bindings = [
            self._bindings[bid] for bid in binding_ids 
            if bid in self._bindings
        ]
        
        # Include inherited bindings
        if include_inherited and target_key in self._inheritance:
            for parent_key in self._inheritance[target_key]:
                parent_bindings = self._by_target.get(parent_key, [])
                for bid in parent_bindings:
                    if bid in self._bindings:
                        binding = self._bindings[bid]
                        # Create inherited copy
                        inherited = PolicyBinding(
                            binding_id=f"{bid}:inherited",
                            policy_id=binding.policy_id,
                            target_type=target_type,
                            target_id=target_id,
                            binding_type=BindingType.INHERITED,
                            priority=binding.priority - 10,
                            conditions=binding.conditions,
                        )
                        bindings.append(inherited)
        
        # Sort by priority
        bindings.sort(key=lambda b: b.priority, reverse=True)
        
        return bindings
    
    def set_inheritance(self, child_key: str, parent_keys: List[str]) -> None:
        """Set inheritance relationships."""
        self._inheritance[child_key] = parent_keys
    
    def revoke_binding(self, binding_id: str) -> bool:
        """Revoke a policy binding."""
        if binding_id not in self._bindings:
            return False
        
        self._bindings[binding_id].status = BindingStatus.REVOKED
        return True
    
    def activate_binding(self, binding_id: str) -> bool:
        """Activate a policy binding."""
        if binding_id not in self._bindings:
            return False
        
        self._bindings[binding_id].status = BindingStatus.ACTIVE
        return True
    
    def resolve_policies(
        self,
        context: PolicyContext,
    ) -> List[str]:
        """Resolve all applicable policy IDs for a context."""
        policy_ids = set()
        
        # Get bindings for agent
        agent_bindings = self.get_bindings_for_target("agent", context.agent_id)
        for b in agent_bindings:
            if self._check_binding_applies(b, context):
                policy_ids.add(b.policy_id)
        
        # Get bindings for role
        role_bindings = self.get_bindings_for_target("role", context.role_id)
        for b in role_bindings:
            if self._check_binding_applies(b, context):
                policy_ids.add(b.policy_id)
        
        # Get bindings for domain if specified
        if context.domain:
            domain_bindings = self.get_bindings_for_target("domain", context.domain)
            for b in domain_bindings:
                if self._check_binding_applies(b, context):
                    policy_ids.add(b.policy_id)
        
        return list(policy_ids)
    
    def _check_binding_applies(
        self,
        binding: PolicyBinding,
        context: PolicyContext,
    ) -> bool:
        """Check if a binding applies to a context."""
        if binding.status != BindingStatus.ACTIVE:
            return False
        
        if binding.expires_at and datetime.now() > binding.expires_at:
            return False
        
        # Check conditions
        for key, value in binding.conditions.items():
            if context.attributes.get(key) != value:
                return False
        
        return True
    
    def get_stats(self) -> Dict[str, Any]:
        """Get binding engine statistics."""
        active = sum(
            1 for b in self._bindings.values() 
            if b.status == BindingStatus.ACTIVE
        )
        
        return {
            "total_bindings": len(self._bindings),
            "active_bindings": active,
            "by_type": {
                bt.value: sum(
                    1 for b in self._bindings.values() 
                    if b.binding_type == bt
                )
                for bt in BindingType
            },
            "inheritance_relationships": len(self._inheritance),
        }
