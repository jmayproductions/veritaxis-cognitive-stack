"""
Living System Documentation Framework

Auto-generates and maintains documentation from:
- Code schemas and type definitions
- System logs and events
- Architectural decisions
- Usage patterns

Generates documentation sections:
- What it does (functionality)
- What it assumes (preconditions)
- What breaks it (failure modes)
- How to extend it (extensibility)

Supports multiple output formats:
- Markdown files
- Notion pages
- PDF documents
"""

from .doc_generator import (
    DocumentationGenerator,
    DocumentSection,
    DocumentMetadata,
    GenerationConfig,
)
from .schema_analyzer import (
    SchemaAnalyzer,
    SchemaInfo,
    TypeInfo,
    FieldInfo,
)
from .log_analyzer import (
    LogAnalyzer,
    LogEntry,
    LogPattern,
    LogInsight,
    LogLevel,
)
from .decision_tracker import (
    DecisionTracker,
    Decision,
    DecisionStatus,
    DecisionImpact,
)
from .markdown_generator import (
    MarkdownGenerator,
    MarkdownConfig,
    MarkdownSection,
)
from .notion_sync import (
    NotionSync,
    NotionConfig,
    NotionPage,
)
from .pdf_exporter import (
    PDFExporter,
    PDFConfig,
    PDFStyle,
)
from .living_docs import (
    LivingDocs,
    DocsConfig,
    UpdateTrigger,
    DocumentationReport,
)

__version__ = "1.0.0"
__all__ = [
    # Core generator
    "DocumentationGenerator",
    "DocumentSection",
    "DocumentMetadata",
    "GenerationConfig",
    # Schema analysis
    "SchemaAnalyzer",
    "SchemaInfo",
    "TypeInfo",
    "FieldInfo",
    # Log analysis
    "LogAnalyzer",
    "LogEntry",
    "LogPattern",
    "LogInsight",
    "LogLevel",
    # Decision tracking
    "DecisionTracker",
    "Decision",
    "DecisionStatus",
    "DecisionImpact",
    # Markdown generation
    "MarkdownGenerator",
    "MarkdownConfig",
    "MarkdownSection",
    # Notion sync
    "NotionSync",
    "NotionConfig",
    "NotionPage",
    # PDF export
    "PDFExporter",
    "PDFConfig",
    "PDFStyle",
    # Main orchestrator
    "LivingDocs",
    "DocsConfig",
    "UpdateTrigger",
    "DocumentationReport",
]
