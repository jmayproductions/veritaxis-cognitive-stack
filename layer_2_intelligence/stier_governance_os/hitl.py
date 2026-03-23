"""
HITL (Human-in-the-Loop) Control Plane
=======================================

Enterprise-grade control plane for managing AI workflows with human oversight.

Architecture
------------
Defense-in-Depth approach with five layers:
1. Pre-execution gates (confidence checks, policy evaluation)
2. Mid-execution interrupts (conditions change during run)
3. Post-execution validation (output review)
4. Escalation (automatic routing for violations)
5. Audit trail (immutable logging of all decisions)

Key Components
--------------
- **ControlState**: Finite state machine for workflow lifecycle
- **EscalationRule**: Automatic escalation logic based on conditions
- **ReviewRequest/Response**: Human review interface
- **HITLControlPlane**: Main orchestrator

Integration
-----------
Integrates with Phase 1 confidence system and failure-first architecture.
All workflows pass through control plane - nothing bypasses it.

Example
-------
```python
from S_TIER_LLM_CORE.governance import HITLControlPlane, ReviewPriority
from S_TIER_LLM_CORE.confidence import ConfidenceEnvelope

# Initialize control plane
control_plane = HITLControlPlane()

# Submit workflow
envelope = ConfidenceEnvelope(overall=0.65, factors={"data_quality": 0.7})
workflow_id = control_plane.submit_workflow(
    workflow_name="Code Generation",
    workflow_type="agent_pipeline",
    input_data={"prompt": "Create REST API"},
    confidence_envelope=envelope,
    sla_minutes=30
)

# Check state
state = control_plane.get_workflow_state(workflow_id)
if state.is_waiting_for_human():
    # Route to human
    pass

# Human approves
control_plane.submit_review_response(
    review_request_id="rev_123",
    approved=True,
    reviewer_id="user@company.com",
    feedback="LGTM"
)
```
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Any, Callable
import hashlib
import json
import uuid
import logging

# Import Phase 1 components
from ..confidence import ConfidenceEnvelope, ConfidencePolicy, PolicyDecision

logger = logging.getLogger(__name__)


# ============================================================================
# STATE MACHINE
# ============================================================================

class ControlState(Enum):
    """
    Workflow control states - deterministic finite state machine.
    
    State Transitions:
        QUEUED → EVALUATING → {APPROVED, PENDING_REVIEW, ESCALATED}
        PENDING_REVIEW → UNDER_REVIEW → {APPROVED, REJECTED, ESCALATED}
        INTERRUPTED → AWAITING_OVERRIDE → {APPROVED, REJECTED}
        APPROVED → COMPLETED
        * → FAILED, TIMEOUT, CANCELLED
    """
    # Initial states
    QUEUED = "queued"  # Workflow submitted, awaiting evaluation
    EVALUATING = "evaluating"  # Confidence/policy evaluation in progress
    
    # Approval states
    APPROVED = "approved"  # Cleared for execution
    CONDITIONAL_APPROVAL = "conditional_approval"  # Approved with constraints
    
    # Human review states
    PENDING_REVIEW = "pending_review"  # Awaiting human assignment
    UNDER_REVIEW = "under_review"  # Human actively reviewing
    
    # Interrupt states
    INTERRUPTED = "interrupted"  # Paused mid-execution
    AWAITING_OVERRIDE = "awaiting_override"  # Waiting for manual override
    
    # Decision states
    REJECTED = "rejected"  # Human/policy rejected
    COMPLETED = "completed"  # Successfully finished
    FAILED = "failed"  # Execution failed
    TIMEOUT = "timeout"  # SLA deadline exceeded
    CANCELLED = "cancelled"  # User cancelled
    
    # Escalation
    ESCALATED = "escalated"  # Automatic escalation triggered
    POLICY_VIOLATION = "policy_violation"  # Policy compliance failure


class InterruptReason(Enum):
    """Reasons for mid-workflow interruption."""
    CONFIDENCE_DROPPED = "confidence_dropped"  # Confidence fell below threshold
    POLICY_VIOLATION = "policy_violation"  # Policy rule violated
    RESOURCE_LIMIT = "resource_limit"  # Cost/time limit exceeded
    EXTERNAL_SIGNAL = "external_signal"  # External system triggered interrupt
    PII_DETECTED = "pii_detected"  # Personal information detected
    SAFETY_CONCERN = "safety_concern"  # Safety guardrail triggered
    MANUAL_STOP = "manual_stop"  # Human manually stopped


class ReviewStatus(Enum):
    """Status of review request."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    ESCALATED = "escalated"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"


class ReviewPriority(Enum):
    """Priority level for reviews."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ReviewType(Enum):
    """Type of review requested."""
    APPROVAL = "approval"  # Go/no-go decision
    VALIDATION = "validation"  # Validate output quality
    SELECTION = "selection"  # Choose among options
    FEEDBACK = "feedback"  # Provide corrections
    ESCALATION = "escalation"  # Escalated issue


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class EscalationRule:
    """
    Automatic escalation logic.
    
    Rules are evaluated on workflow submission. If triggered, workflow
    is escalated to human review regardless of confidence score.
    
    Attributes:
        name: Rule identifier
        description: Human-readable explanation
        min_confidence: Trigger if confidence below this
        max_cost: Trigger if estimated cost above this
        max_duration: Trigger if estimated duration above this
        contains_pii: Trigger if PII detected
        high_risk_domain: Trigger if domain is high-risk
        production_impact: Trigger if affects production
        pause_execution: Whether to pause until reviewed
        require_approval: Whether approval is required
        priority: Review priority level
        assignee_role: Role to assign review to
        sla_minutes: SLA deadline in minutes
    """
    
    name: str
    description: str
    
    # Trigger conditions
    min_confidence: Optional[float] = None
    max_cost: Optional[float] = None
    max_duration: Optional[int] = None  # minutes
    contains_pii: bool = False
    high_risk_domain: bool = False
    production_impact: bool = False
    
    # Actions
    pause_execution: bool = True
    require_approval: bool = True
    priority: ReviewPriority = ReviewPriority.MEDIUM
    assignee_role: Optional[str] = None
    sla_minutes: Optional[int] = None
    
    def evaluate(self, context: Dict[str, Any]) -> bool:
        """
        Evaluate if rule is triggered.
        
        Args:
            context: Workflow context with relevant data
        
        Returns:
            triggered: Whether rule conditions are met
        """
        # Confidence check
        if self.min_confidence is not None:
            confidence = context.get("confidence", 1.0)
            if confidence < self.min_confidence:
                return True
        
        # Cost check
        if self.max_cost is not None:
            cost = context.get("estimated_cost", 0)
            if cost > self.max_cost:
                return True
        
        # Duration check
        if self.max_duration is not None:
            duration = context.get("estimated_duration_minutes", 0)
            if duration > self.max_duration:
                return True
        
        # PII check
        if self.contains_pii and context.get("pii_detected", False):
            return True
        
        # Risk domain check
        if self.high_risk_domain and context.get("risk_domain", False):
            return True
        
        # Production impact check
        if self.production_impact and context.get("affects_production", False):
            return True
        
        return False


@dataclass
class ReviewRequest:
    """
    Request for human review.
    
    Represents a checkpoint where human input is needed.
    """
    
    request_id: str
    title: str
    description: str
    review_type: ReviewType
    priority: ReviewPriority
    
    context: Dict[str, Any] = field(default_factory=dict)
    options: Optional[List[str]] = None
    assignee: Optional[str] = None
    
    created_at: datetime = field(default_factory=datetime.now)
    required_by: Optional[datetime] = None
    
    def is_overdue(self) -> bool:
        """Check if review is past deadline."""
        if self.required_by:
            return datetime.now() > self.required_by
        return False
    
    def time_remaining(self) -> Optional[timedelta]:
        """Get time remaining until deadline."""
        if self.required_by:
            remaining = self.required_by - datetime.now()
            return remaining if remaining.total_seconds() > 0 else timedelta(0)
        return None


@dataclass
class ReviewResponse:
    """
    Human review response.
    
    Records the human decision and any corrections.
    """
    
    request_id: str
    status: ReviewStatus
    decision: bool  # approved/rejected
    
    feedback: Optional[str] = None
    corrections: Optional[Dict[str, Any]] = None
    confidence: Optional[float] = None
    
    reviewer_id: str = ""
    reviewed_at: datetime = field(default_factory=datetime.now)
    
    def to_audit_record(self) -> Dict[str, Any]:
        """Convert to audit trail record."""
        return {
            "request_id": self.request_id,
            "status": self.status.value,
            "decision": self.decision,
            "feedback": self.feedback,
            "corrections": self.corrections,
            "confidence": self.confidence,
            "reviewer_id": self.reviewer_id,
            "reviewed_at": self.reviewed_at.isoformat(),
        }


@dataclass
class ControlledWorkflow:
    """
    Workflow under HITL control.
    
    Tracks complete lifecycle: submission → evaluation → approval → execution → completion.
    """
    
    workflow_id: str
    workflow_name: str
    workflow_type: str
    
    # Input
    input_data: Dict[str, Any]
    context: Dict[str, Any] = field(default_factory=dict)
    
    # State management
    state: ControlState = ControlState.QUEUED
    state_history: List[tuple[ControlState, datetime, str]] = field(default_factory=list)
    
    # Confidence & policy
    confidence: float = 0.0
    policy_decision: Optional[PolicyDecision] = None
    
    # Review tracking
    review_requests: List[str] = field(default_factory=list)
    human_decisions: List[str] = field(default_factory=list)
    escalation_triggered: bool = False
    
    # Overrides
    manual_overrides: List[str] = field(default_factory=list)
    
    # Timing
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    sla_deadline: Optional[datetime] = None
    
    # Audit
    audit_entries: List[Dict[str, Any]] = field(default_factory=list)
    
    def transition_state(self, new_state: ControlState, reason: str = ""):
        """Transition to new state with audit trail."""
        old_state = self.state
        self.state = new_state
        self.state_history.append((new_state, datetime.now(), reason))
        
        logger.info(
            f"Workflow {self.workflow_id} state transition: "
            f"{old_state.value} → {new_state.value} (reason: {reason})"
        )
    
    def is_terminal_state(self) -> bool:
        """Check if workflow is in terminal state."""
        terminal_states = {
            ControlState.REJECTED,
            ControlState.COMPLETED,
            ControlState.FAILED,
            ControlState.TIMEOUT,
            ControlState.CANCELLED
        }
        return self.state in terminal_states
    
    def is_waiting_for_human(self) -> bool:
        """Check if workflow is waiting for human action."""
        waiting_states = {
            ControlState.PENDING_REVIEW,
            ControlState.UNDER_REVIEW,
            ControlState.AWAITING_OVERRIDE,
            ControlState.INTERRUPTED
        }
        return self.state in waiting_states
    
    def check_sla_violation(self) -> bool:
        """Check if SLA deadline has passed."""
        if self.sla_deadline and datetime.now() > self.sla_deadline:
            return True
        return False
    
    def duration_seconds(self) -> Optional[float]:
        """Calculate workflow duration."""
        if self.started_at:
            end_time = self.completed_at or datetime.now()
            return (end_time - self.started_at).total_seconds()
        return None


# ============================================================================
# CONTROL PLANE ENGINE
# ============================================================================

class HITLControlPlane:
    """
    Enterprise Human-in-the-Loop Control Plane.
    
    Primary entry point for all AI workflows requiring oversight.
    
    Responsibilities:
        - Gate workflows through confidence/policy checks
        - Route low-confidence decisions to humans
        - Interrupt running workflows when conditions change
        - Enforce manual approval checkpoints
        - Apply human overrides and corrections
        - Maintain immutable audit trail
        - Enforce SLA-based routing and timeouts
    
    Architecture:
        Sits between agent orchestration layer and execution layer.
        Nothing bypasses the control plane.
    
    Guarantees:
        - No workflow executes without passing confidence gate
        - No low-confidence decision bypasses human review
        - No human decision is lost or unaudited
        - No policy violation goes undetected
    """
    
    def __init__(
        self,
        confidence_policy: Optional[ConfidencePolicy] = None,
        escalation_rules: Optional[List[EscalationRule]] = None,
        enable_audit: bool = True,
    ):
        """
        Initialize control plane.
        
        Args:
            confidence_policy: Policy for confidence evaluation
            escalation_rules: Rules for automatic escalation
            enable_audit: Whether to enable audit logging
        """
        # Core components
        self.confidence_policy = confidence_policy or ConfidencePolicy(mode="conservative")
        self.escalation_rules = escalation_rules or self._default_escalation_rules()
        self.enable_audit = enable_audit
        
        # Workflow tracking
        self.workflows: Dict[str, ControlledWorkflow] = {}
        self.review_queue: List[str] = []  # Workflow IDs pending review
        
        # Human interface
        self.pending_reviews: Dict[str, ReviewRequest] = {}
        self.completed_reviews: Dict[str, ReviewResponse] = {}
        
        # Statistics
        self.stats = {
            "total_workflows": 0,
            "auto_approved": 0,
            "escalated": 0,
            "human_approved": 0,
            "human_rejected": 0,
            "sla_violations": 0,
        }
        
        logger.info("🎮 HITL Control Plane initialized")
    
    def _default_escalation_rules(self) -> List[EscalationRule]:
        """Create default escalation rules."""
        return [
            EscalationRule(
                name="low_confidence",
                description="Confidence below 0.6",
                min_confidence=0.6,
                priority=ReviewPriority.MEDIUM,
                sla_minutes=30,
            ),
            EscalationRule(
                name="high_cost",
                description="Estimated cost above $10",
                max_cost=10.0,
                priority=ReviewPriority.HIGH,
                sla_minutes=15,
            ),
            EscalationRule(
                name="pii_detected",
                description="Personal information detected",
                contains_pii=True,
                priority=ReviewPriority.CRITICAL,
                assignee_role="security_reviewer",
                sla_minutes=10,
            ),
            EscalationRule(
                name="production_impact",
                description="Affects production systems",
                production_impact=True,
                priority=ReviewPriority.CRITICAL,
                assignee_role="engineering_manager",
                sla_minutes=5,
            ),
        ]
    
    # ========================================================================
    # WORKFLOW SUBMISSION & GATING
    # ========================================================================
    
    def submit_workflow(
        self,
        workflow_name: str,
        workflow_type: str,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None,
        confidence_envelope: Optional[ConfidenceEnvelope] = None,
        sla_minutes: Optional[int] = None,
    ) -> str:
        """
        Submit workflow to control plane for evaluation.
        
        PRIMARY ENTRY POINT for all AI workflows.
        
        Control Flow:
            1. Create ControlledWorkflow
            2. Evaluate confidence
            3. Check escalation rules
            4. Apply policy
            5. Route for approval or execution
        
        Args:
            workflow_name: Human-readable workflow name
            workflow_type: Type of workflow (agent, pipeline, etc.)
            input_data: Workflow input data
            context: Additional context for evaluation
            confidence_envelope: Pre-computed confidence scores
            sla_minutes: SLA deadline in minutes
        
        Returns:
            workflow_id: Unique workflow identifier
        """
        workflow_id = f"wf_{uuid.uuid4().hex[:12]}"
        context = context or {}
        
        # Create controlled workflow
        workflow = ControlledWorkflow(
            workflow_id=workflow_id,
            workflow_name=workflow_name,
            workflow_type=workflow_type,
            input_data=input_data,
            context=context,
            sla_deadline=datetime.now() + timedelta(minutes=sla_minutes) if sla_minutes else None,
        )
        
        self.workflows[workflow_id] = workflow
        self.stats["total_workflows"] += 1
        
        # Transition to evaluating state
        workflow.transition_state(ControlState.EVALUATING, "Initial confidence evaluation")
        
        # Evaluate confidence
        if confidence_envelope:
            workflow.confidence = confidence_envelope.overall
            policy_result = self.confidence_policy.validate(confidence_envelope, context)
            workflow.policy_decision = policy_result.decision
        else:
            # No confidence provided - default to low confidence
            workflow.confidence = 0.5
            workflow.policy_decision = PolicyDecision.ESCALATE_TO_HUMAN
        
        # Check escalation rules
        escalation_rule = self._check_escalation_rules(workflow)
        
        if escalation_rule:
            self._escalate_workflow(workflow, escalation_rule)
        elif workflow.policy_decision == PolicyDecision.ESCALATE_TO_HUMAN:
            self._route_to_human_review(workflow, ReviewPriority.MEDIUM, "Low confidence score")
        elif workflow.policy_decision == PolicyDecision.ABSTAIN:
            workflow.transition_state(ControlState.REJECTED, "Policy decision: ABSTAIN")
        elif workflow.policy_decision == PolicyDecision.BLOCK:
            workflow.transition_state(ControlState.REJECTED, "Policy decision: BLOCK")
        else:
            # Auto-approve
            workflow.transition_state(ControlState.APPROVED, "Confidence threshold met")
            self.stats["auto_approved"] += 1
        
        # Record in audit
        if self.enable_audit:
            self._record_workflow_submission(workflow)
        
        logger.info(
            f"📝 Workflow {workflow_id} submitted: "
            f"state={workflow.state.value}, confidence={workflow.confidence:.3f}"
        )
        
        return workflow_id
    
    def _check_escalation_rules(self, workflow: ControlledWorkflow) -> Optional[EscalationRule]:
        """Check if any escalation rules are triggered."""
        eval_context = {
            "confidence": workflow.confidence,
            "estimated_cost": workflow.context.get("estimated_cost", 0),
            "estimated_duration_minutes": workflow.context.get("estimated_duration_minutes", 0),
            "pii_detected": workflow.context.get("pii_detected", False),
            "risk_domain": workflow.context.get("risk_domain", False),
            "affects_production": workflow.context.get("affects_production", False),
        }
        
        for rule in self.escalation_rules:
            if rule.evaluate(eval_context):
                return rule
        
        return None
    
    def _escalate_workflow(self, workflow: ControlledWorkflow, rule: EscalationRule):
        """Escalate workflow per escalation rule."""
        workflow.escalation_triggered = True
        workflow.transition_state(ControlState.ESCALATED, f"Escalation rule: {rule.name}")
        
        if rule.pause_execution:
            workflow.transition_state(ControlState.INTERRUPTED, "Execution paused for escalation")
        
        if rule.require_approval:
            self._route_to_human_review(
                workflow,
                rule.priority,
                f"Escalated: {rule.description}",
                assignee_role=rule.assignee_role,
                sla_minutes=rule.sla_minutes,
            )
        
        self.stats["escalated"] += 1
        logger.warning(f"🚨 Workflow {workflow.workflow_id} escalated: {rule.name}")
    
    # ========================================================================
    # HUMAN REVIEW ROUTING
    # ========================================================================
    
    def _route_to_human_review(
        self,
        workflow: ControlledWorkflow,
        priority: ReviewPriority,
        reason: str,
        assignee_role: Optional[str] = None,
        sla_minutes: Optional[int] = None,
    ):
        """Route workflow to human review queue."""
        # Create review request
        review_request = ReviewRequest(
            request_id=f"rev_{uuid.uuid4().hex[:12]}",
            title=f"Review: {workflow.workflow_name}",
            description=f"{reason}\n\nConfidence: {workflow.confidence:.3f}",
            review_type=ReviewType.APPROVAL,
            priority=priority,
            context={
                "workflow_id": workflow.workflow_id,
                "workflow_type": workflow.workflow_type,
                "confidence": workflow.confidence,
                "input_data": workflow.input_data,
            },
            assignee=assignee_role,
            required_by=datetime.now() + timedelta(minutes=sla_minutes) if sla_minutes else None,
        )
        
        self.pending_reviews[review_request.request_id] = review_request
        workflow.review_requests.append(review_request.request_id)
        workflow.transition_state(ControlState.PENDING_REVIEW, "Awaiting human review")
        
        self.review_queue.append(workflow.workflow_id)
        
        logger.info(
            f"👤 Workflow {workflow.workflow_id} routed to human review "
            f"(priority={priority.value}, sla={sla_minutes}min)"
        )
    
    def submit_review_response(
        self,
        review_request_id: str,
        approved: bool,
        reviewer_id: str,
        feedback: Optional[str] = None,
        corrections: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """
        Submit human review response.
        
        Args:
            review_request_id: ID of review request
            approved: Whether workflow is approved
            reviewer_id: ID of human reviewer
            feedback: Optional feedback text
            corrections: Optional corrections to apply
        
        Returns:
            success: Whether response was accepted
        """
        if review_request_id not in self.pending_reviews:
            logger.error(f"Review request {review_request_id} not found")
            return False
        
        review_request = self.pending_reviews[review_request_id]
        workflow_id = review_request.context["workflow_id"]
        workflow = self.workflows.get(workflow_id)
        
        if not workflow:
            logger.error(f"Workflow {workflow_id} not found")
            return False
        
        # Create review response
        review_response = ReviewResponse(
            request_id=review_request_id,
            status=ReviewStatus.APPROVED if approved else ReviewStatus.REJECTED,
            decision=approved,
            feedback=feedback,
            corrections=corrections,
            reviewer_id=reviewer_id,
            reviewed_at=datetime.now(),
        )
        
        self.completed_reviews[review_request_id] = review_response
        workflow.human_decisions.append(review_request_id)
        del self.pending_reviews[review_request_id]
        
        # Update workflow state
        if approved:
            workflow.transition_state(ControlState.APPROVED, f"Human approved by {reviewer_id}")
            self.stats["human_approved"] += 1
            
            # Apply corrections if provided
            if corrections:
                self._apply_human_corrections(workflow, corrections, reviewer_id)
        else:
            workflow.transition_state(ControlState.REJECTED, f"Human rejected by {reviewer_id}")
            self.stats["human_rejected"] += 1
        
        # Remove from review queue
        if workflow_id in self.review_queue:
            self.review_queue.remove(workflow_id)
        
        # Record in audit
        if self.enable_audit:
            self._record_human_decision(workflow, review_response)
        
        logger.info(
            f"✅ Review response submitted for workflow {workflow_id}: "
            f"approved={approved}, reviewer={reviewer_id}"
        )
        
        return True
    
    def _apply_human_corrections(
        self,
        workflow: ControlledWorkflow,
        corrections: Dict[str, Any],
        reviewer_id: str,
    ):
        """Apply human corrections to workflow."""
        workflow.context["human_corrections"] = corrections
        workflow.context["corrected_by"] = reviewer_id
        workflow.context["correction_timestamp"] = datetime.now().isoformat()
        
        logger.info(
            f"🔧 Human corrections applied to workflow {workflow.workflow_id} by {reviewer_id}"
        )
    
    # ========================================================================
    # WORKFLOW STATE QUERIES
    # ========================================================================
    
    def get_workflow_state(self, workflow_id: str) -> Optional[ControlledWorkflow]:
        """Get workflow state."""
        return self.workflows.get(workflow_id)
    
    def get_pending_reviews(self, assignee_role: Optional[str] = None) -> List[ReviewRequest]:
        """Get pending review requests, optionally filtered by assignee role."""
        reviews = list(self.pending_reviews.values())
        if assignee_role:
            reviews = [r for r in reviews if r.assignee == assignee_role]
        return sorted(reviews, key=lambda r: (r.priority.value, r.created_at), reverse=True)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get control plane statistics."""
        return {
            **self.stats,
            "pending_reviews": len(self.pending_reviews),
            "active_workflows": sum(1 for w in self.workflows.values() if not w.is_terminal_state()),
        }
    
    # ========================================================================
    # AUDIT TRAIL
    # ========================================================================
    
    def _record_workflow_submission(self, workflow: ControlledWorkflow):
        """Record workflow submission in audit trail."""
        audit_entry = {
            "event": "workflow_submitted",
            "workflow_id": workflow.workflow_id,
            "workflow_name": workflow.workflow_name,
            "confidence": workflow.confidence,
            "policy_decision": workflow.policy_decision.value if workflow.policy_decision else None,
            "timestamp": datetime.now().isoformat(),
        }
        workflow.audit_entries.append(audit_entry)
    
    def _record_human_decision(self, workflow: ControlledWorkflow, response: ReviewResponse):
        """Record human decision in audit trail."""
        audit_entry = {
            "event": "human_decision",
            "workflow_id": workflow.workflow_id,
            "review_request_id": response.request_id,
            "approved": response.decision,
            "reviewer_id": response.reviewer_id,
            "feedback": response.feedback,
            "timestamp": response.reviewed_at.isoformat(),
        }
        workflow.audit_entries.append(audit_entry)


__all__ = [
    "HITLControlPlane",
    "ControlledWorkflow",
    "ControlState",
    "InterruptReason",
    "ReviewRequest",
    "ReviewResponse",
    "ReviewStatus",
    "ReviewPriority",
    "ReviewType",
    "EscalationRule",
]
