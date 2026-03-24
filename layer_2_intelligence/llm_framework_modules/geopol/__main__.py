"""
GEOPOL CLI Entry Point
====================

Usage:
    python -m GEOPOL analyze <entity_name> [options]
    python -m GEOPOL report <entity_name> [options]
    python -m GEOPOL demo
    python -m GEOPOL validate <data_file>
"""

import sys
import argparse
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(
        description="GEOPOL - Geopolitical Entity Analysis System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m GEOPOL analyze Israel --type country --all-dimensions
  python -m GEOPOL analyze Russia --dimensions political economic military
  python -m GEOPOL report China --format nfo --output china_report.txt
  python -m GEOPOL demo
  python -m GEOPOL validate entity_data.json
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Analyze an entity')
    analyze_parser.add_argument('entity', help='Entity name')
    analyze_parser.add_argument('--type', choices=['country', 'fto', 'foundation', 'influencer', 'corporation'],
                               default='country', help='Entity type')
    analyze_parser.add_argument('--dimensions', nargs='+', help='Specific dimensions to analyze')
    analyze_parser.add_argument('--all-dimensions', action='store_true', help='Analyze all 40+ dimensions')
    analyze_parser.add_argument('--blockchain', action='store_true', help='Include blockchain analysis')
    analyze_parser.add_argument('--social-media', action='store_true', help='Include social media analysis')
    analyze_parser.add_argument('--financial', action='store_true', help='Include financial tracking')
    analyze_parser.add_argument('--output', help='Output file path')
    
    # Report command
    report_parser = subparsers.add_parser('report', help='Generate entity report')
    report_parser.add_argument('entity', help='Entity name')
    report_parser.add_argument('--format', choices=['nfo', 'json', 'html', 'pdf'], 
                              default='nfo', help='Report format')
    report_parser.add_argument('--output', help='Output file path')
    report_parser.add_argument('--visualizations', action='store_true', help='Include visualizations')
    
    # Demo command
    demo_parser = subparsers.add_parser('demo', help='Run interactive demo')
    demo_parser.add_argument('--entity', help='Entity for demo (default: Israel)', default='Israel')
    
    # Validate command
    validate_parser = subparsers.add_parser('validate', help='Validate entity data')
    validate_parser.add_argument('file', help='Data file to validate')
    validate_parser.add_argument('--forensic', action='store_true', help='Run forensic validation')
    validate_parser.add_argument('--zkp', action='store_true', help='Verify with Zero-Knowledge Proofs')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    if args.command == 'analyze':
        from .core.engine import GeopoliticalEngine
        from .models.entity import EntityType
        
        engine = GeopoliticalEngine()
        entity_type = EntityType[args.type.upper()]
        
        print(f"╔══════════════════════════════════════════════════════╗")
        print(f"║ GEOPOL Analysis System                               ║")
        print(f"║ Entity: {args.entity:<44} ║")
        print(f"║ Type: {args.type:<46} ║")
        print(f"╚══════════════════════════════════════════════════════╝\n")
        
        # Run analysis
        result = engine.analyze_entity(
            name=args.entity,
            entity_type=entity_type,
            dimensions=args.dimensions if not args.all_dimensions else None,
            include_blockchain=args.blockchain,
            include_social_media=args.social_media,
            include_financial=args.financial
        )
        
        print(f"\nAnalysis Complete!")
        print(f"Dimensions Analyzed: {len(result.dimensions)}")
        print(f"Overall Score: {result.overall_score:.2f}")
        
        if args.output:
            output_path = Path(args.output)
            result.save(output_path)
            print(f"\nResults saved to: {output_path}")
        
        return 0
    
    elif args.command == 'report':
        from .core.report_generator import ReportGenerator
        
        generator = ReportGenerator()
        
        print(f"Generating {args.format.upper()} report for {args.entity}...")
        
        report = generator.generate_report(
            entity_name=args.entity,
            format=args.format,
            include_visualizations=args.visualizations
        )
        
        if args.output:
            output_path = Path(args.output)
            output_path.write_text(report)
            print(f"Report saved to: {output_path}")
        else:
            print(report)
        
        return 0
    
    elif args.command == 'demo':
        from .examples.demo import run_demo
        
        print("Starting GEOPOL Interactive Demo...")
        run_demo(entity_name=args.entity)
        return 0
    
    elif args.command == 'validate':
        from .validators.data_validator import DataValidator
        
        validator = DataValidator()
        file_path = Path(args.file)
        
        if not file_path.exists():
            print(f"Error: File not found: {file_path}")
            return 1
        
        print(f"Validating: {file_path}")
        
        result = validator.validate_file(
            file_path,
            forensic=args.forensic,
            zkp_verify=args.zkp
        )
        
        if result.is_valid:
            print("✓ Validation PASSED")
        else:
            print("✗ Validation FAILED")
            for error in result.errors:
                print(f"  - {error}")
        
        return 0 if result.is_valid else 1

if __name__ == '__main__':
    sys.exit(main())
