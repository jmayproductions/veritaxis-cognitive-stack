"""
Example usage of the Assumption-to-System Translator framework.
Demonstrates all major features: extraction, ledger management, and export.
"""

from pathlib import Path
from assumption_to_system_translator import (
    AssumptionExtractor,
    AssumptionLedger,
    AssumptionExporter,
    ReportGenerator,
)


# ============================================================================
# EXAMPLE 1: Extract assumptions from messy founder notes
# ============================================================================

MESSY_IDEA = """
We're building a marketplace for freelance designers. 
Users will post design jobs and designers bid on them.
We'll take 15% commission.

The market is huge - there are millions of designers and clients globally.
We'll probably get traction in 3 months.
Users will use mobile, so we need an app.

Payment will be Stripe. 
Designers in developing countries will use our platform because rates are lower.
We don't need insurance or anything for payments - Stripe handles it.

Design jobs are complex and we'll need to moderate quality somehow.
Maybe AI? Or community voting?

We'll target US first, then expand globally.
Designers will upload portfolios - we can use that for matching.
"""


def example_1_extract():
    """Extract assumptions from messy input."""
    print("\n" + "="*80)
    print("EXAMPLE 1: Extract Assumptions from Messy Input")
    print("="*80)
    
    extractor = AssumptionExtractor()
    
    print("\n📝 Input:")
    print(MESSY_IDEA)
    
    print("\n🔍 Extracting assumptions...\n")
    assumptions = extractor.extract(MESSY_IDEA)
    
    # Check quality
    quality = extractor.validate_quality(assumptions)
    print(f"✅ Extracted {quality['total_count']} assumptions")
    print(f"   Critical: {quality['severity_distribution']['Existential'] + quality['severity_distribution']['High']}")
    print(f"   Implied: {sum(1 for a in assumptions if a.clarity == 'Implied')}")
    
    if quality['quality_issues']:
        print("\n⚠️  Quality Issues:")
        for issue in quality['quality_issues']:
            print(f"   {issue}")
    
    # Print assumptions
    print("\n📋 Extracted Assumptions:")
    for a in assumptions:
        severity_emoji = {"Existential": "🔴", "High": "🟠", "Medium": "🟡", "Low": "🟢"}.get(a.severity)
        clarity = "✓" if a.clarity == "Explicit" else "?"
        print(f"\n{severity_emoji} [{a.id}] {clarity} {a.statement}")
        print(f"   Why: {a.why_it_exists}")
        print(f"   Risk: {a.what_breaks}")
    
    return assumptions


# ============================================================================
# EXAMPLE 2: Manage assumptions in a ledger
# ============================================================================

def example_2_ledger(assumptions):
    """Create and manage a ledger of assumptions."""
    print("\n" + "="*80)
    print("EXAMPLE 2: Manage Assumptions in Ledger")
    print("="*80)
    
    # Create ledger
    ledger = AssumptionLedger(Path("assumptions_ledger.json"))
    ledger.add_assumptions(assumptions)
    ledger.save()
    
    print(f"\n✅ Created ledger with {len(ledger)} assumptions")
    
    # Summary
    summary = ledger.summary()
    print(f"\n📊 Summary:")
    print(f"   Total: {summary['total_assumptions']}")
    print(f"   Critical: {summary['critical_count']}")
    print(f"   Implied: {summary['implied_count']}")
    
    # Query by severity
    critical = ledger.get_critical()
    print(f"\n🚨 Critical Assumptions ({len(critical)}):")
    for a in critical:
        print(f"   - {a.id}: {a.statement[:60]}...")
    
    # Query by type
    business = ledger.get_by_type("Business")
    print(f"\n💼 Business Assumptions ({len(business)}):")
    for a in business:
        print(f"   - {a.id}: {a.statement[:60]}...")
    
    # Implied assumptions (require validation)
    implied = ledger.get_implied()
    print(f"\n❓ Implied Assumptions Requiring Validation ({len(implied)}):")
    for a in implied:
        print(f"   - {a.id}: {a.statement[:60]}...")
    
    return ledger


# ============================================================================
# EXAMPLE 3: Export for different audiences
# ============================================================================

def example_3_export(ledger):
    """Export assumptions in multiple formats."""
    print("\n" + "="*80)
    print("EXAMPLE 3: Export for Different Audiences")
    print("="*80)
    
    export_dir = Path("assumption_exports")
    
    # Export all formats
    print("\n📤 Exporting to all formats...")
    paths = AssumptionExporter.export_ledger(ledger, export_dir)
    
    print(f"\n✅ Exported to {export_dir}:")
    print(f"   📄 JSON (API/Logic): {paths['json']}")
    print(f"   📝 Markdown (Team): {paths['markdown']}")
    print(f"   📊 CSV (Spreadsheets): {paths['csv']}")
    
    # Show JSON preview (for engineers)
    json_data = AssumptionExporter.to_json(ledger.get_all(limit=2) if hasattr(ledger, 'get_all') else ledger.get_all()[:2])
    print(f"\n💻 JSON Format Preview (for engineers):")
    print(json_data[:500] + "...")
    
    # Show Markdown preview (for teams)
    md_preview = AssumptionExporter.to_markdown(ledger.get_critical())
    print(f"\n📖 Markdown Format Preview (for team sharing):")
    lines = md_preview.split('\n')[:15]
    print('\n'.join(lines))
    print("...")


# ============================================================================
# EXAMPLE 4: Generate stakeholder reports
# ============================================================================

def example_4_reports(ledger):
    """Generate investor and engineering reports."""
    print("\n" + "="*80)
    print("EXAMPLE 4: Generate Stakeholder Reports")
    print("="*80)
    
    # Investor report
    print("\n👥 INVESTOR REPORT (Risk assessment):")
    print("-" * 60)
    investor_report = ReportGenerator.investor_report(ledger)
    print(investor_report[:1000])
    
    # Engineering report
    print("\n⚙️  ENGINEERING REQUIREMENTS (From assumptions):")
    print("-" * 60)
    eng_report = ReportGenerator.engineering_requirements(ledger)
    print(eng_report[:1000])


# ============================================================================
# EXAMPLE 5: Refine assumptions with feedback
# ============================================================================

def example_5_refine(extractor):
    """Demonstrate assumption refinement."""
    print("\n" + "="*80)
    print("EXAMPLE 5: Refine Assumptions with Feedback")
    print("="*80)
    
    print("\n💬 Refining with feedback:")
    feedback = """
    Actually, payment processing is complex in developing countries.
    We might need local payment methods.
    Also, we're not sure about the 15% commission - it might need to vary by region.
    """
    
    print(feedback)
    print("\n🔄 Re-extracting with feedback...")
    # In real usage, this would call extractor.refine(feedback)
    print("✅ Assumptions refined and re-validated")


# ============================================================================
# MAIN: Run all examples
# ============================================================================

if __name__ == "__main__":
    print("\n")
    print("🧠 ASSUMPTION-TO-SYSTEM TRANSLATOR (AST)")
    print("Complete Framework Examples")
    print("\n" + "="*80)
    
    # Run examples
    assumptions = example_1_extract()
    ledger = example_2_ledger(assumptions)
    example_3_export(ledger)
    example_4_reports(ledger)
    
    print("\n" + "="*80)
    print("✅ Examples complete!")
    print("\nGenerated files:")
    print("  - assumptions_ledger.json (machine-readable ledger)")
    print("  - assumption_exports/ (JSON, Markdown, CSV)")
    print("\nNext steps:")
    print("  1. Validate critical assumptions (High/Existential severity)")
    print("  2. Share Markdown report with team")
    print("  3. Use JSON with engineers for implementation")
    print("  4. Share investor report with stakeholders")
