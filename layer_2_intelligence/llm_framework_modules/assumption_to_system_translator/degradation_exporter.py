"""
Export utilities for degradation strategies (PROMPT 4).
Generates feature flag specs, operational playbooks, and architecture docs.
"""

import json
from pathlib import Path
from typing import List
from degradation import DegradationStrategy, FallbackPriority
from degradation_ledger import DegradationLedger


class DegradationExporter:
    """Export degradation strategies in multiple formats."""
    
    @staticmethod
    def to_json(strategies: List[DegradationStrategy]) -> str:
        """Export as JSON."""
        return json.dumps([s.to_dict() for s in strategies], indent=2)
    
    @staticmethod
    def to_spec_format(strategies: List[DegradationStrategy]) -> str:
        """Export as specification format."""
        output = "# Degradation Strategy Specifications\n\n"
        
        for strategy in strategies:
            output += strategy.to_spec()
            output += "\n" + "="*80 + "\n\n"
        
        return output
    
    @staticmethod
    def to_feature_flags(strategies: List[DegradationStrategy]) -> str:
        """
        Generate feature flag specification.
        
        Returns:
            Markdown document with feature flags for each degradation mode
        """
        doc = "# Feature Flags for Degradation Modes\n\n"
        doc += "Auto-generated from PROMPT 4 degradation strategies.\n\n"
        doc += "---\n\n"
        
        for strategy in strategies:
            doc += f"## {strategy.degradation_id}: {strategy.failure_case_id}\n\n"
            doc += f"**Failure Class:** {strategy.failure_class}  \n"
            doc += f"**Severity:** {strategy.severity}  \n"
            doc += f"**Fallback Priority:** {strategy.fallback_priority.value}  \n\n"
            
            doc += "### Feature Flags\n\n"
            
            # Generate flags for disabled capabilities
            for capability in strategy.degraded_mode.disabled_capabilities:
                flag_name = capability.lower().replace(" ", "_").replace("-", "_")
                doc += f"- `enable_{flag_name}`\n"
                doc += f"  - **Default:** true\n"
                doc += f"  - **Degraded Mode:** false\n"
                doc += f"  - **Entry Condition:** {strategy.degraded_mode.entry_condition}\n\n"
            
            doc += "### Recovery Gate\n\n"
            doc += f"- `{strategy.degradation_id.lower()}_degraded_mode_active`\n"
            doc += f"  - **Default:** false\n"
            doc += f"  - **Set to true when:** {strategy.degraded_mode.entry_condition}\n"
            doc += f"  - **Set to false when:** All exit criteria met\n\n"
            
            doc += "---\n\n"
        
        return doc
    
    @staticmethod
    def save_json(strategies: List[DegradationStrategy], path: Path):
        """Save as JSON file."""
        path.write_text(DegradationExporter.to_json(strategies))
    
    @staticmethod
    def save_spec(strategies: List[DegradationStrategy], path: Path):
        """Save as specification document."""
        path.write_text(DegradationExporter.to_spec_format(strategies))
    
    @staticmethod
    def save_feature_flags(strategies: List[DegradationStrategy], path: Path):
        """Save feature flag specification."""
        path.write_text(DegradationExporter.to_feature_flags(strategies))
    
    @staticmethod
    def export_ledger(ledger: DegradationLedger, output_dir: Path) -> dict:
        """
        Export ledger in all formats.
        
        Returns:
            Dictionary mapping format name to file path
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        
        strategies = ledger.get_all()
        
        paths = {}
        
        # JSON
        json_path = output_dir / "degradation_strategies.json"
        DegradationExporter.save_json(strategies, json_path)
        paths["json"] = str(json_path)
        
        # Spec format
        spec_path = output_dir / "degradation_spec.md"
        DegradationExporter.save_spec(strategies, spec_path)
        paths["spec"] = str(spec_path)
        
        # Feature flags
        flags_path = output_dir / "feature_flags.md"
        DegradationExporter.save_feature_flags(strategies, flags_path)
        paths["feature_flags"] = str(flags_path)
        
        return paths


class OperationalPlaybook:
    """Generate operational playbook for degradation management."""
    
    @staticmethod
    def generate_playbook(ledger: DegradationLedger) -> str:
        """
        Generate operational playbook.
        
        Returns:
            Markdown playbook for operations teams
        """
        strategies = ledger.get_all()
        matrix = ledger.degradation_matrix()
        complexity = ledger.recovery_complexity_score()
        
        doc = "# Degradation Management Playbook\n\n"
        doc += "Operational guide for managing system degradation modes.\n\n"
        doc += "---\n\n"
        
        # Executive summary
        doc += "## Executive Summary\n\n"
        doc += f"**Total Degradation Strategies:** {matrix['total_strategies']}  \n"
        doc += f"**Require Manual Recovery:** {matrix['manual_recovery_count']}  \n"
        doc += f"**Require Shutdown:** {matrix['shutdown_count']}  \n"
        doc += f"**Recovery Complexity:** {complexity['level']}  \n\n"
        
        # Priority breakdown
        doc += "## Degradation Priority Distribution\n\n"
        for priority, count in matrix['by_priority'].items():
            doc += f"- **{priority}:** {count} strategies\n"
        doc += "\n---\n\n"
        
        # Critical paths
        doc += "## Critical Degradation Paths\n\n"
        
        # Shutdown required
        shutdown_strategies = ledger.get_shutdown_required()
        if shutdown_strategies:
            doc += "### Shutdown Required (Immediate Action)\n\n"
            for strategy in shutdown_strategies:
                doc += f"**{strategy.degradation_id}: {strategy.failure_case_id}**\n\n"
                doc += f"- **Entry Condition:** {strategy.degraded_mode.entry_condition}\n"
                doc += f"- **User Communication:** {strategy.degraded_mode.user_facing_behavior}\n"
                doc += f"- **Data Handling:** {strategy.degraded_mode.data_handling_rules}\n\n"
        
        # Manual recovery
        manual_strategies = ledger.get_manual_recovery()
        if manual_strategies:
            doc += "### Manual Recovery Required\n\n"
            for strategy in manual_strategies:
                doc += f"**{strategy.degradation_id}: {strategy.failure_case_id}**\n\n"
                doc += f"- **Exit Signals:**\n"
                for signal in strategy.exit_criteria.signals_required:
                    doc += f"  - {signal}\n"
                doc += "\n"
        
        doc += "---\n\n"
        
        # Time-limited strategies
        time_limited = ledger.get_time_limited()
        if time_limited:
            doc += "## Time-Limited Degradation Modes\n\n"
            doc += "These modes MUST be resolved within time limits:\n\n"
            
            for strategy in time_limited:
                doc += f"**{strategy.degradation_id}: {strategy.failure_case_id}**\n\n"
                doc += f"- **Time Limit:** {strategy.degraded_mode.time_limit_minutes} minutes\n"
                doc += f"- **Action Required:** "
                if strategy.exit_criteria.manual_approval_required:
                    doc += "Manual intervention\n"
                else:
                    doc += "Automatic recovery if signals present\n"
                doc += "\n"
        
        doc += "---\n\n"
        
        # Recovery procedures
        doc += "## Recovery Procedures\n\n"
        
        for strategy in strategies:
            doc += f"### {strategy.degradation_id}: {strategy.failure_case_id}\n\n"
            doc += f"**Degraded Mode Entry:** {strategy.degraded_mode.entry_condition}\n\n"
            
            doc += "**Verification Steps:**\n\n"
            doc += "1. Check entry condition is no longer present\n"
            for signal in strategy.exit_criteria.signals_required:
                doc += f"2. Verify: {signal}\n"
            
            if strategy.exit_criteria.manual_approval_required:
                doc += "\n**Manual Approval Required:** Yes\n"
                doc += "- Approver must review all verification steps\n"
                doc += "- Document approval in incident log\n\n"
            
            doc += "---\n\n"
        
        return doc
    
    @staticmethod
    def save_playbook(ledger: DegradationLedger, path: Path):
        """Save operational playbook."""
        path.write_text(OperationalPlaybook.generate_playbook(ledger))


class ArchitectureDecisions:
    """Generate architecture decision records for degradation."""
    
    @staticmethod
    def generate_adr(ledger: DegradationLedger) -> str:
        """
        Generate Architecture Decision Record.
        
        Returns:
            Markdown ADR documenting degradation architecture
        """
        strategies = ledger.get_all()
        matrix = ledger.degradation_matrix()
        
        doc = "# ADR: Degradation Mode Architecture\n\n"
        doc += "## Status\n\nAccepted\n\n"
        
        doc += "## Context\n\n"
        doc += f"This system has {matrix['total_strategies']} identified failure scenarios "
        doc += "requiring explicit degradation behavior. Rather than crashing or producing "
        doc += "unpredictable behavior, we define specific survival postures.\n\n"
        
        doc += "## Decision\n\n"
        doc += "We will implement explicit degradation modes with:\n\n"
        doc += f"- **{matrix['by_priority'].get('Degrade', 0)}** degrade-in-place strategies\n"
        doc += f"- **{matrix['by_priority'].get('Freeze', 0)}** freeze-state strategies\n"
        doc += f"- **{matrix['by_priority'].get('Rollback', 0)}** rollback strategies\n"
        doc += f"- **{matrix['by_priority'].get('Shut Down', 0)}** controlled shutdown strategies\n\n"
        
        doc += "### Data & Trust Preservation\n\n"
        doc += f"- **{matrix['data_critical_count']}** strategies prioritize data integrity\n"
        doc += f"- **{matrix['trust_critical_count']}** strategies prioritize user trust\n\n"
        
        doc += "### Recovery Requirements\n\n"
        doc += f"- **{matrix['manual_recovery_count']}** require manual approval for recovery\n"
        doc += f"- **{matrix['time_limited_count']}** have time limits on degraded operation\n\n"
        
        doc += "## Consequences\n\n"
        doc += "**Positive:**\n"
        doc += "- Predictable failure behavior\n"
        doc += "- Preserved user trust during incidents\n"
        doc += "- Clear recovery procedures\n"
        doc += "- Prevention of cascading failures\n\n"
        
        doc += "**Negative:**\n"
        doc += "- Increased system complexity\n"
        doc += "- Feature flags for all degradation modes\n"
        doc += "- Operations training required\n"
        doc += f"- Recovery complexity: {ledger.recovery_complexity_score()['level']}\n\n"
        
        doc += "## Implementation Notes\n\n"
        
        # List key degradation points
        for priority in FallbackPriority:
            strategies_for_priority = ledger.get_by_priority(priority)
            if strategies_for_priority:
                doc += f"### {priority.value} Strategies\n\n"
                for strategy in strategies_for_priority[:5]:  # Top 5
                    doc += f"- **{strategy.failure_case_id}:** {strategy.severity}\n"
                doc += "\n"
        
        return doc
    
    @staticmethod
    def save_adr(ledger: DegradationLedger, path: Path):
        """Save architecture decision record."""
        path.write_text(ArchitectureDecisions.generate_adr(ledger))
