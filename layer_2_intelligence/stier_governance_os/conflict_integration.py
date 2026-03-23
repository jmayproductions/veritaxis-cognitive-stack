"""
Conflict Resolution Integration for HITL Control Plane
=======================================================

Integrates the advanced conflict resolution system with HITL workflows.

Architecture
------------
Extends HITL Control Plane with conflict detection and resolution:
1. **Pre-flight**: Detect conflicts before workflow execution
2. **Resolution**: Apply resolution strategies to conflicts
3. **Escalation**: Route unresolvable conflicts to humans
4. **Audit**: Track all conflict resolutions

Integration Points
------------------
- Workflow submission: Detect conflicts in workflow context
- State transitions: Resolve conflicts during execution
- Human review: Escalate complex conflicts
- Audit trail: Record all conflict events

Example
-------
```python
from S_TIER_LLM_CORE.governance import HITLControlPlane
from S_TIER_LLM_CORE.governance.conflict_integration import (
    ConflictAwareControlPlane,
    ConflictDetector,
)

# Initialize conflict-aware control plane
control_plane = ConflictAwareControlPlane()

# Submit workflow with potential conflicts
workflow_id = control_plane.submit_workflow(
    workflow_name="Multi-Agent Decision",
    workflow_type="agent_pipeline",
    input_data={
        "agents": ["agent_1", "agent_2", "agent_3"],
        "agent_outputs": {
            "agent_1": {"decision": "approve", "confidence": 0.9},
            "agent_2": {"decision": "reject", "confidence": 0.85},
            "agent_3": {"decision": "approve", "confidence": 0.7},
        }
    }
)

# Conflicts detected and automatically resolved or escalated
```
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from .hitl import (
    HITLControlPlane,
    ControlledWorkflow,
    ControlState,
    EscalationRule,
    ReviewRequest,
    ReviewResponse,
    ReviewPriority,
    ReviewType,
)

from .advanced.conflict_models import (
    ConflictType,
    ConflictContext,
    ConflictEvidence,
    DetectedConflict,
    EntityReference,
    EntityType,
    ResolutionClass,
    generate_conflict_id,
    compute_reproducibility_hash,
)

from .advanced.conflict_resolution import (
    ConflictResolutionEngine,
    ResolutionPolicy,
    ResolutionDecision,
    ResolutionStatus,
    ResolutionStrategy,
)

from ..confidence import ConfidenceEnvelope, ConfidencePolicy

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# CONFLICT DETECTION
# ═══════════════════════════════════════════════════════════════════════════════

class ConflictDetector:
    """
    Detects conflicts in workflow context.
    
    Analyzes workflow inputs and intermediate results to identify conflicts
    that require resolution before execution can proceed.
    """
    
    def __init__(self):
        """Initialize conflict detector."""
        self.detection_count = 0
        logger.info("🔍 ConflictDetector initialized")
    
    def detect_agent_disagreement(
        self,
        workflow_id: str,
        agent_outputs: Dict[str, Any],
        trace_id: str,
    ) -> Optional[DetectedConflict]:
        """
        Detect disagreement between multiple agents.
        
        Args:
            workflow_id: ID of workflow being analyzed
            agent_outputs: Dict of agent_id -> output
            trace_id: Trace ID for correlation
            
        Returns:
            DetectedConflict if disagreement found, None otherwise
        """
        if len(agent_outputs) < 2:
            return None  # Need at least 2 agents to disagree
        
        # Check for decision conflicts
        decisions = {}
        for agent_id, output in agent_outputs.items():
            decision = output.get("decision") or output.get("action")
            if decision:
                decisions[agent_id] = decision
        
        if len(set(decisions.values())) <= 1:
            return None  # All agents agree
        
        # Create conflict
        self.detection_count += 1
        
        entities = tuple(
            EntityReference(
                entity_type=EntityType.AGENT,
                entity_id=agent_id,
                timestamp=datetime.now(timezone.utc),
            )
            for agent_id in decisions.keys()
        )
        
        evidence = ConflictEvidence(
            description=f"Agents disagree on decision: {decisions}",
            data_points=tuple(decisions.items()),
            detection_rule="agent_disagreement_detector",
        )
        
        context = ConflictContext(
            input_state={"workflow_id": workflow_id, "agent_outputs": agent_outputs},
            active_rules=(),
            active_agents=tuple(decisions.keys()),
            active_overrides=(),
            timestamp=datetime.now(timezone.utc),
            trace_id=trace_id,
        )
        
        # Calculate severity based on confidence spread
        confidences = [
            output.get("confidence", 0.5)
            for output in agent_outputs.values()
            if "confidence" in output
        ]
        severity = self._calculate_severity(confidences)
        
        conflict = DetectedConflict(
            conflict_id=generate_conflict_id(),
            conflict_type=ConflictType.AGENT_DISAGREEMENT,
            involved_entities=entities,
            severity_score=severity,
            reproducibility_hash=compute_reproducibility_hash(context.to_dict()),
            blocking=True,  # Must be resolved before proceeding
            recommended_resolution_class=ResolutionClass.VOTING,
            evidence=(evidence,),
            context=context,
        )
        
        logger.warning(
            f"⚠️ Agent disagreement detected in workflow {workflow_id}: "
            f"{len(entities)} agents with {len(set(decisions.values()))} different decisions"
        )
        
        return conflict
    
    def detect_confidence_conflict(
        self,
        workflow_id: str,
        confidence_envelope: ConfidenceEnvelope,
        trace_id: str,
    ) -> Optional[DetectedConflict]:
        """
        Detect conflicts in confidence assessments.
        
        Args:
            workflow_id: ID of workflow
            confidence_envelope: Confidence assessment
            trace_id: Trace ID for correlation
            
        Returns:
            DetectedConflict if confidence conflict found
        """
        # Extract confidence components
        factors = {
            "epistemic_uncertainty": confidence_envelope.epistemic_uncertainty,
            "data_quality": confidence_envelope.data_quality,
            "model_agreement": confidence_envelope.model_agreement,
            "temporal_relevance": confidence_envelope.temporal_relevance,
            "reasoning_consistency": confidence_envelope.reasoning_consistency,
        }
        
        factor_values = list(factors.values())
        if len(factor_values) < 2:
            return None
        
        # High variance in factors indicates conflict
        mean_conf = sum(factor_values) / len(factor_values)
        variance = sum((v - mean_conf) ** 2 for v in factor_values) / len(factor_values)
        
        if variance < 0.1:  # Threshold for conflict
            return None
        
        self.detection_count += 1
        
        # Create entity references for each factor
        entities = tuple(
            EntityReference(
                entity_type=EntityType.SIGNAL,
                entity_id=factor_name,
                timestamp=datetime.now(timezone.utc),
            )
            for factor_name in factors.keys()
        )
        
        evidence = ConflictEvidence(
            description=f"High variance in confidence factors: variance={variance:.3f}",
            data_points=tuple(factors.items()),
            detection_rule="confidence_variance_detector",
        )
        
        context = ConflictContext(
            input_state={"workflow_id": workflow_id, "confidence": factors},
            active_rules=(),
            active_agents=(),
            active_overrides=(),
            timestamp=datetime.now(timezone.utc),
            trace_id=trace_id,
        )
        
        conflict = DetectedConflict(
            conflict_id=generate_conflict_id(),
            conflict_type=ConflictType.SIGNAL_CONFLICT,
            involved_entities=entities,
            severity_score=min(variance * 2, 1.0),  # Scale to 0-1
            reproducibility_hash=compute_reproducibility_hash(context.to_dict()),
            blocking=False,  # Warning, not blocking
            recommended_resolution_class=ResolutionClass.PRIORITY_BASED,
            evidence=(evidence,),
            context=context,
        )
        
        logger.warning(
            f"⚠️ Confidence conflict detected in workflow {workflow_id}: "
            f"variance={variance:.3f}"
        )
        
        return conflict
    
    def _calculate_severity(self, confidences: List[float]) -> float:
        """Calculate conflict severity from confidence spread."""
        if not confidences:
            return 0.5
        
        min_conf = min(confidences)
        max_conf = max(confidences)
        spread = max_conf - min_conf
        
        # Higher spread = higher severity
        return min(spread, 1.0)


# ═══════════════════════════════════════════════════════════════════════════════
# CONFLICT-AWARE CONTROL PLANE
# ═══════════════════════════════════════════════════════════════════════════════

class ConflictAwareControlPlane(HITLControlPlane):
    """
    HITL Control Plane with integrated conflict resolution.
    
    Extends base HITL with automatic conflict detection and resolution.
    Conflicts are resolved using configurable strategies, with escalation
    to humans for unresolvable conflicts.
    """
    
    def __init__(
        self,
        confidence_policy: Optional[ConfidencePolicy] = None,
        escalation_rules: Optional[List[EscalationRule]] = None,
        resolution_policy: Optional[ResolutionPolicy] = None,
        enable_audit: bool = True,
    ):
        """
        Initialize conflict-aware control plane.
        
        Args:
            confidence_policy: Policy for confidence evaluation
            escalation_rules: Rules for automatic escalation
            resolution_policy: Policy for conflict resolution
            enable_audit: Whether to enable audit logging
        """
        super().__init__(confidence_policy, escalation_rules, enable_audit)
        
        # Conflict resolution components
        self.conflict_detector = ConflictDetector()
        self.resolution_engine = ConflictResolutionEngine(
            policy=resolution_policy or ResolutionPolicy()
        )
        
        # Conflict tracking
        self.detected_conflicts: Dict[str, List[DetectedConflict]] = {}  # workflow_id -> conflicts
        self.resolved_conflicts: Dict[str, List[ResolutionDecision]] = {}  # workflow_id -> resolutions
        
        # Statistics
        self.conflict_stats = {
            "total_conflicts_detected": 0,
            "auto_resolved": 0,
            "escalated_to_human": 0,
            "resolution_failures": 0,
        }
        
        logger.info("🎮⚡ Conflict-Aware HITL Control Plane initialized")
    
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
        Submit workflow with conflict detection.
        
        Overrides base submit_workflow to add conflict detection.
        
        Args:
            workflow_name: Name of workflow
            workflow_type: Type of workflow
            input_data: Input data for workflow
            context: Additional context for workflow
            confidence_envelope: Confidence assessment
            sla_minutes: SLA in minutes
            
        Returns:
            workflow_id: Unique workflow identifier
        """
        # Call base implementation
        workflow_id = super().submit_workflow(
            workflow_name,
            workflow_type,
            input_data,
            context,
            confidence_envelope,
            sla_minutes,
        )
        
        # Detect conflicts in workflow
        conflicts = self._detect_workflow_conflicts(workflow_id, input_data, confidence_envelope)
        
        if conflicts:
            self.detected_conflicts[workflow_id] = conflicts
            self.conflict_stats["total_conflicts_detected"] += len(conflicts)
            
            # Attempt to resolve conflicts
            self._resolve_workflow_conflicts(workflow_id, conflicts)
        
        return workflow_id
    
    def _detect_workflow_conflicts(
        self,
        workflow_id: str,
        input_data: Dict[str, Any],
        confidence_envelope: Optional[ConfidenceEnvelope],
    ) -> List[DetectedConflict]:
        """
        Detect conflicts in workflow.
        
        Args:
            workflow_id: Workflow ID
            input_data: Input data
            confidence_envelope: Confidence envelope
            
        Returns:
            List of detected conflicts
        """
        conflicts = []
        trace_id = f"workflow-{workflow_id}"
        
        # Detect agent disagreements
        if "agent_outputs" in input_data:
            conflict = self.conflict_detector.detect_agent_disagreement(
                workflow_id,
                input_data["agent_outputs"],
                trace_id,
            )
            if conflict:
                conflicts.append(conflict)
        
        # Detect confidence conflicts
        if confidence_envelope:
            conflict = self.conflict_detector.detect_confidence_conflict(
                workflow_id,
                confidence_envelope,
                trace_id,
            )
            if conflict:
                conflicts.append(conflict)
        
        return conflicts
    
    def _resolve_workflow_conflicts(
        self,
        workflow_id: str,
        conflicts: List[DetectedConflict],
    ):
        """
        Resolve detected conflicts.
        
        Args:
            workflow_id: Workflow ID
            conflicts: List of conflicts to resolve
        """
        workflow = self.workflows.get(workflow_id)
        if not workflow:
            return
        
        resolutions = []
        
        for conflict in conflicts:
            # Prepare resolution context
            context = self._prepare_resolution_context(workflow, conflict)
            
            # Attempt resolution
            try:
                decision = self.resolution_engine.resolve(conflict, context)
                resolutions.append(decision)
                
                # Handle resolution outcome
                if decision.status == ResolutionStatus.RESOLVED:
                    self.conflict_stats["auto_resolved"] += 1
                    logger.info(
                        f"✅ Conflict {conflict.conflict_id} resolved using "
                        f"{decision.strategy.value} (confidence: {decision.confidence:.2f})"
                    )
                    
                    # Apply resolution to workflow
                    self._apply_resolution(workflow, decision)
                    
                elif decision.status == ResolutionStatus.ESCALATED:
                    self.conflict_stats["escalated_to_human"] += 1
                    logger.warning(
                        f"⬆️ Conflict {conflict.conflict_id} escalated to human: {decision.reasoning}"
                    )
                    
                    # Create human review request
                    self._create_conflict_review(workflow, conflict, decision)
                    
                else:
                    self.conflict_stats["resolution_failures"] += 1
                    logger.error(
                        f"❌ Conflict {conflict.conflict_id} resolution failed: {decision.reasoning}"
                    )
                
            except Exception as e:
                self.conflict_stats["resolution_failures"] += 1
                logger.error(f"❌ Error resolving conflict {conflict.conflict_id}: {e}")
        
        # Store resolutions
        if resolutions:
            self.resolved_conflicts[workflow_id] = resolutions
        
        # Record in audit
        if self.enable_audit and resolutions:
            self._record_conflict_resolutions(workflow, conflicts, resolutions)
    
    def _prepare_resolution_context(
        self,
        workflow: ControlledWorkflow,
        conflict: DetectedConflict,
    ) -> Dict[str, Any]:
        """
        Prepare context for conflict resolution.
        
        Args:
            workflow: Workflow being processed
            conflict: Conflict to resolve
            
        Returns:
            Resolution context dictionary
        """
        context = {}
        
        # Extract entity weights from confidence if available
        if "agent_outputs" in workflow.context:
            agent_outputs = workflow.context["agent_outputs"]
            context["entity_weights"] = {
                agent_id: output.get("confidence", 0.5)
                for agent_id, output in agent_outputs.items()
            }
            
            # Extract votes from decisions
            context["entity_votes"] = {
                agent_id: output.get("decision") or output.get("action")
                for agent_id, output in agent_outputs.items()
                if "decision" in output or "action" in output
            }
        
        # Add policy decisions if available
        if workflow.policy_decision:
            context["policy_decision"] = workflow.policy_decision.value
        
        return context
    
    def _apply_resolution(
        self,
        workflow: ControlledWorkflow,
        decision: ResolutionDecision,
    ):
        """
        Apply resolution decision to workflow.
        
        Args:
            workflow: Workflow to modify
            decision: Resolution decision
        """
        # Store resolution in workflow context
        workflow.context["conflict_resolution"] = {
            "resolution_id": decision.resolution_id,
            "strategy": decision.strategy.value,
            "selected_entity": decision.selected_entity.entity_id if decision.selected_entity else None,
            "confidence": decision.confidence,
            "reasoning": decision.reasoning,
        }
    
    def _create_conflict_review(
        self,
        workflow: ControlledWorkflow,
        conflict: DetectedConflict,
        decision: ResolutionDecision,
    ):
        """
        Create human review request for escalated conflict.
        
        Args:
            workflow: Workflow with conflict
            conflict: The conflict
            decision: Escalation decision
        """
        request = ReviewRequest(
            request_id=f"conflict-review-{conflict.conflict_id}",
            title=f"Conflict Resolution Required: {conflict.conflict_type.value}",
            description=f"{decision.reasoning}\n\nInvolved entities: {len(conflict.involved_entities)}",
            review_type=ReviewType.CONFLICT_RESOLUTION,
            priority=ReviewPriority.HIGH if conflict.blocking else ReviewPriority.MEDIUM,
            context={
                "conflict_id": conflict.conflict_id,
                "conflict_type": conflict.conflict_type.value,
                "severity": conflict.severity_score,
                "involved_entities": [e.to_dict() for e in conflict.involved_entities],
                "workflow_id": workflow.workflow_id,
            },
        )
        
        self.pending_reviews[request.request_id] = request
        
        # Transition workflow to pending review
        workflow.transition_state(
            ControlState.PENDING_REVIEW,
            f"Conflict {conflict.conflict_id} requires human resolution"
        )
    
    def _record_conflict_resolutions(
        self,
        workflow: ControlledWorkflow,
        conflicts: List[DetectedConflict],
        resolutions: List[ResolutionDecision],
    ):
        """Record conflict resolutions in audit trail."""
        audit_entry = {
            "event": "conflicts_resolved",
            "workflow_id": workflow.workflow_id,
            "conflicts": [
                {
                    "conflict_id": c.conflict_id,
                    "conflict_type": c.conflict_type.value,
                    "severity": c.severity_score,
                }
                for c in conflicts
            ],
            "resolutions": [
                {
                    "resolution_id": r.resolution_id,
                    "strategy": r.strategy.value,
                    "status": r.status.value,
                    "confidence": r.confidence,
                }
                for r in resolutions
            ],
            "timestamp": datetime.now().isoformat(),
        }
        workflow.audit_entries.append(audit_entry)
    
    def get_conflict_statistics(self) -> Dict[str, Any]:
        """Get conflict resolution statistics."""
        base_stats = self.get_statistics()
        return {
            **base_stats,
            **self.conflict_stats,
            "resolution_history": len(self.resolution_engine.get_resolution_history()),
        }


__all__ = [
    "ConflictDetector",
    "ConflictAwareControlPlane",
]
