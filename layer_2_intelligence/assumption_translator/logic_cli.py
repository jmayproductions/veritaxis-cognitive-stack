"""
CLI for system logic compilation and management.
Bridges assumptions → executable logic → implementation.
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

from assumption import Assumption
from extractor import AssumptionExtractor
from ledger import AssumptionLedger
from compiler import LogicCompiler
from logic_ledger import LogicLedger
from logic_exporter import LogicExporter, TestGenerator, ArchitectureDocument


class LogicCli:
    """Command-line interface for logic compilation."""
    
    def __init__(self):
        self.compiler = LogicCompiler()
        self.logic_ledger: Optional[LogicLedger] = None
        self.assumption_ledger: Optional[AssumptionLedger] = None
    
    def compile_command(self, args):
        """Compile assumptions into system logic."""
        # Load assumptions
        if args.ledger:
            self.assumption_ledger = AssumptionLedger(Path(args.ledger))
            assumptions = self.assumption_ledger.get_all()
        else:
            print("❌ --ledger required. Provide assumption ledger to compile.")
            return
        
        print(f"\n🔧 Compiling {len(assumptions)} assumptions into system logic...\n")
        
        # Compile
        logic_objects = self.compiler.compile(assumptions)
        
        # Create ledger
        self.logic_ledger = LogicLedger()
        self.logic_ledger.add_logic_batch(logic_objects)
        
        if args.output:
            self.logic_ledger.ledger_path = Path(args.output)
            self.logic_ledger.save()
            print(f"✅ Compiled logic saved to {args.output}")
        
        # Validate quality
        print("\n🔍 Validation Results:\n")
        unimplementable = self.logic_ledger.get_unimplementable()
        low_confidence = self.logic_ledger.get_by_confidence("Low")
        
        print(f"✅ Implementation-Ready: {len(self.logic_ledger.get_implementable())}")
        print(f"⚠️  Low Confidence: {len(low_confidence)}")
        print(f"❌ Unimplementable: {len(unimplementable)}")
        
        if unimplementable:
            print("\n🚨 Unimplementable Logic (requires redesign):")
            for logic in unimplementable:
                print(f"  - {logic.assumption_id}: {logic.implementation_notes}")
        
        # Show summary
        summary = self.logic_ledger.summary()
        print(f"\n📊 Summary:")
        print(f"  Total logic objects: {summary['total_logic_count']}")
        print(f"  Confidence: High={summary['confidence_distribution']['High']}, "
              f"Medium={summary['confidence_distribution']['Medium']}, "
              f"Low={summary['confidence_distribution']['Low']}")
        
        # Show implementation plan
        impl = self.logic_ledger.implementation_status()
        print(f"\n📋 Implementation Plan:")
        print(f"  Phase 1 (Ready): {len(impl['phase_1_ready'])} assumptions")
        print(f"  Phase 2 (Validate): {len(impl['phase_2_validate'])} assumptions")
    
    def list_logic_command(self, args):
        """List compiled logic."""
        if not self.logic_ledger:
            if args.ledger:
                self.logic_ledger = LogicLedger(Path(args.ledger))
            else:
                print("❌ No logic ledger specified.")
                return
        
        logic_objects = self.logic_ledger.get_all()
        
        # Filter
        if args.confidence:
            logic_objects = [l for l in logic_objects if l.confidence_level == args.confidence]
        if args.implementable:
            logic_objects = [l for l in logic_objects if l.implementation_ready]
        if args.unimplementable:
            logic_objects = [l for l in logic_objects if not l.implementation_ready]
        
        print(f"\n📋 System Logic ({len(logic_objects)} objects):\n")
        
        for logic in logic_objects:
            status = "✅" if logic.implementation_ready else "⚠️"
            confidence_icon = {"High": "🟢", "Medium": "🟡", "Low": "🔴"}.get(logic.confidence_level)
            
            print(f"{status} {confidence_icon} [{logic.assumption_id}] {logic.assumption_statement[:60]}...")
            print(f"   Inputs: {', '.join(logic.inputs[:2])}")
            if logic.implementation_notes:
                print(f"   Notes: {logic.implementation_notes}")
            print()
    
    def show_logic_command(self, args):
        """Show detailed logic for an assumption."""
        if not self.logic_ledger:
            if args.ledger:
                self.logic_ledger = LogicLedger(Path(args.ledger))
            else:
                print("❌ No logic ledger specified.")
                return
        
        logic = self.logic_ledger.get_logic(args.id)
        if not logic:
            print(f"❌ Logic {args.id} not found.")
            return
        
        print("\n" + logic.to_yaml_like())
    
    def export_command(self, args):
        """Export logic in specified format."""
        if not self.logic_ledger:
            if args.ledger:
                self.logic_ledger = LogicLedger(Path(args.ledger))
            else:
                print("❌ No logic ledger specified.")
                return
        
        logic_objects = self.logic_ledger.get_all()
        
        if args.format == "json":
            content = LogicExporter.to_json(logic_objects)
            ext = "json"
        elif args.format == "yaml":
            content = LogicExporter.to_yaml_structure(logic_objects)
            ext = "yaml"
        elif args.format == "pseudocode":
            content = LogicExporter.to_pseudocode(logic_objects)
            ext = "pseudo"
        elif args.format == "csv":
            content = LogicExporter.to_csv(logic_objects)
            ext = "csv"
        elif args.format == "all":
            if not args.output:
                args.output = "logic_export"
            paths = LogicExporter.export_ledger(self.logic_ledger, Path(args.output))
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
    
    def tests_command(self, args):
        """Generate test files."""
        if not self.logic_ledger:
            if args.ledger:
                self.logic_ledger = LogicLedger(Path(args.ledger))
            else:
                print("❌ No logic ledger specified.")
                return
        
        logic_objects = self.logic_ledger.get_all()
        
        if args.type == "python":
            content = TestGenerator.generate_python_tests(logic_objects)
            ext = ".py"
            filename = args.output or "test_compiled_logic.py"
        elif args.type == "matrix":
            content = TestGenerator.generate_test_matrix(logic_objects)
            ext = ".md"
            filename = args.output or "test_matrix.md"
        else:
            print(f"❌ Unknown test type: {args.type}")
            return
        
        Path(filename).write_text(content)
        print(f"✅ Test file generated: {filename}")
    
    def architecture_command(self, args):
        """Generate architecture specification."""
        if not self.logic_ledger:
            if args.ledger:
                self.logic_ledger = LogicLedger(Path(args.ledger))
            else:
                print("❌ No logic ledger specified.")
                return
        
        output_path = Path(args.output or "architecture.md")
        ArchitectureDocument.save_architecture_spec(self.logic_ledger, output_path)
        print(f"✅ Architecture specification saved to {output_path}")
    
    def critical_path_command(self, args):
        """Show critical path (what to build first)."""
        if not self.logic_ledger:
            if args.ledger:
                self.logic_ledger = LogicLedger(Path(args.ledger))
            else:
                print("❌ No logic ledger specified.")
                return
        
        critical = self.logic_ledger.get_critical_path()
        
        print(f"\n🎯 Critical Path ({len(critical)} assumptions):\n")
        for i, logic in enumerate(critical, 1):
            print(f"{i}. [{logic.assumption_id}] {logic.assumption_statement}")
            print(f"   Inputs: {', '.join(logic.inputs[:2])}")
            print(f"   Outputs: {', '.join(logic.outputs[:2])}")
            print()


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="System Logic Compiler - Convert assumptions to executable logic",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Compile command
    compile_parser = subparsers.add_parser(
        "compile",
        help="Compile assumptions into system logic"
    )
    compile_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Assumption ledger file path"
    )
    compile_parser.add_argument(
        "-o", "--output",
        help="Save compiled logic to file"
    )
    
    # List command
    list_parser = subparsers.add_parser(
        "list",
        help="List compiled logic"
    )
    list_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Logic ledger file path"
    )
    list_parser.add_argument(
        "-c", "--confidence",
        choices=["High", "Medium", "Low"],
        help="Filter by confidence"
    )
    list_parser.add_argument(
        "--implementable",
        action="store_true",
        help="Show only implementable logic"
    )
    list_parser.add_argument(
        "--unimplementable",
        action="store_true",
        help="Show only unimplementable logic"
    )
    
    # Show command
    show_parser = subparsers.add_parser(
        "show",
        help="Show detailed logic"
    )
    show_parser.add_argument(
        "id",
        help="Assumption ID"
    )
    show_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Logic ledger file path"
    )
    
    # Export command
    export_parser = subparsers.add_parser(
        "export",
        help="Export logic"
    )
    export_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Logic ledger file path"
    )
    export_parser.add_argument(
        "-f", "--format",
        choices=["json", "yaml", "pseudocode", "csv", "all"],
        required=True,
        help="Export format"
    )
    export_parser.add_argument(
        "-o", "--output",
        help="Output file or directory"
    )
    
    # Tests command
    tests_parser = subparsers.add_parser(
        "tests",
        help="Generate test files"
    )
    tests_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Logic ledger file path"
    )
    tests_parser.add_argument(
        "-t", "--type",
        choices=["python", "matrix"],
        required=True,
        help="Test type"
    )
    tests_parser.add_argument(
        "-o", "--output",
        help="Output file"
    )
    
    # Architecture command
    arch_parser = subparsers.add_parser(
        "architecture",
        help="Generate architecture specification"
    )
    arch_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Logic ledger file path"
    )
    arch_parser.add_argument(
        "-o", "--output",
        help="Output file"
    )
    
    # Critical path command
    critical_parser = subparsers.add_parser(
        "critical-path",
        help="Show critical path (what to build first)"
    )
    critical_parser.add_argument(
        "-l", "--ledger",
        required=True,
        help="Logic ledger file path"
    )
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    cli = LogicCli()
    
    if args.command == "compile":
        cli.compile_command(args)
    elif args.command == "list":
        cli.list_logic_command(args)
    elif args.command == "show":
        cli.show_logic_command(args)
    elif args.command == "export":
        cli.export_command(args)
    elif args.command == "tests":
        cli.tests_command(args)
    elif args.command == "architecture":
        cli.architecture_command(args)
    elif args.command == "critical-path":
        cli.critical_path_command(args)


if __name__ == "__main__":
    main()
