"""
Documentation Framework Tests
==============================

Comprehensive test suite for all documentation framework components.

Author: JMAY Framework
Version: 1.0.0
"""

import unittest
from datetime import datetime
import tempfile
from pathlib import Path
import json

from documentation_framework import (
    SchemaParser,
    DataModel,
    Field,
    FieldType,
    Constraint,
    LogAnalyzer,
    LogEntry,
    LogLevel,
    DecisionTracker,
    Decision,
    DecisionStatus,
    ImpactArea,
    Assumption,
    LiveDocumentationEngine,
    MarkdownGenerator,
    MarkdownFormatter,
    PDFExporter,
    NotionSyncer
)


class TestSchemaParser(unittest.TestCase):
    """Test schema parsing functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.parser = SchemaParser()
    
    def test_create_data_model(self):
        """Test creating a data model."""
        model = DataModel(
            name="User",
            description="User account model",
            version="1.0.0",
            fields=[
                Field(
                    name="id",
                    field_type=FieldType.UUID,
                    description="Unique user ID"
                ),
                Field(
                    name="email",
                    field_type=FieldType.EMAIL,
                    description="User email"
                )
            ]
        )
        
        self.assertEqual(model.name, "User")
        self.assertEqual(len(model.fields), 2)
    
    def test_invalid_model_name(self):
        """Test that invalid model name is rejected."""
        with self.assertRaises(ValueError):
            DataModel(
                name="",  # Empty name
                description="Test",
                version="1.0.0",
                fields=[]
            )
    
    def test_field_constraints(self):
        """Test field constraints."""
        field = Field(
            name="age",
            field_type=FieldType.INTEGER,
            constraints=[
                Constraint("min", 0),
                Constraint("max", 150)
            ]
        )
        
        self.assertEqual(len(field.constraints), 2)
    
    def test_schema_to_dict(self):
        """Test converting schema to dictionary."""
        model = DataModel(
            name="Test",
            description="Test model",
            version="1.0.0",
            fields=[Field(name="test", field_type=FieldType.STRING)]
        )
        
        data = model.to_dict()
        self.assertIn("name", data)
        self.assertIn("fields", data)
        self.assertEqual(data["version"], "1.0.0")


class TestLogAnalyzer(unittest.TestCase):
    """Test log analysis functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.analyzer = LogAnalyzer()
    
    def test_create_log_entry(self):
        """Test creating a log entry."""
        entry = LogEntry(
            timestamp="2024-01-10T10:00:00",
            level=LogLevel.ERROR,
            message="Database connection failed",
            component="database"
        )
        
        self.assertEqual(entry.component, "database")
        self.assertEqual(entry.level, LogLevel.ERROR)
    
    def test_pattern_detection(self):
        """Test detecting patterns in logs."""
        logs = [
            LogEntry("2024-01-10T10:00:00", LogLevel.ERROR, "database timeout", "db"),
            LogEntry("2024-01-10T10:01:00", LogLevel.ERROR, "connection pool full", "db"),
            LogEntry("2024-01-10T10:02:00", LogLevel.ERROR, "database unavailable", "db"),
        ]
        
        self.analyzer.logs = logs
        self.analyzer._extract_patterns()
        
        self.assertGreater(len(self.analyzer.patterns), 0)
    
    def test_error_summary(self):
        """Test error summary generation."""
        logs = [
            LogEntry("2024-01-10T10:00:00", LogLevel.ERROR, "test", "comp1"),
            LogEntry("2024-01-10T10:01:00", LogLevel.ERROR, "test", "comp1"),
            LogEntry("2024-01-10T10:02:00", LogLevel.ERROR, "test", "comp2"),
        ]
        
        self.analyzer.logs = logs
        summary = self.analyzer.get_error_summary()
        
        self.assertIn("comp1:ERROR", summary)
        self.assertEqual(summary.get("comp1:ERROR"), 2)


class TestDecisionTracker(unittest.TestCase):
    """Test decision tracking functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.tracker = DecisionTracker()
    
    def test_add_decision(self):
        """Test adding a decision."""
        decision = Decision(
            id="ADR-001",
            title="Use async/await",
            status=DecisionStatus.ACCEPTED,
            date="2024-01-10",
            context="Need better I/O performance",
            decision="Adopt async/await pattern",
            rationale="Improved resource utilization"
        )
        
        self.tracker.add_decision(decision)
        
        retrieved = self.tracker.get_decision("ADR-001")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.title, "Use async/await")
    
    def test_decision_validation(self):
        """Test that invalid decisions are rejected."""
        with self.assertRaises(ValueError):
            Decision(
                id="ADR-001",
                title="Test",
                status=DecisionStatus.ACCEPTED,
                date="2024-01-10",
                context="",  # Empty context
                decision="",  # Empty decision
                rationale=""
            )
    
    def test_assumptions(self):
        """Test decision assumptions."""
        assumption = Assumption(
            name="Python 3.8+",
            description="System requires Python 3.8 or later",
            verified=False,
            risk_if_false="System will not run"
        )
        
        decision = Decision(
            id="ADR-001",
            title="Use type hints",
            status=DecisionStatus.ACCEPTED,
            date="2024-01-10",
            context="Improve code quality",
            decision="Mandatory type hints everywhere",
            rationale="Better IDE support",
            assumptions=[assumption]
        )
        
        self.tracker.add_decision(decision)
        
        unverified = self.tracker.get_unverified_assumptions()
        self.assertEqual(len(unverified), 1)
    
    def test_decision_chain(self):
        """Test tracking decision chains (superseding)."""
        decision1 = Decision(
            id="ADR-001",
            title="Use PostgreSQL",
            status=DecisionStatus.SUPERSEDED,
            date="2024-01-01",
            context="Need database",
            decision="Use PostgreSQL",
            rationale="Good performance",
            superseded_by="ADR-002"
        )
        
        decision2 = Decision(
            id="ADR-002",
            title="Use MongoDB",
            status=DecisionStatus.IMPLEMENTED,
            date="2024-01-10",
            context="Need more flexibility",
            decision="Use MongoDB instead",
            rationale="Better schema flexibility",
            supersedes="ADR-001"
        )
        
        self.tracker.add_decision(decision1)
        self.tracker.add_decision(decision2)
        
        chain = self.tracker.get_decision_chain("ADR-001")
        self.assertEqual(len(chain), 2)
        self.assertEqual(chain[1].id, "ADR-002")


class TestDocumentationEngine(unittest.TestCase):
    """Test documentation generation."""
    
    def setUp(self):
        """Set up test fixtures."""
        with tempfile.TemporaryDirectory() as tmpdir:
            self.tmpdir = tmpdir
    
    def test_generate_documentation(self):
        """Test generating documentation."""
        engine = LiveDocumentationEngine()
        
        docs = engine.generate(title="Test System")
        
        self.assertEqual(docs.title, "Test System")
        self.assertGreater(len(docs.sections), 0)
    
    def test_documentation_sections(self):
        """Test that all required sections are generated."""
        engine = LiveDocumentationEngine()
        docs = engine.generate()
        
        section_titles = [s.title for s in docs.sections]
        
        self.assertIn("System Overview", section_titles)
        self.assertIn("Architectural Decisions", section_titles)
        self.assertIn("System Assumptions", section_titles)


class TestMarkdownGenerator(unittest.TestCase):
    """Test markdown generation."""
    
    def test_formatter_bold(self):
        """Test bold formatting."""
        text = MarkdownFormatter.bold("test")
        self.assertEqual(text, "**test**")
    
    def test_formatter_code(self):
        """Test code formatting."""
        code = MarkdownFormatter.code_block("print('hello')", "python")
        self.assertIn("```python", code)
    
    def test_formatter_table(self):
        """Test table formatting."""
        table = MarkdownFormatter.table(
            ["Name", "Value"],
            [["Test", "123"]]
        )
        
        self.assertIn("| Name", table)
        self.assertIn("| Test", table)
    
    def test_generate_markdown(self):
        """Test generating markdown documentation."""
        engine = LiveDocumentationEngine()
        docs = engine.generate()
        
        generator = MarkdownGenerator()
        markdown = generator.generate(docs)
        
        self.assertIn("# Test System", markdown)
        self.assertGreater(len(markdown), 100)


class TestPDFExporter(unittest.TestCase):
    """Test PDF export functionality."""
    
    def test_exporter_initialization(self):
        """Test initializing PDF exporter."""
        exporter = PDFExporter()
        
        formats = exporter.get_supported_formats()
        self.assertGreater(len(formats), 0)


class TestNotionSyncer(unittest.TestCase):
    """Test Notion sync functionality."""
    
    def test_syncer_initialization(self):
        """Test initializing Notion syncer."""
        syncer = NotionSyncer()
        
        status = syncer.get_sync_status()
        self.assertIn("last_sync", status)
        self.assertFalse(status["connected"])  # No token provided


if __name__ == '__main__':
    unittest.main()
