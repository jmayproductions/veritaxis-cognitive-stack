"""
Export utilities for telemetry specifications (PROMPT 5).
Generates monitoring configs, alert rules, and dashboard specifications.
"""

import json
from pathlib import Path
from typing import List
from telemetry import TelemetryDomain, SeverityLevel
from telemetry_ledger import TelemetryLedger


class TelemetryExporter:
    """Export telemetry specifications in multiple formats."""
    
    @staticmethod
    def to_json(domains: List[TelemetryDomain]) -> str:
        """Export as JSON."""
        return json.dumps([d.to_dict() for d in domains], indent=2)
    
    @staticmethod
    def to_spec_format(domains: List[TelemetryDomain]) -> str:
        """Export as specification format."""
        output = "# Telemetry Specification\n\n"
        output += "Auto-generated from PROMPT 5 telemetry design.\n\n"
        output += "---\n\n"
        
        for domain in domains:
            output += domain.to_spec()
            output += "=" * 80 + "\n\n"
        
        return output
    
    @staticmethod
    def save_json(domains: List[TelemetryDomain], path: Path):
        """Save as JSON file."""
        path.write_text(TelemetryExporter.to_json(domains))
    
    @staticmethod
    def save_spec(domains: List[TelemetryDomain], path: Path):
        """Save as specification document."""
        path.write_text(TelemetryExporter.to_spec_format(domains))
    
    @staticmethod
    def export_ledger(ledger: TelemetryLedger, output_dir: Path) -> dict:
        """
        Export ledger in all formats.
        
        Returns:
            Dictionary mapping format name to file path
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        
        domains = ledger.get_all()
        
        paths = {}
        
        # JSON
        json_path = output_dir / "telemetry.json"
        TelemetryExporter.save_json(domains, json_path)
        paths["json"] = str(json_path)
        
        # Spec format
        spec_path = output_dir / "telemetry_spec.md"
        TelemetryExporter.save_spec(domains, spec_path)
        paths["spec"] = str(spec_path)
        
        return paths


class AlertRulesGenerator:
    """Generate alert rules from telemetry specifications."""
    
    @staticmethod
    def generate_alert_rules(ledger: TelemetryLedger) -> str:
        """
        Generate alert rule specifications.
        
        Returns:
            Markdown document with alert rules
        """
        domains = ledger.get_all()
        
        doc = "# Alert Rules Specification\n\n"
        doc += "Auto-generated from PROMPT 5 telemetry design.\n\n"
        doc += "---\n\n"
        
        for domain in domains:
            doc += f"## Domain: {domain.domain_name}\n\n"
            
            # Signal-based alerts
            if domain.signals:
                doc += "### Signal Alerts\n\n"
                for signal in domain.signals:
                    doc += f"**Alert:** `{signal.signal_name}_threshold_exceeded`\n\n"
                    doc += f"- **Trigger Condition:** {signal.failure_threshold}\n"
                    doc += f"- **Normal Behavior:** {signal.normal_range}\n"
                    doc += f"- **Associated Failures:** {', '.join(signal.associated_failure_ids)}\n"
                    doc += f"- **Severity:** Warning\n\n"
            
            # Metric-based alerts
            if domain.metrics:
                doc += "### Metric Alerts\n\n"
                for metric in domain.metrics:
                    doc += f"**Alert:** `{metric.metric_name}_alert`\n\n"
                    doc += f"- **Trigger Condition:** {metric.alert_threshold}\n"
                    doc += f"- **Metric:** {metric.definition}\n"
                    doc += f"- **Aggregation:** {metric.aggregation_method.value}\n"
                    doc += f"- **Severity:** Error\n\n"
            
            # Critical event alerts
            critical_events = [e for e in domain.events if e.severity_level == SeverityLevel.CRITICAL]
            if critical_events:
                doc += "### Critical Event Alerts\n\n"
                for event in critical_events:
                    doc += f"**Alert:** `{event.event_name}_occurred`\n\n"
                    doc += f"- **Trigger Condition:** {event.trigger_condition}\n"
                    doc += f"- **Severity:** Critical\n"
                    doc += f"- **Action:** Immediate escalation\n\n"
            
            doc += "---\n\n"
        
        return doc
    
    @staticmethod
    def save_alert_rules(ledger: TelemetryLedger, path: Path):
        """Save alert rules specification."""
        path.write_text(AlertRulesGenerator.generate_alert_rules(ledger))


class DashboardGenerator:
    """Generate dashboard specifications from telemetry."""
    
    @staticmethod
    def generate_dashboard_spec(ledger: TelemetryLedger) -> str:
        """
        Generate dashboard specification.
        
        Returns:
            Markdown document with dashboard layout
        """
        domains = ledger.get_all()
        coverage = ledger.coverage_analysis()
        
        doc = "# Monitoring Dashboard Specification\n\n"
        doc += "Auto-generated from PROMPT 5 telemetry design.\n\n"
        doc += "---\n\n"
        
        # Overview panel
        doc += "## Overview Panel\n\n"
        doc += "**Purpose:** High-level system health\n\n"
        doc += "**Metrics:**\n"
        doc += f"- Total Observability Points: {coverage['total_observability_points']}\n"
        doc += f"- Failures Covered: {coverage['failures_covered']}\n"
        doc += f"- Critical Events (Last Hour): [Live Count]\n"
        doc += f"- Signal-to-Noise Ratio: {coverage['avg_signal_to_noise']}\n\n"
        
        # Domain-specific panels
        for domain in domains:
            doc += f"## Panel: {domain.domain_name}\n\n"
            
            # Key signals
            if domain.signals:
                doc += "**Key Signals:**\n"
                for signal in domain.signals[:5]:  # Top 5
                    doc += f"- {signal.signal_name}\n"
                    doc += f"  - Current Value: [Live]\n"
                    doc += f"  - Threshold: {signal.failure_threshold}\n"
                doc += "\n"
            
            # Key metrics
            if domain.metrics:
                doc += "**Key Metrics:**\n"
                for metric in domain.metrics[:5]:  # Top 5
                    doc += f"- {metric.metric_name} ({metric.aggregation_method.value})\n"
                    doc += f"  - Alert At: {metric.alert_threshold}\n"
                doc += "\n"
            
            # Recent events
            if domain.events:
                doc += "**Recent Events:**\n"
                doc += "- Last 100 events from this domain\n"
                doc += f"- Severity Breakdown: [Live Chart]\n\n"
            
            doc += "---\n\n"
        
        return doc
    
    @staticmethod
    def save_dashboard_spec(ledger: TelemetryLedger, path: Path):
        """Save dashboard specification."""
        path.write_text(DashboardGenerator.generate_dashboard_spec(ledger))


class CoverageReport:
    """Generate failure coverage report."""
    
    @staticmethod
    def generate_coverage_report(ledger: TelemetryLedger, all_failure_ids: List[str]) -> str:
        """
        Generate coverage report.
        
        Args:
            ledger: Telemetry ledger
            all_failure_ids: All failure IDs from PROMPT 3
            
        Returns:
            Markdown coverage report
        """
        domains = ledger.get_all()
        coverage = ledger.coverage_analysis()
        silent = ledger.silent_failures(all_failure_ids)
        
        doc = "# Telemetry Coverage Report\n\n"
        doc += "Analysis of which failures have observability and which are silent.\n\n"
        doc += "---\n\n"
        
        doc += "## Executive Summary\n\n"
        doc += f"**Total Failures:** {len(all_failure_ids)}\n"
        doc += f"**Failures with Telemetry:** {coverage['failures_covered']}\n"
        doc += f"**Silent Failures:** {len(silent)}\n"
        doc += f"**Coverage Rate:** {(coverage['failures_covered'] / len(all_failure_ids) * 100) if all_failure_ids else 0:.1f}%\n\n"
        
        doc += "## Observability Metrics\n\n"
        doc += f"- **Total Signals:** {coverage['total_signals']}\n"
        doc += f"- **Total Events:** {coverage['total_events']}\n"
        doc += f"- **Total Metrics:** {coverage['total_metrics']}\n"
        doc += f"- **Signal-to-Noise Ratio:** {coverage['avg_signal_to_noise']}\n\n"
        
        # Silent failures (critical issue)
        if silent:
            doc += "## ⚠️  Silent Failures (NO TELEMETRY)\n\n"
            doc += "These failures have NO observability. This is unacceptable.\n\n"
            for fid in silent:
                doc += f"- {fid}\n"
            doc += "\n**Action Required:** Add telemetry for all silent failures.\n\n"
        
        # Coverage by domain
        doc += "## Coverage by Domain\n\n"
        for domain in domains:
            doc += f"### {domain.domain_name}\n\n"
            doc += f"- Covers {len(domain.covers_failure_ids)} failures\n"
            doc += f"- {len(domain.signals)} signals, {len(domain.events)} events, {len(domain.metrics)} metrics\n"
            doc += f"- Signal-to-Noise: {domain.signal_to_noise_ratio():.2f}\n\n"
        
        return doc
    
    @staticmethod
    def save_coverage_report(ledger: TelemetryLedger, all_failure_ids: List[str], path: Path):
        """Save coverage report."""
        path.write_text(CoverageReport.generate_coverage_report(ledger, all_failure_ids))


class LoggingSpecification:
    """Generate logging specification."""
    
    @staticmethod
    def generate_logging_spec(ledger: TelemetryLedger) -> str:
        """
        Generate logging implementation spec.
        
        Returns:
            Markdown document with logging requirements
        """
        domains = ledger.get_all()
        retention = ledger.retention_summary()
        
        doc = "# Logging Implementation Specification\n\n"
        doc += "Auto-generated from PROMPT 5 telemetry design.\n\n"
        doc += "---\n\n"
        
        doc += "## Retention Policy\n\n"
        doc += f"**Total Retention Requirements:** {retention['total']}\n"
        doc += f"**Maximum Retention:** {retention.get('max_days', 0)} days\n"
        doc += f"**Minimum Retention:** {retention.get('min_days', 0)} days\n"
        doc += f"**Average Retention:** {retention.get('avg_days', 0)} days\n\n"
        
        doc += "**By Audit Importance:**\n"
        for importance, count in retention.get('by_importance', {}).items():
            doc += f"- {importance}: {count} requirements\n"
        doc += "\n---\n\n"
        
        # Events by severity
        doc += "## Events by Severity\n\n"
        
        all_events = []
        for domain in domains:
            all_events.extend(domain.events)
        
        for severity in SeverityLevel:
            events_at_level = [e for e in all_events if e.severity_level == severity]
            if events_at_level:
                doc += f"### {severity.value} Events\n\n"
                for event in events_at_level:
                    doc += f"**{event.event_name}**\n\n"
                    doc += f"- Trigger: {event.trigger_condition}\n"
                    doc += f"- Required Fields: {', '.join(event.required_fields)}\n\n"
        
        doc += "---\n\n"
        
        # Retention by domain
        doc += "## Retention Requirements by Domain\n\n"
        
        for domain in domains:
            if domain.retention_requirements:
                doc += f"### {domain.domain_name}\n\n"
                for req in domain.retention_requirements:
                    doc += f"**{req.what_to_retain}**\n\n"
                    doc += f"- Retention: {req.minimum_retention_days} days\n"
                    doc += f"- Audit Importance: {req.audit_importance.value}\n"
                    if req.reason:
                        doc += f"- Reason: {req.reason}\n"
                    doc += "\n"
        
        return doc
    
    @staticmethod
    def save_logging_spec(ledger: TelemetryLedger, path: Path):
        """Save logging specification."""
        path.write_text(LoggingSpecification.generate_logging_spec(ledger))
