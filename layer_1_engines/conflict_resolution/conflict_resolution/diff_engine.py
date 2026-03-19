"""
Diff Engine - Explainability Diffs for Human Review

This module generates deterministic, human-readable diffs showing
exactly what would change if a suggestion is approved.

DIFF PHILOSOPHY:
- Show before AND after
- Show what changes AND what doesn't
- Quantify risk deltas
- Make diffs replay-safe and deterministic

Author: ITT++ Deterministic Decision Engine - Governance Layer
Version: 1.0.0
"""

from typing import List, Dict, Set, Optional, Tuple
from datetime import datetime
import math

from .approval_models import (
    ValueDiff,
    ScopeDiff,
    RiskDiff,
    ExplainabilityDiff,
    RiskLevel,
    generate_diff_id,
    compute_change_direction,
)

from .learning_models import (
    LearningSuggestion,
    EntityReliabilityRecord,
)


# ============================================================================
# DIFF COMPUTATION
# ============================================================================

class DiffComputer:
    """
    Computes differences between current and proposed states.
    
    DESIGN PRINCIPLE:
    Diffs are DETERMINISTIC. Same inputs always produce same diff.
    """
    
    @staticmethod
    def compute_value_diff(
        entity_id: str,
        entity_type: str,
        property_name: str,
        before_value: float,
        after_value: float,
        min_bound: Optional[float] = None,
        max_bound: Optional[float] = None
    ) -> ValueDiff:
        """
        Compute diff for a single value change.
        
        Args:
            entity_id: Entity being changed
            entity_type: Type of entity
            property_name: Property being changed
            before_value: Current value
            after_value: Proposed value
            min_bound: Minimum allowed value
            max_bound: Maximum allowed value
        
        Returns:
            ValueDiff
        """
        change_magnitude = abs(after_value - before_value)
        change_direction = compute_change_direction(before_value, after_value)
        
        bounded = (min_bound is not None and max_bound is not None)
        
        return ValueDiff(
            entity_id=entity_id,
            entity_type=entity_type,
            property_name=property_name,
            before_value=before_value,
            after_value=after_value,
            change_magnitude=change_magnitude,
            change_direction=change_direction,
            bounded=bounded,
            min_bound=min_bound,
            max_bound=max_bound,
        )
    
    @staticmethod
    def compute_scope_diff(
        affected_entities: List[str],
        all_entities: List[str]
    ) -> ScopeDiff:
        """
        Compute scope of impact.
        
        DESIGN PRINCIPLE:
        Show what DOESN'T change, not just what does.
        
        Args:
            affected_entities: Entities that will change
            all_entities: All entities in system
        
        Returns:
            ScopeDiff
        """
        affected_set = set(affected_entities)
        all_set = set(all_entities)
        unaffected_set = all_set - affected_set
        
        affected_count = len(affected_set)
        unaffected_count = len(unaffected_set)
        total_count = len(all_set)
        
        impact_percentage = (
            (affected_count / total_count) if total_count > 0 else 0.0
        )
        
        return ScopeDiff(
            affected_entities=list(affected_set),
            affected_count=affected_count,
            unaffected_entities=list(unaffected_set),
            unaffected_count=unaffected_count,
            total_entities=total_count,
            impact_percentage=impact_percentage,
        )
    
    @staticmethod
    def compute_risk_diff(
        risk_dimension: str,
        before_metrics: Dict[str, float],
        after_metrics: Dict[str, float]
    ) -> RiskDiff:
        """
        Compute change in risk for a dimension.
        
        Args:
            risk_dimension: Risk dimension (e.g., "accuracy", "bias")
            before_metrics: Metrics before change
            after_metrics: Metrics after change
        
        Returns:
            RiskDiff
        """
        risk_before = before_metrics.get(risk_dimension, 0.5)
        risk_after = after_metrics.get(risk_dimension, 0.5)
        
        risk_delta = risk_after - risk_before
        
        if risk_delta > 0.01:
            risk_direction = "increased"
        elif risk_delta < -0.01:
            risk_direction = "decreased"
        else:
            risk_direction = "unchanged"
        
        return RiskDiff(
            risk_dimension=risk_dimension,
            risk_before=risk_before,
            risk_before_explanation=f"{risk_dimension} risk before: {risk_before:.3f}",
            risk_after=risk_after,
            risk_after_explanation=f"{risk_dimension} risk after: {risk_after:.3f}",
            risk_delta=risk_delta,
            risk_direction=risk_direction,
        )


# ============================================================================
# DIFF GENERATOR
# ============================================================================

class DiffGenerator:
    """
    Generates complete explainability diffs.
    
    DESIGN PRINCIPLE:
    Diffs must be human-readable AND machine-verifiable.
    """
    
    def __init__(self):
        self.computer = DiffComputer()
    
    def generate_suggestion_diff(
        self,
        suggestion: LearningSuggestion,
        all_entities: Optional[List[str]] = None
    ) -> ExplainabilityDiff:
        """
        Generate explainability diff for a learning suggestion.
        
        Args:
            suggestion: Learning suggestion to diff
            all_entities: All entities in system (for scope)
        
        Returns:
            ExplainabilityDiff
        """
        # Compute value diff
        value_diff = self.computer.compute_value_diff(
            entity_id=suggestion.target_entity_id,
            entity_type="entity",
            property_name="confidence",
            before_value=suggestion.current_value,
            after_value=suggestion.suggested_value,
            min_bound=suggestion.min_value,
            max_bound=suggestion.max_value,
        )
        
        # Compute scope
        affected = [suggestion.target_entity_id]
        if all_entities is None:
            all_entities = affected
        
        scope_diff = self.computer.compute_scope_diff(affected, all_entities)
        
        # Compute risk diffs (simplified - would be more complex in production)
        risk_diffs = []
        
        # Accuracy risk
        accuracy_before = suggestion.current_value
        accuracy_after = suggestion.suggested_value
        accuracy_risk = self.computer.compute_risk_diff(
            "accuracy_confidence_gap",
            {"accuracy_confidence_gap": abs(0.5 - accuracy_before)},
            {"accuracy_confidence_gap": abs(0.5 - accuracy_after)},
        )
        risk_diffs.append(accuracy_risk)
        
        # Check constraints
        constraints_preserved = []
        constraints_violated = []
        
        if suggestion.bounded:
            constraints_preserved.append(f"Value bounded to [{suggestion.min_value}, {suggestion.max_value}]")
        
        if suggestion.min_value is not None and suggestion.suggested_value < suggestion.min_value:
            constraints_violated.append(f"Suggested value below minimum ({suggestion.min_value})")
        
        if suggestion.max_value is not None and suggestion.suggested_value > suggestion.max_value:
            constraints_violated.append(f"Suggested value above maximum ({suggestion.max_value})")
        
        # Reversibility
        reversible = True
        rollback_cost = 0.1  # Low cost to rollback
        
        # Confidence in diff
        confidence_in_diff = suggestion.explainability_score
        
        # Human summary
        human_summary = self._generate_human_summary(
            suggestion,
            value_diff,
            scope_diff,
            risk_diffs
        )
        
        # Create diff
        diff = ExplainabilityDiff(
            diff_id=generate_diff_id(suggestion.suggestion_id, datetime.utcnow()),
            diff_timestamp=datetime.utcnow(),
            suggestion_id=suggestion.suggestion_id,
            change_summary=f"{suggestion.change_type} for {suggestion.target_entity_id}",
            value_diffs=[value_diff],
            scope_diff=scope_diff,
            risk_diffs=risk_diffs,
            bounded=suggestion.bounded,
            constraints_preserved=constraints_preserved,
            constraints_violated=constraints_violated,
            reversible=reversible,
            rollback_cost=rollback_cost,
            confidence_in_diff=confidence_in_diff,
            human_summary=human_summary,
        )
        
        return diff
    
    def _generate_human_summary(
        self,
        suggestion: LearningSuggestion,
        value_diff: ValueDiff,
        scope_diff: ScopeDiff,
        risk_diffs: List[RiskDiff]
    ) -> str:
        """Generate human-readable summary."""
        lines = []
        
        # Header
        lines.append(f"CHANGE SUMMARY")
        lines.append(f"=" * 60)
        
        # What changes
        lines.append(f"\nWhat Will Change:")
        lines.append(f"  Entity: {value_diff.entity_id}")
        lines.append(f"  Property: {value_diff.property_name}")
        lines.append(f"  Current Value: {value_diff.before_value:.3f}")
        lines.append(f"  Proposed Value: {value_diff.after_value:.3f}")
        lines.append(f"  Change: {value_diff.change_magnitude:.3f} ({value_diff.change_direction})")
        
        if value_diff.bounded:
            lines.append(f"  Bounds: [{value_diff.min_bound:.3f}, {value_diff.max_bound:.3f}]")
        
        # Why
        lines.append(f"\nJustification:")
        lines.append(f"  {suggestion.justification}")
        
        # Scope
        lines.append(f"\nScope of Impact:")
        lines.append(f"  Affected Entities: {scope_diff.affected_count}")
        lines.append(f"  Unaffected Entities: {scope_diff.unaffected_count}")
        lines.append(f"  Impact: {scope_diff.impact_percentage:.1%} of system")
        
        # Risk
        lines.append(f"\nRisk Changes:")
        for risk_diff in risk_diffs:
            lines.append(f"  {risk_diff.risk_dimension}:")
            lines.append(f"    Before: {risk_diff.risk_before:.3f}")
            lines.append(f"    After: {risk_diff.risk_after:.3f}")
            lines.append(f"    Delta: {risk_diff.risk_delta:+.3f} ({risk_diff.risk_direction})")
        
        # Evidence
        if suggestion.supporting_evidence:
            lines.append(f"\nSupporting Evidence:")
            for i, evidence_id in enumerate(suggestion.supporting_evidence[:5], 1):
                lines.append(f"  {i}. {evidence_id}")
            if len(suggestion.supporting_evidence) > 5:
                lines.append(f"  ... and {len(suggestion.supporting_evidence) - 5} more")
        
        return "\n".join(lines)


# ============================================================================
# DIFF RENDERER
# ============================================================================

class DiffRenderer:
    """
    Renders diffs in various formats.
    
    DESIGN PRINCIPLE:
    Same diff can be rendered for humans OR machines.
    """
    
    @staticmethod
    def render_text(diff: ExplainabilityDiff) -> str:
        """Render diff as human-readable text."""
        return diff.human_summary
    
    @staticmethod
    def render_structured(diff: ExplainabilityDiff) -> Dict:
        """Render diff as structured data."""
        return {
            'diff_id': diff.diff_id,
            'timestamp': diff.diff_timestamp.isoformat(),
            'suggestion_id': diff.suggestion_id,
            'summary': diff.change_summary,
            'value_changes': [
                {
                    'entity': vd.entity_id,
                    'property': vd.property_name,
                    'before': vd.before_value,
                    'after': vd.after_value,
                    'magnitude': vd.change_magnitude,
                    'direction': vd.change_direction,
                }
                for vd in diff.value_diffs
            ],
            'scope': {
                'affected_count': diff.scope_diff.affected_count,
                'unaffected_count': diff.scope_diff.unaffected_count,
                'impact_percentage': diff.scope_diff.impact_percentage,
            },
            'risks': [
                {
                    'dimension': rd.risk_dimension,
                    'before': rd.risk_before,
                    'after': rd.risk_after,
                    'delta': rd.risk_delta,
                    'direction': rd.risk_direction,
                }
                for rd in diff.risk_diffs
            ],
            'reversible': diff.reversible,
            'rollback_cost': diff.rollback_cost,
            'confidence': diff.confidence_in_diff,
        }
    
    @staticmethod
    def render_compact(diff: ExplainabilityDiff) -> str:
        """Render diff as compact one-liner."""
        if not diff.value_diffs:
            return f"{diff.change_summary}"
        
        vd = diff.value_diffs[0]
        return (
            f"{vd.entity_id}.{vd.property_name}: "
            f"{vd.before_value:.3f} → {vd.after_value:.3f} "
            f"({vd.change_direction} {vd.change_magnitude:.3f})"
        )


# ============================================================================
# DIFF VALIDATOR
# ============================================================================

class DiffValidator:
    """
    Validates that diffs are safe and correct.
    
    DESIGN PRINCIPLE:
    Diffs must be validated before approval.
    """
    
    @staticmethod
    def validate_diff(diff: ExplainabilityDiff) -> Tuple[bool, List[str]]:
        """
        Validate a diff.
        
        Returns:
            (is_valid, list_of_issues)
        """
        issues = []
        
        # Check for constraint violations
        if diff.constraints_violated:
            issues.append(f"Constraints violated: {', '.join(diff.constraints_violated)}")
        
        # Check reversibility
        if not diff.reversible:
            issues.append("Change is not reversible")
        
        # Check if any value diffs are unbounded
        for vd in diff.value_diffs:
            if not vd.bounded:
                issues.append(f"Value change for {vd.entity_id}.{vd.property_name} is unbounded")
        
        # Check if risks increased significantly
        for rd in diff.risk_diffs:
            if rd.risk_delta > 0.2:  # 20% increase
                issues.append(f"Risk '{rd.risk_dimension}' increased by {rd.risk_delta:.1%}")
        
        # Check if scope is too broad
        if diff.scope_diff.impact_percentage > 0.5:  # 50% of system
            issues.append(f"Impact scope is very broad: {diff.scope_diff.impact_percentage:.1%}")
        
        is_valid = len(issues) == 0
        
        return is_valid, issues


# ============================================================================
# DIFF COMPARISON
# ============================================================================

class DiffComparator:
    """
    Compares two diffs for differences.
    
    DESIGN PRINCIPLE:
    Useful for detecting drift or unexpected changes.
    """
    
    @staticmethod
    def compare_diffs(
        diff1: ExplainabilityDiff,
        diff2: ExplainabilityDiff
    ) -> Dict[str, any]:
        """
        Compare two diffs.
        
        Args:
            diff1: First diff
            diff2: Second diff
        
        Returns:
            Comparison results
        """
        comparison = {
            'same_suggestion': diff1.suggestion_id == diff2.suggestion_id,
            'value_diffs_match': [],
            'scope_changed': False,
            'risk_changed': False,
        }
        
        # Compare value diffs
        for vd1 in diff1.value_diffs:
            match = False
            for vd2 in diff2.value_diffs:
                if (vd1.entity_id == vd2.entity_id and
                    vd1.property_name == vd2.property_name and
                    vd1.before_value == vd2.before_value and
                    vd1.after_value == vd2.after_value):
                    match = True
                    break
            comparison['value_diffs_match'].append(match)
        
        # Compare scope
        if (diff1.scope_diff.affected_count != diff2.scope_diff.affected_count or
            diff1.scope_diff.impact_percentage != diff2.scope_diff.impact_percentage):
            comparison['scope_changed'] = True
        
        # Compare risk
        if len(diff1.risk_diffs) != len(diff2.risk_diffs):
            comparison['risk_changed'] = True
        
        return comparison


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def generate_diff(
    suggestion: LearningSuggestion,
    all_entities: Optional[List[str]] = None
) -> ExplainabilityDiff:
    """Convenience function to generate diff."""
    generator = DiffGenerator()
    return generator.generate_suggestion_diff(suggestion, all_entities)


def render_diff_text(diff: ExplainabilityDiff) -> str:
    """Convenience function to render diff as text."""
    return DiffRenderer.render_text(diff)


def validate_diff_safe(diff: ExplainabilityDiff) -> Tuple[bool, List[str]]:
    """Convenience function to validate diff."""
    return DiffValidator.validate_diff(diff)
