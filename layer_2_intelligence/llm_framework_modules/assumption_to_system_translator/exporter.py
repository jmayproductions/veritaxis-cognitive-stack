"""
Export utilities for assumption ledgers in multiple formats.
Supports JSON, Markdown, CSV for engineers, investors, and stakeholders.
"""

import csv
import json
from pathlib import Path
from typing import List
from assumption import Assumption
from ledger import AssumptionLedger


class AssumptionExporter:
    """Export assumptions in multiple formats for different audiences."""
    
    @staticmethod
    def to_json(assumptions: List[Assumption], pretty: bool = True) -> str:
        """
        Export to JSON (machine-readable, for logic/APIs).
        
        Args:
            assumptions: List of assumptions to export
            pretty: Pretty-print JSON
            
        Returns:
            JSON string
        """
        data = [a.to_dict() for a in assumptions]
        indent = 2 if pretty else None
        return json.dumps(data, indent=indent)
    
    @staticmethod
    def save_json(assumptions: List[Assumption], path: Path) -> None:
        """Save assumptions to JSON file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            f.write(AssumptionExporter.to_json(assumptions, pretty=True))
    
    @staticmethod
    def to_markdown(
        assumptions: List[Assumption],
        title: str = "Assumption Ledger",
        include_summary: bool = True
    ) -> str:
        """
        Export to Markdown (human-readable, for sharing with teams).
        
        Args:
            assumptions: List of assumptions to export
            title: Document title
            include_summary: Include summary statistics
            
        Returns:
            Markdown string
        """
        lines = [
            f"# {title}\n",
            f"*Generated: {assumptions[0].created_at.strftime('%Y-%m-%d %H:%M:%S') if assumptions else 'N/A'}*\n",
        ]
        
        if include_summary and assumptions:
            severity_counts = {
                "Low": 0,
                "Medium": 0,
                "High": 0,
                "Existential": 0
            }
            type_counts = {}
            
            for a in assumptions:
                severity_counts[a.severity] += 1
                type_counts[a.type] = type_counts.get(a.type, 0) + 1
            
            lines.extend([
                "## Summary\n",
                f"- **Total Assumptions:** {len(assumptions)}",
                f"- **Critical (High + Existential):** {severity_counts['High'] + severity_counts['Existential']}",
                f"- **Implied Assumptions:** {sum(1 for a in assumptions if a.clarity == 'Implied')}",
                "\n### Severity Distribution\n",
            ])
            
            for severity in ["Existential", "High", "Medium", "Low"]:
                count = severity_counts[severity]
                if count > 0:
                    lines.append(f"- {severity}: {count}")
            
            lines.append("\n### Type Distribution\n")
            for atype in sorted(type_counts.keys()):
                lines.append(f"- {atype}: {type_counts[atype]}")
            
            lines.append("\n---\n")
        
        # Critical assumptions first
        critical = [a for a in assumptions if a.severity in ["Existential", "High"]]
        if critical:
            lines.append("## 🚨 Critical Assumptions (Existential & High Risk)\n")
            for a in critical:
                lines.append(a.to_markdown())
        
        # Remaining assumptions grouped by severity
        for severity in ["Medium", "Low"]:
            filtered = [a for a in assumptions if a.severity == severity]
            if filtered:
                lines.append(f"## {severity.capitalize()} Severity Assumptions\n")
                for a in filtered:
                    lines.append(a.to_markdown())
        
        return "\n".join(lines)
    
    @staticmethod
    def save_markdown(
        assumptions: List[Assumption],
        path: Path,
        title: str = "Assumption Ledger",
        include_summary: bool = True
    ) -> None:
        """Save assumptions to Markdown file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            f.write(AssumptionExporter.to_markdown(assumptions, title, include_summary))
    
    @staticmethod
    def to_csv(assumptions: List[Assumption]) -> str:
        """
        Export to CSV (for spreadsheets, filters, pivot tables).
        
        Args:
            assumptions: List of assumptions to export
            
        Returns:
            CSV string
        """
        import io
        
        output = io.StringIO()
        fieldnames = [
            "ID",
            "Statement",
            "Type",
            "Clarity",
            "Severity",
            "Why It Exists",
            "What Breaks",
            "Notes",
            "Created At"
        ]
        
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        
        for a in assumptions:
            writer.writerow({
                "ID": a.id,
                "Statement": a.statement,
                "Type": a.type,
                "Clarity": a.clarity,
                "Severity": a.severity,
                "Why It Exists": a.why_it_exists,
                "What Breaks": a.what_breaks,
                "Notes": a.notes or "",
                "Created At": a.created_at.isoformat()
            })
        
        return output.getvalue()
    
    @staticmethod
    def save_csv(assumptions: List[Assumption], path: Path) -> None:
        """Save assumptions to CSV file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", newline="") as f:
            f.write(AssumptionExporter.to_csv(assumptions))
    
    @staticmethod
    def export_ledger(
        ledger: AssumptionLedger,
        output_dir: Path,
        basename: str = "assumptions"
    ) -> dict:
        """
        Export ledger in all formats to a directory.
        
        Args:
            ledger: AssumptionLedger to export
            output_dir: Directory to save files
            basename: Base filename (without extension)
            
        Returns:
            Dict with paths to created files
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        assumptions = ledger.get_all()
        
        paths = {
            "json": output_dir / f"{basename}.json",
            "markdown": output_dir / f"{basename}.md",
            "csv": output_dir / f"{basename}.csv"
        }
        
        AssumptionExporter.save_json(assumptions, paths["json"])
        AssumptionExporter.save_markdown(
            assumptions,
            paths["markdown"],
            title="Assumption Ledger"
        )
        AssumptionExporter.save_csv(assumptions, paths["csv"])
        
        return {k: str(v) for k, v in paths.items()}


class ReportGenerator:
    """Generate executive reports from assumptions for stakeholders."""
    
    @staticmethod
    def investor_report(ledger: AssumptionLedger) -> str:
        """
        Generate investor-friendly summary of key risks.
        Highlights critical assumptions and mitigation strategies.
        """
        critical = ledger.get_critical()
        implied = ledger.get_implied()
        summary = ledger.summary()
        
        lines = [
            "# Investment Risk Assessment\n",
            "## Executive Summary\n",
            f"This product assumes {summary['total_assumptions']} foundational facts about the market, technology, and user behavior.",
            f"Of these, **{summary['critical_count']} are high-risk** and must be validated before scaling.\n",
            "## Critical Risk Factors\n",
        ]
        
        for i, assumption in enumerate(critical, 1):
            lines.extend([
                f"### Risk {i}: {assumption.statement}\n",
                f"**Impact:** {assumption.what_breaks}\n",
                f"**Type:** {assumption.type}\n"
            ])
        
        lines.extend([
            "\n## Confidence Assessment\n",
            f"- Explicit assumptions: {summary['clarity_distribution']['Explicit']}",
            f"- Assumptions requiring validation: {summary['clarity_distribution']['Implied']}\n",
        ])
        
        return "\n".join(lines)
    
    @staticmethod
    def engineering_requirements(ledger: AssumptionLedger) -> str:
        """
        Generate technical requirements document from assumptions.
        Directly actionable for engineering teams.
        """
        technical = ledger.get_by_type("Technical")
        data = ledger.get_by_type("Data")
        
        lines = [
            "# Technical Requirements from Assumptions\n",
            "## Technical Assumptions\n",
        ]
        
        for a in technical:
            lines.extend([
                f"### {a.id}: {a.statement}",
                f"- Severity: {a.severity}",
                f"- Validation: {a.what_breaks}\n"
            ])
        
        if data:
            lines.append("## Data Assumptions\n")
            for a in data:
                lines.extend([
                    f"### {a.id}: {a.statement}",
                    f"- Requirements: {a.what_breaks}\n"
                ])
        
        return "\n".join(lines)
