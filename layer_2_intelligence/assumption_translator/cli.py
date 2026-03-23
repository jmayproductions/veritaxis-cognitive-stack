"""
CLI interface for the Assumption-to-System Translator (AST).
Provides interactive assumption extraction and ledger management.
"""

import argparse
import sys
from pathlib import Path
from typing import Optional
import json

from assumption import Assumption
from extractor import AssumptionExtractor
from ledger import AssumptionLedger
from exporter import AssumptionExporter, ReportGenerator


class ASTCli:
    """Command-line interface for AST framework."""
    
    def __init__(self):
        self.extractor = AssumptionExtractor()
        self.ledger: Optional[AssumptionLedger] = None
    
    def extract_command(self, args):
        """Extract assumptions from input."""
        if args.input_file:
            with open(args.input_file, "r") as f:
                messy_input = f.read()
        else:
            print("📝 Enter your messy idea / notes (press Ctrl+D when done):\n")
            messy_input = sys.stdin.read()
        
        print("\n🔍 Extracting assumptions...")
        assumptions = self.extractor.extract(messy_input)
        
        # Initialize ledger
        if args.ledger:
            self.ledger = AssumptionLedger(Path(args.ledger))
            self.ledger.add_assumptions(assumptions)
            self.ledger.save()
            print(f"✅ Saved {len(assumptions)} assumptions to {args.ledger}")
        else:
            self.ledger = AssumptionLedger()
            self.ledger.add_assumptions(assumptions)
            print(f"✅ Extracted {len(assumptions)} assumptions")
        
        # Display summary
        quality = self.extractor.validate_quality(assumptions)
        print("\n📊 Assumption Quality:")
        print(f"  Total: {quality['total_count']}")
        print(f"  Severity: {quality['severity_distribution']}")
        
        if quality['quality_issues']:
            print("\n⚠️  Quality Issues:")
            for issue in quality['quality_issues']:
                print(f"  {issue}")
        
        # Print assumptions
        self._print_assumptions(assumptions)
        
        # Export if requested
        if args.export:
            self._handle_export(args.export)
    
    def refine_command(self, args):
        """Refine assumptions with additional feedback."""
        if not self.ledger:
            print("❌ No ledger loaded. Extract assumptions first.")
            return
        
        feedback = args.feedback or input("💬 Provide feedback or clarifications:\n> ")
        
        print("\n🔄 Refining assumptions...")
        refined = self.extractor.refine(feedback)
        
        self.ledger = AssumptionLedger()
        self.ledger.add_assumptions(refined)
        
        if args.ledger:
            self.ledger.ledger_path = Path(args.ledger)
            self.ledger.save()
        
        print(f"✅ Refined to {len(refined)} assumptions")
        self._print_assumptions(refined)
    
    def list_command(self, args):
        """List assumptions from ledger."""
        if not self.ledger:
            if args.ledger:
                self.ledger = AssumptionLedger(Path(args.ledger))
            else:
                print("❌ No ledger specified.")
                return
        
        assumptions = self.ledger.get_all()
        
        # Filter
        if args.severity:
            assumptions = [a for a in assumptions if a.severity == args.severity]
        if args.type:
            assumptions = [a for a in assumptions if a.type == args.type]
        
        self._print_assumptions(assumptions)
        
        # Summary
        summary = self.ledger.summary()
        print(f"\n📈 Summary: {summary['total_assumptions']} total, {summary['critical_count']} critical")
    
    def critical_command(self, args):
        """Show only critical assumptions."""
        if not self.ledger:
            if args.ledger:
                self.ledger = AssumptionLedger(Path(args.ledger))
            else:
                print("❌ No ledger specified.")
                return
        
        critical = self.ledger.get_critical()
        
        if not critical:
            print("✅ No critical assumptions found!")
            return
        
        print(f"🚨 Critical Assumptions ({len(critical)}):\n")
        self._print_assumptions(critical)
    
    def export_command(self, args):
        """Export assumptions in specified format."""
        if not self.ledger:
            if args.ledger:
                self.ledger = AssumptionLedger(Path(args.ledger))
            else:
                print("❌ No ledger specified.")
                return
        
        self._handle_export(args.format, args.output)
    
    def report_command(self, args):
        """Generate stakeholder reports."""
        if not self.ledger:
            if args.ledger:
                self.ledger = AssumptionLedger(Path(args.ledger))
            else:
                print("❌ No ledger specified.")
                return
        
        if args.type == "investor":
            report = ReportGenerator.investor_report(self.ledger)
        elif args.type == "engineering":
            report = ReportGenerator.engineering_requirements(self.ledger)
        else:
            print("❌ Unknown report type")
            return
        
        if args.output:
            Path(args.output).write_text(report)
            print(f"✅ Report saved to {args.output}")
        else:
            print(report)
    
    def _handle_export(self, format_str: str, output: Optional[str] = None):
        """Handle exporting in specified format."""
        if not self.ledger:
            print("❌ No ledger to export")
            return
        
        assumptions = self.ledger.get_all()
        
        if format_str == "json":
            content = AssumptionExporter.to_json(assumptions)
            ext = "json"
        elif format_str == "markdown":
            content = AssumptionExporter.to_markdown(assumptions)
            ext = "md"
        elif format_str == "csv":
            content = AssumptionExporter.to_csv(assumptions)
            ext = "csv"
        elif format_str == "all":
            if not output:
                output = "assumptions_export"
            paths = AssumptionExporter.export_ledger(
                self.ledger,
                Path(output)
            )
            print(f"✅ Exported to {output}:")
            for fmt, path in paths.items():
                print(f"  - {fmt}: {path}")
            return
        else:
            print(f"❌ Unknown format: {format_str}")
            return
        
        if output:
            Path(output).write_text(content)
            print(f"✅ Exported to {output}")
        else:
            print(content)
    
    def _print_assumptions(self, assumptions: list):
        """Pretty print assumptions."""
        print()
        for assumption in assumptions:
            severity_emoji = {
                "Existential": "🔴",
                "High": "🟠",
                "Medium": "🟡",
                "Low": "🟢"
            }
            emoji = severity_emoji.get(assumption.severity, "")
            
            clarity_marker = "🔒" if assumption.clarity == "Explicit" else "❓"
            
            print(f"{emoji} {clarity_marker} [{assumption.id}] {assumption.statement}")
            print(f"   Type: {assumption.type} | Severity: {assumption.severity}")
            print(f"   Why: {assumption.why_it_exists}")
            print(f"   Risk: {assumption.what_breaks}")
            if assumption.notes:
                print(f"   Notes: {assumption.notes}")
            print()


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Assumption-to-System Translator (AST) - Extract and manage system assumptions",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Extract command
    extract_parser = subparsers.add_parser(
        "extract",
        help="Extract assumptions from messy input"
    )
    extract_parser.add_argument(
        "-i", "--input-file",
        help="Input file containing messy idea/notes"
    )
    extract_parser.add_argument(
        "-l", "--ledger",
        help="Save to ledger file (JSON)"
    )
    extract_parser.add_argument(
        "-e", "--export",
        choices=["json", "markdown", "csv", "all"],
        help="Export format"
    )
    
    # Refine command
    refine_parser = subparsers.add_parser(
        "refine",
        help="Refine assumptions with feedback"
    )
    refine_parser.add_argument(
        "-f", "--feedback",
        help="Feedback text"
    )
    refine_parser.add_argument(
        "-l", "--ledger",
        help="Save to ledger file"
    )
    
    # List command
    list_parser = subparsers.add_parser(
        "list",
        help="List assumptions from ledger"
    )
    list_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Ledger file path"
    )
    list_parser.add_argument(
        "-s", "--severity",
        choices=["Low", "Medium", "High", "Existential"],
        help="Filter by severity"
    )
    list_parser.add_argument(
        "-t", "--type",
        help="Filter by type"
    )
    
    # Critical command
    critical_parser = subparsers.add_parser(
        "critical",
        help="Show critical assumptions"
    )
    critical_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Ledger file path"
    )
    
    # Export command
    export_parser = subparsers.add_parser(
        "export",
        help="Export assumptions"
    )
    export_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Ledger file path"
    )
    export_parser.add_argument(
        "-f", "--format",
        choices=["json", "markdown", "csv", "all"],
        required=True,
        help="Export format"
    )
    export_parser.add_argument(
        "-o", "--output",
        help="Output file or directory"
    )
    
    # Report command
    report_parser = subparsers.add_parser(
        "report",
        help="Generate stakeholder reports"
    )
    report_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Ledger file path"
    )
    report_parser.add_argument(
        "-t", "--type",
        choices=["investor", "engineering"],
        required=True,
        help="Report type"
    )
    report_parser.add_argument(
        "-o", "--output",
        help="Output file"
    )
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    cli = ASTCli()
    
    if args.command == "extract":
        cli.extract_command(args)
    elif args.command == "refine":
        cli.refine_command(args)
    elif args.command == "list":
        cli.list_command(args)
    elif args.command == "critical":
        cli.critical_command(args)
    elif args.command == "export":
        cli.export_command(args)
    elif args.command == "report":
        cli.report_command(args)


if __name__ == "__main__":
    main()
