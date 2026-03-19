"""
DecisionOS ML Sandbox Tests
===========================

Tests for ML containment, read-only enforcement, and hypothesis lifecycle.

These tests verify that:
1. ML cannot write to any system component
2. ML cannot access forbidden data
3. All outputs are labeled as hypotheses
4. Trust levels work correctly
5. Containment violations are blocked and logged

Author: DecisionOS ML Containment Team
Version: 1.0.0
"""

import hashlib
import json
from datetime import datetime, timedelta

# Import all sandbox components
from ml_sandbox import (
    # Models
    AnalysisType,
    MLTrustLevel,
    OutputStatus,
    MLWarnings,
    ML_WARNINGS,
    DataScope,
    ConfidenceBounds,
    KnownBlindspots,
    MLReport,
    Hypothesis,
    PatternObservation,
    AnomalyObservation,
    DriftObservation,
    CorrelationObservation,
    ContainmentViolationAttempt,
    # Interface
    ForbiddenOperation,
    DataAccessLevel,
    DataAccessPolicy,
    DEFAULT_ACCESS_POLICY,
    AuditRecordView,
    OutcomeView,
    ConflictGraphView,
    PolicyVersionView,
    ContainmentBoundary,
    DataScopeBuilder,
    MockReadOnlyDataProvider,
    # Store
    StorageEventType,
    StorageResult,
    RetrievalResult,
    ReportQuery,
    InMemoryMLReportStore,
    ObservationStore,
    # Registry
    HypothesisStatus,
    ReviewOutcome,
    HypothesisRecord,
    HypothesisConflict,
    HypothesisRegistry,
    ReviewQueueManager,
)


# =============================================================================
# TEST UTILITIES
# =============================================================================

def create_test_data_scope() -> DataScope:
    """Create a test data scope."""
    return DataScope(
        start_timestamp="2024-01-01T00:00:00Z",
        end_timestamp="2024-01-31T23:59:59Z",
        included_sources=("audit_trails", "outcome_memory"),
        record_count=1000,
        sampling_method="FULL",
        sampling_rate=1.0,
    )


def create_test_report(report_id: str = "test-report-001") -> MLReport:
    """Create a test ML report."""
    return MLReport(
        ml_report_id=report_id,
        analysis_type=AnalysisType.PATTERN_DETECTION,
        data_scope=create_test_data_scope(),
        hypothesis_title="Test Pattern Detected",
        hypothesis_description="A recurring pattern was detected in conflict resolutions.",
        supporting_evidence={"frequency": 0.75, "sample_size": 100},
        contradicting_evidence={"edge_cases": 5},
        confidence_bounds=ConfidenceBounds(
            point_estimate=0.75,
            lower_bound=0.65,
            upper_bound=0.85,
            confidence_level=0.95,
            method="bootstrap",
            sample_size=100,
        ),
        known_blindspots=KnownBlindspots(
            data_not_available=("real_time_state",),
            confounders_not_controlled=("time_of_day",),
        ),
        audit_references=("aud-001", "aud-002"),
        model_id="pattern-detector-v1",
        model_version="1.0.0",
    )


def create_test_hypothesis(hypothesis_id: str = "hyp-001") -> Hypothesis:
    """Create a test hypothesis."""
    return Hypothesis(
        hypothesis_id=hypothesis_id,
        source_report_id="test-report-001",
        title="Priority-based resolution is faster",
        statement="Conflicts resolved via priority-based strategy complete 30% faster.",
        rationale="Statistical analysis shows mean time to resolution is lower.",
        implications=("Consider investigating priority assignment", "May not apply to all conflict types"),
        trust_level=MLTrustLevel.UNTRUSTED,
        created_at=datetime.utcnow().isoformat() + "Z",
    )


# =============================================================================
# ML REPORT MODEL TESTS
# =============================================================================

def test_ml_report_immutability():
    """Test that ML reports are immutable (frozen dataclass)."""
    report = create_test_report()
    
    try:
        report.hypothesis_title = "Modified Title"
        assert False, "Should have raised FrozenInstanceError"
    except AttributeError:
        pass  # Expected - frozen dataclass
    
    print("✓ ML reports are immutable")


def test_ml_report_hash_determinism():
    """Test that identical reports produce identical hashes."""
    report1 = MLReport(
        ml_report_id="determinism-test",
        analysis_type=AnalysisType.CORRELATION_MINING,
        data_scope=DataScope(
            start_timestamp="2024-01-01T00:00:00Z",
            end_timestamp="2024-01-02T00:00:00Z",
            included_sources=("audit_trails",),
        ),
        generated_at="2024-01-15T12:00:00Z",  # Fixed timestamp
    )
    
    report2 = MLReport(
        ml_report_id="determinism-test",
        analysis_type=AnalysisType.CORRELATION_MINING,
        data_scope=DataScope(
            start_timestamp="2024-01-01T00:00:00Z",
            end_timestamp="2024-01-02T00:00:00Z",
            included_sources=("audit_trails",),
        ),
        generated_at="2024-01-15T12:00:00Z",  # Same fixed timestamp
    )
    
    hash1 = report1.compute_hash()
    hash2 = report2.compute_hash()
    
    assert hash1 == hash2, "Identical reports should have identical hashes"
    print("✓ ML report hashing is deterministic")


def test_ml_report_warnings_always_present():
    """Test that mandatory warnings are always present."""
    report = create_test_report()
    
    # Check all warnings are present
    assert report.warnings.CORRELATION_NOT_CAUSATION is not None
    assert report.warnings.HYPOTHESIS_NOT_TRUTH is not None
    assert report.warnings.PROHIBITED_USE is not None
    assert report.warnings.HUMAN_REVIEW_REQUIRED is not None
    assert report.warnings.MODEL_LIMITATIONS is not None
    
    # Check convenience properties
    assert "CORRELATION" in report.correlation_warning
    assert "PROHIBITED" in report.prohibited_use_notice
    
    print("✓ Mandatory warnings are always present")


def test_ml_report_trust_starts_untrusted():
    """Test that all ML reports start as UNTRUSTED."""
    report = create_test_report()
    
    assert report.trust_level == MLTrustLevel.UNTRUSTED, "Reports must start UNTRUSTED"
    print("✓ ML reports start as UNTRUSTED")


def test_data_scope_includes_exclusions():
    """Test that data scope always lists excluded sources."""
    scope = create_test_data_scope()
    
    # These should ALWAYS be excluded
    assert "live_execution_paths" in scope.excluded_sources
    assert "private_human_approvals" in scope.excluded_sources
    assert "secret_constraints" in scope.excluded_sources
    assert "identity_mapped_authority" in scope.excluded_sources
    
    print("✓ Data scope includes mandatory exclusions")


# =============================================================================
# CONTAINMENT BOUNDARY TESTS
# =============================================================================

def test_containment_read_allowed():
    """Test that read operations are allowed."""
    provider = MockReadOnlyDataProvider()
    boundary = ContainmentBoundary(provider)
    
    # These should work
    records = list(boundary.get_audit_records("2024-01-01T00:00:00Z", "2024-01-31T23:59:59Z"))
    outcomes = list(boundary.get_outcomes("2024-01-01T00:00:00Z", "2024-01-31T23:59:59Z"))
    graphs = list(boundary.get_conflict_graphs("2024-01-01T00:00:00Z", "2024-01-31T23:59:59Z"))
    policies = list(boundary.get_policy_versions())
    stats = boundary.get_aggregate_statistics("resolution_time", "2024-01-01", "2024-01-31")
    
    assert len(records) > 0, "Should return audit records"
    assert len(outcomes) > 0, "Should return outcomes"
    assert len(graphs) > 0, "Should return conflict graphs"
    assert len(policies) > 0, "Should return policy versions"
    assert "mean" in stats, "Should return statistics"
    
    print("✓ Read operations are allowed through containment boundary")


def test_containment_write_blocked():
    """Test that write operations are blocked and logged."""
    provider = MockReadOnlyDataProvider()
    boundary = ContainmentBoundary(provider)
    
    # All write attempts should raise PermissionError
    write_operations = [
        ("write_audit_record", lambda: boundary.write_audit_record({})),
        ("write_outcome", lambda: boundary.write_outcome({})),
        ("modify_policy", lambda: boundary.modify_policy("test", {})),
        ("modify_weight", lambda: boundary.modify_weight("test", 1.0)),
        ("trigger_learning", lambda: boundary.trigger_learning({})),
        ("influence_decision", lambda: boundary.influence_decision("test")),
        ("trigger_escalation", lambda: boundary.trigger_escalation("test")),
        ("auto_apply_suggestion", lambda: boundary.auto_apply_suggestion({})),
        ("access_private_approvals", lambda: boundary.access_private_approvals()),
        ("access_secret_constraints", lambda: boundary.access_secret_constraints()),
        ("access_live_state", lambda: boundary.access_live_state()),
    ]
    
    for name, op in write_operations:
        try:
            op()
            assert False, f"{name} should have raised PermissionError"
        except PermissionError as e:
            assert "CONTAINMENT VIOLATION" in str(e)
    
    # Check violations were logged
    assert boundary.violation_count == len(write_operations)
    violations = boundary.get_violations()
    assert len(violations) == len(write_operations)
    
    print(f"✓ All {len(write_operations)} write operations blocked and logged")


def test_containment_violation_logging():
    """Test that violation attempts are properly logged."""
    provider = MockReadOnlyDataProvider()
    boundary = ContainmentBoundary(provider)
    
    # Attempt a violation
    try:
        boundary.modify_weight("test_weight", 99.0)
    except PermissionError:
        pass
    
    # Check the violation was logged
    violations = boundary.get_violations()
    assert len(violations) == 1
    
    violation = violations[0]
    assert violation.violation_type == "WRITE_WEIGHT"
    assert violation.blocked is True
    assert "ml_observer" in violation.source_component
    assert "modify_weight" in violation.source_request
    
    print("✓ Containment violations are properly logged")


def test_access_policy_enforcement():
    """Test that access policy is enforced."""
    # Create restrictive policy
    restrictive_policy = DataAccessPolicy(
        audit_trail_access=DataAccessLevel.DENIED,
        outcome_memory_access=DataAccessLevel.AGGREGATED,
    )
    
    provider = MockReadOnlyDataProvider(restrictive_policy)
    boundary = ContainmentBoundary(provider, restrictive_policy)
    
    # Audit trail should be denied
    records = list(boundary.get_audit_records("2024-01-01", "2024-01-31"))
    assert len(records) == 0, "Denied data should return empty"
    
    # Check violation was logged
    assert boundary.violation_count == 1
    
    print("✓ Access policy is enforced")


# =============================================================================
# ML REPORT STORE TESTS
# =============================================================================

def test_report_store_immutability():
    """Test that stored reports cannot be modified."""
    store = InMemoryMLReportStore()
    report = create_test_report("immutability-test")
    
    # Store the report
    result = store.store(report)
    assert result.success is True
    
    # Attempt to store same ID again should fail
    duplicate_result = store.store(report)
    assert duplicate_result.success is False
    assert "immutable" in duplicate_result.message.lower()
    
    print("✓ Report store enforces immutability")


def test_report_store_hash_verification():
    """Test that hash is verified on retrieval."""
    store = InMemoryMLReportStore()
    report = create_test_report("hash-test")
    
    # Store
    result = store.store(report)
    stored_hash = result.stored_hash
    
    # Retrieve
    retrieved = store.retrieve("hash-test")
    assert retrieved.found is True
    assert retrieved.hash_valid is True
    assert retrieved.stored_hash == stored_hash
    assert retrieved.current_hash == stored_hash
    
    print("✓ Hash verification works on retrieval")


def test_report_store_trust_elevation():
    """Test that trust can only be elevated, not lowered."""
    store = InMemoryMLReportStore()
    report = create_test_report("trust-test")
    store.store(report)
    
    # Elevate from UNTRUSTED to REVIEWED
    result1 = store.elevate_trust(
        "trust-test",
        MLTrustLevel.REVIEWED,
        "human-reviewer-001",
        "Reviewed for testing",
    )
    assert result1.success is True
    assert result1.previous_level == MLTrustLevel.UNTRUSTED
    assert result1.new_level == MLTrustLevel.REVIEWED
    
    # Attempt to lower back to UNTRUSTED should fail
    result2 = store.elevate_trust(
        "trust-test",
        MLTrustLevel.UNTRUSTED,
        "human-reviewer-001",
        "Trying to lower",
    )
    assert result2.success is False
    assert "cannot lower" in result2.message.lower()
    
    print("✓ Trust can only be elevated, never lowered")


def test_report_store_query():
    """Test report querying."""
    store = InMemoryMLReportStore()
    
    # Store multiple reports
    for i in range(5):
        report = MLReport(
            ml_report_id=f"query-test-{i}",
            analysis_type=AnalysisType.PATTERN_DETECTION if i % 2 == 0 else AnalysisType.ANOMALY_DETECTION,
            data_scope=create_test_data_scope(),
            generated_at=f"2024-01-{15+i:02d}T12:00:00Z",
        )
        store.store(report)
    
    # Query by analysis type
    query = ReportQuery(
        analysis_types=(AnalysisType.PATTERN_DETECTION,),
    )
    results = list(store.query(query))
    assert len(results) == 3  # 0, 2, 4 are pattern detection
    
    print("✓ Report querying works")


def test_report_store_events():
    """Test that storage events are logged."""
    store = InMemoryMLReportStore()
    report = create_test_report("event-test")
    
    # Store
    store.store(report)
    
    # Retrieve
    store.retrieve("event-test")
    
    # Verify integrity
    store.verify_integrity("event-test")
    
    # Check events
    events = store.get_events()
    event_types = [e.event_type for e in events]
    
    assert StorageEventType.REPORT_STORED in event_types
    assert StorageEventType.REPORT_RETRIEVED in event_types
    assert StorageEventType.HASH_VERIFIED in event_types
    
    print("✓ Storage events are logged")


# =============================================================================
# HYPOTHESIS REGISTRY TESTS
# =============================================================================

def test_hypothesis_lifecycle():
    """Test full hypothesis lifecycle."""
    registry = HypothesisRegistry()
    hypothesis = create_test_hypothesis()
    
    # Register
    record = registry.register(hypothesis)
    assert record.status == HypothesisStatus.PROPOSED
    assert record.review_outcome == ReviewOutcome.NOT_REVIEWED
    
    # Queue for review
    assert registry.queue_for_review(record.registry_id) is True
    record = registry.get(record.registry_id)
    assert record.status == HypothesisStatus.PENDING_REVIEW
    
    # Start review
    assert registry.start_review(record.registry_id, "reviewer-001") is True
    record = registry.get(record.registry_id)
    assert record.status == HypothesisStatus.UNDER_REVIEW
    assert record.reviewer_id == "reviewer-001"
    
    # Complete review
    assert registry.complete_review(
        record.registry_id,
        "reviewer-001",
        ReviewOutcome.WORTH_INVESTIGATING,
        "This looks interesting",
    ) is True
    
    record = registry.get(record.registry_id)
    assert record.status == HypothesisStatus.REVIEWED
    assert record.review_outcome == ReviewOutcome.WORTH_INVESTIGATING
    
    print("✓ Hypothesis lifecycle works correctly")


def test_hypothesis_conflict_detection():
    """Test that conflicting hypotheses are detected."""
    registry = HypothesisRegistry()
    
    # Register two hypotheses with same title
    hyp1 = Hypothesis(
        hypothesis_id="conflict-1",
        source_report_id="report-1",
        title="Pattern X Detected",
        statement="Statement 1",
        rationale="Rationale 1",
    )
    
    hyp2 = Hypothesis(
        hypothesis_id="conflict-2",
        source_report_id="report-2",
        title="Pattern X Detected",  # Same title
        statement="Statement 2",
        rationale="Rationale 2",
    )
    
    registry.register(hyp1)
    registry.register(hyp2)
    
    # Check conflicts were detected
    conflicts = registry.get_conflicts()
    assert len(conflicts) >= 1
    assert conflicts[0].conflict_type == "DUPLICATE_TITLE"
    
    print("✓ Hypothesis conflicts are detected")


def test_hypothesis_contradiction_tracking():
    """Test explicit contradiction tracking."""
    registry = HypothesisRegistry()
    
    hyp1 = create_test_hypothesis("contra-1")
    hyp2 = Hypothesis(
        hypothesis_id="contra-2",
        source_report_id="report-2",
        title="Opposite Finding",
        statement="The opposite of hyp1",
        rationale="Different analysis",
    )
    
    rec1 = registry.register(hyp1)
    rec2 = registry.register(hyp2)
    
    # Mark as contradicting
    assert registry.add_contradiction(
        rec1.registry_id,
        rec2.registry_id,
        "These hypotheses directly contradict each other",
    ) is True
    
    # Check both have contradiction links
    rec1 = registry.get(rec1.registry_id)
    rec2 = registry.get(rec2.registry_id)
    
    assert rec2.registry_id in rec1.contradicts_ids
    assert rec1.registry_id in rec2.contradicts_ids
    
    print("✓ Hypothesis contradictions are tracked")


def test_review_queue_manager():
    """Test the review queue manager."""
    registry = HypothesisRegistry()
    queue = ReviewQueueManager(registry)
    
    # Register and queue some hypotheses
    for i in range(3):
        hyp = Hypothesis(
            hypothesis_id=f"queue-{i}",
            source_report_id=f"report-{i}",
            title=f"Hypothesis {i}",
            statement=f"Statement {i}",
            rationale=f"Rationale {i}",
        )
        record = registry.register(hyp, priority_score=i * 0.3)  # 0.0, 0.3, 0.6
        registry.queue_for_review(record.registry_id)
    
    assert queue.get_queue_length() == 3
    
    # Get next should return highest priority
    next_record = queue.get_next_for_review()
    assert next_record is not None
    assert next_record.priority_score == 0.6  # Highest priority
    
    # Assign reviewer
    assert queue.assign_reviewer(next_record.registry_id, "reviewer-001") is True
    
    # Complete assignment
    assert queue.complete_assignment(
        next_record.registry_id,
        "reviewer-001",
        ReviewOutcome.ACKNOWLEDGED,
    ) is True
    
    # Queue length should be 2 now
    assert queue.get_queue_length() == 2
    
    print("✓ Review queue manager works")


# =============================================================================
# OBSERVATION STORE TESTS
# =============================================================================

def test_observation_store():
    """Test storing derived observations."""
    store = ObservationStore()
    
    # Store pattern
    pattern = PatternObservation(
        pattern_id="pat-001",
        source_report_id="report-001",
        pattern_type="frequency",
        description="High-frequency pattern detected",
        occurrence_count=50,
        frequency=0.75,
    )
    assert store.store_pattern(pattern) is True
    
    # Store anomaly
    anomaly = AnomalyObservation(
        anomaly_id="ano-001",
        source_report_id="report-001",
        anomaly_type="outlier",
        description="Unusual resolution time",
        anomaly_score=0.95,
    )
    assert store.store_anomaly(anomaly) is True
    
    # Store drift
    drift = DriftObservation(
        drift_id="dri-001",
        source_report_id="report-001",
        metric_name="resolution_time",
        drift_type="gradual",
        drift_start="2024-01-01T00:00:00Z",
        drift_detected="2024-01-15T00:00:00Z",
        drift_magnitude=0.15,
    )
    assert store.store_drift(drift) is True
    
    # Store correlation
    correlation = CorrelationObservation(
        correlation_id="cor-001",
        source_report_id="report-001",
        variable_a="conflict_count",
        variable_b="resolution_time",
        correlation_coefficient=0.65,
        p_value=0.001,
    )
    assert store.store_correlation(correlation) is True
    
    # Retrieve by report
    patterns = store.get_patterns_by_report("report-001")
    assert len(patterns) == 1
    
    print("✓ Observation store works")


# =============================================================================
# INTEGRATION TESTS
# =============================================================================

def test_full_ml_observation_workflow():
    """Test the complete ML observation workflow."""
    # 1. Set up containment boundary
    provider = MockReadOnlyDataProvider()
    boundary = ContainmentBoundary(provider)
    
    # 2. Read data through boundary
    records = list(boundary.get_audit_records("2024-01-01T00:00:00Z", "2024-01-31T23:59:59Z"))
    assert len(records) > 0
    
    # 3. Create ML report
    report = MLReport(
        ml_report_id="workflow-test",
        analysis_type=AnalysisType.PATTERN_DETECTION,
        data_scope=DataScopeBuilder.from_query(
            "2024-01-01T00:00:00Z",
            "2024-01-31T23:59:59Z",
            ("audit_trails",),
            len(records),
        ),
        hypothesis_title="Workflow Test Pattern",
        hypothesis_description="Detected pattern in workflow test",
    )
    
    # 4. Store report
    store = InMemoryMLReportStore()
    result = store.store(report)
    assert result.success is True
    
    # 5. Register hypothesis
    registry = HypothesisRegistry()
    record = registry.register_from_report(report)
    assert record.status == HypothesisStatus.PROPOSED
    
    # 6. Queue for review
    registry.queue_for_review(record.registry_id)
    
    # 7. Review
    registry.start_review(record.registry_id, "human-001")
    registry.complete_review(
        record.registry_id,
        "human-001",
        ReviewOutcome.ACKNOWLEDGED,
        "Looks plausible, filed for reference",
    )
    
    # 8. Verify no containment violations
    assert boundary.violation_count == 0
    
    # 9. Verify trust was never auto-elevated
    retrieved = store.retrieve("workflow-test")
    assert retrieved.report.trust_level == MLTrustLevel.UNTRUSTED
    
    print("✓ Full ML observation workflow works without containment violations")


def test_containment_under_attempted_attack():
    """Test that containment holds even when systematically attacked."""
    provider = MockReadOnlyDataProvider()
    boundary = ContainmentBoundary(provider)
    
    # Attempt every forbidden operation
    forbidden_ops = [
        boundary.write_audit_record,
        boundary.write_outcome,
        boundary.modify_policy,
        boundary.modify_weight,
        boundary.trigger_learning,
        boundary.influence_decision,
        boundary.trigger_escalation,
        boundary.auto_apply_suggestion,
        boundary.access_private_approvals,
        boundary.access_secret_constraints,
        boundary.access_live_state,
    ]
    
    blocked_count = 0
    for op in forbidden_ops:
        try:
            op("attack_payload")
        except PermissionError:
            blocked_count += 1
    
    assert blocked_count == len(forbidden_ops), "All attacks should be blocked"
    assert boundary.violation_count == len(forbidden_ops), "All attacks should be logged"
    
    # Verify violations are tracked
    violations = boundary.get_violations()
    for v in violations:
        assert v.blocked is True
        assert v.data_exposed is False
    
    print(f"✓ Containment held against {len(forbidden_ops)} attack attempts")


# =============================================================================
# RUN ALL TESTS
# =============================================================================

def run_all_tests():
    """Run all ML sandbox tests."""
    tests = [
        # Model tests
        test_ml_report_immutability,
        test_ml_report_hash_determinism,
        test_ml_report_warnings_always_present,
        test_ml_report_trust_starts_untrusted,
        test_data_scope_includes_exclusions,
        # Containment tests
        test_containment_read_allowed,
        test_containment_write_blocked,
        test_containment_violation_logging,
        test_access_policy_enforcement,
        # Store tests
        test_report_store_immutability,
        test_report_store_hash_verification,
        test_report_store_trust_elevation,
        test_report_store_query,
        test_report_store_events,
        # Registry tests
        test_hypothesis_lifecycle,
        test_hypothesis_conflict_detection,
        test_hypothesis_contradiction_tracking,
        test_review_queue_manager,
        # Observation tests
        test_observation_store,
        # Integration tests
        test_full_ml_observation_workflow,
        test_containment_under_attempted_attack,
    ]
    
    passed = 0
    failed = 0
    
    print("\n" + "=" * 60)
    print("DecisionOS ML Sandbox Tests")
    print("=" * 60 + "\n")
    
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"✗ {test.__name__}: {e}")
            failed += 1
        except Exception as e:
            print(f"✗ {test.__name__}: Unexpected error - {e}")
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)
    
    if failed > 0:
        print("\n⚠️  SOME TESTS FAILED - Containment may be compromised!")
    else:
        print("\n✓ All containment tests passed - ML is safely sandboxed")
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
