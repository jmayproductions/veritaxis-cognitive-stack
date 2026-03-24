"""
Example: Complete ULSG Compilation Demo
Demonstrates end-to-end compilation of a logic system
"""

from ulsg.core.compiler import ULSGCompiler
import json


def main():
    """Demonstrate complete ULSG compilation"""
    
    print("=" * 80)
    print("ULSG COMPILER DEMONSTRATION")
    print("Universal Logic System Generator v2.0")
    print("=" * 80)
    print()
    
    # Initialize compiler
    print("Initializing ULSG Compiler...")
    compiler = ULSGCompiler(config={
        "strict_mode": True,
        "generate_tests": True,
        "adversarial_testing": True
    })
    print("✓ Compiler initialized")
    print()
    
    # Example specification document
    specification = """
    # Ethical Scoring System Specification
    
    ## Purpose
    Score user actions for ethical compliance
    
    ## Rules
    
    Rule 1: IF user action violates labor standards THEN assign penalty score 0.2
    Rule 2: IF user has history of compliance THEN boost score by 0.1
    Rule 3: When suspicious activity detected, flag for review
    
    ## Constraints
    
    - Score MUST be between 0 and 1
    - All violations MUST be logged
    - System MUST handle missing data gracefully
    
    ## Metrics
    
    - Compliance score threshold: 0.7
    - Review threshold: 0.5
    - Critical threshold: 0.3
    
    ## Actors
    
    - Compliance Officer: reviews flagged cases
    - System Administrator: manages rules
    """
    
    print("Loading specification document...")
    document = compiler.load_document(specification)
    print(f"✓ Document loaded: {len(specification)} characters")
    print()
    
    # Execute compilation
    print("Executing 7-phase compilation pipeline...")
    print("-" * 80)
    
    compiled_system = compiler.compile(document)
    
    print()
    print("=" * 80)
    print("COMPILATION COMPLETE")
    print("=" * 80)
    print()
    
    # Display results
    print(f"System ID: {compiled_system.system_id}")
    print(f"Compilation Date: {compiled_system.compilation_date}")
    print()
    
    print("📊 Extracted Logic:")
    print(f"  - Rules: {len(compiled_system.extracted_logic.get('rules', []))}")
    print(f"  - Constraints: {len(compiled_system.extracted_logic.get('constraints', []))}")
    print(f"  - Metrics: {len(compiled_system.extracted_logic.get('metrics', []))}")
    print(f"  - Actors: {len(compiled_system.extracted_logic.get('actors', []))}")
    print()
    
    print("🔧 Generated Artifacts:")
    print(f"  - Logic Nodes: {len(compiled_system.logic_nodes)}")
    print(f"  - Rules: {len(compiled_system.rules)}")
    print(f"  - Algorithms: {len(compiled_system.algorithms)}")
    print(f"  - Formulas: {len(compiled_system.formulas)}")
    print(f"  - Test Cases: {len(compiled_system.test_cases)}")
    print(f"  - Python Code: {len(compiled_system.python_code)} characters")
    print()
    
    print("🔍 Gap Analysis:")
    if compiled_system.missing_logic:
        for gap in compiled_system.missing_logic[:5]:
            print(f"  - [{gap.get('severity', 'unknown').upper()}] {gap.get('description', 'No description')}")
    else:
        print("  ✓ No critical gaps detected")
    print()
    
    print("🧪 Assumptions Identified:")
    if compiled_system.assumptions:
        for assumption in compiled_system.assumptions[:3]:
            print(f"  - {assumption.get('type', 'unknown')}: {assumption.get('description', '')}")
    print()
    
    print("📈 Execution Graph:")
    if compiled_system.execution_graph:
        eg = compiled_system.execution_graph
        print(f"  - Total Nodes: {eg.get('total_nodes', 0)}")
        print(f"  - Total Edges: {eg.get('total_edges', 0)}")
        print(f"  - Execution Order: {eg.get('execution_order', [])}")
        print(f"  - Has Cycles: {eg.get('cycle_detection', {}).get('has_cycles', False)}")
    print()
    
    # Validate output
    print("🎯 Validation Report:")
    validation = compiler.validate_output(compiled_system)
    print(f"  - Status: {'✓ VALID' if validation['valid'] else '✗ INVALID'}")
    print(f"  - Checks Passed: {sum(1 for v in validation['checks'].values() if v)}/{len(validation['checks'])}")
    
    if validation['errors']:
        print("  - Errors:")
        for error in validation['errors']:
            print(f"    • {error}")
    
    if validation['warnings']:
        print("  - Warnings:")
        for warning in validation['warnings']:
            print(f"    • {warning}")
    print()
    
    # Save artifacts
    print("💾 Saving artifacts...")
    
    # Save Python code
    with open("generated_logic_system.py", "w") as f:
        f.write(compiled_system.python_code)
    print("  ✓ Python code saved to: generated_logic_system.py")
    
    # Save test code
    with open("test_generated_system.py", "w") as f:
        f.write(compiled_system.test_code)
    print("  ✓ Test code saved to: test_generated_system.py")
    
    # Save schemas
    with open("system_schemas.json", "w") as f:
        json.dump(compiled_system.schemas, f, indent=2)
    print("  ✓ Schemas saved to: system_schemas.json")
    
    # Save full compilation report
    report = {
        "system_id": compiled_system.system_id,
        "compilation_date": compiled_system.compilation_date,
        "source_document": compiled_system.source_document,
        "statistics": {
            "logic_nodes": len(compiled_system.logic_nodes),
            "rules": len(compiled_system.rules),
            "algorithms": len(compiled_system.algorithms),
            "test_cases": len(compiled_system.test_cases),
            "missing_logic_items": len(compiled_system.missing_logic),
            "assumptions": len(compiled_system.assumptions)
        },
        "validation": validation,
        "formulas": compiled_system.formulas,
        "integration_recipes": compiled_system.integration_recipes
    }
    
    with open("compilation_report.json", "w") as f:
        json.dump(report, f, indent=2)
    print("  ✓ Full report saved to: compilation_report.json")
    print()
    
    # Display sample formula
    print("📐 Sample Formula:")
    if compiled_system.formulas:
        formula_name = list(compiled_system.formulas.keys())[0]
        formula = compiled_system.formulas[formula_name]
        print(f"  {formula_name}:")
        print(f"  {formula}")
    print()
    
    # Display sample algorithm
    print("⚙️  Sample Algorithm:")
    if compiled_system.algorithms:
        algo_name = list(compiled_system.algorithms.keys())[0]
        algo = compiled_system.algorithms[algo_name]
        print(f"  {algo.get('name', 'Unknown')}:")
        print(f"  Complexity: {algo.get('complexity', 'N/A')}")
        print(f"  Steps: {len(algo.get('steps', []))}")
    print()
    
    print("=" * 80)
    print("DEMONSTRATION COMPLETE")
    print("=" * 80)
    print()
    print("Next steps:")
    print("  1. Review generated_logic_system.py")
    print("  2. Run tests: python -m pytest test_generated_system.py")
    print("  3. Review compilation_report.json for full details")
    print("  4. Deploy using integration recipes")
    print()


if __name__ == "__main__":
    main()
