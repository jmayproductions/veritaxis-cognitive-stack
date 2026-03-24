# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Veto Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Veto engine.

Provides veto authority for AI decisions.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Callable


class VetoAuthority(Enum):
    """Authorities with veto power."""
    ETHICS = "ethics"
    LEGAL = "legal"
    COMPLIANCE = "compliance"
    SECURITY = "security"
    EXECUTIVE = "executive"
    BOARD = "board"
    REGULATOR = "regulator"


class VetoReason(Enum):
    """Reasons for veto."""
    ETHICAL = "ethical"
    LEGAL = "legal"
    SAFETY = "safety"
    COMPLIANCE = "compliance"
    POLICY = "policy"
    STRATEGIC = "strategic"
    OTHER = "other"


@dataclass
class VetoDecision:
    """Veto decision record."""
    id: str
    action_id: str
    authority: VetoAuthority
    reason: VetoReason
    rationale: str
    vetoed_by: str
    vetoed: bool
    timestamp: datetime = field(default_factory=datetime.now)
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class VetoRight:
    """Definition of veto right."""
    id: str
    authority: VetoAuthority
    scope: List[str]
    conditions: List[str]
    requires_justification: bool = True


class VetoEngine:
    """
    Veto engine.
    
    Manages veto authority and decisions.
    """
    
    def __init__(self):
        self._rights: Dict[str, VetoRight] = {}
        self._decisions: List[VetoDecision] = []
        self._blocked_actions: Dict[str, VetoDecision] = {}
        self._decision_counter = 0
        
        # Callbacks
        self._on_veto: List[Callable] = []
        
        # Initialize default veto rights
        self._init_default_rights()
        
        # Statistics
        self._stats = {
            "total_vetoes": 0,
            "vetoed": 0,
            "allowed": 0,
        }
    
    def _init_default_rights(self) -> None:
        """Initialize default veto rights."""
        defaults = [
            VetoRight(
                id="ethics_veto",
                authority=VetoAuthority.ETHICS,
                scope=["ai_decision", "user_action", "data_use"],
                conditions=["ethical_concern"],
            ),
            VetoRight(
                id="legal_veto",
                authority=VetoAuthority.LEGAL,
                scope=["contract", "compliance", "data_use"],
                conditions=["legal_issue"],
            ),
            VetoRight(
                id="security_veto",
                authority=VetoAuthority.SECURITY,
                scope=["access", "data_transfer", "system_change"],
                conditions=["security_risk"],
            ),
            VetoRight(
                id="compliance_veto",
                authority=VetoAuthority.COMPLIANCE,
                scope=["data_processing", "reporting", "audit"],
                conditions=["compliance_violation"],
            ),
            VetoRight(
                id="executive_veto",
                authority=VetoAuthority.EXECUTIVE,
                scope=["strategic", "major_resource", "public_action"],
                conditions=["strategic_concern"],
            ),
        ]
        
        for right in defaults:
            self._rights[right.id] = right
    
    def can_veto(
        self,
        authority: VetoAuthority,
        action_type: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Check if authority can veto an action."""
        for right in self._rights.values():
            if right.authority != authority:
                continue
            
            # Check scope
            if action_type not in right.scope and "*" not in right.scope:
                continue
            
            # Check conditions
            conditions_met = any(
                context.get(cond) for cond in right.conditions
            ) if right.conditions else True
            
            if conditions_met:
                return {
                    "can_veto": True,
                    "right_id": right.id,
                    "requires_justification": right.requires_justification,
                }
        
        return {"can_veto": False, "reason": "No applicable veto right"}
    
    def veto(
        self,
        action_id: str,
        authority: VetoAuthority,
        reason: VetoReason,
        rationale: str,
        vetoed_by: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> VetoDecision:
        """Exercise veto power."""
        self._decision_counter += 1
        self._stats["total_vetoes"] += 1
        self._stats["vetoed"] += 1
        
        decision = VetoDecision(
            id=f"VETO-{self._decision_counter:06d}",
            action_id=action_id,
            authority=authority,
            reason=reason,
            rationale=rationale,
            vetoed_by=vetoed_by,
            vetoed=True,
            context=context or {},
        )
        
        self._decisions.append(decision)
        self._blocked_actions[action_id] = decision
        
        # Notify callbacks
        for callback in self._on_veto:
            try:
                callback(decision)
            except Exception:
                pass
        
        return decision
    
    def allow(
        self,
        action_id: str,
        authority: VetoAuthority,
        allowed_by: str,
        notes: Optional[str] = None,
    ) -> VetoDecision:
        """Explicitly allow an action (decline to veto)."""
        self._decision_counter += 1
        self._stats["total_vetoes"] += 1
        self._stats["allowed"] += 1
        
        decision = VetoDecision(
            id=f"VETO-{self._decision_counter:06d}",
            action_id=action_id,
            authority=authority,
            reason=VetoReason.OTHER,
            rationale=notes or "No veto exercised",
            vetoed_by=allowed_by,
            vetoed=False,
        )
        
        self._decisions.append(decision)
        return decision
    
    def is_blocked(self, action_id: str) -> bool:
        """Check if an action is blocked by veto."""
        return action_id in self._blocked_actions
    
    def get_veto(self, action_id: str) -> Optional[VetoDecision]:
        """Get veto decision for an action."""
        return self._blocked_actions.get(action_id)
    
    def lift_veto(
        self,
        action_id: str,
        lifted_by: str,
        reason: str,
    ) -> bool:
        """Lift a veto (requires higher authority)."""
        if action_id not in self._blocked_actions:
            return False
        
        original = self._blocked_actions.pop(action_id)
        
        # Record the lift
        self._decision_counter += 1
        lift_decision = VetoDecision(
            id=f"VETO-{self._decision_counter:06d}",
            action_id=action_id,
            authority=VetoAuthority.EXECUTIVE,  # Only executive can lift
            reason=VetoReason.STRATEGIC,
            rationale=f"Veto lifted: {reason} (original: {original.rationale})",
            vetoed_by=lifted_by,
            vetoed=False,
        )
        self._decisions.append(lift_decision)
        
        return True
    
    def add_veto_right(self, right: VetoRight) -> None:
        """Add a veto right."""
        self._rights[right.id] = right
    
    def on_veto(self, callback: Callable) -> None:
        """Register callback for veto events."""
        self._on_veto.append(callback)
    
    def get_decisions(
        self,
        authority: Optional[VetoAuthority] = None,
        vetoed_only: bool = False,
        limit: int = 100,
    ) -> List[VetoDecision]:
        """Get veto decisions."""
        decisions = self._decisions
        
        if authority:
            decisions = [d for d in decisions if d.authority == authority]
        
        if vetoed_only:
            decisions = [d for d in decisions if d.vetoed]
        
        return decisions[-limit:]
    
    def get_blocked_actions(self) -> List[str]:
        """Get list of blocked action IDs."""
        return list(self._blocked_actions.keys())
    
    def get_stats(self) -> Dict[str, Any]:
        """Get veto engine statistics."""
        return {
            **self._stats,
            "currently_blocked": len(self._blocked_actions),
            "veto_rate": (
                self._stats["vetoed"] / self._stats["total_vetoes"]
                if self._stats["total_vetoes"] > 0
                else 0
            ),
            "by_authority": {
                a.value: len([d for d in self._decisions if d.authority == a])
                for a in VetoAuthority
            },
            "by_reason": {
                r.value: len([d for d in self._decisions if d.reason == r and d.vetoed])
                for r in VetoReason
            },
        }
