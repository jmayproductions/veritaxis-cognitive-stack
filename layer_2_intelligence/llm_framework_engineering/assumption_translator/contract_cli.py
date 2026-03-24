"""
CLI for contract compilation and management (PROMPT 6).
Freezes system into canonical, machine-readable contract.
"""

import argparse
import sys
from pathlib import Path
from typing import Optional
import json

from ledger import AssumptionLedger
from logic_ledger import LogicLedger
from failure_ledger import FailureLedger
from degradation_ledger import DegradationLedger
from telemetry_ledger import TelemetryLedger
from contract_compiler import ContractCompiler
from contract_ledger import ContractLedger
from contract_exporter import ContractExporter, JSONSchemaGenerator, PackageSpecGenerator


class ContractCli:
    """Command-line interface for contract compilation and management."""
    
    def __init__(self):
        self.compiler = ContractCompiler()
        self.contract_ledger: Optional[ContractLedger] = None
    
    def compile_command(self, args):
        """Compile system contract from all prompt outputs."""
        print("\n🔒 Compiling System Contract...\n")
        
        # Load assumptions (required)
        if not args.assumptions:
            print("❌ --assumptions required (PROMPT 1 output)")
            return
        assumption_ledger = AssumptionLedger(Path(args.assumptions))
        assumptions = assumption_ledger.get_all()
        print(f"✓ Loaded {len(assumptions)} assumptions")
        
        # Load logic (required)
        if not args.logic:
            print("❌ --logic required (PROMPT 2 output)")
            return
        logic_ledger = LogicLedger(Path(args.logic))
        logic = logic_ledger.get_all()
        print(f"✓ Loaded {len(logic)} logic blocks")
        
        # Load failures (required)
        if not args.failures:
            print("❌ --failures required (PROMPT 3 output)")
            return
        failure_ledger = FailureLedger(Path(args.failures))
        failures = failure_ledger.get_all()
        print(f"✓ Loaded {len(failures)} failure policies")
        
        # Load degradation (optional)
        strategies = []
        if args.degradation:
            degradation_ledger = DegradationLedger(Path(args.degradation))
            strategies = degradation_ledger.get_all()
            print(f"✓ Loaded {len(strategies)} degradation strategies")
        
        # Load telemetry (optional)
        domains = []
        if args.telemetry:
            telemetry_ledger = TelemetryLedger(Path(args.telemetry))
            domains = telemetry_ledger.get_all()
            print(f"✓ Loaded {len(domains)} telemetry domains")
        
        # Get metadata
        system_name = args.name or "Unnamed System"
        version = args.version or "1.0.0"
        purpose = args.purpose or "No purpose specified"
        owner = args.owner or "Unknown"
        
        print(f"\n📋 Compiling contract for: {system_name} v{version}")
        
        # Compile contract
        contract = self.compiler.compile(
            system_name=system_name,
            version=version,
            purpose=purpose,
            owner=owner,
            assumptions=assumptions,
            logic=logic,
            failures=failures,
            strategies=strategies,
            domains=domains
        )
        
        print(f"\n✅ Contract compiled: {contract.contract_id}")
        
        # Validate
        validation = self.compiler.validate_contract(contract)
        if validation['is_valid']:
            print("✅ Contract validation passed")
        else:
            print("⚠️  Contract has validation issues:")
            for issue in validation['issues']:
                print(f"  - {issue}")
        
        # Save to ledger
        if args.output:
            self.contract_ledger = ContractLedger(Path(args.output))
            self.contract_ledger.add_contract(contract)
            print(f"\n💾 Saved to ledger: {args.output}")
        
        # Show summary
        print("\n📊 Contract Summary:")
        print(f"  - Assumptions: {len(contract.assumptions)}")
        print(f"  - Inputs: {len(contract.inputs)}")
        print(f"  - Logic Blocks: {len(contract.logic_blocks)}")
        print(f"  - Failure Policies: {len(contract.failure_policies)}")
        print(f"  - Degraded Modes: {len(contract.degraded_modes)}")
        print(f"  - Telemetry Signals: {len(contract.telemetry_signals)}")
        print(f"  - Telemetry Events: {len(contract.telemetry_events)}")
        print(f"  - Telemetry Metrics: {len(contract.telemetry_metrics)}")
    
    def list_command(self, args):
        """List all contracts in ledger."""
        if not args.ledger:
            print("❌ --ledger required")
            return
        
        self.contract_ledger = ContractLedger(Path(args.ledger))
        versions = self.contract_ledger.list_versions()
        
        if not versions:
            print("No contracts in ledger.")
            return
        
        print(f"\n📋 Contracts in Ledger ({len(versions)}):\n")
        
        for v in versions:
            print(f"{v['contract_id']}")
            print(f"  System: {v['system_name']}")
            print(f"  Version: {v['version']}")
            print(f"  Compiled: {v['compiled_date']}")
            print(f"  Assumptions: {v['assumptions']} | Logic: {v['logic_blocks']} | Failures: {v['failures']}")
            print()
    
    def show_command(self, args):
        """Show contract details."""
        if not args.ledger:
            print("❌ --ledger required")
            return
        
        self.contract_ledger = ContractLedger(Path(args.ledger))
        
        # Get contract by ID or version
        if args.version:
            contract = self.contract_ledger.get_by_version(args.version)
        else:
            contract = self.contract_ledger.get_contract(args.id)
        
        if not contract:
            print(f"❌ Contract not found")
            return
        
        print(contract.to_human_readable())
    
    def validate_command(self, args):
        """Validate contract consistency."""
        if not args.ledger:
            print("❌ --ledger required")
            return
        
        self.contract_ledger = ContractLedger(Path(args.ledger))
        
        if args.version:
            contract = self.contract_ledger.get_by_version(args.version)
        else:
            contract = self.contract_ledger.get_latest()
        
        if not contract:
            print("❌ Contract not found")
            return
        
        print(f"\n🔍 Validating {contract.contract_id}...\n")
        
        validation = contract.validate_consistency()
        
        if validation['is_valid']:
            print("✅ Contract is valid")
            print("  - All assumption IDs are consistent")
            print("  - All failure IDs are consistent")
            print("  - All degraded mode references are valid")
            print("  - All telemetry links are valid")
        else:
            print("❌ Contract has issues:")
            for issue in validation['issues']:
                print(f"  - {issue}")
    
    def export_command(self, args):
        """Export contract in various formats."""
        if not args.ledger:
            print("❌ --ledger required")
            return
        
        self.contract_ledger = ContractLedger(Path(args.ledger))
        
        if args.version:
            contract = self.contract_ledger.get_by_version(args.version)
        else:
            contract = self.contract_ledger.get_latest()
        
        if not contract:
            print("❌ Contract not found")
            return
        
        if args.format == "json":
            output = contract.to_json()
            if args.output:
                Path(args.output).write_text(output)
                print(f"✅ Exported to {args.output}")
            else:
                print(output)
        
        elif args.format == "spec":
            output = contract.to_human_readable()
            if args.output:
                Path(args.output).write_text(output)
                print(f"✅ Exported to {args.output}")
            else:
                print(output)
        
        elif args.format == "schema":
            schema = JSONSchemaGenerator.generate_schema()
            output = json.dumps(schema, indent=2)
            if args.output:
                Path(args.output).write_text(output)
                print(f"✅ Exported to {args.output}")
            else:
                print(output)
        
        elif args.format == "package":
            output = PackageSpecGenerator.generate_spec(contract)
            if args.output:
                Path(args.output).write_text(output)
                print(f"✅ Exported to {args.output}")
            else:
                print(output)
        
        elif args.format == "all":
            if not args.output:
                args.output = "./contract_export"
            paths = ContractExporter.export_all(contract, Path(args.output))
            print(f"✅ Exported to {args.output}:")
            for fmt, path in paths.items():
                print(f"  - {fmt}: {path}")
        
        else:
            print(f"❌ Unknown format: {args.format}")
    
    def diff_command(self, args):
        """Compare two contract versions."""
        if not args.ledger:
            print("❌ --ledger required")
            return
        
        self.contract_ledger = ContractLedger(Path(args.ledger))
        
        diff = self.contract_ledger.compare_versions(args.old, args.new)
        
        if 'error' in diff:
            print(f"❌ {diff['error']}")
            return
        
        print(f"\n📊 Contract Diff: {args.old} → {args.new}\n")
        print(f"Assumptions: {diff['assumptions_added']:+d}")
        print(f"Logic Blocks: {diff['logic_blocks_added']:+d}")
        print(f"Failure Policies: {diff['failures_added']:+d}")
        print(f"Degraded Modes: {diff['degraded_modes_added']:+d}")
        print(f"Telemetry Signals: {diff['telemetry_signals_added']:+d}")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Contract Compiler (PROMPT 6) - Freeze system into canonical contract",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Compile command
    compile_parser = subparsers.add_parser(
        "compile",
        help="Compile system contract from all prompt outputs"
    )
    compile_parser.add_argument(
        "-a", "--assumptions",
        required=True,
        help="Assumptions ledger (PROMPT 1)"
    )
    compile_parser.add_argument(
        "-l", "--logic",
        required=True,
        help="Logic ledger (PROMPT 2)"
    )
    compile_parser.add_argument(
        "-f", "--failures",
        required=True,
        help="Failures ledger (PROMPT 3)"
    )
    compile_parser.add_argument(
        "-d", "--degradation",
        help="Degradation ledger (PROMPT 4, optional)"
    )
    compile_parser.add_argument(
        "-t", "--telemetry",
        help="Telemetry ledger (PROMPT 5, optional)"
    )
    compile_parser.add_argument(
        "-n", "--name",
        required=True,
        help="System name"
    )
    compile_parser.add_argument(
        "-v", "--version",
        required=True,
        help="Version string (e.g., 1.0.0)"
    )
    compile_parser.add_argument(
        "-p", "--purpose",
        required=True,
        help="System purpose statement"
    )
    compile_parser.add_argument(
        "-w", "--owner",
        required=True,
        help="Owner/team name"
    )
    compile_parser.add_argument(
        "-o", "--output",
        help="Save contract to ledger"
    )
    
    # List command
    list_parser = subparsers.add_parser(
        "list",
        help="List all contracts in ledger"
    )
    list_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Contract ledger file"
    )
    
    # Show command
    show_parser = subparsers.add_parser(
        "show",
        help="Show contract details"
    )
    show_parser.add_argument(
        "id",
        nargs="?",
        help="Contract ID"
    )
    show_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Contract ledger file"
    )
    show_parser.add_argument(
        "-v", "--version",
        help="Get contract by version instead of ID"
    )
    
    # Validate command
    validate_parser = subparsers.add_parser(
        "validate",
        help="Validate contract consistency"
    )
    validate_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Contract ledger file"
    )
    validate_parser.add_argument(
        "-v", "--version",
        help="Validate specific version (default: latest)"
    )
    
    # Export command
    export_parser = subparsers.add_parser(
        "export",
        help="Export contract in various formats"
    )
    export_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Contract ledger file"
    )
    export_parser.add_argument(
        "-f", "--format",
        choices=["json", "spec", "schema", "package", "all"],
        required=True,
        help="Export format"
    )
    export_parser.add_argument(
        "-v", "--version",
        help="Export specific version (default: latest)"
    )
    export_parser.add_argument(
        "-o", "--output",
        help="Output file or directory"
    )
    
    # Diff command
    diff_parser = subparsers.add_parser(
        "diff",
        help="Compare two contract versions"
    )
    diff_parser.add_argument(
        "--old",
        required=True,
        help="Old version"
    )
    diff_parser.add_argument(
        "--new",
        required=True,
        help="New version"
    )
    diff_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Contract ledger file"
    )
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    cli = ContractCli()
    
    if args.command == "compile":
        cli.compile_command(args)
    elif args.command == "list":
        cli.list_command(args)
    elif args.command == "show":
        cli.show_command(args)
    elif args.command == "validate":
        cli.validate_command(args)
    elif args.command == "export":
        cli.export_command(args)
    elif args.command == "diff":
        cli.diff_command(args)


if __name__ == "__main__":
    main()
