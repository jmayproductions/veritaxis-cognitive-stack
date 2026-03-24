"""
Documentation Generator Module
===============================

Orchestrates schema, log, and decision information into living documentation.
Generates comprehensive system documentation automatically.

Author: JMAY Framework
Version: 1.0.0
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from pathlib import Path
from datetime import datetime
import logging

from .schema_parser import SchemaParser, DataModel
from .log_analyzer import LogAnalyzer, LogPattern
from .decision_tracker import DecisionTracker, Decision

logger = logging.getLogger(__name__)


@dataclass
class DocumentationSection:
    """A section of documentation."""
    title: str
    content: str
    subsections: List['DocumentationSection'] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "title": self.title,
            "content": self.content,
            "subsections": [s.to_dict() for s in self.subsections],
            "metadata": self.metadata
        }


@dataclass
class SystemDocumentation:
    """Complete system documentation."""
    title: str
    description: str
    version: str
    generated: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    sections: List[DocumentationSection] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "title": self.title,
            "description": self.description,
            "version": self.version,
            "generated": self.generated,
            "sections": [s.to_dict() for s in self.sections],
            "metadata": self.metadata
        }


class LiveDocumentationEngine:
    """
    Orchestrates all documentation sources into living documentation.
    
    Example:
        engine = LiveDocumentationEngine(
            schema_dir="./schemas/",
            log_dir="./logs/",
            decisions_file="./decisions.json"
        )
        
        docs = engine.generate()
        
        # Export to formats
        engine.export_markdown("docs/")
        engine.export_pdf("docs/system.pdf")
    """
    
    def __init__(
        self,
        schema_dir: str = "",
        log_dir: str = "",
        decisions_file: str = "decisions.json",
        config_file: str = ""
    ):
        """Initialize documentation engine."""
        self.schema_parser = SchemaParser(schema_dir)
        self.log_analyzer = LogAnalyzer(log_dir)
        self.decision_tracker = DecisionTracker(decisions_file)
        self.config_file = Path(config_file) if config_file else None
        
        self.documentation: Optional[SystemDocumentation] = None
        
        logger.info(f"[OK] Documentation engine initialized")
    
    def generate(self, title: str = "System Documentation") -> SystemDocumentation:
        """
        Generate living documentation from all sources.
        
        Args:
            title: Title of documentation
            
        Returns:
            SystemDocumentation instance
        """
        sections = []
        metadata = {}
        
        # Section 1: System Overview
        overview = self._generate_overview_section()
        sections.append(overview)
        
        # Section 2: Data Models (from schemas)
        models_section = self._generate_models_section()
        sections.append(models_section)
        
        # Section 3: Architectural Decisions
        decisions_section = self._generate_decisions_section()
        sections.append(decisions_section)
        
        # Section 4: What It Assumes
        assumptions_section = self._generate_assumptions_section()
        sections.append(assumptions_section)
        
        # Section 5: Operational Information (from logs)
        operations_section = self._generate_operations_section()
        sections.append(operations_section)
        
        # Section 6: Failure Modes
        failures_section = self._generate_failures_section()
        sections.append(failures_section)
        
        # Section 7: Extension Points
        extensions_section = self._generate_extensions_section()
        sections.append(extensions_section)
        
        # Metadata
        metadata = {
            "schema_count": len(self.schema_parser.get_all_models()),
            "decision_count": len(self.decision_tracker.get_all_decisions()),
            "log_entries_analyzed": len(self.log_analyzer.logs),
            "generated": datetime.utcnow().isoformat()
        }
        
        self.documentation = SystemDocumentation(
            title=title,
            description="Living documentation that auto-updates from schemas, logs, and decisions",
            version="1.0.0",
            sections=sections,
            metadata=metadata
        )
        
        logger.info(f"[OK] Generated documentation with {len(sections)} sections")
        return self.documentation
    
    def _generate_overview_section(self) -> DocumentationSection:
        """Generate system overview section."""
        content = """
# System Overview

This documentation is a **living system** that auto-generates from:
- **Schemas**: Data models and structure
- **Logs**: Operational patterns and failure modes
- **Decisions**: Architectural decisions and assumptions
- **Configuration**: System settings and constraints

The documentation updates automatically as these sources change.
        """.strip()
        
        return DocumentationSection(
            title="System Overview",
            content=content,
            metadata={"auto_generated": True}
        )
    
    def _generate_models_section(self) -> DocumentationSection:
        """Generate data models documentation section."""
        models = self.schema_parser.get_all_models()
        
        if not models:
            return DocumentationSection(
                title="Data Models",
                content="No data models found in schemas."
            )
        
        subsections = []
        
        for model in models:
            model_content = f"""
## {model.name}

**Version:** {model.version}
**Description:** {model.description}

### Fields

| Name | Type | Required | Description |
|------|------|----------|-------------|
"""
            for field in model.fields:
                model_content += f"| {field.name} | {field.field_type.value} | {'Yes' if field.required else 'No'} | {field.description} |\n"
            
            if model.relationships:
                model_content += "\n### Relationships\n\n"
                for field_name, related_model in model.relationships.items():
                    model_content += f"- **{field_name}** → {related_model}\n"
            
            if model.examples:
                model_content += "\n### Example\n\n```json\n"
                import json
                model_content += json.dumps(model.examples[0], indent=2)
                model_content += "\n```\n"
            
            subsections.append(DocumentationSection(
                title=model.name,
                content=model_content
            ))
        
        return DocumentationSection(
            title="Data Models",
            content=f"This system defines {len(models)} data models.",
            subsections=subsections,
            metadata={"auto_generated": True}
        )
    
    def _generate_decisions_section(self) -> DocumentationSection:
        """Generate architectural decisions section."""
        decisions = self.decision_tracker.get_all_decisions()
        
        if not decisions:
            return DocumentationSection(
                title="Architectural Decisions",
                content="No decisions recorded."
            )
        
        content = f"## Architectural Decisions\n\nTotal Decisions: {len(decisions)}\n"
        
        # Group by status
        for status in ['implemented', 'accepted', 'proposed']:
            status_decisions = [d for d in decisions if d.status.value == status]
            if status_decisions:
                content += f"\n### {status.title()} ({len(status_decisions)})\n\n"
                for decision in status_decisions:
                    content += f"- **{decision.id}**: {decision.title}\n"
        
        return DocumentationSection(
            title="Architectural Decisions",
            content=content,
            metadata={"decision_count": len(decisions), "auto_generated": True}
        )
    
    def _generate_assumptions_section(self) -> DocumentationSection:
        """Generate assumptions section."""
        assumptions = []
        
        for decision in self.decision_tracker.get_all_decisions():
            for assumption in decision.assumptions:
                assumptions.append({
                    "decision": decision.id,
                    "assumption": assumption.name,
                    "description": assumption.description,
                    "verified": assumption.verified,
                    "risk": assumption.risk_if_false
                })
        
        if not assumptions:
            return DocumentationSection(
                title="System Assumptions",
                content="No assumptions recorded."
            )
        
        content = f"## System Assumptions\n\nTotal: {len(assumptions)} | Verified: {sum(1 for a in assumptions if a['verified'])} | Unverified: {sum(1 for a in assumptions if not a['verified'])}\n\n"
        
        for assumption in assumptions:
            status = "✓ VERIFIED" if assumption['verified'] else "⚠ UNVERIFIED"
            content += f"### {assumption['assumption']} [{status}]\n"
            content += f"**From Decision:** {assumption['decision']}\n"
            content += f"**Description:** {assumption['description']}\n"
            if assumption['risk']:
                content += f"**Risk if False:** {assumption['risk']}\n"
            content += "\n"
        
        return DocumentationSection(
            title="System Assumptions",
            content=content,
            metadata={"assumption_count": len(assumptions), "auto_generated": True}
        )
    
    def _generate_operations_section(self) -> DocumentationSection:
        """Generate operational information section."""
        self.log_analyzer.analyze_all()
        patterns = self.log_analyzer.get_patterns()
        error_summary = self.log_analyzer.get_error_summary()
        
        content = f"""
## Operational Patterns

### Error Summary

Total Errors Analyzed: {len(self.log_analyzer.logs)}

| Component | Count |
|-----------|-------|
"""
        for key, count in list(error_summary.items())[:10]:
            content += f"| {key} | {count} |\n"
        
        if patterns:
            content += "\n### Common Patterns\n\n"
            for pattern in patterns:
                content += f"- **{pattern.pattern_name.replace('_', ' ').title()}** ({pattern.frequency} occurrences)\n"
                content += f"  - {pattern.description}\n"
        
        content += "\n### Health Check\n\n"
        content += "- Monitor error rates per component\n"
        content += "- Watch for pattern anomalies\n"
        content += "- Verify all critical systems operational\n"
        
        return DocumentationSection(
            title="Operational Information",
            content=content,
            metadata={"auto_generated": True}
        )
    
    def _generate_failures_section(self) -> DocumentationSection:
        """Generate failure modes section."""
        failure_modes = self.log_analyzer.get_failure_modes()
        
        content = "## Failure Modes\n\n"
        
        if failure_modes:
            content += "### Known Failure Modes\n\n"
            for i, failure in enumerate(failure_modes, 1):
                content += f"{i}. {failure}\n"
                content += "   - **Symptoms:** Check logs for related patterns\n"
                content += "   - **Recovery:** See operational runbook\n\n"
        else:
            content += "No failure modes detected in current logs.\n\n"
        
        content += """
### Risk Analysis

Unverified Assumptions: """
        
        unverified = self.decision_tracker.get_unverified_assumptions()
        content += f"{len(unverified)}\n\n"
        
        if unverified:
            content += "These assumptions should be validated:\n\n"
            for decision_id, assumption in unverified[:5]:
                content += f"- [{decision_id}] {assumption.name}\n"
        
        return DocumentationSection(
            title="Failure Modes & Risks",
            content=content,
            metadata={"auto_generated": True}
        )
    
    def _generate_extensions_section(self) -> DocumentationSection:
        """Generate extension points section."""
        content = """
## How to Extend

### Adding New Data Models

1. Create a new schema file in `schemas/`
2. Define model structure with fields and constraints
3. Re-run documentation generation
4. Documentation updates automatically

### Adding Decisions

1. Create an ADR (Architecture Decision Record)
2. Add to decision tracker with ID, context, and rationale
3. Include all assumptions
4. Mark as ACCEPTED when implemented

### Monitoring New Components

1. Add component to logging configuration
2. Logs automatically included in analysis
3. Patterns and anomalies detected
4. Operational documentation updates

### Integration Points

- **Schema Parser**: Extend for new schema formats (YAML, Protobuf)
- **Log Analyzer**: Add pattern detectors for new error types
- **Decision Tracker**: Link decisions to code/commits
- **Exporters**: Add formats (HTML, Wiki, Confluence)
        """.strip()
        
        return DocumentationSection(
            title="How to Extend",
            content=content,
            metadata={"auto_generated": True}
        )
    
    def get_documentation(self) -> Optional[SystemDocumentation]:
        """Get current documentation."""
        return self.documentation
    
    def get_section(self, title: str) -> Optional[DocumentationSection]:
        """Get a documentation section by title."""
        if not self.documentation:
            return None
        
        for section in self.documentation.sections:
            if section.title == title:
                return section
        
        return None
    
    def export_markdown(self, output_dir: str) -> str:
        """
        Export documentation as markdown.
        
        Args:
            output_dir: Directory to export to
            
        Returns:
            Path to exported markdown file
        """
        if not self.documentation:
            raise ValueError("No documentation generated yet. Call generate() first.")
        
        from .markdown_generator import MarkdownGenerator
        
        generator = MarkdownGenerator()
        markdown = generator.generate(self.documentation)
        
        output_path = Path(output_dir) / "DOCUMENTATION.md"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown)
        
        logger.info(f"[OK] Exported markdown to {output_path}")
        return str(output_path)
    
    def export_pdf(self, output_file: str):
        """Export documentation as PDF."""
        from .pdf_exporter import PDFExporter
        
        if not self.documentation:
            raise ValueError("No documentation generated yet. Call generate() first.")
        
        exporter = PDFExporter()
        exporter.export(self.documentation, output_file)
        
        logger.info(f"[OK] Exported PDF to {output_file}")
    
    def sync_notion(self, api_token: str, page_id: str) -> bool:
        """Sync documentation to Notion."""
        from .notion_sync import NotionSyncer
        
        if not self.documentation:
            raise ValueError("No documentation generated yet. Call generate() first.")
        
        syncer = NotionSyncer(api_token=api_token)
        success = syncer.sync(self.documentation, page_id)
        
        if success:
            logger.info(f"[OK] Synced documentation to Notion")
        
        return success
