"""
Tests for DecisionOS ML Sandbox Layer
=====================================

Validates:
1. Containment properties
2. Read-only enforcement
3. Report immutability
4. Hypothesis workflow
5. All ML outputs are properly labeled

Author: DecisionOS ML Sandbox Team
"""

import sys
from pathlib import Path

# Add parent to path to allow imports
parent = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(parent))

# Filter out any conflicting paths
sys.path = [p for p in sys.path if 'decisionos' not in p.lower() or 'conflict_resolution' in p.lower()]

import unittest
from datetime import datetime

from ml_sandbox import (
    # Schema version
    ML_SANDBOX_SCHEMA_VERSION,
    
    # Enums
    TrustLevel,
    AnalysisType,
    DataScope,
    HypothesisStatus,
    
    # Warning constants
    CORRELATION_WARNING,
    UNCERTAINTY_WARNING,
    STANDARD_PROHIBITED_USES,
    
    # Core models
    ConfidenceBounds,
    BlindspotDeclaration,
    MLReportMetadata,
    MLReport,
    
    # Findings
    PatternFinding,
    AnomalyFinding,
    DriftFinding,
    Hypothesis,
    CorrelationFinding,
    RetrospectiveAnalysis,
    
    # Sandbox
    ImmutableSnapshot,
    SandboxBoundary,
    MockAuditSource,
    
    # Observers
    PatternDetector,
    AnomalyDetector,
    DriftDetector,
    HypothesisGenerator,
    
    # Store
    ReportIndexEntry,
    ReviewRecord,
    MLReportStore,
    create_report_store,
    
    # Registry
    HypothesisRecord,
    HypothesisReviewEvent,
    HypothesisRegistry,
    create_hypothesis_registry,
    
    # Utilities
    create_report_id,
    create_hypothesis_id,
    create_default_blindspots,
    create_sandbox_boundary,
)


class TestSchemaVersion(unittest.TestCase):
    """Test schema versioning."""
    
    def test_schema_version_exists(self):
        """Schema version should be defined."""
        self.assertIsNotNone(ML_SANDBOX_SCHEMA_VERSION)
        self.assertEqual(ML_SANDBOX_SCHEMA_VERSION, "1.0.0")


class TestEnums(unittest.TestCase):
    """Test enumeration types."""
    
    def test_trust_levels(self):
        """All trust levels should be defined."""
        levels = [
            TrustLevel.UNTRUSTED,
            TrustLevel.REVIEWED,
            TrustLevel.VALIDATED,
            TrustLevel.REJECTED,
            TrustLevel.QUARANTINED,
        ]
        self.assertEqual(len(levels), 5)
    
    def test_analysis_types(self):
        """All analysis types should be defined."""
        types = [
            AnalysisType.PATTERN_DETECTION,
            AnalysisType.ANOMALY_DETECTION,
            AnalysisType.DRIFT_DETECTION,
            AnalysisType.HYPOTHESIS_GENERATION,
            AnalysisType.CORRELATION_ANALYSIS,
            AnalysisType.RETROSPECTIVE_ANALYSIS,
            AnalysisType.OUTCOME_PREDICTION,
            AnalysisType.CLUSTER_ANALYSIS,
        ]
        self.assertEqual(len(types), 8)
    
    def test_data_scopes(self):
        """All data scopes should be defined."""
        scopes = [
            DataScope.SINGLE_DECISION,
            DataScope.DECISION_BATCH,
            DataScope.TIME_WINDOW,
            DataScope.ENTITY_FOCUSED,
            DataScope.POLICY_FOCUSED,
            DataScope.SYSTEM_WIDE,
        ]
        self.assertEqual(len(scopes), 6)
    
    def test_hypothesis_statuses(self):
        """All hypothesis statuses should be defined."""
        statuses = [
            HypothesisStatus.PENDING,
            HypothesisStatus.UNDER_INVESTIGATION,
            HypothesisStatus.VALIDATED,
            HypothesisStatus.REJECTED,
            HypothesisStatus.SUPERSEDED,
            HypothesisStatus.EXPIRED,
            HypothesisStatus.QUARANTINED,
        ]
        self.assertEqual(len(statuses), 7)


class TestWarningConstants(unittest.TestCase):
    """Test mandatory warning constants."""
    
    def test_correlation_warning_exists(self):
        """Correlation warning should be defined."""
        self.assertIsNotNone(CORRELATION_WARNING)
        self.assertIn("correlation", CORRELATION_WARNING.lower())
        self.assertIn("causation", CORRELATION_WARNING.lower())
    
    def test_uncertainty_warning_exists(self):
        """Uncertainty warning should be defined."""
        self.assertIsNotNone(UNCERTAINTY_WARNING)
    
    def test_prohibited_uses_defined(self):
        """Prohibited uses should be defined."""
        self.assertIsNotNone(STANDARD_PROHIBITED_USES)
        self.assertGreater(len(STANDARD_PROHIBITED_USES), 0)


class TestConfidenceBounds(unittest.TestCase):
    """Test confidence bounds with uncertainty."""
    
    def test_valid_confidence_bounds(self):
        """Valid bounds should be created."""
        bounds = ConfidenceBounds(
            point_estimate=0.7,
            lower_bound=0.5,
            upper_bound=0.9,
            confidence_level=0.95,
        )
        self.assertEqual(bounds.point_estimate, 0.7)
        self.assertEqual(bounds.uncertainty_width, 0.4)
    
    def test_uncertainty_width_calculation(self):
        """Uncertainty width should be calculated correctly."""
        bounds = ConfidenceBounds(
            point_estimate=0.5,
            lower_bound=0.3,
            upper_bound=0.7,
            confidence_level=0.95,
        )
        self.assertAlmostEqual(bounds.uncertainty_width, 0.4)


class TestBlindspotDeclaration(unittest.TestCase):
    """Test blindspot declarations."""
    
    def test_blindspot_creation(self):
        """Blindspots should be declarable."""
        blindspot = BlindspotDeclaration(
            blindspot_id="bs-test",
            description="Cannot detect seasonal patterns with < 1 year data",
            impact="May miss seasonal patterns",
            mitigation="Extend data collection period",
            severity="HIGH",
        )
        self.assertEqual(blindspot.blindspot_id, "bs-test")
    
    def test_default_blindspots(self):
        """Default blindspots should be provided."""
        defaults = create_default_blindspots()
        self.assertGreater(len(defaults), 0)


class TestMLReport(unittest.TestCase):
    """Test ML report structure."""
    
    def test_report_has_containment_labels(self):
        """Reports should have containment labels."""
        metadata = MLReportMetadata(
            ml_report_id=create_report_id(),
            created_at=datetime.now().isoformat(),
            schema_version=ML_SANDBOX_SCHEMA_VERSION,
            analysis_type=AnalysisType.PATTERN_DETECTION,
            data_scope=DataScope.SINGLE_DECISION,
            data_start_time="2024-01-01T00:00:00",
            data_end_time="2024-01-31T23:59:59",
            record_count=100,
            model_version="1.0.0",
            execution_time_ms=150.0,
        )
        
        confidence = ConfidenceBounds(
            point_estimate=0.7,
            lower_bound=0.5,
            upper_bound=0.9,
            confidence_level=0.95,
        )
        
        report = MLReport(
            metadata=metadata,
            confidence_bounds=confidence,
            known_blindspots=create_default_blindspots(),
            findings={"patterns": []},
            audit_references=("audit-1", "audit-2"),
        )
        
        # Check containment labels
        self.assertEqual(report.trust_level, TrustLevel.UNTRUSTED)
        self.assertFalse(report.is_actionable)
        self.assertTrue(report.requires_human_review)
    
    def test_report_has_mandatory_warnings(self):
        """Reports should have mandatory warnings."""
        metadata = MLReportMetadata(
            ml_report_id=create_report_id(),
            created_at=datetime.now().isoformat(),
            schema_version=ML_SANDBOX_SCHEMA_VERSION,
            analysis_type=AnalysisType.PATTERN_DETECTION,
            data_scope=DataScope.SINGLE_DECISION,
            data_start_time="2024-01-01T00:00:00",
            data_end_time="2024-01-31T23:59:59",
            record_count=100,
            model_version="1.0.0",
            execution_time_ms=150.0,
        )
        
        confidence = ConfidenceBounds(
            point_estimate=0.7,
            lower_bound=0.5,
            upper_bound=0.9,
            confidence_level=0.95,
        )
        
        report = MLReport(
            metadata=metadata,
            confidence_bounds=confidence,
            known_blindspots=create_default_blindspots(),
            findings={"patterns": []},
            audit_references=(),
        )
        
        self.assertIsNotNone(report.correlation_not_causation_warning)
        self.assertEqual(len(report.prohibited_use_notice), len(STANDARD_PROHIBITED_USES))


class TestFindings(unittest.TestCase):
    """Test finding types."""
    
    def test_hypothesis_is_not_actionable(self):
        """Hypotheses should not be actionable."""
        hypothesis = Hypothesis(
            hypothesis_id=create_hypothesis_id(),
            statement="Test hypothesis",
            evidence_for=("evidence1", "evidence2"),
            evidence_against=(),
            confidence=ConfidenceBounds(
                point_estimate=0.6,
                lower_bound=0.4,
                upper_bound=0.8,
                confidence_level=0.95,
            ),
            testability="Can be tested by X",
        )
        
        self.assertFalse(hypothesis.is_actionable)
        self.assertTrue(hypothesis.requires_human_validation)
        self.assertTrue(hypothesis.auto_apply_blocked)
    
    def test_correlation_is_not_causal(self):
        """Correlation findings should not claim causation."""
        correlation = CorrelationFinding(
            correlation_id="corr-1",
            factor_a="pattern_type",
            factor_b="outcome",
            correlation_coefficient=0.75,
            p_value=0.001,
            sample_size=100,
            confidence=ConfidenceBounds(
                point_estimate=0.75,
                lower_bound=0.6,
                upper_bound=0.9,
                confidence_level=0.95,
            ),
        )
        
        self.assertFalse(correlation.is_causal)
        self.assertTrue(correlation.confounders_possible)
    
    def test_retrospective_is_speculation(self):
        """Retrospective analyses should be labeled as speculation."""
        analysis = RetrospectiveAnalysis(
            analysis_id="retro-1",
            decision_id="decision-1",
            actual_outcome="Merged successfully",
            alternative_outcomes=("Could have rejected", "Could have escalated"),
            key_decision_points=("point1", "point2"),
            confidence=ConfidenceBounds(
                point_estimate=0.5,
                lower_bound=0.3,
                upper_bound=0.7,
                confidence_level=0.95,
            ),
        )
        
        self.assertTrue(analysis.is_speculation)


class TestSandboxBoundary(unittest.TestCase):
    """Test sandbox containment."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.audit_source = MockAuditSource()
        self.sandbox = create_sandbox_boundary(self.audit_source)
    
    def test_can_create_snapshot(self):
        """Should be able to create read-only snapshots."""
        self.audit_source.add_decision({"id": "1", "data": "test"})
        snapshot = self.sandbox.create_snapshot(
            start_time="2024-01-01T00:00:00",
            end_time="2024-01-31T23:59:59",
        )
        
        self.assertIsInstance(snapshot, ImmutableSnapshot)
    
    def test_snapshot_is_immutable(self):
        """Snapshots should be immutable."""
        self.audit_source.add_decision({"id": "1", "data": "test"})
        snapshot = self.sandbox.create_snapshot(
            start_time="2024-01-01T00:00:00",
            end_time="2024-01-31T23:59:59",
        )
        
        # Trying to modify should raise error
        with self.assertRaises(AttributeError):
            snapshot.records = []
    
    def test_write_to_production_blocked(self):
        """Write to production should be blocked."""
        with self.assertRaises(PermissionError):
            self.sandbox.write_to_production({"data": "malicious"})
    
    def test_trigger_action_blocked(self):
        """Trigger action should be blocked."""
        with self.assertRaises(PermissionError):
            self.sandbox.trigger_action("some_action")
    
    def test_modify_weights_blocked(self):
        """Modify weights should be blocked."""
        with self.assertRaises(PermissionError):
            self.sandbox.modify_weights({"weight": 1.0})
    
    def test_influence_decision_blocked(self):
        """Influence decision should be blocked."""
        with self.assertRaises(PermissionError):
            self.sandbox.influence_decision("decision_id", {"influence": "data"})


class TestMLObservers(unittest.TestCase):
    """Test ML observer implementations."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.audit_source = MockAuditSource()
        self.sandbox = create_sandbox_boundary(self.audit_source)
        
        # Add test data
        for i in range(10):
            self.audit_source.add_decision({
                "id": f"record-{i}",
                "outcome": "success" if i % 2 == 0 else "failure",
            })
    
    def test_pattern_detector(self):
        """Pattern detector should produce valid report."""
        detector = PatternDetector(self.sandbox)
        snapshot = self.sandbox.create_snapshot(
            start_time="2024-01-01T00:00:00",
            end_time="2024-01-31T23:59:59",
        )
        report = detector.analyze(snapshot)
        
        self.assertIsInstance(report, MLReport)
        self.assertEqual(report.metadata.analysis_type, AnalysisType.PATTERN_DETECTION)
        self.assertFalse(report.is_actionable)
    
    def test_anomaly_detector(self):
        """Anomaly detector should produce valid report."""
        detector = AnomalyDetector(self.sandbox)
        snapshot = self.sandbox.create_snapshot(
            start_time="2024-01-01T00:00:00",
            end_time="2024-01-31T23:59:59",
        )
        report = detector.analyze(snapshot)
        
        self.assertIsInstance(report, MLReport)
        self.assertEqual(report.metadata.analysis_type, AnalysisType.ANOMALY_DETECTION)
        self.assertFalse(report.is_actionable)
    
    def test_drift_detector(self):
        """Drift detector should produce valid report."""
        detector = DriftDetector(self.sandbox)
        snapshot = self.sandbox.create_snapshot(
            start_time="2024-01-01T00:00:00",
            end_time="2024-01-31T23:59:59",
        )
        report = detector.analyze(snapshot)
        
        self.assertIsInstance(report, MLReport)
        self.assertEqual(report.metadata.analysis_type, AnalysisType.DRIFT_DETECTION)
        self.assertFalse(report.is_actionable)
    
    def test_hypothesis_generator(self):
        """Hypothesis generator should produce valid report."""
        generator = HypothesisGenerator(self.sandbox)
        snapshot = self.sandbox.create_snapshot(
            start_time="2024-01-01T00:00:00",
            end_time="2024-01-31T23:59:59",
        )
        report = generator.analyze(snapshot)
        
        self.assertIsInstance(report, MLReport)
        self.assertEqual(report.metadata.analysis_type, AnalysisType.HYPOTHESIS_GENERATION)
        self.assertFalse(report.is_actionable)


class TestMLReportStore(unittest.TestCase):
    """Test report storage."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.store = create_report_store("test-store")
        
        # Create a sample report
        metadata = MLReportMetadata(
            ml_report_id=create_report_id(),
            created_at=datetime.now().isoformat(),
            schema_version=ML_SANDBOX_SCHEMA_VERSION,
            analysis_type=AnalysisType.PATTERN_DETECTION,
            data_scope=DataScope.SINGLE_DECISION,
            data_start_time="2024-01-01T00:00:00",
            data_end_time="2024-01-31T23:59:59",
            record_count=100,
            model_version="1.0.0",
            execution_time_ms=150.0,
        )
        
        confidence = ConfidenceBounds(
            point_estimate=0.7,
            lower_bound=0.5,
            upper_bound=0.9,
            confidence_level=0.95,
        )
        
        self.report = MLReport(
            metadata=metadata,
            confidence_bounds=confidence,
            known_blindspots=create_default_blindspots(),
            findings={"patterns": []},
            audit_references=(),
        )
    
    def test_store_report(self):
        """Should be able to store reports."""
        report_id = self.store.store_report(self.report)
        self.assertIsNotNone(report_id)
        self.assertEqual(self.store.report_count, 1)
    
    def test_reports_are_immutable(self):
        """Stored reports should not be overwritable."""
        report_id = self.store.store_report(self.report)
        
        with self.assertRaises(ValueError):
            self.store.store_report(self.report)
    
    def test_retrieve_report(self):
        """Should be able to retrieve stored reports."""
        report_id = self.store.store_report(self.report)
        retrieved = self.store.get_report(report_id)
        
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.metadata.ml_report_id, report_id)
    
    def test_add_review(self):
        """Should be able to add human reviews."""
        report_id = self.store.store_report(self.report)
        review = self.store.add_review(
            report_id=report_id,
            reviewer_id="reviewer-1",
            new_trust_level=TrustLevel.VALIDATED,
            notes="Looks good",
        )
        
        self.assertIsNotNone(review)
        self.assertEqual(review.new_trust_level, TrustLevel.VALIDATED.name)
    
    def test_quarantine_report(self):
        """Should be able to quarantine reports."""
        report_id = self.store.store_report(self.report)
        self.store.quarantine_report(
            report_id=report_id,
            reason="Potentially harmful",
            quarantined_by="admin-1",
        )
        
        index = self.store.get_report_index(report_id)
        self.assertEqual(index.trust_level, TrustLevel.QUARANTINED.name)
    
    def test_list_unreviewed(self):
        """Should list unreviewed reports."""
        self.store.store_report(self.report)
        unreviewed = self.store.get_unreviewed_reports()
        
        self.assertEqual(len(unreviewed), 1)


class TestHypothesisRegistry(unittest.TestCase):
    """Test hypothesis registry."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.registry = create_hypothesis_registry("test-registry")
    
    def test_register_hypothesis(self):
        """Should be able to register hypotheses."""
        record = self.registry.register_hypothesis(
            hypothesis_id=create_hypothesis_id(),
            source_report_id="report-1",
            hypothesis_text="Test hypothesis",
            supporting_evidence=["evidence1", "evidence2"],
            confidence_point=0.7,
            confidence_lower=0.5,
            confidence_upper=0.9,
            data_scope="SINGLE_DECISION",
            analysis_type="PATTERN_DETECTION",
        )
        
        self.assertIsNotNone(record)
        self.assertFalse(record.is_actionable)
        self.assertTrue(record.requires_human_validation)
    
    def test_hypothesis_starts_pending(self):
        """New hypotheses should be pending."""
        hyp_id = create_hypothesis_id()
        self.registry.register_hypothesis(
            hypothesis_id=hyp_id,
            source_report_id="report-1",
            hypothesis_text="Test hypothesis",
            supporting_evidence=[],
            confidence_point=0.7,
            confidence_lower=0.5,
            confidence_upper=0.9,
            data_scope="SINGLE_DECISION",
            analysis_type="PATTERN_DETECTION",
        )
        
        status = self.registry.get_status(hyp_id)
        self.assertEqual(status, HypothesisStatus.PENDING)
    
    def test_validate_hypothesis(self):
        """Should be able to validate hypotheses."""
        hyp_id = create_hypothesis_id()
        self.registry.register_hypothesis(
            hypothesis_id=hyp_id,
            source_report_id="report-1",
            hypothesis_text="Test hypothesis",
            supporting_evidence=[],
            confidence_point=0.7,
            confidence_lower=0.5,
            confidence_upper=0.9,
            data_scope="SINGLE_DECISION",
            analysis_type="PATTERN_DETECTION",
        )
        
        event = self.registry.validate_hypothesis(
            hypothesis_id=hyp_id,
            validator_id="validator-1",
            notes="Confirmed",
        )
        
        self.assertEqual(event.new_status, HypothesisStatus.VALIDATED.name)
        self.assertEqual(self.registry.get_status(hyp_id), HypothesisStatus.VALIDATED)
    
    def test_reject_hypothesis(self):
        """Should be able to reject hypotheses."""
        hyp_id = create_hypothesis_id()
        self.registry.register_hypothesis(
            hypothesis_id=hyp_id,
            source_report_id="report-1",
            hypothesis_text="Test hypothesis",
            supporting_evidence=[],
            confidence_point=0.7,
            confidence_lower=0.5,
            confidence_upper=0.9,
            data_scope="SINGLE_DECISION",
            analysis_type="PATTERN_DETECTION",
        )
        
        event = self.registry.reject_hypothesis(
            hypothesis_id=hyp_id,
            rejector_id="rejector-1",
            reason="Insufficient evidence",
        )
        
        self.assertEqual(event.new_status, HypothesisStatus.REJECTED.name)
    
    def test_quarantine_hypothesis(self):
        """Should be able to quarantine hypotheses."""
        hyp_id = create_hypothesis_id()
        self.registry.register_hypothesis(
            hypothesis_id=hyp_id,
            source_report_id="report-1",
            hypothesis_text="Test hypothesis",
            supporting_evidence=[],
            confidence_point=0.7,
            confidence_lower=0.5,
            confidence_upper=0.9,
            data_scope="SINGLE_DECISION",
            analysis_type="PATTERN_DETECTION",
        )
        
        event = self.registry.quarantine_hypothesis(
            hypothesis_id=hyp_id,
            quarantiner_id="admin-1",
            reason="Potentially harmful",
        )
        
        self.assertEqual(event.new_status, HypothesisStatus.QUARANTINED.name)
    
    def test_list_pending(self):
        """Should list pending hypotheses."""
        self.registry.register_hypothesis(
            hypothesis_id=create_hypothesis_id(),
            source_report_id="report-1",
            hypothesis_text="Test hypothesis",
            supporting_evidence=[],
            confidence_point=0.7,
            confidence_lower=0.5,
            confidence_upper=0.9,
            data_scope="SINGLE_DECISION",
            analysis_type="PATTERN_DETECTION",
        )
        
        pending = self.registry.list_pending()
        self.assertEqual(len(pending), 1)


class TestContainmentInvariants(unittest.TestCase):
    """Test that containment invariants are enforced."""
    
    def test_all_hypotheses_not_actionable(self):
        """All hypotheses must be non-actionable."""
        hypothesis = Hypothesis(
            hypothesis_id=create_hypothesis_id(),
            statement="Test",
            evidence_for=(),
            evidence_against=(),
            confidence=ConfidenceBounds(0.5, 0.3, 0.7, 0.95),
            testability="Test by X",
        )
        
        # These are frozen class attributes, so they should always be False/True
        self.assertFalse(hypothesis.is_actionable)
        self.assertTrue(hypothesis.requires_human_validation)
        self.assertTrue(hypothesis.auto_apply_blocked)
    
    def test_all_correlations_not_causal(self):
        """All correlations must disclaim causation."""
        correlation = CorrelationFinding(
            correlation_id="test",
            factor_a="a",
            factor_b="b",
            correlation_coefficient=0.9,
            p_value=0.001,
            sample_size=100,
            confidence=ConfidenceBounds(0.9, 0.8, 1.0, 0.95),
        )
        
        self.assertFalse(correlation.is_causal)
        self.assertTrue(correlation.confounders_possible)
    
    def test_all_reports_untrusted_by_default(self):
        """All reports must start as untrusted."""
        metadata = MLReportMetadata(
            ml_report_id=create_report_id(),
            created_at=datetime.now().isoformat(),
            schema_version=ML_SANDBOX_SCHEMA_VERSION,
            analysis_type=AnalysisType.PATTERN_DETECTION,
            data_scope=DataScope.SINGLE_DECISION,
            data_start_time="2024-01-01T00:00:00",
            data_end_time="2024-01-31T23:59:59",
            record_count=100,
            model_version="1.0.0",
            execution_time_ms=150.0,
        )
        
        report = MLReport(
            metadata=metadata,
            confidence_bounds=ConfidenceBounds(0.5, 0.3, 0.7, 0.95),
            known_blindspots=(),
            findings={},
            audit_references=(),
        )
        
        self.assertEqual(report.trust_level, TrustLevel.UNTRUSTED)
        self.assertFalse(report.is_actionable)
        self.assertTrue(report.requires_human_review)


class TestEndToEndWorkflow(unittest.TestCase):
    """Test complete ML sandbox workflow."""
    
    def test_full_workflow(self):
        """Test complete workflow from analysis to human review."""
        # 1. Set up infrastructure
        audit_source = MockAuditSource()
        sandbox = create_sandbox_boundary(audit_source)
        store = create_report_store()
        registry = create_hypothesis_registry()
        
        # 2. Add data
        for i in range(20):
            audit_source.add_decision({
                "conflict_id": f"conflict-{i}",
                "outcome": "merged" if i % 3 == 0 else "rejected",
                "timestamp": f"2024-01-{(i % 28) + 1:02d}",
            })
        
        # 3. Create detector and analyze
        detector = PatternDetector(sandbox)
        snapshot = sandbox.create_snapshot(
            start_time="2024-01-01T00:00:00",
            end_time="2024-01-31T23:59:59",
        )
        report = detector.analyze(snapshot)
        
        # 4. Verify report containment
        self.assertFalse(report.is_actionable)
        self.assertTrue(report.requires_human_review)
        self.assertEqual(report.trust_level, TrustLevel.UNTRUSTED)
        
        # 5. Store report
        report_id = store.store_report(report)
        self.assertIsNotNone(report_id)
        
        # 6. Register hypotheses (simulating what the report might contain)
        hyp_id = create_hypothesis_id()
        registry.register_hypothesis(
            hypothesis_id=hyp_id,
            source_report_id=report_id,
            hypothesis_text="Conflicts on day 3 of month more likely to be rejected",
            supporting_evidence=["5 of 7 day-3 conflicts were rejected"],
            confidence_point=0.65,
            confidence_lower=0.45,
            confidence_upper=0.85,
            data_scope="SINGLE_DECISION",
            analysis_type="PATTERN_DETECTION",
        )
        
        # 7. Verify hypothesis containment
        record = registry.get_hypothesis(hyp_id)
        self.assertFalse(record.is_actionable)
        self.assertTrue(record.requires_human_validation)
        self.assertTrue(record.auto_apply_blocked)
        
        # 8. Human review
        registry.begin_investigation(
            hypothesis_id=hyp_id,
            investigator_id="analyst-1",
            notes="Looking into this pattern",
        )
        
        self.assertEqual(
            registry.get_status(hyp_id),
            HypothesisStatus.UNDER_INVESTIGATION,
        )
        
        # 9. Validate
        registry.validate_hypothesis(
            hypothesis_id=hyp_id,
            validator_id="analyst-1",
            notes="Pattern confirmed through manual analysis",
            additional_evidence=["Checked against external data"],
        )
        
        # 10. Update report review
        store.add_review(
            report_id=report_id,
            reviewer_id="analyst-1",
            new_trust_level=TrustLevel.VALIDATED,
            notes="Analysis validated",
        )
        
        # 11. Verify final states
        self.assertEqual(
            registry.get_status(hyp_id),
            HypothesisStatus.VALIDATED,
        )
        
        index = store.get_report_index(report_id)
        self.assertEqual(index.trust_level, TrustLevel.VALIDATED.name)
        self.assertTrue(index.reviewed)


if __name__ == "__main__":
    unittest.main(verbosity=2)
