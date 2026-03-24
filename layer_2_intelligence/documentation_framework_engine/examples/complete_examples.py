#!/usr/bin/env python3
"""
Documentation Framework - Example Usage
========================================

Demonstrates all features of the living documentation system.

Author: JMAY Framework
Version: 1.0.0
"""

import sys
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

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
    MarkdownGenerator
)


def example_1_schema_parsing():
    """Example 1: Parse and document data schemas."""
    print("\n" + "="*60)
    print("EXAMPLE 1: Schema Parsing & Data Model Documentation")
    print("="*60 + "\n")
    
    # Create a data model
    user_model = DataModel(
        name="User",
        description="User account with authentication",
        version="1.0.0",
        fields=[
            Field(
                name="id",
                field_type=FieldType.UUID,
                description="Unique user identifier",
                required=True,
                example="550e8400-e29b-41d4-a716-446655440000"
            ),
            Field(
                name="email",
                field_type=FieldType.EMAIL,
                description="User email address",
                required=True,
                example="user@example.com",
                constraints=[
                    Constraint("max_length", 255, "Email max length")
                ]
            ),
            Field(
                name="age",
                field_type=FieldType.INTEGER,
                description="User age",
                required=False,
                constraints=[
                    Constraint("min", 13),
                    Constraint("max", 120)
                ]
            ),
            Field(
                name="roles",
                field_type=FieldType.ARRAY,
                description="User roles/permissions",
                required=False
            )
        ],
        relationships={
            "organization_id": "Organization"
        }
    )
    
    print(f"[OK] Created data model: {user_model.name}")
    print(f"     Fields: {len(user_model.fields)}")
    print(f"     Relationships: {list(user_model.relationships.keys())}")
    print()
    
    # Display field information
    print("Field Details:")
    print("-" * 60)
    for field in user_model.fields:
        required = "Required" if field.required else "Optional"
        print(f"  • {field.name:<20} {field.field_type.value:<10} {required}")
        if field.constraints:
            for constraint in field.constraints:
                print(f"    ├─ {constraint.constraint_type}: {constraint.value}")


def example_2_log_analysis():
    """Example 2: Analyze logs for patterns and failure modes."""
    print("\n" + "="*60)
    print("EXAMPLE 2: Log Analysis & Pattern Detection")
    print("="*60 + "\n")
    
    analyzer = LogAnalyzer()
    
    # Simulate log entries
    sample_logs = [
        LogEntry("2024-01-10T10:00:00", LogLevel.ERROR, "database connection timeout", "database"),
        LogEntry("2024-01-10T10:01:00", LogLevel.ERROR, "connection pool exhausted", "database"),
        LogEntry("2024-01-10T10:02:00", LogLevel.WARNING, "auth token invalid format", "auth"),
        LogEntry("2024-01-10T10:03:00", LogLevel.ERROR, "rate limit exceeded", "api"),
        LogEntry("2024-01-10T10:04:00", LogLevel.CRITICAL, "database down", "database"),
    ]
    
    analyzer.logs = sample_logs
    analyzer._extract_patterns()
    
    print(f"[OK] Analyzed {len(analyzer.logs)} log entries")
    print()
    
    patterns = analyzer.get_patterns()
    print(f"Detected Patterns ({len(patterns)}):")
    print("-" * 60)
    for pattern in patterns:
        print(f"  • {pattern.pattern_name:<25} Severity: {pattern.severity:<10} Count: {pattern.frequency}")
    
    print()
    
    error_summary = analyzer.get_error_summary()
    print("Error Summary by Component:")
    print("-" * 60)
    for component, count in error_summary.items():
        print(f"  • {component:<30} {count} errors")


def example_3_decision_tracking():
    """Example 3: Track architectural decisions and assumptions."""
    print("\n" + "="*60)
    print("EXAMPLE 3: Decision Tracking & Assumptions")
    print("="*60 + "\n")
    
    tracker = DecisionTracker()
    
    # Add a decision
    decision = Decision(
        id="ADR-001",
        title="Use async/await for I/O operations",
        status=DecisionStatus.IMPLEMENTED,
        date="2024-01-05",
        context="System experiences high I/O load from multiple concurrent sources. Synchronous I/O handling causes thread pool exhaustion.",
        decision="Adopt async/await pattern using asyncio and aiohttp for all I/O operations.",
        rationale="Better resource utilization, improved responsiveness, scales with CPU cores rather than thread count",
        consequences=[
            "Code is more complex with async/await patterns",
            "Requires careful error handling in async context",
            "Not compatible with blocking libraries (requires alternatives)"
        ],
        alternatives=[
            "Use thread pool (rejected: not scalable)",
            "Use process pool (rejected: too heavyweight)"
        ],
        assumptions=[
            Assumption(
                name="Python has mature async ecosystem",
                description="Libraries like asyncio, aiohttp, sqlalchemy async support are production-ready",
                verified=True,
                verified_date="2024-01-08"
            ),
            Assumption(
                name="Team familiar with async patterns",
                description="Development team has experience with async/await in Python",
                verified=False,
                risk_if_false="High defect rate, slow development, subtle bugs in concurrency"
            )
        ],
        impacted_areas=[ImpactArea.ARCHITECTURE, ImpactArea.PERFORMANCE, ImpactArea.MAINTAINABILITY],
        owner="Architecture Team",
        implementation_date="2024-01-09"
    )
    
    tracker.add_decision(decision)
    
    print(f"[OK] Added decision: {decision.id}")
    print(f"     Title: {decision.title}")
    print(f"     Status: {decision.status.value}")
    print(f"     Impacted Areas: {[a.value for a in decision.impacted_areas]}")
    print()
    
    # Check assumptions
    unverified = tracker.get_unverified_assumptions()
    print(f"Assumptions Status:")
    print("-" * 60)
    for dec_id, assumption in unverified:
        print(f"  ⚠ {assumption.name} (from {dec_id})")
        print(f"     Risk: {assumption.risk_if_false}")


def example_4_live_documentation():
    """Example 4: Generate living documentation."""
    print("\n" + "="*60)
    print("EXAMPLE 4: Live Documentation Generation")
    print("="*60 + "\n")
    
    # Create documentation engine
    engine = LiveDocumentationEngine()
    
    # Generate documentation
    docs = engine.generate(title="E-Commerce Platform")
    
    print(f"[OK] Generated documentation: {docs.title}")
    print(f"     Version: {docs.version}")
    print(f"     Sections: {len(docs.sections)}")
    print()
    
    print("Documentation Sections:")
    print("-" * 60)
    for i, section in enumerate(docs.sections, 1):
        print(f"  {i}. {section.title}")
        for subsection in section.subsections:
            print(f"     ├─ {subsection.title}")


def example_5_markdown_export():
    """Example 5: Export documentation as markdown."""
    print("\n" + "="*60)
    print("EXAMPLE 5: Markdown Export")
    print("="*60 + "\n")
    
    # Generate documentation
    engine = LiveDocumentationEngine()
    docs = engine.generate(title="API Documentation")
    
    # Generate markdown
    generator = MarkdownGenerator(include_toc=True)
    markdown = generator.generate(docs)
    
    print(f"[OK] Generated markdown ({len(markdown)} characters)")
    print()
    
    # Show preview
    lines = markdown.split('\n')[:20]
    print("Markdown Preview:")
    print("-" * 60)
    for line in lines:
        print(line)
    print("...")


def example_6_complete_workflow():
    """Example 6: Complete documentation workflow."""
    print("\n" + "="*60)
    print("EXAMPLE 6: Complete Documentation Workflow")
    print("="*60 + "\n")
    
    print("[INFO] Building complete system documentation...")
    print()
    
    # 1. Create data models
    print("Step 1: Defining data models...")
    order_model = DataModel(
        name="Order",
        description="Customer order",
        version="1.0.0",
        fields=[
            Field("id", FieldType.UUID, required=True),
            Field("customer_id", FieldType.UUID, required=True),
            Field("total_amount", FieldType.FLOAT, required=True),
            Field("status", FieldType.STRING, required=True)
        ]
    )
    print(f"   ✓ Created {order_model.name} model")
    print()
    
    # 2. Add decisions
    print("Step 2: Recording architectural decisions...")
    tracker = DecisionTracker()
    decision = Decision(
        id="ADR-001",
        title="Use REST API",
        status=DecisionStatus.ACCEPTED,
        date="2024-01-10",
        context="Need to expose system functionality",
        decision="Implement RESTful API",
        rationale="Industry standard, well-understood by teams",
        impacted_areas=[ImpactArea.ARCHITECTURE]
    )
    tracker.add_decision(decision)
    print(f"   ✓ Recorded {decision.id}: {decision.title}")
    print()
    
    # 3. Generate documentation
    print("Step 3: Generating living documentation...")
    engine = LiveDocumentationEngine()
    docs = engine.generate(title="Order Management System")
    print(f"   ✓ Generated {len(docs.sections)} documentation sections")
    print()
    
    # 4. Export
    print("Step 4: Exporting documentation...")
    generator = MarkdownGenerator()
    markdown = generator.generate(docs)
    print(f"   ✓ Generated {len(markdown)} characters of markdown")
    print()
    
    print("[OK] ===== Documentation Workflow Complete =====")
    print(f"[OK] System: {docs.title} (v{docs.version})")
    print(f"[OK] Sections: {len(docs.sections)}")


if __name__ == "__main__":
    print("\n" + "="*60)
    print("DOCUMENTATION FRAMEWORK - COMPLETE EXAMPLES")
    print("="*60)
    
    try:
        example_1_schema_parsing()
        example_2_log_analysis()
        example_3_decision_tracking()
        example_4_live_documentation()
        example_5_markdown_export()
        example_6_complete_workflow()
        
        print("\n" + "="*60)
        print("[OK] ===== ALL EXAMPLES COMPLETED SUCCESSFULLY =====")
        print("[OK] Documentation Framework is fully functional")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n[ERROR] Example failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
