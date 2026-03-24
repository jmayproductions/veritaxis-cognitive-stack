"""
Markdown Generator Drop-In
==========================

Converts documentation to clean, readable markdown format.
Produces publication-ready documentation files.

Author: JMAY Framework
Version: 1.0.0
"""

from typing import List, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class MarkdownFormatter:
    """Utility for markdown formatting."""
    
    @staticmethod
    def heading(level: int, text: str) -> str:
        """Generate markdown heading."""
        return "#" * level + " " + text
    
    @staticmethod
    def bold(text: str) -> str:
        """Make text bold."""
        return f"**{text}**"
    
    @staticmethod
    def italic(text: str) -> str:
        """Make text italic."""
        return f"*{text}*"
    
    @staticmethod
    def code_block(code: str, language: str = "") -> str:
        """Create code block."""
        return f"```{language}\n{code}\n```"
    
    @staticmethod
    def inline_code(code: str) -> str:
        """Inline code."""
        return f"`{code}`"
    
    @staticmethod
    def link(text: str, url: str) -> str:
        """Create markdown link."""
        return f"[{text}]({url})"
    
    @staticmethod
    def bullet_list(items: List[str]) -> str:
        """Create bullet list."""
        return "\n".join(f"- {item}" for item in items)
    
    @staticmethod
    def table(headers: List[str], rows: List[List[str]]) -> str:
        """Create markdown table."""
        header_line = "| " + " | ".join(headers) + " |"
        separator_line = "| " + " | ".join(["---"] * len(headers)) + " |"
        
        lines = [header_line, separator_line]
        for row in rows:
            lines.append("| " + " | ".join(row) + " |")
        
        return "\n".join(lines)


class MarkdownGenerator:
    """
    Generates publication-ready markdown documentation.
    
    Example:
        generator = MarkdownGenerator()
        markdown = generator.generate(system_documentation)
        
        with open("README.md", "w") as f:
            f.write(markdown)
    """
    
    def __init__(self, include_toc: bool = True, include_metadata: bool = True):
        """Initialize markdown generator."""
        self.include_toc = include_toc
        self.include_metadata = include_metadata
        self.formatter = MarkdownFormatter()
        
        logger.info(f"[OK] Markdown generator initialized")
    
    def generate(self, documentation) -> str:
        """
        Generate markdown from documentation.
        
        Args:
            documentation: SystemDocumentation instance
            
        Returns:
            Markdown string
        """
        lines = []
        
        # Title
        lines.append(self.formatter.heading(1, documentation.title))
        lines.append("")
        
        # Metadata header
        if self.include_metadata:
            lines.append(self.formatter.italic(documentation.description))
            lines.append("")
            lines.append(f"**Version:** {documentation.version}")
            lines.append(f"**Generated:** {documentation.generated}")
            lines.append("")
        
        # Table of contents
        if self.include_toc and documentation.sections:
            lines.append(self.formatter.heading(2, "Table of Contents"))
            lines.append("")
            
            for i, section in enumerate(documentation.sections, 1):
                anchor = section.title.lower().replace(" ", "-")
                lines.append(f"{i}. {self.formatter.link(section.title, f'#{anchor}')}")
            
            lines.append("")
        
        # Sections
        for section in documentation.sections:
            lines.extend(self._render_section(section, level=2))
            lines.append("")
        
        # Footer
        if documentation.metadata:
            lines.append("---")
            lines.append("")
            lines.append(self.formatter.heading(2, "Documentation Metadata"))
            lines.append("")
            
            for key, value in documentation.metadata.items():
                lines.append(f"- **{key}**: {value}")
            
            lines.append("")
        
        return "\n".join(lines)
    
    def _render_section(self, section, level: int = 2) -> List[str]:
        """Render a documentation section."""
        lines = []
        
        # Section heading
        lines.append(self.formatter.heading(level, section.title))
        lines.append("")
        
        # Section content
        if section.content:
            lines.append(section.content)
            lines.append("")
        
        # Subsections
        for subsection in section.subsections:
            lines.extend(self._render_section(subsection, level=level + 1))
        
        return lines
    
    def generate_table_of_contents(self, documentation) -> str:
        """Generate standalone table of contents."""
        lines = ["# Table of Contents", ""]
        
        for i, section in enumerate(documentation.sections, 1):
            anchor = section.title.lower().replace(" ", "-")
            lines.append(f"{i}. {self.formatter.link(section.title, f'#{anchor}')}")
            
            for j, subsection in enumerate(section.subsections, 1):
                sub_anchor = subsection.title.lower().replace(" ", "-")
                lines.append(
                    f"   {i}.{j} {self.formatter.link(subsection.title, f'#{sub_anchor}')}"
                )
        
        return "\n".join(lines)
    
    def generate_section(self, section, level: int = 2) -> str:
        """Generate markdown for a single section."""
        lines = self._render_section(section, level)
        return "\n".join(lines)
    
    def generate_data_models_table(self, models: List) -> str:
        """Generate a comparison table for data models."""
        if not models:
            return "No data models to display."
        
        headers = ["Model", "Version", "Fields", "Description"]
        rows = [
            [model.name, model.version, str(len(model.fields)), model.description[:50]]
            for model in models
        ]
        
        return self.formatter.table(headers, rows)
    
    def generate_decisions_table(self, decisions: List) -> str:
        """Generate a table of decisions."""
        if not decisions:
            return "No decisions to display."
        
        headers = ["ID", "Title", "Status", "Date", "Owner"]
        rows = [
            [d.id, d.title[:40], d.status.value, d.date, d.owner or "N/A"]
            for d in decisions
        ]
        
        return self.formatter.table(headers, rows)
    
    def generate_assumptions_report(self, assumptions: List) -> str:
        """Generate assumptions verification report."""
        if not assumptions:
            return "No assumptions to report."
        
        verified_count = sum(1 for a in assumptions if a[1].verified)
        total_count = len(assumptions)
        
        lines = [
            self.formatter.heading(2, "Assumptions Report"),
            "",
            f"**Verification Status:** {verified_count}/{total_count} verified ({(verified_count/total_count*100):.1f}%)",
            "",
            self.formatter.heading(3, "Verified Assumptions"),
            ""
        ]
        
        verified = [a for a in assumptions if a[1].verified]
        for decision_id, assumption in verified:
            lines.append(f"- [{decision_id}] {assumption.name} ✓")
        
        lines.append("")
        lines.append(self.formatter.heading(3, "Unverified Assumptions"))
        lines.append("")
        
        unverified = [a for a in assumptions if not a[1].verified]
        for decision_id, assumption in unverified:
            lines.append(f"- [{decision_id}] {assumption.name} ⚠")
            if assumption.risk_if_false:
                lines.append(f"  - **Risk:** {assumption.risk_if_false}")
        
        return "\n".join(lines)
