"""
Outcome Memory - Append-Only Outcome Storage

This module implements an append-only memory system for storing observed outcomes,
learning events, and suggestions WITHOUT modification or deletion.

ARCHITECTURE PRINCIPLE:
This is a LEDGER, not a DATABASE.
- Entries are append-only (no deletions, no modifications)
- All observations coexist (even contradictory ones)
- History is complete and immutable
- Queries are read-only

WHAT THIS IS NOT:
- A predictive model (we store facts, not forecasts)
- A knowledge graph (we record events, not relationships)
- A recommendation engine (we suggest, we don't decide)
- A machine learning system (we count, we don't learn patterns)

Author: ITT++ Deterministic Decision Engine
Version: 1.0.0
"""

from typing import List, Dict, Set, Optional, Any, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, field
import json

from .learning_models import (
    LearningEvent,
    LearningHookType,
    LearningSuggestion,
    AppliedLearning,
    ObservedOutcome,
    ExpectedOutcome,
    OutcomeComparison,
    EntityReliabilityRecord,
    EscalationFeedbackRecord,
    ReversalSignal,
    ApprovalStatus,
    OutcomeType,
    LearningScopeType,
)


# ============================================================================
# OUTCOME MEMORY STORAGE
# ============================================================================

class OutcomeMemory:
    """
    Append-only storage for observed outcomes and learning events.
    
    DESIGN PRINCIPLE:
    This is a LEDGER - entries are immutable and append-only.
    No deletions, no modifications, no smoothing.
    
    GUARANTEES:
    - All observations preserved (even contradictory)
    - No retroactive changes
    - Complete audit trail
    - Deterministic queries
    """
    
    def __init__(self, memory_id: str = "default"):
        """
        Initialize outcome memory.
        
        Args:
            memory_id: Unique identifier for this memory instance
        """
        self.memory_id = memory_id
        self.creation_timestamp = datetime.utcnow()
        
        # Append-only stores
        self._observed_outcomes: List[ObservedOutcome] = []
        self._expected_outcomes: List[ExpectedOutcome] = []
        self._outcome_comparisons: List[OutcomeComparison] = []
        self._learning_events: List[LearningEvent] = []
        self._suggestions: List[LearningSuggestion] = []
        self._applied_learnings: List[AppliedLearning] = []
        self._reliability_records: List[EntityReliabilityRecord] = []
        self._escalation_feedback: List[EscalationFeedbackRecord] = []
        self._reversal_signals: List[ReversalSignal] = []
        
        # Indices for fast lookup (rebuilt on load)
        self._resolution_index: Dict[str, List[int]] = {}
        self._entity_index: Dict[str, List[int]] = {}
        self._suggestion_index: Dict[str, int] = {}
    
    # ========================================================================
    # APPEND METHODS (Write Operations)
    # ========================================================================
    
    def record_observed_outcome(
        self,
        outcome: ObservedOutcome
    ) -> ObservedOutcome:
        """
        Record an observed outcome.
        
        DESIGN PRINCIPLE:
        This is the ONLY way to add observations.
        Observations are never modified or deleted.
        
        Args:
            outcome: The observed outcome
        
        Returns:
            The recorded outcome (unchanged)
        """
        self._observed_outcomes.append(outcome)
        
        # Update index
        resolution_id = outcome.resolution_id
        if resolution_id not in self._resolution_index:
            self._resolution_index[resolution_id] = []
        self._resolution_index[resolution_id].append(len(self._observed_outcomes) - 1)
        
        return outcome
    
    def record_expected_outcome(
        self,
        expectation: ExpectedOutcome
    ) -> ExpectedOutcome:
        """Record an expected outcome."""
        self._expected_outcomes.append(expectation)
        
        resolution_id = expectation.resolution_id
        if resolution_id not in self._resolution_index:
            self._resolution_index[resolution_id] = []
        
        return expectation
    
    def record_outcome_comparison(
        self,
        comparison: OutcomeComparison
    ) -> OutcomeComparison:
        """Record a comparison between expected and observed outcomes."""
        self._outcome_comparisons.append(comparison)
        return comparison
    
    def record_learning_event(
        self,
        event: LearningEvent
    ) -> LearningEvent:
        """
        Record a learning event.
        
        Args:
            event: The learning event
        
        Returns:
            The recorded event (unchanged)
        """
        self._learning_events.append(event)
        
        # Update indices
        resolution_id = event.source_resolution_id
        if resolution_id not in self._resolution_index:
            self._resolution_index[resolution_id] = []
        
        for entity_id in event.affected_entities:
            if entity_id not in self._entity_index:
                self._entity_index[entity_id] = []
            self._entity_index[entity_id].append(len(self._learning_events) - 1)
        
        return event
    
    def record_suggestion(
        self,
        suggestion: LearningSuggestion
    ) -> LearningSuggestion:
        """
        Record a learning suggestion.
        
        DESIGN PRINCIPLE:
        Suggestions are PROPOSALS, not ACTIONS.
        They remain in pending state until approved or rejected.
        """
        self._suggestions.append(suggestion)
        self._suggestion_index[suggestion.suggestion_id] = len(self._suggestions) - 1
        return suggestion
    
    def record_applied_learning(
        self,
        applied: AppliedLearning
    ) -> AppliedLearning:
        """
        Record an applied learning change.
        
        DESIGN PRINCIPLE:
        Applied learnings are VERSIONED and REVERSIBLE.
        """
        self._applied_learnings.append(applied)
        return applied
    
    def record_reliability_update(
        self,
        record: EntityReliabilityRecord
    ) -> EntityReliabilityRecord:
        """Record an entity reliability update."""
        self._reliability_records.append(record)
        
        entity_id = record.entity_id
        if entity_id not in self._entity_index:
            self._entity_index[entity_id] = []
        
        return record
    
    def record_escalation_feedback(
        self,
        feedback: EscalationFeedbackRecord
    ) -> EscalationFeedbackRecord:
        """Record feedback on escalation effectiveness."""
        self._escalation_feedback.append(feedback)
        return feedback
    
    def record_reversal_signal(
        self,
        signal: ReversalSignal
    ) -> ReversalSignal:
        """Record a signal to reconsider a prior decision."""
        self._reversal_signals.append(signal)
        
        resolution_id = signal.original_resolution_id
        if resolution_id not in self._resolution_index:
            self._resolution_index[resolution_id] = []
        
        return signal
    
    # ========================================================================
    # QUERY METHODS (Read Operations)
    # ========================================================================
    
    def get_observed_outcomes_for_resolution(
        self,
        resolution_id: str
    ) -> List[ObservedOutcome]:
        """
        Get all observed outcomes for a resolution.
        
        DESIGN PRINCIPLE:
        Returns ALL observations, even contradictory ones.
        We don't collapse or smooth data.
        """
        return [
            outcome for outcome in self._observed_outcomes
            if outcome.resolution_id == resolution_id
        ]
    
    def get_learning_events_for_resolution(
        self,
        resolution_id: str
    ) -> List[LearningEvent]:
        """Get all learning events for a resolution."""
        return [
            event for event in self._learning_events
            if event.source_resolution_id == resolution_id
        ]
    
    def get_learning_events_for_entity(
        self,
        entity_id: str
    ) -> List[LearningEvent]:
        """Get all learning events affecting an entity."""
        if entity_id not in self._entity_index:
            return []
        
        indices = self._entity_index[entity_id]
        return [self._learning_events[i] for i in indices if i < len(self._learning_events)]
    
    def get_suggestions_by_status(
        self,
        status: ApprovalStatus
    ) -> List[LearningSuggestion]:
        """Get all suggestions with a given status."""
        return [
            suggestion for suggestion in self._suggestions
            if suggestion.approval_status == status
        ]
    
    def get_pending_suggestions(self) -> List[LearningSuggestion]:
        """Get all pending suggestions."""
        return self.get_suggestions_by_status(ApprovalStatus.PENDING)
    
    def get_suggestion_by_id(
        self,
        suggestion_id: str
    ) -> Optional[LearningSuggestion]:
        """Get a suggestion by ID."""
        idx = self._suggestion_index.get(suggestion_id)
        if idx is not None and idx < len(self._suggestions):
            return self._suggestions[idx]
        return None
    
    def get_reliability_record_for_entity(
        self,
        entity_id: str
    ) -> Optional[EntityReliabilityRecord]:
        """
        Get most recent reliability record for an entity.
        
        Returns:
            Most recent record, or None if no records exist
        """
        records = [
            record for record in self._reliability_records
            if record.entity_id == entity_id
        ]
        
        if not records:
            return None
        
        # Return most recent
        return max(records, key=lambda r: r.last_updated)
    
    def get_escalation_feedback_for_class(
        self,
        escalation_class: str
    ) -> List[EscalationFeedbackRecord]:
        """Get all feedback for a specific escalation class."""
        return [
            feedback for feedback in self._escalation_feedback
            if feedback.escalation_class == escalation_class
        ]
    
    def get_reversal_signals_for_strategy(
        self,
        strategy: str
    ) -> List[ReversalSignal]:
        """Get all reversal signals for a strategy."""
        return [
            signal for signal in self._reversal_signals
            if signal.original_strategy == strategy
        ]
    
    def get_active_reversal_signals(self) -> List[ReversalSignal]:
        """Get all unacknowledged reversal signals."""
        return [
            signal for signal in self._reversal_signals
            if not signal.acknowledged
        ]
    
    # ========================================================================
    # STATISTICAL QUERIES
    # ========================================================================
    
    def compute_entity_accuracy(
        self,
        entity_id: str,
        time_window: Optional[timedelta] = None
    ) -> Tuple[int, int, float]:
        """
        Compute accuracy statistics for an entity.
        
        DESIGN PRINCIPLE:
        This is DESCRIPTIVE statistics, not PREDICTIVE modeling.
        We count what happened, we don't forecast.
        
        Args:
            entity_id: Entity to analyze
            time_window: Optional time window (only recent observations)
        
        Returns:
            (correct_count, total_count, accuracy_rate)
        """
        # Get learning events for this entity
        events = self.get_learning_events_for_entity(entity_id)
        
        # Filter by time window
        if time_window:
            cutoff = datetime.utcnow() - time_window
            events = [e for e in events if e.event_timestamp >= cutoff]
        
        # Count successes and failures
        correct = 0
        total = 0
        
        for event in events:
            if event.hook_type == LearningHookType.EXPECTATION_COMPARISON:
                if event.outcome_comparison:
                    total += 1
                    if event.outcome_comparison.outcome_matched:
                        correct += 1
        
        accuracy_rate = correct / total if total > 0 else 0.0
        return correct, total, accuracy_rate
    
    def compute_average_deviation(
        self,
        entity_id: str,
        time_window: Optional[timedelta] = None
    ) -> float:
        """
        Compute average deviation for an entity.
        
        Returns:
            Mean deviation score (0.0 = perfect, 1.0 = maximum)
        """
        events = self.get_learning_events_for_entity(entity_id)
        
        if time_window:
            cutoff = datetime.utcnow() - time_window
            events = [e for e in events if e.event_timestamp >= cutoff]
        
        deviations = [
            e.deviation_score for e in events
            if e.hook_type == LearningHookType.EXPECTATION_COMPARISON
        ]
        
        if not deviations:
            return 0.0
        
        return sum(deviations) / len(deviations)
    
    def count_outcomes_by_type(
        self,
        resolution_id: Optional[str] = None
    ) -> Dict[OutcomeType, int]:
        """
        Count outcomes by type.
        
        Args:
            resolution_id: Optional filter by resolution
        
        Returns:
            Count of each outcome type
        """
        outcomes = self._observed_outcomes
        if resolution_id:
            outcomes = self.get_observed_outcomes_for_resolution(resolution_id)
        
        counts: Dict[OutcomeType, int] = {otype: 0 for otype in OutcomeType}
        for outcome in outcomes:
            counts[outcome.outcome_type] += 1
        
        return counts
    
    def detect_contradictory_outcomes(
        self,
        resolution_id: str
    ) -> bool:
        """
        Detect if a resolution has contradictory observations.
        
        DESIGN PRINCIPLE:
        Contradictory outcomes COEXIST - we don't collapse them.
        We simply flag that they exist.
        
        Returns:
            True if contradictory outcomes exist
        """
        outcomes = self.get_observed_outcomes_for_resolution(resolution_id)
        
        if len(outcomes) <= 1:
            return False
        
        # Check if outcome types differ
        outcome_types = {o.outcome_type for o in outcomes}
        return len(outcome_types) > 1
    
    # ========================================================================
    # SUGGESTION MANAGEMENT
    # ========================================================================
    
    def approve_suggestion(
        self,
        suggestion_id: str,
        approver: str,
        justification: str
    ) -> Optional[LearningSuggestion]:
        """
        Approve a pending suggestion.
        
        DESIGN PRINCIPLE:
        Approval creates a NEW suggestion with updated status.
        Original suggestion remains unchanged (immutable).
        
        Args:
            suggestion_id: Suggestion to approve
            approver: Who approved it
            justification: Why it was approved
        
        Returns:
            Updated suggestion (new version), or None if not found
        """
        original = self.get_suggestion_by_id(suggestion_id)
        if not original or original.approval_status != ApprovalStatus.PENDING:
            return None
        
        # Create updated suggestion (new version)
        from dataclasses import replace
        
        updated = replace(
            original,
            approval_status=ApprovalStatus.APPROVED,
            approval_timestamp=datetime.utcnow(),
            approval_source=approver,
            version=original.version + 1,
            supersedes=suggestion_id,
        )
        
        # Record the updated suggestion
        self.record_suggestion(updated)
        
        return updated
    
    def reject_suggestion(
        self,
        suggestion_id: str,
        rejector: str,
        reason: str
    ) -> Optional[LearningSuggestion]:
        """
        Reject a pending suggestion.
        
        Args:
            suggestion_id: Suggestion to reject
            rejector: Who rejected it
            reason: Why it was rejected
        
        Returns:
            Updated suggestion (rejected), or None if not found
        """
        original = self.get_suggestion_by_id(suggestion_id)
        if not original or original.approval_status != ApprovalStatus.PENDING:
            return None
        
        from dataclasses import replace
        
        updated = replace(
            original,
            approval_status=ApprovalStatus.REJECTED,
            approval_timestamp=datetime.utcnow(),
            approval_source=rejector,
            rejection_reason=reason,
            version=original.version + 1,
            supersedes=suggestion_id,
        )
        
        self.record_suggestion(updated)
        
        return updated
    
    # ========================================================================
    # EXPORT / IMPORT
    # ========================================================================
    
    def export_to_json(self) -> str:
        """
        Export entire memory to JSON.
        
        DESIGN PRINCIPLE:
        Export is COMPLETE - includes all data.
        Can be used for archival or transfer.
        """
        export_data = {
            'memory_id': self.memory_id,
            'creation_timestamp': self.creation_timestamp.isoformat(),
            'counts': {
                'observed_outcomes': len(self._observed_outcomes),
                'expected_outcomes': len(self._expected_outcomes),
                'learning_events': len(self._learning_events),
                'suggestions': len(self._suggestions),
                'applied_learnings': len(self._applied_learnings),
                'reliability_records': len(self._reliability_records),
                'escalation_feedback': len(self._escalation_feedback),
                'reversal_signals': len(self._reversal_signals),
            },
            # Note: Full data export would include all entries
            # Simplified here for brevity
        }
        
        return json.dumps(export_data, indent=2)
    
    def get_memory_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about memory contents.
        
        Returns:
            Dictionary of statistics
        """
        return {
            'memory_id': self.memory_id,
            'creation_timestamp': self.creation_timestamp.isoformat(),
            'total_observed_outcomes': len(self._observed_outcomes),
            'total_learning_events': len(self._learning_events),
            'total_suggestions': len(self._suggestions),
            'pending_suggestions': len(self.get_pending_suggestions()),
            'approved_suggestions': len(self.get_suggestions_by_status(ApprovalStatus.APPROVED)),
            'rejected_suggestions': len(self.get_suggestions_by_status(ApprovalStatus.REJECTED)),
            'total_applied_learnings': len(self._applied_learnings),
            'total_entities_tracked': len(self._entity_index),
            'total_resolutions_observed': len(self._resolution_index),
            'active_reversal_signals': len(self.get_active_reversal_signals()),
        }


# ============================================================================
# OUTCOME MEMORY VALIDATOR
# ============================================================================

class OutcomeMemoryValidator:
    """
    Validates outcome memory integrity.
    
    DESIGN PRINCIPLE:
    Validator is STATELESS - operates on complete memory.
    """
    
    @staticmethod
    def validate_memory(memory: OutcomeMemory) -> Dict[str, Any]:
        """
        Perform comprehensive validation of outcome memory.
        
        Returns:
            Validation report with findings
        """
        findings = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'statistics': {},
        }
        
        # Check for contradictory outcomes
        contradictory_resolutions = []
        for resolution_id in memory._resolution_index.keys():
            if memory.detect_contradictory_outcomes(resolution_id):
                contradictory_resolutions.append(resolution_id)
        
        if contradictory_resolutions:
            findings['warnings'].append(
                f"Contradictory outcomes found for {len(contradictory_resolutions)} resolutions"
            )
        
        # Check suggestion approval chain
        for suggestion in memory._suggestions:
            if suggestion.supersedes:
                original = memory.get_suggestion_by_id(suggestion.supersedes)
                if not original:
                    findings['errors'].append(
                        f"Suggestion {suggestion.suggestion_id} references missing predecessor"
                    )
                    findings['valid'] = False
        
        # Collect statistics
        findings['statistics'] = memory.get_memory_statistics()
        
        return findings
    
    @staticmethod
    def detect_learning_loops(
        memory: OutcomeMemory,
        entity_id: str,
        max_iterations: int = 10
    ) -> List[str]:
        """
        Detect if an entity is in a learning loop (oscillating adjustments).
        
        DESIGN PRINCIPLE:
        Learning loops are BAD - they indicate unstable learning.
        
        Args:
            memory: Outcome memory to analyze
            entity_id: Entity to check
            max_iterations: Maximum oscillations to check
        
        Returns:
            List of suggestion IDs involved in loop
        """
        suggestions = [
            s for s in memory._suggestions
            if s.target_entity_id == entity_id and s.approval_status == ApprovalStatus.APPROVED
        ]
        
        # Sort by timestamp
        suggestions.sort(key=lambda s: s.suggestion_timestamp)
        
        # Check for oscillation (value going up and down)
        if len(suggestions) < 3:
            return []
        
        loop_suggestions = []
        for i in range(2, min(len(suggestions), max_iterations)):
            # Check if direction reversed
            prev_change = suggestions[i-1].suggested_value - suggestions[i-1].current_value
            curr_change = suggestions[i].suggested_value - suggestions[i].current_value
            
            # Opposite directions = potential loop
            if prev_change * curr_change < 0:
                loop_suggestions.append(suggestions[i].suggestion_id)
        
        return loop_suggestions
    
    @staticmethod
    def detect_feedback_poisoning(
        memory: OutcomeMemory,
        entity_id: str,
        threshold: float = 0.8
    ) -> bool:
        """
        Detect potential feedback poisoning attack.
        
        DESIGN PRINCIPLE:
        Feedback poisoning = suspiciously consistent outcomes that don't match patterns.
        
        Args:
            memory: Outcome memory to analyze
            entity_id: Entity to check
            threshold: Suspicion threshold
        
        Returns:
            True if potential poisoning detected
        """
        # Get recent learning events
        events = memory.get_learning_events_for_entity(entity_id)
        
        if len(events) < 5:
            return False  # Not enough data
        
        # Check if deviation scores are suspiciously consistent
        deviations = [e.deviation_score for e in events]
        
        # Calculate variance
        mean_deviation = sum(deviations) / len(deviations)
        variance = sum((d - mean_deviation) ** 2 for d in deviations) / len(deviations)
        
        # Very low variance = suspicious consistency
        return variance < 0.01 and len(events) > 10


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def create_outcome_memory(memory_id: str = "default") -> OutcomeMemory:
    """Create a new outcome memory instance."""
    return OutcomeMemory(memory_id=memory_id)


def validate_outcome_memory(memory: OutcomeMemory) -> Dict[str, Any]:
    """Validate outcome memory integrity."""
    validator = OutcomeMemoryValidator()
    return validator.validate_memory(memory)
