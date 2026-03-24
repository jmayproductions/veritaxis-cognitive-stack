"""
ULSG Main Entry Point
Command-line interface for the Universal Logic System Generator
"""

import argparse
import json
import sys
from pathlib import Path
from ulsg.core.compiler import ULSGCompiler


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Universal Logic System Generator (ULSG) v2.0 - Compile logic specifications into production systems"
    )
    
    parser.add_argument(
        "input",
        help="Input specification file (text, markdown, or JSON)"
    )
    
    parser.add_argument(
        "-o", "--output",
        default="./output",
        help="Output directory for generated artifacts (default: ./output)"
    )
    
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Enable strict mode (fail on gaps)"
    )
    
    parser.add_argument(
        "--no-tests",
        action="store_true",
        help="Skip test generation"
    )
    
    parser.add_argument(
        "--format",
        choices=["json", "python", "all"],
        default="all",
        help="Output format (default: all)"
    )
    
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="Only validate, don't generate code"
    )
    
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Verbose output"
    )
    
    args = parser.parse_args()
    
    # Initialize compiler
    config = {
        "strict_mode": args.strict,
        "generate_tests": not args.no_tests,
        "adversarial_testing": True,
        "output_format": args.format
    }
    
    compiler = ULSGCompiler(config)
    
    if args.verbose:
        print(f"ULSG Compiler v2.0 - EXECUTION LOCKED")
        print(f"Input: {args.input}")
        print(f"Output: {args.output}")
        print(f"Config: {config}")
        print()
    
    try:
        # Load document
        print("Loading specification...")
        document = compiler.load_document(args.input)
        print(f"✓ Loaded: {args.input}")
        
        # Compile
        print("\nCompiling logic system...")
        compiled_system = compiler.compile(document)
        print(f"✓ Compiled: {compiled_system.system_id}")
        
        # Validate
        print("\nValidating output...")
        validation = compiler.validate_output(compiled_system)
        
        if not validation["valid"]:
            print("✗ Validation failed:")
            for error in validation["errors"]:
                print(f"  ERROR: {error}")
            if args.strict:
                sys.exit(1)
        else:
            print("✓ Validation passed")
        
        if args.validate_only:
            print("\nValidation complete (no artifacts generated)")
            return
        
        # Save artifacts
        print(f"\nSaving artifacts to {args.output}...")
        output_dir = Path(args.output)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save Python code
        if args.format in ["python", "all"]:
            (output_dir / "generated_logic_system.py").write_text(compiled_system.python_code)
            (output_dir / "test_generated_system.py").write_text(compiled_system.test_code)
            print("  ✓ Python code")
        
        # Save JSON artifacts
        if args.format in ["json", "all"]:
            with open(output_dir / "compilation_report.json", "w") as f:
                json.dump({
                    "system_id": compiled_system.system_id,
                    "compilation_date": compiled_system.compilation_date,
                    "statistics": {
                        "logic_nodes": len(compiled_system.logic_nodes),
                        "rules": len(compiled_system.rules),
                        "algorithms": len(compiled_system.algorithms),
                        "missing_logic": len(compiled_system.missing_logic)
                    },
                    "validation": validation,
                    "formulas": compiled_system.formulas
                }, f, indent=2)
            print("  ✓ Compilation report")
            
            with open(output_dir / "schemas.json", "w") as f:
                json.dump(compiled_system.schemas, f, indent=2)
            print("  ✓ JSON schemas")
            
            with open(output_dir / "api_contracts.json", "w") as f:
                json.dump(compiled_system.api_contracts, f, indent=2)
            print("  ✓ API contracts")
        
        print(f"\n✓ Compilation complete: {compiled_system.system_id}")
        print(f"  Artifacts saved to: {output_dir.absolute()}")
        
        # Print summary
        print("\nSummary:")
        print(f"  Logic Nodes: {len(compiled_system.logic_nodes)}")
        print(f"  Rules: {len(compiled_system.rules)}")
        print(f"  Algorithms: {len(compiled_system.algorithms)}")
        print(f"  Test Cases: {len(compiled_system.test_cases)}")
        print(f"  Missing Logic: {len(compiled_system.missing_logic)}")
        print(f"  Assumptions: {len(compiled_system.assumptions)}")
        
    except Exception as e:
        print(f"\n✗ Compilation failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
