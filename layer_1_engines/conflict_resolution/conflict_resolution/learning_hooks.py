"""
Learning Hooks - Suggestion Generation Algorithms

This module implements learning hook algorithms that generate SUGGESTIONS
(not actions) based on observed outcomes.

ARCHITECTURE PRINCIPLE:
Learning hooks OBSERVE and SUGGEST, they never ACT.
- Hooks generate suggestions based on evidence
- Suggestions require explicit approval
- No automatic rule mutation
- No extrapolation beyond evidence

WHAT LEARNING HOOKS DO:
1. Observe outcomes and deviations
2. Generate bounded, explainable suggestions
3. Track reliability statistics
4. Signal patterns (not causality)

WHAT LEARNING HOOKS DO NOT DO:
1. Apply changes automatically
2. Predict future outcomes
3. Infer causality
4. Smooth or collapse data
5. Generalize beyond identical contexts

Author: ITT++ Deterministic Decision Engine
Version: 1.0.0
"""

from typing import List, Dict, Optional, Set, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
import math

from .learning_models import (
    LearningEvent,
    LearningHookType,
    LearningSuggestion,
    ObservedOutcome,
    ExpectedOutcome,
    OutcomeComparison,
    EntityReliabilityRecord,
    EscalationFeedbackRecord,
    ReversalSignal,
    LearningConfig,
    LearningScopeType,
    OutcomeType,
    ApprovalStatus,
    generate_learning_event_id,
    generate_suggestion_id,
    compute_deviation_score,
    bound_adjustment,
    BALANCED_LEARNING,
)

from .outcome_memory import OutcomeMemory


# ============================================================================
# LEARNING HOOK GENERATORS
# ============================================================================

class OutcomeRecordHook:
    """
    Hook for recording observed outcomes.
    
    DESIGN PRINCIPLE:
    This hook RECORDS ONLY - no analysis, no suggestions.
    Pure observation.
    """
    
    @staticmethod
    def record_outcome(
        resolution_id: str,
        outcome_type: OutcomeType,
        outcome_data: Dict[str, any],
        observer_id: str,
        verified: bool = False
    ) -> ObservedOutcome:
        """
        Record an observed outcome.
        
        Args:
            resolution_id: Which resolution led to this outcome
            outcome_type: Type of outcome observed
            outcome_data: Raw outcome data
            observer_id: Who/what observed this
            verified: Whether observation has been verified
        
        Returns:
            ObservedOutcome record
        """
        observation_id = f"observation_{resolution_id}_{datetime.utcnow().isoformat()}"
        
        return ObservedOutcome(
            observation_id=observation_id,
            observation_timestamp=datetime.utcnow(),
            outcome_type=outcome_type,
            outcome_data=outcome_data,
            resolution_id=resolution_id,
            observer_id=observer_id,
            verified=verified,
        )


class ExpectationComparisonHook:
    """
    Hook for comparing expected vs observed outcomes.
    
    DESIGN PRINCIPLE:
    This hook computes DELTA ONLY - no explanation of why.
    """
    
    @staticmethod
    def compare_outcomes(
        expected: ExpectedOutcome,
        observed: ObservedOutcome
    ) -> OutcomeComparison:
        """
        Compare expected vs observed outcomes.
        
        DESIGN PRINCIPLE:
        We compute the MAGNITUDE of deviation, not the CAUSE.
        
        Returns:
            OutcomeComparison with deviation metrics
        """
        comparison_id = f"comparison_{expected.expectation_id}_{observed.observation_id}"
        
        # Compute deviation
        deviation = compute_deviation_score(expected, observed)
        
        # Determine if matched
        outcome_matched = (expected.expected_outcome_type == observed.outcome_type)
        
        # Determine deviation direction
        if not outcome_matched:
            deviation_direction = "different_type"
        elif deviation > 0.5:
            deviation_direction = "over_predicted"
        elif deviation < -0.5:
            deviation_direction = "under_predicted"
        else:
            deviation_direction = "close_match"
        
        return OutcomeComparison(
            comparison_id=comparison_id,
            comparison_timestamp=datetime.utcnow(),
            expected=expected,
            observed=observed,
            deviation_score=abs(deviation),
            deviation_breakdown={},  # Would be computed per metric
            outcome_matched=outcome_matched,
            deviation_direction=deviation_direction,
        )
    
    @staticmethod
    def generate_comparison_event(
        comparison: OutcomeComparison,
        affected_entities: List[str]
    ) -> LearningEvent:
        """
        Generate learning event from outcome comparison.
        
        Args:
            comparison: The outcome comparison
            affected_entities: Entities involved
        
        Returns:
            LearningEvent
        """
        event_id = generate_learning_event_id(
            comparison.expected.resolution_id,
            LearningHookType.EXPECTATION_COMPARISON,
            datetime.utcnow()
        )
        
        return LearningEvent(
            learning_event_id=event_id,
            event_timestamp=datetime.utcnow(),
            hook_type=LearningHookType.EXPECTATION_COMPARISON,
            source_resolution_id=comparison.expected.resolution_id,
            affected_entities=affected_entities,
            observed_outcome=comparison.observed,
            expected_outcome=comparison.expected,
            outcome_comparison=comparison,
            deviation_score=comparison.deviation_score,
            learning_scope=LearningScopeType.LOCAL,
            reversible=True,
            audit_link="",
        )


class ConfidenceAdjustmentHook:
    """
    Hook for generating confidence adjustment suggestions.
    
    DESIGN PRINCIPLE:
    This hook SUGGESTS adjustments, it does NOT apply them.
    All suggestions are bounded and explainable.
    """
    
    def __init__(self, config: LearningConfig = BALANCED_LEARNING):
        self.config = config
    
    def generate_confidence_adjustment(
        self,
        entity_id: str,
        current_confidence: float,
        memory: OutcomeMemory,
        time_window: Optional[timedelta] = None
    ) -> Optional[LearningSuggestion]:
        """
        Generate confidence adjustment suggestion for an entity.
        
        ALGORITHM:
        1. Compute historical accuracy
        2. Compare to current confidence
        3. Suggest adjustment if gap exceeds threshold
        4. Bound adjustment to safe limits
        
        Args:
            entity_id: Entity to analyze
            current_confidence: Current confidence value
            memory: Outcome memory with historical data
            time_window: Optional time window for analysis
        
        Returns:
            LearningSuggestion if adjustment warranted, None otherwise
        """
        # Compute historical accuracy
        correct, total, accuracy = memory.compute_entity_accuracy(
            entity_id,
            time_window
        )
        
        # Need minimum observations
        if total < self.config.min_observation_count:
            return None
        
        # Compute suggested confidence
        # (historical accuracy is a better estimate than current confidence)
        gap = accuracy - current_confidence
        
        # Only suggest if gap is significant
        if abs(gap) < 0.05:  # Threshold: 5% difference
            return None
        
        # Bound the adjustment
        adjustment = bound_adjustment(
            current_confidence,
            gap * 0.5,  # Conservative: only adjust halfway
            self.config.max_confidence_adjustment
        )
        
        suggested_value = current_confidence + (adjustment - current_confidence)
        
        # Generate suggestion
        suggestion_id = generate_suggestion_id(
            f"confidence_adjustment_{entity_id}",
            entity_id
        )
        
        # Supporting evidence
        supporting_events = [
            e.learning_event_id for e in memory.get_learning_events_for_entity(entity_id)
        ][:10]  # Limit to 10 most recent
        
        return LearningSuggestion(
            suggestion_id=suggestion_id,
            suggestion_timestamp=datetime.utcnow(),
            source_learning_event_id="aggregate",  # Based on multiple events
            change_type="confidence_adjustment",
            target_entity_id=entity_id,
            current_value=current_confidence,
            suggested_value=suggested_value,
            change_magnitude=abs(suggested_value - current_confidence),
            justification=f"Historical accuracy ({accuracy:.2%}) differs from confidence ({current_confidence:.2%}) based on {total} observations",
            supporting_evidence=supporting_events,
            bounded=True,
            min_value=max(0.0, suggested_value - 0.1),
            max_value=min(1.0, suggested_value + 0.1),
            explainability_score=0.9,  # High explainability (based on direct evidence)
        )


class ReliabilityUpdateHook:
    """
    Hook for tracking entity reliability over time.
    
    DESIGN PRINCIPLE:
    This hook tracks DESCRIPTIVE statistics, not PREDICTIVE models.
    We count what happened, we don't forecast.
    """
    
    @staticmethod
    def compute_reliability_record(
        entity_id: str,
        entity_type: str,
        memory: OutcomeMemory,
        time_window: Optional[timedelta] = None
    ) -> EntityReliabilityRecord:
        """
        Compute reliability statistics for an entity.
        
        Args:
            entity_id: Entity to analyze
            entity_type: Type of entity
            memory: Outcome memory with historical data
            time_window: Optional time window
        
        Returns:
            EntityReliabilityRecord with statistics
        """
        # Define observation window
        end_time = datetime.utcnow()
        start_time = end_time - time_window if time_window else memory.creation_timestamp
        
        # Get learning events
        events = memory.get_learning_events_for_entity(entity_id)
        
        # Filter by time window
        events = [e for e in events if start_time <= e.event_timestamp <= end_time]
        
        # Count correct vs incorrect
        correct = 0
        incorrect = 0
        deviations = []
        
        for event in events:
            if event.hook_type == LearningHookType.EXPECTATION_COMPARISON:
                if event.outcome_comparison:
                    if event.outcome_comparison.outcome_matched:
                        correct += 1
                    else:
                        incorrect += 1
                    deviations.append(event.deviation_score)
        
        total = correct + incorrect
        accuracy_rate = correct / total if total > 0 else 0.0
        
        # Compute deviation statistics
        mean_deviation = sum(deviations) / len(deviations) if deviations else 0.0
        sorted_deviations = sorted(deviations)
        median_deviation = (
            sorted_deviations[len(sorted_deviations) // 2]
            if sorted_deviations else 0.0
        )
        
        # Standard deviation
        if len(deviations) > 1:
            variance = sum((d - mean_deviation) ** 2 for d in deviations) / len(deviations)
            deviation_std = math.sqrt(variance)
        else:
            deviation_std = 0.0
        
        # Compute calibration error (placeholder)
        mean_predicted_confidence = 0.5  # Would compute from actual predictions
        calibration_error = abs(accuracy_rate - mean_predicted_confidence)
        
        return EntityReliabilityRecord(
            entity_id=entity_id,
            entity_type=entity_type,
            observation_start=start_time,
            observation_end=end_time,
            observation_count=total,
            correct_predictions=correct,
            incorrect_predictions=incorrect,
            accuracy_rate=accuracy_rate,
            mean_deviation=mean_deviation,
            median_deviation=median_deviation,
            deviation_std=deviation_std,
            mean_predicted_confidence=mean_predicted_confidence,
            mean_actual_accuracy=accuracy_rate,
            calibration_error=calibration_error,
        )


class EscalationFeedbackHook:
    """
    Hook for tracking escalation effectiveness.
    
    DESIGN PRINCIPLE:
    We record correlation, NOT causation.
    "Escalation happened, then outcome X" ≠ "Escalation caused X"
    """
    
    @staticmethod
    def record_escalation_feedback(
        escalation_decision_id: str,
        escalation_class: str,
        resolution_id: str,
        outcome_after_escalation: str,
        outcome_before_escalation: Optional[str] = None
    ) -> EscalationFeedbackRecord:
        """
        Record feedback on escalation effectiveness.
        
        DESIGN PRINCIPLE:
        We note what happened, not why it happened.
        
        Args:
            escalation_decision_id: ID of escalation decision
            escalation_class: Which escalation pathway was used
            resolution_id: Associated resolution
            outcome_after_escalation: Observed outcome
            outcome_before_escalation: Outcome before escalation (if known)
        
        Returns:
            EscalationFeedbackRecord
        """
        feedback_id = f"escalation_feedback_{escalation_decision_id}_{datetime.utcnow().isoformat()}"
        
        # Compute improvement (if before/after known)
        outcome_improved = None
        improvement_score = 0.0
        
        if outcome_before_escalation and outcome_after_escalation:
            # Simple heuristic: did outcome type improve?
            if outcome_after_escalation == "SUCCESS":
                outcome_improved = True
                improvement_score = 1.0
            elif outcome_after_escalation == "FAILURE":
                outcome_improved = False
                improvement_score = -1.0
        
        return EscalationFeedbackRecord(
            feedback_id=feedback_id,
            feedback_timestamp=datetime.utcnow(),
            escalation_decision_id=escalation_decision_id,
            escalation_class=escalation_class,
            outcome_before_escalation=outcome_before_escalation,
            outcome_after_escalation=outcome_after_escalation,
            outcome_improved=outcome_improved,
            improvement_score=improvement_score,
            resolution_id=resolution_id,
            context_similarity_score=1.0,
        )


class ReversalSignalHook:
    """
    Hook for signaling that prior decisions should be reconsidered.
    
    DESIGN PRINCIPLE:
    This is a FLAG, not a REVERSAL.
    We mark decisions for reconsideration, we DON'T change them.
    """
    
    @staticmethod
    def generate_reversal_signal(
        resolution_id: str,
        strategy: str,
        observed_outcome: ObservedOutcome,
        severity: float = 0.5
    ) -> ReversalSignal:
        """
        Generate a reversal signal for a failed resolution.
        
        Args:
            resolution_id: Resolution to flag
            strategy: Strategy that was used
            observed_outcome: The negative outcome observed
            severity: How important is this signal? (0.0-1.0)
        
        Returns:
            ReversalSignal
        """
        signal_id = f"reversal_{resolution_id}_{datetime.utcnow().isoformat()}"
        
        # Determine reversal reason
        if observed_outcome.outcome_type == OutcomeType.FAILURE:
            reason = "Resolution led to failure outcome"
        elif observed_outcome.outcome_type == OutcomeType.CONTRADICTORY:
            reason = "Resolution produced contradictory outcomes"
        else:
            reason = "Resolution outcome did not match expectations"
        
        return ReversalSignal(
            signal_id=signal_id,
            signal_timestamp=datetime.utcnow(),
            original_resolution_id=resolution_id,
            original_strategy=strategy,
            reversal_reason=reason,
            observed_negative_outcome=observed_outcome,
            applies_to_similar_cases=True,
            severity=severity,
        )


# ============================================================================
# LEARNING HOOK ENGINE
# ============================================================================

class LearningHookEngine:
    """
    Main orchestrator for learning hooks.
    
    DESIGN PRINCIPLE:
    Engine COORDINATES hooks, it doesn't make decisions.
    All suggestions require explicit approval.
    """
    
    def __init__(
        self,
        config: LearningConfig = BALANCED_LEARNING,
        memory: Optional[OutcomeMemory] = None
    ):
        self.config = config
        self.memory = memory or OutcomeMemory()
        
        # Initialize hooks
        self.outcome_record_hook = OutcomeRecordHook()
        self.expectation_comparison_hook = ExpectationComparisonHook()
        self.confidence_adjustment_hook = ConfidenceAdjustmentHook(config)
        self.reliability_update_hook = ReliabilityUpdateHook()
        self.escalation_feedback_hook = EscalationFeedbackHook()
        self.reversal_signal_hook = ReversalSignalHook()
    
    def record_outcome(
        self,
        resolution_id: str,
        outcome_type: OutcomeType,
        outcome_data: Dict[str, any],
        observer_id: str = "system"
    ) -> ObservedOutcome:
        """
        Record an observed outcome.
        
        Args:
            resolution_id: Which resolution led to this
            outcome_type: Type of outcome
            outcome_data: Raw outcome data
            observer_id: Who observed this
        
        Returns:
            ObservedOutcome
        """
        outcome = self.outcome_record_hook.record_outcome(
            resolution_id,
            outcome_type,
            outcome_data,
            observer_id
        )
        
        self.memory.record_observed_outcome(outcome)
        
        # Generate learning event
        if LearningHookType.OUTCOME_RECORD in self.config.enabled_hook_types:
            event = LearningEvent(
                learning_event_id=generate_learning_event_id(
                    resolution_id,
                    LearningHookType.OUTCOME_RECORD,
                    datetime.utcnow()
                ),
                event_timestamp=datetime.utcnow(),
                hook_type=LearningHookType.OUTCOME_RECORD,
                source_resolution_id=resolution_id,
                affected_entities=[],
                observed_outcome=outcome,
                learning_scope=LearningScopeType.LOCAL,
                reversible=True,
            )
            self.memory.record_learning_event(event)
        
        return outcome
    
    def compare_with_expectation(
        self,
        resolution_id: str,
        expected_outcome: ExpectedOutcome,
        observed_outcome: ObservedOutcome,
        affected_entities: List[str]
    ) -> OutcomeComparison:
        """
        Compare expected vs observed outcome and generate learning event.
        
        Args:
            resolution_id: Resolution being analyzed
            expected_outcome: What was expected
            observed_outcome: What was observed
            affected_entities: Entities involved
        
        Returns:
            OutcomeComparison
        """
        comparison = self.expectation_comparison_hook.compare_outcomes(
            expected_outcome,
            observed_outcome
        )
        
        self.memory.record_outcome_comparison(comparison)
        
        # Generate learning event
        if LearningHookType.EXPECTATION_COMPARISON in self.config.enabled_hook_types:
            event = self.expectation_comparison_hook.generate_comparison_event(
                comparison,
                affected_entities
            )
            self.memory.record_learning_event(event)
        
        return comparison
    
    def generate_confidence_suggestions(
        self,
        entity_ids: List[str],
        current_confidences: Dict[str, float],
        time_window: Optional[timedelta] = None
    ) -> List[LearningSuggestion]:
        """
        Generate confidence adjustment suggestions for entities.
        
        DESIGN PRINCIPLE:
        Generates SUGGESTIONS only, never applies changes.
        
        Args:
            entity_ids: Entities to analyze
            current_confidences: Current confidence values
            time_window: Optional time window for analysis
        
        Returns:
            List of suggestions (may be empty)
        """
        if LearningHookType.CONFIDENCE_ADJUSTMENT_SUGGESTION not in self.config.enabled_hook_types:
            return []
        
        suggestions = []
        
        for entity_id in entity_ids:
            current_confidence = current_confidences.get(entity_id, 0.5)
            
            suggestion = self.confidence_adjustment_hook.generate_confidence_adjustment(
                entity_id,
                current_confidence,
                self.memory,
                time_window
            )
            
            if suggestion:
                self.memory.record_suggestion(suggestion)
                suggestions.append(suggestion)
        
        return suggestions
    
    def update_reliability_records(
        self,
        entity_ids: List[str],
        entity_types: Dict[str, str],
        time_window: Optional[timedelta] = None
    ) -> List[EntityReliabilityRecord]:
        """
        Update reliability records for entities.
        
        Args:
            entity_ids: Entities to update
            entity_types: Entity type mapping
            time_window: Optional time window
        
        Returns:
            List of reliability records
        """
        if LearningHookType.RELIABILITY_UPDATE not in self.config.enabled_hook_types:
            return []
        
        records = []
        
        for entity_id in entity_ids:
            entity_type = entity_types.get(entity_id, "unknown")
            
            record = self.reliability_update_hook.compute_reliability_record(
                entity_id,
                entity_type,
                self.memory,
                time_window
            )
            
            self.memory.record_reliability_update(record)
            records.append(record)
        
        return records
    
    def record_escalation_feedback(
        self,
        escalation_decision_id: str,
        escalation_class: str,
        resolution_id: str,
        outcome: str
    ) -> EscalationFeedbackRecord:
        """
        Record feedback on escalation effectiveness.
        
        Args:
            escalation_decision_id: Escalation decision ID
            escalation_class: Escalation pathway used
            resolution_id: Associated resolution
            outcome: Observed outcome
        
        Returns:
            EscalationFeedbackRecord
        """
        if LearningHookType.ESCALATION_FEEDBACK not in self.config.enabled_hook_types:
            return None
        
        feedback = self.escalation_feedback_hook.record_escalation_feedback(
            escalation_decision_id,
            escalation_class,
            resolution_id,
            outcome
        )
        
        self.memory.record_escalation_feedback(feedback)
        
        return feedback
    
    def generate_reversal_signals(
        self,
        resolution_id: str,
        strategy: str,
        observed_outcome: ObservedOutcome
    ) -> Optional[ReversalSignal]:
        """
        Generate reversal signal if outcome was negative.
        
        Args:
            resolution_id: Resolution to flag
            strategy: Strategy that was used
            observed_outcome: Observed outcome
        
        Returns:
            ReversalSignal if outcome warrants reconsideration, None otherwise
        """
        if LearningHookType.REVERSAL_SIGNAL not in self.config.enabled_hook_types:
            return None
        
        # Only generate signal for negative outcomes
        if observed_outcome.outcome_type in [OutcomeType.FAILURE, OutcomeType.CONTRADICTORY]:
            signal = self.reversal_signal_hook.generate_reversal_signal(
                resolution_id,
                strategy,
                observed_outcome
            )
            
            self.memory.record_reversal_signal(signal)
            return signal
        
        return None


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def create_learning_engine(
    config: LearningConfig = BALANCED_LEARNING,
    memory: Optional[OutcomeMemory] = None
) -> LearningHookEngine:
    """Create a learning hook engine."""
    return LearningHookEngine(config=config, memory=memory)


def record_and_learn(
    engine: LearningHookEngine,
    resolution_id: str,
    outcome_type: OutcomeType,
    outcome_data: Dict[str, any],
    affected_entities: List[str]
) -> Dict[str, any]:
    """
    Convenience function to record outcome and generate learning.
    
    Returns:
        Dictionary with recorded outcome and generated suggestions
    """
    # Record outcome
    outcome = engine.record_outcome(resolution_id, outcome_type, outcome_data)
    
    # Generate suggestions (placeholder - would need current confidences)
    suggestions = []
    
    # Generate reliability updates
    entity_types = {e: "agent" for e in affected_entities}
    reliability_records = engine.update_reliability_records(
        affected_entities,
        entity_types
    )
    
    return {
        'outcome': outcome,
        'suggestions': suggestions,
        'reliability_records': reliability_records,
    }
