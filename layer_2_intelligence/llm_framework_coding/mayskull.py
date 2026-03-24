#!/usr/bin/env python3
"""
Mayskull Coding Intelligence CLI
Unified interface for multi-domain coding agents
"""

import asyncio
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from core import AgentDomain, CodingOrchestrator

console = Console()


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """Mayskull Coding Intelligence - Ultimate coding workflow system."""
    pass


@cli.command()
@click.argument("domain", type=click.Choice([d.value for d in AgentDomain]))
@click.argument("description")
@click.option("--output", "-o", type=click.Path(), help="Output directory")
@click.option("--language", "-l", help="Programming language")
@click.option("--framework", "-f", help="Framework/engine")
@click.option("--style", help="Code style guide")
def create(
    domain: str,
    description: str,
    output: Optional[str],
    language: Optional[str],
    framework: Optional[str],
    style: Optional[str],
):
    """Create new code/project from natural language description."""
    console.print(
        Panel.fit(
            f"[bold cyan]Creating {domain} project[/bold cyan]\n\n{description}",
            border_style="cyan",
        )
    )

    async def run():
        orchestrator = CodingOrchestrator()
        await orchestrator.initialize()

        try:
            domain_enum = AgentDomain(domain)
            result = await orchestrator.route_request(description, domain_enum)

            if result.success:
                console.print(f"\n[OK] Project created successfully!", style="bold green")
                if result.output_path:
                    console.print(f"Location: {result.output_path}")
                console.print(f"Files generated: {len(result.files_generated)}")
                for file in result.files_generated:
                    console.print(f"  - {file}", style="dim")
            else:
                console.print("[ERROR] Generation failed", style="bold red")
                for error in result.errors:
                    console.print(f"  - {error}", style="red")

        finally:
            await orchestrator.close()

    asyncio.run(run())


@cli.command()
@click.argument("file_path", type=click.Path(exists=True))
@click.option("--domain", "-d", type=click.Choice([d.value for d in AgentDomain]))
@click.option("--strict", is_flag=True, help="Use strict validation")
def analyze(file_path: str, domain: Optional[str], strict: bool):
    """Analyze code file for issues and improvements."""
    console.print(f"[INFO] Analyzing: {file_path}", style="cyan")

    async def run():
        orchestrator = CodingOrchestrator()
        await orchestrator.initialize()

        try:
            # Infer domain if not specified
            if domain:
                domain_enum = AgentDomain(domain)
            else:
                # TODO: Infer from file extension/content
                domain_enum = AgentDomain.GENERAL_DEV

            agent = await orchestrator.get_or_create_agent(domain_enum)
            result = await agent.analyze_code(Path(file_path))

            # Display results
            console.print(f"\n[INFO] Analysis complete", style="bold cyan")
            console.print(f"Language: {result.language}")
            console.print(f"Status: {'PASS' if result.passed else 'FAIL'}")

            if result.violations:
                console.print(f"\n[WARN] Violations: {len(result.violations)}", style="yellow")
                for v in result.violations[:10]:  # Show first 10
                    console.print(f"  Line {v.get('line', '?')}: {v.get('message', '')}", style="red")

            if result.suggestions:
                console.print(f"\n[INFO] Suggestions: {len(result.suggestions)}", style="cyan")
                for s in result.suggestions[:5]:  # Show first 5
                    console.print(f"  {s.get('message', '')}", style="dim")

        finally:
            await orchestrator.close()

    asyncio.run(run())


@cli.command()
def domains():
    """List available coding domains and their capabilities."""
    table = Table(title="Available Coding Domains", show_header=True, header_style="bold cyan")
    table.add_column("Domain", style="cyan")
    table.add_column("Description", style="white")
    table.add_column("Status", style="green")

    domains_info = [
        (AgentDomain.VST_AUDIO, "JUCE audio plugins, DSP algorithms", "✓ Production"),
        (AgentDomain.UNITY, "Unity game development (C#)", "○ Planned"),
        (AgentDomain.UNREAL, "Unreal Engine (C++, Blueprints)", "○ Planned"),
        (AgentDomain.GODOT, "Godot Engine (GDScript)", "○ Planned"),
        (AgentDomain.GAMEMAKER, "GameMaker Studio (GML)", "○ Planned"),
        (AgentDomain.GENERAL_DEV, "General programming (Python, TS, Rust, etc.)", "○ In Progress"),
        (AgentDomain.WEB_FRONTEND, "React, Vue, Angular, modern web", "○ Planned"),
        (AgentDomain.WEB_BACKEND, "APIs, servers, databases", "○ Planned"),
        (AgentDomain.AUDIOVISUAL, "Shaders, creative coding, Processing", "○ Planned"),
        (AgentDomain.SHADER, "GLSL, HLSL shader programming", "○ Planned"),
        (AgentDomain.EMBEDDED, "IoT, firmware, real-time systems", "○ Planned"),
        (AgentDomain.DATA_SCIENCE, "ML pipelines, data engineering", "○ Planned"),
    ]

    for domain, desc, status in domains_info:
        table.add_row(domain.value, desc, status)

    console.print(table)


@cli.command()
@click.argument("description")
@click.option("--output", "-o", type=click.Path(), help="Output directory")
def workflow(description: str, output: Optional[str]):
    """Execute a complex multi-stage workflow from description."""
    console.print(
        Panel.fit(
            f"[bold cyan]Planning workflow[/bold cyan]\n\n{description}",
            border_style="cyan",
        )
    )

    async def run():
        orchestrator = CodingOrchestrator()
        await orchestrator.initialize()

        try:
            # Create workflow from description
            workflow = await orchestrator.create_workflow_from_description(description)

            console.print(f"\n[INFO] Workflow created: {workflow.name}", style="cyan")
            console.print(f"Tasks: {len(workflow.tasks)}")

            # Execute workflow
            results = await orchestrator.execute_workflow(workflow)

            console.print(f"\n[OK] Workflow complete!", style="bold green")
            console.print(f"Tasks completed: {results['tasks_completed']}")
            console.print(f"Tasks failed: {results['tasks_failed']}")

        except NotImplementedError:
            console.print(
                "[WARN] Workflow planning not yet implemented - coming soon!", style="yellow"
            )
        finally:
            await orchestrator.close()

    asyncio.run(run())


@cli.command()
@click.option("--all", "-a", "all_info", is_flag=True, help="Show all information")
def info(all_info: bool):
    """Display system information and status."""
    console.print(
        Panel.fit(
            "[bold cyan]Mayskull Coding Intelligence[/bold cyan]\n\n"
            "Multi-Domain Modular Agent System\n"
            "Production-grade code generation & analysis",
            border_style="cyan",
        )
    )

    console.print("\n[bold]Core Framework:[/bold]")
    console.print("  ✓ Base agent architecture")
    console.print("  ✓ Multi-agent orchestrator")
    console.print("  ✓ Unified LLM client")
    console.print("  ✓ Workflow engine")

    console.print("\n[bold]Production Ready:[/bold]")
    console.print("  ✓ VST Agent (JUCE audio plugins)")
    console.print("    - Real-time safety validator")
    console.print("    - CMake build generation")
    console.print("    - 380-page knowledge base indexed")

    if all_info:
        console.print("\n[bold]Architecture:[/bold]")
        console.print("  - Deterministic build loops")
        console.print("  - Domain-specific knowledge bases")
        console.print("  - Production-grade code only")
        console.print("  - Cross-domain workflow support")


if __name__ == "__main__":
    cli()
