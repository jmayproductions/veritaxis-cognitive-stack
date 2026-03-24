"""
Quickstart Example: Ethical Scoring System
Demonstrates basic ULSG usage
"""

from ulsg import ULSGCompiler

# Simple specification
spec = """
# User Action Ethics Scorer

## Purpose
Score user actions for ethical compliance

## Rules
Rule 1: IF action involves deception THEN score = 0.2
Rule 2: IF action benefits community THEN score = 0.9
Rule 3: IF action is neutral THEN score = 0.5

## Constraints
- Score MUST be between 0 and 1
- Score MUST NOT be null
- Deception MUST be flagged

## Thresholds
- Ethical threshold: 0.7
- Warning threshold: 0.4
- Critical threshold: 0.2
"""

# Compile
print("Compiling specification...")
compiler = ULSGCompiler()
document = compiler.load_document(spec)
system = compiler.compile(document)

# Results
print(f"\n✓ Compiled: {system.system_id}")
print(f"  - Logic Nodes: {len(system.logic_nodes)}")
print(f"  - Rules: {len(system.rules)}")
print(f"  - Formulas: {len(system.formulas)}")
print(f"  - Tests: {len(system.test_cases)}")
print(f"  - Missing Logic: {len(system.missing_logic)}")

# Show a formula
if system.formulas:
    print(f"\nSample Formula:")
    formula = list(system.formulas.items())[0]
    print(f"  {formula[0]}: {formula[1]}")

# Show gaps
if system.missing_logic:
    print(f"\nDetected Gaps:")
    for gap in system.missing_logic[:3]:
        print(f"  - [{gap['severity']}] {gap['description']}")

print("\n✓ Done! Check generated_logic_system.py")
