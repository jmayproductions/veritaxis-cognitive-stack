"""
Blender Agent Headless Runner
==============================

Standalone script to run Blender Agent commands from command line or MaySkull.

Usage:
    python runner.py --command scene.create_scene --params '{"name": "MyScene"}'
    python runner.py --batch commands.json --output results.json
    python runner.py --interactive
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, Any, List

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from blender_agent.core.agent import BlenderAgent
from blender_agent.core.protocol import CommandProtocol, CommandEnvelope


class HeadlessRunner:
    """
    Headless command runner for Blender Agent.
    
    Provides CLI interface and batch processing capabilities
    for integration with MaySkull and other automation systems.
    """
    
    def __init__(self, blender_path: str = None, work_dir: str = None):
        self.agent = BlenderAgent(
            blender_path=blender_path,
            work_dir=work_dir or "./blender_work"
        )
        self.protocol = CommandProtocol()
        self._initialized = False
    
    def initialize(self) -> bool:
        """Initialize the agent and verify Blender installation."""
        try:
            result = self.agent.initialize()
            self._initialized = result.success
            if not self._initialized:
                print(f"ERROR: Agent initialization failed: {result.error}")
            return self._initialized
        except Exception as e:
            print(f"ERROR: {e}")
            return False
    
    def execute_command(self, command_str: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a single command.
        
        Args:
            command_str: Module.command format (e.g., "scene.create_scene")
            params: Command parameters
        
        Returns:
            Execution result dictionary
        """
        if not self._initialized:
            if not self.initialize():
                return {"success": False, "error": "Agent not initialized"}
        
        # Parse module.command
        if '.' in command_str:
            module_name, command_name = command_str.split('.', 1)
        else:
            return {"success": False, "error": f"Invalid command format: {command_str}"}
        
        # Create command envelope
        envelope = CommandEnvelope(
            command=command_name,
            module=module_name,
            params=params
        )
        
        # Validate
        validation = self.protocol.validate_command(envelope)
        if not validation["valid"]:
            return {"success": False, "error": f"Validation failed: {validation['errors']}"}
        
        # Execute
        result = self.agent.execute(envelope)
        
        return {
            "success": result.success,
            "result": result.result,
            "error": result.error,
            "duration": result.duration,
            "artifacts": result.artifacts
        }
    
    def execute_batch(self, commands: List[Dict]) -> List[Dict]:
        """
        Execute multiple commands in sequence.
        
        Args:
            commands: List of {"command": "...", "params": {...}}
        
        Returns:
            List of results
        """
        results = []
        
        for i, cmd in enumerate(commands):
            command_str = cmd.get("command", "")
            params = cmd.get("params", {})
            
            print(f"Executing [{i+1}/{len(commands)}]: {command_str}")
            result = self.execute_command(command_str, params)
            results.append(result)
            
            if not result["success"] and cmd.get("stop_on_error", False):
                print(f"Stopping batch due to error: {result['error']}")
                break
        
        return results
    
    def run_interactive(self):
        """Run interactive REPL mode."""
        print("Blender Agent Interactive Mode")
        print("Enter commands in format: module.command {json_params}")
        print("Type 'help', 'list', or 'exit'\n")
        
        if not self._initialized:
            if not self.initialize():
                return
        
        while True:
            try:
                line = input(">>> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nExiting...")
                break
            
            if not line:
                continue
            
            if line == "exit":
                break
            elif line == "help":
                self._print_help()
            elif line == "list":
                self._list_commands()
            else:
                self._execute_interactive(line)
    
    def _execute_interactive(self, line: str):
        """Execute a line from interactive mode."""
        parts = line.split(maxsplit=1)
        command_str = parts[0]
        
        params = {}
        if len(parts) > 1:
            try:
                params = json.loads(parts[1])
            except json.JSONDecodeError as e:
                print(f"Invalid JSON: {e}")
                return
        
        result = self.execute_command(command_str, params)
        
        if result["success"]:
            print(f"✓ Success: {json.dumps(result['result'], indent=2)}")
        else:
            print(f"✗ Error: {result['error']}")
    
    def _print_help(self):
        """Print help text."""
        print("""
Blender Agent Commands:

  <module>.<command> {params}   Execute a command
  list                          List all available commands
  help                          Show this help
  exit                          Exit interactive mode

Examples:
  scene.create_scene {"name": "MyScene"}
  scene.create_primitive {"type": "CUBE", "name": "MyCube"}
  render.render_frame {"output_path": "frame.png"}
""")
    
    def _list_commands(self):
        """List all available commands."""
        print("\nAvailable Commands:\n")
        
        for category, commands in self.protocol.COMMAND_SCHEMAS.items():
            print(f"[{category}]")
            for cmd_name, schema in commands.items():
                desc = schema.get("description", "")[:50]
                print(f"  {cmd_name}: {desc}")
            print()
    
    def shutdown(self):
        """Shutdown the agent."""
        self.agent.shutdown()


def main():
    parser = argparse.ArgumentParser(
        description="Blender Agent Headless Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python runner.py --command scene.create_scene --params '{"name": "Test"}'
  python runner.py --batch commands.json --output results.json
  python runner.py --interactive
  python runner.py --list-commands
        """
    )
    
    parser.add_argument(
        "--blender", "-b",
        help="Path to Blender executable"
    )
    parser.add_argument(
        "--work-dir", "-w",
        help="Working directory for outputs"
    )
    parser.add_argument(
        "--command", "-c",
        help="Single command to execute (module.command format)"
    )
    parser.add_argument(
        "--params", "-p",
        default="{}",
        help="JSON parameters for the command"
    )
    parser.add_argument(
        "--batch",
        help="Path to JSON file with batch commands"
    )
    parser.add_argument(
        "--output", "-o",
        help="Output file for results"
    )
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Run in interactive REPL mode"
    )
    parser.add_argument(
        "--list-commands",
        action="store_true",
        help="List all available commands"
    )
    
    args = parser.parse_args()
    
    runner = HeadlessRunner(
        blender_path=args.blender,
        work_dir=args.work_dir
    )
    
    try:
        if args.list_commands:
            runner._list_commands()
            return
        
        if args.interactive:
            runner.run_interactive()
            return
        
        if args.command:
            # Single command execution
            params = json.loads(args.params)
            result = runner.execute_command(args.command, params)
            
            output = json.dumps(result, indent=2)
            
            if args.output:
                with open(args.output, 'w') as f:
                    f.write(output)
                print(f"Result written to: {args.output}")
            else:
                print(output)
            
            sys.exit(0 if result["success"] else 1)
        
        if args.batch:
            # Batch execution
            with open(args.batch, 'r') as f:
                commands = json.load(f)
            
            results = runner.execute_batch(commands)
            
            output = json.dumps(results, indent=2)
            
            if args.output:
                with open(args.output, 'w') as f:
                    f.write(output)
                print(f"Results written to: {args.output}")
            else:
                print(output)
            
            # Exit with error if any command failed
            if any(not r["success"] for r in results):
                sys.exit(1)
            return
        
        # No command specified - show help
        parser.print_help()
    
    finally:
        runner.shutdown()


if __name__ == "__main__":
    main()
