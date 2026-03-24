# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Policy Registry
# ═══════════════════════════════════════════════════════════════════════════════

"""
Policy registry.

Central registry for policy versions and management.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class PolicyStatus(Enum):
    """Policy status."""
    DRAFT = "draft"
    REVIEW = "review"
    APPROVED = "approved"
    ACTIVE = "active"
    DEPRECATED = "deprecated"
    ARCHIVED = "archived"


@dataclass
class PolicyVersion:
    """Policy version record."""
    version: str
    created: datetime
    created_by: str
    changes: str
    status: PolicyStatus = PolicyStatus.DRAFT


@dataclass
class RegisteredPolicy:
    """Registered policy."""
    id: str
    name: str
    description: str
    category: str
    content: Dict[str, Any]
    current_version: str
    versions: List[PolicyVersion] = field(default_factory=list)
    status: PolicyStatus = PolicyStatus.DRAFT
    owner: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    created: datetime = field(default_factory=datetime.now)


class PolicyRegistry:
    """
    Central policy registry.
    
    Manages policy lifecycle and versioning.
    """
    
    def __init__(self):
        self._policies: Dict[str, RegisteredPolicy] = {}
        self._version_history: Dict[str, List[Dict[str, Any]]] = {}
        
        # Statistics
        self._stats = {
            "total_policies": 0,
            "active_policies": 0,
            "version_updates": 0,
        }
    
    def register(
        self,
        policy_id: str,
        name: str,
        content: Dict[str, Any],
        category: str = "general",
        description: str = "",
        owner: Optional[str] = None,
    ) -> RegisteredPolicy:
        """Register a new policy."""
        version = PolicyVersion(
            version="1.0.0",
            created=datetime.now(),
            created_by=owner or "system",
            changes="Initial version",
        )
        
        policy = RegisteredPolicy(
            id=policy_id,
            name=name,
            description=description,
            category=category,
            content=content,
            current_version="1.0.0",
            versions=[version],
            owner=owner,
        )
        
        self._policies[policy_id] = policy
        self._version_history[policy_id] = [content.copy()]
        self._stats["total_policies"] += 1
        
        return policy
    
    def update(
        self,
        policy_id: str,
        content: Dict[str, Any],
        changes: str,
        updated_by: str,
        bump: str = "patch",  # major, minor, patch
    ) -> Optional[PolicyVersion]:
        """Update a policy with a new version."""
        if policy_id not in self._policies:
            return None
        
        policy = self._policies[policy_id]
        current = policy.current_version.split(".")
        
        # Bump version
        if bump == "major":
            new_version = f"{int(current[0]) + 1}.0.0"
        elif bump == "minor":
            new_version = f"{current[0]}.{int(current[1]) + 1}.0"
        else:
            new_version = f"{current[0]}.{current[1]}.{int(current[2]) + 1}"
        
        version = PolicyVersion(
            version=new_version,
            created=datetime.now(),
            created_by=updated_by,
            changes=changes,
            status=PolicyStatus.DRAFT,
        )
        
        policy.versions.append(version)
        policy.content = content
        policy.current_version = new_version
        self._version_history[policy_id].append(content.copy())
        self._stats["version_updates"] += 1
        
        return version
    
    def activate(self, policy_id: str) -> bool:
        """Activate a policy."""
        if policy_id not in self._policies:
            return False
        
        policy = self._policies[policy_id]
        
        if policy.status == PolicyStatus.APPROVED:
            policy.status = PolicyStatus.ACTIVE
            self._stats["active_policies"] += 1
            return True
        
        return False
    
    def approve(self, policy_id: str, approved_by: str) -> bool:
        """Approve a policy for activation."""
        if policy_id not in self._policies:
            return False
        
        policy = self._policies[policy_id]
        
        if policy.status in (PolicyStatus.DRAFT, PolicyStatus.REVIEW):
            policy.status = PolicyStatus.APPROVED
            return True
        
        return False
    
    def deprecate(self, policy_id: str, reason: str) -> bool:
        """Deprecate a policy."""
        if policy_id not in self._policies:
            return False
        
        policy = self._policies[policy_id]
        policy.status = PolicyStatus.DEPRECATED
        
        if policy.status == PolicyStatus.ACTIVE:
            self._stats["active_policies"] -= 1
        
        return True
    
    def get(self, policy_id: str) -> Optional[RegisteredPolicy]:
        """Get a policy by ID."""
        return self._policies.get(policy_id)
    
    def get_version(
        self,
        policy_id: str,
        version: str,
    ) -> Optional[Dict[str, Any]]:
        """Get a specific version of a policy."""
        if policy_id not in self._version_history:
            return None
        
        policy = self._policies.get(policy_id)
        if not policy:
            return None
        
        for i, v in enumerate(policy.versions):
            if v.version == version:
                return self._version_history[policy_id][i]
        
        return None
    
    def search(
        self,
        category: Optional[str] = None,
        status: Optional[PolicyStatus] = None,
        tags: Optional[List[str]] = None,
    ) -> List[RegisteredPolicy]:
        """Search policies."""
        results = list(self._policies.values())
        
        if category:
            results = [p for p in results if p.category == category]
        
        if status:
            results = [p for p in results if p.status == status]
        
        if tags:
            results = [p for p in results if any(t in p.tags for t in tags)]
        
        return results
    
    def list_active(self) -> List[RegisteredPolicy]:
        """List all active policies."""
        return [p for p in self._policies.values() if p.status == PolicyStatus.ACTIVE]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get registry statistics."""
        return {
            **self._stats,
            "by_status": {
                s.value: len([p for p in self._policies.values() if p.status == s])
                for s in PolicyStatus
            },
            "categories": list(set(p.category for p in self._policies.values())),
        }
