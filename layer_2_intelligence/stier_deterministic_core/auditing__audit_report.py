# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Audit Report
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from enum import Enum
import uuid


class ReportFormat(str, Enum):
    """Report output formats."""
    JSON = "json"
    MARKDOWN = "markdown"
    HTML = "html"
    TEXT = "text"


@dataclass
class AuditReport:
    """A generated audit report."""
    report_id: str
    title: str
    generated_at: datetime
    period_start: datetime
    period_end: datetime
    summary: Dict[str, Any]
    sections: List[Dict[str, Any]]
    metadata: Dict[str, Any] = field(default_factory=dict)


class ReportGenerator:
    """
    Generates audit reports.
    
    Supports:
    - Multiple formats
    - Custom sections
    - Aggregated metrics
    """
    
    def __init__(self):
        self._reports: List[AuditReport] = []
        self._section_generators: Dict[str, callable] = {}
    
    def generate(
        self,
        title: str,
        entries: List[Dict[str, Any]],
        period_start: Optional[datetime] = None,
        period_end: Optional[datetime] = None,
    ) -> AuditReport:
        """Generate an audit report."""
        now = datetime.now()
        period_start = period_start or now - timedelta(days=7)
        period_end = period_end or now
        
        # Filter entries by period
        filtered = [
            e for e in entries
            if self._is_in_period(e, period_start, period_end)
        ]
        
        # Generate summary
        summary = self._generate_summary(filtered)
        
        # Generate sections
        sections = []
        
        # Actions breakdown
        sections.append(self._generate_actions_section(filtered))
        
        # Actor breakdown
        sections.append(self._generate_actors_section(filtered))
        
        # Resource breakdown
        sections.append(self._generate_resources_section(filtered))
        
        # Timeline section
        sections.append(self._generate_timeline_section(filtered))
        
        # Custom sections
        for name, generator in self._section_generators.items():
            try:
                section = generator(filtered)
                if section:
                    sections.append(section)
            except Exception:
                pass
        
        report = AuditReport(
            report_id=str(uuid.uuid4()),
            title=title,
            generated_at=now,
            period_start=period_start,
            period_end=period_end,
            summary=summary,
            sections=sections,
        )
        
        self._reports.append(report)
        return report
    
    def _is_in_period(
        self,
        entry: Dict[str, Any],
        start: datetime,
        end: datetime,
    ) -> bool:
        """Check if entry is within period."""
        ts = entry.get("timestamp")
        if not ts:
            return True
        if isinstance(ts, str):
            ts = datetime.fromisoformat(ts)
        return start <= ts <= end
    
    def _generate_summary(
        self,
        entries: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Generate report summary."""
        action_counts = {}
        for e in entries:
            action = e.get("action", "unknown")
            action_counts[action] = action_counts.get(action, 0) + 1
        
        success_count = sum(1 for e in entries if e.get("success", True))
        failure_count = len(entries) - success_count
        
        return {
            "total_entries": len(entries),
            "action_counts": action_counts,
            "success_count": success_count,
            "failure_count": failure_count,
            "success_rate": success_count / len(entries) if entries else 0,
        }
    
    def _generate_actions_section(
        self,
        entries: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Generate actions breakdown section."""
        action_stats = {}
        for e in entries:
            action = e.get("action", "unknown")
            if action not in action_stats:
                action_stats[action] = {"count": 0, "success": 0, "failure": 0}
            action_stats[action]["count"] += 1
            if e.get("success", True):
                action_stats[action]["success"] += 1
            else:
                action_stats[action]["failure"] += 1
        
        return {
            "title": "Actions Breakdown",
            "type": "actions",
            "data": action_stats,
        }
    
    def _generate_actors_section(
        self,
        entries: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Generate actors breakdown section."""
        actor_counts = {}
        for e in entries:
            actor = e.get("actor", "unknown")
            actor_counts[actor] = actor_counts.get(actor, 0) + 1
        
        return {
            "title": "Actors Breakdown",
            "type": "actors",
            "data": actor_counts,
        }
    
    def _generate_resources_section(
        self,
        entries: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Generate resources breakdown section."""
        resource_counts = {}
        for e in entries:
            resource = e.get("resource", "unknown")
            resource_counts[resource] = resource_counts.get(resource, 0) + 1
        
        # Top resources
        top_resources = sorted(
            resource_counts.items(),
            key=lambda x: x[1],
            reverse=True,
        )[:10]
        
        return {
            "title": "Top Resources",
            "type": "resources",
            "data": dict(top_resources),
        }
    
    def _generate_timeline_section(
        self,
        entries: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Generate timeline section."""
        # Group by hour
        hourly_counts = {}
        for e in entries:
            ts = e.get("timestamp")
            if ts:
                if isinstance(ts, str):
                    ts = datetime.fromisoformat(ts)
                hour = ts.replace(minute=0, second=0, microsecond=0)
                hour_str = hour.isoformat()
                hourly_counts[hour_str] = hourly_counts.get(hour_str, 0) + 1
        
        return {
            "title": "Timeline",
            "type": "timeline",
            "data": hourly_counts,
        }
    
    def add_section_generator(
        self,
        name: str,
        generator: callable,
    ) -> None:
        """Add a custom section generator."""
        self._section_generators[name] = generator
    
    def format_report(
        self,
        report: AuditReport,
        format: ReportFormat = ReportFormat.JSON,
    ) -> str:
        """Format a report for output."""
        if format == ReportFormat.JSON:
            import json
            return json.dumps(self._report_to_dict(report), indent=2, default=str)
        
        elif format == ReportFormat.MARKDOWN:
            return self._format_markdown(report)
        
        elif format == ReportFormat.TEXT:
            return self._format_text(report)
        
        else:
            return str(self._report_to_dict(report))
    
    def _report_to_dict(self, report: AuditReport) -> Dict[str, Any]:
        """Convert report to dictionary."""
        return {
            "report_id": report.report_id,
            "title": report.title,
            "generated_at": report.generated_at.isoformat(),
            "period_start": report.period_start.isoformat(),
            "period_end": report.period_end.isoformat(),
            "summary": report.summary,
            "sections": report.sections,
            "metadata": report.metadata,
        }
    
    def _format_markdown(self, report: AuditReport) -> str:
        """Format report as markdown."""
        lines = [
            f"# {report.title}",
            "",
            f"**Generated:** {report.generated_at.isoformat()}",
            f"**Period:** {report.period_start.date()} to {report.period_end.date()}",
            "",
            "## Summary",
            "",
            f"- Total entries: {report.summary['total_entries']}",
            f"- Success rate: {report.summary['success_rate']:.1%}",
            "",
        ]
        
        for section in report.sections:
            lines.append(f"## {section['title']}")
            lines.append("")
            for key, value in section.get("data", {}).items():
                lines.append(f"- **{key}:** {value}")
            lines.append("")
        
        return "\n".join(lines)
    
    def _format_text(self, report: AuditReport) -> str:
        """Format report as plain text."""
        lines = [
            report.title,
            "=" * len(report.title),
            "",
            f"Generated: {report.generated_at}",
            f"Period: {report.period_start.date()} to {report.period_end.date()}",
            "",
            f"Total entries: {report.summary['total_entries']}",
        ]
        return "\n".join(lines)
    
    def get_reports(self, limit: int = 50) -> List[AuditReport]:
        """Get generated reports."""
        return self._reports[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get generator statistics."""
        return {
            "total_reports": len(self._reports),
            "custom_sections": len(self._section_generators),
        }
