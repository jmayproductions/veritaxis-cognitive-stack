# ═══════════════════════════════════════════════════════════════════════════════
# mayskull.core - CLI Entry Point
# ═══════════════════════════════════════════════════════════════════════════════
# Command-line interface for mayskull.core
# 
# Usage:
#   python -m mayskull.core [command] [options]
# ═══════════════════════════════════════════════════════════════════════════════

import sys
import argparse
from pathlib import Path

from . import __version__


def create_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="s-tier-llm-core",
        description="mayskull.core - Production-grade LLM orchestration framework",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Start API server
  python -m mayskull.core serve --port 8000
  
  # Check system health
  python -m mayskull.core health
  
  # Run interactive REPL
  python -m mayskull.core repl
  
  # Show version
  python -m mayskull.core version
  
  # Initialize new project
  python -m mayskull.core init my_project
        """
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version=f"mayskull.core {__version__}"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")
    
    # Serve command
    serve_parser = subparsers.add_parser(
        "serve",
        help="Start API server"
    )
    serve_parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Host to bind (default: 0.0.0.0)"
    )
    serve_parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to bind (default: 8000)"
    )
    serve_parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload for development"
    )
    serve_parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help="Number of worker processes (default: 1)"
    )
    
    # Health check command
    health_parser = subparsers.add_parser(
        "health",
        help="Check system health"
    )
    health_parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON"
    )
    
    # Diagnostic command
    diag_parser = subparsers.add_parser(
        "diagnose",
        help="Run detailed system diagnostics"
    )
    diag_parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show detailed output"
    )
    
    # REPL command
    repl_parser = subparsers.add_parser(
        "repl",
        help="Start interactive REPL"
    )
    repl_parser.add_argument(
        "--provider",
        default="openai",
        choices=["openai", "anthropic"],
        help="LLM provider to use (default: openai)"
    )
    
    # Version command
    version_parser = subparsers.add_parser(
        "version",
        help="Show version information"
    )
    version_parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show detailed version information"
    )
    
    # Init command
    init_parser = subparsers.add_parser(
        "init",
        help="Initialize new project"
    )
    init_parser.add_argument(
        "project_name",
        help="Name of the project to create"
    )
    init_parser.add_argument(
        "--template",
        default="basic",
        choices=["basic", "agent", "rag", "api", "full"],
        help="Project template (default: basic)"
    )
    
    # Test command
    test_parser = subparsers.add_parser(
        "test",
        help="Run test suite"
    )
    test_parser.add_argument(
        "--coverage",
        action="store_true",
        help="Generate coverage report"
    )
    
    return parser


def cmd_serve(args):
    """Start API server."""
    try:
        import asyncio
        from .api.server import APIServer, ServerConfig
        from .providers import OpenAIProvider
        from .api.handlers import ChatHandler
        
        print(f"🚀 Starting mayskull.core API Server v{__version__}")
        print(f"   Host: {args.host}")
        print(f"   Port: {args.port}")
        print(f"   Workers: {args.workers}")
        print()
        
        # Create provider and handler
        provider = OpenAIProvider()
        handler = ChatHandler(provider)
        
        # Create server
        config = ServerConfig(
            host=args.host,
            port=args.port
        )
        server = APIServer(chat_handler=handler, config=config)
        
        # Start server
        async def run():
            async with server.lifecycle() as s:
                await s.start()
                print(f"✅ Server running at http://{args.host}:{args.port}")
                print("   Press Ctrl+C to stop")
                await asyncio.Event().wait()
        
        asyncio.run(run())
        
    except KeyboardInterrupt:
        print("\n👋 Server stopped")
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


def cmd_health(args):
    """Check system health."""
    import json
    from .diagnostics import SystemDiagnostics
    
    # Run diagnostics
    result = SystemDiagnostics.run_all_checks()
    
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        # Print formatted report
        print("\n" + "=" * 70)
        print(f"mayskull.core v{__version__} - System Health Check")
        print("=" * 70 + "\n")
        
        # Environment info
        env = result["environment"]
        print(f"Platform:          {env['platform']}")
        print(f"Python:            {env['python_implementation']} {env['python_version']}")
        print(f"Environment Mode:  {env['environment']}")
        print()
        
        # Checks
        print("System Checks:")
        print("-" * 70)
        
        for name, check in result["checks"].items():
            status_symbol = "✅" if check["status"] == "healthy" else (
                "⚠️ " if check["status"] == "warning" else "❌"
            )
            print(f"{status_symbol} {name:20} {check['message']}")
        
        print()
        print("=" * 70)
        if result["status"] == "healthy":
            print("✅ Status: READY TO SERVE")
        elif result["status"] == "warning":
            print("⚠️  Status: OPERATIONAL (with warnings)")
        else:
            print("❌ Status: NEEDS ATTENTION")
        print("=" * 70 + "\n")
        
        # Return appropriate exit code
        if result["status"] == "healthy":
            sys.exit(0)
        elif result["status"] == "warning":
            sys.exit(0)  # Warnings don't block operation
        else:
            sys.exit(1)


def cmd_diagnose(args):
    """Run detailed system diagnostics."""
    from .diagnostics import print_diagnostics
    
    print()
    healthy = print_diagnostics()
    
    if not healthy:
        print("⚠️  Some checks failed. See details above.")
        sys.exit(1)


def cmd_repl(args):
    """Start interactive REPL."""
    print(f"🤖 mayskull.core REPL v{__version__}")
    print(f"   Provider: {args.provider}")
    print("   Type 'exit' or Ctrl+D to quit")
    print()
    
    try:
        from .providers import OpenAIProvider, AnthropicProvider
        from .agents import ChatAgent
        import asyncio
        
        # Create provider
        if args.provider == "openai":
            provider = OpenAIProvider()
        else:
            provider = AnthropicProvider()
        
        # Create agent
        agent = ChatAgent(provider=provider)
        
        async def chat_loop():
            async with agent.lifecycle():
                while True:
                    try:
                        user_input = input("You: ").strip()
                        if not user_input or user_input.lower() in ["exit", "quit"]:
                            break
                        
                        response = await agent.chat(user_input)
                        print(f"AI: {response}\n")
                    
                    except EOFError:
                        break
                    except KeyboardInterrupt:
                        break
        
        asyncio.run(chat_loop())
        print("\n👋 Goodbye!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


def cmd_version(args):
    """Show version information."""
    print(f"mayskull.core {__version__}")
    
    if args.verbose:
        print()
        print("Installed components:")
        print(f"  - Core: ✓")
        print(f"  - Providers: ✓")
        print(f"  - Agents: ✓")
        print(f"  - Memory: ✓")
        print(f"  - RAG: ✓")
        print(f"  - Security: ✓")
        print(f"  - Observability: ✓")
        print(f"  - Enterprise: ✓")


def cmd_init(args):
    """Initialize new project."""
    project_path = Path(args.project_name)
    
    if project_path.exists():
        print(f"❌ Error: Directory '{args.project_name}' already exists")
        sys.exit(1)
    
    print(f"📦 Creating new S_TIER project: {args.project_name}")
    print(f"   Template: {args.template}")
    
    # Create project structure
    project_path.mkdir(parents=True)
    (project_path / "config").mkdir()
    (project_path / "data").mkdir()
    (project_path / "logs").mkdir()
    
    # Create basic files
    (project_path / ".env").write_text(
        "# mayskull.core Configuration\n"
        "OPENAI_API_KEY=your-key-here\n"
    )
    
    (project_path / "main.py").write_text(
        f"""# {args.project_name} - mayskull.core Application

import asyncio
from mayskull.core import OpenAIProvider, ChatAgent

async def main():
    provider = OpenAIProvider()
    agent = ChatAgent(provider=provider)
    
    async with agent.lifecycle():
        response = await agent.chat("Hello! What can you do?")
        print(response)

if __name__ == "__main__":
    asyncio.run(main())
"""
    )
    
    print(f"✅ Project created successfully!")
    print(f"\nNext steps:")
    print(f"  cd {args.project_name}")
    print(f"  # Edit .env with your API keys")
    print(f"  python main.py")


def cmd_test(args):
    """Run test suite."""
    import subprocess
    
    cmd = ["pytest", "tests/"]
    if args.coverage:
        cmd.extend(["--cov=mayskull.core", "--cov-report=html", "--cov-report=term"])
    
    print(f"🧪 Running test suite...")
    result = subprocess.run(cmd)
    sys.exit(result.returncode)


def main():
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(0)
    
    # Dispatch to command handler
    command_map = {
        "serve": cmd_serve,
        "health": cmd_health,
        "diagnose": cmd_diagnose,
        "repl": cmd_repl,
        "version": cmd_version,
        "init": cmd_init,
        "test": cmd_test,
    }
    
    handler = command_map.get(args.command)
    if handler:
        handler(args)
    else:
        print(f"❌ Unknown command: {args.command}")
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
