"""CLI interface for VST Agent."""

import asyncio
from pathlib import Path
from typing import Optional

import click
from rich.console import Console

from .core import VSTAgent, VSTAgentConfig

console = Console()


@click.group()
@click.version_option(version="1.0.0-alpha")
def main() -> None:
    """VST Agent - God-tier JUCE plugin development assistant."""
    pass


@main.command()
@click.argument("description")
@click.option("--name", "-n", required=True, help="Plugin name (CamelCase)")
@click.option(
    "--type",
    "-t",
    "plugin_type",
    type=click.Choice(["effect", "synth", "analyzer"]),
    default="effect",
    help="Plugin type",
)
@click.option("--output", "-o", type=click.Path(), help="Output directory")
@click.option("--config", "-c", type=click.Path(exists=True), help="Config file path")
def generate(
    description: str,
    name: str,
    plugin_type: str,
    output: Optional[str],
    config: Optional[str],
) -> None:
    """Generate a complete JUCE plugin from description."""
    console.print("[INFO] Starting plugin generation...", style="bold cyan")

    # Load config
    if config:
        agent_config = VSTAgentConfig.from_yaml(Path(config))
    else:
        agent_config = VSTAgentConfig()

    # Override output dir if specified
    if output:
        agent_config.output_dir = Path(output)

    # Run generation
    agent = VSTAgent(agent_config)

    async def run_generation() -> None:
        try:
            project_path = await agent.generate_plugin(
                description=description,
                plugin_name=name,
                plugin_type=plugin_type,
            )
            console.print(f"[OK] Plugin generated: {project_path}", style="bold green")
        except Exception as e:
            console.print(f"[ERROR] Generation failed: {e}", style="bold red")
        finally:
            await agent.close()

    asyncio.run(run_generation())


@main.command()
@click.argument("file_path", type=click.Path(exists=True))
@click.option("--config", "-c", type=click.Path(exists=True), help="Config file path")
def analyze(file_path: str, config: Optional[str]) -> None:
    """Analyze JUCE plugin code for issues."""
    console.print(f"[INFO] Analyzing: {file_path}", style="bold cyan")

    # Load config
    if config:
        agent_config = VSTAgentConfig.from_yaml(Path(config))
    else:
        agent_config = VSTAgentConfig()

    agent = VSTAgent(agent_config)

    async def run_analysis() -> None:
        try:
            results = await agent.analyze_code(Path(file_path))
            console.print(results, style="yellow")
        except Exception as e:
            console.print(f"[ERROR] Analysis failed: {e}", style="bold red")
        finally:
            await agent.close()

    asyncio.run(run_analysis())


@main.command()
@click.argument("file_path", type=click.Path(exists=True))
def validate(file_path: str) -> None:
    """Validate code for real-time safety violations."""
    from validators import RealtimeSafetyValidator

    console.print(f"[INFO] Validating real-time safety: {file_path}", style="bold cyan")

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    validator = RealtimeSafetyValidator()
    violations = validator.validate_file(file_path, content)

    report = validator.generate_report()
    console.print(report)

    if violations:
        exit(1)


@main.command()
@click.option("--output", "-o", type=click.Path(), default="vst_agent_config.yaml")
def init_config(output: str) -> None:
    """Create a default configuration file."""
    config = VSTAgentConfig()
    config_path = Path(output)

    config.to_yaml(config_path)
    console.print(f"[OK] Configuration created: {config_path}", style="bold green")


if __name__ == "__main__":
    main()
