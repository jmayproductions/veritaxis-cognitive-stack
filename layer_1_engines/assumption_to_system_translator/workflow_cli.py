"""
CLI Interface for AST Workflow Orchestrator

Provides production-grade command-line interface for:
- Initializing AST projects
- Running pipeline stages
- Validating artifacts
- Exporting contracts
- Managing workflow state

Design principles:
- Predictable: Same inputs → same outputs
- Scriptable: All commands work in batch mode
- Explicitly staged: Each stage produces artifact
- Fail loudly: Validation errors stop execution
- Robust: Comprehensive error handling & logging
"""

import sys
import json
import argparse
import logging
from pathlib import Path
from typing import Optional

from .workflow import WorkflowOrchestrator, WorkflowMode, WorkflowStage
from .contract_exporter import ContractExporter, JSONSchemaGenerator, PackageSpecGenerator
from .contract_ledger import ContractLedger
from .logging_config import setup_logging, get_logger
from .config import ConfigManager

# Configure logging
logger = get_logger(__name__)



# Exit codes
EXIT_SUCCESS = 0
EXIT_VALIDATION_ERROR = 1
EXIT_MISSING_DEPENDENCY = 2
EXIT_FILE_NOT_FOUND = 3
EXIT_API_ERROR = 4
EXIT_INVALID_INPUT = 5
EXIT_NOT_INITIALIZED = 6


class WorkflowCLI:
    """Command-line interface for AST workflow"""
    
    def __init__(self):
        self.parser = self._build_parser()
    
    def _build_parser(self) -> argparse.ArgumentParser:
        """Build argument parser"""
        parser = argparse.ArgumentParser(
            description="Assumption-to-System Translator (AST) Workflow CLI",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  # Initialize new project
  ast init ./my-system --api-key $ANTHROPIC_API_KEY
  
  # Run full pipeline
  ast run ./my-system --idea idea.txt --system-name "Auth System" --version 1.0.0
  
  # Step-by-step execution
  ast extract-assumptions ./my-system --idea idea.txt
  ast compile-logic ./my-system
  ast map-failures ./my-system
  ast design-degradation ./my-system
  ast define-telemetry ./my-system
  ast compile-contract ./my-system --system-name "Auth" --version 1.0.0
  
  # Validate and export
  ast validate ./my-system --stage contract
  ast export ./my-system --format all
            """
        )
        
        subparsers = parser.add_subparsers(dest="command", help="Available commands")
        
        # init command
        init_parser = subparsers.add_parser(
            "init",
            help="Initialize AST project directory structure"
        )
        init_parser.add_argument("project_dir", help="Project directory path")
        init_parser.add_argument("--api-key", required=True, help="Anthropic API key")
        init_parser.add_argument("--force", action="store_true", help="Reinitialize existing project")
        
        # extract-assumptions command
        extract_parser = subparsers.add_parser(
            "extract-assumptions",
            help="Extract assumptions from messy idea (PROMPT 1)"
        )
        extract_parser.add_argument("project_dir", help="Project directory path")
        extract_parser.add_argument("--idea", required=True, help="Path to idea file or idea string")
        extract_parser.add_argument("--feedback", help="Optional feedback for refinement")
        extract_parser.add_argument("--api-key", help="Anthropic API key (if not in env)")
        
        # compile-logic command
        logic_parser = subparsers.add_parser(
            "compile-logic",
            help="Compile assumptions to executable logic (PROMPT 2)"
        )
        logic_parser.add_argument("project_dir", help="Project directory path")
        logic_parser.add_argument("--assumption-ids", nargs="+", help="Specific assumption IDs to compile")
        logic_parser.add_argument("--api-key", help="Anthropic API key (if not in env)")
        
        # map-failures command
        failures_parser = subparsers.add_parser(
            "map-failures",
            help="Classify failures into taxonomy (PROMPT 3)"
        )
        failures_parser.add_argument("project_dir", help="Project directory path")
        failures_parser.add_argument("--api-key", help="Anthropic API key (if not in env)")
        
        # design-degradation command
        degradation_parser = subparsers.add_parser(
            "design-degradation",
            help="Design degradation strategies (PROMPT 4)"
        )
        degradation_parser.add_argument("project_dir", help="Project directory path")
        degradation_parser.add_argument("--api-key", help="Anthropic API key (if not in env)")
        
        # define-telemetry command
        telemetry_parser = subparsers.add_parser(
            "define-telemetry",
            help="Define telemetry and observability (PROMPT 5)"
        )
        telemetry_parser.add_argument("project_dir", help="Project directory path")
        telemetry_parser.add_argument("--api-key", help="Anthropic API key (if not in env)")
        
        # compile-contract command
        contract_parser = subparsers.add_parser(
            "compile-contract",
            help="Compile system contract with JSON Schema (PROMPT 6)"
        )
        contract_parser.add_argument("project_dir", help="Project directory path")
        contract_parser.add_argument("--system-name", required=True, help="System name")
        contract_parser.add_argument("--version", required=True, help="Semantic version (e.g., 1.0.0)")
        contract_parser.add_argument("--purpose", required=True, help="System purpose")
        contract_parser.add_argument("--owner", required=True, help="System owner/team")
        
        # validate command
        validate_parser = subparsers.add_parser(
            "validate",
            help="Validate artifacts at any stage"
        )
        validate_parser.add_argument("project_dir", help="Project directory path")
        validate_parser.add_argument("--stage", required=True, 
                                    choices=["assumptions", "logic", "failures", "degradation", "telemetry", "contract"],
                                    help="Stage to validate")
        
        # export command
        export_parser = subparsers.add_parser(
            "export",
            help="Export contract to various formats"
        )
        export_parser.add_argument("project_dir", help="Project directory path")
        export_parser.add_argument("--format", required=True,
                                  choices=["json", "spec", "schema", "package", "all"],
                                  help="Export format")
        export_parser.add_argument("--output", required=True, help="Output path")
        export_parser.add_argument("--contract-id", help="Specific contract ID (default: latest)")
        
        # run command (full pipeline)
        run_parser = subparsers.add_parser(
            "run",
            help="Run full AST pipeline (messy idea → contract)"
        )
        run_parser.add_argument("project_dir", help="Project directory path")
        run_parser.add_argument("--idea", required=True, help="Path to idea file or idea string")
        run_parser.add_argument("--system-name", required=True, help="System name")
        run_parser.add_argument("--version", required=True, help="Semantic version")
        run_parser.add_argument("--purpose", required=True, help="System purpose")
        run_parser.add_argument("--owner", required=True, help="System owner/team")
        run_parser.add_argument("--feedback", help="Optional feedback for assumptions")
        run_parser.add_argument("--api-key", help="Anthropic API key (if not in env)")
        run_parser.add_argument("--mode", choices=["interactive", "batch", "strict"],
                              default="batch", help="Execution mode")
        
        # status command
        status_parser = subparsers.add_parser(
            "status",
            help="Show workflow status"
        )
        status_parser.add_argument("project_dir", help="Project directory path")
        
        # reset command
        reset_parser = subparsers.add_parser(
            "reset",
            help="Reset workflow state (keep directory structure)"
        )
        reset_parser.add_argument("project_dir", help="Project directory path")
        reset_parser.add_argument("--confirm", action="store_true", help="Confirm reset")
        
        return parser
    
    def _get_api_key(self, args) -> str:
        """Get API key from args or environment"""
        import os
        
        # Try explicit arg first
        if hasattr(args, 'api_key') and args.api_key:
            logger.debug("Using API key from command-line argument")
            return args.api_key
        
        # Try environment variable
        api_key = os.environ.get('ANTHROPIC_API_KEY')
        if api_key:
            logger.debug("Using API key from environment variable")
            return api_key
        
        # Try config file
        try:
            config_manager = ConfigManager(args.project_dir if hasattr(args, 'project_dir') else None)
            api_key = config_manager.get_api_key()
            logger.debug("Using API key from config file")
            return api_key
        except ValueError:
            pass
        
        logger.error("API key not found")
        print("Error: API key not provided. Use --api-key or set ANTHROPIC_API_KEY environment variable")
        sys.exit(EXIT_INVALID_INPUT)
    
    def _validate_path(self, path_str: str, must_exist: bool = False) -> Path:
        """Validate a file path"""
        try:
            path = Path(path_str)
            if must_exist and not path.exists():
                raise FileNotFoundError(f"Path not found: {path}")
            return path
        except Exception as e:
            logger.error(f"Invalid path '{path_str}': {e}")
            raise
    
    def _validate_version(self, version: str) -> bool:
        """Validate semantic version format"""
        import re
        pattern = r'^(\d+)\.(\d+)\.(\d+)(-[a-zA-Z0-9.]+)?(\+[a-zA-Z0-9.]+)?$'
        return bool(re.match(pattern, version))
    
    def _validate_system_name(self, name: str) -> bool:
        """Validate system name"""
        return bool(name and len(name.strip()) > 0 and len(name) < 256)
    
    def _load_idea(self, idea_input: str) -> str:
        """Load idea from file or return as string"""
        idea_path = Path(idea_input)
        if idea_path.exists() and idea_path.is_file():
            return idea_path.read_text()
        return idea_input
    
    def cmd_init(self, args):
        """Initialize project"""
        try:
            logger.info(f"Initializing AST project at: {args.project_dir}")
            
            orchestrator = WorkflowOrchestrator(
                project_dir=args.project_dir,
                api_key=args.api_key,
                mode=WorkflowMode.BATCH
            )
            
            initialized = orchestrator.initialize_project(force=args.force)
            
            if initialized:
                print(f"✅ Initialized AST project at: {args.project_dir}")
                print("\nDirectory structure created:")
                print("  /inputs         - Raw messy ideas")
                print("  /assumptions    - PROMPT 1 outputs")
                print("  /logic          - PROMPT 2 outputs")
                print("  /failures       - PROMPT 3 outputs")
                print("  /degraded_modes - PROMPT 4 outputs")
                print("  /telemetry      - PROMPT 5 outputs")
                print("  /contracts      - PROMPT 6 outputs")
                print("  /schemas        - JSON schemas")
                print("  /logs           - Execution logs")
                
                logger.info("Project initialization complete")
            else:
                print(f"⚠️  Project already initialized. Use --force to reinitialize.")
                logger.debug("Project already initialized, skipping")
            
            return EXIT_SUCCESS
            
        except Exception as e:
            logger.error(f"Initialization failed: {e}", exc_info=True)
            print(f"❌ Initialization failed: {e}")
            return EXIT_INVALID_INPUT
    
    def cmd_extract_assumptions(self, args):
        """Extract assumptions"""
        try:
            api_key = self._get_api_key(args)
            idea = self._load_idea(args.idea)
            feedback = self._load_idea(args.feedback) if args.feedback else None
            
            orchestrator = WorkflowOrchestrator(
                project_dir=args.project_dir,
                api_key=api_key,
                mode=WorkflowMode.BATCH
            )
            
            print("🔍 Extracting assumptions from idea...")
            ledger_path = orchestrator.extract_assumptions(idea, feedback)
            
            print(f"✅ Assumptions extracted: {ledger_path}")
            return EXIT_SUCCESS
            
        except ValueError as e:
            print(f"❌ Validation error: {e}")
            return EXIT_VALIDATION_ERROR
        except Exception as e:
            print(f"❌ Extraction failed: {e}")
            return EXIT_API_ERROR
    
    def cmd_compile_logic(self, args):
        """Compile logic"""
        try:
            api_key = self._get_api_key(args)
            
            orchestrator = WorkflowOrchestrator(
                project_dir=args.project_dir,
                api_key=api_key,
                mode=WorkflowMode.BATCH
            )
            
            print("⚙️  Compiling assumptions to executable logic...")
            ledger_path = orchestrator.compile_logic(args.assumption_ids)
            
            print(f"✅ Logic compiled: {ledger_path}")
            return EXIT_SUCCESS
            
        except ValueError as e:
            print(f"❌ Validation error: {e}")
            return EXIT_VALIDATION_ERROR
        except Exception as e:
            print(f"❌ Compilation failed: {e}")
            return EXIT_API_ERROR
    
    def cmd_map_failures(self, args):
        """Map failures"""
        try:
            api_key = self._get_api_key(args)
            
            orchestrator = WorkflowOrchestrator(
                project_dir=args.project_dir,
                api_key=api_key,
                mode=WorkflowMode.BATCH
            )
            
            print("🔴 Mapping failures to taxonomy...")
            ledger_path = orchestrator.map_failures()
            
            print(f"✅ Failures mapped: {ledger_path}")
            return EXIT_SUCCESS
            
        except ValueError as e:
            print(f"❌ Validation error: {e}")
            return EXIT_VALIDATION_ERROR
        except Exception as e:
            print(f"❌ Mapping failed: {e}")
            return EXIT_API_ERROR
    
    def cmd_design_degradation(self, args):
        """Design degradation"""
        try:
            api_key = self._get_api_key(args)
            
            orchestrator = WorkflowOrchestrator(
                project_dir=args.project_dir,
                api_key=api_key,
                mode=WorkflowMode.BATCH
            )
            
            print("🔶 Designing degradation strategies...")
            ledger_path = orchestrator.design_degradation()
            
            print(f"✅ Degradation strategies designed: {ledger_path}")
            return EXIT_SUCCESS
            
        except ValueError as e:
            print(f"❌ Validation error: {e}")
            return EXIT_VALIDATION_ERROR
        except Exception as e:
            print(f"❌ Design failed: {e}")
            return EXIT_API_ERROR
    
    def cmd_define_telemetry(self, args):
        """Define telemetry"""
        try:
            api_key = self._get_api_key(args)
            
            orchestrator = WorkflowOrchestrator(
                project_dir=args.project_dir,
                api_key=api_key,
                mode=WorkflowMode.BATCH
            )
            
            print("📊 Defining telemetry and observability...")
            ledger_path = orchestrator.define_telemetry()
            
            print(f"✅ Telemetry defined: {ledger_path}")
            return EXIT_SUCCESS
            
        except ValueError as e:
            print(f"❌ Validation error: {e}")
            return EXIT_VALIDATION_ERROR
        except Exception as e:
            print(f"❌ Definition failed: {e}")
            return EXIT_API_ERROR
    
    def cmd_compile_contract(self, args):
        """Compile contract"""
        try:
            orchestrator = WorkflowOrchestrator(
                project_dir=args.project_dir,
                api_key="dummy",  # Not needed for contract compilation
                mode=WorkflowMode.BATCH
            )
            
            print("📜 Compiling system contract...")
            ledger_path = orchestrator.compile_contract(
                system_name=args.system_name,
                version=args.version,
                purpose=args.purpose,
                owner=args.owner
            )
            
            print(f"✅ Contract compiled: {ledger_path}")
            return EXIT_SUCCESS
            
        except ValueError as e:
            print(f"❌ Validation error: {e}")
            return EXIT_VALIDATION_ERROR
        except Exception as e:
            print(f"❌ Compilation failed: {e}")
            return EXIT_API_ERROR
    
    def cmd_validate(self, args):
        """Validate artifacts"""
        try:
            orchestrator = WorkflowOrchestrator(
                project_dir=args.project_dir,
                api_key="dummy",
                mode=WorkflowMode.BATCH
            )
            
            # Map stage name to enum
            stage_map = {
                "assumptions": WorkflowStage.ASSUMPTIONS,
                "logic": WorkflowStage.LOGIC,
                "failures": WorkflowStage.FAILURES,
                "degradation": WorkflowStage.DEGRADATION,
                "telemetry": WorkflowStage.TELEMETRY,
                "contract": WorkflowStage.CONTRACT
            }
            
            stage = stage_map[args.stage]
            errors = orchestrator.validate_stage(stage)
            
            if not errors:
                print(f"✅ Stage '{args.stage}' validation passed")
                return EXIT_SUCCESS
            else:
                print(f"❌ Stage '{args.stage}' validation failed:")
                for error in errors:
                    print(f"  - {error}")
                return EXIT_VALIDATION_ERROR
                
        except Exception as e:
            print(f"❌ Validation failed: {e}")
            return EXIT_VALIDATION_ERROR
    
    def cmd_export(self, args):
        """Export contract"""
        try:
            # Load contract
            ledger_path = Path(args.project_dir) / "contracts" / "contract_ledger.json"
            if not ledger_path.exists():
                print(f"❌ Contract ledger not found: {ledger_path}")
                return EXIT_FILE_NOT_FOUND
            
            ledger = ContractLedger(str(ledger_path))
            
            if args.contract_id:
                contract = ledger.get_contract(args.contract_id)
            else:
                contract = ledger.get_latest()
            
            if not contract:
                print("❌ No contract found")
                return EXIT_FILE_NOT_FOUND
            
            exporter = ContractExporter()
            output_path = Path(args.output)
            
            print(f"📤 Exporting contract to {args.format} format...")
            
            if args.format == "json":
                exporter.to_json(contract, str(output_path))
                print(f"✅ Exported to: {output_path}")
                
            elif args.format == "spec":
                exporter.to_human_readable(contract, str(output_path))
                print(f"✅ Exported to: {output_path}")
                
            elif args.format == "schema":
                schema_gen = JSONSchemaGenerator()
                schema_gen.generate_schema(contract, str(output_path))
                print(f"✅ JSON Schema exported to: {output_path}")
                
            elif args.format == "package":
                package_gen = PackageSpecGenerator()
                package_gen.generate_spec(contract, str(output_path))
                print(f"✅ Package spec exported to: {output_path}")
                
            elif args.format == "all":
                output_path.mkdir(parents=True, exist_ok=True)
                exporter.export_all(contract, str(output_path))
                print(f"✅ All formats exported to: {output_path}/")
            
            return EXIT_SUCCESS
            
        except Exception as e:
            print(f"❌ Export failed: {e}")
            return EXIT_INVALID_INPUT
    
    def cmd_run(self, args):
        """Run full pipeline"""
        try:
            logger.info(f"Starting full pipeline for project: {args.project_dir}")
            
            api_key = self._get_api_key(args)
            
            # Validate inputs
            if not self._validate_system_name(args.system_name):
                print("❌ Invalid system name (must be non-empty, < 256 chars)")
                return EXIT_INVALID_INPUT
            
            if not self._validate_version(args.version):
                print("❌ Invalid version format. Use semantic versioning (e.g., 1.0.0)")
                return EXIT_INVALID_INPUT
            
            idea = self._load_idea(args.idea)
            feedback = self._load_idea(args.feedback) if args.feedback else None
            
            if not idea or len(idea.strip()) == 0:
                print("❌ Idea cannot be empty")
                return EXIT_INVALID_INPUT
            
            mode_map = {
                "interactive": WorkflowMode.INTERACTIVE,
                "batch": WorkflowMode.BATCH,
                "strict": WorkflowMode.STRICT
            }
            
            orchestrator = WorkflowOrchestrator(
                project_dir=args.project_dir,
                api_key=api_key,
                mode=mode_map[args.mode]
            )
            
            # Initialize if needed
            if not orchestrator.state.state["initialized"]:
                logger.info("Initializing project...")
                print("📁 Initializing project...")
                orchestrator.initialize_project()
            
            logger.info("Running full AST pipeline...")
            print("🚀 Running full AST pipeline...")
            print("=" * 60)
            
            artifacts = orchestrator.run_full_pipeline(
                idea=idea,
                system_name=args.system_name,
                version=args.version,
                purpose=args.purpose,
                owner=args.owner,
                feedback=feedback
            )
            
            print("\n" + "=" * 60)
            print("✅ Pipeline complete!")
            print("\nArtifacts generated:")
            for stage, path in artifacts.items():
                if path:
                    print(f"  {stage:15s} → {path}")
            
            logger.info("Full pipeline completed successfully")
            return EXIT_SUCCESS
            
        except ValueError as e:
            logger.error(f"Validation error: {e}")
            print(f"\n❌ Validation error: {e}")
            return EXIT_VALIDATION_ERROR
        except KeyboardInterrupt:
            logger.warning("Pipeline interrupted by user")
            print("\n⚠️  Pipeline interrupted by user")
            return 130
        except Exception as e:
            logger.error(f"Pipeline failed: {e}", exc_info=True)
            print(f"\n❌ Pipeline failed: {e}")
            return EXIT_API_ERROR
    
    def cmd_status(self, args):
        """Show status"""
        try:
            orchestrator = WorkflowOrchestrator(
                project_dir=args.project_dir,
                api_key="dummy",
                mode=WorkflowMode.BATCH
            )
            
            status = orchestrator.get_status()
            
            print("AST Workflow Status")
            print("=" * 60)
            print(f"Project: {args.project_dir}")
            print(f"Initialized: {status['initialized']}")
            print(f"Mode: {status['mode']}")
            
            if status['created_at']:
                print(f"Created: {status['created_at']}")
            if status['updated_at']:
                print(f"Updated: {status['updated_at']}")
            
            print(f"\nCompleted stages: {len(status['stages_completed'])}/6")
            
            stages = [
                "extract-assumptions",
                "compile-logic",
                "map-failures",
                "design-degradation",
                "define-telemetry",
                "compile-contract"
            ]
            
            for stage in stages:
                completed = "✅" if stage in status['stages_completed'] else "⬜"
                print(f"  {completed} {stage}")
            
            if status['last_stage']:
                print(f"\nLast completed: {status['last_stage']}")
            
            return EXIT_SUCCESS
            
        except Exception as e:
            print(f"❌ Status check failed: {e}")
            return EXIT_INVALID_INPUT
    
    def cmd_reset(self, args):
        """Reset workflow"""
        if not args.confirm:
            print("⚠️  This will reset workflow state (directory structure preserved)")
            print("Use --confirm to proceed")
            return EXIT_INVALID_INPUT
        
        try:
            orchestrator = WorkflowOrchestrator(
                project_dir=args.project_dir,
                api_key="dummy",
                mode=WorkflowMode.BATCH
            )
            
            orchestrator.state.reset()
            print("✅ Workflow state reset")
            return EXIT_SUCCESS
            
        except Exception as e:
            print(f"❌ Reset failed: {e}")
            return EXIT_INVALID_INPUT
    
    def run(self):
        """Run CLI"""
        args = self.parser.parse_args()
        
        if not args.command:
            self.parser.print_help()
            return EXIT_SUCCESS
        
        # Dispatch to command handler
        handler_name = f"cmd_{args.command.replace('-', '_')}"
        handler = getattr(self, handler_name, None)
        
        if handler:
            return handler(args)
        else:
            print(f"❌ Unknown command: {args.command}")
            return EXIT_INVALID_INPUT


def main():
    """Entry point"""
    import os
    
    # Setup logging based on environment
    log_level = os.environ.get("AST_LOG_LEVEL", "INFO")
    setup_logging(level=log_level)
    
    cli = WorkflowCLI()
    exit_code = cli.run()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
