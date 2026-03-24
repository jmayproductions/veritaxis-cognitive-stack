"""
Living Docs - Main Orchestrator

Coordinates all documentation generation:
- Analyzes schemas, logs, and decisions
- Generates documentation sections
- Exports to multiple formats
- Handles automatic updates
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Set
from datetime import datetime
from enum import Enum
import os

from .doc_generator import (
    DocumentationGenerator,
    DocumentSection,
    DocumentMetadata,
    GenerationConfig,
    SectionType,
)
from .schema_analyzer import SchemaAnalyzer, SchemaInfo, TypeInfo
from .log_analyzer import LogAnalyzer, LogInsight
from .decision_tracker import DecisionTracker, Decision
from .markdown_generator import MarkdownGenerator, MarkdownConfig
from .notion_sync import NotionSync, NotionConfig
from .pdf_exporter import PDFExporter, PDFConfig


class UpdateTrigger(Enum):
    """Triggers for documentation updates"""
    MANUAL = "manual"
    SCHEMA_CHANGE = "schema_change"
    LOG_ANALYSIS = "log_analysis"
    DECISION_UPDATE = "decision_update"
    SCHEDULED = "scheduled"


@dataclass
class DocsConfig:
    """Configuration for living documentation"""
    component_name: str
    version: str
    source_paths: Dict[str, str] = field(default_factory=dict)
    output_dir: str = "docs"
    formats: Set[str] = field(default_factory=lambda: {"markdown"})
    generation_config: Optional[GenerationConfig] = None
    markdown_config: Optional[MarkdownConfig] = None
    notion_config: Optional[NotionConfig] = None
    pdf_config: Optional[PDFConfig] = None
    auto_update: bool = False
    update_triggers: Set[UpdateTrigger] = field(default_factory=lambda: {UpdateTrigger.MANUAL})
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "component_name": self.component_name,
            "version": self.version,
            "source_paths": self.source_paths,
            "output_dir": self.output_dir,
            "formats": list(self.formats),
            "auto_update": self.auto_update,
            "update_triggers": [t.value for t in self.update_triggers],
        }


@dataclass
class DocumentationReport:
    """Report of documentation generation"""
    generated_at: datetime
    sections_generated: int
    formats_exported: List[str]
    sources_analyzed: Dict[str, int]
    output_files: List[str]
    errors: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "generated_at": self.generated_at.isoformat(),
            "sections_generated": self.sections_generated,
            "formats_exported": self.formats_exported,
            "sources_analyzed": self.sources_analyzed,
            "output_files": self.output_files,
            "errors": self.errors,
        }


class LivingDocs:
    """
    Living Documentation System
    
    Main orchestrator that:
    - Analyzes schemas, logs, and decisions
    - Generates comprehensive documentation
    - Exports to multiple formats (Markdown, Notion, PDF)
    - Supports automatic updates
    
    The documentation answers key questions:
    - What it does (functionality)
    - What it assumes (preconditions)
    - What breaks it (failure modes)
    - How to extend it (extensibility)
    """
    
    def __init__(self, config: DocsConfig):
        """
        Initialize living documentation system
        
        Args:
            config: Documentation configuration
            
        Example:
            >>> config = DocsConfig(
            ...     component_name="UserService",
            ...     version="1.0.0",
            ...     source_paths={
            ...         "schemas": "src/models",
            ...         "logs": "logs/app.log",
            ...         "decisions": "docs/adr"
            ...     },
            ...     formats={"markdown", "pdf"}
            ... )
            >>> docs = LivingDocs(config)
        """
        self.config = config
        
        # Initialize components
        self.doc_generator = DocumentationGenerator(
            config.generation_config or GenerationConfig()
        )
        self.schema_analyzer = SchemaAnalyzer()
        self.log_analyzer = LogAnalyzer()
        self.decision_tracker = DecisionTracker()
        
        # Initialize exporters
        self.markdown_generator = MarkdownGenerator(
            config.markdown_config or MarkdownConfig()
        )
        self.notion_sync = None
        if config.notion_config:
            self.notion_sync = NotionSync(config.notion_config)
        
        self.pdf_exporter = PDFExporter(
            config.pdf_config or PDFConfig()
        )
        
        self.sections: List[DocumentSection] = []
        self.last_generated: Optional[datetime] = None
        
    def generate(self) -> DocumentationReport:
        """
        Generate complete documentation
        
        Returns:
            DocumentationReport with generation results
            
        Example:
            >>> docs = LivingDocs(config)
            >>> report = docs.generate()
            >>> print(f"Generated {report.sections_generated} sections")
            >>> print(f"Exported to: {', '.join(report.formats_exported)}")
        """
        report = DocumentationReport(
            generated_at=datetime.now(),
            sections_generated=0,
            formats_exported=[],
            sources_analyzed={},
            output_files=[],
        )
        
        # 1. Analyze sources
        sources = self._analyze_sources(report)
        
        # 2. Generate documentation sections
        self.sections = self.doc_generator.generate(
            component_name=self.config.component_name,
            version=self.config.version,
            sources=sources,
        )
        report.sections_generated = len(self.sections)
        
        # 3. Export to requested formats
        self._export_all_formats(report)
        
        self.last_generated = report.generated_at
        return report
    
    def update(self, trigger: UpdateTrigger = UpdateTrigger.MANUAL) -> DocumentationReport:
        """
        Update documentation
        
        Args:
            trigger: What triggered the update
            
        Returns:
            DocumentationReport with update results
        """
        if trigger not in self.config.update_triggers and trigger != UpdateTrigger.MANUAL:
            # Trigger not enabled
            return DocumentationReport(
                generated_at=datetime.now(),
                sections_generated=0,
                formats_exported=[],
                sources_analyzed={},
                output_files=[],
                errors=[f"Trigger {trigger.value} not enabled"],
            )
        
        return self.generate()
    
    def export_markdown(self, output_path: Optional[str] = None) -> str:
        """
        Export documentation to markdown
        
        Args:
            output_path: Optional custom output path
            
        Returns:
            Path to generated markdown file
        """
        markdown = self.markdown_generator.generate(
            title=f"{self.config.component_name} Documentation",
            sections=self.sections,
            metadata={
                "Component": self.config.component_name,
                "Version": self.config.version,
                "Generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            },
        )
        
        if not output_path:
            os.makedirs(self.config.output_dir, exist_ok=True)
            output_path = os.path.join(
                self.config.output_dir,
                f"{self.config.component_name}_documentation.md"
            )
        
        self.markdown_generator.save(markdown, output_path)
        return output_path
    
    def export_notion(self) -> List[Any]:
        """
        Export documentation to Notion
        
        Returns:
            List of created Notion pages
        """
        if not self.notion_sync:
            raise ValueError("Notion sync not configured")
        
        return self.notion_sync.sync_documentation(self.sections)
    
    def export_pdf(self, output_path: Optional[str] = None) -> str:
        """
        Export documentation to PDF
        
        Args:
            output_path: Optional custom output path
            
        Returns:
            Path to generated PDF file
        """
        if not output_path:
            os.makedirs(self.config.output_dir, exist_ok=True)
            output_path = os.path.join(
                self.config.output_dir,
                f"{self.config.component_name}_documentation.pdf"
            )
        
        # Generate markdown first
        markdown = self.markdown_generator.generate(
            title=f"{self.config.component_name} Documentation",
            sections=self.sections,
        )
        
        # Convert to PDF
        self.pdf_exporter.export(markdown, output_path)
        return output_path
    
    def _analyze_sources(self, report: DocumentationReport) -> Dict[str, Any]:
        """Analyze all configured sources"""
        sources = {}
        
        # Analyze schemas
        if "schemas" in self.config.source_paths:
            schema_path = self.config.source_paths["schemas"]
            if os.path.isfile(schema_path):
                schema_info = self.schema_analyzer.analyze_module(schema_path)
                sources["schemas"] = schema_info
                report.sources_analyzed["schemas"] = len(schema_info.types)
            elif os.path.isdir(schema_path):
                # Analyze all Python files in directory
                all_schemas = SchemaInfo()
                count = 0
                for filename in os.listdir(schema_path):
                    if filename.endswith('.py'):
                        filepath = os.path.join(schema_path, filename)
                        schema_info = self.schema_analyzer.analyze_module(filepath)
                        all_schemas.types.extend(schema_info.types)
                        count += len(schema_info.types)
                sources["schemas"] = all_schemas
                report.sources_analyzed["schemas"] = count
        
        # Analyze logs
        if "logs" in self.config.source_paths:
            log_path = self.config.source_paths["logs"]
            if os.path.isfile(log_path):
                self.log_analyzer.parse_log_file(log_path)
                log_insights = self.log_analyzer.analyze()
                sources["logs"] = log_insights
                report.sources_analyzed["logs"] = log_insights.total_entries
        
        # Analyze decisions
        if "decisions" in self.config.source_paths:
            decision_path = self.config.source_paths["decisions"]
            if os.path.isdir(decision_path):
                count = self.decision_tracker.load_from_adr_directory(decision_path)
                sources["decisions"] = self.decision_tracker
                report.sources_analyzed["decisions"] = count
            elif os.path.isfile(decision_path) and decision_path.endswith('.json'):
                self.decision_tracker.load_from_json(decision_path)
                sources["decisions"] = self.decision_tracker
                report.sources_analyzed["decisions"] = len(self.decision_tracker.decisions)
        
        return sources
    
    def _export_all_formats(self, report: DocumentationReport) -> None:
        """Export to all requested formats"""
        os.makedirs(self.config.output_dir, exist_ok=True)
        
        # Markdown
        if "markdown" in self.config.formats:
            try:
                path = self.export_markdown()
                report.output_files.append(path)
                report.formats_exported.append("markdown")
            except Exception as e:
                report.errors.append(f"Markdown export failed: {e}")
        
        # Notion
        if "notion" in self.config.formats and self.notion_sync:
            try:
                pages = self.export_notion()
                report.output_files.extend([p.url for p in pages if p.url])
                report.formats_exported.append("notion")
            except Exception as e:
                report.errors.append(f"Notion export failed: {e}")
        
        # PDF
        if "pdf" in self.config.formats:
            try:
                path = self.export_pdf()
                report.output_files.append(path)
                report.formats_exported.append("pdf")
            except Exception as e:
                report.errors.append(f"PDF export failed: {e}")
    
    def get_section(self, section_type: SectionType) -> Optional[DocumentSection]:
        """Get a specific section by type"""
        for section in self.sections:
            if section.type == section_type:
                return section
        return None
    
    def add_custom_section(
        self,
        title: str,
        content: str,
        section_type: SectionType = SectionType.EXAMPLES,
    ) -> None:
        """
        Add a custom documentation section
        
        Args:
            title: Section title
            content: Section content
            section_type: Type of section
        """
        section = DocumentSection(
            type=section_type,
            title=title,
            content=content,
            auto_generated=False,
        )
        self.sections.append(section)
