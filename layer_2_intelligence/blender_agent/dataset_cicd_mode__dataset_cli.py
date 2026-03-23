"""
Dataset CI/CD CLI

Command-line interface for headless dataset operations.

Author: MaySkull Team
Version: 1.0.0
"""

import sys
import json
import argparse
from pathlib import Path

from .dataset_mode import DeterministicDatasetCICDMode
from .cicd_executor import (
    EXIT_SUCCESS,
    EXIT_SPEC_INVALID,
    EXIT_DETERMINISM_VIOLATION,
    EXIT_REGRESSION_DETECTED,
    EXIT_BUDGET_EXCEEDED,
    EXIT_BUILD_FAILED,
    EXIT_VERIFICATION_FAILED
)


def main():
    parser = argparse.ArgumentParser(
        description="Deterministic Dataset CI/CD Mode",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Build dataset
  dataset_cli build --spec pixel_chars.json --output ./outputs
  
  # Verify existing
  dataset_cli verify --spec pixel_chars.json --dataset ./existing
  
  # Rebuild version
  dataset_cli rebuild --dataset-id pixel_chars_v1.0.0 --output ./rebuild
  
  # Compare versions
  dataset_cli diff --dataset-a pixel_chars_v1.0.0 --dataset-b pixel_chars_v1.1.0
  
  # List versions
  dataset_cli versions --dataset-name pixel_chars
"""
    )
    
    parser.add_argument(
        "--lineage-db",
        default="./lineage.db",
        help="Path to lineage database (default: ./lineage.db)"
    )
    
    parser.add_argument(
        "--json-output",
        action="store_true",
        help="Output JSON for CI/CD parsing"
    )
    
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    # ========================================================================
    # BUILD COMMAND
    # ========================================================================
    
    build_parser = subparsers.add_parser(
        "build",
        help="Build dataset from specification"
    )
    build_parser.add_argument(
        "--spec",
        required=True,
        help="Path to dataset spec JSON"
    )
    build_parser.add_argument(
        "--output",
        required=True,
        help="Output directory"
    )
    
    # ========================================================================
    # VERIFY COMMAND
    # ========================================================================
    
    verify_parser = subparsers.add_parser(
        "verify",
        help="Verify existing dataset"
    )
    verify_parser.add_argument(
        "--spec",
        required=True,
        help="Path to dataset spec JSON"
    )
    verify_parser.add_argument(
        "--dataset",
        required=True,
        help="Dataset directory to verify"
    )
    
    # ========================================================================
    # REBUILD COMMAND
    # ========================================================================
    
    rebuild_parser = subparsers.add_parser(
        "rebuild",
        help="Rebuild specific dataset version"
    )
    rebuild_parser.add_argument(
        "--dataset-id",
        required=True,
        help="Dataset ID to rebuild (e.g., pixel_chars_v1.0.0)"
    )
    rebuild_parser.add_argument(
        "--output",
        required=True,
        help="Output directory"
    )
    
    # ========================================================================
    # DIFF COMMAND
    # ========================================================================
    
    diff_parser = subparsers.add_parser(
        "diff",
        help="Compare two dataset versions"
    )
    diff_parser.add_argument(
        "--dataset-a",
        required=True,
        help="First dataset ID"
    )
    diff_parser.add_argument(
        "--dataset-b",
        required=True,
        help="Second dataset ID"
    )
    diff_parser.add_argument(
        "--output",
        default="./diff_report.json",
        help="Output report path"
    )
    
    # ========================================================================
    # VERSIONS COMMAND
    # ========================================================================
    
    versions_parser = subparsers.add_parser(
        "versions",
        help="List all versions of a dataset"
    )
    versions_parser.add_argument(
        "--dataset-name",
        required=True,
        help="Dataset name"
    )
    
    # ========================================================================
    # LINEAGE COMMAND
    # ========================================================================
    
    lineage_parser = subparsers.add_parser(
        "lineage",
        help="Show dataset lineage graph"
    )
    lineage_parser.add_argument(
        "--dataset-id",
        required=True,
        help="Dataset ID"
    )
    lineage_parser.add_argument(
        "--output",
        default="./lineage.json",
        help="Output graph path"
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    # Initialize mode
    mode = DeterministicDatasetCICDMode(lineage_db_path=args.lineage_db)
    
    try:
        # ====================================================================
        # EXECUTE COMMAND
        # ====================================================================
        
        if args.command == "build":
            manifest, exit_code = mode.build_dataset(
                spec_path=args.spec,
                output_dir=args.output
            )
            
            if args.json_output and manifest:
                print(json.dumps({
                    "success": exit_code == EXIT_SUCCESS,
                    "exit_code": exit_code,
                    "dataset_id": manifest.dataset_id,
                    "fingerprint": manifest.fingerprint,
                    "output_dir": args.output
                }))
            
            sys.exit(exit_code)
        
        elif args.command == "verify":
            passed = mode.verify_dataset(
                spec_path=args.spec,
                dataset_dir=args.dataset
            )
            
            if args.json_output:
                print(json.dumps({
                    "success": passed,
                    "dataset_dir": args.dataset
                }))
            
            sys.exit(EXIT_SUCCESS if passed else EXIT_VERIFICATION_FAILED)
        
        elif args.command == "rebuild":
            manifest = mode.rebuild_dataset(
                dataset_id=args.dataset_id,
                output_dir=args.output
            )
            
            if manifest:
                if args.json_output:
                    print(json.dumps({
                        "success": True,
                        "dataset_id": manifest.dataset_id,
                        "fingerprint": manifest.fingerprint,
                        "output_dir": args.output
                    }))
                sys.exit(EXIT_SUCCESS)
            else:
                if args.json_output:
                    print(json.dumps({
                        "success": False,
                        "error": "Rebuild failed"
                    }))
                sys.exit(EXIT_BUILD_FAILED)
        
        elif args.command == "diff":
            comparison = mode.compare_datasets(
                dataset_a_id=args.dataset_a,
                dataset_b_id=args.dataset_b
            )
            
            # Save report
            with open(args.output, 'w') as f:
                json.dump(comparison, f, indent=2)
            
            if args.json_output:
                print(json.dumps({
                    "success": True,
                    "report_path": args.output,
                    "regressions_detected": len(comparison.get("regressions_detected", [])),
                    "blocking_issues": len(comparison.get("blocking_issues", []))
                }))
            else:
                print(f"📊 Comparison report saved: {args.output}")
                if comparison.get("blocking_issues"):
                    print(f"⚠️  {len(comparison['blocking_issues'])} blocking issues")
            
            sys.exit(EXIT_SUCCESS)
        
        elif args.command == "versions":
            versions = mode.get_all_versions(args.dataset_name)
            
            if args.json_output:
                print(json.dumps({
                    "success": True,
                    "dataset_name": args.dataset_name,
                    "versions": versions
                }))
            else:
                print(f"📦 Versions of {args.dataset_name}:")
                for version in versions:
                    print(f"   - {version}")
            
            sys.exit(EXIT_SUCCESS)
        
        elif args.command == "lineage":
            lineage = mode.get_lineage(args.dataset_id)
            
            # Save graph
            with open(args.output, 'w') as f:
                json.dump(lineage, f, indent=2)
            
            if args.json_output:
                print(json.dumps({
                    "success": True,
                    "graph_path": args.output,
                    "nodes": len(lineage.get("nodes", {})),
                    "edges": len(lineage.get("edges", []))
                }))
            else:
                print(f"🔗 Lineage graph saved: {args.output}")
                print(f"   Nodes: {len(lineage.get('nodes', {}))}")
                print(f"   Edges: {len(lineage.get('edges', []))}")
            
            sys.exit(EXIT_SUCCESS)
    
    finally:
        mode.close()


if __name__ == "__main__":
    main()
