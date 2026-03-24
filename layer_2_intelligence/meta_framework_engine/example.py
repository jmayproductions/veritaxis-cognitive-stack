"""
Example usage of the Meta Framework.
Demonstrates auditing a system and generating reports.
"""

from pathlib import Path
from meta_framework import SystemAuditor, AuditConfig, ReportExporter
from meta_framework.models import ReadinessLevel


def basic_audit_example():
    """Basic audit with default configuration."""
    print("=" * 60)
    print("EXAMPLE 1: Basic Audit")
    print("=" * 60)
    
    # Configure audit
    config = AuditConfig.default()
    config.verbose = True
    
    # Create auditor
    auditor = SystemAuditor(config)
    
    # Audit current project
    report = auditor.audit_system(".")
    
    # Display results
    print(f"\nOverall Score: {report.overall_score}/100 {report.overall_level.emoji}")
    print(f"Status: {report.overall_level.label}")
    print(f"\nHonest Assessment:")
    print(f"  {report.honest_assessment}")
    
    # Show critical findings
    if report.critical_findings:
        print(f"\n🔴 Critical Issues ({len(report.critical_findings)}):")
        for finding in report.critical_findings[:3]:
            print(f"  - {finding.title}")
            print(f"    {finding.recommendation}")
    
    return report


def strict_audit_example():
    """Audit with strict enterprise-grade standards."""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Strict Enterprise Audit")
    print("=" * 60)
    
    # Use strict configuration
    config = AuditConfig.strict()
    auditor = SystemAuditor(config)
    
    report = auditor.audit_system(".")
    
    print(f"\nStrict Mode Score: {report.overall_score}/100 {report.overall_level.emoji}")
    
    # Show all findings
    for category, score in report.category_scores.items():
        print(f"\n{category.display_name}: {score.score}/100")
        if score.findings:
            for finding in score.findings:
                print(f"  {finding.severity.emoji} {finding.title}")


def generate_reports_example():
    """Generate reports in multiple formats."""
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Generate Multiple Report Formats")
    print("=" * 60)
    
    config = AuditConfig.default()
    auditor = SystemAuditor(config)
    report = auditor.audit_system(".")
    
    # Create exporter
    exporter = ReportExporter(report)
    
    # Generate markdown
    output_dir = Path("./audit_reports")
    output_dir.mkdir(exist_ok=True)
    
    markdown_path = exporter.save_to_file(output_dir, "markdown")
    print(f"✅ Markdown report: {markdown_path}")
    
    html_path = exporter.save_to_file(output_dir, "html")
    print(f"✅ HTML report: {html_path}")
    
    json_path = exporter.save_to_file(output_dir, "json")
    print(f"✅ JSON report: {json_path}")
    
    # Display summary
    print(f"\n{exporter.to_summary()}")


def custom_config_example():
    """Audit with custom configuration."""
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Custom Configuration")
    print("=" * 60)
    
    # Create custom config
    config = AuditConfig.default()
    
    # Adjust weights - prioritize security
    config.category_weights.risk_exposure = 0.40
    config.category_weights.architecture = 0.25
    config.category_weights.failure_handling = 0.25
    config.category_weights.extendability = 0.10
    
    # Adjust thresholds
    config.scoring_thresholds.min_test_coverage = 0.90
    config.scoring_thresholds.max_security_vulnerabilities = 0
    
    # Brutal honesty mode
    config.report_config.honesty_level = "brutal"
    
    auditor = SystemAuditor(config)
    report = auditor.audit_system(".")
    
    print(f"\nSecurity-Focused Score: {report.overall_score}/100")
    print(f"\nBrutal Assessment:")
    print(f"  {report.honest_assessment}")


def next_steps_example():
    """Focus on actionable next steps."""
    print("\n" + "=" * 60)
    print("EXAMPLE 5: Actionable Next Steps")
    print("=" * 60)
    
    config = AuditConfig.default()
    auditor = SystemAuditor(config)
    report = auditor.audit_system(".")
    
    print("\n🎯 Top 5 Priority Actions:\n")
    
    for step in report.get_priority_actions(5):
        print(f"{step.priority}. [{step.category.display_name}] {step.title}")
        print(f"   Effort: {step.effort} | Impact: {step.impact}")
        print(f"   → {step.description}\n")


def ci_integration_example():
    """Example for CI/CD pipeline integration."""
    print("\n" + "=" * 60)
    print("EXAMPLE 6: CI/CD Integration")
    print("=" * 60)
    
    config = AuditConfig.default()
    auditor = SystemAuditor(config)
    report = auditor.audit_system(".")
    
    # CI-friendly output
    print(f"\n::set-output name=score::{report.overall_score}")
    print(f"::set-output name=status::{report.overall_level.value}")
    print(f"::set-output name=ready::{report.is_production_ready}")
    
    # Fail build if not production ready
    if not report.is_production_ready:
        print("\n❌ BUILD FAILED: System is not production ready")
        print(f"\nCritical issues that must be fixed:")
        for finding in report.critical_findings:
            print(f"  - {finding.title}")
        return False
    else:
        print("\n✅ BUILD PASSED: System is production ready")
        return True


def compare_projects_example():
    """Compare multiple projects."""
    print("\n" + "=" * 60)
    print("EXAMPLE 7: Multi-Project Dashboard")
    print("=" * 60)
    
    # In real use, you'd audit multiple projects
    config = AuditConfig.default()
    auditor = SystemAuditor(config)
    
    # Simulate multiple project audits
    projects = ["."]
    reports = []
    
    for project in projects:
        report = auditor.audit_system(project)
        reports.append(report)
    
    # Display dashboard
    print("\nProject Readiness Dashboard:")
    print("-" * 60)
    for report in reports:
        status_icon = report.overall_level.emoji
        print(f"{status_icon} {report.project_name}: {report.overall_score}/100")
        print(f"   Production Ready: {'Yes' if report.is_production_ready else 'No'}")
        print(f"   Critical Issues: {len(report.critical_findings)}")
        print()


def main():
    """Run all examples."""
    print("\n" + "=" * 80)
    print(" META FRAMEWORK - SYSTEM READINESS AUDIT EXAMPLES")
    print("=" * 80)
    
    try:
        # Run examples
        report = basic_audit_example()
        strict_audit_example()
        generate_reports_example()
        custom_config_example()
        next_steps_example()
        ci_integration_example()
        compare_projects_example()
        
        # Final summary
        print("\n" + "=" * 80)
        print(" EXAMPLES COMPLETE")
        print("=" * 80)
        print(f"\nYour project scored: {report.overall_score}/100 {report.overall_level.emoji}")
        print(f"\nTo run your own audit:")
        print(f"  python -m meta_framework audit /path/to/project")
        print(f"\nFor more info:")
        print(f"  python -m meta_framework --help")
        
    except Exception as e:
        print(f"\n[ERROR] Example failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
