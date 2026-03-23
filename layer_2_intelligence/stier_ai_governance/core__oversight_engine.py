# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Oversight Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Oversight and supervision engine.

Provides human-in-the-loop controls and escalation management.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Callable


class OversightLevel(Enum):
    """Oversight authority levels."""
    NONE = "none"                    # No oversight required
    AUTOMATED = "automated"          # Automated review only
    HUMAN_OPTIONAL = "human_optional"  # Human review recommended
    HUMAN_REQUIRED = "human_required"  # Human approval required
    COMMITTEE = "committee"          # Committee approval required


class OversightDecision(Enum):
    """Oversight decision outcomes."""
    APPROVE = "approve"
    REJECT = "reject"
    DEFER = "defer"
    ESCALATE = "escalate"
    TIMEOUT = "timeout"
    OVERRIDE = "override"


class EscalationReason(Enum):
    """Reasons for escalation."""
    RISK_THRESHOLD = "risk_threshold"
    POLICY_CONFLICT = "policy_conflict"
    ETHICAL_CONCERN = "ethical_concern"
    NOVEL_SITUATION = "novel_situation"
    AUTOMATED_FAILURE = "automated_failure"
    EXPLICIT_REQUEST = "explicit_request"


@dataclass
class OversightRequest:
    """Request for oversight decision."""
    id: str
    action: str
    context: Dict[str, Any]
    level: OversightLevel
    reason: str
    requester: str
    timeout: timedelta
    created: datetime = field(default_factory=datetime.now)
    decision: Optional[OversightDecision] = None
    decided_by: Optional[str] = None
    decided_at: Optional[datetime] = None


class OversightEngine:
    """
    Oversight and supervision engine.
    
    Manages human-in-the-loop controls, escalations, and approvals.
    """
    
    def __init__(
        self,
        default_timeout: timedelta = timedelta(hours=24),
        auto_approve_threshold: float = 0.9,
    ):
        self._default_timeout = default_timeout
        self._auto_approve_threshold = auto_approve_threshold
        
        self._pending_requests: Dict[str, OversightRequest] = {}
        self._completed_requests: List[OversightRequest] = []
        self._request_counter = 0
        
        # Escalation paths
        self._escalation_paths: Dict[str, List[str]] = {}
        
        # Authorized approvers
        self._approvers: Dict[OversightLevel, List[str]] = {
            OversightLevel.AUTOMATED: ["system"],
            OversightLevel.HUMAN_OPTIONAL: ["system", "operator"],
            OversightLevel.HUMAN_REQUIRED: ["operator", "admin"],
            OversightLevel.COMMITTEE: ["committee"],
        }
        
        # Hooks for external integration
        self._approval_hooks: List[Callable] = []
        
        # Statistics
        self._stats = {
            "total_requests": 0,
            "approved": 0,
            "rejected": 0,
            "escalated": 0,
            "timed_out": 0,
            "auto_approved": 0,
        }
    
    def approve(
        self,
        action: str,
        context: Dict[str, Any],
        level: Optional[OversightLevel] = None,
    ) -> Dict[str, Any]:
        """
        Request oversight approval for an action.
        
        Returns approval decision or creates pending request.
        """
        self._stats["total_requests"] += 1
        
        # Determine required oversight level
        required_level = level or self._determine_level(action, context)
        
        if required_level == OversightLevel.NONE:
            self._stats["auto_approved"] += 1
            return {
                "approved": True,
                "decision": OversightDecision.APPROVE.value,
                "level": required_level.value,
                "reason": "No oversight required",
            }
        
        if required_level == OversightLevel.AUTOMATED:
            # Run automated checks
            auto_result = self._automated_review(action, context)
            if auto_result["approved"]:
                self._stats["approved"] += 1
                self._stats["auto_approved"] += 1
            else:
                self._stats["rejected"] += 1
            return auto_result
        
        # Create oversight request for human review
        request = self._create_request(action, context, required_level)
        
        return {
            "approved": False,
            "decision": "pending",
            "level": required_level.value,
            "request_id": request.id,
            "timeout": request.timeout.total_seconds(),
            "reason": "Human oversight required",
        }
    
    def _determine_level(
        self,
        action: str,
        context: Dict[str, Any],
    ) -> OversightLevel:
        """Determine required oversight level for an action."""
        # Check context hints
        if context.get("oversight_level"):
            try:
                return OversightLevel(context["oversight_level"])
            except ValueError:
                pass
        
        # Risk-based determination
        risk_score = context.get("risk_score", 0.0)
        
        if risk_score >= 0.8:
            return OversightLevel.COMMITTEE
        elif risk_score >= 0.6:
            return OversightLevel.HUMAN_REQUIRED
        elif risk_score >= 0.4:
            return OversightLevel.HUMAN_OPTIONAL
        elif risk_score >= 0.2:
            return OversightLevel.AUTOMATED
        else:
            return OversightLevel.NONE
    
    def _automated_review(
        self,
        action: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Perform automated review of action."""
        confidence = context.get("confidence", 0.5)
        risk_score = context.get("risk_score", 0.5)
        compliance = context.get("compliant", True)
        
        # Calculate approval score
        approval_score = (
            0.4 * confidence +
            0.4 * (1 - risk_score) +
            0.2 * (1.0 if compliance else 0.0)
        )
        
        approved = approval_score >= self._auto_approve_threshold
        
        return {
            "approved": approved,
            "decision": OversightDecision.APPROVE.value if approved else OversightDecision.REJECT.value,
            "level": OversightLevel.AUTOMATED.value,
            "score": approval_score,
            "reason": "Automated review passed" if approved else "Failed automated review",
        }
    
    def _create_request(
        self,
        action: str,
        context: Dict[str, Any],
        level: OversightLevel,
    ) -> OversightRequest:
        """Create an oversight request."""
        self._request_counter += 1
        request_id = f"OSR-{self._request_counter:06d}"
        
        request = OversightRequest(
            id=request_id,
            action=action,
            context=context,
            level=level,
            reason=f"Requires {level.value} oversight",
            requester=context.get("actor", "unknown"),
            timeout=self._default_timeout,
        )
        
        self._pending_requests[request_id] = request
        
        # Notify hooks
        for hook in self._approval_hooks:
            try:
                hook(request)
            except Exception:
                pass
        
        return request
    
    def decide(
        self,
        request_id: str,
        decision: OversightDecision,
        decider: str,
        reason: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Make a decision on a pending oversight request."""
        if request_id not in self._pending_requests:
            return {
                "success": False,
                "error": "Request not found",
            }
        
        request = self._pending_requests[request_id]
        
        # Verify decider authority
        authorized_approvers = self._approvers.get(request.level, [])
        if decider not in authorized_approvers and "admin" not in authorized_approvers:
            return {
                "success": False,
                "error": f"Decider {decider} not authorized for {request.level.value}",
            }
        
        # Record decision
        request.decision = decision
        request.decided_by = decider
        request.decided_at = datetime.now()
        
        # Move to completed
        del self._pending_requests[request_id]
        self._completed_requests.append(request)
        
        # Update stats
        if decision == OversightDecision.APPROVE:
            self._stats["approved"] += 1
        elif decision == OversightDecision.REJECT:
            self._stats["rejected"] += 1
        elif decision == OversightDecision.ESCALATE:
            self._stats["escalated"] += 1
        
        return {
            "success": True,
            "request_id": request_id,
            "decision": decision.value,
            "decided_by": decider,
        }
    
    def escalate(
        self,
        request_id: str,
        reason: EscalationReason,
        details: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Escalate a pending request to higher authority."""
        if request_id not in self._pending_requests:
            return {"success": False, "error": "Request not found"}
        
        request = self._pending_requests[request_id]
        
        # Determine next level
        level_order = list(OversightLevel)
        current_idx = level_order.index(request.level)
        
        if current_idx >= len(level_order) - 1:
            return {"success": False, "error": "Already at highest level"}
        
        new_level = level_order[current_idx + 1]
        request.level = new_level
        request.reason = f"Escalated: {reason.value} - {details or ''}"
        
        self._stats["escalated"] += 1
        
        return {
            "success": True,
            "request_id": request_id,
            "new_level": new_level.value,
            "reason": reason.value,
        }
    
    def get_pending(self, level: Optional[OversightLevel] = None) -> List[OversightRequest]:
        """Get pending oversight requests."""
        requests = list(self._pending_requests.values())
        
        if level:
            requests = [r for r in requests if r.level == level]
        
        return requests
    
    def check_timeouts(self) -> List[str]:
        """Check for and handle timed-out requests."""
        now = datetime.now()
        timed_out: List[str] = []
        
        for request_id, request in list(self._pending_requests.items()):
            if now > request.created + request.timeout:
                request.decision = OversightDecision.TIMEOUT
                request.decided_at = now
                
                del self._pending_requests[request_id]
                self._completed_requests.append(request)
                
                timed_out.append(request_id)
                self._stats["timed_out"] += 1
        
        return timed_out
    
    def add_approver(self, level: OversightLevel, approver: str) -> None:
        """Add an authorized approver for a level."""
        if level not in self._approvers:
            self._approvers[level] = []
        if approver not in self._approvers[level]:
            self._approvers[level].append(approver)
    
    def add_approval_hook(self, hook: Callable) -> None:
        """Add a hook for new approval requests."""
        self._approval_hooks.append(hook)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get oversight engine statistics."""
        return {
            **self._stats,
            "pending_requests": len(self._pending_requests),
            "completed_requests": len(self._completed_requests),
            "approval_rate": (
                self._stats["approved"] / self._stats["total_requests"]
                if self._stats["total_requests"] > 0 else 0
            ),
        }
