import sys
import typer
from rich import print
from rich.panel import Panel
from rich.console import Console
from mayskull import __version__
from mayskull.common.config import config

app = typer.Typer(help="MaySkull AI OS - Unified CLI")
console = Console()

@app.command()
def info():
    """Display system information and configuration."""
    print(Panel(f"[bold blue]MaySkull AI OS[/bold blue] v{__version__}", title="System Info"))
    print(f"Environment: [bold]{config.core.environment}[/bold]")
    print(f"Log Level: {config.core.log_level}")
    print(f"Python: {sys.version.split()[0]}")
    print("\n[green]System Ready[/green]")

@app.command()
def audit():
    """Run system integrity audit."""
    console.rule("[bold red]Starting System Audit[/bold red]")
    
    # Check for core modules
    modules = ["core", "integration", "common"]
    
    import importlib
    
    for mod in modules:
        try:
            importlib.import_module(f"mayskull.{mod}")
            print(f"[green]✓[/green] mayskull.{mod} loaded")
        except ImportError as e:
            print(f"[red]✗[/red] mayskull.{mod} failed: {e}")
            
    try:
        from mayskull.core.reliability import CircuitBreaker
        print(f"[green]✓[/green] Core Reliability (Legacy S_TIER) accessible")
    except ImportError as e:
         print(f"[red]✗[/red] Core Reliability check failed: {e}")

    print("\n[green]Audit Complete[/green]")

def main():
    app()

if __name__ == "__main__":
    main()
