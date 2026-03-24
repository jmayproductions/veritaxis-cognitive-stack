"""
Human Approval System - Manual Gates in Deployment Pipeline

Enables human-in-the-loop approval for critical deployment decisions.

Features:
- Approval requests with context
- Multi-approver support
- Timeout handling
- Approval history tracking
- Integration with deployment pipeline
"""

import asyncio
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Callable
import logging

logger = logging.getLogger(__name__)


class ApprovalStatus(Enum):
    """Status of approval request"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"


class ApprovalDecisionType(Enum):
    """Type of decision requiring approval"""
    CANARY_ADVANCEMENT = "canary_advancement"
    FULL_ROLLOUT = "full_rollout"
    ROLLBACK = "rollback"
    COST_OVERRIDE = "cost_override"
    SAFETY_OVERRIDE = "safety_override"
    EMERGENCY_DEPLOY = "emergency_deploy"


@dataclass
class ApprovalRequest:
    """Request for human approval"""
    request_id: str
    decision_type: ApprovalDecisionType
    
    # Context
    model_id: str
    summary: str
    details: Dict[str, Any]
    
    # Approval config
    required_approvals: int = 1
    timeout_minutes: int = 60
    
    # State
    status: ApprovalStatus = ApprovalStatus.PENDING
    created_at: float = field(default_factory=time.time)
    resolved_at: Optional[float] = None
    
    # Approvals
    approvals: List[Dict[str, Any]] = field(default_factory=list)
    rejections: List[Dict[str, Any]] = field(default_factory=list)
    
    # Callback when resolved
    on_approved: Optional[Callable[[], None]] = None
    on_rejected: Optional[Callable[[str], None]] = None
    on_timeout: Optional[Callable[[], None]] = None
    
    def add_approval(self, approver_id: str, comment: str = ""):
        """Add approval"""
        self.approvals.append({
            'approver_id': approver_id,
            'timestamp': time.time(),
            'comment': comment
        })
        
        logger.info(
            f"Approval added by {approver_id} "
            f"({len(self.approvals)}/{self.required_approvals})"
        )
        
        # Check if threshold reached
        if len(self.approvals) >= self.required_approvals:
            self.status = ApprovalStatus.APPROVED
            self.resolved_at = time.time()
            
            logger.info(f"✅ Approval request {self.request_id} APPROVED")
            
            if self.on_approved:
                self.on_approved()
    
    def add_rejection(self, approver_id: str, reason: str):
        """Add rejection"""
        self.rejections.append({
            'approver_id': approver_id,
            'timestamp': time.time(),
            'reason': reason
        })
        
        self.status = ApprovalStatus.REJECTED
        self.resolved_at = time.time()
        
        logger.warning(
            f"❌ Approval request {self.request_id} REJECTED by {approver_id}: {reason}"
        )
        
        if self.on_rejected:
            self.on_rejected(reason)
    
    def mark_timeout(self):
        """Mark as timed out"""
        self.status = ApprovalStatus.TIMEOUT
        self.resolved_at = time.time()
        
        logger.warning(f"⏱️ Approval request {self.request_id} TIMEOUT")
        
        if self.on_timeout:
            self.on_timeout()
    
    def cancel(self):
        """Cancel approval request"""
        self.status = ApprovalStatus.CANCELLED
        self.resolved_at = time.time()
        
        logger.info(f"Approval request {self.request_id} cancelled")
    
    def is_resolved(self) -> bool:
        """Check if request is resolved"""
        return self.status in [
            ApprovalStatus.APPROVED,
            ApprovalStatus.REJECTED,
            ApprovalStatus.TIMEOUT,
            ApprovalStatus.CANCELLED
        ]
    
    def time_remaining_minutes(self) -> float:
        """Get minutes remaining before timeout"""
        elapsed = time.time() - self.created_at
        remaining = (self.timeout_minutes * 60) - elapsed
        return max(0, remaining / 60)


@dataclass
class ApprovalPolicy:
    """Policy defining when approval is required"""
    name: str
    
    # When to require approval
    require_for_canary_advance: bool = True
    require_for_full_rollout: bool = True
    require_for_rollback: bool = False  # Auto-rollback usually urgent
    require_for_cost_override: bool = True
    require_for_safety_override: bool = True
    
    # Approval thresholds
    default_required_approvals: int = 1
    high_risk_required_approvals: int = 2  # For emergency deploys
    
    # Timeouts
    default_timeout_minutes: int = 60
    urgent_timeout_minutes: int = 15
    
    def requires_approval(self, decision_type: ApprovalDecisionType) -> bool:
        """Check if decision type requires approval"""
        mapping = {
            ApprovalDecisionType.CANARY_ADVANCEMENT: self.require_for_canary_advance,
            ApprovalDecisionType.FULL_ROLLOUT: self.require_for_full_rollout,
            ApprovalDecisionType.ROLLBACK: self.require_for_rollback,
            ApprovalDecisionType.COST_OVERRIDE: self.require_for_cost_override,
            ApprovalDecisionType.SAFETY_OVERRIDE: self.require_for_safety_override,
            ApprovalDecisionType.EMERGENCY_DEPLOY: True  # Always require approval
        }
        
        return mapping.get(decision_type, True)
    
    def get_required_approvals(self, decision_type: ApprovalDecisionType) -> int:
        """Get number of required approvals"""
        if decision_type == ApprovalDecisionType.EMERGENCY_DEPLOY:
            return self.high_risk_required_approvals
        
        return self.default_required_approvals
    
    def get_timeout_minutes(self, decision_type: ApprovalDecisionType) -> int:
        """Get timeout for decision type"""
        if decision_type == ApprovalDecisionType.ROLLBACK:
            return self.urgent_timeout_minutes
        
        return self.default_timeout_minutes


class ApprovalController:
    """
    Manages approval requests and workflows.
    
    Integrates with deployment pipeline to gate critical decisions.
    """
    
    def __init__(self, policy: ApprovalPolicy):
        self.policy = policy
        
        # Active and historical requests
        self.pending_requests: Dict[str, ApprovalRequest] = {}
        self.request_history: List[ApprovalRequest] = []
        
        # Notification callbacks
        self.notification_callbacks: List[Callable[[ApprovalRequest], None]] = []
    
    async def request_approval(
        self,
        request_id: str,
        decision_type: ApprovalDecisionType,
        model_id: str,
        summary: str,
        details: Dict[str, Any],
        on_approved: Optional[Callable[[], None]] = None,
        on_rejected: Optional[Callable[[str], None]] = None,
        on_timeout: Optional[Callable[[], None]] = None
    ) -> ApprovalRequest:
        """
        Request approval for deployment decision.
        
        Blocks until approval received or timeout.
        
        Returns ApprovalRequest with final status.
        """
        # Check if approval required
        if not self.policy.requires_approval(decision_type):
            logger.info(f"Approval not required for {decision_type.value}")
            
            # Auto-approve
            request = ApprovalRequest(
                request_id=request_id,
                decision_type=decision_type,
                model_id=model_id,
                summary=summary,
                details=details,
                status=ApprovalStatus.APPROVED,
                resolved_at=time.time()
            )
            
            if on_approved:
                on_approved()
            
            return request
        
        # Create request
        request = ApprovalRequest(
            request_id=request_id,
            decision_type=decision_type,
            model_id=model_id,
            summary=summary,
            details=details,
            required_approvals=self.policy.get_required_approvals(decision_type),
            timeout_minutes=self.policy.get_timeout_minutes(decision_type),
            on_approved=on_approved,
            on_rejected=on_rejected,
            on_timeout=on_timeout
        )
        
        self.pending_requests[request_id] = request
        
        logger.info(
            f"📋 Approval requested: {decision_type.value}\n"
            f"Request ID: {request_id}\n"
            f"Model: {model_id}\n"
            f"Summary: {summary}\n"
            f"Required approvals: {request.required_approvals}\n"
            f"Timeout: {request.timeout_minutes} minutes"
        )
        
        # Send notifications
        for callback in self.notification_callbacks:
            try:
                callback(request)
            except Exception as e:
                logger.error(f"Notification callback failed: {e}")
        
        # Wait for approval or timeout
        timeout_seconds = request.timeout_minutes * 60
        start_time = time.time()
        
        while not request.is_resolved():
            # Check timeout
            if time.time() - start_time > timeout_seconds:
                request.mark_timeout()
                break
            
            await asyncio.sleep(5)  # Check every 5 seconds
        
        # Move to history
        del self.pending_requests[request_id]
        self.request_history.append(request)
        
        return request
    
    def approve(self, request_id: str, approver_id: str, comment: str = ""):
        """Approve pending request"""
        if request_id not in self.pending_requests:
            raise ValueError(f"Request {request_id} not found or already resolved")
        
        request = self.pending_requests[request_id]
        request.add_approval(approver_id, comment)
    
    def reject(self, request_id: str, approver_id: str, reason: str):
        """Reject pending request"""
        if request_id not in self.pending_requests:
            raise ValueError(f"Request {request_id} not found or already resolved")
        
        request = self.pending_requests[request_id]
        request.add_rejection(approver_id, reason)
    
    def cancel(self, request_id: str):
        """Cancel pending request"""
        if request_id not in self.pending_requests:
            raise ValueError(f"Request {request_id} not found or already resolved")
        
        request = self.pending_requests[request_id]
        request.cancel()
    
    def add_notification_callback(
        self,
        callback: Callable[[ApprovalRequest], None]
    ):
        """Add callback to be notified of new approval requests"""
        self.notification_callbacks.append(callback)
    
    def get_pending_requests(self) -> List[ApprovalRequest]:
        """Get all pending approval requests"""
        return list(self.pending_requests.values())
    
    def get_request_status(self, request_id: str) -> Optional[Dict[str, Any]]:
        """Get status of specific request"""
        # Check pending
        if request_id in self.pending_requests:
            request = self.pending_requests[request_id]
        else:
            # Check history
            for req in self.request_history:
                if req.request_id == request_id:
                    request = req
                    break
            else:
                return None
        
        return {
            'request_id': request.request_id,
            'decision_type': request.decision_type.value,
            'model_id': request.model_id,
            'summary': request.summary,
            'status': request.status.value,
            'required_approvals': request.required_approvals,
            'current_approvals': len(request.approvals),
            'rejections': len(request.rejections),
            'time_remaining_minutes': request.time_remaining_minutes(),
            'created_at': request.created_at,
            'resolved_at': request.resolved_at,
            'approvals': request.approvals,
            'rejections': request.rejections
        }
    
    def get_approval_summary(self) -> Dict[str, Any]:
        """Get summary of all approvals"""
        return {
            'pending_count': len(self.pending_requests),
            'pending_requests': [
                {
                    'request_id': req.request_id,
                    'decision_type': req.decision_type.value,
                    'model_id': req.model_id,
                    'summary': req.summary,
                    'approvals': len(req.approvals),
                    'required_approvals': req.required_approvals,
                    'time_remaining_minutes': req.time_remaining_minutes()
                }
                for req in self.pending_requests.values()
            ],
            'history_count': len(self.request_history),
            'history_by_status': {
                'approved': sum(1 for r in self.request_history if r.status == ApprovalStatus.APPROVED),
                'rejected': sum(1 for r in self.request_history if r.status == ApprovalStatus.REJECTED),
                'timeout': sum(1 for r in self.request_history if r.status == ApprovalStatus.TIMEOUT),
                'cancelled': sum(1 for r in self.request_history if r.status == ApprovalStatus.CANCELLED)
            }
        }


class DeploymentGateIntegration:
    """
    Integrates approval controller with deployment pipeline.
    
    Provides convenience methods for common approval scenarios.
    """
    
    def __init__(self, approval_controller: ApprovalController):
        self.controller = approval_controller
    
    async def gate_canary_phase_advance(
        self,
        canary_model_id: str,
        current_phase: int,
        next_phase: int,
        health_metrics: Dict[str, Any]
    ) -> bool:
        """
        Gate canary phase advancement with approval.
        
        Returns True if approved, False otherwise.
        """
        request = await self.controller.request_approval(
            request_id=f"canary_advance_{canary_model_id}_{current_phase}_{next_phase}",
            decision_type=ApprovalDecisionType.CANARY_ADVANCEMENT,
            model_id=canary_model_id,
            summary=f"Advance canary from phase {current_phase} to {next_phase}",
            details={
                'current_phase': current_phase,
                'next_phase': next_phase,
                'health_metrics': health_metrics
            }
        )
        
        return request.status == ApprovalStatus.APPROVED
    
    async def gate_full_rollout(
        self,
        model_id: str,
        canary_metrics: Dict[str, Any],
        cost_estimate: Dict[str, Any]
    ) -> bool:
        """
        Gate full production rollout with approval.
        
        Returns True if approved, False otherwise.
        """
        request = await self.controller.request_approval(
            request_id=f"full_rollout_{model_id}",
            decision_type=ApprovalDecisionType.FULL_ROLLOUT,
            model_id=model_id,
            summary=f"Deploy {model_id} to 100% production traffic",
            details={
                'canary_metrics': canary_metrics,
                'cost_estimate': cost_estimate
            }
        )
        
        return request.status == ApprovalStatus.APPROVED
    
    async def gate_emergency_deploy(
        self,
        model_id: str,
        reason: str,
        skip_validation: bool = False
    ) -> bool:
        """
        Gate emergency deployment with approval.
        
        Requires multiple approvals.
        """
        request = await self.controller.request_approval(
            request_id=f"emergency_deploy_{model_id}",
            decision_type=ApprovalDecisionType.EMERGENCY_DEPLOY,
            model_id=model_id,
            summary=f"EMERGENCY: Deploy {model_id} immediately",
            details={
                'reason': reason,
                'skip_validation': skip_validation
            }
        )
        
        return request.status == ApprovalStatus.APPROVED
    
    async def gate_safety_override(
        self,
        model_id: str,
        failed_checks: List[str],
        justification: str
    ) -> bool:
        """
        Gate safety check override with approval.
        
        Allows deployment despite failed safety checks.
        """
        request = await self.controller.request_approval(
            request_id=f"safety_override_{model_id}",
            decision_type=ApprovalDecisionType.SAFETY_OVERRIDE,
            model_id=model_id,
            summary=f"Override safety checks for {model_id}",
            details={
                'failed_checks': failed_checks,
                'justification': justification
            }
        )
        
        return request.status == ApprovalStatus.APPROVED


# CLI-friendly approval interface
def create_approval_cli_handler(controller: ApprovalController):
    """
    Create CLI handler for approvals.
    
    Usage:
        handler = create_approval_cli_handler(controller)
        handler.list_pending()
        handler.approve("request_123", "engineer@example.com")
    """
    class ApprovalCLI:
        def __init__(self, controller):
            self.controller = controller
        
        def list_pending(self):
            """List pending approval requests"""
            pending = self.controller.get_pending_requests()
            
            if not pending:
                print("No pending approval requests")
                return
            
            print(f"\n📋 {len(pending)} Pending Approval Requests:\n")
            
            for req in pending:
                print(f"Request ID: {req.request_id}")
                print(f"Type: {req.decision_type.value}")
                print(f"Model: {req.model_id}")
                print(f"Summary: {req.summary}")
                print(f"Approvals: {len(req.approvals)}/{req.required_approvals}")
                print(f"Time remaining: {req.time_remaining_minutes():.1f} minutes")
                print("-" * 60)
        
        def approve(self, request_id: str, approver_id: str, comment: str = ""):
            """Approve request"""
            try:
                self.controller.approve(request_id, approver_id, comment)
                print(f"✅ Approved request {request_id}")
            except Exception as e:
                print(f"❌ Error: {e}")
        
        def reject(self, request_id: str, approver_id: str, reason: str):
            """Reject request"""
            try:
                self.controller.reject(request_id, approver_id, reason)
                print(f"❌ Rejected request {request_id}")
            except Exception as e:
                print(f"❌ Error: {e}")
        
        def status(self, request_id: str):
            """Get request status"""
            status = self.controller.get_request_status(request_id)
            
            if not status:
                print(f"Request {request_id} not found")
                return
            
            print(f"\nRequest {request_id}:")
            print(f"Type: {status['decision_type']}")
            print(f"Model: {status['model_id']}")
            print(f"Summary: {status['summary']}")
            print(f"Status: {status['status']}")
            print(f"Approvals: {status['current_approvals']}/{status['required_approvals']}")
            
            if status['approvals']:
                print("\nApprovals:")
                for approval in status['approvals']:
                    print(f"  - {approval['approver_id']}: {approval['comment']}")
            
            if status['rejections']:
                print("\nRejections:")
                for rejection in status['rejections']:
                    print(f"  - {rejection['approver_id']}: {rejection['reason']}")
    
    return ApprovalCLI(controller)
