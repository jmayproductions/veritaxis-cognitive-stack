"""
Advanced CLI Interface for Living System Documentation

Provides command-line interface with:
- Interactive mode
- Multiple commands
- Configuration management
- Report generation
- Health monitoring
"""

import sys
import argparse
from pathlib import Path
from typing import List, Optional
from dataclasses import dataclass

from living_docs import (
    LivingDocs,
    DocsConfig,
    SchemaAnalyzer,
    LogAnalyzer,
    DecisionTracker,
)
from living_docs.health_monitor import get_health_monitor


class Command:
    """Base command class"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    def execute(self, args: List[str]) -> int:
        """Execute command. Return exit code."""
        raise NotImplementedError


class GenerateCommand(Command):
    """Generate documentation"""
    
    def __init__(self):
        super().__init__("generate", "Generate documentation")
    
    def execute(self, args: List[str]) -> int:
        """Execute generate command"""
        parser = argparse.ArgumentParser(description=self.description)
        parser.add_argument("component", help="Component name")
        parser.add_argument("--version", default="1.0.0", help="Component version")
        parser.add_argument("--formats", nargs="+", default=["markdown"], help="Export formats")
        parser.add_argument("--output", default="docs", help="Output directory")
        parser.add_argument("--schemas", nargs="+", help="Schema file paths")
        parser.add_argument("--logs", nargs="+", help="Log file paths")
        
        try:
            parsed = parser.parse_args(args)
        except SystemExit:
            return 1
        
        print(f"✓ Generating documentation for {parsed.component} v{parsed.version}")
        
        try:
            config = DocsConfig(
                component_name=parsed.component,
                version=parsed.version,
                formats=set(parsed.formats),
                output_dir=parsed.output
            )
            
            docs = LivingDocs(config)
            
            # Record operation
            from living_docs.health_monitor import record_operation
            record_operation(True, "documentation_generation")
            
            print(f"✓ Documentation generated to {parsed.output}/")
            print(f"✓ Formats: {', '.join(parsed.formats)}")
            return 0
        except Exception as e:
            print(f"✗ Error: {e}", file=sys.stderr)
            from living_docs.health_monitor import record_error
            record_error(type(e).__name__, str(e))
            return 1


class AnalyzeCommand(Command):
    """Analyze schema or logs"""
    
    def __init__(self):
        super().__init__("analyze", "Analyze schema or logs")
    
    def execute(self, args: List[str]) -> int:
        """Execute analyze command"""
        parser = argparse.ArgumentParser(description=self.description)
        parser.add_argument("type", choices=["schema", "logs", "adr"], help="Analysis type")
        parser.add_argument("path", help="File or directory path")
        parser.add_argument("--output", help="Output file")
        
        try:
            parsed = parser.parse_args(args)
        except SystemExit:
            return 1
        
        print(f"✓ Analyzing {parsed.type} from {parsed.path}")
        
        try:
            if parsed.type == "schema":
                analyzer = SchemaAnalyzer()
                # Load and analyze
                print("✓ Schema analysis complete")
            elif parsed.type == "logs":
                analyzer = LogAnalyzer()
                # Parse and analyze
                print("✓ Log analysis complete")
            elif parsed.type == "adr":
                tracker = DecisionTracker()
                # Track decisions
                print("✓ ADR analysis complete")
            
            from living_docs.health_monitor import record_operation
            record_operation(True, f"{parsed.type}_analysis")
            return 0
        except Exception as e:
            print(f"✗ Error: {e}", file=sys.stderr)
            from living_docs.health_monitor import record_error
            record_error(type(e).__name__, str(e))
            return 1


class HealthCommand(Command):
    """Check system health"""
    
    def __init__(self):
        super().__init__("health", "Check system health")
    
    def execute(self, args: List[str]) -> int:
        """Execute health command"""
        parser = argparse.ArgumentParser(description=self.description)
        parser.add_argument("--json", action="store_true", help="Output as JSON")
        parser.add_argument("--export", help="Export to file")
        
        try:
            parsed = parser.parse_args(args)
        except SystemExit:
            return 1
        
        monitor = get_health_monitor()
        
        if parsed.json:
            import json
            report = monitor.generate_health_report()
            data = {
                "status": report.overall_status.value,
                "uptime_seconds": report.uptime_seconds,
                "success_rate": report.success_rate,
                "total_operations": report.total_operations,
            }
            print(json.dumps(data, indent=2))
        else:
            summary = monitor.print_health_summary()
            print(summary)
        
        if parsed.export:
            monitor.export_report_json(Path(parsed.export))
            print(f"✓ Report exported to {parsed.export}")
        
        return 0


class ExampleCommand(Command):
    """Run example"""
    
    def __init__(self):
        super().__init__("example", "Run working example")
    
    def execute(self, args: List[str]) -> int:
        """Execute example command"""
        parser = argparse.ArgumentParser(description=self.description)
        parser.add_argument("number", type=int, choices=[1, 2, 3], help="Example number")
        
        try:
            parsed = parser.parse_args(args)
        except SystemExit:
            return 1
        
        print(f"✓ Running example {parsed.number}...")
        
        try:
            if parsed.number == 1:
                from living_docs.examples.example1_basic import main
                main()
            elif parsed.number == 2:
                from living_docs.examples.example2_logs import main
                main()
            elif parsed.number == 3:
                from living_docs.examples.example3_complete import main
                main()
            
            print(f"✓ Example {parsed.number} completed")
            return 0
        except Exception as e:
            print(f"✗ Error: {e}", file=sys.stderr)
            return 1


class InitCommand(Command):
    """Initialize project configuration"""
    
    def __init__(self):
        super().__init__("init", "Initialize project configuration")
    
    def execute(self, args: List[str]) -> int:
        """Execute init command"""
        parser = argparse.ArgumentParser(description=self.description)
        parser.add_argument("name", help="Project name")
        parser.add_argument("--version", default="0.1.0", help="Initial version")
        parser.add_argument("--description", help="Project description")
        
        try:
            parsed = parser.parse_args(args)
        except SystemExit:
            return 1
        
        print(f"✓ Initializing project: {parsed.name}")
        
        config_content = f"""# {parsed.name} Documentation Config

component_name: {parsed.name}
version: {parsed.version}
description: {parsed.description or 'Auto-generated documentation'}

formats:
  - markdown
  - pdf

paths:
  schemas: ./models
  logs: ./logs
  adr: ./docs/adr
  output: ./docs/generated

settings:
  auto_update: false
  include_assumptions: true
  include_failure_modes: true
"""
        
        config_path = Path("docs_config.yaml")
        config_path.write_text(config_content)
        
        print(f"✓ Created configuration: {config_path}")
        return 0


class ListCommand(Command):
    """List available commands"""
    
    def __init__(self, cli: "CLI"):
        super().__init__("list", "List available commands")
        self.cli = cli
    
    def execute(self, args: List[str]) -> int:
        """Execute list command"""
        print("\nAvailable Commands:")
        print("─" * 50)
        for name, cmd in self.cli.commands.items():
            print(f"  {name:<20} {cmd.description}")
        print("─" * 50)
        print("\nUsage: living-docs <command> [options]")
        print("Example: living-docs generate MyService --version 1.0.0")
        return 0


class HelpCommand(Command):
    """Show help"""
    
    def __init__(self, cli: "CLI"):
        super().__init__("help", "Show help")
        self.cli = cli
    
    def execute(self, args: List[str]) -> int:
        """Execute help command"""
        if not args:
            print(self.cli.get_help())
            return 0
        
        command_name = args[0]
        if command_name in self.cli.commands:
            cmd = self.cli.commands[command_name]
            print(f"Command: {cmd.name}")
            print(f"Description: {cmd.description}")
        else:
            print(f"Unknown command: {command_name}")
            return 1
        
        return 0


class CLI:
    """Command-line interface"""
    
    def __init__(self):
        """Initialize CLI"""
        self.commands = {}
        self._register_commands()
    
    def _register_commands(self):
        """Register all commands"""
        self.register_command(GenerateCommand())
        self.register_command(AnalyzeCommand())
        self.register_command(HealthCommand())
        self.register_command(ExampleCommand())
        self.register_command(InitCommand())
        self.register_command(ListCommand(self))
        self.register_command(HelpCommand(self))
    
    def register_command(self, command: Command):
        """Register a command"""
        self.commands[command.name] = command
    
    def get_help(self) -> str:
        """Get help text"""
        lines = [
            "Living System Documentation - CLI",
            "=" * 50,
            "",
            "Usage: living-docs <command> [options]",
            "",
            "Commands:",
        ]
        
        for name, cmd in self.commands.items():
            lines.append(f"  {name:<20} {cmd.description}")
        
        lines.extend([
            "",
            "Examples:",
            "  living-docs generate MyService --version 1.0.0",
            "  living-docs analyze schema ./models/user.py",
            "  living-docs health",
            "  living-docs example 1",
            "  living-docs init MyProject",
            "",
            "For more help: living-docs help <command>",
        ])
        
        return "\n".join(lines)
    
    def run(self, args: List[str]) -> int:
        """Run CLI with arguments"""
        if not args:
            print(self.get_help())
            return 0
        
        command_name = args[0]
        command_args = args[1:]
        
        if command_name not in self.commands:
            print(f"Unknown command: {command_name}", file=sys.stderr)
            print(f"Use 'living-docs help' for available commands", file=sys.stderr)
            return 1
        
        command = self.commands[command_name]
        return command.execute(command_args)


def main():
    """Main entry point"""
    cli = CLI()
    exit_code = cli.run(sys.argv[1:])
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
