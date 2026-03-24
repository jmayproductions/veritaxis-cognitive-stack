"""
Approval Engine - Human Approval Flow Orchestration

This module orchestrates the complete approval workflow from
suggestion to activated version, with full auditability.

APPROVAL PHILOSOPHY:
- Humans approve changes, not outcomes
- Every decision is recorded
- Silence is not consent
- All actions are reversible

Author: ITT++ Deterministic Decision Engine - Governance Layer
Version: 1.0.0
"""

from typing import List, Dict, Set, Optional, Tuple
from datetime import datetime, timedelta

from .approval_models import (
    ApprovalAction,
    ApprovalStatus,
    RiskLevel,
    ReviewerIdentity,
    ReviewerSignature,
    ApprovalRequest,
    ApprovalDecision,
    PolicyChange,
    ApprovalEvent,
    ApprovalPolicy,
    generate_approval_request_id,
    generate_approval_event_id,
    assess_risk_level,
    verify_reviewer_authorization,
)

from .diff_engine import (
    DiffGenerator,
    DiffValidator,
    DiffRenderer,
    ExplainabilityDiff,
)

from .policy_versions import (
    VersionManager,
    VersionValidator,
    PolicyVersion,
)

from .learning_models import (
    LearningSuggestion,
    ApprovalStatus as SuggestionApprovalStatus,
)


# ============================================================================
# APPROVAL REQUEST GENERATOR
# ============================================================================

class ApprovalRequestGenerator:
    """
    Generates approval requests from learning suggestions.
    
    DESIGN PRINCIPLE:
    Requests contain ALL context needed for informed decision.
    """
    
    def __init__(self, policy: ApprovalPolicy):
        self.policy = policy
        self.diff_generator = DiffGenerator()
    
    def generate_request(
        self,
        suggestion: LearningSuggestion,
        all_entities: Optional[List[str]] = None
    ) -> Tuple[ApprovalRequest, ExplainabilityDiff]:
        """
        Generate approval request from suggestion.
        
        Args:
            suggestion: Learning suggestion
            all_entities: All entities in system
        
        Returns:
            (ApprovalRequest, ExplainabilityDiff)
        """
        # Generate diff
        diff = self.diff_generator.generate_suggestion_diff(suggestion, all_entities)
        
        # Assess risk
        risk_level = assess_risk_level(
            change_magnitude=suggestion.change_magnitude,
            affected_entity_count=1,  # Single entity for now
            confidence=suggestion.explainability_score
        )
        
        # Determine priority
        priority = self._compute_priority(suggestion, risk_level)
        
        # Determine expiry
        expires_at = None
        if self.policy.approval_timeout_days > 0:
            expires_at = datetime.utcnow() + timedelta(days=self.policy.approval_timeout_days)
        
        # Create request
        request = ApprovalRequest(
            request_id=generate_approval_request_id(suggestion.suggestion_id, datetime.utcnow()),
            request_timestamp=datetime.utcnow(),
            suggestion_id=suggestion.suggestion_id,
            suggestion_summary=suggestion.justification,
            change_type=suggestion.change_type,
            target_entity_id=suggestion.target_entity_id,
            current_value=suggestion.current_value,
            suggested_value=suggestion.suggested_value,
            risk_level=risk_level,
            risk_explanation=self._explain_risk(risk_level, diff),
            affected_entities=[suggestion.target_entity_id],
            scope_description=f"Affects 1 entity: {suggestion.target_entity_id}",
            supporting_evidence=suggestion.supporting_evidence,
            confidence_score=suggestion.explainability_score,
            priority=priority,
            expires_at=expires_at,
            status=ApprovalStatus.PENDING,
        )
        
        return request, diff
    
    def _compute_priority(self, suggestion: LearningSuggestion, risk_level: RiskLevel) -> float:
        """Compute priority (0.0-1.0)."""
        risk_priorities = {
            RiskLevel.MINIMAL: 0.1,
            RiskLevel.LOW: 0.3,
            RiskLevel.MODERATE: 0.5,
            RiskLevel.HIGH: 0.7,
            RiskLevel.CRITICAL: 0.9,
        }
        
        base_priority = risk_priorities.get(risk_level, 0.5)
        
        # Adjust for change magnitude
        magnitude_factor = min(1.0, suggestion.change_magnitude / 0.5)
        
        priority = (base_priority + magnitude_factor) / 2.0
        
        return min(1.0, priority)
    
    def _explain_risk(self, risk_level: RiskLevel, diff: ExplainabilityDiff) -> str:
        """Generate risk explanation."""
        explanations = {
            RiskLevel.MINIMAL: "Low impact change with minimal risk.",
            RiskLevel.LOW: "Small change with limited scope and low risk.",
            RiskLevel.MODERATE: "Notable change that requires review.",
            RiskLevel.HIGH: "Significant change with potential system impact.",
            RiskLevel.CRITICAL: "Critical change affecting system-wide behavior.",
        }
        
        base_explanation = explanations.get(risk_level, "Unknown risk level")
        
        # Add details from diff
        details = []
        if diff.scope_diff.impact_percentage > 0.1:
            details.append(f"Impacts {diff.scope_diff.impact_percentage:.1%} of entities")
        
        if not diff.reversible:
            details.append("NOT easily reversible")
        
        if diff.constraints_violated:
            details.append(f"{len(diff.constraints_violated)} constraints violated")
        
        if details:
            return f"{base_explanation} {', '.join(details)}."
        else:
            return base_explanation


# ============================================================================
# APPROVAL DECISION PROCESSOR
# ============================================================================

class ApprovalDecisionProcessor:
    """
    Processes human approval decisions.
    
    DESIGN PRINCIPLE:
    Every action has consequences that are recorded.
    """
    
    def __init__(self, version_manager: VersionManager):
        self.version_manager = version_manager
    
    def process_approval(
        self,
        request: ApprovalRequest,
        decision: ApprovalDecision,
        suggestion: LearningSuggestion
    ) -> Tuple[Optional[PolicyVersion], ApprovalEvent]:
        """
        Process an APPROVE decision.
        
        Args:
            request: Original request
            decision: Approval decision
            suggestion: Original suggestion
        
        Returns:
            (PolicyVersion if created, ApprovalEvent)
        """
        # Create policy change
        change = PolicyChange(
            change_id=f"change_{suggestion.suggestion_id}",
            change_timestamp=datetime.utcnow(),
            change_type=suggestion.change_type,
            target_entity_id=suggestion.target_entity_id,
            old_value=suggestion.current_value,
            new_value=suggestion.suggested_value,
            source_suggestion_id=suggestion.suggestion_id,
            approved_by=decision.reviewer.reviewer_id,
            change_justification=decision.decision_rationale,
            bounded=suggestion.bounded,
            min_value=suggestion.min_value,
            max_value=suggestion.max_value,
        )
        
        # Get active version
        active_version = self.version_manager.get_active_version()
        if not active_version:
            # Create initial version
            active_version = self.version_manager.create_initial_version(
                approved_by="system",
                approval_reason="Initial version"
            )
        
        # Create new version
        new_version = self.version_manager.create_new_version(
            parent_version_id=active_version.version_id,
            changes=[change],
            approved_by=decision.reviewer.reviewer_id,
            approval_decision_id=decision.decision_id,
            approval_reason=decision.decision_rationale,
            risk_acknowledgement=decision.risk_acknowledgement,
            activation_conditions=decision.activation_conditions,
            rollback_policy=decision.rollback_policy,
        )
        
        # Activate immediately (can be changed to require explicit activation)
        self.version_manager.activate_version(new_version.version_id)
        
        # Create approval event
        # Generate diff
        diff_gen = DiffGenerator()
        diff = diff_gen.generate_suggestion_diff(suggestion)
        
        event = ApprovalEvent(
            approval_event_id=generate_approval_event_id(request.request_id, ApprovalAction.APPROVE_SUGGESTION, datetime.utcnow()),
            event_timestamp=datetime.utcnow(),
            suggestion_id=suggestion.suggestion_id,
            request_id=request.request_id,
            action_taken=ApprovalAction.APPROVE_SUGGESTION,
            reviewer_identity=decision.reviewer,
            decision_rationale=decision.decision_rationale,
            diff_summary=diff,
            version_created=new_version.version_id,
            audit_link=new_version.audit_hash,
            signature=decision.signature,
        )
        
        return new_version, event
    
    def process_rejection(
        self,
        request: ApprovalRequest,
        decision: ApprovalDecision,
        suggestion: LearningSuggestion
    ) -> ApprovalEvent:
        """
        Process a REJECT decision.
        
        Args:
            request: Original request
            decision: Rejection decision
            suggestion: Original suggestion
        
        Returns:
            ApprovalEvent
        """
        # Generate diff for record
        diff_gen = DiffGenerator()
        diff = diff_gen.generate_suggestion_diff(suggestion)
        
        event = ApprovalEvent(
            approval_event_id=generate_approval_event_id(request.request_id, ApprovalAction.REJECT_SUGGESTION, datetime.utcnow()),
            event_timestamp=datetime.utcnow(),
            suggestion_id=suggestion.suggestion_id,
            request_id=request.request_id,
            action_taken=ApprovalAction.REJECT_SUGGESTION,
            reviewer_identity=decision.reviewer,
            decision_rationale=decision.decision_rationale,
            diff_summary=diff,
            version_created=None,
            audit_link="",
            signature=decision.signature,
        )
        
        return event
    
    def process_rollback(
        self,
        target_version_id: str,
        decision: ApprovalDecision
    ) -> Tuple[PolicyVersion, ApprovalEvent]:
        """
        Process a ROLLBACK decision.
        
        Args:
            target_version_id: Version to rollback to
            decision: Rollback decision
        
        Returns:
            (New rollback version, ApprovalEvent)
        """
        # Perform rollback
        rollback_version = self.version_manager.rollback_to_version(
            target_version_id=target_version_id,
            approved_by=decision.reviewer.reviewer_id,
            rollback_reason=decision.decision_rationale
        )
        
        # Create event
        event = ApprovalEvent(
            approval_event_id=generate_approval_event_id("rollback", ApprovalAction.ROLLBACK_TO_VERSION, datetime.utcnow()),
            event_timestamp=datetime.utcnow(),
            suggestion_id="",
            request_id="",
            action_taken=ApprovalAction.ROLLBACK_TO_VERSION,
            reviewer_identity=decision.reviewer,
            decision_rationale=decision.decision_rationale,
            diff_summary=None,  # Would generate rollback diff
            version_created=rollback_version.version_id,
            rollback_reference=target_version_id,
            rolled_back_to=target_version_id,
            audit_link=rollback_version.audit_hash,
            signature=decision.signature,
        )
        
        return rollback_version, event


# ============================================================================
# APPROVAL ENGINE
# ============================================================================

class ApprovalEngine:
    """
    Main orchestrator for approval workflow.
    
    DESIGN PRINCIPLE:
    This is the ONLY place humans can authorize learning effects.
    """
    
    def __init__(
        self,
        policy: ApprovalPolicy = ApprovalPolicy(),
        version_manager: Optional[VersionManager] = None
    ):
        self.policy = policy
        self.version_manager = version_manager or VersionManager()
        self.request_generator = ApprovalRequestGenerator(policy)
        self.decision_processor = ApprovalDecisionProcessor(self.version_manager)
        
        self.pending_requests: Dict[str, ApprovalRequest] = {}
        self.approval_events: List[ApprovalEvent] = []
        self.diffs: Dict[str, ExplainabilityDiff] = {}  # request_id -> diff
    
    def submit_suggestion_for_approval(
        self,
        suggestion: LearningSuggestion,
        all_entities: Optional[List[str]] = None
    ) -> Tuple[ApprovalRequest, ExplainabilityDiff]:
        """
        Submit a learning suggestion for human approval.
        
        Args:
            suggestion: Learning suggestion
            all_entities: All entities in system
        
        Returns:
            (ApprovalRequest, ExplainabilityDiff)
        """
        # Generate request and diff
        request, diff = self.request_generator.generate_request(suggestion, all_entities)
        
        # Validate diff
        is_valid, issues = DiffValidator.validate_diff(diff)
        if not is_valid:
            # Add validation issues to request
            request.risk_explanation += f" VALIDATION ISSUES: {'; '.join(issues)}"
        
        # Store
        self.pending_requests[request.request_id] = request
        self.diffs[request.request_id] = diff
        
        return request, diff
    
    def review_request(
        self,
        request_id: str,
        reviewer: ReviewerIdentity,
        action: ApprovalAction,
        rationale: str,
        risk_acknowledgement: str = "",
        signature: Optional[ReviewerSignature] = None
    ) -> Tuple[bool, str, Optional[ApprovalEvent]]:
        """
        Human reviews and decides on a request.
        
        Args:
            request_id: Request to review
            reviewer: Who is reviewing
            action: What action to take
            rationale: Why this decision
            risk_acknowledgement: Risk acknowledgement
            signature: Optional cryptographic signature
        
        Returns:
            (success, message, ApprovalEvent if applicable)
        """
        # Get request
        request = self.pending_requests.get(request_id)
        if not request:
            return False, f"Request {request_id} not found", None
        
        # Check if expired
        if request.expires_at and datetime.utcnow() > request.expires_at:
            return False, "Request has expired", None
        
        # Verify authorization
        if not verify_reviewer_authorization(reviewer, action, request.risk_level):
            return False, f"Reviewer not authorized for {action.value} at {request.risk_level.value} risk", None
        
        # Require risk acknowledgement for high risk
        if request.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            if not risk_acknowledgement:
                return False, "Risk acknowledgement required for high-risk changes", None
        
        # Create decision
        decision = ApprovalDecision(
            decision_id=f"decision_{request_id}_{action.value}",
            decision_timestamp=datetime.utcnow(),
            request_id=request_id,
            suggestion_id=request.suggestion_id,
            action=action,
            reviewer=reviewer,
            decision_rationale=rationale,
            risk_acknowledgement=risk_acknowledgement,
            signature=signature,
        )
        
        # Process based on action
        event = None
        
        if action == ApprovalAction.APPROVE_SUGGESTION:
            # Need to get original suggestion (would be from storage in production)
            # For now, reconstruct from request
            from .learning_models import LearningSuggestion, generate_suggestion_id
            suggestion = LearningSuggestion(
                suggestion_id=request.suggestion_id,
                suggestion_timestamp=request.request_timestamp,
                source_learning_event_id="",
                change_type=request.change_type,
                target_entity_id=request.target_entity_id,
                current_value=request.current_value,
                suggested_value=request.suggested_value,
                change_magnitude=abs(request.suggested_value - request.current_value),
                justification=request.suggestion_summary,
                supporting_evidence=request.supporting_evidence,
                bounded=True,
                explainability_score=request.confidence_score,
            )
            
            version, event = self.decision_processor.process_approval(request, decision, suggestion)
            request.status = ApprovalStatus.APPROVED
            
            message = f"Suggestion approved. Created version {version.version_id}"
        
        elif action == ApprovalAction.REJECT_SUGGESTION:
            # Reconstruct suggestion (same as above)
            from .learning_models import LearningSuggestion
            suggestion = LearningSuggestion(
                suggestion_id=request.suggestion_id,
                suggestion_timestamp=request.request_timestamp,
                source_learning_event_id="",
                change_type=request.change_type,
                target_entity_id=request.target_entity_id,
                current_value=request.current_value,
                suggested_value=request.suggested_value,
                change_magnitude=abs(request.suggested_value - request.current_value),
                justification=request.suggestion_summary,
                supporting_evidence=request.supporting_evidence,
                bounded=True,
                explainability_score=request.confidence_score,
            )
            
            event = self.decision_processor.process_rejection(request, decision, suggestion)
            request.status = ApprovalStatus.REJECTED
            
            message = "Suggestion rejected"
        
        elif action == ApprovalAction.REQUEST_MORE_EVIDENCE:
            request.status = ApprovalStatus.MORE_EVIDENCE_NEEDED
            message = "More evidence requested"
        
        elif action == ApprovalAction.DEFER_DECISION:
            request.status = ApprovalStatus.DEFERRED
            message = "Decision deferred"
        
        else:
            return False, f"Unsupported action: {action}", None
        
        # Record event if created
        if event:
            self.approval_events.append(event)
        
        return True, message, event
    
    def rollback(
        self,
        target_version_id: str,
        reviewer: ReviewerIdentity,
        rationale: str
    ) -> Tuple[bool, str, Optional[PolicyVersion]]:
        """
        Rollback to a previous version.
        
        Args:
            target_version_id: Version to rollback to
            reviewer: Who is performing rollback
            rationale: Why rolling back
        
        Returns:
            (success, message, new version if successful)
        """
        # Verify authorization
        if ApprovalAction.ROLLBACK_TO_VERSION not in reviewer.authorized_actions:
            return False, "Reviewer not authorized for rollback", None
        
        # Create decision
        decision = ApprovalDecision(
            decision_id=f"decision_rollback_{target_version_id}",
            decision_timestamp=datetime.utcnow(),
            request_id="",
            suggestion_id="",
            action=ApprovalAction.ROLLBACK_TO_VERSION,
            reviewer=reviewer,
            decision_rationale=rationale,
            risk_acknowledgement=f"Rolling back to version {target_version_id}",
        )
        
        # Process rollback
        try:
            version, event = self.decision_processor.process_rollback(target_version_id, decision)
            self.approval_events.append(event)
            
            return True, f"Rolled back to {target_version_id}, created {version.version_id}", version
        except Exception as e:
            return False, f"Rollback failed: {str(e)}", None
    
    def get_pending_requests(self) -> List[Tuple[ApprovalRequest, ExplainabilityDiff]]:
        """Get all pending approval requests with diffs."""
        pending = []
        for request_id, request in self.pending_requests.items():
            if request.status == ApprovalStatus.PENDING:
                diff = self.diffs.get(request_id)
                pending.append((request, diff))
        return pending
    
    def get_high_priority_requests(self) -> List[Tuple[ApprovalRequest, ExplainabilityDiff]]:
        """Get high priority pending requests."""
        high_priority = []
        for request_id, request in self.pending_requests.items():
            if request.status == ApprovalStatus.PENDING and request.priority >= 0.7:
                diff = self.diffs.get(request_id)
                high_priority.append((request, diff))
        return sorted(high_priority, key=lambda x: x[0].priority, reverse=True)
    
    def get_approval_history(self) -> List[ApprovalEvent]:
        """Get all approval events."""
        return self.approval_events
    
    def get_active_version(self) -> Optional[PolicyVersion]:
        """Get currently active policy version."""
        return self.version_manager.get_active_version()
    
    def get_version_history(self) -> List[PolicyVersion]:
        """Get full version history."""
        return self.version_manager.get_version_history()


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def create_approval_engine(
    policy: ApprovalPolicy = ApprovalPolicy()
) -> ApprovalEngine:
    """Create approval engine with default configuration."""
    return ApprovalEngine(policy=policy)


def create_admin_reviewer(
    reviewer_id: str,
    reviewer_name: str
) -> ReviewerIdentity:
    """Create admin reviewer with full permissions."""
    return ReviewerIdentity(
        reviewer_id=reviewer_id,
        reviewer_name=reviewer_name,
        reviewer_role="admin",
        authorized_actions=list(ApprovalAction),
        max_risk_level=RiskLevel.CRITICAL,
        identity_hash=reviewer_id,  # Simplified
        verified=True,
    )
