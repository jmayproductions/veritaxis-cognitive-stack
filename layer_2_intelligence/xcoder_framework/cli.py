"""
🖥️ XCODER Command Line Interface
==================================

CLI for the Xcode porting agent.

Usage:
    python -m xcoder port ./source ./output
    python -m xcoder analyze ./source
    python -m xcoder translate ./source --output ./output
"""

import argparse
import sys
from pathlib import Path
from typing import Optional
import json

from .models import (
    PlatformType, LanguageType, UIFramework, PortingConfig, XcodeConfig
)
from .analyzer import SourceAnalyzer, ComplexityEstimator
from .agent import XcoderAgent, PortingOrchestrator, autonomous_port


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser."""
    parser = argparse.ArgumentParser(
        prog="xcoder",
        description="🚀 XCODER - Autonomous Windows to iOS/macOS Porting Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Port a Python project to iOS
  xcoder port ./my_python_app ./ios_output

  # Analyze a project
  xcoder analyze ./my_app

  # Port to macOS with specific settings
  xcoder port ./source ./output --platform macos --ui appkit

  # Use with LLM integration
  xcoder port ./source ./output --llm openai --model gpt-4
        """
    )
    
    parser.add_argument(
        "--version", "-v",
        action="version",
        version="XCODER 1.0.0"
    )
    
    parser.add_argument(
        "--verbose",
        action="store_true",
        default=True,
        help="Enable verbose output"
    )
    
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Suppress output"
    )
    
    # Subcommands
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # PORT command
    port_parser = subparsers.add_parser(
        "port",
        help="Port a Windows project to iOS/macOS"
    )
    port_parser.add_argument(
        "source",
        type=str,
        help="Path to source project"
    )
    port_parser.add_argument(
        "output",
        type=str,
        help="Output path for Xcode project"
    )
    port_parser.add_argument(
        "--name", "-n",
        type=str,
        help="Project name (defaults to source folder name)"
    )
    port_parser.add_argument(
        "--platform", "-p",
        choices=["ios", "macos", "tvos", "watchos", "visionos", "universal"],
        default="ios",
        help="Target platform (default: ios)"
    )
    port_parser.add_argument(
        "--ui",
        choices=["swiftui", "uikit", "appkit"],
        default="swiftui",
        help="UI framework (default: swiftui)"
    )
    port_parser.add_argument(
        "--deployment-target",
        type=str,
        default="17.0",
        help="Minimum deployment target (default: 17.0)"
    )
    port_parser.add_argument(
        "--swift-version",
        type=str,
        default="5.9",
        help="Swift version (default: 5.9)"
    )
    port_parser.add_argument(
        "--bundle-id",
        type=str,
        help="Bundle identifier"
    )
    port_parser.add_argument(
        "--team-id",
        type=str,
        help="Apple Developer Team ID"
    )
    port_parser.add_argument(
        "--no-build",
        action="store_true",
        help="Skip automatic build"
    )
    port_parser.add_argument(
        "--no-fix",
        action="store_true",
        help="Don't automatically fix errors"
    )
    port_parser.add_argument(
        "--llm",
        choices=["none", "openai", "anthropic", "local"],
        default="none",
        help="LLM provider for intelligent translation"
    )
    port_parser.add_argument(
        "--model",
        type=str,
        help="LLM model name"
    )
    port_parser.add_argument(
        "--api-key",
        type=str,
        help="LLM API key (or use environment variable)"
    )
    
    # ANALYZE command
    analyze_parser = subparsers.add_parser(
        "analyze",
        help="Analyze a source project"
    )
    analyze_parser.add_argument(
        "source",
        type=str,
        help="Path to source project"
    )
    analyze_parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON"
    )
    analyze_parser.add_argument(
        "--details",
        action="store_true",
        help="Show detailed analysis"
    )
    
    # TRANSLATE command
    translate_parser = subparsers.add_parser(
        "translate",
        help="Translate code without generating Xcode project"
    )
    translate_parser.add_argument(
        "source",
        type=str,
        help="Source file or directory"
    )
    translate_parser.add_argument(
        "--output", "-o",
        type=str,
        help="Output directory"
    )
    translate_parser.add_argument(
        "--language",
        choices=["swift", "objc"],
        default="swift",
        help="Target language"
    )
    
    # PLAN command
    plan_parser = subparsers.add_parser(
        "plan",
        help="Generate porting plan without executing"
    )
    plan_parser.add_argument(
        "source",
        type=str,
        help="Path to source project"
    )
    plan_parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON"
    )
    
    return parser


def get_llm_func(args) -> Optional[callable]:
    """Get LLM function based on CLI arguments."""
    if args.llm == "none":
        return None
    
    if args.llm == "openai":
        try:
            import os
            api_key = args.api_key or os.environ.get("OPENAI_API_KEY")
            if not api_key:
                print("⚠️  OpenAI API key not provided. Use --api-key or OPENAI_API_KEY env var.")
                return None
            
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            model = args.model or "gpt-4"
            
            def llm_func(prompt: str) -> str:
                response = client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.1,
                )
                return response.choices[0].message.content
            
            return llm_func
            
        except ImportError:
            print("⚠️  OpenAI package not installed. Run: pip install openai")
            return None
    
    if args.llm == "anthropic":
        try:
            import os
            api_key = args.api_key or os.environ.get("ANTHROPIC_API_KEY")
            if not api_key:
                print("⚠️  Anthropic API key not provided.")
                return None
            
            from anthropic import Anthropic
            client = Anthropic(api_key=api_key)
            model = args.model or "claude-3-opus-20240229"
            
            def llm_func(prompt: str) -> str:
                response = client.messages.create(
                    model=model,
                    max_tokens=4096,
                    messages=[{"role": "user", "content": prompt}],
                )
                return response.content[0].text
            
            return llm_func
            
        except ImportError:
            print("⚠️  Anthropic package not installed. Run: pip install anthropic")
            return None
    
    return None


def cmd_port(args):
    """Handle port command."""
    verbose = not args.quiet
    
    # Parse platform
    platform_map = {
        "ios": PlatformType.IOS,
        "macos": PlatformType.MACOS,
        "tvos": PlatformType.TVOS,
        "watchos": PlatformType.WATCHOS,
        "visionos": PlatformType.VISIONOS,
        "universal": PlatformType.UNIVERSAL,
    }
    target_platform = platform_map[args.platform]
    
    # Parse UI framework
    ui_map = {
        "swiftui": UIFramework.SWIFTUI,
        "uikit": UIFramework.UIKIT,
        "appkit": UIFramework.APPKIT,
    }
    target_ui = ui_map[args.ui]
    
    # Create config
    config = PortingConfig(
        target_platform=target_platform,
        target_ui=target_ui,
        deployment_target=args.deployment_target,
        swift_version=args.swift_version,
    )
    
    xcode_config = XcodeConfig(
        project_name=args.name or "",
        bundle_identifier=args.bundle_id or "",
        team_id=args.team_id or "",
    )
    
    # Get LLM function
    llm_func = get_llm_func(args)
    
    # Create agent
    agent = XcoderAgent(
        llm_func=llm_func,
        config=config,
        xcode_config=xcode_config,
        verbose=verbose,
        auto_build=not args.no_build,
        auto_fix=not args.no_fix,
    )
    
    # Run porting
    result = agent.port(
        source_path=Path(args.source),
        output_path=Path(args.output),
        project_name=args.name,
    )
    
    return 0 if result.success else 1


def cmd_analyze(args):
    """Handle analyze command."""
    analyzer = SourceAnalyzer()
    estimator = ComplexityEstimator()
    
    project = analyzer.analyze_project(Path(args.source))
    effort = estimator.estimate_effort(project)
    
    if args.json:
        # Output as JSON
        output = {
            "name": project.name,
            "path": str(project.path),
            "primary_language": project.primary_language.value,
            "languages": [l.value for l in project.languages],
            "ui_framework": project.ui_framework.value if project.ui_framework else None,
            "total_files": project.total_files,
            "total_lines": project.total_lines,
            "complexity": project.estimated_complexity.name,
            "dependencies": len(project.dependencies),
            "entry_points": project.entry_points,
            "estimated_effort": effort,
        }
        print(json.dumps(output, indent=2))
    else:
        # Human-readable output
        print()
        print("=" * 60)
        print(f"📊 PROJECT ANALYSIS: {project.name}")
        print("=" * 60)
        print()
        print(f"📁 Path: {project.path}")
        print(f"📝 Primary Language: {project.primary_language.value}")
        print(f"🎨 UI Framework: {project.ui_framework.value if project.ui_framework else 'None detected'}")
        print(f"📄 Files: {project.total_files}")
        print(f"📏 Lines: {project.total_lines:,}")
        print(f"⚡ Complexity: {project.estimated_complexity.name}")
        print(f"📦 Dependencies: {len(project.dependencies)}")
        print()
        
        print("📊 ESTIMATED PORTING EFFORT:")
        print(f"   Translation: {effort['translation_hours']} hours")
        print(f"   Integration: {effort['integration_hours']} hours")
        print(f"   Testing: {effort['testing_hours']} hours")
        print(f"   TOTAL: {effort['total_hours']} hours (~{effort['total_days']} days)")
        print()
        
        if args.details:
            print("📁 ENTRY POINTS:")
            for ep in project.entry_points:
                print(f"   - {ep}")
            print()
            
            print("📦 DEPENDENCIES:")
            for dep in project.dependencies[:10]:
                print(f"   - {dep.name} {dep.version}")
            if len(project.dependencies) > 10:
                print(f"   ... and {len(project.dependencies) - 10} more")
            print()
            
            print("🔥 MOST COMPLEX FILES:")
            for file_info in effort.get("file_breakdown", [])[:5]:
                print(f"   - {file_info['file']} ({file_info['complexity']}, {file_info['estimated_hours']}h)")
            print()
    
    return 0


def cmd_translate(args):
    """Handle translate command."""
    from .translator import CodeTranslator, SwiftTranslator
    
    source_path = Path(args.source)
    output_path = Path(args.output) if args.output else source_path.parent / "swift_output"
    output_path.mkdir(parents=True, exist_ok=True)
    
    if source_path.is_file():
        # Translate single file
        analyzer = SourceAnalyzer()
        # Simple file analysis
        from .models import CodeUnit
        
        content = source_path.read_text()
        ext = source_path.suffix.lower()
        
        lang_map = {
            ".py": LanguageType.PYTHON,
            ".cs": LanguageType.CSHARP,
            ".cpp": LanguageType.CPP,
            ".c": LanguageType.C,
            ".js": LanguageType.JAVASCRIPT,
            ".ts": LanguageType.TYPESCRIPT,
        }
        
        source_lang = lang_map.get(ext, LanguageType.PYTHON)
        
        unit = CodeUnit(
            name=source_path.name,
            path=source_path,
            language=source_lang,
            content=content,
        )
        
        translator = SwiftTranslator(source_language=source_lang)
        translated = translator.translate(unit)
        
        output_file = output_path / translated.name
        output_file.write_text(translated.content)
        
        print(f"✅ Translated: {source_path} → {output_file}")
        
    else:
        # Translate directory
        analyzer = SourceAnalyzer()
        project = analyzer.analyze_project(source_path)
        
        translator = CodeTranslator(
            source_language=project.primary_language,
            target_language=LanguageType.SWIFT,
        )
        
        for unit in project.code_units:
            translated = translator.translate(unit)
            output_file = output_path / translated.name
            output_file.parent.mkdir(parents=True, exist_ok=True)
            output_file.write_text(translated.content)
            print(f"✅ {unit.path} → {output_file.name}")
        
        print(f"\n✅ Translated {len(project.code_units)} files to {output_path}")
    
    return 0


def cmd_plan(args):
    """Handle plan command."""
    from .agent import PortingPlanner
    
    analyzer = SourceAnalyzer()
    planner = PortingPlanner()
    
    project = analyzer.analyze_project(Path(args.source))
    plan = planner.create_plan(project, PortingConfig())
    
    if args.json:
        output = {
            "source": project.name,
            "target_platform": plan.target_platform.value,
            "target_ui": plan.target_ui.value,
            "steps": [
                {
                    "id": s.id,
                    "name": s.name,
                    "description": s.description,
                    "estimated_minutes": s.estimated_time_minutes,
                }
                for s in plan.steps
            ],
            "total_estimated_minutes": plan.total_estimated_minutes,
            "high_risk_items": plan.high_risk_items,
            "manual_review_items": plan.manual_review_items,
        }
        print(json.dumps(output, indent=2))
    else:
        print()
        print("=" * 60)
        print(f"📋 PORTING PLAN: {project.name}")
        print("=" * 60)
        print()
        print(f"Target: {plan.target_platform.value} with {plan.target_ui.value}")
        print(f"Estimated Time: {plan.total_estimated_minutes} minutes")
        print()
        print("STEPS:")
        for step in plan.steps:
            print(f"  {step.id}. {step.name} ({step.estimated_time_minutes} min)")
            print(f"     {step.description}")
        print()
        
        if plan.high_risk_items:
            print("⚠️  HIGH-RISK ITEMS:")
            for item in plan.high_risk_items:
                print(f"   - {item}")
            print()
    
    return 0


def main():
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # Route to command handler
    handlers = {
        "port": cmd_port,
        "analyze": cmd_analyze,
        "translate": cmd_translate,
        "plan": cmd_plan,
    }
    
    handler = handlers.get(args.command)
    if handler:
        return handler(args)
    
    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
