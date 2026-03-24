"""
Command-line interface for the Meta Framework.
Audit systems and generate readiness reports.
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

from meta_framework import SystemAuditor, AuditConfig, ReportExporter
from meta_framework.models import ReadinessLevel
from meta_framework.exceptions import (
    ProjectNotFoundError,
    AuditError,
    ConfigurationError,
    handle_audit_error,
)
from meta_framework.logging_config import LogConfig, get_logger

logger = get_logger('cli')


class MetaCLI:
    """CLI for Meta Framework system audits."""
    
    def __init__(self):
        self.auditor: Optional[SystemAuditor] = None
    
    def audit_command(self, args):
        """Run system audit."""
        try:
            # Set up logging
            log_level = 'DEBUG' if args.verbose else 'WARNING' if args.quiet else 'INFO'
            LogConfig.setup(level=log_level)
            
            project_path = Path(args.project).resolve()
            
            if not project_path.exists():
                logger.error(f"Project path does not exist: {project_path}")
                print(f"[ERROR] Project path does not exist: {project_path}")
                sys.exit(1)
            
            # Create config
            if args.strict:
                config = AuditConfig.strict()
            elif args.lenient:
                config = AuditConfig.lenient()
            else:
                config = AuditConfig.default()
            
            config.verbose = args.verbose
            
            if args.output:
                config.output_dir = Path(args.output)
            
            print(f"[INFO] Starting audit of {project_path.name}...")
            print(f"[INFO] Using {args.strict and 'STRICT' or args.lenient and 'LENIENT' or 'DEFAULT'} configuration")
            
            # Run audit
            auditor = SystemAuditor(config)
            report = auditor.audit_system(str(project_path))
            
            # Display summary
            print(f"\n{'='*60}")
            print(f"AUDIT COMPLETE: {report.overall_level.emoji} {report.overall_score}/100")
            print(f"{'='*60}\n")
            
            print(f"📊 Category Breakdown:")
            for category, score in report.category_scores.items():
                print(f"  {score.level.emoji} {category.display_name}: {score.score}/100")
            
            print(f"\n🔍 Findings:")
            print(f"  - Critical Issues: {len(report.critical_findings)}")
            print(f"  - Warnings: {len(report.warning_findings)}")
            
            print(f"\n✅ Readiness:")
            print(f"  - Production Ready: {'Yes' if report.is_production_ready else 'No'}")
            print(f"  - Scale Ready: {'Yes' if report.is_scale_ready else 'No'}")
            
            # Show honest assessment
            if not args.quiet:
                print(f"\n💬 The Honest Assessment:")
                print(f"  {report.honest_assessment}\n")
            
            # Show top next steps
            if not args.quiet and report.next_steps:
                print(f"🎯 Top 3 Next Steps:")
                for i, step in enumerate(report.get_priority_actions(3), 1):
                    print(f"  {i}. {step.title}")
                    print(f"     {step.description}")
                    print(f"     Effort: {step.effort} | Impact: {step.impact}\n")
            
            # Export report
            exporter = ReportExporter(report)
            
            if args.format or args.output:
                format_type = args.format or "markdown"
                output_dir = Path(args.output) if args.output else Path.cwd()
                
                try:
                    saved_path = exporter.save_to_file(output_dir, format_type)
                    print(f"[OK] Report saved to: {saved_path}")
                    logger.info(f"Report saved to {saved_path}")
                except Exception as e:
                    logger.error(f"Failed to save report: {e}")
                    print(f"[WARN] Failed to save report: {e}")
            
            # Exit with appropriate code
            if report.overall_level == ReadinessLevel.RED and args.fail_on_red:
                sys.exit(1)
            
            logger.info(f"Audit completed successfully")
            
        except ProjectNotFoundError as e:
            logger.error(f"Project not found: {e}")
            print(f"[ERROR] {handle_audit_error(e)}")
            sys.exit(1)
        except ConfigurationError as e:
            logger.error(f"Configuration error: {e}")
            print(f"[ERROR] {handle_audit_error(e)}")
            sys.exit(1)
        except AuditError as e:
            logger.error(f"Audit failed: {e}")
            print(f"[ERROR] {handle_audit_error(e)}")
            sys.exit(1)
        except Exception as e:
            logger.critical(f"Unexpected error: {e}", exc_info=True)
            print(f"[ERROR] Unexpected error: {e}")
            if args.verbose:
                import traceback
                traceback.print_exc()
            sys.exit(1)
    
    def check_command(self, args):
        """Quick readiness check."""
        project_path = Path(args.project).resolve()
        
        config = AuditConfig.default()
        config.verbose = False
        
        auditor = SystemAuditor(config)
        report = auditor.audit_system(str(project_path))
        
        exporter = ReportExporter(report)
        print(exporter.to_summary())
        
        if report.is_scale_ready:
            sys.exit(0)
        elif report.is_production_ready:
            sys.exit(0)
        else:
            sys.exit(1)
    
    def report_command(self, args):
        """Generate detailed report from previous audit."""
        print("[INFO] Loading audit report...")
        # This would load a saved audit and regenerate report in different format
        print("[WARN] Not implemented yet")
    
    def compare_command(self, args):
        """Compare two audit reports to show progress."""
        print("[INFO] Comparing audit reports...")
        print("[WARN] Not implemented yet")


def main():
    """Main entry point for CLI."""
    parser = argparse.ArgumentParser(
        description="Meta Framework - System Readiness Audit",
        epilog="Example: meta-audit audit ./my-project --strict --output ./reports"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Audit command
    audit_parser = subparsers.add_parser("audit", help="Run comprehensive system audit")
    audit_parser.add_argument("project", help="Path to project root")
    audit_parser.add_argument("-o", "--output", help="Output directory for reports")
    audit_parser.add_argument("-f", "--format", choices=["markdown", "html", "json"],
                            help="Report format (default: markdown)")
    audit_parser.add_argument("--strict", action="store_true",
                            help="Use strict enterprise-grade thresholds")
    audit_parser.add_argument("--lenient", action="store_true",
                            help="Use lenient thresholds for early-stage projects")
    audit_parser.add_argument("--fail-on-red", action="store_true",
                            help="Exit with error code if status is RED")
    audit_parser.add_argument("-v", "--verbose", action="store_true",
                            help="Verbose output")
    audit_parser.add_argument("-q", "--quiet", action="store_true",
                            help="Minimal output")
    
    # Quick check command
    check_parser = subparsers.add_parser("check", help="Quick readiness check")
    check_parser.add_argument("project", help="Path to project root")
    
    # Report command
    report_parser = subparsers.add_parser("report", help="Generate report from saved audit")
    report_parser.add_argument("audit_file", help="Path to audit JSON file")
    report_parser.add_argument("-f", "--format", choices=["markdown", "html", "json"],
                             help="Report format")
    
    # Compare command
    compare_parser = subparsers.add_parser("compare", help="Compare two audits")
    compare_parser.add_argument("audit1", help="First audit file")
    compare_parser.add_argument("audit2", help="Second audit file")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    cli = MetaCLI()
    
    if args.command == "audit":
        cli.audit_command(args)
    elif args.command == "check":
        cli.check_command(args)
    elif args.command == "report":
        cli.report_command(args)
    elif args.command == "compare":
        cli.compare_command(args)


if __name__ == "__main__":
    main()
