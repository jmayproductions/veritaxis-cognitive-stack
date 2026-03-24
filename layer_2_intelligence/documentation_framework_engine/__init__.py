"""
Documentation & Handoff Frameworks
===================================

Living system documentation that auto-updates from schemas, logs, decisions, and configs.

Components:
-----------
1. Schema Parser
   - Extracts structure from JSON/YAML schemas
   - Generates data model documentation
   - Documents field constraints and types
   - Tracks relationships

2. Log Analyzer
   - Parses operational logs
   - Extracts patterns and anomalies
   - Generates operational runbooks
   - Documents failure modes

3. Decision Tracker
   - Tracks architectural decisions
   - Documents assumptions
   - Records decision rationale
   - Tracks change history

4. Documentation Generator
   - Orchestrates all sources
   - Generates living documentation
   - Updates automatically from sources
   - Maintains documentation freshness

5. Export Modules
   - Markdown generator (primary)
   - Notion sync (cloud backup)
   - PDF export (shareable)

Usage:
------
    from documentation_framework import LiveDocumentationEngine
    
    # Initialize engine
    engine = LiveDocumentationEngine(
        schema_path="./schemas/",
        log_path="./logs/",
        decision_path="./decisions.json"
    )
    
    # Generate living documentation
    docs = engine.generate()
    
    # Export to various formats
    engine.export_markdown("docs/")
    engine.export_pdf("docs/system.pdf")
    engine.sync_notion(token="...", page_id="...")

Author: JMAY Framework
Version: 1.0.0
License: See LICENSE file
"""

__version__ = "1.0.0"
__author__ = "JMAY Framework"
__status__ = "Production"

from .schema_parser import (
    SchemaParser,
    DataModel,
    Field,
    FieldType,
    Constraint
)

from .log_analyzer import (
    LogAnalyzer,
    LogEntry,
    LogLevel,
    LogPattern,
    Anomaly,
    AnomalyDetector
)

from .decision_tracker import (
    DecisionTracker,
    Decision,
    DecisionStatus,
    ImpactArea,
    Assumption
)

from .doc_generator import (
    LiveDocumentationEngine,
    DocumentationSection,
    SystemDocumentation
)

from .markdown_generator import (
    MarkdownGenerator,
    MarkdownFormatter
)

from .notion_sync import (
    NotionSyncer,
    NotionConfig
)

from .pdf_exporter import (
    PDFExporter,
    PDFConfig
)

__all__ = [
    # Schema Parser
    "SchemaParser",
    "DataModel",
    "Field",
    "FieldType",
    "Constraint",
    
    # Log Analyzer
    "LogAnalyzer",
    "LogEntry",
    "LogLevel",
    "LogPattern",
    "Anomaly",
    "AnomalyDetector",
    
    # Decision Tracker
    "DecisionTracker",
    "Decision",
    "DecisionStatus",
    "ImpactArea",
    "Assumption",
    
    # Core Documentation
    "LiveDocumentationEngine",
    "DocumentationSection",
    "SystemDocumentation",
    
    # Exporters
    "MarkdownGenerator",
    "MarkdownFormatter",
    "NotionSyncer",
    "NotionConfig",
    "PDFExporter",
    "PDFConfig",
]
