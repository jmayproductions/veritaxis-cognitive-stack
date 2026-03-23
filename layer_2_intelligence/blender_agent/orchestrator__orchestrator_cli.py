"""
INTENT-PLAN-EXECUTE ORCHESTRATOR: CLI Interface
Command-line interface for headless orchestration.

Usage:
    python orchestrator_cli.py intent.json output_dir/ [--dry-run] [--budget 300]
"""

import sys
import json
import argparse
from pathlib import Path
from orchestrator import IntentPlanExecuteOrchestrator
from orchestrator_schemas import ParsedIntent


def main():
    parser = argparse.ArgumentParser(
        description="Intent-Plan-Execute Orchestrator CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Dry-run only
  python orchestrator_cli.py intent.json output/ --dry-run
  
  # Full execution with 5-minute budget
  python orchestrator_cli.py intent.json output/ --runtime-budget 300
  
  # Parse natural language intent
  python orchestrator_cli.py "Create pixel sprites for hero" output/
        """
    )
    
    parser.add_argument(
        "intent",
        help="Intent JSON file or natural language string"
    )
    
    parser.add_argument(
        "output_dir",
        help="Output directory for results"
    )
    
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Perform dry-run validation only (no execution)"
    )
    
    parser.add_argument(
        "--runtime-budget",
        type=int,
        default=None,
        help="Maximum runtime in seconds (default: 600)"
    )
    
    parser.add_argument(
        "--memory-budget",
        type=int,
        default=None,
        help="Maximum memory in MB (default: 4096)"
    )
    
    parser.add_argument(
        "--working-dir",
        default="/tmp/orchestrator",
        help="Working directory for checkpoints (default: /tmp/orchestrator)"
    )
    
    parser.add_argument(
        "--json-output",
        action="store_true",
        help="Output results as JSON (for CI/CD)"
    )
    
    args = parser.parse_args()
    
    # Determine if intent is file or string
    intent_path = Path(args.intent)
    if intent_path.exists() and intent_path.suffix == ".json":
        # Load from JSON file
        with open(intent_path, 'r') as f:
            intent_data = json.load(f)
        
        if "raw_intent" in intent_data:
            raw_intent = intent_data["raw_intent"]
        else:
            # Structured intent
            raw_intent = json.dumps(intent_data)
    else:
        # Natural language string
        raw_intent = args.intent
    
    # Create output directory
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Initialize orchestrator
    orchestrator = IntentPlanExecuteOrchestrator(
        working_directory=args.working_dir
    )
    
    # Orchestrate
    result = orchestrator.orchestrate(
        raw_intent,
        runtime_budget=args.runtime_budget,
        memory_budget=args.memory_budget,
        dry_run_only=args.dry_run
    )
    
    # Save results
    if result["parsed_intent"]:
        with open(output_dir / "parsed_intent.json", 'w') as f:
            f.write(result["parsed_intent"].to_json())
    
    if result["execution_plan"]:
        with open(output_dir / "execution_plan.json", 'w') as f:
            f.write(result["execution_plan"].to_json())
    
    if result["dry_run_report"]:
        with open(output_dir / "dry_run_report.json", 'w') as f:
            f.write(result["dry_run_report"].to_json())
    
    if result["execution_report"]:
        with open(output_dir / "execution_report.json", 'w') as f:
            f.write(result["execution_report"].to_json())
    
    if result["audit_report"]:
        with open(output_dir / "audit_report.json", 'w') as f:
            f.write(result["audit_report"].to_json())
    
    # Output summary
    if args.json_output:
        # JSON output for CI/CD
        print(json.dumps({
            "success": result["success"],
            "output_dir": str(output_dir),
            "files": list(str(f) for f in output_dir.glob("*.json"))
        }, indent=2))
    else:
        # Human-readable output
        print("\n" + "="*60)
        print("ORCHESTRATION COMPLETE")
        print("="*60)
        print(f"Success: {result['success']}")
        print(f"Output directory: {output_dir}")
        print("\nGenerated files:")
        for f in output_dir.glob("*.json"):
            print(f"  - {f.name}")
    
    # Exit code
    sys.exit(0 if result["success"] else 1)


if __name__ == "__main__":
    main()
