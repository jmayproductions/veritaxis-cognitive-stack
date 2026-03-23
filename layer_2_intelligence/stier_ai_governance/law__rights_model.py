# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Rights Model
# ═══════════════════════════════════════════════════════════════════════════════

"""
Rights model for AI governance.

Manages rights recognition, protection, and enforcement.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class RightType(Enum):
    """Types of rights."""
    FUNDAMENTAL = "fundamental"    # Inalienable rights
    STATUTORY = "statutory"        # Rights by law
    CONTRACTUAL = "contractual"    # Rights by contract
    PROCEDURAL = "procedural"      # Process rights
    DATA = "data"                  # Data rights
    AI_SPECIFIC = "ai_specific"    # AI-related rights


class RightStatus(Enum):
    """Status of a right."""
    ACTIVE = "active"
    SUSPENDED = "suspended"
    WAIVED = "waived"
    VIOLATED = "violated"
    RESTORED = "restored"


@dataclass
class Right:
    """Right definition."""
    id: str
    name: str
    right_type: RightType
    description: str
    holder: str  # Who holds this right
    against: str  # Against whom
    status: RightStatus = RightStatus.ACTIVE
    conditions: List[str] = field(default_factory=list)
    exceptions: List[str] = field(default_factory=list)
    source: Optional[str] = None  # Legal source


@dataclass
class RightViolation:
    """Record of a right violation."""
    right_id: str
    violator: str
    holder: str
    action: str
    severity: str
    remedies: List[str]
    timestamp: datetime = field(default_factory=datetime.now)


class RightsModel:
    """
    Rights model for AI governance.
    
    Manages rights recognition, tracking, and violation handling.
    """
    
    def __init__(self):
        self._rights: Dict[str, Right] = {}
        self._holder_rights: Dict[str, List[str]] = {}
        self._violations: List[RightViolation] = []
        self._remedies: Dict[str, Dict[str, Any]] = {}
        
        # Initialize fundamental rights
        self._init_fundamental_rights()
        
        # Statistics
        self._stats = {
            "total_rights": 0,
            "active_rights": 0,
            "violations": 0,
            "remedies_applied": 0,
        }
    
    def _init_fundamental_rights(self) -> None:
        """Initialize fundamental rights."""
        # Privacy right
        self.register_right(Right(
            id="privacy",
            name="Right to Privacy",
            right_type=RightType.FUNDAMENTAL,
            description="Right to privacy in data and communications",
            holder="*",  # All holders
            against="*",  # Against all parties
            source="Universal Declaration of Human Rights",
        ))
        
        # Explanation right
        self.register_right(Right(
            id="explanation",
            name="Right to Explanation",
            right_type=RightType.AI_SPECIFIC,
            description="Right to explanation of AI decisions",
            holder="*",
            against="ai_systems",
            source="AI Ethics Guidelines",
        ))
        
        # Data access right
        self.register_right(Right(
            id="data_access",
            name="Right to Access Data",
            right_type=RightType.DATA,
            description="Right to access personal data",
            holder="*",
            against="data_controllers",
            source="GDPR Art. 15",
        ))
        
        # Rectification right
        self.register_right(Right(
            id="rectification",
            name="Right to Rectification",
            right_type=RightType.DATA,
            description="Right to correct inaccurate data",
            holder="*",
            against="data_controllers",
            source="GDPR Art. 16",
        ))
        
        # Erasure right
        self.register_right(Right(
            id="erasure",
            name="Right to Erasure",
            right_type=RightType.DATA,
            description="Right to have data deleted",
            holder="*",
            against="data_controllers",
            source="GDPR Art. 17",
            conditions=["no_legal_retention_requirement"],
        ))
    
    def check_rights(
        self,
        action: str,
        actor: str,
        target: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Check if an action violates any rights.
        
        Returns rights check result with any violations.
        """
        violations: List[Dict[str, Any]] = []
        affected_rights: List[str] = []
        
        # Get rights held by target
        target_rights = self._get_holder_rights(target)
        
        for right in target_rights:
            # Check if actor is in 'against' scope
            if not self._in_scope(actor, right.against):
                continue
            
            # Check if action potentially violates right
            if self._action_violates(action, right, context):
                # Check exceptions
                exception_applies = False
                for exception in right.exceptions:
                    if context.get(exception):
                        exception_applies = True
                        break
                
                if not exception_applies:
                    violations.append({
                        "right_id": right.id,
                        "right_name": right.name,
                        "holder": target,
                        "violator": actor,
                        "action": action,
                    })
                    affected_rights.append(right.id)
        
        # Record violations
        for v in violations:
            self._record_violation(
                right_id=v["right_id"],
                violator=v["violator"],
                holder=v["holder"],
                action=v["action"],
            )
        
        return {
            "rights_checked": len(target_rights),
            "violations_found": len(violations),
            "violations": violations,
            "affected_rights": affected_rights,
            "action_allowed": len(violations) == 0,
        }
    
    def _get_holder_rights(self, holder: str) -> List[Right]:
        """Get all rights held by a party."""
        rights = []
        
        for right in self._rights.values():
            if right.status != RightStatus.ACTIVE:
                continue
            
            # Check if holder matches
            if right.holder == holder or right.holder == "*":
                rights.append(right)
            elif holder in self._holder_rights and right.id in self._holder_rights[holder]:
                rights.append(right)
        
        return rights
    
    def _in_scope(self, actor: str, against: str) -> bool:
        """Check if actor is in the 'against' scope."""
        if against == "*":
            return True
        return actor == against or actor.startswith(against)
    
    def _action_violates(
        self,
        action: str,
        right: Right,
        context: Dict[str, Any],
    ) -> bool:
        """Check if action violates a right."""
        action_lower = action.lower()
        
        # Right-specific violation patterns
        violation_patterns = {
            "privacy": ["expose", "share_private", "surveil", "track"],
            "explanation": ["deny_explanation", "hide_reasoning"],
            "data_access": ["deny_access", "hide_data"],
            "rectification": ["deny_correction", "ignore_correction"],
            "erasure": ["deny_deletion", "retain_data"],
        }
        
        patterns = violation_patterns.get(right.id, [])
        
        for pattern in patterns:
            if pattern in action_lower:
                return True
        
        # Check context hints
        if context.get(f"violates_{right.id}"):
            return True
        
        return False
    
    def _record_violation(
        self,
        right_id: str,
        violator: str,
        holder: str,
        action: str,
    ) -> None:
        """Record a rights violation."""
        if right_id not in self._rights:
            return
        
        right = self._rights[right_id]
        right.status = RightStatus.VIOLATED
        
        # Determine remedies
        remedies = self._determine_remedies(right_id, action)
        
        violation = RightViolation(
            right_id=right_id,
            violator=violator,
            holder=holder,
            action=action,
            severity="major" if right.right_type == RightType.FUNDAMENTAL else "minor",
            remedies=remedies,
        )
        self._violations.append(violation)
        self._stats["violations"] += 1
    
    def _determine_remedies(self, right_id: str, action: str) -> List[str]:
        """Determine appropriate remedies for a violation."""
        remedies = []
        
        if right_id == "privacy":
            remedies = ["cease_collection", "delete_data", "notify_holder"]
        elif right_id == "explanation":
            remedies = ["provide_explanation", "document_decision"]
        elif right_id == "data_access":
            remedies = ["provide_data_copy", "enable_access"]
        elif right_id == "erasure":
            remedies = ["delete_data", "confirm_deletion"]
        else:
            remedies = ["restore_right", "compensate"]
        
        return remedies
    
    def register_right(self, right: Right) -> None:
        """Register a right."""
        self._rights[right.id] = right
        self._stats["total_rights"] += 1
        
        if right.status == RightStatus.ACTIVE:
            self._stats["active_rights"] += 1
    
    def grant_right(self, right_id: str, holder: str) -> None:
        """Grant a specific right to a holder."""
        if holder not in self._holder_rights:
            self._holder_rights[holder] = []
        
        if right_id not in self._holder_rights[holder]:
            self._holder_rights[holder].append(right_id)
    
    def waive_right(self, right_id: str, holder: str, reason: str) -> None:
        """Waive a right (voluntary)."""
        if right_id in self._rights:
            right = self._rights[right_id]
            if right.right_type != RightType.FUNDAMENTAL:
                right.status = RightStatus.WAIVED
    
    def restore_right(self, right_id: str) -> None:
        """Restore a violated or suspended right."""
        if right_id in self._rights:
            self._rights[right_id].status = RightStatus.RESTORED
    
    def get_violations(self, holder: Optional[str] = None) -> List[RightViolation]:
        """Get violations, optionally filtered by holder."""
        if holder:
            return [v for v in self._violations if v.holder == holder]
        return self._violations
    
    def get_stats(self) -> Dict[str, Any]:
        """Get rights model statistics."""
        return {
            **self._stats,
            "by_type": {
                t.value: len([r for r in self._rights.values() if r.right_type == t])
                for t in RightType
            },
        }
