"""
Example 3: Complete System Documentation

Demonstrates:
- Analyzing schemas, logs, and decisions together
- Generating all documentation sections
- Exporting to multiple formats (Markdown, PDF)
"""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime
from living_docs import (
    LivingDocs,
    DocsConfig,
    DecisionTracker,
    DecisionStatus,
    DecisionImpact,
)


# Sample domain model
@dataclass
class Order:
    """Customer order in the e-commerce system"""
    id: str
    customer_id: str
    items: list
    total_amount: float
    status: str
    created_at: datetime
    payment_method: Optional[str] = None
    
    def is_paid(self) -> bool:
        """Check if order has been paid"""
        return self.status in ["paid", "shipped", "delivered"]


def create_sample_decisions():
    """Create sample architectural decisions"""
    tracker = DecisionTracker()
    
    tracker.add_decision(
        id="ADR-001",
        title="Use PostgreSQL for order database",
        context="Need ACID-compliant database for order management. High consistency requirements.",
        decision="Selected PostgreSQL 14 with read replicas for scaling.",
        consequences="Strong consistency guarantees. Need to manage connection pooling carefully.",
        status=DecisionStatus.ACCEPTED,
        impact=DecisionImpact.HIGH,
        alternatives=["MongoDB", "MySQL", "DynamoDB"],
        tags={"database", "orders"},
    )
    
    tracker.add_decision(
        id="ADR-002",
        title="Implement event-driven order status updates",
        context="Need to notify multiple services when order status changes.",
        decision="Use event bus (RabbitMQ) for order status change events.",
        consequences="Loose coupling between services. Need to handle eventual consistency.",
        status=DecisionStatus.ACCEPTED,
        impact=DecisionImpact.MEDIUM,
        alternatives=["Direct API calls", "Polling", "Webhooks"],
        tags={"architecture", "events"},
    )
    
    tracker.add_decision(
        id="ADR-003",
        title="Payment gateway selection",
        context="Need reliable payment processing with PCI compliance.",
        decision="Integrate Stripe for all payment processing.",
        consequences="External dependency on Stripe. Requires webhook handling for async updates.",
        status=DecisionStatus.ACCEPTED,
        impact=DecisionImpact.CRITICAL,
        alternatives=["PayPal", "Square", "Build custom"],
        tags={"payments", "external-api"},
    )
    
    return tracker


def main():
    print("=" * 60)
    print("Living Docs - Example 3: Complete Documentation")
    print("=" * 60)
    
    # Step 1: Setup configuration
    print("\n1. Setting up documentation configuration...")
    
    config = DocsConfig(
        component_name="OrderManagementSystem",
        version="2.0.0",
        output_dir="docs_output",
        formats={"markdown", "pdf"},  # Export to both formats
    )
    
    print(f"   - Component: {config.component_name}")
    print(f"   - Version: {config.version}")
    print(f"   - Formats: {', '.join(config.formats)}")
    
    # Step 2: Create sample decisions
    print("\n2. Loading architectural decisions...")
    
    decisions = create_sample_decisions()
    active_decisions = decisions.get_active_decisions()
    
    print(f"   - Loaded {len(active_decisions)} active decisions:")
    for decision in active_decisions:
        print(f"     • {decision.id}: {decision.title}")
    
    # Step 3: Extract insights from decisions
    print("\n3. Extracting insights from decisions...")
    
    assumptions = decisions.extract_assumptions()
    print(f"   - Assumptions: {len(assumptions)}")
    for assumption in assumptions[:2]:
        print(f"     • {assumption[:80]}...")
    
    failures = decisions.extract_failure_modes()
    print(f"   - Failure modes: {len(failures)}")
    for failure in failures[:2]:
        print(f"     • {failure['name']}")
    
    extensions = decisions.extract_extension_points()
    print(f"   - Extension points: {len(extensions)}")
    for ext in extensions[:2]:
        print(f"     • {ext['name']}")
    
    # Step 4: Generate documentation
    print("\n4. Generating complete documentation...")
    
    docs = LivingDocs(config)
    
    # Import for schema analysis
    from living_docs.schema_analyzer import SchemaAnalyzer, SchemaInfo
    
    analyzer = SchemaAnalyzer()
    order_info = analyzer.analyze_python_class(Order)
    schema_info = SchemaInfo(types=[order_info])
    
    sections = docs.doc_generator.generate(
        component_name=config.component_name,
        version=config.version,
        sources={
            "schemas": schema_info,
            "decisions": decisions,
        },
    )
    
    print(f"   - Generated {len(sections)} sections:")
    for section in sections:
        print(f"     • {section.title}")
    
    # Step 5: Export to markdown
    print("\n5. Exporting to Markdown...")
    
    docs.sections = sections
    md_path = docs.export_markdown()
    
    print(f"   ✓ Markdown: {md_path}")
    
    # Step 6: Export to PDF
    print("\n6. Exporting to PDF...")
    
    pdf_path = docs.export_pdf()
    print(f"   ✓ PDF: {pdf_path}")
    
    # Step 7: Generate decision log
    print("\n7. Generating decision log...")
    
    decision_log = decisions.generate_decision_log()
    decision_log_path = "docs_output/DECISION_LOG.md"
    
    with open(decision_log_path, 'w', encoding='utf-8') as f:
        f.write(decision_log)
    
    print(f"   ✓ Decision Log: {decision_log_path}")
    
    # Step 8: Display sample sections
    print("\n8. Sample documentation sections:")
    print("=" * 60)
    
    for section in sections:
        print(f"\n## {section.title}\n")
        
        # Show first 150 chars of content
        content = section.content
        if len(content) > 150:
            content = content[:150] + "..."
        
        print(content)
        print()
    
    # Step 9: Summary
    print("=" * 60)
    print("✓ Complete documentation generated!")
    print("\nGenerated files:")
    print(f"  • {md_path}")
    print(f"  • {pdf_path}")
    print(f"  • {decision_log_path}")
    print("\nDocumentation answers:")
    print("  • What it does (functionality)")
    print("  • What it assumes (preconditions)")
    print("  • What breaks it (failure modes)")
    print("  • How to extend it (extensibility)")
    print("=" * 60)


if __name__ == "__main__":
    main()
