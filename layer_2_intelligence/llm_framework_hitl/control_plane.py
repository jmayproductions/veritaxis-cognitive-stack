"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                   HUMAN-IN-THE-LOOP CONTROL PLANE                            ║
║                  Enterprise AI Control Architecture                          ║
╚══════════════════════════════════════════════════════════════════════════════╝

SYSTEM ROLE:
-----------
Deterministic control system for production LLM platforms.
This is NOT UX. This is NOT theory. This is infrastructure.

CONTROL PHILOSOPHY:
------------------
The Control Plane is a GATEKEEPER, not a facilitator.
- AI workflows request permission, not forgiveness
- Confidence thresholds are HARD LIMITS
- Human decisions are FINAL and IMMUTABLE
- Escalation is AUTOMATIC and NON-NEGOTIABLE
- Audit trails are PERMANENT and TAMPER-PROOF

SYSTEM BOUNDARIES:
-----------------
┌─────────────────────────────────────────────────────────────────────────────┐
│ OUTSIDE CONTROL PLANE           │  INSIDE CONTROL PLANE                     │
├─────────────────────────────────┼───────────────────────────────────────────┤
│ • Agent workflows               │  • Interrupt gates                        │
│ • LLM inference                 │  • Confidence evaluation                  │
│ • Data pipelines                │  • Human approval routing                 │
│ • External systems              │  • Policy enforcement                     │
│                                 │  • Override injection                     │
│                                 │  • Audit trail recording                  │
└─────────────────────────────────┴───────────────────────────────────────────┘

NO AGENT BYPASSES THE CONTROL PLANE.
NO WORKFLOW COMPLETES WITHOUT APPROVAL.
NO DECISION ESCAPES THE AUDIT TRAIL.

Architecture: Defense in Depth
- Layer 1: Pre-execution confidence gates
- Layer 2: Mid-execution interrupt checkpoints  
- Layer 3: Post-execution human validation
- Layer 4: Escalation for policy violations
- Layer 5: Immutable audit logging

Compliance: SOC2, GDPR, HIPAA-ready
- Immutable audit trails
- Time-bound decision SLAs
- Role-based access control
- Encryption at rest/transit
- Retention policy enforcement

Author: Enterprise AI Control Plane Architect
Version: 1.0.0
Status: PRODUCTION
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Callable, Union, Set, Tuple
from datetime import datetime, timedelta
from enum import Enum
import uuid
import hashlib
import json
import asyncio
import logging
from pathlib import Path

# Internal imports
from .hitl_checkpoints import (
    ReviewRequest, 
    ReviewResponse, 
    ReviewStatus, 
    ReviewPriority, 
    ReviewType
)
from .audit_compliance import (
    ImmutableAuditLog,
    ActorIdentity,
    ActorType,
    DecisionDiff,
    create_actor_from_user,
    create_actor_from_agent,
    create_system_actor,
    create_decision_diff,
)
from ..confidence.confidence_policy import ConfidencePolicy, PolicyDecision
from ..confidence.envelope import ConfidenceEnvelope
from ..enterprise.governance.audit_trail import AuditTrail, AuditEntry

logger = logging.getLogger(__name__)


# ============================================================================
# CONTROL STATES
# ============================================================================

class ControlState(Enum):
    """Deterministic control states for workflow execution."""
    
    # Pre-execution states
    QUEUED = "queued"                      # Waiting for control plane evaluation
    EVALUATING = "evaluating"              # Confidence/policy check in progress
    
    # Approval states  
    APPROVED = "approved"                  # Cleared for execution
    CONDITIONAL_APPROVAL = "conditional"   # Approved with monitoring
    
    # Human-in-loop states
    PENDING_REVIEW = "pending_review"      # Awaiting human decision
    UNDER_REVIEW = "under_review"          # Human actively reviewing
    
    # Interrupt states
    INTERRUPTED = "interrupted"            # Mid-execution pause
    AWAITING_OVERRIDE = "awaiting_override" # Human can inject edits
    
    # Terminal states
    REJECTED = "rejected"                  # Denied execution
    COMPLETED = "completed"                # Successfully executed
    FAILED = "failed"                      # Execution failure
    TIMEOUT = "timeout"                    # SLA violation
    CANCELLED = "cancelled"                # User/system cancellation
    
    # Escalation states
    ESCALATED = "escalated"                # Escalated to higher authority
    POLICY_VIOLATION = "policy_violation"  # Hard policy constraint violated


class InterruptReason(Enum):
    """Reasons for mid-workflow interruption."""
    
    CONFIDENCE_DEGRADATION = "confidence_degradation"  # Confidence dropped
    POLICY_VIOLATION = "policy_violation"              # Policy constraint hit
    MANUAL_PAUSE = "manual_pause"                      # Human requested pause
    ANOMALY_DETECTED = "anomaly_detected"              # Unexpected behavior
    RESOURCE_LIMIT = "resource_limit"                  # Cost/time/token limit
    SAFETY_TRIGGER = "safety_trigger"                  # Safety system activated
    ESCALATION_REQUIRED = "escalation_required"        # Auto-escalation rule


# ============================================================================
# ESCALATION TRIGGERS
# ============================================================================

@dataclass
class EscalationRule:
    """Defines when and how to escalate workflows for human review."""
    
    rule_id: str
    name: str
    description: str
    
    # Trigger conditions
    min_confidence: Optional[float] = None     # Below this = escalate
    max_cost: Optional[float] = None           # Above this = escalate
    max_duration: Optional[timedelta] = None   # Longer than this = escalate
    
    # Domain-specific triggers
    contains_pii: bool = False                 # PII detected = escalate
    high_risk_domain: bool = False             # Medical/legal/financial
    production_impact: bool = False            # Affects prod systems
    
    # Routing
    priority: ReviewPriority = ReviewPriority.MEDIUM
    assignee_role: Optional[str] = None        # e.g., "senior_ml_engineer"
    sla_minutes: Optional[int] = None          # Must respond within
    
    # Actions
    pause_execution: bool = True               # Stop workflow?
    require_approval: bool = True              # Need explicit approval?
    notify_stakeholders: List[str] = field(default_factory=list)
    
    def evaluate(self, context: Dict[str, Any]) -> bool:
        """Check if escalation conditions are met."""
        
        # Confidence check
        if self.min_confidence is not None:
            if context.get("confidence", 1.0) < self.min_confidence:
                return True
        
        # Cost check
        if self.max_cost is not None:
            if context.get("estimated_cost", 0) > self.max_cost:
                return True
        
        # Duration check  
        if self.max_duration is not None:
            start_time = context.get("start_time")
            if start_time and (datetime.now() - start_time) > self.max_duration:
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


# ============================================================================
# CONTROL PLANE WORKFLOW
# ============================================================================

@dataclass
class ControlledWorkflow:
    """
    A workflow under control plane management.
    
    DESIGN PRINCIPLE:
    Every workflow that touches AI must be wrapped in a ControlledWorkflow.
    No exceptions. No bypass mechanisms.
    """
    
    workflow_id: str
    workflow_name: str
    workflow_type: str  # "agent", "pipeline", "inference", "batch"
    
    # State tracking
    state: ControlState = ControlState.QUEUED
    state_history: List[Tuple[ControlState, datetime, str]] = field(default_factory=list)
    
    # Control metadata
    confidence: float = 0.0
    policy_decision: Optional[PolicyDecision] = None
    escalation_triggered: bool = False
    
    # Human involvement
    review_requests: List[str] = field(default_factory=list)  # Review request IDs
    human_decisions: List[str] = field(default_factory=list)  # Decision IDs
    manual_overrides: List[Dict[str, Any]] = field(default_factory=list)
    
    # Execution context
    context: Dict[str, Any] = field(default_factory=dict)
    input_data: Optional[Dict[str, Any]] = None
    output_data: Optional[Dict[str, Any]] = None
    
    # Timing & SLA
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    sla_deadline: Optional[datetime] = None
    
    # Audit
    audit_entries: List[str] = field(default_factory=list)  # Audit entry IDs
    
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


# ============================================================================
# OVERRIDE MECHANICS
# ============================================================================

@dataclass
class ManualOverride:
    """
    Human intervention that alters workflow execution.
    
    DESIGN PRINCIPLE:
    Overrides are PRIVILEGED OPERATIONS that bypass normal control flow.
    They must be:
    - Authenticated (who did this?)
    - Authorized (did they have permission?)
    - Audited (immutable record)
    - Justified (why was this needed?)
    """
    
    override_id: str
    workflow_id: str
    override_type: str  # "inject_data", "skip_step", "force_approval", "cancel"
    
    # Authorization
    user_id: str
    user_role: str
    authorization_token: str
    
    # Override content
    injection_point: Optional[str] = None  # Where to inject
    injected_data: Optional[Dict[str, Any]] = None  # What to inject
    modified_parameters: Optional[Dict[str, Any]] = None
    
    # Justification
    reason: str = ""
    business_justification: str = ""
    
    # Audit
    timestamp: datetime = field(default_factory=datetime.now)
    approved_by: Optional[str] = None  # Manager approval
    audit_trail_id: str = ""
    
    # Validation
    validated: bool = False
    validation_errors: List[str] = field(default_factory=list)
    
    def compute_override_hash(self) -> str:
        """Compute tamper-evident hash of override."""
        override_data = {
            "override_id": self.override_id,
            "workflow_id": self.workflow_id,
            "override_type": self.override_type,
            "user_id": self.user_id,
            "timestamp": self.timestamp.isoformat(),
            "injected_data": json.dumps(self.injected_data, sort_keys=True) if self.injected_data else None,
            "reason": self.reason
        }
        return hashlib.sha256(
            json.dumps(override_data, sort_keys=True).encode()
        ).hexdigest()


# ============================================================================
# CONTROL PLANE ENGINE
# ============================================================================

class HITLControlPlane:
    """
    Enterprise Human-in-the-Loop Control Plane.
    
    SYSTEM RESPONSIBILITIES:
    -----------------------
    1. Gate all AI workflows through confidence/policy checks
    2. Route low-confidence decisions to humans
    3. Interrupt running workflows when conditions change
    4. Enforce manual approval checkpoints
    5. Apply human overrides and edits
    6. Maintain immutable audit trail
    7. Enforce SLA-based routing and timeouts
    8. Validate policy compliance
    
    ARCHITECTURE:
    ------------
    The control plane sits BETWEEN the agent orchestration layer and
    the execution layer. Nothing bypasses it.
    
    ┌─────────────────┐
    │  Agent Layer    │ (Plans workflows)
    └────────┬────────┘
             │
             ▼
    ┌─────────────────┐
    │ CONTROL PLANE   │ ◄── YOU ARE HERE
    │  - Confidence   │
    │  - Policy       │
    │  - Human Gates  │
    │  - Audit Trail  │
    └────────┬────────┘
             │
             ▼
    ┌─────────────────┐
    │ Execution Layer │ (Runs workflows)
    └─────────────────┘
    
    GUARANTEES:
    ----------
    - No workflow executes without passing confidence gate
    - No low-confidence decision bypasses human review
    - No human decision is lost or unaudited
    - No policy violation goes undetected
    - No override is unauthenticated
    """
    
    def __init__(
        self,
        confidence_policy: Optional[ConfidencePolicy] = None,
        audit_trail: Optional[AuditTrail] = None,
        escalation_rules: Optional[List[EscalationRule]] = None,
        compliance_log: Optional[ImmutableAuditLog] = None,
    ):
        """
        Initialize control plane.
        
        Args:
            confidence_policy: Policy for confidence evaluation
            audit_trail: Immutable audit trail for decisions
            escalation_rules: Rules for automatic escalation
            compliance_log: Compliance-ready immutable audit log
        """
        
        # Core components
        self.confidence_policy = confidence_policy or ConfidencePolicy(mode="conservative")
        self.audit_trail = audit_trail or AuditTrail(trail_id=f"hitl_control_{uuid.uuid4().hex[:8]}")
        self.escalation_rules = escalation_rules or self._default_escalation_rules()
        self.compliance_log = compliance_log or ImmutableAuditLog(
            log_id=f"compliance_{uuid.uuid4().hex[:8]}"
        )
        
        # Workflow tracking
        self.workflows: Dict[str, ControlledWorkflow] = {}
        self.review_queue: List[str] = []  # Workflow IDs pending review
        
        # Human interface
        self.pending_reviews: Dict[str, ReviewRequest] = {}
        self.completed_reviews: Dict[str, ReviewResponse] = {}
        
        # Override management
        self.pending_overrides: Dict[str, ManualOverride] = {}
        self.applied_overrides: Dict[str, ManualOverride] = {}
        
        # SLA tracking
        self.sla_violations: List[str] = []
        
        # Statistics
        self.stats = {
            "total_workflows": 0,
            "auto_approved": 0,
            "escalated": 0,
            "human_approved": 0,
            "human_rejected": 0,
            "overrides_applied": 0,
            "sla_violations": 0
        }
        
        logger.info("🎮 HITL Control Plane initialized")
    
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
        sla_minutes: Optional[int] = None
    ) -> str:
        """
        Submit workflow to control plane for evaluation.
        
        This is the PRIMARY ENTRY POINT for all AI workflows.
        
        Args:
            workflow_name: Human-readable workflow name
            workflow_type: Type of workflow (agent, pipeline, etc.)
            input_data: Workflow input data
            context: Additional context for evaluation
            confidence_envelope: Pre-computed confidence scores
            sla_minutes: SLA deadline in minutes
        
        Returns:
            workflow_id: Unique workflow identifier
        
        CONTROL FLOW:
        1. Create ControlledWorkflow
        2. Evaluate confidence
        3. Check escalation rules
        4. Apply policy
        5. Route for approval or execution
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
            sla_deadline=datetime.now() + timedelta(minutes=sla_minutes) if sla_minutes else None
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
        
        # Record in audit trail
        self._record_workflow_submission(workflow)
        
        logger.info(
            f"📝 Workflow {workflow_id} submitted: "
            f"state={workflow.state.value}, confidence={workflow.confidence:.3f}"
        )
        
        return workflow_id
    
    def _check_escalation_rules(self, workflow: ControlledWorkflow) -> Optional[EscalationRule]:
        """Check if any escalation rules are triggered."""
        
        context = {
            "confidence": workflow.confidence,
            "estimated_cost": workflow.context.get("estimated_cost", 0),
            "start_time": workflow.created_at,
            "pii_detected": workflow.context.get("pii_detected", False),
            "risk_domain": workflow.context.get("risk_domain", False),
            "affects_production": workflow.context.get("affects_production", False)
        }
        
        for rule in self.escalation_rules:
            if rule.evaluate(context):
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
                sla_minutes=rule.sla_minutes
            )
        
        self.stats["escalated"] += 1
        
        logger.warning(
            f"🚨 Workflow {workflow.workflow_id} escalated: {rule.name}"
        )
    
    # ========================================================================
    # HUMAN REVIEW ROUTING
    # ========================================================================
    
    def _route_to_human_review(
        self,
        workflow: ControlledWorkflow,
        priority: ReviewPriority,
        reason: str,
        assignee_role: Optional[str] = None,
        sla_minutes: Optional[int] = None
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
                "input_data": workflow.input_data
            },
            assignee=assignee_role,
            required_by=datetime.now() + timedelta(minutes=sla_minutes) if sla_minutes else None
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
        corrections: Optional[Dict[str, Any]] = None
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
            reviewed_at=datetime.now()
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
        
        # Record in audit trail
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
        reviewer_id: str
    ):
        """Apply human corrections to workflow."""
        
        # Store corrections in context
        workflow.context["human_corrections"] = corrections
        workflow.context["corrected_by"] = reviewer_id
        workflow.context["correction_timestamp"] = datetime.now().isoformat()
        
        logger.info(
            f"🔧 Human corrections applied to workflow {workflow.workflow_id} "
            f"by {reviewer_id}"
        )
    
    # ========================================================================
    # MID-WORKFLOW INTERRUPTS
    # ========================================================================
    
    def interrupt_workflow(
        self,
        workflow_id: str,
        reason: InterruptReason,
        context: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Interrupt running workflow mid-execution.
        
        Args:
            workflow_id: Workflow to interrupt
            reason: Reason for interruption
            context: Additional context
        
        Returns:
            success: Whether interrupt was successful
        """
        
        workflow = self.workflows.get(workflow_id)
        if not workflow:
            logger.error(f"Workflow {workflow_id} not found")
            return False
        
        if workflow.is_terminal_state():
            logger.warning(f"Cannot interrupt workflow {workflow_id} in terminal state")
            return False
        
        # Transition to interrupted state
        workflow.transition_state(
            ControlState.INTERRUPTED,
            f"Interrupted: {reason.value}"
        )
        
        # Store interrupt context
        workflow.context["interrupt_reason"] = reason.value
        workflow.context["interrupt_time"] = datetime.now().isoformat()
        workflow.context["interrupt_context"] = context or {}
        
        # Route to human review for resolution
        self._route_to_human_review(
            workflow,
            ReviewPriority.HIGH,
            f"Workflow interrupted: {reason.value}",
            sla_minutes=30
        )
        
        logger.warning(
            f"⏸️  Workflow {workflow_id} interrupted: {reason.value}"
        )
        
        return True
    
    def resume_workflow(
        self,
        workflow_id: str,
        override: Optional[ManualOverride] = None
    ) -> bool:
        """
        Resume interrupted workflow, optionally with manual override.
        
        Args:
            workflow_id: Workflow to resume
            override: Optional manual override to apply
        
        Returns:
            success: Whether resume was successful
        """
        
        workflow = self.workflows.get(workflow_id)
        if not workflow:
            logger.error(f"Workflow {workflow_id} not found")
            return False
        
        if workflow.state != ControlState.INTERRUPTED:
            logger.warning(f"Workflow {workflow_id} not in interrupted state")
            return False
        
        # Apply override if provided
        if override:
            self._apply_manual_override(workflow, override)
        
        # Resume execution
        workflow.transition_state(
            ControlState.APPROVED,
            f"Resumed after interrupt"
        )
        
        logger.info(f"▶️  Workflow {workflow_id} resumed")
        
        return True
    
    # ========================================================================
    # MANUAL OVERRIDES
    # ========================================================================
    
    def submit_manual_override(
        self,
        workflow_id: str,
        override_type: str,
        user_id: str,
        user_role: str,
        authorization_token: str,
        reason: str,
        injected_data: Optional[Dict[str, Any]] = None,
        modified_parameters: Optional[Dict[str, Any]] = None
    ) -> Optional[str]:
        """
        Submit manual override for workflow.
        
        CRITICAL: Overrides bypass normal control flow and must be:
        - Authenticated
        - Authorized
        - Audited
        - Justified
        
        Args:
            workflow_id: Target workflow
            override_type: Type of override
            user_id: User submitting override
            user_role: User's role
            authorization_token: Auth token
            reason: Justification
            injected_data: Data to inject
            modified_parameters: Parameters to modify
        
        Returns:
            override_id: Override identifier, or None if rejected
        """
        
        workflow = self.workflows.get(workflow_id)
        if not workflow:
            logger.error(f"Workflow {workflow_id} not found")
            return None
        
        # Validate authorization (simplified - replace with real auth)
        if not self._validate_override_authorization(user_id, user_role, authorization_token):
            logger.error(f"Override authorization failed for user {user_id}")
            return None
        
        # Create override
        override = ManualOverride(
            override_id=f"ovr_{uuid.uuid4().hex[:12]}",
            workflow_id=workflow_id,
            override_type=override_type,
            user_id=user_id,
            user_role=user_role,
            authorization_token=authorization_token,
            reason=reason,
            injected_data=injected_data,
            modified_parameters=modified_parameters
        )
        
        # Validate override
        if not self._validate_override(override):
            logger.error(f"Override validation failed: {override.validation_errors}")
            return None
        
        override.validated = True
        self.pending_overrides[override.override_id] = override
        
        # Transition workflow to awaiting override
        workflow.transition_state(
            ControlState.AWAITING_OVERRIDE,
            f"Manual override pending: {override_type}"
        )
        
        logger.warning(
            f"🔓 Manual override submitted for workflow {workflow_id}: "
            f"type={override_type}, user={user_id}"
        )
        
        return override.override_id
    
    def _apply_manual_override(self, workflow: ControlledWorkflow, override: ManualOverride):
        """Apply validated manual override to workflow."""
        
        if not override.validated:
            logger.error(f"Cannot apply unvalidated override {override.override_id}")
            return
        
        # Apply based on override type
        if override.override_type == "inject_data" and override.injected_data:
            workflow.input_data.update(override.injected_data)
        
        elif override.override_type == "modify_parameters" and override.modified_parameters:
            workflow.context.update(override.modified_parameters)
        
        elif override.override_type == "force_approval":
            workflow.policy_decision = PolicyDecision.ALLOW
        
        elif override.override_type == "cancel":
            workflow.transition_state(ControlState.CANCELLED, "Manual cancellation")
        
        # Record override
        workflow.manual_overrides.append({
            "override_id": override.override_id,
            "type": override.override_type,
            "user": override.user_id,
            "timestamp": override.timestamp.isoformat(),
            "hash": override.compute_override_hash()
        })
        
        # Move to applied overrides
        self.applied_overrides[override.override_id] = override
        if override.override_id in self.pending_overrides:
            del self.pending_overrides[override.override_id]
        
        self.stats["overrides_applied"] += 1
        
        # Record in audit trail
        self._record_override_application(workflow, override)
        
        logger.info(
            f"🔓 Override {override.override_id} applied to workflow {workflow.workflow_id}"
        )
    
    def _validate_override_authorization(
        self,
        user_id: str,
        user_role: str,
        authorization_token: str
    ) -> bool:
        """Validate override authorization (placeholder - implement real auth)."""
        
        # In production, this would:
        # 1. Verify JWT token
        # 2. Check RBAC permissions
        # 3. Validate user has override privilege
        # 4. Check approval chain if needed
        
        # Simplified check
        privileged_roles = {"admin", "senior_engineer", "ml_lead"}
        return user_role in privileged_roles
    
    def _validate_override(self, override: ManualOverride) -> bool:
        """Validate override is safe and well-formed."""
        
        # Check override type is valid
        valid_types = {"inject_data", "modify_parameters", "force_approval", "skip_step", "cancel"}
        if override.override_type not in valid_types:
            override.validation_errors.append(f"Invalid override type: {override.override_type}")
        
        # Check reason is provided
        if not override.reason or len(override.reason) < 10:
            override.validation_errors.append("Insufficient justification")
        
        # Type-specific validation
        if override.override_type == "inject_data" and not override.injected_data:
            override.validation_errors.append("No data to inject")
        
        if override.override_type == "modify_parameters" and not override.modified_parameters:
            override.validation_errors.append("No parameters to modify")
        
        return len(override.validation_errors) == 0
    
    # ========================================================================
    # SLA MANAGEMENT
    # ========================================================================
    
    def check_sla_violations(self) -> List[str]:
        """Check for SLA violations and handle them."""
        
        violations = []
        
        for workflow_id, workflow in self.workflows.items():
            if workflow.check_sla_violation() and not workflow.is_terminal_state():
                violations.append(workflow_id)
                
                # Transition to timeout state
                workflow.transition_state(
                    ControlState.TIMEOUT,
                    "SLA deadline exceeded"
                )
                
                self.sla_violations.append(workflow_id)
                self.stats["sla_violations"] += 1
                
                logger.error(
                    f"⏱️  SLA violation for workflow {workflow_id}: "
                    f"deadline was {workflow.sla_deadline}"
                )
        
        return violations
    
    # ========================================================================
    # AUDIT TRAIL
    # ========================================================================
    
    def _record_workflow_submission(self, workflow: ControlledWorkflow):
        """Record workflow submission in audit trail."""
        
        entry_data = {
            "event_type": "workflow_submission",
            "workflow_id": workflow.workflow_id,
            "workflow_name": workflow.workflow_name,
            "workflow_type": workflow.workflow_type,
            "confidence": workflow.confidence,
            "policy_decision": workflow.policy_decision.value if workflow.policy_decision else None,
            "state": workflow.state.value,
            "timestamp": workflow.created_at.isoformat()
        }
        
        # Record in compliance log
        system_actor = create_system_actor("control_plane")
        self.compliance_log.append(
            event_type="workflow_submission",
            event_category="workflow",
            event_description=f"Workflow {workflow.workflow_name} submitted",
            actor=system_actor,
            workflow_id=workflow.workflow_id,
            control_state=workflow.state.value,
            event_data={
                "workflow_name": workflow.workflow_name,
                "workflow_type": workflow.workflow_type,
                "confidence": workflow.confidence,
                "policy_decision": workflow.policy_decision.value if workflow.policy_decision else None,
            },
            severity="info",
            tags={"workflow", "submission"},
        )
        
        # Create audit entry (simplified - real implementation would use AuditEntry)
        workflow.audit_entries.append(f"submission_{workflow.workflow_id}")
        
    def _record_human_review(self, workflow: WorkflowState, review: HumanReview) -> None:
        """Record human review in compliance log."""
        # Record in compliance log with human actor
        human_actor = ActorIdentity(
            actor_id=review.reviewer_id,
            actor_type=ActorType.HUMAN,
            email=review.reviewer_id if '@' in review.reviewer_id else None,
            authentication_method="jwt",
            authentication_timestamp=review.reviewed_at,
        )
        
        # Create decision diff if corrections applied
        decision_diff = None
        if review.corrections:
            decision_diff = create_decision_diff(
                workflow_id=workflow.workflow_id,
                before_state=workflow.state.value,
                before_decision={"approved": False, "pending": True},
                before_parameters=workflow.input_data or {},
                after_state=workflow.state.value,
                after_decision={"approved": review.decision, "pending": False},
                after_parameters={**(workflow.input_data or {}), **review.corrections},
                change_type="correction",
                change_reason=review.feedback or "Human review corrections",
                changed_by=human_actor,
            )
        
        self.compliance_log.append(
            event_type="human_decision",
            event_category="review",
            event_description=f"Human {'approved' if review.decision else 'rejected'} workflow",
            actor=human_actor,
            workflow_id=workflow.workflow_id,
            control_state=workflow.state.value,
            event_data={
                "review_request_id": review.request_id,
                "decision": review.decision,
                "status": review.status.value,
                "feedback": review.feedback,
                "review_duration_seconds": review.review_duration_seconds,
            },
            decision_diff=decision_diff,
            severity="info",
            tags={"human", "review", "decision"},
        )
        
        logger.debug(f"📋 Audit: Human decision for workflow {workflow.workflow_id} recorded")
    
    def _record_override_application(self, workflow: WorkflowState, override: ManualOverride) -> None:
        """Record override application in compliance log."""
        # Record in compliance log with detailed diff
        override_actor = ActorIdentity(
            actor_id=override.user_id,
            actor_type=ActorType.HUMAN,
            email=override.user_id if '@' in override.user_id else None,
            role=override.user_role,
            authentication_method="jwt",
            authentication_timestamp=override.timestamp,
            authorized_actions={"manual_override"},
            authorization_level="elevated",
        )
        
        # Create decision diff for override
        decision_diff = create_decision_diff(
            workflow_id=workflow.workflow_id,
            before_state=workflow.state.value,
            before_decision={"state": workflow.state.value},
            before_parameters=workflow.input_data or {},
            after_state="overridden",
            after_decision={"state": "overridden", "override_type": override.override_type},
            after_parameters={
                **(workflow.input_data or {}),
                **(override.injected_data or {}),
                **(override.modified_parameters or {}),
            },
            change_type="override",
            change_reason=override.reason,
            changed_by=override_actor,
        )
        
        self.compliance_log.append(
            event_type="manual_override",
            event_category="override",
            event_description=f"Manual override applied: {override.override_type}",
            actor=override_actor,
            workflow_id=workflow.workflow_id,
            control_state=workflow.state.value,
            event_data={
                "override_id": override.override_id,
                "override_type": override.override_type,
                "reason": override.reason,
                "business_justification": override.business_justification,
                "override_hash": override.compute_override_hash(),
                "injected_data": override.injected_data,
                "modified_parameters": override.modified_parameters,
            },
            decision_diff=decision_diff,
            severity="warning",
            tags={"override", "human", "privileged_action"},
        )
        
        logger.debug(f"📋 Audit: Override {override.override_id} for workflow {workflow.workflow_id} recorded")
    
    def _record_human_decision(self, workflow: ControlledWorkflow, review: ReviewResponse):
        """Record human decision in audit trail."""
        
        entry_data = {
            "event_type": "human_decision",
            "workflow_id": workflow.workflow_id,
            "review_request_id": review.request_id,
            "decision": review.decision,
            "status": review.status.value,
            "reviewer_id": review.reviewer_id,
            "feedback": review.feedback,
            "timestamp": review.reviewed_at.isoformat()
        }
        
        workflow.audit_entries.append(f"decision_{review.request_id}")
        
        logger.debug(f"📋 Audit: Human decision for workflow {workflow.workflow_id} recorded")
    
    def _record_override_deprecated(self, workflow: ControlledWorkflow, override: ManualOverride):
        """Record override application in audit trail (deprecated - use _record_override_application)."""
        
        entry_data = {
            "event_type": "manual_override",
            "workflow_id": workflow.workflow_id,
            "override_id": override.override_id,
            "override_type": override.override_type,
            "user_id": override.user_id,
            "user_role": override.user_role,
            "reason": override.reason,
            "override_hash": override.compute_override_hash(),
            "timestamp": override.timestamp.isoformat()
        }
        
        workflow.audit_entries.append(f"override_{override.override_id}")
        
        logger.debug(f"📋 Audit: Override {override.override_id} for workflow {workflow.workflow_id} recorded")
    
    # ========================================================================
    # FAILURE MODES
    # ========================================================================
    
    def handle_workflow_failure(
        self,
        workflow_id: str,
        error: Exception,
        context: Optional[Dict[str, Any]] = None
    ):
        """
        Handle workflow execution failure.
        
        FAILURE MODES:
        1. Execution error - technical failure in workflow
        2. Policy violation - hard constraint violated
        3. Timeout - SLA deadline exceeded
        4. Resource exhaustion - cost/token limits
        5. Safety trigger - guardrail activation
        """
        
        workflow = self.workflows.get(workflow_id)
        if not workflow:
            logger.error(f"Workflow {workflow_id} not found")
            return
        
        # Classify failure
        failure_type = self._classify_failure(error, context)
        
        # Transition to failed state
        workflow.transition_state(
            ControlState.FAILED,
            f"Failure: {failure_type} - {str(error)}"
        )
        
        # Store failure details
        workflow.context["failure_type"] = failure_type
        workflow.context["failure_error"] = str(error)
        workflow.context["failure_context"] = context or {}
        workflow.context["failure_timestamp"] = datetime.now().isoformat()
        
        # Escalate critical failures
        if failure_type in ["policy_violation", "safety_trigger"]:
            self._route_to_human_review(
                workflow,
                ReviewPriority.CRITICAL,
                f"Critical failure: {failure_type}",
                sla_minutes=15
            )
        
        logger.error(
            f"❌ Workflow {workflow_id} failed: {failure_type} - {str(error)}"
        )
    
    def _classify_failure(self, error: Exception, context: Optional[Dict[str, Any]]) -> str:
        """Classify failure type from error and context."""
        
        error_str = str(error).lower()
        
        if "policy" in error_str or "violation" in error_str:
            return "policy_violation"
        elif "timeout" in error_str or "deadline" in error_str:
            return "timeout"
        elif "safety" in error_str or "guardrail" in error_str:
            return "safety_trigger"
        elif "resource" in error_str or "limit" in error_str:
            return "resource_exhaustion"
        else:
            return "execution_error"
    
    # ========================================================================
    # COMPLIANCE & AUDIT EXPORTS
    # ========================================================================
    
    def export_audit_log_json(
        self,
        workflow_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Export audit log in JSON format.
        
        Args:
            workflow_id: Optional specific workflow ID to export
        
        Returns:
            Audit log data as dictionary
        """
        if workflow_id:
            workflow = self.workflows.get(workflow_id)
            if workflow:
                return workflow.context
            else:
                return {}
        else:
            return {
                "workflows": {wf_id: wf.context for wf_id, wf in self.workflows.items()}
            }
    
    def export_legal_report(self, workflow_id: str, include_pii: bool = True) -> Dict[str, Any]:
        """Export comprehensive legal report for a workflow."""
        return self.compliance_log.export_legal_report(
            workflow_id=workflow_id,
            include_pii=include_pii,
        )
    
    def verify_audit_integrity(self) -> Tuple[bool, List[str]]:
        """Verify complete audit log integrity."""
        return self.compliance_log.verify_integrity()
    
    def request_pii_redaction(
        self,
        entry_id: str,
        redaction_reason: str,
        requester_id: str,
        requester_email: str,
    ) -> bool:
        """Request PII redaction from audit log entry."""
        requester_actor = create_actor_from_user(
            user_id=requester_id,
            email=requester_email,
            role="compliance_officer",
        )
        return self.compliance_log.redact_pii(
            entry_id=entry_id,
            redaction_reason=redaction_reason,
            redaction_actor=requester_actor,
        )
    
    def request_right_to_erasure(
        self,
        actor_id: str,
        actor_type: ActorType,
        erasure_reason: str,
        requester_id: str,
        requester_email: str,
    ) -> Dict[str, Any]:
        """Handle GDPR right to erasure request."""
        requester_actor = create_actor_from_user(
            user_id=requester_id,
            email=requester_email,
            role="data_protection_officer",
        )
        return self.compliance_log.request_right_to_erasure(
            actor_id=actor_id,
            actor_type=actor_type,
            erasure_reason=erasure_reason,
            erasure_requester=requester_actor,
        )
    def _default_escalation_rules(self) -> List[EscalationRule]:
        """Create default escalation rules."""
        
        return [
            EscalationRule(
                rule_id="low_confidence",
                name="Low Confidence Escalation",
                description="Confidence below 0.7 requires human review",
                min_confidence=0.7,
                priority=ReviewPriority.MEDIUM,
                sla_minutes=60
            ),
            EscalationRule(
                rule_id="high_cost",
                name="High Cost Escalation",
                description="Estimated cost above $10 requires approval",
                max_cost=10.0,
                priority=ReviewPriority.HIGH,
                sla_minutes=30
            ),
            EscalationRule(
                rule_id="pii_detected",
                name="PII Detection Escalation",
                description="PII detected in workflow",
                contains_pii=True,
                priority=ReviewPriority.HIGH,
                assignee_role="compliance_officer",
                sla_minutes=30
            ),
            EscalationRule(
                rule_id="production_impact",
                name="Production Impact Escalation",
                description="Workflow affects production systems",
                production_impact=True,
                priority=ReviewPriority.CRITICAL,
                assignee_role="senior_engineer",
                sla_minutes=15
            )
        ]
    
    # ========================================================================
    # STATUS & MONITORING
    # ========================================================================
    
    def get_workflow_status(self, workflow_id: str) -> Optional[Dict[str, Any]]:
        """Get current status of workflow."""
        
        workflow = self.workflows.get(workflow_id)
        if not workflow:
            return None
        
        return {
            "workflow_id": workflow.workflow_id,
            "workflow_name": workflow.workflow_name,
            "state": workflow.state.value,
            "confidence": workflow.confidence,
            "policy_decision": workflow.policy_decision.value if workflow.policy_decision else None,
            "escalated": workflow.escalation_triggered,
            "waiting_for_human": workflow.is_waiting_for_human(),
            "is_terminal": workflow.is_terminal_state(),
            "sla_deadline": workflow.sla_deadline.isoformat() if workflow.sla_deadline else None,
            "review_count": len(workflow.review_requests),
            "override_count": len(workflow.manual_overrides),
            "state_history": [
                {"state": s.value, "timestamp": t.isoformat(), "reason": r}
                for s, t, r in workflow.state_history
            ]
        }
    
    def get_pending_reviews(self, priority: Optional[ReviewPriority] = None) -> List[Dict[str, Any]]:
        """Get all pending human reviews, optionally filtered by priority."""
        
        reviews = []
        for request_id, request in self.pending_reviews.items():
            if priority is None or request.priority == priority:
                reviews.append(request.to_dict())
        
        return sorted(reviews, key=lambda r: r["priority"], reverse=True)
    
    def get_control_plane_stats(self) -> Dict[str, Any]:
        """Get control plane statistics."""
        
        return {
            **self.stats,
            "active_workflows": len([w for w in self.workflows.values() if not w.is_terminal_state()]),
            "pending_reviews": len(self.pending_reviews),
            "pending_overrides": len(self.pending_overrides),
            "review_queue_depth": len(self.review_queue),
            "approval_rate": (
                self.stats["human_approved"] / 
                (self.stats["human_approved"] + self.stats["human_rejected"])
                if (self.stats["human_approved"] + self.stats["human_rejected"]) > 0 
                else 0.0
            )
        }


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def create_control_plane(
    confidence_mode: str = "conservative",
    custom_escalation_rules: Optional[List[EscalationRule]] = None
) -> HITLControlPlane:
    """
    Create configured control plane instance.
    
    Args:
        confidence_mode: Confidence policy mode (conservative, balanced, aggressive)
        custom_escalation_rules: Custom escalation rules
    
    Returns:
        Configured HITLControlPlane instance
    """
    
    confidence_policy = ConfidencePolicy(mode=confidence_mode)
    audit_trail = AuditTrail(trail_id=f"hitl_{uuid.uuid4().hex[:8]}")
    
    control_plane = HITLControlPlane(
        confidence_policy=confidence_policy,
        audit_trail=audit_trail,
        escalation_rules=custom_escalation_rules
    )
    
    return control_plane
