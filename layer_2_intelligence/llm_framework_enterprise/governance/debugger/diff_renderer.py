"""
DecisionOS Diff Renderer
========================

Renders diffs between strategies, policies, weights, and resolution outcomes.

DESIGN PRINCIPLES:
    1. READ-ONLY: Only renders comparisons, never mutates
    2. DETERMINISTIC: Same inputs → same diff output
    3. TRACEABLE: Every diff links to source artifacts
    4. COMPREHENSIVE: Shows all decision factors

Author: DecisionOS Debugger Team
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple

from .debugger_models import (
    EntityWeightBreakdown,
    LearningSuggestion,
    LearningSuggestionView,
    OutcomeComparison,
    PolicyVersion,
    PolicyVersionEdge,
    PolicyVersionGraphView,
    ResolutionDiffView,
    StrategyEvaluation,
    ViewType,
    WeightComponent,
    WeightInspectorView,
    create_metadata,
)
from .graph_builder import AuditSource


# =============================================================================
# RESOLUTION DIFF BUILDER
# =============================================================================

@dataclass(frozen=True)
class ResolutionDiffConfig:
    """Configuration for resolution diff building."""
    
    max_strategies: int = 50
    """Maximum strategies to compare."""
    
    include_rejected: bool = True
    """Include rejected strategies in diff."""
    
    show_score_breakdown: bool = True
    """Show detailed score breakdowns."""
    
    highlight_threshold: float = 0.1
    """Highlight score differences above this threshold."""


DEFAULT_DIFF_CONFIG = ResolutionDiffConfig()


class ResolutionDiffBuilder:
    """
    Builds resolution diff views comparing strategies.
    
    Shows why one strategy was chosen over others.
    """
    
    def __init__(
        self,
        audit_source: AuditSource,
        config: ResolutionDiffConfig = DEFAULT_DIFF_CONFIG,
    ):
        self._audit_source = audit_source
        self._config = config
    
    def build(
        self,
        conflict_id: str,
        resolution_id: Optional[str] = None,
    ) -> ResolutionDiffView:
        """
        Build a resolution diff view for a conflict.
        
        Args:
            conflict_id: The conflict being resolved
            resolution_id: Optional specific resolution to analyze
            
        Returns:
            ResolutionDiffView showing strategy comparison
        """
        resolutions = self._audit_source.get_resolutions(conflict_id)
        source_audit_ids: Set[str] = set()
        
        strategies: List[StrategyEvaluation] = []
        selected_strategy_id = ""
        
        for resolution in resolutions:
            if resolution.get("audit_id"):
                source_audit_ids.add(resolution["audit_id"])
            
            strategy_id = resolution.get("strategy_id", resolution.get("id", ""))
            score = resolution.get("score", 0.0)
            is_selected = resolution.get("selected", False)
            
            strategy = StrategyEvaluation(
                strategy_id=strategy_id,
                strategy_type=resolution.get("type", "UNKNOWN"),
                description=resolution.get("name", resolution.get("description", "")),
                base_score=score,
                adjusted_score=score,
                final_score=score,
                is_winner=is_selected,
                is_eligible=resolution.get("eligible", True),
                rejection_reason=resolution.get("rejection_reason", ""),
                selection_reason=resolution.get("selection_reason", ""),
                constraints_violated=tuple(resolution.get("violations", [])),
            )
            
            strategies.append(strategy)
            
            if is_selected:
                selected_strategy_id = strategy_id
            
            if len(strategies) >= self._config.max_strategies:
                break
        
        strategies.sort(key=lambda s: -s.final_score)
        
        metadata = create_metadata(
            view_type=ViewType.RESOLUTION_DIFF,
            source_audit_ids=tuple(sorted(source_audit_ids)),
            decision_id=conflict_id,
        )
        
        # Count rejections by reason
        rejection_reasons: Dict[str, int] = {}
        for strategy in strategies:
            if strategy.rejection_reason:
                reason = strategy.rejection_reason
                rejection_reasons[reason] = rejection_reasons.get(reason, 0) + 1
        
        # Find winning justification
        winning_justification = ""
        for strategy in strategies:
            if strategy.is_winner:
                winning_justification = strategy.selection_reason or f"Selected with score {strategy.final_score:.3f}"
                break
        
        return ResolutionDiffView(
            metadata=metadata,
            decision_id=conflict_id,
            resolution_id=resolution_id or "",
            winning_strategy_id=selected_strategy_id,
            strategies=tuple(strategies),
            total_evaluated=len(strategies),
            rejection_reasons=rejection_reasons,
            winning_justification=winning_justification,
            resolution_timestamp="",
        )
    
    def _build_score_breakdown(self, resolution: Dict[str, Any]) -> Dict[str, float]:
        """Build a score breakdown for a resolution."""
        breakdown = resolution.get("score_breakdown", {})
        
        if not breakdown and "score" in resolution:
            breakdown = {"total": resolution["score"]}
        
        return breakdown
    
    def _get_state_before(self, conflict_id: str) -> Dict[str, Any]:
        """Get the state before resolution."""
        return {"conflict_active": True, "conflict_id": conflict_id}
    
    def _get_state_after(
        self,
        conflict_id: str,
        resolution_id: Optional[str],
    ) -> Dict[str, Any]:
        """Get the state after resolution."""
        return {"conflict_active": False, "conflict_id": conflict_id, "resolved_by": resolution_id}
    
    def _compute_delta(
        self,
        before: Dict[str, Any],
        after: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Compute state delta between before and after."""
        delta = {}
        
        all_keys = set(before.keys()) | set(after.keys())
        for key in all_keys:
            before_val = before.get(key)
            after_val = after.get(key)
            
            if before_val != after_val:
                delta[key] = {
                    "before": before_val,
                    "after": after_val,
                }
        
        return delta
    
    def _extract_decision_factors(
        self,
        strategies: List[StrategyEvaluation],
    ) -> Dict[str, float]:
        """Extract the decision factors that influenced selection."""
        factors: Dict[str, float] = {}
        
        for strategy in strategies:
            for factor, weight in strategy.score_breakdown.items():
                if factor not in factors:
                    factors[factor] = 0.0
                factors[factor] = max(factors[factor], abs(weight))
        
        return factors


# =============================================================================
# WEIGHT INSPECTOR BUILDER
# =============================================================================

class WeightInspectorBuilder:
    """
    Builds weight inspection views showing weight breakdowns.
    
    Shows how weights are computed for each entity.
    """
    
    def __init__(self, audit_source: AuditSource):
        self._audit_source = audit_source
    
    def build(
        self,
        decision_id: str,
        entity_ids: Optional[List[str]] = None,
    ) -> WeightInspectorView:
        """
        Build a weight inspector view.
        
        Args:
            decision_id: Decision context
            entity_ids: Optional filter for specific entities
            
        Returns:
            WeightInspectorView with weight breakdowns
        """
        source_audit_ids: Set[str] = set()
        breakdowns: List[EntityWeightBreakdown] = []
        
        weights = self._audit_source.get_weights(decision_id)
        
        for entity_id, weight_data in weights.items():
            if entity_ids and entity_id not in entity_ids:
                continue
            
            if isinstance(weight_data, dict):
                if weight_data.get("audit_id"):
                    source_audit_ids.add(weight_data["audit_id"])
                
                components = self._extract_components(weight_data)
                base_weight = weight_data.get("base", weight_data.get("total", 1.0))
                final_weight = sum(c.contribution for c in components)
                
                breakdown = EntityWeightBreakdown(
                    entity_id=entity_id,
                    entity_type=weight_data.get("type", "UNKNOWN"),
                    components=tuple(components),
                    base_weight=base_weight,
                    final_weight=final_weight,
                    effective_multiplier=final_weight / base_weight if base_weight > 0 else 1.0,
                    is_penalized=any(c.is_penalty for c in components),
                )
            else:
                breakdown = EntityWeightBreakdown(
                    entity_id=entity_id,
                    entity_type="UNKNOWN",
                    components=(
                        WeightComponent(
                            component_name="direct",
                            component_value=float(weight_data),
                            contribution=float(weight_data),
                        ),
                    ),
                    base_weight=float(weight_data),
                    final_weight=float(weight_data),
                    effective_multiplier=1.0,
                    is_penalized=False,
                )
            
            breakdowns.append(breakdown)
        
        breakdowns.sort(key=lambda b: -b.final_weight)
        
        metadata = create_metadata(
            view_type=ViewType.WEIGHT_INSPECTOR,
            source_audit_ids=tuple(sorted(source_audit_ids)),
            decision_id=decision_id,
        )
        
        min_weight = min(b.final_weight for b in breakdowns) if breakdowns else 0.0
        max_weight = max(b.final_weight for b in breakdowns) if breakdowns else 0.0
        
        return WeightInspectorView(
            metadata=metadata,
            decision_id=decision_id,
            entities=tuple(breakdowns),
            total_entities=len(breakdowns),
            min_weight=min_weight,
            max_weight=max_weight,
            anomaly_entity_ids=(),
        )
    
    def _extract_components(
        self,
        weight_data: Dict[str, Any],
    ) -> List[WeightComponent]:
        """Extract weight components from weight data."""
        components = []
        
        if "components" in weight_data:
            for comp in weight_data["components"]:
                components.append(WeightComponent(
                    component_name=comp.get("name", comp.get("source", "unknown")),
                    component_value=comp.get("value", comp.get("raw", 0.0)),
                    contribution=comp.get("contribution", comp.get("raw", 0.0)),
                    is_penalty=comp.get("is_penalty", False),
                    is_anomaly=comp.get("is_anomaly", False),
                    source_audit_id=comp.get("audit_id"),
                    explanation=comp.get("explanation", ""),
                ))
        elif "breakdown" in weight_data:
            for name, value in weight_data["breakdown"].items():
                components.append(WeightComponent(
                    component_name=name,
                    component_value=float(value),
                    contribution=float(value),
                ))
        else:
            components.append(WeightComponent(
                component_name="total",
                component_value=weight_data.get("total", weight_data.get("weight", 0.0)),
                contribution=weight_data.get("total", weight_data.get("weight", 0.0)),
            ))
        
        return components


# =============================================================================
# LEARNING SUGGESTION BUILDER
# =============================================================================

class LearningSuggestionBuilder:
    """
    Builds learning suggestion views.
    
    CRITICAL: All suggestions have auto_apply_blocked=True.
    This is a visualization layer, NOT an execution layer.
    """
    
    def __init__(self, audit_source: AuditSource):
        self._audit_source = audit_source
    
    def build(
        self,
        decision_id: str,
        max_suggestions: int = 20,
    ) -> LearningSuggestionView:
        """
        Build a learning suggestion view.
        
        Args:
            decision_id: Decision context
            max_suggestions: Maximum suggestions to include
            
        Returns:
            LearningSuggestionView with blocked suggestions
        """
        source_audit_ids: Set[str] = set()
        suggestions: List[LearningSuggestion] = []
        outcomes: List[OutcomeComparison] = []
        
        raw_suggestions = self._audit_source.get_suggestions(decision_id)
        
        for raw in raw_suggestions:
            if raw.get("audit_id"):
                source_audit_ids.add(raw["audit_id"])
            
            # Create outcome comparison
            outcome = OutcomeComparison(
                outcome_type=raw.get("outcome_type", "WEIGHT"),
                expected_value=str(raw.get("expected", "")),
                observed_value=str(raw.get("observed", "")),
                deviation=raw.get("deviation", 0.0),
                significance=raw.get("significance", "LOW"),
            )
            
            suggestion = LearningSuggestion(
                suggestion_id=raw.get("id", ""),
                suggestion_type=raw.get("type", "UNKNOWN"),
                target_entity_id=raw.get("target_entity", raw.get("entity_id", "")),
                target_entity_type=raw.get("target_type", raw.get("entity_type", "UNKNOWN")),
                outcome_comparison=outcome,
                suggested_change=raw.get("description", raw.get("change", "")),
                confidence=raw.get("confidence", 0.5),
                supporting_evidence=tuple(raw.get("evidence", [])),
                counter_evidence=tuple(raw.get("counter_evidence", [])),
                poisoning_flagged=raw.get("poisoning_flagged", False),
                poisoning_reason=raw.get("poisoning_reason", ""),
                auto_apply_blocked=True,  # ALWAYS TRUE
                requires_human_review=True,  # ALWAYS TRUE
            )
            
            suggestions.append(suggestion)
            
            if len(suggestions) >= max_suggestions:
                break
        
        suggestions.sort(key=lambda s: -s.confidence)
        
        metadata = create_metadata(
            view_type=ViewType.LEARNING_SUGGESTION,
            source_audit_ids=tuple(sorted(source_audit_ids)),
            decision_id=decision_id,
        )
        
        # Count actionable and poisoning flagged
        actionable_count = sum(1 for s in suggestions if s.confidence >= 0.5)
        poisoning_count = sum(1 for s in suggestions if s.poisoning_flagged)
        
        return LearningSuggestionView(
            metadata=metadata,
            suggestions=tuple(suggestions),
            total_suggestions=len(suggestions),
            actionable_count=actionable_count,
            poisoning_flagged_count=poisoning_count,
            auto_apply_blocked=True,  # ALWAYS TRUE
        )
    
    def _build_pattern_summary(
        self,
        suggestions: List[LearningSuggestion],
    ) -> Dict[str, int]:
        """Build a summary of suggestion patterns."""
        summary: Dict[str, int] = {}
        
        for suggestion in suggestions:
            suggestion_type = suggestion.suggestion_type
            summary[suggestion_type] = summary.get(suggestion_type, 0) + 1
        
        return summary


# =============================================================================
# POLICY DIFF RENDERER
# =============================================================================

class PolicyDiffRenderer:
    """
    Renders diffs between policy versions.
    """
    
    @staticmethod
    def render_diff(
        old_version: PolicyVersion,
        new_version: PolicyVersion,
        format: str = "markdown",
    ) -> str:
        """Render a diff between two policy versions."""
        if format == "markdown":
            return PolicyDiffRenderer._render_markdown_diff(old_version, new_version)
        elif format == "json":
            return PolicyDiffRenderer._render_json_diff(old_version, new_version)
        else:
            return PolicyDiffRenderer._render_text_diff(old_version, new_version)
    
    @staticmethod
    def _render_markdown_diff(
        old: PolicyVersion,
        new: PolicyVersion,
    ) -> str:
        """Render a Markdown diff."""
        lines = []
        lines.append(f"# Policy Diff: {old.policy_id}")
        lines.append("")
        lines.append(f"**Old Version**: {old.version_id} ({old.version_number})")
        lines.append(f"**New Version**: {new.version_id} ({new.version_number})")
        lines.append("")
        
        lines.append("## Changes")
        lines.append("")
        
        old_rules = set(old.rules)
        new_rules = set(new.rules)
        
        added = new_rules - old_rules
        removed = old_rules - new_rules
        unchanged = old_rules & new_rules
        
        if added:
            lines.append("### Added Rules")
            for rule in sorted(added):
                lines.append(f"- ✅ `{rule}`")
            lines.append("")
        
        if removed:
            lines.append("### Removed Rules")
            for rule in sorted(removed):
                lines.append(f"- ❌ `{rule}`")
            lines.append("")
        
        if unchanged:
            lines.append("### Unchanged Rules")
            for rule in sorted(unchanged):
                lines.append(f"- `{rule}`")
            lines.append("")
        
        lines.append("## Metadata")
        lines.append("")
        lines.append(f"- Created: {old.created_at} → {new.created_at}")
        lines.append(f"- Status: {old.status} → {new.status}")
        
        return "\n".join(lines)
    
    @staticmethod
    def _render_json_diff(
        old: PolicyVersion,
        new: PolicyVersion,
    ) -> str:
        """Render a JSON diff."""
        diff = {
            "policy_id": old.policy_id,
            "old_version": {
                "version_id": old.version_id,
                "version_number": old.version_number,
                "rules": list(old.rules),
            },
            "new_version": {
                "version_id": new.version_id,
                "version_number": new.version_number,
                "rules": list(new.rules),
            },
            "changes": {
                "added_rules": list(set(new.rules) - set(old.rules)),
                "removed_rules": list(set(old.rules) - set(new.rules)),
                "unchanged_rules": list(set(old.rules) & set(new.rules)),
            },
        }
        return json.dumps(diff, indent=2)
    
    @staticmethod
    def _render_text_diff(
        old: PolicyVersion,
        new: PolicyVersion,
    ) -> str:
        """Render a text diff."""
        lines = []
        lines.append(f"Policy: {old.policy_id}")
        lines.append(f"Old: {old.version_id} ({old.version_number})")
        lines.append(f"New: {new.version_id} ({new.version_number})")
        lines.append("")
        
        old_rules = set(old.rules)
        new_rules = set(new.rules)
        
        for rule in sorted(new_rules - old_rules):
            lines.append(f"+ {rule}")
        
        for rule in sorted(old_rules - new_rules):
            lines.append(f"- {rule}")
        
        for rule in sorted(old_rules & new_rules):
            lines.append(f"  {rule}")
        
        return "\n".join(lines)


# =============================================================================
# UNIFIED DIFF RENDERER
# =============================================================================

class DiffRenderer:
    """
    Unified renderer for all diff types.
    """
    
    @staticmethod
    def render_resolution_diff(
        diff_view: ResolutionDiffView,
        format: str = "markdown",
    ) -> str:
        """Render a resolution diff."""
        if format == "markdown":
            return DiffRenderer._render_resolution_markdown(diff_view)
        elif format == "json":
            return diff_view.to_json()
        else:
            return DiffRenderer._render_resolution_text(diff_view)
    
    @staticmethod
    def _render_resolution_markdown(diff: ResolutionDiffView) -> str:
        """Render resolution diff as Markdown."""
        lines = []
        lines.append(f"# Resolution Diff: {diff.conflict_id}")
        lines.append("")
        lines.append(f"**Selected Strategy**: `{diff.selected_strategy_id}`")
        lines.append("")
        
        lines.append("## Strategies Evaluated")
        lines.append("")
        lines.append("| Strategy | Score | Selected | Reason |")
        lines.append("|----------|-------|----------|--------|")
        
        for strategy in diff.strategies_evaluated:
            selected = "✓" if strategy.was_selected else ""
            reason = strategy.rejection_reason or ""
            lines.append(
                f"| {strategy.strategy_name} | {strategy.score:.3f} | "
                f"{selected} | {reason} |"
            )
        
        lines.append("")
        lines.append("## State Delta")
        lines.append("")
        lines.append("```json")
        lines.append(json.dumps(diff.state_delta, indent=2))
        lines.append("```")
        
        return "\n".join(lines)
    
    @staticmethod
    def _render_resolution_text(diff: ResolutionDiffView) -> str:
        """Render resolution diff as text."""
        lines = []
        lines.append(f"Conflict: {diff.conflict_id}")
        lines.append(f"Selected: {diff.selected_strategy_id}")
        lines.append("")
        
        for strategy in diff.strategies_evaluated:
            marker = "→" if strategy.was_selected else " "
            lines.append(f"{marker} {strategy.strategy_name}: {strategy.score:.3f}")
        
        return "\n".join(lines)
    
    @staticmethod
    def render_weight_breakdown(
        breakdown: EntityWeightBreakdown,
        format: str = "markdown",
    ) -> str:
        """Render a weight breakdown."""
        if format == "markdown":
            lines = []
            lines.append(f"### {breakdown.entity_id}")
            lines.append("")
            lines.append(f"**Type**: {breakdown.entity_type}")
            lines.append(f"**Total Weight**: {breakdown.total_weight:.4f}")
            lines.append("")
            lines.append("| Source | Raw | Normalized | Contribution |")
            lines.append("|--------|-----|------------|--------------|")
            
            for comp in breakdown.components:
                lines.append(
                    f"| {comp.source} | {comp.raw_value:.4f} | "
                    f"{comp.normalized_value:.4f} | {comp.contribution:.4f} |"
                )
            
            return "\n".join(lines)
        else:
            lines = []
            lines.append(f"{breakdown.entity_id} ({breakdown.entity_type})")
            lines.append(f"  Total: {breakdown.total_weight:.4f}")
            
            for comp in breakdown.components:
                lines.append(f"    {comp.source}: {comp.contribution:.4f}")
            
            return "\n".join(lines)
    
    @staticmethod
    def render_suggestion(
        suggestion: LearningSuggestion,
        format: str = "markdown",
    ) -> str:
        """Render a learning suggestion."""
        if format == "markdown":
            lines = []
            lines.append(f"### {suggestion.suggestion_type}")
            lines.append("")
            lines.append(f"> {suggestion.description}")
            lines.append("")
            lines.append(f"**Confidence**: {suggestion.confidence:.2%}")
            lines.append(f"**Auto-Apply**: ❌ BLOCKED")
            lines.append(f"**Requires Approval**: ✓ {suggestion.approval_rationale}")
            
            if suggestion.supporting_evidence:
                lines.append("")
                lines.append("**Evidence**:")
                for evidence in suggestion.supporting_evidence:
                    lines.append(f"- {evidence}")
            
            return "\n".join(lines)
        else:
            lines = []
            lines.append(f"[{suggestion.suggestion_type}] {suggestion.description}")
            lines.append(f"  Confidence: {suggestion.confidence:.2%}")
            lines.append(f"  AUTO-APPLY BLOCKED")
            return "\n".join(lines)
