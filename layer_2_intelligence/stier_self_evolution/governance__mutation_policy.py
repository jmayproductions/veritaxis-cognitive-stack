# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Mutation Policy
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class MutationScope(str, Enum):
    """Scope of mutations."""
    LOCAL = "local"          # Single component
    MODULE = "module"        # Module-level
    SYSTEM = "system"        # System-wide
    CORE = "core"            # Core functionality


class ApprovalLevel(str, Enum):
    """Approval levels."""
    NONE = "none"            # No approval needed
    AUTO = "auto"            # Automatic approval
    REVIEW = "review"        # Requires review
    HUMAN = "human"          # Requires human approval
    COUNCIL = "council"      # Requires multi-party approval


@dataclass
class MutationGate:
    """A gate for mutation approval."""
    gate_id: str
    name: str
    scope: MutationScope
    approval_level: ApprovalLevel
    conditions: Dict[str, Any]
    active: bool = True


@dataclass
class MutationApproval:
    """A mutation approval decision."""
    approval_id: str
    gate: MutationGate
    approved: bool
    reason: str
    approver: str
    timestamp: datetime = field(default_factory=datetime.now)


class MutationPolicy:
    """
    Policy for mutation governance.
    
    Controls:
    - Mutation scope
    - Approval requirements
    - Mutation gates
    """
    
    def __init__(self):
        self._gates: List[MutationGate] = []
        self._approvals: List[MutationApproval] = []
        self._pending: List[Dict[str, Any]] = []
        self._scope_limits: Dict[MutationScope, int] = {
            MutationScope.LOCAL: 100,
            MutationScope.MODULE: 10,
            MutationScope.SYSTEM: 3,
            MutationScope.CORE: 1,
        }
        self._scope_counts: Dict[MutationScope, int] = {}
    
    def create_gate(
        self,
        name: str,
        scope: MutationScope,
        approval_level: ApprovalLevel,
        conditions: Optional[Dict[str, Any]] = None,
    ) -> MutationGate:
        """Create a mutation gate."""
        gate = MutationGate(
            gate_id=str(uuid.uuid4()),
            name=name,
            scope=scope,
            approval_level=approval_level,
            conditions=conditions or {},
        )
        self._gates.append(gate)
        return gate
    
    def get_gate(self, scope: MutationScope) -> Optional[MutationGate]:
        """Get gate for a scope."""
        for gate in self._gates:
            if gate.scope == scope and gate.active:
                return gate
        return None
    
    def request_mutation(
        self,
        scope: MutationScope,
        mutation_type: str,
        target: str,
        description: str,
    ) -> Dict[str, Any]:
        """Request a mutation."""
        gate = self.get_gate(scope)
        
        # Check scope limits
        current = self._scope_counts.get(scope, 0)
        limit = self._scope_limits.get(scope, 10)
        
        if current >= limit:
            return {
                "status": "denied",
                "reason": f"Scope limit exceeded ({current}/{limit})",
                "mutation_id": None,
            }
        
        request = {
            "mutation_id": str(uuid.uuid4()),
            "scope": scope.value,
            "type": mutation_type,
            "target": target,
            "description": description,
            "gate": gate.name if gate else "default",
            "approval_level": gate.approval_level.value if gate else "review",
            "status": "pending",
            "timestamp": datetime.now().isoformat(),
        }
        
        # Auto-approve if no gate or none/auto level
        if not gate or gate.approval_level in [ApprovalLevel.NONE, ApprovalLevel.AUTO]:
            request["status"] = "approved"
            self._scope_counts[scope] = current + 1
        else:
            self._pending.append(request)
        
        return request
    
    def approve_mutation(
        self,
        mutation_id: str,
        approver: str,
        reason: str = "",
    ) -> Optional[MutationApproval]:
        """Approve a pending mutation."""
        for i, request in enumerate(self._pending):
            if request["mutation_id"] == mutation_id:
                scope = MutationScope(request["scope"])
                gate = self.get_gate(scope)
                
                approval = MutationApproval(
                    approval_id=str(uuid.uuid4()),
                    gate=gate or MutationGate(
                        gate_id="default",
                        name="default",
                        scope=scope,
                        approval_level=ApprovalLevel.REVIEW,
                        conditions={},
                    ),
                    approved=True,
                    reason=reason,
                    approver=approver,
                )
                
                self._approvals.append(approval)
                self._pending.pop(i)
                self._scope_counts[scope] = self._scope_counts.get(scope, 0) + 1
                
                return approval
        
        return None
    
    def reject_mutation(
        self,
        mutation_id: str,
        approver: str,
        reason: str,
    ) -> Optional[MutationApproval]:
        """Reject a pending mutation."""
        for i, request in enumerate(self._pending):
            if request["mutation_id"] == mutation_id:
                scope = MutationScope(request["scope"])
                gate = self.get_gate(scope)
                
                approval = MutationApproval(
                    approval_id=str(uuid.uuid4()),
                    gate=gate or MutationGate(
                        gate_id="default",
                        name="default",
                        scope=scope,
                        approval_level=ApprovalLevel.REVIEW,
                        conditions={},
                    ),
                    approved=False,
                    reason=reason,
                    approver=approver,
                )
                
                self._approvals.append(approval)
                self._pending.pop(i)
                
                return approval
        
        return None
    
    def get_pending(self) -> List[Dict[str, Any]]:
        """Get pending mutation requests."""
        return self._pending.copy()
    
    def reset_scope_counts(self) -> None:
        """Reset scope counts."""
        self._scope_counts = {}
    
    def set_scope_limit(self, scope: MutationScope, limit: int) -> None:
        """Set limit for a scope."""
        self._scope_limits[scope] = limit
    
    def get_stats(self) -> Dict[str, Any]:
        """Get mutation policy statistics."""
        by_scope = {}
        for a in self._approvals:
            scope = a.gate.scope.value
            by_scope[scope] = by_scope.get(scope, 0) + 1
        
        return {
            "total_gates": len(self._gates),
            "total_approvals": len(self._approvals),
            "pending_requests": len(self._pending),
            "scope_counts": {s.value: c for s, c in self._scope_counts.items()},
            "by_scope": by_scope,
        }
