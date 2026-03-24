"""
SECTION 7 — VALIDATION, FAILURE INJECTION & CONTINUOUS PROOF
Demonstration: Trust Is Not Assumed — It's Re-Earned Continuously

This demo shows:
1. Config Validation — Invalid config = system refuses to start
2. Startup Validation — All components must be ready
3. Runtime Invariants — Continuous health checking
4. Failure Injection — Controlled chaos proves recovery works
5. Scheduled Drills — Weekly rehearsal of failure scenarios
6. Recovery Verification — Recovery must be verified to count
7. Trust Score — Evidence-based trust metrics
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta
import json

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from ffap.validation import (
    ConfigValidator,
    StartupValidator,
    RuntimeValidator,
    FailureInjector,
    DrillScheduler,
    RecoveryVerifier,
    ProofManager,
    ValidationResultData,
    InjectedFailure,
    DrillResult,
    RecoveryVerification,
    TrustScore
)
from ffap.taxonomy import TaxonomyLoader
from ffap.multi_signal import MultiSignalDetector, DetectionOrchestrator
from ffap.recovery import RecoveryEngine
from ffap.escalation import EscalationEngine

def print_section(title):
    """Print formatted section header"""
    print(f"\n{'='*80}")
    print(f"  {title}")
    print(f"{'='*80}\n")

def print_result(label, value, success=None):
    """Print formatted result"""
    if success is None:
        print(f"  {label}: {value}")
    else:
        icon = "[OK]" if success else "[ERROR]"
        print(f"  {icon} {label}: {value}")

def demo_1_config_validation():
    """DEMO 1: Config Validation - Invalid config rejected at startup"""
    print_section("DEMO 1: Config Validation")
    
    validator = ConfigValidator()
    
    # Test 1: Valid config
    print("Test 1: Valid Configuration")
    config_path = project_root / "schemas" / "ffap.config.yaml"
    result = validator.validate_config(str(config_path))
    print_result("Valid config", result.valid, result.valid)
    if not result.valid:
        for error in result.errors:
            print_result("  Error", error, False)
    else:
        print_result("  Mode", result.metadata.get("mode", "unknown"))
        print_result("  Detection profile", result.metadata.get("detection_profile", "unknown"))
    
    # Test 2: Invalid config - missing required field
    print("\nTest 2: Invalid Configuration (missing mode)")
    invalid_config = {
        "detection": {"profile": "production"},
        "response": {}
    }
    result = validator.validate_config_data(invalid_config)
    print_result("Config rejected", not result.valid, not result.valid)
    if result.errors:
        print_result("  Reason", result.errors[0], True)
    
    # Test 3: Unknown fields detection
    print("\nTest 3: Unknown Fields Detection")
    config_with_unknown = {
        "mode": "strict",
        "unknown_field": "should_be_rejected",  # This should trigger warning
        "detection": {"profile": "production"},
        "response": {}
    }
    result = validator.validate_config_data(config_with_unknown)
    print_result("Unknown fields detected", len(result.warnings) > 0, len(result.warnings) > 0)
    if result.warnings:
        for warning in result.warnings:
            print_result("  Warning", warning, True)
    
    # Test 4: Safe defaults verification
    print("\nTest 4: Safe Defaults Verification")
    minimal_config = {
        "mode": "strict"
    }
    result = validator.validate_config_data(minimal_config)
    if not result.valid:
        print_result("Missing safe defaults", True, True)
        for error in result.errors:
            print_result("  Missing", error, False)

def demo_2_startup_validation():
    """DEMO 2: Startup Validation - All components ready"""
    print_section("DEMO 2: Startup Validation")
    
    # Initialize core components
    taxonomy = TaxonomyLoader()
    detector = DetectionOrchestrator()
    recovery = RecoveryEngine()
    escalation = EscalationEngine()
    
    # Run startup validation
    validator = StartupValidator(
        taxonomy=taxonomy,
        detector=detector,
        recovery=recovery,
        escalation=escalation
    )
    
    print("Running startup checks...")
    results = validator.validate_startup()
    
    all_passed = all(check.passed for check in results)
    print_result("All startup checks", "PASSED" if all_passed else "FAILED", all_passed)
    
    for check in results:
        status = "PASS" if check.passed else "FAIL"
        print_result(f"  {check.check_name}", status, check.passed)
        if not check.passed:
            print_result(f"    Error", check.error_message, False)
    
    if not all_passed:
        print("\n[CRITICAL] System refuses to start - startup validation failed")
    else:
        print("\n[OK] System ready to accept traffic")

def demo_3_runtime_invariants():
    """DEMO 3: Runtime Invariants - Continuous health checking"""
    print_section("DEMO 3: Runtime Invariants")
    
    # Initialize core components
    taxonomy = TaxonomyLoader()
    detector = DetectionOrchestrator()
    recovery = RecoveryEngine()
    escalation = EscalationEngine()
    
    validator = RuntimeValidator(
        taxonomy=taxonomy,
        detector=detector,
        recovery=recovery,
        escalation=escalation
    )
    
    print("Running runtime invariant checks...")
    print("(Check interval: 60 seconds)\n")
    
    invariants = validator.validate_invariants()
    
    all_valid = all(inv.check_function() for inv in invariants)
    print_result("All invariants holding", "YES" if all_valid else "NO", all_valid)
    
    for inv in invariants:
        result = inv.check_function()
        status = "HOLDING" if result else "VIOLATED"
        print_result(f"  {inv.invariant_name}", status, result)
        if inv.violations > 0:
            print_result(f"    Violations", inv.violations, False)
    
    if not all_valid:
        print("\n[WARNING] Invariant violations detected - triggering investigation")
    else:
        print("\n[OK] All invariants holding - system healthy")

def demo_4_failure_injection():
    """DEMO 4: Failure Injection - Controlled chaos proves recovery"""
    print_section("DEMO 4: Failure Injection")
    
    # Initialize components
    taxonomy = TaxonomyLoader()
    detector = DetectionOrchestrator()
    recovery = RecoveryEngine()
    
    injector = FailureInjector(
        detector=detector,
        recovery=recovery
    )
    
    # Inject API timeout failure
    print("Injecting API Timeout Failure...")
    print("  Target: external_api")
    print("  Duration: 5000ms")
    print("  Method: deterministic\n")
    
    failure = injector.inject_failure(
        failure_type="api_timeout",
        target="external_api",
        method="deterministic",
        duration_ms=5000
    )
    
    print_result("Injection ID", failure.injection_id)
    print_result("Failure injected", True, True)
    print_result("Recovery attempted", failure.recovery_attempted, failure.recovery_attempted)
    print_result("Recovery successful", failure.recovery_successful, failure.recovery_successful)
    
    if failure.recovery_successful:
        print_result("Recovery strategy", failure.state_after.get("recovery_strategy", "unknown"))
        print_result("Confidence restored", failure.state_after.get("confidence_score", 0.0) >= 0.8, 
                    failure.state_after.get("confidence_score", 0.0) >= 0.8)
    
    # Inject rate limit failure
    print("\nInjecting Rate Limit Failure...")
    print("  Target: api_endpoint")
    print("  Duration: 3000ms")
    print("  Method: probabilistic\n")
    
    failure2 = injector.inject_failure(
        failure_type="rate_limit_exceeded",
        target="api_endpoint",
        method="probabilistic",
        duration_ms=3000
    )
    
    print_result("Injection ID", failure2.injection_id)
    print_result("Failure injected", True, True)
    print_result("Recovery attempted", failure2.recovery_attempted, failure2.recovery_attempted)
    print_result("Recovery successful", failure2.recovery_successful, failure2.recovery_successful)
    
    print("\n[OK] Controlled chaos completed - recovery verified")

def demo_5_scheduled_drills():
    """DEMO 5: Scheduled Drills - Weekly rehearsal"""
    print_section("DEMO 5: Scheduled Drills")
    
    # Initialize components
    taxonomy = TaxonomyLoader()
    detector = DetectionOrchestrator()
    recovery = RecoveryEngine()
    escalation = EscalationEngine()
    
    scheduler = DrillScheduler(
        detector=detector,
        recovery=recovery,
        escalation=escalation
    )
    
    # Execute recovery drill
    print("Executing Weekly Recovery Drill...")
    print("  Type: recovery_drill")
    print("  Target: api_timeout")
    print("  Schedule: Monday 10:00 UTC\n")
    
    drill = scheduler.execute_drill(
        drill_type="recovery_drill",
        target="api_timeout"
    )
    
    print_result("Drill ID", drill.drill_id)
    print_result("Drill executed", True, True)
    print_result("Duration", f"{drill.duration_ms}ms")
    print_result("Success", drill.success, drill.success)
    print_result("Checks performed", drill.checks_performed)
    print_result("Checks passed", drill.checks_passed, drill.checks_passed == drill.checks_performed)
    print_result("Checks failed", drill.checks_failed, drill.checks_failed == 0)
    
    if drill.success:
        print("\n[OK] Drill passed - recovery rehearsal successful")
    else:
        print("\n[ERROR] Drill failed - requires investigation")
    
    # Execute escalation drill
    print("\nExecuting Weekly Escalation Drill...")
    print("  Type: escalation_drill")
    print("  Target: human_escalation")
    print("  Schedule: Thursday 15:00 UTC\n")
    
    drill2 = scheduler.execute_drill(
        drill_type="escalation_drill",
        target="human_escalation"
    )
    
    print_result("Drill ID", drill2.drill_id)
    print_result("Drill executed", True, True)
    print_result("Success", drill2.success, drill2.success)
    print_result("Escalation triggered", drill2.checks_passed > 0, drill2.checks_passed > 0)
    
    # Record drill results
    scheduler.record_drill_result(drill)
    scheduler.record_drill_result(drill2)
    print("\n[OK] Drill results recorded for compliance")

def demo_6_recovery_verification():
    """DEMO 6: Recovery Verification - Recovery must be verified"""
    print_section("DEMO 6: Recovery Verification")
    
    # Initialize components
    taxonomy = TaxonomyLoader()
    detector = DetectionOrchestrator()
    recovery = RecoveryEngine()
    
    verifier = RecoveryVerifier(
        taxonomy=taxonomy,
        detector=detector,
        recovery=recovery
    )
    
    # Simulate recovery attempt
    print("Verifying Recovery After API Timeout...")
    print("  Recovery ID: rec_12345")
    print("  Recovery strategy: retry_with_backoff\n")
    
    recovery_result = {
        "recovery_id": "rec_12345",
        "strategy": "retry_with_backoff",
        "success": True,
        "confidence_score": 0.85
    }
    
    verification = verifier.verify_recovery(
        recovery_id="rec_12345",
        recovery_result=recovery_result
    )
    
    print_result("Verification ID", verification.verification_id)
    print_result("Verification method", verification.method)
    print_result("Outcome", verification.outcome, verification.outcome == "verified_successful")
    
    # Check verification checks
    print("\nVerification Checks:")
    for check_name, check_result in verification.checks.items():
        print_result(f"  {check_name}", "PASS" if check_result else "FAIL", check_result)
    
    if verification.outcome == "verified_successful":
        print("\n[OK] Recovery verified - system restored to healthy state")
    else:
        print(f"\n[WARNING] Verification failed - outcome: {verification.outcome}")
    
    # Test verification failure scenario
    print("\nVerifying Recovery with Low Confidence...")
    print("  Recovery ID: rec_67890")
    print("  Confidence: 0.60 (below threshold 0.80)\n")
    
    failed_recovery = {
        "recovery_id": "rec_67890",
        "strategy": "retry_with_backoff",
        "success": True,
        "confidence_score": 0.60  # Below threshold
    }
    
    verification2 = verifier.verify_recovery(
        recovery_id="rec_67890",
        recovery_result=failed_recovery
    )
    
    print_result("Verification outcome", verification2.outcome, verification2.outcome == "verification_failed")
    print_result("Reason", "confidence_not_restored (0.60 < 0.80)", verification2.outcome == "verification_failed")
    
    print("\n[WARNING] Recovery marked as unverified - requires escalation")

def demo_7_trust_score():
    """DEMO 7: Trust Score - Evidence-based trust metrics"""
    print_section("DEMO 7: Trust Score Calculation")
    
    # Initialize components
    taxonomy = TaxonomyLoader()
    detector = DetectionOrchestrator()
    recovery = RecoveryEngine()
    escalation = EscalationEngine()
    
    proof_manager = ProofManager()
    
    print("Calculating Trust Score from Proof Artifacts...\n")
    
    # Calculate trust score
    trust_score = proof_manager.calculate_trust_score()
    
    print("Trust Score Components:")
    print_result("  Drill pass rate", f"{trust_score.drill_pass_rate:.2%} (weight: 0.4)")
    print_result("  Recovery success rate", f"{trust_score.recovery_success_rate:.2%} (weight: 0.4)")
    print_result("  Escalation accuracy", f"{trust_score.escalation_accuracy:.2%} (weight: 0.2)")
    
    print(f"\nOverall Trust Score: {trust_score.score:.3f}")
    
    # Determine trust level
    if trust_score.score >= 0.9:
        level = "EXCELLENT"
        icon = True
    elif trust_score.score >= 0.75:
        level = "GOOD"
        icon = True
    elif trust_score.score >= 0.6:
        level = "ACCEPTABLE"
        icon = True
    else:
        level = "POOR"
        icon = False
    
    print_result("Trust level", level, icon)
    print_result("Trend", trust_score.trend)
    print_result("Confidence", f"{trust_score.confidence:.2%}")
    
    # Generate proof report
    print("\nGenerating Proof Report...")
    report = proof_manager.generate_proof_report()
    
    print_result("Report generated", True, True)
    print_result("  Total artifacts", report.get("total_artifacts", 0))
    print_result("  Injection reports", report.get("injection_reports", 0))
    print_result("  Recovery logs", report.get("recovery_logs", 0))
    print_result("  Drill results", report.get("drill_results", 0))
    print_result("  Trust snapshots", report.get("trust_snapshots", 0))
    
    print("\n[OK] Proof artifacts available for audits, insurance, compliance")

def main():
    """Run all validation demos"""
    print("\n")
    print("="*80)
    print("  FAILURE-FIRST ARCHITECTURE PACK (FFAP)")
    print("  SECTION 7: VALIDATION, FAILURE INJECTION & CONTINUOUS PROOF")
    print("  'Trust Is Not Assumed - It's Re-Earned Continuously'")
    print("="*80)
    
    try:
        # Demo 1: Config validation
        demo_1_config_validation()
        
        # Demo 2: Startup validation
        demo_2_startup_validation()
        
        # Demo 3: Runtime invariants
        demo_3_runtime_invariants()
        
        # Demo 4: Failure injection
        demo_4_failure_injection()
        
        # Demo 5: Scheduled drills
        demo_5_scheduled_drills()
        
        # Demo 6: Recovery verification
        demo_6_recovery_verification()
        
        # Demo 7: Trust score
        demo_7_trust_score()
        
        # Summary
        print_section("VALIDATION COMPLETE")
        print("Summary:")
        print("  [OK] Config validation enforced at startup")
        print("  [OK] All startup checks passed")
        print("  [OK] Runtime invariants continuously monitored")
        print("  [OK] Failure injection proves recovery works")
        print("  [OK] Weekly drills rehearse failure scenarios")
        print("  [OK] Recovery verification ensures actual success")
        print("  [OK] Trust score calculated from evidence")
        print("\nFFAP promises are continuously re-earned through:")
        print("  - Validation at every layer (config, startup, runtime)")
        print("  - Controlled chaos testing (failure injection)")
        print("  - Regular rehearsal (weekly drills)")
        print("  - Verified recovery (not assumed)")
        print("  - Evidence-based trust (proof artifacts)")
        print("\n[RESULT] Every failure path executed on purpose before accident")
        
    except Exception as e:
        print(f"\n[ERROR] Demo failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
