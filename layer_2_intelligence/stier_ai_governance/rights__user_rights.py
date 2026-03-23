# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - User Rights
# ═══════════════════════════════════════════════════════════════════════════════

"""
User rights management.

Manages user rights and entitlements in AI systems.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class RightScope(Enum):
    """Scope of user rights."""
    GLOBAL = "global"
    SYSTEM = "system"
    SERVICE = "service"
    FEATURE = "feature"
    DATA = "data"


class RightStatus(Enum):
    """Status of a user right."""
    ACTIVE = "active"
    SUSPENDED = "suspended"
    REVOKED = "revoked"
    PENDING = "pending"


@dataclass
class UserRight:
    """User right definition."""
    id: str
    name: str
    description: str
    scope: RightScope
    permissions: List[str]
    conditions: List[str] = field(default_factory=list)
    default_enabled: bool = True


@dataclass
class UserRightGrant:
    """Grant of a right to a user."""
    user_id: str
    right_id: str
    status: RightStatus
    granted: datetime
    expires: Optional[datetime] = None
    granted_by: Optional[str] = None
    conditions_met: Dict[str, bool] = field(default_factory=dict)


class UserRights:
    """
    User rights management.
    
    Manages rights and entitlements for users.
    """
    
    def __init__(self):
        self._rights: Dict[str, UserRight] = {}
        self._grants: Dict[str, List[UserRightGrant]] = {}  # user_id -> grants
        
        # Initialize default rights
        self._init_default_rights()
        
        # Statistics
        self._stats = {
            "total_rights": 0,
            "total_grants": 0,
            "active_grants": 0,
            "checks": 0,
        }
    
    def _init_default_rights(self) -> None:
        """Initialize default user rights."""
        defaults = [
            UserRight(
                id="basic_access",
                name="Basic System Access",
                description="Right to access basic system features",
                scope=RightScope.SYSTEM,
                permissions=["read", "execute"],
                default_enabled=True,
            ),
            UserRight(
                id="explanation",
                name="Right to Explanation",
                description="Right to receive explanation for AI decisions",
                scope=RightScope.FEATURE,
                permissions=["request_explanation", "view_reasoning"],
                default_enabled=True,
            ),
            UserRight(
                id="human_review",
                name="Right to Human Review",
                description="Right to request human review of AI decisions",
                scope=RightScope.FEATURE,
                permissions=["request_review", "escalate"],
                default_enabled=True,
            ),
            UserRight(
                id="opt_out",
                name="Right to Opt Out",
                description="Right to opt out of AI processing",
                scope=RightScope.SERVICE,
                permissions=["opt_out", "preference_setting"],
                default_enabled=True,
            ),
            UserRight(
                id="data_control",
                name="Data Control Rights",
                description="Right to control personal data",
                scope=RightScope.DATA,
                permissions=["access", "rectify", "delete", "export"],
                default_enabled=True,
            ),
            UserRight(
                id="algorithmic_fairness",
                name="Right to Algorithmic Fairness",
                description="Right to fair treatment by AI systems",
                scope=RightScope.GLOBAL,
                permissions=["challenge_decision", "request_audit"],
                default_enabled=True,
            ),
        ]
        
        for right in defaults:
            self._rights[right.id] = right
            self._stats["total_rights"] += 1
    
    def grant_right(
        self,
        user_id: str,
        right_id: str,
        granted_by: Optional[str] = None,
        expires: Optional[datetime] = None,
    ) -> Optional[UserRightGrant]:
        """Grant a right to a user."""
        if right_id not in self._rights:
            return None
        
        grant = UserRightGrant(
            user_id=user_id,
            right_id=right_id,
            status=RightStatus.ACTIVE,
            granted=datetime.now(),
            expires=expires,
            granted_by=granted_by,
        )
        
        if user_id not in self._grants:
            self._grants[user_id] = []
        
        self._grants[user_id].append(grant)
        self._stats["total_grants"] += 1
        self._stats["active_grants"] += 1
        
        return grant
    
    def revoke_right(
        self,
        user_id: str,
        right_id: str,
        reason: Optional[str] = None,
    ) -> bool:
        """Revoke a right from a user."""
        if user_id not in self._grants:
            return False
        
        for grant in self._grants[user_id]:
            if grant.right_id == right_id and grant.status == RightStatus.ACTIVE:
                grant.status = RightStatus.REVOKED
                self._stats["active_grants"] -= 1
                return True
        
        return False
    
    def check_right(
        self,
        user_id: str,
        right_id: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Check if a user has a specific right."""
        self._stats["checks"] += 1
        
        if right_id not in self._rights:
            return {"has_right": False, "reason": "Right not found"}
        
        right = self._rights[right_id]
        
        # Check for explicit grant
        if user_id in self._grants:
            for grant in self._grants[user_id]:
                if grant.right_id == right_id:
                    if grant.status != RightStatus.ACTIVE:
                        return {
                            "has_right": False,
                            "reason": f"Right status: {grant.status.value}",
                        }
                    
                    # Check expiry
                    if grant.expires and grant.expires < datetime.now():
                        grant.status = RightStatus.REVOKED
                        return {"has_right": False, "reason": "Right expired"}
                    
                    return {
                        "has_right": True,
                        "permissions": right.permissions,
                        "scope": right.scope.value,
                    }
        
        # Check default
        if right.default_enabled:
            # Check conditions
            if right.conditions and context:
                for condition in right.conditions:
                    if not context.get(condition):
                        return {
                            "has_right": False,
                            "reason": f"Condition not met: {condition}",
                        }
            
            return {
                "has_right": True,
                "permissions": right.permissions,
                "scope": right.scope.value,
                "source": "default",
            }
        
        return {"has_right": False, "reason": "No grant and not default enabled"}
    
    def get_user_rights(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all rights for a user."""
        rights = []
        
        # Check explicit grants
        if user_id in self._grants:
            for grant in self._grants[user_id]:
                if grant.status == RightStatus.ACTIVE:
                    right = self._rights.get(grant.right_id)
                    if right:
                        rights.append({
                            "id": right.id,
                            "name": right.name,
                            "scope": right.scope.value,
                            "source": "grant",
                        })
        
        # Add default rights
        granted_ids = {r["id"] for r in rights}
        for right in self._rights.values():
            if right.default_enabled and right.id not in granted_ids:
                rights.append({
                    "id": right.id,
                    "name": right.name,
                    "scope": right.scope.value,
                    "source": "default",
                })
        
        return rights
    
    def add_right(self, right: UserRight) -> None:
        """Add a user right definition."""
        self._rights[right.id] = right
        self._stats["total_rights"] += 1
    
    def get_right(self, right_id: str) -> Optional[UserRight]:
        """Get a right definition."""
        return self._rights.get(right_id)
    
    def list_rights(
        self,
        scope: Optional[RightScope] = None,
    ) -> List[UserRight]:
        """List all rights, optionally filtered by scope."""
        rights = list(self._rights.values())
        
        if scope:
            rights = [r for r in rights if r.scope == scope]
        
        return rights
    
    def get_stats(self) -> Dict[str, Any]:
        """Get user rights statistics."""
        return {
            **self._stats,
            "users_with_grants": len(self._grants),
            "by_scope": {
                s.value: len([r for r in self._rights.values() if r.scope == s])
                for s in RightScope
            },
        }
