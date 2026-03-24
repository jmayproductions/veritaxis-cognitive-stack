"""
Example: Complete AST workflow from assumptions to executable logic.
Demonstrates PROMPT 1 (extraction) → PROMPT 2 (compilation) → implementation.
"""

from pathlib import Path
from assumption_to_system_translator import (
    AssumptionExtractor,
    AssumptionLedger,
    AssumptionExporter,
)
from compiler import LogicCompiler
from logic_ledger import LogicLedger
from logic_exporter import LogicExporter, TestGenerator, ArchitectureDocument


# ============================================================================
# MESSY IDEA (same as Example 1)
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


# ============================================================================
# FULL WORKFLOW
# ============================================================================

def full_workflow():
    """Complete AST workflow: Messy Idea → Assumptions → Executable Logic."""
    
    print("\n" + "="*80)
    print("🧠 COMPLETE AST WORKFLOW")
    print("Messy Idea → Assumptions → Executable Logic")
    print("="*80)
    
    # ========================================================================
    # STEP 1: EXTRACT ASSUMPTIONS (PROMPT 1)
    # ========================================================================
    
    print("\n\n📝 STEP 1: EXTRACT ASSUMPTIONS FROM MESSY INPUT")
    print("-" * 80)
    
    extractor = AssumptionExtractor()
    assumptions = extractor.extract(MESSY_IDEA)
    
    print(f"✅ Extracted {len(assumptions)} assumptions")
    
    # Save assumption ledger
    assumption_ledger = AssumptionLedger(Path("assumptions_ledger.json"))
    assumption_ledger.add_assumptions(assumptions)
    assumption_ledger.save()
    
    print(f"💾 Saved to assumptions_ledger.json")
    
    # Show summary
    assum_summary = assumption_ledger.summary()
    print(f"\n📊 Assumption Summary:")
    print(f"  Total: {assum_summary['total_assumptions']}")
    print(f"  Critical: {assum_summary['critical_count']}")
    print(f"  Implied: {assum_summary['implied_count']}")
    
    # ========================================================================
    # STEP 2: COMPILE INTO SYSTEM LOGIC (PROMPT 2)
    # ========================================================================
    
    print("\n\n⚙️  STEP 2: COMPILE ASSUMPTIONS INTO EXECUTABLE LOGIC")
    print("-" * 80)
    
    compiler = LogicCompiler()
    logic_objects = compiler.compile(assumptions)
    
    print(f"✅ Compiled {len(logic_objects)} assumptions into system logic")
    
    # Save logic ledger
    logic_ledger = LogicLedger(Path("logic_ledger.json"))
    logic_ledger.add_logic_batch(logic_objects)
    logic_ledger.save()
    
    print(f"💾 Saved to logic_ledger.json")
    
    # Show implementation plan
    impl_status = logic_ledger.implementation_status()
    print(f"\n📋 Implementation Plan:")
    print(f"  Phase 1 (Ready to build): {len(impl_status['phase_1_ready'])} assumptions")
    for aid in impl_status['phase_1_ready'][:3]:
        logic = logic_ledger.get_logic(aid)
        print(f"    - {aid}: {logic.assumption_statement[:50]}...")
    
    print(f"\n  Phase 2 (Validate first): {len(impl_status['phase_2_validate'])} assumptions")
    for aid in impl_status['phase_2_validate'][:3]:
        logic = logic_ledger.get_logic(aid)
        print(f"    - {aid}: {logic.assumption_statement[:50]}...")
    
    # ========================================================================
    # STEP 3: VALIDATE LOGIC QUALITY
    # ========================================================================
    
    print("\n\n🔍 STEP 3: VALIDATE LOGIC QUALITY")
    print("-" * 80)
    
    unimplementable = logic_ledger.get_unimplementable()
    low_confidence = logic_ledger.get_by_confidence("Low")
    
    print(f"✅ Implementation-Ready: {len(logic_ledger.get_implementable())}")
    print(f"⚠️  Low Confidence: {len(low_confidence)}")
    print(f"❌ Unimplementable: {len(unimplementable)}")
    
    if unimplementable:
        print(f"\n🚨 Unimplementable Logic (requires redesign):")
        for logic in unimplementable:
            print(f"  - {logic.assumption_id}: {logic.implementation_notes}")
    
    # ========================================================================
    # STEP 4: EXPORT FOR ENGINEERS
    # ========================================================================
    
    print("\n\n📤 STEP 4: EXPORT FOR IMPLEMENTATION")
    print("-" * 80)
    
    export_dir = Path("logic_export")
    paths = LogicExporter.export_ledger(logic_ledger, export_dir)
    
    print(f"✅ Exported to {export_dir}:")
    print(f"  📄 JSON (APIs):        {paths['json']}")
    print(f"  📋 YAML (Readable):    {paths['yaml']}")
    print(f"  💻 Pseudocode:         {paths['pseudocode']}")
    print(f"  📊 CSV (Tracking):     {paths['csv']}")
    
    # ========================================================================
    # STEP 5: GENERATE TESTS
    # ========================================================================
    
    print("\n\n🧪 STEP 5: GENERATE AUTO TEST SUITE")
    print("-" * 80)
    
    logic_objects = logic_ledger.get_all()
    
    test_matrix = TestGenerator.generate_test_matrix(logic_objects)
    Path("test_matrix.md").write_text(test_matrix)
    print(f"✅ Test matrix generated: test_matrix.md")
    
    python_tests = TestGenerator.generate_python_tests(logic_objects)
    Path("test_compiled_logic.py").write_text(python_tests)
    print(f"✅ Python tests generated: test_compiled_logic.py")
    
    # ========================================================================
    # STEP 6: ARCHITECTURE SPECIFICATION
    # ========================================================================
    
    print("\n\n🏗️  STEP 6: GENERATE ARCHITECTURE SPECIFICATION")
    print("-" * 80)
    
    arch_path = Path("architecture_spec.md")
    ArchitectureDocument.save_architecture_spec(logic_ledger, arch_path)
    print(f"✅ Architecture spec generated: {arch_path}")
    
    # ========================================================================
    # STEP 7: SHOW CRITICAL PATH
    # ========================================================================
    
    print("\n\n🎯 STEP 7: IDENTIFY CRITICAL PATH (BUILD PRIORITY)")
    print("-" * 80)
    
    critical = logic_ledger.get_critical_path()
    print(f"\n✅ Build These First ({len(critical)} assumptions):\n")
    
    for i, logic in enumerate(critical[:5], 1):
        print(f"{i}. [{logic.assumption_id}] {logic.assumption_statement}")
        print(f"   Confidence: {logic.confidence_level}")
        print(f"   Inputs: {', '.join(logic.inputs[:2])}")
        print(f"   Outputs: {', '.join(logic.outputs[:2])}")
        if logic.failure_case:
            print(f"   Risk: {logic.failure_case}")
        print()
    
    # ========================================================================
    # STEP 8: SHOW SAMPLE LOGIC
    # ========================================================================
    
    print("\n\n💡 STEP 8: SAMPLE COMPILED LOGIC")
    print("-" * 80)
    
    if logic_objects:
        sample = logic_objects[0]
        print(f"\nExample: {sample.assumption_id}")
        print(sample.to_yaml_like())
    
    # ========================================================================
    # FINAL SUMMARY
    # ========================================================================
    
    print("\n" + "="*80)
    print("✅ WORKFLOW COMPLETE")
    print("="*80)
    
    print("\nGenerated Artifacts:")
    print("  📄 assumptions_ledger.json          - Machine-readable assumptions")
    print("  🔧 logic_ledger.json                - Compiled system logic")
    print("  📁 logic_export/")
    print("     ├─ system_logic.json             - JSON for engineers")
    print("     ├─ system_logic.yaml             - Readable specification")
    print("     ├─ system_logic.pseudo           - Executable pseudocode")
    print("     └─ system_logic.csv              - Tracking spreadsheet")
    print("  🧪 test_matrix.md                   - Test coverage")
    print("  🧪 test_compiled_logic.py           - Generated Python tests")
    print("  🏗️  architecture_spec.md            - Architecture documentation")
    
    print("\nNext Steps:")
    print("  1. Review assumptions_ledger.json - validate all assumptions")
    print("  2. Review logic_ledger.json - confirm logic is implementable")
    print("  3. Share architecture_spec.md with team")
    print("  4. Use system_logic.json with engineers for implementation")
    print("  5. Run test_compiled_logic.py - verify assumptions hold")
    print("  6. Monitor failures and update fallback strategies")


if __name__ == "__main__":
    full_workflow()
