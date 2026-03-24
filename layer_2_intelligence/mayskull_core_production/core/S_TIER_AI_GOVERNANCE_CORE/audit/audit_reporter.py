# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Audit Reporter
# ═══════════════════════════════════════════════════════════════════════════════

"""
Audit reporting engine.

Generates comprehensive audit reports.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional


class ReportFormat(Enum):
    """Report output formats."""
    MARKDOWN = "markdown"
    JSON = "json"
    HTML = "html"
    CSV = "csv"


class ReportType(Enum):
    """Types of audit reports."""
    SUMMARY = "summary"
    DETAILED = "detailed"
    COMPLIANCE = "compliance"
    SECURITY = "security"
    ACTIVITY = "activity"
    EXCEPTION = "exception"


@dataclass
class AuditReport:
    """Audit report."""
    id: str
    report_type: ReportType
    title: str
    period_start: datetime
    period_end: datetime
    generated: datetime
    content: Dict[str, Any]
    summary: str
    format: ReportFormat = ReportFormat.MARKDOWN


class AuditReporter:
    """
    Audit reporting engine.
    
    Generates comprehensive audit reports.
    """
    
    def __init__(self):
        self._reports: List[AuditReport] = []
        self._report_counter = 0
        
        # Templates
        self._templates: Dict[ReportType, str] = self._init_templates()
        
        # Statistics
        self._stats = {
            "total_reports": 0,
            "by_type": {},
        }
    
    def _init_templates(self) -> Dict[ReportType, str]:
        """Initialize report templates."""
        return {
            ReportType.SUMMARY: """
# {title}

**Report ID**: {id}
**Period**: {period_start} to {period_end}
**Generated**: {generated}

## Executive Summary

{summary}

## Key Metrics

| Metric | Value |
|--------|-------|
| Total Events | {total_events} |
| Critical Events | {critical_events} |
| Unique Actors | {unique_actors} |
| Categories | {categories} |

## Event Distribution

{event_distribution}

## Recommendations

{recommendations}
""",
            ReportType.COMPLIANCE: """
# {title}

**Report ID**: {id}
**Period**: {period_start} to {period_end}
**Generated**: {generated}

## Compliance Summary

{summary}

## Compliance Status

| Framework | Status | Issues |
|-----------|--------|--------|
{compliance_status}

## Violations

{violations}

## Remediation Required

{remediation}
""",
        }
    
    def generate_summary_report(
        self,
        entries: List[Dict[str, Any]],
        period_start: datetime,
        period_end: datetime,
        title: Optional[str] = None,
    ) -> AuditReport:
        """Generate summary audit report."""
        self._report_counter += 1
        
        # Analyze entries
        analysis = self._analyze_entries(entries)
        
        content = {
            "total_events": len(entries),
            "critical_events": analysis["critical_count"],
            "unique_actors": len(analysis["actors"]),
            "categories": len(analysis["categories"]),
            "event_distribution": analysis["distribution"],
            "recommendations": self._generate_recommendations(analysis),
        }
        
        summary = (
            f"Analyzed {len(entries)} audit events. "
            f"Found {analysis['critical_count']} critical events "
            f"across {len(analysis['categories'])} categories."
        )
        
        report = AuditReport(
            id=f"RPT-{self._report_counter:06d}",
            report_type=ReportType.SUMMARY,
            title=title or f"Audit Summary Report",
            period_start=period_start,
            period_end=period_end,
            generated=datetime.now(),
            content=content,
            summary=summary,
        )
        
        self._reports.append(report)
        self._update_stats(ReportType.SUMMARY)
        
        return report
    
    def generate_compliance_report(
        self,
        entries: List[Dict[str, Any]],
        frameworks: List[str],
        period_start: datetime,
        period_end: datetime,
        title: Optional[str] = None,
    ) -> AuditReport:
        """Generate compliance audit report."""
        self._report_counter += 1
        
        # Analyze compliance
        compliance_analysis = self._analyze_compliance(entries, frameworks)
        
        content = {
            "frameworks": frameworks,
            "compliance_status": compliance_analysis["status"],
            "violations": compliance_analysis["violations"],
            "remediation": compliance_analysis["remediation"],
        }
        
        total_issues = sum(
            len(s.get("issues", []))
            for s in compliance_analysis["status"].values()
        )
        
        summary = (
            f"Compliance review for {len(frameworks)} frameworks. "
            f"Found {total_issues} total issues requiring attention."
        )
        
        report = AuditReport(
            id=f"RPT-{self._report_counter:06d}",
            report_type=ReportType.COMPLIANCE,
            title=title or f"Compliance Audit Report",
            period_start=period_start,
            period_end=period_end,
            generated=datetime.now(),
            content=content,
            summary=summary,
        )
        
        self._reports.append(report)
        self._update_stats(ReportType.COMPLIANCE)
        
        return report
    
    def generate_activity_report(
        self,
        entries: List[Dict[str, Any]],
        actor: str,
        period_start: datetime,
        period_end: datetime,
    ) -> AuditReport:
        """Generate activity report for specific actor."""
        self._report_counter += 1
        
        # Filter by actor
        actor_entries = [e for e in entries if e.get("actor") == actor]
        
        content = {
            "actor": actor,
            "total_actions": len(actor_entries),
            "actions_by_category": self._count_by_field(actor_entries, "category"),
            "actions_by_outcome": self._count_by_field(actor_entries, "outcome"),
            "timeline": [
                {
                    "timestamp": e.get("timestamp"),
                    "action": e.get("action"),
                    "target": e.get("target"),
                }
                for e in actor_entries[-20:]  # Last 20 actions
            ],
        }
        
        summary = (
            f"Activity report for {actor}. "
            f"{len(actor_entries)} actions recorded in period."
        )
        
        report = AuditReport(
            id=f"RPT-{self._report_counter:06d}",
            report_type=ReportType.ACTIVITY,
            title=f"Activity Report: {actor}",
            period_start=period_start,
            period_end=period_end,
            generated=datetime.now(),
            content=content,
            summary=summary,
        )
        
        self._reports.append(report)
        self._update_stats(ReportType.ACTIVITY)
        
        return report
    
    def _analyze_entries(self, entries: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze audit entries."""
        actors = set()
        categories = set()
        critical_count = 0
        distribution = {}
        
        for entry in entries:
            actors.add(entry.get("actor", "unknown"))
            
            cat = entry.get("category", "unknown")
            categories.add(cat)
            distribution[cat] = distribution.get(cat, 0) + 1
            
            if entry.get("severity") == "critical":
                critical_count += 1
        
        return {
            "actors": actors,
            "categories": categories,
            "critical_count": critical_count,
            "distribution": distribution,
        }
    
    def _analyze_compliance(
        self,
        entries: List[Dict[str, Any]],
        frameworks: List[str],
    ) -> Dict[str, Any]:
        """Analyze compliance status."""
        status = {}
        violations = []
        remediation = []
        
        for framework in frameworks:
            framework_entries = [
                e for e in entries
                if framework.lower() in str(e.get("details", {})).lower()
            ]
            
            issues = [
                e for e in framework_entries
                if e.get("outcome") in ("failed", "violation")
            ]
            
            status[framework] = {
                "total_events": len(framework_entries),
                "issues": issues,
                "compliant": len(issues) == 0,
            }
            
            violations.extend(issues)
            
            if issues:
                remediation.append({
                    "framework": framework,
                    "issue_count": len(issues),
                    "priority": "high" if len(issues) > 5 else "medium",
                })
        
        return {
            "status": status,
            "violations": violations,
            "remediation": remediation,
        }
    
    def _count_by_field(
        self,
        entries: List[Dict[str, Any]],
        field: str,
    ) -> Dict[str, int]:
        """Count entries by field."""
        counts = {}
        for entry in entries:
            value = str(entry.get(field, "unknown"))
            counts[value] = counts.get(value, 0) + 1
        return counts
    
    def _generate_recommendations(
        self,
        analysis: Dict[str, Any],
    ) -> List[str]:
        """Generate recommendations based on analysis."""
        recommendations = []
        
        if analysis["critical_count"] > 0:
            recommendations.append(
                f"Review {analysis['critical_count']} critical events immediately"
            )
        
        if len(analysis["actors"]) > 50:
            recommendations.append(
                "Consider implementing role-based access consolidation"
            )
        
        return recommendations
    
    def _update_stats(self, report_type: ReportType) -> None:
        """Update statistics."""
        self._stats["total_reports"] += 1
        key = report_type.value
        self._stats["by_type"][key] = self._stats["by_type"].get(key, 0) + 1
    
    def render(
        self,
        report: AuditReport,
        format: ReportFormat = ReportFormat.MARKDOWN,
    ) -> str:
        """Render report to specified format."""
        if format == ReportFormat.JSON:
            import json
            return json.dumps({
                "id": report.id,
                "type": report.report_type.value,
                "title": report.title,
                "period_start": report.period_start.isoformat(),
                "period_end": report.period_end.isoformat(),
                "generated": report.generated.isoformat(),
                "summary": report.summary,
                "content": report.content,
            }, indent=2)
        
        elif format == ReportFormat.MARKDOWN:
            template = self._templates.get(report.report_type)
            if template:
                return template.format(
                    id=report.id,
                    title=report.title,
                    period_start=report.period_start.isoformat(),
                    period_end=report.period_end.isoformat(),
                    generated=report.generated.isoformat(),
                    summary=report.summary,
                    **report.content,
                )
        
        return str(report.content)
    
    def get_reports(
        self,
        report_type: Optional[ReportType] = None,
        limit: int = 100,
    ) -> List[AuditReport]:
        """Get generated reports."""
        reports = self._reports
        
        if report_type:
            reports = [r for r in reports if r.report_type == report_type]
        
        return reports[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get reporter statistics."""
        return self._stats
