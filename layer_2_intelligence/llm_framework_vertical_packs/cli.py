"""
CLI tool for managing Vertical Intelligence Packs
"""

import argparse
import sys
import json
from pathlib import Path
from typing import Optional
import logging

from .core import VerticalPack, PackRegistry
from .loader import load_pack, list_available_packs
from .examples import (
    create_healthcare_pack,
    create_financial_services_pack,
    create_legal_services_pack
)

logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)


def cmd_list(args: argparse.Namespace) -> int:
    """List all available packs"""
    try:
        packs = list_available_packs(args.registry_path)
        
        if not packs:
            print("[INFO] No packs found")
            return 0
        
        print(f"[INFO] Available Vertical Intelligence Packs ({len(packs)}):\n")
        for pack_id in packs:
            pack = load_pack(pack_id, args.registry_path)
            if pack:
                print(f"  • {pack_id}")
                print(f"    Name: {pack.pack_name}")
                print(f"    SKU: {pack.sku}")
                print(f"    Version: {pack.version}")
                print(f"    Tier: {pack.pricing_tier}")
                print()
        
        return 0
    except Exception as e:
        logger.error(f"[ERROR] Failed to list packs: {e}")
        return 1


def cmd_create(args: argparse.Namespace) -> int:
    """Create example packs"""
    try:
        registry = PackRegistry(args.registry_path)
        
        if args.type == "all" or args.type == "healthcare":
            print("[INFO] Creating healthcare pack...")
            pack = create_healthcare_pack()
            registry.register(pack)
            print(f"[OK] Healthcare pack created: {pack.pack_id}")
        
        if args.type == "all" or args.type == "financial":
            print("[INFO] Creating financial services pack...")
            pack = create_financial_services_pack()
            registry.register(pack)
            print(f"[OK] Financial services pack created: {pack.pack_id}")
        
        if args.type == "all" or args.type == "legal":
            print("[INFO] Creating legal services pack...")
            pack = create_legal_services_pack()
            registry.register(pack)
            print(f"[OK] Legal services pack created: {pack.pack_id}")
        
        return 0
    except Exception as e:
        logger.error(f"[ERROR] Failed to create packs: {e}")
        return 1


def cmd_validate(args: argparse.Namespace) -> int:
    """Validate a pack"""
    try:
        pack = load_pack(args.pack_id, args.registry_path)
        
        if not pack:
            print(f"[ERROR] Pack not found: {args.pack_id}")
            return 1
        
        print(f"[INFO] Validating pack: {args.pack_id}")
        errors = pack.validate()
        
        if errors:
            print(f"[ERROR] Pack validation failed ({len(errors)} errors):")
            for error in errors:
                print(f"  - {error}")
            return 1
        
        print("[OK] Pack validation passed")
        
        # Print summary
        print("\n[INFO] Pack Summary:")
        print(f"  Name: {pack.pack_name}")
        print(f"  SKU: {pack.sku}")
        print(f"  Version: {pack.version}")
        print(f"  Components:")
        print(f"    - Prompts: {len(pack.prompt_library)}")
        print(f"    - Agents: {len(pack.agent_roles)}")
        print(f"    - RAG Schemas: {len(pack.rag_schemas)}")
        print(f"    - Compliance Rules: {len(pack.compliance_rules)}")
        print(f"    - Benchmarks: {len(pack.benchmarks)}")
        
        return 0
    except Exception as e:
        logger.error(f"[ERROR] Validation failed: {e}")
        return 1


def cmd_export(args: argparse.Namespace) -> int:
    """Export a pack to JSON"""
    try:
        pack = load_pack(args.pack_id, args.registry_path)
        
        if not pack:
            print(f"[ERROR] Pack not found: {args.pack_id}")
            return 1
        
        output_path = Path(args.output) if args.output else Path(f"{args.pack_id}.json")
        
        print(f"[INFO] Exporting pack to: {output_path}")
        pack.save(output_path)
        print("[OK] Export complete")
        
        return 0
    except Exception as e:
        logger.error(f"[ERROR] Export failed: {e}")
        return 1


def cmd_info(args: argparse.Namespace) -> int:
    """Display detailed pack information"""
    try:
        pack = load_pack(args.pack_id, args.registry_path)
        
        if not pack:
            print(f"[ERROR] Pack not found: {args.pack_id}")
            return 1
        
        print(f"\n{'='*60}")
        print(f"VERTICAL INTELLIGENCE PACK: {pack.pack_name}")
        print(f"{'='*60}\n")
        
        print(f"Pack ID: {pack.pack_id}")
        print(f"SKU: {pack.sku}")
        print(f"Version: {pack.version}")
        print(f"Pricing Tier: {pack.pricing_tier}")
        print(f"License: {pack.license_type}")
        print(f"\nDescription:")
        print(f"  {pack.description}")
        
        print(f"\nTarget Industries:")
        for industry in pack.target_industries:
            print(f"  • {industry}")
        
        print(f"\nUse Cases:")
        for use_case in pack.use_cases:
            print(f"  • {use_case}")
        
        print(f"\n{'-'*60}")
        print("DOMAIN ONTOLOGY")
        print(f"{'-'*60}")
        print(f"Domain: {pack.ontology.domain_name}")
        print(f"Entities: {len(pack.ontology.entities)}")
        print(f"Relationships: {len(pack.ontology.relationships)}")
        print(f"Taxonomies: {len(pack.ontology.taxonomies)}")
        
        print(f"\n{'-'*60}")
        print("PROMPT LIBRARY")
        print(f"{'-'*60}")
        for prompt_id, prompt in pack.prompt_library.items():
            print(f"\n• {prompt.name} ({prompt_id})")
            print(f"  {prompt.description}")
            print(f"  Variables: {', '.join(prompt.variables)}")
            print(f"  Use Cases: {', '.join(prompt.use_cases)}")
        
        print(f"\n{'-'*60}")
        print("AGENT ROLES")
        print(f"{'-'*60}")
        for role_id, role in pack.agent_roles.items():
            print(f"\n• {role.role_name} ({role_id})")
            print(f"  {role.description}")
            print(f"  Capabilities: {', '.join([c.value for c in role.capabilities])}")
            print(f"  Human Approval: {'Yes' if role.requires_human_approval else 'No'}")
        
        print(f"\n{'-'*60}")
        print("RAG SCHEMAS")
        print(f"{'-'*60}")
        for schema_id, schema in pack.rag_schemas.items():
            print(f"\n• {schema.schema_name} ({schema_id})")
            print(f"  {schema.description}")
            print(f"  Chunk Size: {schema.chunk_size}")
            print(f"  Retrieval: {schema.retrieval_method}")
            print(f"  Top-K: {schema.top_k}")
        
        print(f"\n{'-'*60}")
        print("COMPLIANCE RULES")
        print(f"{'-'*60}")
        for rule_id, rule in pack.compliance_rules.items():
            print(f"\n• {rule.rule_name} ({rule_id})")
            print(f"  {rule.description}")
            print(f"  Level: {rule.level.value.upper()}")
            print(f"  Category: {rule.category}")
            print(f"  Regulations: {', '.join(rule.regulations)}")
        
        print(f"\n{'-'*60}")
        print("EVALUATION BENCHMARKS")
        print(f"{'-'*60}")
        for bench_id, bench in pack.benchmarks.items():
            print(f"\n• {bench.benchmark_name} ({bench_id})")
            print(f"  {bench.description}")
            print(f"  Metrics: {', '.join(bench.metrics)}")
            print(f"  Test Cases: {len(bench.test_cases)}")
        
        print(f"\n{'-'*60}")
        print("REQUIREMENTS")
        print(f"{'-'*60}")
        print(f"Models: {', '.join(pack.required_models)}")
        if pack.required_packages:
            print(f"Packages: {', '.join(pack.required_packages[:5])}")
            if len(pack.required_packages) > 5:
                print(f"  ... and {len(pack.required_packages) - 5} more")
        
        print(f"\n{'='*60}\n")
        
        return 0
    except Exception as e:
        logger.error(f"[ERROR] Failed to display info: {e}")
        return 1


def main() -> int:
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Vertical Intelligence Pack Management CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "--registry-path",
        type=Path,
        default=None,
        help="Path to pack registry (default: ./packs)"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # List command
    list_parser = subparsers.add_parser("list", help="List available packs")
    list_parser.set_defaults(func=cmd_list)
    
    # Create command
    create_parser = subparsers.add_parser("create", help="Create example packs")
    create_parser.add_argument(
        "type",
        choices=["all", "healthcare", "financial", "legal"],
        default="all",
        help="Type of pack to create"
    )
    create_parser.set_defaults(func=cmd_create)
    
    # Validate command
    validate_parser = subparsers.add_parser("validate", help="Validate a pack")
    validate_parser.add_argument("pack_id", help="Pack ID to validate")
    validate_parser.set_defaults(func=cmd_validate)
    
    # Export command
    export_parser = subparsers.add_parser("export", help="Export pack to JSON")
    export_parser.add_argument("pack_id", help="Pack ID to export")
    export_parser.add_argument("-o", "--output", help="Output file path")
    export_parser.set_defaults(func=cmd_export)
    
    # Info command
    info_parser = subparsers.add_parser("info", help="Display pack information")
    info_parser.add_argument("pack_id", help="Pack ID to display")
    info_parser.set_defaults(func=cmd_info)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
