"""
Complete AST Framework Workflow Example
========================================
Demonstrates all six stages:
1. PROMPT 1: Extract assumptions from messy idea
2. PROMPT 2: Compile assumptions to executable logic
3. PROMPT 3: Classify failures into formal taxonomy
4. PROMPT 4: Design degradation strategies (survival postures)
5. PROMPT 5: Design telemetry & early-warning signals
6. PROMPT 6: Freeze into canonical system contract

This is the full end-to-end pipeline that transforms a messy idea
into a failure-first system design with professional degradation behavior,
comprehensive observability, and machine-readable contract.
"""

from extractor import AssumptionExtractor
from ledger import AssumptionLedger
from compiler import LogicCompiler
from logic_ledger import LogicLedger
from classifier import FailureClassifier
from failure_ledger import FailureLedger
from failure_exporter import (
    IncidentResponseGenerator,
    TelemetrySpecGenerator,
    ComplianceDocGenerator
)
from degradation_designer import DegradationDesigner
from degradation_ledger import DegradationLedger
from degradation_exporter import (
    OperationalPlaybook,
    ArchitectureDecisions
)
from telemetry_designer import TelemetryDesigner
from telemetry_ledger import TelemetryLedger
from telemetry_exporter import (
    AlertRulesGenerator,
    DashboardGenerator,
    CoverageReport,
    LoggingSpecification
)
from contract_compiler import ContractCompiler
from contract_ledger import ContractLedger
from contract_exporter import ContractExporter
from pathlib import Path


def example_full_pipeline():
    """Run the complete AST pipeline."""
    
    # ======================================================================
    # STAGE 1: EXTRACT ASSUMPTIONS (PROMPT 1)
    # ======================================================================
    print("\n" + "="*70)
    print("STAGE 1: ASSUMPTION EXTRACTION")
    print("="*70 + "\n")
    
    messy_idea = """
    I want to build an AI-powered code review bot that automatically
    reviews pull requests. It should check for bugs, suggest improvements,
    and automatically approve PRs that meet quality standards.
    
    Users can override the bot's decisions if they disagree. The bot
    should learn from feedback to improve over time. We'll use GPT-4
    for the analysis and deploy on AWS.
    """
    
    extractor = AssumptionExtractor()
    assumptions = extractor.extract(messy_idea)
    
    # Save to ledger
    assumption_ledger = AssumptionLedger()
    assumption_ledger.add_assumptions(assumptions)
    assumption_ledger.save()
    
    print(f"✅ Extracted {len(assumptions)} assumptions")
    print(f"\nCritical assumptions:")
    for a in assumption_ledger.get_critical()[:3]:
        print(f"  - {a.statement}")
    
    # ======================================================================
    # STAGE 2: COMPILE TO EXECUTABLE LOGIC (PROMPT 2)
    # ======================================================================
    print("\n" + "="*70)
    print("STAGE 2: LOGIC COMPILATION")
    print("="*70 + "\n")
    
    compiler = LogicCompiler()
    logic_objects = compiler.compile(assumptions)
    
    # Save to ledger
    logic_ledger = LogicLedger()
    logic_ledger.add_logic_batch(logic_objects)
    logic_ledger.save()
    
    print(f"✅ Compiled {len(logic_objects)} logic objects")
    print(f"\nCritical path (build these first):")
    for logic in logic_ledger.get_critical_path()[:3]:
        print(f"  - {logic.logic_id}: {logic.description}")
    
    # ======================================================================
    # STAGE 3: CLASSIFY FAILURES (PROMPT 3)
    # ======================================================================
    print("\n" + "="*70)
    print("STAGE 3: FAILURE TAXONOMY")
    print("="*70 + "\n")
    
    classifier = FailureClassifier()
    failures = classifier.classify(logic_objects)
    
    # Save to ledger
    failure_ledger = FailureLedger()
    failure_ledger.add_failures_batch(failures)
    failure_ledger.save()
    
    print(f"✅ Classified {len(failures)} failure cases")
    
    # Show unacceptable failures
    unacceptable = failure_ledger.get_unacceptable()
    print(f"\n🚫 Unacceptable Failures: {len(unacceptable)}")
    for failure in unacceptable[:3]:
        print(f"  - {failure.failure_case_id}: {failure.failure_description[:60]}...")
    
    # Show silent failures (detection gaps)
    silent = failure_ledger.get_silent()
    print(f"\n💀 Silent Failures (Detection Gaps): {len(silent)}")
    for failure in silent[:3]:
        print(f"  - {failure.failure_case_id}: {failure.failure_description[:60]}...")
    
    # Risk assessment
    risk = failure_ledger.risk_assessment()
    print(f"\n🔴 High-Risk Zones:")
    for zone in risk['high_risk_zones'][:5]:
        print(f"  - {zone['description']} (Risk Score: {zone['risk_score']:.1f})")
    
    # ======================================================================
    # STAGE 4: GENERATE OPERATIONAL ARTIFACTS
    # ======================================================================
    print("\n" + "="*70)
    print("STAGE 4: OPERATIONAL ARTIFACTS")
    print("="*70 + "\n")
    
    # Generate incident response runbook
    runbook_path = Path("artifacts/incident_response_runbook.md")
    IncidentResponseGenerator.save_runbook(failure_ledger, runbook_path)
    print(f"✅ Generated incident response runbook: {runbook_path}")
    
    # Generate telemetry specification
    telemetry_path = Path("artifacts/telemetry_spec.md")
    TelemetrySpecGenerator.save_telemetry_spec(failure_ledger, telemetry_path)
    print(f"✅ Generated telemetry specification: {telemetry_path}")
    
    # Generate risk report
    risk_path = Path("artifacts/risk_assessment.md")
    ComplianceDocGenerator.save_risk_report(failure_ledger, risk_path)
    print(f"✅ Generated risk assessment report: {risk_path}")
    
    # ======================================================================
    # STAGE 4: DESIGN DEGRADATION STRATEGIES (PROMPT 4)
    # ======================================================================
    print("\n" + "="*70)
    print("STAGE 4: DEGRADATION STRATEGY DESIGN")
    print("="*70 + "\n")
    
    designer = DegradationDesigner()
    strategies = designer.design(failures)
    
    # Save to ledger
    degradation_ledger = DegradationLedger()
    degradation_ledger.add_strategies_batch(strategies)
    degradation_ledger.save()
    
    print(f"✅ Designed {len(strategies)} degradation strategies")
    
    # Show matrix
    matrix = degradation_ledger.degradation_matrix()
    print(f"\n🎯 Fallback Priorities:")
    for priority, count in matrix['by_priority'].items():
        print(f"  - {priority}: {count}")
    
    # Recovery complexity
    complexity = degradation_ledger.recovery_complexity_score()
    print(f"\n🔧 Recovery Complexity: {complexity['level']}")
    print(f"  - Manual Recovery Required: {matrix['manual_recovery_count']}")
    print(f"  - Shutdown Strategies: {matrix['shutdown_count']}")
    
    # ======================================================================
    # STAGE 5: TELEMETRY & EARLY-WARNING DESIGN (PROMPT 5)
    # ======================================================================
    print("\n" + "="*70)
    print("STAGE 5: TELEMETRY & EARLY-WARNING DESIGN")
    print("="*70 + "\n")
    
    # Design telemetry
    telemetry_designer = TelemetryDesigner()
    telemetry_domains = telemetry_designer.design(logic, failures, strategies)
    
    telemetry_ledger = TelemetryLedger()
    telemetry_ledger.add_domains_batch(telemetry_domains)
    telemetry_ledger.save()
    
    print(f"\n✅ {len(telemetry_domains)} telemetry domains designed")
    
    # Analyze coverage
    coverage = telemetry_ledger.coverage_analysis()
    complexity_obs = telemetry_ledger.observability_complexity()
    
    all_failure_ids = [f.failure_case_id for f in failures]
    silent_failures_obs = telemetry_ledger.silent_failures(all_failure_ids)
    
    print(f"\n📊 Observability Coverage:")
    print(f"  - Total Domains: {coverage['total_domains']}")
    print(f"  - Failures Covered: {coverage['failures_covered']}/{len(all_failure_ids)}")
    print(f"  - Coverage Rate: {coverage['failures_covered']/len(all_failure_ids)*100:.1f}%")
    print(f"  - Silent Failures: {len(silent_failures_obs)}")
    
    print(f"\n📈 Observability Points:")
    print(f"  - Total Signals: {coverage['total_signals']}")
    print(f"  - Total Events: {coverage['total_events']}")
    print(f"  - Total Metrics: {coverage['total_metrics']}")
    print(f"  - Signal-to-Noise Ratio: {coverage['avg_signal_to_noise']:.2f}")
    
    print(f"\n🎯 Observability Quality:")
    print(f"  - Complexity Level: {complexity_obs['level']}")
    print(f"  - Critical Logging: {coverage['critical_logging_domains']} domains")
    print(f"  - Long Retention: {coverage['long_retention_domains']} domains")
    print(f"  - High Audit: {coverage['high_audit_domains']} domains")
    
    # ======================================================================
    # STAGE 6: GENERATE ALL OPERATIONAL ARTIFACTS
    # ======================================================================
    print("\n" + "="*70)
    print("STAGE 6: OPERATIONAL ARTIFACTS")
    print("="*70 + "\n")
    
    # Generate degradation artifacts
    playbook_path = Path("artifacts/degradation_playbook.md")
    OperationalPlaybook.save_playbook(degradation_ledger, playbook_path)
    print(f"✅ Generated degradation playbook: {playbook_path}")
    
    adr_path = Path("artifacts/degradation_adr.md")
    ArchitectureDecisions.save_adr(degradation_ledger, adr_path)
    print(f"✅ Generated architecture decision record: {adr_path}")
    
    # Generate observability artifacts
    alert_rules_path = Path("artifacts/alert_rules.md")
    AlertRulesGenerator.save_alert_rules(telemetry_ledger, alert_rules_path)
    print(f"✅ Generated alert rules: {alert_rules_path}")
    
    dashboard_path = Path("artifacts/dashboard_spec.md")
    DashboardGenerator.save_dashboard_spec(telemetry_ledger, dashboard_path)
    print(f"✅ Generated dashboard specification: {dashboard_path}")
    
    coverage_report_path = Path("artifacts/coverage_report.md")
    CoverageReport.save_coverage_report(telemetry_ledger, all_failure_ids, coverage_report_path)
    print(f"✅ Generated coverage report: {coverage_report_path}")
    
    logging_spec_path = Path("artifacts/logging_spec.md")
    LoggingSpecification.save_logging_spec(telemetry_ledger, logging_spec_path)
    print(f"✅ Generated logging specification: {logging_spec_path}")
    
    # ======================================================================
    # STAGE 6: SYSTEM CONTRACT COMPILATION (PROMPT 6)
    # ======================================================================
    print("\n" + "="*70)
    print("STAGE 6: SYSTEM CONTRACT COMPILATION")
    print("="*70 + "\n")
    
    # Compile contract
    contract_compiler = ContractCompiler()
    contract = contract_compiler.compile(
        system_name="AI-Powered Code Review Bot",
        version="1.0.0",
        purpose="Automated code review with quality standards and automatic approval",
        owner="Engineering Team",
        assumptions=assumptions,
        logic=logic_objects,
        failures=failures,
        strategies=strategies,
        domains=telemetry_domains
    )
    
    print(f"\n✅ Contract compiled: {contract.contract_id}")
    
    # Validate contract
    validation = contract.validate_consistency()
    if validation['is_valid']:
        print("✅ Contract validation passed")
    else:
        print("⚠️  Contract has issues:")
        for issue in validation['issues']:
            print(f"  - {issue}")
    
    # Save contract
    contract_ledger = ContractLedger()
    contract_ledger.add_contract(contract)
    contract_ledger.save()
    print(f"\n💾 Saved to ledger: contract_ledger.json")
    
    # Export contract artifacts
    contract_export_path = Path("artifacts/contract_export")
    export_paths = ContractExporter.export_all(contract, contract_export_path)
    
    print(f"\n✅ Contract artifacts exported:")
    for fmt, path in export_paths.items():
        print(f"  - {fmt}: {path}")
    
    # ======================================================================
    # FINAL SUMMARY
    # ======================================================================
    print("\n" + "="*70)
    print("PIPELINE SUMMARY")
    print("="*70 + "\n")
    
    print(f"📊 Stage 1: {len(assumptions)} assumptions extracted")
    print(f"📊 Stage 2: {len(logic_objects)} logic objects compiled")
    print(f"📊 Stage 3: {len(failures)} failures classified")
    print(f"📊 Stage 4: {len(strategies)} degradation strategies designed")
    print(f"📊 Stage 5: {len(telemetry_domains)} telemetry domains designed")
    print(f"📊 Stage 6: 1 system contract frozen")
    
    print(f"\n🎯 Key Metrics:")
    print(f"  - Critical Assumptions: {len(assumption_ledger.get_critical())}")
    print(f"  - Unacceptable Failures: {len(unacceptable)}")
    print(f"  - Silent Failures (Stage 3): {len(silent)}")
    print(f"  - Silent Failures (Stage 5): {len(silent_failures_obs)}")
    print(f"  - Shutdown Required: {matrix['shutdown_count']}")
    print(f"  - Manual Recovery: {matrix['manual_recovery_count']}")
    print(f"  - Recovery Complexity: {complexity['level']}")
    print(f"  - Observability Complexity: {complexity_obs['level']}")
    print(f"  - Coverage Rate: {coverage['failures_covered']/len(all_failure_ids)*100:.1f}%")
    
    print("\n💾 Artifacts Generated:")
    print(f"  - assumptions_ledger.json")
    print(f"  - logic_ledger.json")
    print(f"  - failure_ledger.json")
    print(f"  - degradation_ledger.json")
    print(f"  - telemetry_ledger.json")
    print(f"  - {runbook_path}")
    print(f"  - {telemetry_path}")
    print(f"  - {risk_path}")
    print(f"  - {playbook_path}")
    print(f"  - {adr_path}")
    print(f"  - {alert_rules_path}")
    print(f"  - {dashboard_path}")
    print(f"  - {coverage_report_path}")
    print(f"  - {logging_spec_path}")
    
    print("\n✅ Full AST pipeline complete!")
    print("\nNext Steps:")
    print("1. Review unacceptable failures and decide: fix assumptions or accept risk")
    print("2. Review silent failures from both Stage 3 & Stage 5")
    print("3. Implement degradation feature flags for each strategy")
    print("4. Train operations team on degradation playbook")
    print("5. Implement alert rules in your monitoring system")
    print("6. Build dashboard according to dashboard specification")
    print("7. Implement logging specification in your application")
    print("8. Use incident response runbook for on-call procedures")
    print("9. Share risk report with stakeholders for approval")
    print("10. Conduct chaos engineering tests to validate degradation & observability")


if __name__ == "__main__":
    example_full_pipeline()
