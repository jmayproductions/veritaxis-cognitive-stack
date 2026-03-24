# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Reporting Engine
# ═══════════════════════════════════════════════════════════════════════════════

"""
Compliance reporting engine.

Generates compliance reports and dashboards.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class ReportType(Enum):
    """Types of compliance reports."""
    SUMMARY = "summary"
    DETAILED = "detailed"
    EXECUTIVE = "executive"
    REGULATORY = "regulatory"
    AUDIT = "audit"
    INCIDENT = "incident"


class ReportFormat(Enum):
    """Report output formats."""
    JSON = "json"
    MARKDOWN = "markdown"
    HTML = "html"
    PDF = "pdf"


@dataclass
class Report:
    """Compliance report."""
    id: str
    report_type: ReportType
    title: str
    period_start: datetime
    period_end: datetime
    sections: Dict[str, Any] = field(default_factory=dict)
    summary: str = ""
    generated: datetime = field(default_factory=datetime.now)
    format: ReportFormat = ReportFormat.JSON


class ReportingEngine:
    """
    Compliance reporting engine.
    
    Generates structured compliance reports.
    """
    
    def __init__(self):
        self._reports: List[Report] = []
        self._templates: Dict[str, Dict[str, Any]] = {}
        self._report_counter = 0
        
        # Initialize default templates
        self._init_templates()
        
        # Statistics
        self._stats = {
            "reports_generated": 0,
            "by_type": {},
        }
    
    def _init_templates(self) -> None:
        """Initialize report templates."""
        self._templates = {
            "summary": {
                "sections": ["overview", "compliance_status", "key_findings", "recommendations"],
            },
            "detailed": {
                "sections": ["overview", "methodology", "findings", "evidence", "remediation", "appendix"],
            },
            "executive": {
                "sections": ["executive_summary", "risk_overview", "recommendations"],
            },
            "regulatory": {
                "sections": ["regulation_scope", "compliance_status", "evidence", "gaps", "action_plan"],
            },
        }
    
    def generate(
        self,
        report_type: ReportType,
        title: str,
        data: Dict[str, Any],
        period_start: Optional[datetime] = None,
        period_end: Optional[datetime] = None,
    ) -> Report:
        """Generate a compliance report."""
        self._report_counter += 1
        self._stats["reports_generated"] += 1
        
        type_key = report_type.value
        self._stats["by_type"][type_key] = self._stats["by_type"].get(type_key, 0) + 1
        
        # Get template
        template = self._templates.get(report_type.value, {"sections": ["content"]})
        
        # Build sections
        sections = {}
        for section_name in template["sections"]:
            sections[section_name] = self._build_section(section_name, data)
        
        # Generate summary
        summary = self._generate_summary(report_type, sections)
        
        report = Report(
            id=f"RPT-{self._report_counter:06d}",
            report_type=report_type,
            title=title,
            period_start=period_start or datetime.now(),
            period_end=period_end or datetime.now(),
            sections=sections,
            summary=summary,
        )
        self._reports.append(report)
        
        return report
    
    def _build_section(self, section_name: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Build a report section."""
        section = {"name": section_name, "content": {}}
        
        if section_name == "overview":
            section["content"] = {
                "total_checks": data.get("total_checks", 0),
                "passed": data.get("passed", 0),
                "failed": data.get("failed", 0),
                "compliance_rate": data.get("compliance_rate", 0),
            }
        
        elif section_name == "compliance_status":
            section["content"] = {
                "overall_status": data.get("status", "unknown"),
                "by_regulation": data.get("by_regulation", {}),
                "by_category": data.get("by_category", {}),
            }
        
        elif section_name == "key_findings":
            section["content"] = {
                "critical": data.get("critical_findings", []),
                "major": data.get("major_findings", []),
                "minor": data.get("minor_findings", []),
            }
        
        elif section_name == "recommendations":
            section["content"] = {
                "immediate": data.get("immediate_actions", []),
                "short_term": data.get("short_term_actions", []),
                "long_term": data.get("long_term_actions", []),
            }
        
        elif section_name == "executive_summary":
            section["content"] = {
                "headline": data.get("headline", "Compliance Report"),
                "key_metrics": data.get("key_metrics", {}),
                "risk_level": data.get("risk_level", "medium"),
            }
        
        else:
            # Generic section
            section["content"] = data.get(section_name, {})
        
        return section
    
    def _generate_summary(
        self,
        report_type: ReportType,
        sections: Dict[str, Any],
    ) -> str:
        """Generate report summary."""
        if report_type == ReportType.SUMMARY:
            overview = sections.get("overview", {}).get("content", {})
            rate = overview.get("compliance_rate", 0)
            return f"Compliance rate: {rate:.1%}. {overview.get('failed', 0)} issues require attention."
        
        elif report_type == ReportType.EXECUTIVE:
            exec_summary = sections.get("executive_summary", {}).get("content", {})
            return exec_summary.get("headline", "Executive compliance report")
        
        else:
            return f"{report_type.value.title()} compliance report"
    
    def export(
        self,
        report: Report,
        format: ReportFormat = ReportFormat.JSON,
    ) -> str:
        """Export report to specified format."""
        if format == ReportFormat.JSON:
            import json
            return json.dumps({
                "id": report.id,
                "type": report.report_type.value,
                "title": report.title,
                "period": {
                    "start": report.period_start.isoformat(),
                    "end": report.period_end.isoformat(),
                },
                "summary": report.summary,
                "sections": report.sections,
                "generated": report.generated.isoformat(),
            }, indent=2)
        
        elif format == ReportFormat.MARKDOWN:
            md = f"# {report.title}\n\n"
            md += f"**Report ID:** {report.id}\n"
            md += f"**Type:** {report.report_type.value}\n"
            md += f"**Period:** {report.period_start.date()} to {report.period_end.date()}\n\n"
            md += f"## Summary\n\n{report.summary}\n\n"
            
            for section_name, section_data in report.sections.items():
                md += f"## {section_name.replace('_', ' ').title()}\n\n"
                content = section_data.get("content", {})
                for key, value in content.items():
                    md += f"- **{key}:** {value}\n"
                md += "\n"
            
            return md
        
        return str(report)
    
    def get_recent(self, limit: int = 10) -> List[Report]:
        """Get recent reports."""
        return self._reports[-limit:]
    
    def get_by_type(self, report_type: ReportType) -> List[Report]:
        """Get reports by type."""
        return [r for r in self._reports if r.report_type == report_type]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get reporting engine statistics."""
        return {
            **self._stats,
            "total_reports": len(self._reports),
            "templates_available": len(self._templates),
        }
