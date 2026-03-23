"""
CLI for failure taxonomy classification and management (PROMPT 3).
Transforms failures into formal taxonomy with detection and response.
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

from logic_ledger import LogicLedger
from classifier import FailureClassifier
from failure_ledger import FailureLedger
from failure_exporter import (
    FailureExporter,
    IncidentResponseGenerator,
    TelemetrySpecGenerator,
    ComplianceDocGenerator
)


class FailureCli:
    """Command-line interface for failure taxonomy."""
    
    def __init__(self):
        self.classifier = FailureClassifier()
        self.failure_ledger: Optional[FailureLedger] = None
        self.logic_ledger: Optional[LogicLedger] = None
    
    def classify_command(self, args):
        """Classify failures from system logic."""
        # Load logic
        if args.logic_ledger:
            self.logic_ledger = LogicLedger(Path(args.logic_ledger))
            logic_objects = self.logic_ledger.get_all()
        else:
            print("❌ --logic-ledger required. Provide compiled logic to classify.")
            return
        
        print(f"\n🔍 Classifying {len(logic_objects)} failure cases...\n")
        
        # Classify
        failures = self.classifier.classify(logic_objects)
        
        # Create ledger
        self.failure_ledger = FailureLedger()
        self.failure_ledger.add_failures_batch(failures)
        
        if args.output:
            self.failure_ledger.ledger_path = Path(args.output)
            self.failure_ledger.save()
            print(f"✅ Classified failures saved to {args.output}")
        
        # Validation
        print("\n🔍 Validation Results:\n")
        unacceptable = self.failure_ledger.get_unacceptable()
        silent = self.failure_ledger.get_silent()
        critical = self.failure_ledger.get_critical()
        hard_stops = self.failure_ledger.get_hard_stops()
        
        print(f"📊 Total Failures: {len(failures)}")
        print(f"🚫 Unacceptable: {len(unacceptable)}")
        print(f"💀 Critical/Existential: {len(critical)}")
        print(f"🔇 Silent (No Detection): {len(silent)}")
        print(f"🛑 Hard Stop Required: {len(hard_stops)}")
        
        if silent:
            print(f"\n⚠️  Silent Failures (Detection Gaps):")
            for failure in silent[:5]:
                print(f"  - {failure.failure_case_id}: {failure.failure_description[:60]}...")
        
        # Stress map
        print("\n📈 Stress Map:")
        stress_map = self.classifier.generate_stress_map(failures)
        print(f"  High-Risk Zones: {', '.join(stress_map['high_risk_zones'])}")
        
        # Summary
        summary = self.failure_ledger.summary()
        print(f"\n📋 Class Distribution:")
        for cls, count in summary['class_distribution'].items():
            print(f"  - {cls}: {count}")
    
    def list_failures_command(self, args):
        """List classified failures."""
        if not self.failure_ledger:
            if args.ledger:
                self.failure_ledger = FailureLedger(Path(args.ledger))
            else:
                print("❌ No failure ledger specified.")
                return
        
        failures = self.failure_ledger.get_all()
        
        # Filter
        if args.severity:
            failures = [f for f in failures if f.severity == args.severity]
        if args.class_filter:
            failures = [f for f in failures if f.failure_class == args.class_filter]
        if args.unacceptable:
            failures = self.failure_ledger.get_unacceptable()
        if args.silent:
            failures = self.failure_ledger.get_silent()
        if args.critical:
            failures = self.failure_ledger.get_critical()
        
        print(f"\n📋 Failure Taxonomy ({len(failures)} failures):\n")
        
        for failure in failures:
            print(failure)
    
    def show_failure_command(self, args):
        """Show detailed failure taxonomy."""
        if not self.failure_ledger:
            if args.ledger:
                self.failure_ledger = FailureLedger(Path(args.ledger))
            else:
                print("❌ No failure ledger specified.")
                return
        
        failure = self.failure_ledger.get_failure(args.id)
        if not failure:
            print(f"❌ Failure {args.id} not found.")
            return
        
        print("\n" + failure.to_yaml_like())
        
        # Validation
        validation = self.classifier.validate_taxonomy(failure)
        if not validation['is_valid']:
            print("⚠️  Quality Issues:")
            for issue in validation['issues']:
                print(f"  - {issue}")
    
    def unacceptable_command(self, args):
        """Show unacceptable failures."""
        if not self.failure_ledger:
            if args.ledger:
                self.failure_ledger = FailureLedger(Path(args.ledger))
            else:
                print("❌ No failure ledger specified.")
                return
        
        unacceptable = self.failure_ledger.get_unacceptable()
        
        if not unacceptable:
            print("✅ No unacceptable failures!")
            return
        
        print(f"\n🚫 Unacceptable Failures ({len(unacceptable)}):\n")
        
        for failure in unacceptable:
            print(f"💀 [{failure.failure_case_id}] {failure.failure_description}")
            print(f"   Class: {failure.failure_class}")
            print(f"   Severity: {failure.severity}")
            print(f"   Blast Radius: {', '.join(failure.blast_radius)}")
            if failure.hard_stop_condition:
                print(f"   Hard Stop: {failure.hard_stop_condition}")
            print()
    
    def export_command(self, args):
        """Export failure taxonomy."""
        if not self.failure_ledger:
            if args.ledger:
                self.failure_ledger = FailureLedger(Path(args.ledger))
            else:
                print("❌ No failure ledger specified.")
                return
        
        failures = self.failure_ledger.get_all()
        
        if args.format == "json":
            content = FailureExporter.to_json(failures)
            ext = "json"
        elif args.format == "yaml":
            content = FailureExporter.to_yaml_structure(failures)
            ext = "yaml"
        elif args.format == "csv":
            content = FailureExporter.to_csv(failures)
            ext = "csv"
        elif args.format == "all":
            if not args.output:
                args.output = "failure_export"
            paths = FailureExporter.export_ledger(self.failure_ledger, Path(args.output))
            print(f"✅ Exported to {args.output}:")
            for fmt, path in paths.items():
                print(f"  - {fmt}: {path}")
            return
        else:
            print(f"❌ Unknown format: {args.format}")
            return
        
        if args.output:
            Path(args.output).write_text(content)
            print(f"✅ Exported to {args.output}")
        else:
            print(content)
    
    def runbook_command(self, args):
        """Generate incident response runbook."""
        if not self.failure_ledger:
            if args.ledger:
                self.failure_ledger = FailureLedger(Path(args.ledger))
            else:
                print("❌ No failure ledger specified.")
                return
        
        output_path = Path(args.output or "incident_response_runbook.md")
        IncidentResponseGenerator.save_runbook(self.failure_ledger, output_path)
        print(f"✅ Incident response runbook generated: {output_path}")
    
    def telemetry_command(self, args):
        """Generate telemetry specification."""
        if not self.failure_ledger:
            if args.ledger:
                self.failure_ledger = FailureLedger(Path(args.ledger))
            else:
                print("❌ No failure ledger specified.")
                return
        
        output_path = Path(args.output or "telemetry_spec.md")
        TelemetrySpecGenerator.save_telemetry_spec(self.failure_ledger, output_path)
        print(f"✅ Telemetry specification generated: {output_path}")
    
    def risk_report_command(self, args):
        """Generate risk assessment report."""
        if not self.failure_ledger:
            if args.ledger:
                self.failure_ledger = FailureLedger(Path(args.ledger))
            else:
                print("❌ No failure ledger specified.")
                return
        
        output_path = Path(args.output or "risk_assessment.md")
        ComplianceDocGenerator.save_risk_report(self.failure_ledger, output_path)
        print(f"✅ Risk assessment report generated: {output_path}")
    
    def stress_map_command(self, args):
        """Show failure stress map."""
        if not self.failure_ledger:
            if args.ledger:
                self.failure_ledger = FailureLedger(Path(args.ledger))
            else:
                print("❌ No failure ledger specified.")
                return
        
        failures = self.failure_ledger.get_all()
        stress_map = self.classifier.generate_stress_map(failures)
        
        print("\n📈 Failure Stress Map\n")
        print(f"Total Failures: {stress_map['total_failures']}")
        print(f"Unacceptable: {stress_map['unacceptable_count']}")
        print(f"Silent: {stress_map['silent_failures']}")
        print(f"Critical: {stress_map['critical_failures']}")
        print(f"Hard Stops: {stress_map['hard_stop_required']}")
        
        print("\n📊 By Class:")
        for cls, count in stress_map['by_class'].items():
            print(f"  - {cls}: {count}")
        
        print("\n💥 Blast Radius Distribution:")
        for radius, count in stress_map['blast_radius_distribution'].items():
            print(f"  - {radius}: {count}")
        
        print(f"\n🔴 High-Risk Zones:")
        for zone in stress_map['high_risk_zones']:
            print(f"  - {zone}")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Failure Taxonomy Classifier (PROMPT 3) - Classify and manage failures",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Classify command
    classify_parser = subparsers.add_parser(
        "classify",
        help="Classify failures from system logic"
    )
    classify_parser.add_argument(
        "-l", "--logic-ledger",
        required=True,
        help="Logic ledger file path (from PROMPT 2)"
    )
    classify_parser.add_argument(
        "-o", "--output",
        help="Save classified failures to file"
    )
    
    # List command
    list_parser = subparsers.add_parser(
        "list",
        help="List classified failures"
    )
    list_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Failure ledger file path"
    )
    list_parser.add_argument(
        "-s", "--severity",
        choices=["Low", "Medium", "High", "Critical", "Existential"],
        help="Filter by severity"
    )
    list_parser.add_argument(
        "-c", "--class-filter",
        help="Filter by failure class"
    )
    list_parser.add_argument(
        "--unacceptable",
        action="store_true",
        help="Show only unacceptable failures"
    )
    list_parser.add_argument(
        "--silent",
        action="store_true",
        help="Show only silent failures"
    )
    list_parser.add_argument(
        "--critical",
        action="store_true",
        help="Show only critical/existential"
    )
    
    # Show command
    show_parser = subparsers.add_parser(
        "show",
        help="Show detailed failure taxonomy"
    )
    show_parser.add_argument(
        "id",
        help="Failure ID"
    )
    show_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Failure ledger file path"
    )
    
    # Unacceptable command
    unacceptable_parser = subparsers.add_parser(
        "unacceptable",
        help="Show unacceptable failures"
    )
    unacceptable_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Failure ledger file path"
    )
    
    # Export command
    export_parser = subparsers.add_parser(
        "export",
        help="Export failure taxonomy"
    )
    export_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Failure ledger file path"
    )
    export_parser.add_argument(
        "-f", "--format",
        choices=["json", "yaml", "csv", "all"],
        required=True,
        help="Export format"
    )
    export_parser.add_argument(
        "-o", "--output",
        help="Output file or directory"
    )
    
    # Runbook command
    runbook_parser = subparsers.add_parser(
        "runbook",
        help="Generate incident response runbook"
    )
    runbook_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Failure ledger file path"
    )
    runbook_parser.add_argument(
        "-o", "--output",
        help="Output file"
    )
    
    # Telemetry command
    telemetry_parser = subparsers.add_parser(
        "telemetry",
        help="Generate telemetry specification"
    )
    telemetry_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Failure ledger file path"
    )
    telemetry_parser.add_argument(
        "-o", "--output",
        help="Output file"
    )
    
    # Risk report command
    risk_parser = subparsers.add_parser(
        "risk-report",
        help="Generate risk assessment report"
    )
    risk_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Failure ledger file path"
    )
    risk_parser.add_argument(
        "-o", "--output",
        help="Output file"
    )
    
    # Stress map command
    stress_parser = subparsers.add_parser(
        "stress-map",
        help="Show failure stress map"
    )
    stress_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Failure ledger file path"
    )
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    cli = FailureCli()
    
    if args.command == "classify":
        cli.classify_command(args)
    elif args.command == "list":
        cli.list_failures_command(args)
    elif args.command == "show":
        cli.show_failure_command(args)
    elif args.command == "unacceptable":
        cli.unacceptable_command(args)
    elif args.command == "export":
        cli.export_command(args)
    elif args.command == "runbook":
        cli.runbook_command(args)
    elif args.command == "telemetry":
        cli.telemetry_command(args)
    elif args.command == "risk-report":
        cli.risk_report_command(args)
    elif args.command == "stress-map":
        cli.stress_map_command(args)


if __name__ == "__main__":
    main()
