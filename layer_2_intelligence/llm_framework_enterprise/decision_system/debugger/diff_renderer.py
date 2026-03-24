"""
DecisionOS Diff Renderer
========================

Renders comparison views for resolutions, weights, and policies.

DESIGN PRINCIPLES:
    1. READ-ONLY: No mutation paths
    2. TRACEABLE: Every diff links to source
    3. DETERMINISTIC: Same inputs → same output
    4. EXPLAINABLE: Shows WHY differences exist

SUPPORTED DIFFS:
    - Resolution strategy comparison (winners vs losers)
    - Weight breakdowns (per-entity analysis)
    - Policy version diffs (semantic changes)
    - Learning suggestion comparisons

Author: DecisionOS Debugger Team
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, Iterator, List, Optional, Set, Tuple

from .debugger_models import (
    EntityWeightBreakdown,
    LearningSuggestion,
    LearningSuggestionView,
    OutcomeComparison,
    PolicyVersion,
    PolicyVersionEdge,
    RenderFormat,
    ResolutionDiffView,
    StrategyEvaluation,
    ViewType,
    VisualizationMetadata,
    WeightComponent,
    WeightInspectorView,
    compute_visualization_hash,
    create_metadata,
)
from .graph_builder import AuditSource


# =============================================================================
# RESOLUTION DIFF BUILDER
# =============================================================================

class ResolutionDiffBuilder:
    """
    Builds resolution comparison views.
    
    Shows why a particular strategy won and why others lost.
    """
    
    def __init__(self, audit_source: AuditSource):
        self._audit_source = audit_source
    
    def build(
        self,
        decision_id: str,
        resolution_id: Optional[str] = None,
    ) -> ResolutionDiffView:
        """
        Build resolution diff view for a decision.
        
        Args:
            decision_id: Decision to analyze
            resolution_id: Specific resolution to focus on
            
        Returns:
            ResolutionDiffView comparing all strategies
        """
        strategies: List[StrategyEvaluation] = []
        source_audit_ids: Set[str] = set()
        
        winning_strategy_id: Optional[str] = None
        resolution_timestamp = ""
        total_evaluated = 0
        
        # Get resolution records
        for resolution in self._audit_source.get_resolutions(decision_id):
            if resolution_id and resolution.get("resolution_id") != resolution_id:
                continue
            
            if resolution.get("audit_id"):
                source_audit_ids.add(resolution["audit_id"])
            
            # Get strategies from resolution
            for strategy_data in resolution.get("strategies", []):
                strategy = self._convert_strategy(strategy_data)
                strategies.append(strategy)
                total_evaluated += 1
                
                if strategy.is_winner:
                    winning_strategy_id = strategy.strategy_id
                    resolution_timestamp = resolution.get("resolved_at", "")
        
        # Sort strategies by score (winner first)
        strategies.sort(key=lambda s: (not s.is_winner, -s.final_score))
        
        # Count rejections by reason
        rejection_reasons: Dict[str, int] = {}
        for strategy in strategies:
            if not strategy.is_winner and strategy.rejection_reason:
                reason = strategy.rejection_reason
                rejection_reasons[reason] = rejection_reasons.get(reason, 0) + 1
        
        # Get winner
        winner = next((s for s in strategies if s.is_winner), None)
        
        # Create metadata
        metadata = create_metadata(
            view_type=ViewType.RESOLUTION_DIFF,
            source_audit_ids=tuple(sorted(source_audit_ids)),
            decision_id=decision_id,
        )
        
        return ResolutionDiffView(
            metadata=metadata,
            decision_id=decision_id,
            resolution_id=resolution_id or "",
            winning_strategy_id=winning_strategy_id or "",
            strategies=tuple(strategies),
            total_evaluated=total_evaluated,
            rejection_reasons=rejection_reasons,
            winning_justification=winner.selection_reason if winner else "",
            resolution_timestamp=resolution_timestamp,
        )
    
    def _convert_strategy(self, data: Dict[str, Any]) -> StrategyEvaluation:
        """Convert strategy data to StrategyEvaluation."""
        return StrategyEvaluation(
            strategy_id=data.get("strategy_id", ""),
            strategy_type=data.get("strategy_type", "UNKNOWN"),
            description=data.get("description", ""),
            base_score=data.get("base_score", 0.0),
            adjusted_score=data.get("adjusted_score", 0.0),
            final_score=data.get("final_score", 0.0),
            score_components=tuple(data.get("score_components", [])),
            penalties_applied=tuple(data.get("penalties_applied", [])),
            bonuses_applied=tuple(data.get("bonuses_applied", [])),
            is_winner=data.get("is_winner", False),
            is_eligible=data.get("is_eligible", True),
            rejection_reason=data.get("rejection_reason", ""),
            selection_reason=data.get("selection_reason", ""),
            constraints_satisfied=tuple(data.get("constraints_satisfied", [])),
            constraints_violated=tuple(data.get("constraints_violated", [])),
        )


# =============================================================================
# WEIGHT INSPECTOR BUILDER
# =============================================================================

class WeightInspectorBuilder:
    """
    Builds weight breakdown visualizations.
    
    Shows per-entity weight components: confidence, authority, decay, penalties.
    """
    
    def __init__(self, audit_source: AuditSource):
        self._audit_source = audit_source
    
    def build(
        self,
        decision_id: str,
        entity_ids: Optional[List[str]] = None,
    ) -> WeightInspectorView:
        """
        Build weight inspector view.
        
        Args:
            decision_id: Decision to analyze
            entity_ids: Specific entities to include
            
        Returns:
            WeightInspectorView with entity breakdowns
        """
        breakdowns: List[EntityWeightBreakdown] = []
        source_audit_ids: Set[str] = set()
        
        # Get entity weight data
        for entity in self._audit_source.get_entities(decision_id):
            if entity_ids and entity.get("id") not in entity_ids:
                continue
            
            if entity.get("audit_id"):
                source_audit_ids.add(entity["audit_id"])
            
            if "weights" in entity:
                breakdown = self._build_breakdown(entity)
                breakdowns.append(breakdown)
        
        # Sort by final weight (highest first)
        breakdowns.sort(key=lambda b: -b.final_weight)
        
        # Find min/max weights
        min_weight = min((b.final_weight for b in breakdowns), default=0.0)
        max_weight = max((b.final_weight for b in breakdowns), default=0.0)
        
        # Identify anomalies
        anomaly_entity_ids = tuple(
            b.entity_id for b in breakdowns
            if any(c.is_anomaly for c in b.components)
        )
        
        # Create metadata
        metadata = create_metadata(
            view_type=ViewType.WEIGHT_INSPECTOR,
            source_audit_ids=tuple(sorted(source_audit_ids)),
            decision_id=decision_id,
        )
        
        return WeightInspectorView(
            metadata=metadata,
            decision_id=decision_id,
            entities=tuple(breakdowns),
            total_entities=len(breakdowns),
            min_weight=min_weight,
            max_weight=max_weight,
            anomaly_entity_ids=anomaly_entity_ids,
        )
    
    def _build_breakdown(self, entity: Dict[str, Any]) -> EntityWeightBreakdown:
        """Build weight breakdown for an entity."""
        weights = entity.get("weights", {})
        
        components: List[WeightComponent] = []
        
        # Base weight
        base_weight = weights.get("base", 1.0)
        components.append(WeightComponent(
            component_name="BASE_WEIGHT",
            component_value=base_weight,
            contribution=base_weight,
            is_penalty=False,
            is_anomaly=False,
            source_audit_id=entity.get("audit_id"),
            explanation="Initial base weight",
        ))
        
        # Confidence
        confidence = weights.get("confidence", 1.0)
        components.append(WeightComponent(
            component_name="CONFIDENCE",
            component_value=confidence,
            contribution=confidence - 1.0 if confidence != 1.0 else 0.0,
            is_penalty=confidence < 1.0,
            is_anomaly=confidence < 0.5 or confidence > 1.5,
            source_audit_id=entity.get("audit_id"),
            explanation=f"Confidence factor: {confidence}",
        ))
        
        # Authority
        authority = weights.get("authority", 1.0)
        components.append(WeightComponent(
            component_name="AUTHORITY",
            component_value=authority,
            contribution=authority - 1.0 if authority != 1.0 else 0.0,
            is_penalty=authority < 1.0,
            is_anomaly=authority < 0.1 or authority > 10.0,
            source_audit_id=entity.get("audit_id"),
            explanation=f"Authority level: {authority}",
        ))
        
        # Decay
        decay = weights.get("decay", 0.0)
        if decay != 0.0:
            components.append(WeightComponent(
                component_name="DECAY_PENALTY",
                component_value=decay,
                contribution=-decay,
                is_penalty=True,
                is_anomaly=decay > 0.5,
                source_audit_id=entity.get("audit_id"),
                explanation=f"Time-based decay: -{decay}",
            ))
        
        # Penalties
        for penalty in weights.get("penalties", []):
            components.append(WeightComponent(
                component_name=f"PENALTY_{penalty.get('type', 'UNKNOWN')}",
                component_value=penalty.get("value", 0.0),
                contribution=-penalty.get("value", 0.0),
                is_penalty=True,
                is_anomaly=penalty.get("value", 0.0) > 0.5,
                source_audit_id=entity.get("audit_id"),
                explanation=penalty.get("reason", "Penalty applied"),
            ))
        
        # Bonuses
        for bonus in weights.get("bonuses", []):
            components.append(WeightComponent(
                component_name=f"BONUS_{bonus.get('type', 'UNKNOWN')}",
                component_value=bonus.get("value", 0.0),
                contribution=bonus.get("value", 0.0),
                is_penalty=False,
                is_anomaly=bonus.get("value", 0.0) > 0.5,
                source_audit_id=entity.get("audit_id"),
                explanation=bonus.get("reason", "Bonus applied"),
            ))
        
        # Compute final weight
        final_weight = sum(c.contribution for c in components) + base_weight
        
        return EntityWeightBreakdown(
            entity_id=entity.get("id", ""),
            entity_type=entity.get("type", "UNKNOWN"),
            components=tuple(components),
            base_weight=base_weight,
            final_weight=final_weight,
            effective_multiplier=final_weight / base_weight if base_weight > 0 else 1.0,
            is_penalized=any(c.is_penalty for c in components),
            primary_penalty_source=next(
                (c.component_name for c in components if c.is_penalty), ""
            ),
        )


# =============================================================================
# LEARNING SUGGESTION BUILDER
# =============================================================================

class LearningSuggestionBuilder:
    """
    Builds learning suggestion views.
    
    Shows observed vs expected outcomes with suggested policy changes.
    IMPORTANT: All suggestions are READ-ONLY with auto_apply_blocked=True.
    """
    
    def __init__(self, audit_source: AuditSource):
        self._audit_source = audit_source
    
    def build(
        self,
        decision_id: Optional[str] = None,
        time_range: Optional[Tuple[str, str]] = None,
    ) -> LearningSuggestionView:
        """
        Build learning suggestion view.
        
        All suggestions have auto_apply_blocked=True - this is a visualization
        tool, not an execution tool.
        """
        suggestions: List[LearningSuggestion] = []
        source_audit_ids: Set[str] = set()
        
        # Gather learning data from resolutions
        for resolution in self._audit_source.get_resolutions(decision_id):
            if resolution.get("audit_id"):
                source_audit_ids.add(resolution["audit_id"])
            
            # Look for learning recommendations
            for rec in resolution.get("learning_recommendations", []):
                suggestion = self._build_suggestion(rec, resolution)
                suggestions.append(suggestion)
        
        # Sort by confidence (highest first)
        suggestions.sort(key=lambda s: -s.confidence)
        
        # Count by type
        poisoning_flagged_count = sum(1 for s in suggestions if s.poisoning_flagged)
        actionable_count = sum(1 for s in suggestions if s.confidence > 0.7)
        
        # Create metadata
        metadata = create_metadata(
            view_type=ViewType.LEARNING_SUGGESTION,
            source_audit_ids=tuple(sorted(source_audit_ids)),
            decision_id=decision_id,
            time_range=time_range,
        )
        
        return LearningSuggestionView(
            metadata=metadata,
            suggestions=tuple(suggestions),
            total_suggestions=len(suggestions),
            actionable_count=actionable_count,
            poisoning_flagged_count=poisoning_flagged_count,
            auto_apply_blocked=True,  # ALWAYS TRUE - this is read-only
        )
    
    def _build_suggestion(
        self,
        rec: Dict[str, Any],
        resolution: Dict[str, Any],
    ) -> LearningSuggestion:
        """Build a learning suggestion from recommendation data."""
        # Build outcome comparison
        comparison = OutcomeComparison(
            outcome_type="RESOLUTION",
            expected_value=rec.get("expected_value", ""),
            observed_value=rec.get("observed_value", ""),
            deviation=rec.get("deviation", 0.0),
            significance=rec.get("significance", "LOW"),
            contributing_factors=tuple(rec.get("contributing_factors", [])),
        )
        
        return LearningSuggestion(
            suggestion_id=rec.get("suggestion_id", f"sug-{hash(str(rec))}"),
            suggestion_type=rec.get("suggestion_type", "WEIGHT_ADJUSTMENT"),
            target_entity_id=rec.get("target_entity_id", ""),
            target_entity_type=rec.get("target_entity_type", ""),
            outcome_comparison=comparison,
            suggested_change=rec.get("suggested_change", ""),
            confidence=rec.get("confidence", 0.5),
            supporting_evidence=tuple(rec.get("supporting_evidence", [])),
            counter_evidence=tuple(rec.get("counter_evidence", [])),
            poisoning_flagged=rec.get("poisoning_flagged", False),
            poisoning_reason=rec.get("poisoning_reason", ""),
            auto_apply_blocked=True,  # ALWAYS TRUE - read-only
            requires_human_review=True,  # ALWAYS TRUE - no auto-apply
        )


# =============================================================================
# POLICY DIFF RENDERER
# =============================================================================

class PolicyDiffRenderer:
    """
    Renders semantic diffs between policy versions.
    """
    
    @staticmethod
    def diff_versions(
        old_version: PolicyVersion,
        new_version: PolicyVersion,
    ) -> Dict[str, Any]:
        """
        Compute semantic diff between two policy versions.
        
        Returns:
            Dict with changes, additions, removals
        """
        return {
            "old_version_id": old_version.version_id,
            "new_version_id": new_version.version_id,
            "old_version_number": old_version.version_number,
            "new_version_number": new_version.version_number,
            "is_rollback": new_version.is_rollback,
            "content_hash_changed": old_version.content_hash != new_version.content_hash,
            "change_reason": new_version.change_reason,
            "changed_by": new_version.changed_by,
            "time_delta": _compute_time_delta(
                old_version.created_at,
                new_version.created_at,
            ),
        }
    
    @staticmethod
    def to_markdown(
        old_version: PolicyVersion,
        new_version: PolicyVersion,
    ) -> str:
        """Render policy diff as Markdown."""
        diff = PolicyDiffRenderer.diff_versions(old_version, new_version)
        
        lines = []
        lines.append("# Policy Version Diff")
        lines.append("")
        lines.append(f"**Policy**: {old_version.policy_id}")
        lines.append("")
        lines.append("## Versions Compared")
        lines.append("")
        lines.append(f"- **Old**: v{old_version.version_number} (`{old_version.version_id}`)")
        lines.append(f"- **New**: v{new_version.version_number} (`{new_version.version_id}`)")
        lines.append("")
        
        if diff["is_rollback"]:
            lines.append("⚠️ **This is a ROLLBACK**")
            if new_version.rolled_back_from:
                lines.append(f"  - Rolled back from: `{new_version.rolled_back_from}`")
            lines.append("")
        
        lines.append("## Changes")
        lines.append("")
        lines.append(f"- **Content Hash Changed**: {diff['content_hash_changed']}")
        lines.append(f"- **Change Reason**: {diff['change_reason'] or 'Not specified'}")
        lines.append(f"- **Changed By**: {diff['changed_by'] or 'Unknown'}")
        lines.append("")
        
        lines.append("## Content Hashes")
        lines.append("")
        lines.append(f"- Old: `{old_version.content_hash}`")
        lines.append(f"- New: `{new_version.content_hash}`")
        
        return "\n".join(lines)


def _compute_time_delta(old_time: str, new_time: str) -> Optional[str]:
    """Compute time difference between two timestamps."""
    try:
        old_dt = datetime.fromisoformat(old_time.replace("Z", "+00:00"))
        new_dt = datetime.fromisoformat(new_time.replace("Z", "+00:00"))
        delta = new_dt - old_dt
        return str(delta)
    except (ValueError, TypeError):
        return None


# =============================================================================
# UNIFIED DIFF RENDERER
# =============================================================================

class DiffRenderer:
    """
    Unified renderer for all diff types.
    """
    
    @staticmethod
    def render_resolution_diff(
        view: ResolutionDiffView,
        format: RenderFormat,
    ) -> str:
        """Render resolution diff to specified format."""
        if format == RenderFormat.JSON:
            return view.to_json()
        elif format == RenderFormat.ASCII:
            return DiffRenderer._resolution_to_ascii(view)
        elif format == RenderFormat.MARKDOWN:
            return DiffRenderer._resolution_to_markdown(view)
        return view.to_json()
    
    @staticmethod
    def render_weight_inspector(
        view: WeightInspectorView,
        format: RenderFormat,
    ) -> str:
        """Render weight inspector to specified format."""
        if format == RenderFormat.JSON:
            return view.to_json()
        elif format == RenderFormat.ASCII:
            return DiffRenderer._weights_to_ascii(view)
        elif format == RenderFormat.MARKDOWN:
            return DiffRenderer._weights_to_markdown(view)
        return view.to_json()
    
    @staticmethod
    def render_learning_suggestions(
        view: LearningSuggestionView,
        format: RenderFormat,
    ) -> str:
        """Render learning suggestions to specified format."""
        if format == RenderFormat.JSON:
            return view.to_json()
        elif format == RenderFormat.ASCII:
            return DiffRenderer._suggestions_to_ascii(view)
        elif format == RenderFormat.MARKDOWN:
            return DiffRenderer._suggestions_to_markdown(view)
        return view.to_json()
    
    @staticmethod
    def _resolution_to_ascii(view: ResolutionDiffView) -> str:
        """Render resolution diff to ASCII."""
        lines = []
        lines.append("=" * 70)
        lines.append(f"RESOLUTION DIFF: {view.decision_id}")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"Resolution ID: {view.resolution_id}")
        lines.append(f"Total Evaluated: {view.total_evaluated}")
        lines.append(f"Winner: {view.winning_strategy_id}")
        lines.append("")
        lines.append("-" * 70)
        lines.append("STRATEGIES:")
        lines.append("-" * 70)
        
        for strategy in view.strategies:
            marker = "★" if strategy.is_winner else "○"
            eligible = "✓" if strategy.is_eligible else "✗"
            
            lines.append(f"{marker} [{eligible}] {strategy.strategy_id}")
            lines.append(f"    Type: {strategy.strategy_type}")
            lines.append(f"    Score: {strategy.base_score:.3f} → {strategy.final_score:.3f}")
            
            if strategy.is_winner:
                lines.append(f"    Reason: {strategy.selection_reason}")
            elif strategy.rejection_reason:
                lines.append(f"    Rejected: {strategy.rejection_reason}")
            
            if strategy.constraints_violated:
                lines.append(f"    Violations: {', '.join(strategy.constraints_violated)}")
            
            lines.append("")
        
        lines.append("-" * 70)
        lines.append("REJECTION REASONS:")
        for reason, count in view.rejection_reasons.items():
            lines.append(f"  {reason}: {count}")
        
        lines.append("=" * 70)
        return "\n".join(lines)
    
    @staticmethod
    def _resolution_to_markdown(view: ResolutionDiffView) -> str:
        """Render resolution diff to Markdown."""
        lines = []
        lines.append(f"# Resolution Diff: {view.decision_id}")
        lines.append("")
        lines.append("## Summary")
        lines.append("")
        lines.append(f"- **Resolution ID**: `{view.resolution_id}`")
        lines.append(f"- **Winner**: `{view.winning_strategy_id}`")
        lines.append(f"- **Total Evaluated**: {view.total_evaluated}")
        lines.append(f"- **Timestamp**: {view.resolution_timestamp}")
        lines.append("")
        lines.append("## Strategy Comparison")
        lines.append("")
        lines.append("| Strategy | Type | Base Score | Final Score | Winner | Eligible |")
        lines.append("|----------|------|------------|-------------|--------|----------|")
        
        for s in view.strategies:
            winner = "✓" if s.is_winner else ""
            eligible = "✓" if s.is_eligible else "✗"
            lines.append(
                f"| {s.strategy_id} | {s.strategy_type} | "
                f"{s.base_score:.3f} | {s.final_score:.3f} | {winner} | {eligible} |"
            )
        
        lines.append("")
        lines.append("## Winning Justification")
        lines.append("")
        lines.append(f"> {view.winning_justification}")
        
        if view.rejection_reasons:
            lines.append("")
            lines.append("## Rejection Reasons")
            lines.append("")
            for reason, count in view.rejection_reasons.items():
                lines.append(f"- **{reason}**: {count} strategies")
        
        return "\n".join(lines)
    
    @staticmethod
    def _weights_to_ascii(view: WeightInspectorView) -> str:
        """Render weight inspector to ASCII."""
        lines = []
        lines.append("=" * 70)
        lines.append(f"WEIGHT INSPECTOR: {view.decision_id}")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"Entities: {view.total_entities}")
        lines.append(f"Weight Range: {view.min_weight:.3f} - {view.max_weight:.3f}")
        lines.append(f"Anomalies: {len(view.anomaly_entity_ids)}")
        lines.append("")
        
        for entity in view.entities:
            lines.append("-" * 70)
            lines.append(f"Entity: {entity.entity_id} ({entity.entity_type})")
            lines.append(f"Base: {entity.base_weight:.3f} → Final: {entity.final_weight:.3f}")
            lines.append(f"Multiplier: {entity.effective_multiplier:.3f}")
            
            if entity.is_penalized:
                lines.append(f"⚠ Penalized (Primary: {entity.primary_penalty_source})")
            
            lines.append("Components:")
            for comp in entity.components:
                marker = "[-]" if comp.is_penalty else "[+]"
                anomaly = " ⚠" if comp.is_anomaly else ""
                lines.append(
                    f"  {marker} {comp.component_name}: {comp.contribution:+.3f}{anomaly}"
                )
                if comp.explanation:
                    lines.append(f"      {comp.explanation}")
            lines.append("")
        
        lines.append("=" * 70)
        return "\n".join(lines)
    
    @staticmethod
    def _weights_to_markdown(view: WeightInspectorView) -> str:
        """Render weight inspector to Markdown."""
        lines = []
        lines.append(f"# Weight Inspector: {view.decision_id}")
        lines.append("")
        lines.append("## Overview")
        lines.append("")
        lines.append(f"- **Total Entities**: {view.total_entities}")
        lines.append(f"- **Weight Range**: {view.min_weight:.3f} to {view.max_weight:.3f}")
        lines.append(f"- **Anomalies Detected**: {len(view.anomaly_entity_ids)}")
        lines.append("")
        
        for entity in view.entities:
            lines.append(f"### {entity.entity_id} ({entity.entity_type})")
            lines.append("")
            lines.append(f"- Base Weight: **{entity.base_weight:.3f}**")
            lines.append(f"- Final Weight: **{entity.final_weight:.3f}**")
            lines.append(f"- Effective Multiplier: **{entity.effective_multiplier:.3f}**")
            
            if entity.is_penalized:
                lines.append(f"- ⚠️ Penalized (Primary: {entity.primary_penalty_source})")
            
            lines.append("")
            lines.append("#### Components")
            lines.append("")
            lines.append("| Component | Value | Contribution | Type |")
            lines.append("|-----------|-------|--------------|------|")
            
            for comp in entity.components:
                comp_type = "Penalty" if comp.is_penalty else "Bonus"
                if comp.is_anomaly:
                    comp_type += " ⚠️"
                lines.append(
                    f"| {comp.component_name} | {comp.component_value:.3f} | "
                    f"{comp.contribution:+.3f} | {comp_type} |"
                )
            lines.append("")
        
        return "\n".join(lines)
    
    @staticmethod
    def _suggestions_to_ascii(view: LearningSuggestionView) -> str:
        """Render learning suggestions to ASCII."""
        lines = []
        lines.append("=" * 70)
        lines.append("LEARNING SUGGESTIONS")
        lines.append("=" * 70)
        lines.append("")
        lines.append(f"Total: {view.total_suggestions}")
        lines.append(f"Actionable: {view.actionable_count}")
        lines.append(f"Poisoning Flagged: {view.poisoning_flagged_count}")
        lines.append("")
        lines.append("╔══════════════════════════════════════════════════════════════════╗")
        lines.append("║  ⚠ AUTO-APPLY BLOCKED - These are suggestions only              ║")
        lines.append("║  Human review required for any changes                          ║")
        lines.append("╚══════════════════════════════════════════════════════════════════╝")
        lines.append("")
        
        for sug in view.suggestions:
            lines.append("-" * 70)
            
            if sug.poisoning_flagged:
                lines.append(f"⚠ POISONING FLAGGED: {sug.poisoning_reason}")
            
            lines.append(f"Suggestion: {sug.suggestion_id}")
            lines.append(f"Type: {sug.suggestion_type}")
            lines.append(f"Target: {sug.target_entity_id} ({sug.target_entity_type})")
            lines.append(f"Confidence: {sug.confidence:.1%}")
            lines.append("")
            lines.append("Outcome Comparison:")
            lines.append(f"  Expected: {sug.outcome_comparison.expected_value}")
            lines.append(f"  Observed: {sug.outcome_comparison.observed_value}")
            lines.append(f"  Deviation: {sug.outcome_comparison.deviation:.3f}")
            lines.append("")
            lines.append(f"Suggested Change: {sug.suggested_change}")
            lines.append("")
        
        lines.append("=" * 70)
        return "\n".join(lines)
    
    @staticmethod
    def _suggestions_to_markdown(view: LearningSuggestionView) -> str:
        """Render learning suggestions to Markdown."""
        lines = []
        lines.append("# Learning Suggestions")
        lines.append("")
        lines.append("> ⚠️ **AUTO-APPLY BLOCKED**: These are suggestions only.")
        lines.append("> Human review is required for any changes.")
        lines.append("")
        lines.append("## Summary")
        lines.append("")
        lines.append(f"- **Total Suggestions**: {view.total_suggestions}")
        lines.append(f"- **Actionable**: {view.actionable_count}")
        lines.append(f"- **Poisoning Flagged**: {view.poisoning_flagged_count}")
        lines.append("")
        
        for sug in view.suggestions:
            if sug.poisoning_flagged:
                lines.append(f"### ⚠️ {sug.suggestion_id} (POISONING FLAGGED)")
            else:
                lines.append(f"### {sug.suggestion_id}")
            
            lines.append("")
            lines.append(f"- **Type**: {sug.suggestion_type}")
            lines.append(f"- **Target**: `{sug.target_entity_id}` ({sug.target_entity_type})")
            lines.append(f"- **Confidence**: {sug.confidence:.1%}")
            lines.append("")
            lines.append("#### Outcome Comparison")
            lines.append("")
            lines.append(f"- Expected: `{sug.outcome_comparison.expected_value}`")
            lines.append(f"- Observed: `{sug.outcome_comparison.observed_value}`")
            lines.append(f"- Deviation: {sug.outcome_comparison.deviation:.3f}")
            lines.append(f"- Significance: {sug.outcome_comparison.significance}")
            lines.append("")
            lines.append("#### Suggested Change")
            lines.append("")
            lines.append(f"> {sug.suggested_change}")
            lines.append("")
            
            if sug.supporting_evidence:
                lines.append("#### Supporting Evidence")
                lines.append("")
                for ev in sug.supporting_evidence:
                    lines.append(f"- {ev}")
                lines.append("")
            
            if sug.counter_evidence:
                lines.append("#### Counter Evidence")
                lines.append("")
                for ev in sug.counter_evidence:
                    lines.append(f"- {ev}")
                lines.append("")
        
        return "\n".join(lines)
