"""
CLI for telemetry design and management (PROMPT 5).
Transforms system into observable organism with early-warning signals.
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

from logic_ledger import LogicLedger
from failure_ledger import FailureLedger
from degradation_ledger import DegradationLedger
from telemetry_designer import TelemetryDesigner
from telemetry_ledger import TelemetryLedger
from telemetry_exporter import (
    TelemetryExporter,
    AlertRulesGenerator,
    DashboardGenerator,
    CoverageReport,
    LoggingSpecification
)


class TelemetryCli:
    """Command-line interface for telemetry design and management."""
    
    def __init__(self):
        self.designer = TelemetryDesigner()
        self.telemetry_ledger: Optional[TelemetryLedger] = None
        self.logic_ledger: Optional[LogicLedger] = None
        self.failure_ledger: Optional[FailureLedger] = None
        self.degradation_ledger: Optional[DegradationLedger] = None
    
    def design_command(self, args):
        """Design telemetry from logic, failures, and degradation strategies."""
        # Load logic
        if args.logic_ledger:
            self.logic_ledger = LogicLedger(Path(args.logic_ledger))
            logic = self.logic_ledger.get_all()
        else:
            print("❌ --logic-ledger required.")
            return
        
        # Load failures
        if args.failure_ledger:
            self.failure_ledger = FailureLedger(Path(args.failure_ledger))
            failures = self.failure_ledger.get_all()
        else:
            print("❌ --failure-ledger required.")
            return
        
        # Load degradation (optional)
        strategies = None
        if args.degradation_ledger:
            self.degradation_ledger = DegradationLedger(Path(args.degradation_ledger))
            strategies = self.degradation_ledger.get_all()
        
        print(f"\n📊 Designing telemetry for {len(logic)} logic objects and {len(failures)} failures...\n")
        
        # Design
        domains = self.designer.design(logic, failures, strategies)
        
        if not domains:
            print("⚠️  No telemetry domains generated.")
            return
        
        # Create ledger
        self.telemetry_ledger = TelemetryLedger()
        self.telemetry_ledger.add_domains_batch(domains)
        
        if args.output:
            self.telemetry_ledger.ledger_path = Path(args.output)
            self.telemetry_ledger.save()
            print(f"✅ Telemetry specification saved to {args.output}")
        
        # Analysis
        print("\n🔍 Telemetry Analysis:\n")
        coverage = self.telemetry_ledger.coverage_analysis()
        complexity = self.telemetry_ledger.observability_complexity()
        
        print(f"📊 Total Domains: {coverage['total_domains']}")
        print(f"📊 Failures Covered: {coverage['failures_covered']}")
        print(f"📊 Total Signals: {coverage['total_signals']}")
        print(f"📊 Total Events: {coverage['total_events']}")
        print(f"📊 Total Metrics: {coverage['total_metrics']}")
        print(f"\n🎯 Observability Complexity: {complexity['level']}")
        print(f"🎯 Signal-to-Noise Ratio: {complexity['score']}")
        
        # Check for silent failures
        all_failure_ids = [f.failure_case_id for f in failures]
        silent = self.telemetry_ledger.silent_failures(all_failure_ids)
        if silent:
            print(f"\n⚠️  Silent Failures (NO TELEMETRY): {len(silent)}")
            for fid in silent[:5]:
                print(f"  - {fid}")
    
    def list_domains_command(self, args):
        """List telemetry domains."""
        if not self.telemetry_ledger:
            if args.ledger:
                self.telemetry_ledger = TelemetryLedger(Path(args.ledger))
            else:
                print("❌ No telemetry ledger specified.")
                return
        
        domains = self.telemetry_ledger.get_all()
        
        print(f"\n📊 Telemetry Domains ({len(domains)}):\n")
        
        for domain in domains:
            print(f"{domain.telemetry_id}: {domain.domain_name}")
            print(f"  Signals: {len(domain.signals)}")
            print(f"  Events: {len(domain.events)}")
            print(f"  Metrics: {len(domain.metrics)}")
            print(f"  Covers: {len(domain.covers_failure_ids)} failures")
            print(f"  Signal-to-Noise: {domain.signal_to_noise_ratio():.2f}")
            print()
    
    def show_domain_command(self, args):
        """Show detailed telemetry domain."""
        if not self.telemetry_ledger:
            if args.ledger:
                self.telemetry_ledger = TelemetryLedger(Path(args.ledger))
            else:
                print("❌ No telemetry ledger specified.")
                return
        
        domain = self.telemetry_ledger.get_domain(args.id)
        if not domain:
            print(f"❌ Domain {args.id} not found.")
            return
        
        print("\n" + domain.to_spec())
        
        # Validation
        validation = self.designer.validate_telemetry(domain)
        if not validation['is_valid']:
            print("⚠️  Quality Issues:")
            for issue in validation['issues']:
                print(f"  - {issue}")
    
    def coverage_command(self, args):
        """Show telemetry coverage analysis."""
        if not self.telemetry_ledger:
            if args.ledger:
                self.telemetry_ledger = TelemetryLedger(Path(args.ledger))
            else:
                print("❌ No telemetry ledger specified.")
                return
        
        # Load failures to check coverage
        if args.failure_ledger:
            self.failure_ledger = FailureLedger(Path(args.failure_ledger))
            all_failure_ids = [f.failure_case_id for f in self.failure_ledger.get_all()]
        else:
            all_failure_ids = []
        
        coverage = self.telemetry_ledger.coverage_analysis()
        complexity = self.telemetry_ledger.observability_complexity()
        
        print("\n📊 Telemetry Coverage Analysis\n")
        print(f"Total Domains: {coverage['total_domains']}")
        print(f"Failures Covered: {coverage['failures_covered']}")
        
        print(f"\n📈 Observability Points:")
        print(f"  - Signals: {coverage['total_signals']}")
        print(f"  - Events: {coverage['total_events']}")
        print(f"  - Metrics: {coverage['total_metrics']}")
        print(f"  - Total: {coverage['total_observability_points']}")
        
        print(f"\n🎯 Quality Metrics:")
        print(f"  - Signal-to-Noise: {coverage['avg_signal_to_noise']}")
        print(f"  - Complexity: {complexity['level']}")
        print(f"  - Critical Logging: {coverage['critical_logging_domains']} domains")
        print(f"  - Long Retention: {coverage['long_retention_domains']} domains")
        print(f"  - High Audit: {coverage['high_audit_domains']} domains")
        
        if all_failure_ids:
            silent = self.telemetry_ledger.silent_failures(all_failure_ids)
            coverage_rate = (coverage['failures_covered'] / len(all_failure_ids) * 100) if all_failure_ids else 0
            
            print(f"\n⚠️  Coverage Rate: {coverage_rate:.1f}%")
            print(f"⚠️  Silent Failures: {len(silent)}")
            
            if silent:
                print("\nSilent Failures (NO TELEMETRY):")
                for fid in silent[:10]:
                    print(f"  - {fid}")
    
    def export_command(self, args):
        """Export telemetry specification."""
        if not self.telemetry_ledger:
            if args.ledger:
                self.telemetry_ledger = TelemetryLedger(Path(args.ledger))
            else:
                print("❌ No telemetry ledger specified.")
                return
        
        domains = self.telemetry_ledger.get_all()
        
        if args.format == "json":
            content = TelemetryExporter.to_json(domains)
            ext = "json"
        elif args.format == "spec":
            content = TelemetryExporter.to_spec_format(domains)
            ext = "md"
        elif args.format == "all":
            if not args.output:
                args.output = "telemetry_export"
            paths = TelemetryExporter.export_ledger(self.telemetry_ledger, Path(args.output))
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
    
    def alerts_command(self, args):
        """Generate alert rules specification."""
        if not self.telemetry_ledger:
            if args.ledger:
                self.telemetry_ledger = TelemetryLedger(Path(args.ledger))
            else:
                print("❌ No telemetry ledger specified.")
                return
        
        output_path = Path(args.output or "alert_rules.md")
        AlertRulesGenerator.save_alert_rules(self.telemetry_ledger, output_path)
        print(f"✅ Alert rules generated: {output_path}")
    
    def dashboard_command(self, args):
        """Generate dashboard specification."""
        if not self.telemetry_ledger:
            if args.ledger:
                self.telemetry_ledger = TelemetryLedger(Path(args.ledger))
            else:
                print("❌ No telemetry ledger specified.")
                return
        
        output_path = Path(args.output or "dashboard_spec.md")
        DashboardGenerator.save_dashboard_spec(self.telemetry_ledger, output_path)
        print(f"✅ Dashboard specification generated: {output_path}")
    
    def logging_command(self, args):
        """Generate logging specification."""
        if not self.telemetry_ledger:
            if args.ledger:
                self.telemetry_ledger = TelemetryLedger(Path(args.ledger))
            else:
                print("❌ No telemetry ledger specified.")
                return
        
        output_path = Path(args.output or "logging_spec.md")
        LoggingSpecification.save_logging_spec(self.telemetry_ledger, output_path)
        print(f"✅ Logging specification generated: {output_path}")
    
    def coverage_report_command(self, args):
        """Generate coverage report."""
        if not self.telemetry_ledger:
            if args.ledger:
                self.telemetry_ledger = TelemetryLedger(Path(args.ledger))
            else:
                print("❌ No telemetry ledger specified.")
                return
        
        # Load failures
        if args.failure_ledger:
            self.failure_ledger = FailureLedger(Path(args.failure_ledger))
            all_failure_ids = [f.failure_case_id for f in self.failure_ledger.get_all()]
        else:
            print("❌ --failure-ledger required for coverage report.")
            return
        
        output_path = Path(args.output or "coverage_report.md")
        CoverageReport.save_coverage_report(self.telemetry_ledger, all_failure_ids, output_path)
        print(f"✅ Coverage report generated: {output_path}")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Telemetry Designer (PROMPT 5) - Design early-warning signals and observability",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Design command
    design_parser = subparsers.add_parser(
        "design",
        help="Design telemetry from logic and failures"
    )
    design_parser.add_argument(
        "-l", "--logic-ledger",
        required=True,
        help="Logic ledger file path (from PROMPT 2)"
    )
    design_parser.add_argument(
        "-f", "--failure-ledger",
        required=True,
        help="Failure ledger file path (from PROMPT 3)"
    )
    design_parser.add_argument(
        "-d", "--degradation-ledger",
        help="Degradation ledger file path (from PROMPT 4, optional)"
    )
    design_parser.add_argument(
        "-o", "--output",
        help="Save telemetry specification to file"
    )
    
    # List command
    list_parser = subparsers.add_parser(
        "list",
        help="List telemetry domains"
    )
    list_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Telemetry ledger file path"
    )
    
    # Show command
    show_parser = subparsers.add_parser(
        "show",
        help="Show detailed telemetry domain"
    )
    show_parser.add_argument(
        "id",
        help="Telemetry domain ID"
    )
    show_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Telemetry ledger file path"
    )
    
    # Coverage command
    coverage_parser = subparsers.add_parser(
        "coverage",
        help="Show telemetry coverage analysis"
    )
    coverage_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Telemetry ledger file path"
    )
    coverage_parser.add_argument(
        "-f", "--failure-ledger",
        help="Failure ledger for coverage calculation"
    )
    
    # Export command
    export_parser = subparsers.add_parser(
        "export",
        help="Export telemetry specification"
    )
    export_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Telemetry ledger file path"
    )
    export_parser.add_argument(
        "-f", "--format",
        choices=["json", "spec", "all"],
        required=True,
        help="Export format"
    )
    export_parser.add_argument(
        "-o", "--output",
        help="Output file or directory"
    )
    
    # Alerts command
    alerts_parser = subparsers.add_parser(
        "alerts",
        help="Generate alert rules specification"
    )
    alerts_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Telemetry ledger file path"
    )
    alerts_parser.add_argument(
        "-o", "--output",
        help="Output file"
    )
    
    # Dashboard command
    dashboard_parser = subparsers.add_parser(
        "dashboard",
        help="Generate dashboard specification"
    )
    dashboard_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Telemetry ledger file path"
    )
    dashboard_parser.add_argument(
        "-o", "--output",
        help="Output file"
    )
    
    # Logging command
    logging_parser = subparsers.add_parser(
        "logging",
        help="Generate logging specification"
    )
    logging_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Telemetry ledger file path"
    )
    logging_parser.add_argument(
        "-o", "--output",
        help="Output file"
    )
    
    # Coverage report command
    coverage_report_parser = subparsers.add_parser(
        "coverage-report",
        help="Generate coverage report"
    )
    coverage_report_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Telemetry ledger file path"
    )
    coverage_report_parser.add_argument(
        "-f", "--failure-ledger",
        required=True,
        help="Failure ledger file path"
    )
    coverage_report_parser.add_argument(
        "-o", "--output",
        help="Output file"
    )
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    cli = TelemetryCli()
    
    if args.command == "design":
        cli.design_command(args)
    elif args.command == "list":
        cli.list_domains_command(args)
    elif args.command == "show":
        cli.show_domain_command(args)
    elif args.command == "coverage":
        cli.coverage_command(args)
    elif args.command == "export":
        cli.export_command(args)
    elif args.command == "alerts":
        cli.alerts_command(args)
    elif args.command == "dashboard":
        cli.dashboard_command(args)
    elif args.command == "logging":
        cli.logging_command(args)
    elif args.command == "coverage-report":
        cli.coverage_report_command(args)


if __name__ == "__main__":
    main()
