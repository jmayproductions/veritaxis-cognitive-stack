"""
CLI for degradation strategy design and management (PROMPT 4).
Transforms failures into professional survival postures.
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

from failure_ledger import FailureLedger
from degradation_designer import DegradationDesigner
from degradation_ledger import DegradationLedger
from degradation_exporter import (
    DegradationExporter,
    OperationalPlaybook,
    ArchitectureDecisions
)


class DegradationCli:
    """Command-line interface for degradation strategy management."""
    
    def __init__(self):
        self.designer = DegradationDesigner()
        self.degradation_ledger: Optional[DegradationLedger] = None
        self.failure_ledger: Optional[FailureLedger] = None
    
    def design_command(self, args):
        """Design degradation strategies from failures."""
        # Load failures
        if args.failure_ledger:
            self.failure_ledger = FailureLedger(Path(args.failure_ledger))
            failures = self.failure_ledger.get_all()
        else:
            print("❌ --failure-ledger required. Provide classified failures from PROMPT 3.")
            return
        
        print(f"\n🏗️  Designing degradation strategies for {len(failures)} failures...\n")
        
        # Design
        strategies = self.designer.design(failures)
        
        if not strategies:
            print("⚠️  No strategies generated (no critical/unacceptable failures found).")
            return
        
        # Create ledger
        self.degradation_ledger = DegradationLedger()
        self.degradation_ledger.add_strategies_batch(strategies)
        
        if args.output:
            self.degradation_ledger.ledger_path = Path(args.output)
            self.degradation_ledger.save()
            print(f"✅ Degradation strategies saved to {args.output}")
        
        # Validation
        print("\n🔍 Strategy Analysis:\n")
        matrix = self.degradation_ledger.degradation_matrix()
        complexity = self.degradation_ledger.recovery_complexity_score()
        
        print(f"📊 Total Strategies: {matrix['total_strategies']}")
        print(f"\n🎯 By Priority:")
        for priority, count in matrix['by_priority'].items():
            print(f"  - {priority}: {count}")
        
        print(f"\n⚠️  Critical Metrics:")
        print(f"  - Shutdown Required: {matrix['shutdown_count']}")
        print(f"  - Manual Recovery: {matrix['manual_recovery_count']}")
        print(f"  - Time Limited: {matrix['time_limited_count']}")
        print(f"  - Recovery Complexity: {complexity['level']}")
        
        # Quality validation
        print(f"\n🔍 Quality Validation:")
        for strategy in strategies[:3]:
            validation = self.designer.validate_strategy(strategy)
            if not validation['is_valid']:
                print(f"⚠️  {strategy.degradation_id}: {', '.join(validation['issues'])}")
    
    def list_strategies_command(self, args):
        """List degradation strategies."""
        if not self.degradation_ledger:
            if args.ledger:
                self.degradation_ledger = DegradationLedger(Path(args.ledger))
            else:
                print("❌ No degradation ledger specified.")
                return
        
        strategies = self.degradation_ledger.get_all()
        
        # Filter
        if args.priority:
            from degradation import FallbackPriority
            priority_map = {
                "degrade": FallbackPriority.DEGRADE,
                "freeze": FallbackPriority.FREEZE,
                "rollback": FallbackPriority.ROLLBACK,
                "shutdown": FallbackPriority.SHUT_DOWN
            }
            if args.priority.lower() in priority_map:
                strategies = self.degradation_ledger.get_by_priority(priority_map[args.priority.lower()])
        
        if args.manual_recovery:
            strategies = self.degradation_ledger.get_manual_recovery()
        
        if args.time_limited:
            strategies = self.degradation_ledger.get_time_limited()
        
        if args.shutdown:
            strategies = self.degradation_ledger.get_shutdown_required()
        
        print(f"\n🏗️  Degradation Strategies ({len(strategies)}):\n")
        
        for strategy in strategies:
            print(f"{strategy.degradation_id}: {strategy.failure_case_id}")
            print(f"  Priority: {strategy.fallback_priority.value}")
            print(f"  Severity: {strategy.severity}")
            print(f"  Manual Recovery: {'Yes' if strategy.requires_manual_recovery() else 'No'}")
            if strategy.is_time_limited():
                print(f"  Time Limit: {strategy.degraded_mode.time_limit_minutes} minutes")
            print()
    
    def show_strategy_command(self, args):
        """Show detailed degradation strategy."""
        if not self.degradation_ledger:
            if args.ledger:
                self.degradation_ledger = DegradationLedger(Path(args.ledger))
            else:
                print("❌ No degradation ledger specified.")
                return
        
        strategy = self.degradation_ledger.get_strategy(args.id)
        if not strategy:
            print(f"❌ Strategy {args.id} not found.")
            return
        
        print("\n" + strategy.to_spec())
        
        # Validation
        validation = self.designer.validate_strategy(strategy)
        if not validation['is_valid']:
            print("⚠️  Quality Issues:")
            for issue in validation['issues']:
                print(f"  - {issue}")
    
    def matrix_command(self, args):
        """Show degradation decision matrix."""
        if not self.degradation_ledger:
            if args.ledger:
                self.degradation_ledger = DegradationLedger(Path(args.ledger))
            else:
                print("❌ No degradation ledger specified.")
                return
        
        matrix = self.degradation_ledger.degradation_matrix()
        complexity = self.degradation_ledger.recovery_complexity_score()
        
        print("\n📊 Degradation Decision Matrix\n")
        print(f"Total Strategies: {matrix['total_strategies']}")
        
        print(f"\n🎯 By Priority:")
        for priority, count in matrix['by_priority'].items():
            print(f"  - {priority}: {count}")
        
        print(f"\n⚡ By Severity:")
        for severity, count in matrix['by_severity'].items():
            print(f"  - {severity}: {count}")
        
        print(f"\n⚠️  Recovery Requirements:")
        print(f"  - Time Limited: {matrix['time_limited_count']}")
        print(f"  - Manual Recovery: {matrix['manual_recovery_count']}")
        print(f"  - Shutdown Required: {matrix['shutdown_count']}")
        
        print(f"\n🛡️  Protection Priorities:")
        print(f"  - Data Critical: {matrix['data_critical_count']}")
        print(f"  - Trust Critical: {matrix['trust_critical_count']}")
        print(f"  - Cascading Prevention: {matrix['cascading_prevention_count']}")
        
        print(f"\n🔧 Recovery Complexity:")
        print(f"  - Score: {complexity['score']}/100")
        print(f"  - Level: {complexity['level']}")
    
    def export_command(self, args):
        """Export degradation strategies."""
        if not self.degradation_ledger:
            if args.ledger:
                self.degradation_ledger = DegradationLedger(Path(args.ledger))
            else:
                print("❌ No degradation ledger specified.")
                return
        
        strategies = self.degradation_ledger.get_all()
        
        if args.format == "json":
            content = DegradationExporter.to_json(strategies)
            ext = "json"
        elif args.format == "spec":
            content = DegradationExporter.to_spec_format(strategies)
            ext = "md"
        elif args.format == "feature-flags":
            content = DegradationExporter.to_feature_flags(strategies)
            ext = "md"
        elif args.format == "all":
            if not args.output:
                args.output = "degradation_export"
            paths = DegradationExporter.export_ledger(self.degradation_ledger, Path(args.output))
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
    
    def playbook_command(self, args):
        """Generate operational playbook."""
        if not self.degradation_ledger:
            if args.ledger:
                self.degradation_ledger = DegradationLedger(Path(args.ledger))
            else:
                print("❌ No degradation ledger specified.")
                return
        
        output_path = Path(args.output or "degradation_playbook.md")
        OperationalPlaybook.save_playbook(self.degradation_ledger, output_path)
        print(f"✅ Operational playbook generated: {output_path}")
    
    def adr_command(self, args):
        """Generate architecture decision record."""
        if not self.degradation_ledger:
            if args.ledger:
                self.degradation_ledger = DegradationLedger(Path(args.ledger))
            else:
                print("❌ No degradation ledger specified.")
                return
        
        output_path = Path(args.output or "degradation_adr.md")
        ArchitectureDecisions.save_adr(self.degradation_ledger, output_path)
        print(f"✅ Architecture decision record generated: {output_path}")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Degradation Strategy Designer (PROMPT 4) - Design professional failure behavior",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Design command
    design_parser = subparsers.add_parser(
        "design",
        help="Design degradation strategies from failures"
    )
    design_parser.add_argument(
        "-f", "--failure-ledger",
        required=True,
        help="Failure ledger file path (from PROMPT 3)"
    )
    design_parser.add_argument(
        "-o", "--output",
        help="Save degradation strategies to file"
    )
    
    # List command
    list_parser = subparsers.add_parser(
        "list",
        help="List degradation strategies"
    )
    list_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Degradation ledger file path"
    )
    list_parser.add_argument(
        "-p", "--priority",
        choices=["degrade", "freeze", "rollback", "shutdown"],
        help="Filter by fallback priority"
    )
    list_parser.add_argument(
        "--manual-recovery",
        action="store_true",
        help="Show only strategies requiring manual recovery"
    )
    list_parser.add_argument(
        "--time-limited",
        action="store_true",
        help="Show only time-limited strategies"
    )
    list_parser.add_argument(
        "--shutdown",
        action="store_true",
        help="Show only shutdown strategies"
    )
    
    # Show command
    show_parser = subparsers.add_parser(
        "show",
        help="Show detailed degradation strategy"
    )
    show_parser.add_argument(
        "id",
        help="Degradation strategy ID"
    )
    show_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Degradation ledger file path"
    )
    
    # Matrix command
    matrix_parser = subparsers.add_parser(
        "matrix",
        help="Show degradation decision matrix"
    )
    matrix_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Degradation ledger file path"
    )
    
    # Export command
    export_parser = subparsers.add_parser(
        "export",
        help="Export degradation strategies"
    )
    export_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Degradation ledger file path"
    )
    export_parser.add_argument(
        "-f", "--format",
        choices=["json", "spec", "feature-flags", "all"],
        required=True,
        help="Export format"
    )
    export_parser.add_argument(
        "-o", "--output",
        help="Output file or directory"
    )
    
    # Playbook command
    playbook_parser = subparsers.add_parser(
        "playbook",
        help="Generate operational playbook"
    )
    playbook_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Degradation ledger file path"
    )
    playbook_parser.add_argument(
        "-o", "--output",
        help="Output file"
    )
    
    # ADR command
    adr_parser = subparsers.add_parser(
        "adr",
        help="Generate architecture decision record"
    )
    adr_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Degradation ledger file path"
    )
    adr_parser.add_argument(
        "-o", "--output",
        help="Output file"
    )
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    cli = DegradationCli()
    
    if args.command == "design":
        cli.design_command(args)
    elif args.command == "list":
        cli.list_strategies_command(args)
    elif args.command == "show":
        cli.show_strategy_command(args)
    elif args.command == "matrix":
        cli.matrix_command(args)
    elif args.command == "export":
        cli.export_command(args)
    elif args.command == "playbook":
        cli.playbook_command(args)
    elif args.command == "adr":
        cli.adr_command(args)


if __name__ == "__main__":
    main()
