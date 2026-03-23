"""
Escalation Pathways & Authority Transfer - Decision Engine
==========================================================
Production-grade escalation decision logic for ITT++ Decision Engine.

This module implements:
- Trigger evaluation algorithms
- Escalation class selection
- Authority transfer specification
- Reentry condition construction
- Policy enforcement
- Edge case handling

Design Principles:
- Escalation is LAST RESORT
- All decisions must be PROVABLE
- Authority transfer must be EXPLICIT
- Escalation must be REVERSIBLE where possible
- Minimal scope transfers

CRITICAL: This engine determines WHO DECIDES, not WHAT IS DECIDED.

Author: Escalation & Authority Transfer Engine v1.0
"""

from __future__ import annotations

import hashlib
import time
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from typing import Dict, FrozenSet, List, Optional, Set, Tuple

from .escalation_models import (
    AuthorityLevel,
    AuthorityTransfer,
    EscalationClass,
    EscalationContext,
    EscalationDecision,
    EscalationPolicy,
    EscalationTrigger,
    EscalationTriggerType,
    ReentryCondition,
    ReversibilityStatus,
    compute_escalation_risk,
    determine_reversibility,
    generate_escalation_id,
    generate_transfer_id,
    BALANCED_POLICY,
)


# =============================================================================
# TRIGGER EVALUATORS
# =============================================================================

class TriggerEvaluator:
    """
    Evaluates conditions to determine if escalation is justified.
    All triggers must provide explicit evidence.
    """
    
    @staticmethod
    def evaluate_hard_deadlock(
        context: EscalationContext
    ) -> Optional[EscalationTrigger]:
        """
        Evaluate if hard deadlock exists.
        PROVABLE: Requires deadlock detection proof.
        """
        if not context.has_hard_deadlock:
            return None
        
        # Find all hard deadlocks
        hard_deadlock_ids = frozenset(
            did for did, dtype in context.deadlock_types.items()
            if "HARD_DEADLOCK" in dtype.upper()
        )
        
        if not hard_deadlock_ids:
            return None
        
        # Compute severity (hard deadlocks are severe)
        severity = 0.95
        confidence = 1.0  # Deadlock detection is deterministic
        
        # Build evidence
        evidence_summary = f"Hard deadlock detected: {len(hard_deadlock_ids)} deadlock(s) with proof"
        evidence_data = f"{hard_deadlock_ids}"
        evidence_hash = hashlib.sha256(evidence_data.encode()).hexdigest()
        
        return EscalationTrigger(
            trigger_type=EscalationTriggerType.HARD_DEADLOCK,
            trigger_timestamp=datetime.now(timezone.utc),
            evidence_summary=evidence_summary,
            evidence_hash=evidence_hash,
            severity_score=severity,
            confidence_level=confidence,
            conflict_ids=context.conflict_ids,
            deadlock_ids=hard_deadlock_ids,
            constraint_ids=context.active_constraints,
        )
    
    @staticmethod
    def evaluate_severity_threshold(
        context: EscalationContext
    ) -> Optional[EscalationTrigger]:
        """
        Evaluate if conflict severity exceeds threshold.
        PROVABLE: Compare computed severity to policy threshold.
        """
        max_severity = context.max_conflict_severity
        threshold = context.active_policy.severity_threshold
        
        if max_severity <= threshold:
            return None
        
        # Build evidence
        evidence_summary = f"Conflict severity {max_severity:.3f} exceeds threshold {threshold:.3f}"
        evidence_data = f"{max_severity}>{threshold}"
        evidence_hash = hashlib.sha256(evidence_data.encode()).hexdigest()
        
        return EscalationTrigger(
            trigger_type=EscalationTriggerType.SEVERITY_THRESHOLD_EXCEEDED,
            trigger_timestamp=datetime.now(timezone.utc),
            evidence_summary=evidence_summary,
            evidence_hash=evidence_hash,
            severity_score=max_severity,
            confidence_level=0.9,
            conflict_ids=context.conflict_ids,
            deadlock_ids=frozenset(),
            constraint_ids=context.active_constraints,
            threshold_value=threshold,
            actual_value=max_severity,
        )
    
    @staticmethod
    def evaluate_high_severity(
        context: EscalationContext
    ) -> Optional[EscalationTrigger]:
        """
        Evaluate if high severity conflict exists.
        Alias for evaluate_severity_threshold (for backward compatibility).
        """
        max_severity = context.max_conflict_severity
        threshold = 0.8  # High severity threshold
        
        if max_severity <= threshold:
            return None
        
        # Build evidence
        evidence_summary = f"High severity conflict detected: {max_severity:.3f}"
        evidence_data = f"{max_severity}>0.8"
        evidence_hash = hashlib.sha256(evidence_data.encode()).hexdigest()
        
        return EscalationTrigger(
            trigger_type=EscalationTriggerType.HIGH_SEVERITY_CONFLICT,
            trigger_timestamp=datetime.now(timezone.utc),
            evidence_summary=evidence_summary,
            evidence_hash=evidence_hash,
            severity_score=max_severity,
            confidence_level=0.9,
            conflict_ids=context.conflict_ids,
            deadlock_ids=frozenset(),
            constraint_ids=context.active_constraints,
            threshold_value=threshold,
            actual_value=max_severity,
        )
    
    @staticmethod
    def evaluate_confidence_collapse(
        context: EscalationContext
    ) -> Optional[EscalationTrigger]:
        """
        Evaluate if confidence has collapsed.
        PROVABLE: All entities below confidence threshold.
        """
        min_confidence = context.min_entity_confidence
        threshold = context.active_policy.confidence_threshold
        
        if min_confidence >= threshold:
            return None
        
        # Check if ALL entities are below threshold (collapse, not just one low)
        all_low = all(
            conf < threshold
            for conf in context.entity_confidence_scores.values()
        )
        
        if not all_low:
            return None  # Not a collapse, just some low confidence
        
        # Build evidence
        evidence_summary = f"Confidence collapse: all entities below {threshold:.3f}"
        evidence_data = f"min={min_confidence}<{threshold}"
        evidence_hash = hashlib.sha256(evidence_data.encode()).hexdigest()
        
        return EscalationTrigger(
            trigger_type=EscalationTriggerType.CONFIDENCE_COLLAPSE,
            trigger_timestamp=datetime.now(timezone.utc),
            evidence_summary=evidence_summary,
            evidence_hash=evidence_hash,
            severity_score=0.8,
            confidence_level=min_confidence,
            conflict_ids=context.conflict_ids,
            deadlock_ids=frozenset(),
            constraint_ids=context.active_constraints,
            threshold_value=threshold,
            actual_value=min_confidence,
        )
    
    @staticmethod
    def evaluate_policy_violation(
        context: EscalationContext
    ) -> Optional[EscalationTrigger]:
        """
        Evaluate if policy constraints are violated.
        PROVABLE: Constraint violation evidence from conflict detection.
        """
        if not context.has_policy_violations:
            return None
        
        violated = context.violated_constraints
        
        # Build evidence
        evidence_summary = f"Policy violation: {len(violated)} constraint(s) violated"
        evidence_data = f"{sorted(violated)}"
        evidence_hash = hashlib.sha256(evidence_data.encode()).hexdigest()
        
        return EscalationTrigger(
            trigger_type=EscalationTriggerType.POLICY_CONSTRAINT_VIOLATION,
            trigger_timestamp=datetime.now(timezone.utc),
            evidence_summary=evidence_summary,
            evidence_hash=evidence_hash,
            severity_score=0.85,
            confidence_level=1.0,
            conflict_ids=context.conflict_ids,
            deadlock_ids=frozenset(),
            constraint_ids=violated,
        )
    
    @staticmethod
    def evaluate_system_integrity(
        context: EscalationContext
    ) -> Optional[EscalationTrigger]:
        """
        Evaluate if system integrity is threatened.
        PROVABLE: Multiple critical conditions exist.
        """
        # System integrity threatened if:
        # 1. Multiple deadlocks exist
        # 2. High conflict severity
        # 3. Many resolution attempts failed
        
        threat_score = 0.0
        
        if len(context.deadlock_ids) > 2:
            threat_score += 0.3
        
        if context.max_conflict_severity > 0.8:
            threat_score += 0.3
        
        if context.resolution_attempts > 10:
            threat_score += 0.2
        
        if len(context.violated_constraints) > 0:
            threat_score += 0.2
        
        if threat_score < 0.7:
            return None  # Not threatening enough
        
        # Build evidence
        evidence_summary = (
            f"System integrity threat: "
            f"{len(context.deadlock_ids)} deadlocks, "
            f"{context.resolution_attempts} attempts, "
            f"{len(context.violated_constraints)} violations"
        )
        evidence_data = (
            f"deadlocks={len(context.deadlock_ids)},"
            f"attempts={context.resolution_attempts},"
            f"violations={len(context.violated_constraints)}"
        )
        evidence_hash = hashlib.sha256(evidence_data.encode()).hexdigest()
        
        return EscalationTrigger(
            trigger_type=EscalationTriggerType.SYSTEM_INTEGRITY_THREAT,
            trigger_timestamp=datetime.now(timezone.utc),
            evidence_summary=evidence_summary,
            evidence_hash=evidence_hash,
            severity_score=threat_score,
            confidence_level=0.9,
            conflict_ids=context.conflict_ids,
            deadlock_ids=context.deadlock_ids,
            constraint_ids=context.active_constraints,
        )
    
    @staticmethod
    def evaluate_all_triggers(
        context: EscalationContext
    ) -> Tuple[EscalationTrigger, ...]:
        """
        Evaluate all trigger conditions.
        Returns all triggers that fire.
        """
        triggers = []
        
        # Order matters: check most critical first
        
        # 1. Hard deadlock (most critical)
        trigger = TriggerEvaluator.evaluate_hard_deadlock(context)
        if trigger:
            triggers.append(trigger)
        
        # 2. Policy violation (compliance)
        trigger = TriggerEvaluator.evaluate_policy_violation(context)
        if trigger:
            triggers.append(trigger)
        
        # 3. System integrity
        trigger = TriggerEvaluator.evaluate_system_integrity(context)
        if trigger:
            triggers.append(trigger)
        
        # 4. Severity threshold
        trigger = TriggerEvaluator.evaluate_severity_threshold(context)
        if trigger:
            triggers.append(trigger)
        
        # 5. Confidence collapse
        trigger = TriggerEvaluator.evaluate_confidence_collapse(context)
        if trigger:
            triggers.append(trigger)
        
        return tuple(triggers)


# =============================================================================
# ESCALATION CLASS SELECTOR
# =============================================================================

class EscalationClassSelector:
    """
    Selects appropriate escalation class based on triggers and policy.
    """
    
    @staticmethod
    def select_class(
        triggers: Tuple[EscalationTrigger, ...],
        context: EscalationContext
    ) -> EscalationClass:
        """
        Select escalation class based on triggers and policy.
        
        Selection logic:
        1. Check policy preferences
        2. Match trigger types to appropriate classes
        3. Consider risk tolerance
        4. Return most appropriate class
        """
        if not triggers:
            # No triggers - should not escalate, but if forced, defer
            return EscalationClass.DEFER_AND_MONITOR
        
        policy = context.active_policy
        
        # Get trigger types
        trigger_types = set(t.trigger_type for t in triggers)
        max_severity = max(t.severity_score for t in triggers)
        
        # HARD_DEADLOCK → depends on policy risk tolerance
        if EscalationTriggerType.HARD_DEADLOCK in trigger_types:
            if policy.risk_tolerance < 0.3:
                # Conservative: fail closed or human review
                if EscalationClass.FAIL_CLOSED in policy.preferred_escalation_classes:
                    return EscalationClass.FAIL_CLOSED
                return EscalationClass.HUMAN_REVIEW
            elif policy.risk_tolerance > 0.7:
                # Aggressive: try internal arbiter
                if EscalationClass.INTERNAL_ARBITER in policy.preferred_escalation_classes:
                    return EscalationClass.INTERNAL_ARBITER
                return EscalationClass.FAIL_OPEN
            else:
                # Balanced: policy engine or defer
                if EscalationClass.POLICY_ENGINE in policy.preferred_escalation_classes:
                    return EscalationClass.POLICY_ENGINE
                return EscalationClass.DEFER_AND_MONITOR
        
        # POLICY_VIOLATION → policy engine
        if EscalationTriggerType.POLICY_CONSTRAINT_VIOLATION in trigger_types:
            if EscalationClass.POLICY_ENGINE in policy.preferred_escalation_classes:
                return EscalationClass.POLICY_ENGINE
            return EscalationClass.HUMAN_REVIEW
        
        # SYSTEM_INTEGRITY_THREAT → fail closed or human
        if EscalationTriggerType.SYSTEM_INTEGRITY_THREAT in trigger_types:
            if policy.risk_tolerance < 0.5:
                return EscalationClass.FAIL_CLOSED
            return EscalationClass.HUMAN_REVIEW
        
        # CONFIDENCE_COLLAPSE → human review
        if EscalationTriggerType.CONFIDENCE_COLLAPSE in trigger_types:
            if EscalationClass.HUMAN_REVIEW in policy.preferred_escalation_classes:
                return EscalationClass.HUMAN_REVIEW
            return EscalationClass.DEFER_AND_MONITOR
        
        # SEVERITY_THRESHOLD_EXCEEDED → depends on severity level
        if EscalationTriggerType.SEVERITY_THRESHOLD_EXCEEDED in trigger_types:
            if max_severity > 0.9:
                # Critical severity
                if policy.risk_tolerance < 0.4:
                    return EscalationClass.FAIL_CLOSED
                return EscalationClass.HUMAN_REVIEW
            elif max_severity > 0.7:
                # High severity
                if EscalationClass.INTERNAL_ARBITER in policy.preferred_escalation_classes:
                    return EscalationClass.INTERNAL_ARBITER
                return EscalationClass.POLICY_ENGINE
            else:
                # Moderate severity
                return EscalationClass.DEFER_AND_MONITOR
        
        # Default: use first preferred class from policy
        if policy.preferred_escalation_classes:
            return policy.preferred_escalation_classes[0]
        
        # Ultimate fallback: defer
        return EscalationClass.DEFER_AND_MONITOR


# =============================================================================
# AUTHORITY TRANSFER BUILDER
# =============================================================================

class AuthorityTransferBuilder:
    """
    Builds explicit authority transfer specifications.
    """
    
    @staticmethod
    def build_transfer(
        escalation_class: EscalationClass,
        context: EscalationContext,
        triggers: Tuple[EscalationTrigger, ...]
    ) -> AuthorityTransfer:
        """
        Build authority transfer specification.
        """
        current_auth = context.current_authority
        target_auth = AuthorityTransferBuilder._determine_target_authority(
            escalation_class,
            context
        )
        
        scope_description = AuthorityTransferBuilder._build_scope_description(
            escalation_class,
            triggers,
            context
        )
        
        decision_boundaries = AuthorityTransferBuilder._define_decision_boundaries(
            escalation_class,
            context
        )
        
        constraints = context.active_constraints
        
        reversible, reentry_conditions = AuthorityTransferBuilder._build_reentry_conditions(
            escalation_class,
            triggers
        )
        
        timeout_duration, timeout_action = AuthorityTransferBuilder._determine_timeout(
            escalation_class,
            context.active_policy
        )
        
        justification = AuthorityTransferBuilder._build_justification(
            escalation_class,
            triggers
        )
        
        risk_acceptance = ""
        if escalation_class == EscalationClass.FAIL_OPEN:
            risk_acceptance = "Risk accepted: System will act despite unresolved conflicts"
        
        return AuthorityTransfer(
            transfer_id=generate_transfer_id(),
            transfer_timestamp=datetime.now(timezone.utc),
            from_authority=current_auth,
            to_authority=target_auth,
            scope_description=scope_description,
            decision_boundaries=decision_boundaries,
            constraints=constraints,
            reversible=reversible,
            reentry_conditions=reentry_conditions,
            timeout_duration=timeout_duration,
            timeout_action=timeout_action,
            justification=justification,
            risk_acceptance=risk_acceptance,
        )
    
    @staticmethod
    def _determine_target_authority(
        escalation_class: EscalationClass,
        context: EscalationContext
    ) -> AuthorityLevel:
        """Determine target authority level."""
        mapping = {
            EscalationClass.INTERNAL_ARBITER: AuthorityLevel.INTERNAL_ARBITER,
            EscalationClass.POLICY_ENGINE: AuthorityLevel.POLICY_ENGINE,
            EscalationClass.HUMAN_REVIEW: AuthorityLevel.HUMAN_OPERATOR,
            EscalationClass.DEFER_AND_MONITOR: context.current_authority,  # No transfer
            EscalationClass.FAIL_CLOSED: context.current_authority,  # No transfer
            EscalationClass.FAIL_OPEN: context.current_authority,  # No transfer
        }
        
        target = mapping.get(escalation_class, AuthorityLevel.HUMAN_OPERATOR)
        
        # Check policy allows this
        if not context.active_policy.allows_authority_level(target):
            # Fallback to allowed authority
            allowed = context.active_policy.allowed_authorities
            if allowed:
                # Pick highest allowed authority
                return max(allowed, key=lambda a: list(AuthorityLevel).index(a))
            return AuthorityLevel.HUMAN_OPERATOR
        
        return target
    
    @staticmethod
    def _build_scope_description(
        escalation_class: EscalationClass,
        triggers: Tuple[EscalationTrigger, ...],
        context: EscalationContext
    ) -> str:
        """Build human-readable scope description."""
        conflict_count = len(context.conflict_ids)
        trigger_summary = ", ".join(t.trigger_type.value for t in triggers[:2])
        
        descriptions = {
            EscalationClass.INTERNAL_ARBITER: (
                f"Internal arbiter to resolve {conflict_count} conflict(s) "
                f"with constraints: {trigger_summary}"
            ),
            EscalationClass.POLICY_ENGINE: (
                f"Policy engine to evaluate {conflict_count} conflict(s) "
                f"for compliance with organizational rules"
            ),
            EscalationClass.HUMAN_REVIEW: (
                f"Human review required for {conflict_count} conflict(s) "
                f"due to: {trigger_summary}"
            ),
            EscalationClass.DEFER_AND_MONITOR: (
                f"Defer decision on {conflict_count} conflict(s) "
                f"and monitor for condition changes"
            ),
            EscalationClass.FAIL_CLOSED: (
                f"Fail closed: refuse action on {conflict_count} conflict(s) "
                f"until safe resolution path identified"
            ),
            EscalationClass.FAIL_OPEN: (
                f"Fail open: accept risk and proceed with {conflict_count} conflict(s) "
                f"with documented risk acceptance"
            ),
        }
        
        return descriptions.get(
            escalation_class,
            f"Escalate {conflict_count} conflicts"
        )
    
    @staticmethod
    def _define_decision_boundaries(
        escalation_class: EscalationClass,
        context: EscalationContext
    ) -> FrozenSet[str]:
        """Define what decisions are allowed."""
        boundaries = set()
        
        if escalation_class == EscalationClass.INTERNAL_ARBITER:
            boundaries.add("select_winning_entity")
            boundaries.add("apply_tie_breaker")
            boundaries.add("adjust_weights")
        
        elif escalation_class == EscalationClass.POLICY_ENGINE:
            boundaries.add("evaluate_compliance")
            boundaries.add("apply_policy_rules")
            boundaries.add("escalate_further_if_needed")
        
        elif escalation_class == EscalationClass.HUMAN_REVIEW:
            boundaries.add("make_final_decision")
            boundaries.add("override_system_recommendation")
            boundaries.add("escalate_to_manager")
        
        elif escalation_class == EscalationClass.DEFER_AND_MONITOR:
            boundaries.add("wait_for_condition_change")
            boundaries.add("reevaluate_periodically")
        
        elif escalation_class == EscalationClass.FAIL_CLOSED:
            boundaries.add("refuse_action")
            boundaries.add("log_refusal")
        
        elif escalation_class == EscalationClass.FAIL_OPEN:
            boundaries.add("proceed_with_risk")
            boundaries.add("log_risk_acceptance")
        
        return frozenset(boundaries)
    
    @staticmethod
    def _build_reentry_conditions(
        escalation_class: EscalationClass,
        triggers: Tuple[EscalationTrigger, ...]
    ) -> Tuple[bool, Tuple[str, ...]]:
        """Build reentry conditions for reversibility."""
        # FAIL_OPEN is not reversible (action taken)
        if escalation_class == EscalationClass.FAIL_OPEN:
            return False, tuple()
        
        # FAIL_CLOSED is fully reversible
        if escalation_class == EscalationClass.FAIL_CLOSED:
            conditions = (
                "Conflict resolved by external means",
                "New information invalidates conflict",
                "Policy rules updated to allow action",
            )
            return True, conditions
        
        # DEFER_AND_MONITOR is fully reversible
        if escalation_class == EscalationClass.DEFER_AND_MONITOR:
            conditions = (
                "Confidence restored above threshold",
                "Deadlock resolved",
                "New entity with higher confidence emerges",
            )
            return True, conditions
        
        # Others are conditionally reversible
        conditions = []
        
        for trigger in triggers:
            if trigger.trigger_type == EscalationTriggerType.HARD_DEADLOCK:
                conditions.append("Deadlock resolved with valid path")
            elif trigger.trigger_type == EscalationTriggerType.CONFIDENCE_COLLAPSE:
                conditions.append(f"Confidence restored above {trigger.threshold_value:.2f}")
            elif trigger.trigger_type == EscalationTriggerType.SEVERITY_THRESHOLD_EXCEEDED:
                conditions.append(f"Severity reduced below {trigger.threshold_value:.2f}")
            elif trigger.trigger_type == EscalationTriggerType.POLICY_CONSTRAINT_VIOLATION:
                conditions.append("Policy violation remediated")
        
        return len(conditions) > 0, tuple(conditions)
    
    @staticmethod
    def _determine_timeout(
        escalation_class: EscalationClass,
        policy: EscalationPolicy
    ) -> Tuple[Optional[timedelta], Optional[str]]:
        """Determine timeout for escalation."""
        if escalation_class == EscalationClass.DEFER_AND_MONITOR:
            return policy.max_defer_duration, "reevaluate_triggers"
        
        if escalation_class == EscalationClass.HUMAN_REVIEW:
            return policy.max_human_response_time, "escalate_to_manager"
        
        # No timeout for others
        return None, None
    
    @staticmethod
    def _build_justification(
        escalation_class: EscalationClass,
        triggers: Tuple[EscalationTrigger, ...]
    ) -> str:
        """Build justification for escalation."""
        trigger_summary = "; ".join(t.evidence_summary for t in triggers)
        
        return (
            f"Escalation to {escalation_class.value} justified by: {trigger_summary}"
        )


# =============================================================================
# REENTRY CONDITION BUILDER
# =============================================================================

class ReentryConditionBuilder:
    """
    Builds structured reentry conditions for escalation reversal.
    """
    
    @staticmethod
    def build_conditions(
        escalation_class: EscalationClass,
        triggers: Tuple[EscalationTrigger, ...],
        context: EscalationContext
    ) -> Tuple[ReentryCondition, ...]:
        """Build structured reentry conditions."""
        conditions = []
        
        # Build condition for each trigger
        for trigger in triggers:
            condition = ReentryConditionBuilder._build_condition_for_trigger(
                trigger,
                context
            )
            if condition:
                conditions.append(condition)
        
        # Add general condition for all escalation classes
        general_condition = ReentryConditionBuilder._build_general_condition(
            escalation_class
        )
        if general_condition:
            conditions.append(general_condition)
        
        return tuple(conditions)
    
    @staticmethod
    def _build_condition_for_trigger(
        trigger: EscalationTrigger,
        context: EscalationContext
    ) -> Optional[ReentryCondition]:
        """Build reentry condition for specific trigger."""
        condition_id = f"REENTRY-{trigger.trigger_type.value}-{trigger.evidence_hash[:8]}"
        
        if trigger.trigger_type == EscalationTriggerType.HARD_DEADLOCK:
            return ReentryCondition(
                condition_id=condition_id,
                condition_type="deadlock_resolved",
                description="Hard deadlock must be resolved or broken",
                check_function="check_deadlock_resolved",
                check_parameters={"deadlock_ids": list(trigger.deadlock_ids)},
                confidence_threshold=0.7,
                minimum_wait_time=timedelta(minutes=5),
                reevaluation_interval=timedelta(minutes=10),
            )
        
        elif trigger.trigger_type == EscalationTriggerType.SEVERITY_THRESHOLD_EXCEEDED:
            return ReentryCondition(
                condition_id=condition_id,
                condition_type="severity_reduced",
                description=f"Severity must drop below {trigger.threshold_value:.2f}",
                check_function="check_severity_threshold",
                check_parameters={"threshold": trigger.threshold_value},
                severity_threshold=trigger.threshold_value,
                minimum_wait_time=timedelta(minutes=1),
                reevaluation_interval=timedelta(minutes=5),
            )
        
        elif trigger.trigger_type == EscalationTriggerType.CONFIDENCE_COLLAPSE:
            return ReentryCondition(
                condition_id=condition_id,
                condition_type="confidence_restored",
                description=f"Confidence must rise above {trigger.threshold_value:.2f}",
                check_function="check_confidence_threshold",
                check_parameters={"threshold": trigger.threshold_value},
                confidence_threshold=trigger.threshold_value,
                minimum_wait_time=timedelta(minutes=1),
                reevaluation_interval=timedelta(minutes=5),
            )
        
        elif trigger.trigger_type == EscalationTriggerType.POLICY_CONSTRAINT_VIOLATION:
            return ReentryCondition(
                condition_id=condition_id,
                condition_type="policy_violation_fixed",
                description="Policy violation must be remediated",
                check_function="check_policy_compliance",
                check_parameters={"constraint_ids": list(trigger.constraint_ids)},
                minimum_wait_time=timedelta(minutes=5),
                reevaluation_interval=timedelta(minutes=15),
            )
        
        return None
    
    @staticmethod
    def _build_general_condition(
        escalation_class: EscalationClass
    ) -> Optional[ReentryCondition]:
        """Build general reentry condition."""
        if escalation_class == EscalationClass.FAIL_CLOSED:
            return ReentryCondition(
                condition_id="REENTRY-FAIL_CLOSED-GENERAL",
                condition_type="safe_path_identified",
                description="Safe resolution path must be identified",
                check_function="check_safe_resolution_exists",
                check_parameters={},
                confidence_threshold=0.8,
                reevaluation_interval=timedelta(hours=1),
            )
        
        return None


# =============================================================================
# MAIN ESCALATION ENGINE
# =============================================================================

class EscalationEngine:
    """
    Main orchestrator for escalation decisions.
    Coordinates trigger evaluation, class selection, and transfer building.
    """
    
    def __init__(
        self,
        default_policy: Optional[EscalationPolicy] = None,
        policy: Optional[EscalationPolicy] = None,
    ):
        # Support both 'policy' and 'default_policy' parameter names
        self.default_policy = policy or default_policy or BALANCED_POLICY
        self.escalation_history: List[EscalationDecision] = []
    
    @property
    def policy(self) -> EscalationPolicy:
        """Alias for default_policy (for backward compatibility)."""
        return self.default_policy
    
    def evaluate_triggers(self, context: EscalationContext) -> List[EscalationTrigger]:
        """
        Alias for evaluate_escalation_need (for backward compatibility).
        Returns just the list of triggers, not the boolean.
        """
        _, triggers = self.evaluate_escalation_need(context)
        return list(triggers)
    
    def decide_escalation(
        self,
        context: EscalationContext
    ) -> Optional[EscalationDecision]:
        """
        Alias for make_escalation_decision (for backward compatibility).
        """
        return self.make_escalation_decision(context)
    
    def evaluate_escalation_need(
        self,
        context: EscalationContext
    ) -> Tuple[bool, Tuple[EscalationTrigger, ...]]:
        """
        Evaluate if escalation is needed.
        
        Returns:
            (should_escalate, triggers)
        """
        triggers = TriggerEvaluator.evaluate_all_triggers(context)
        
        should_escalate = len(triggers) > 0
        
        return should_escalate, triggers
    
    def make_escalation_decision(
        self,
        context: EscalationContext
    ) -> Optional[EscalationDecision]:
        """
        Make complete escalation decision.
        
        Returns:
            EscalationDecision if escalation needed, None otherwise
        """
        start_time = time.perf_counter()
        
        # Check if escalation loop
        if self._detect_escalation_loop(context):
            # Build escalation loop trigger
            loop_trigger = self._build_escalation_loop_trigger(context)
            triggers = (loop_trigger,)
            escalation_class = EscalationClass.FAIL_CLOSED
        else:
            # Evaluate normal triggers
            should_escalate, triggers = self.evaluate_escalation_need(context)
            
            if not should_escalate:
                return None
            
            # Select escalation class
            escalation_class = EscalationClassSelector.select_class(triggers, context)
        
        # Build authority transfer
        authority_transfer = AuthorityTransferBuilder.build_transfer(
            escalation_class,
            context,
            triggers
        )
        
        # Build reentry conditions
        reentry_conditions = ReentryConditionBuilder.build_conditions(
            escalation_class,
            triggers,
            context
        )
        
        # Determine reversibility
        reversibility_status = determine_reversibility(
            escalation_class,
            len(reentry_conditions) > 0
        )
        
        # Compute risk
        max_severity = max(t.severity_score for t in triggers)
        risk_level = compute_escalation_risk(
            escalation_class,
            max_severity,
            authority_transfer.to_authority
        )
        
        # Build compliance notes
        compliance_notes = self._build_compliance_notes(
            escalation_class,
            triggers,
            context
        )
        
        # Build scope description
        scope_of_decision = authority_transfer.scope_description
        
        end_time = time.perf_counter()
        duration_ms = int((end_time - start_time) * 1000)
        
        # Create decision
        decision = EscalationDecision(
            escalation_id=generate_escalation_id(),
            escalation_class=escalation_class,
            decision_timestamp=datetime.now(timezone.utc),
            triggers=triggers,
            authority_transfer=authority_transfer,
            scope_of_decision=scope_of_decision,
            affected_conflicts=context.conflict_ids,
            affected_entities=frozenset(),  # Could extract from context
            reversibility_status=reversibility_status,
            reentry_conditions=reentry_conditions,
            risk_level=risk_level,
            compliance_notes=compliance_notes,
            decision_duration_ms=duration_ms,
        )
        
        # Record in history
        self.escalation_history.append(decision)
        
        return decision
    
    def _detect_escalation_loop(self, context: EscalationContext) -> bool:
        """Detect if we're in an escalation loop."""
        # Handle both int and tuple for backward compatibility
        if isinstance(context.previous_escalations, int):
            return False
        
        if len(context.previous_escalations) < 3:
            return False
        
        # Check if recent escalations are repeating
        recent = context.previous_escalations[-3:]
        
        # If we see the same escalation multiple times, it's a loop
        if len(set(recent)) < len(recent):
            return True
        
        return False
    
    def _build_escalation_loop_trigger(
        self,
        context: EscalationContext
    ) -> EscalationTrigger:
        """Build trigger for escalation loop."""
        evidence_summary = f"Escalation loop detected: {len(context.previous_escalations)} previous escalations"
        evidence_data = f"{context.previous_escalations}"
        evidence_hash = hashlib.sha256(evidence_data.encode()).hexdigest()
        
        return EscalationTrigger(
            trigger_type=EscalationTriggerType.ESCALATION_LOOP,
            trigger_timestamp=datetime.now(timezone.utc),
            evidence_summary=evidence_summary,
            evidence_hash=evidence_hash,
            severity_score=0.9,
            confidence_level=1.0,
            conflict_ids=context.conflict_ids,
            deadlock_ids=frozenset(),
            constraint_ids=frozenset(),
        )
    
    def _build_compliance_notes(
        self,
        escalation_class: EscalationClass,
        triggers: Tuple[EscalationTrigger, ...],
        context: EscalationContext
    ) -> str:
        """Build compliance notes for audit."""
        notes = []
        
        notes.append(f"Escalation class: {escalation_class.value}")
        notes.append(f"Trigger count: {len(triggers)}")
        notes.append(f"Policy: {context.active_policy.policy_name}")
        
        # Check compliance requirements
        for req in context.active_policy.compliance_requirements:
            notes.append(f"Compliance: {req}")
        
        return "; ".join(notes)
    
    def clear_history(self) -> None:
        """Clear escalation history."""
        self.escalation_history.clear()


# =============================================================================
# CONVENIENCE FUNCTIONS
# =============================================================================

def evaluate_escalation(
    context: EscalationContext,
    policy: Optional[EscalationPolicy] = None
) -> Optional[EscalationDecision]:
    """
    Convenience function for escalation evaluation.
    
    Args:
        context: Escalation context
        policy: Optional policy (uses BALANCED_POLICY if not provided)
    
    Returns:
        EscalationDecision if escalation needed, None otherwise
    """
    engine = EscalationEngine(default_policy=policy)
    return engine.make_escalation_decision(context)


def check_escalation_triggers(
    context: EscalationContext
) -> Tuple[bool, Tuple[EscalationTrigger, ...]]:
    """
    Check if any escalation triggers fire.
    
    Args:
        context: Escalation context
    
    Returns:
        (should_escalate, triggers)
    """
    engine = EscalationEngine()
    return engine.evaluate_escalation_need(context)
