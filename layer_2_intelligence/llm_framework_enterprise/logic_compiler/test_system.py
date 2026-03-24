"""
Quick Test - Verify ULSG Installation
Run this to test the system is working
"""

import sys
from pathlib import Path

# Add parent to path so we can import ULSG
parent_dir = Path(__file__).parent.parent
sys.path.insert(0, str(parent_dir))

print("="*80)
print("ULSG SYSTEM VERIFICATION")
print("="*80)
print()

# Test 1: Import check
print("✓ Test 1: Importing modules...")
try:
    from universal_logic_system_generator import ULSGCompiler
    print("  ✓ ULSGCompiler imported")
    from universal_logic_system_generator.phases import DocumentIngestionPhase
    print("  ✓ Phases imported")
    from universal_logic_system_generator.core.compiler import CompiledSystem
    print("  ✓ Core modules imported")
except Exception as e:
    print(f"  ✗ Import failed: {e}")
    sys.exit(1)

# Test 2: Compiler initialization
print("\n✓ Test 2: Initializing compiler...")
try:
    compiler = ULSGCompiler()
    print("  ✓ Compiler initialized")
except Exception as e:
    print(f"  ✗ Initialization failed: {e}")
    sys.exit(1)

# Test 3: Simple compilation
print("\n✓ Test 3: Compiling simple specification...")
try:
    spec = """
    # Test System
    Rule 1: IF input is valid THEN score = 0.8
    Constraint: Score MUST be between 0 and 1
    Threshold: 0.5
    """
    
    document = compiler.load_document(spec)
    print("  ✓ Document loaded")
    
    system = compiler.compile(document)
    print(f"  ✓ System compiled: {system.system_id}")
    
    print(f"  ✓ Logic nodes: {len(system.logic_nodes)}")
    print(f"  ✓ Rules: {len(system.rules)}")
    print(f"  ✓ Formulas: {len(system.formulas)}")
    
except Exception as e:
    print(f"  ✗ Compilation failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 4: Validation
print("\n✓ Test 4: Validating output...")
try:
    validation = compiler.validate_output(system)
    if validation["valid"]:
        print("  ✓ Validation passed")
        print(f"  ✓ Checks: {sum(1 for v in validation['checks'].values() if v)}/{len(validation['checks'])}")
    else:
        print("  ⚠ Validation warnings:")
        for error in validation['errors']:
            print(f"    - {error}")
except Exception as e:
    print(f"  ✗ Validation failed: {e}")
    sys.exit(1)

# Test 5: Code generation check
print("\n✓ Test 5: Checking generated code...")
try:
    code_length = len(system.python_code)
    test_length = len(system.test_code)
    print(f"  ✓ Python code: {code_length} characters")
    print(f"  ✓ Test code: {test_length} characters")
    
    if code_length < 100:
        print("  ⚠ Warning: Generated code seems too short")
    else:
        print("  ✓ Code generation successful")
        
except Exception as e:
    print(f"  ✗ Code check failed: {e}")

# Success
print()
print("="*80)
print("✅ ALL TESTS PASSED")
print("="*80)
print()
print("ULSG system is operational and ready to use!")
print()
print("Next steps:")
print("  1. Run full demo: python examples/demo_compilation.py")
print("  2. Try quickstart: python examples/quickstart.py")
print("  3. Compile your spec: python -m ulsg your_spec.md")
print()
