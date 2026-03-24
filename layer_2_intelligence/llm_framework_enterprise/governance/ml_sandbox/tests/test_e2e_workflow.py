"""
End-to-End ML Sandbox Workflow Test
===================================

Comprehensive workflow test verifying:
1. Data isolation (ML cannot reach production)
2. Immutability (reports cannot be modified)
3. Containment (all outputs properly labeled)
4. Human review workflow
5. Error handling and edge cases

Author: DecisionOS ML Sandbox Team
"""

import sys
from pathlib import Path
from datetime import datetime
import uuid

# Add parent to path to allow imports
parent = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(parent))
sys.path = [p for p in sys.path if 'decisionos' not in p.lower() or 'conflict_resolution' in p.lower()]

import unittest

from ml_sandbox import (
    # Core
    ML_SANDBOX_SCHEMA_VERSION,
    TrustLevel,
    AnalysisType,
    DataScope,
    HypothesisStatus,
    
    # Models
    ConfidenceBounds,
    BlindspotDeclaration,
    MLReportMetadata,
    MLReport,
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
    
    # Storage
    MLReportStore,
    
    # Registry
    HypothesisRegistry,
    
    # Utilities
    create_report_id,
    create_hypothesis_id,
    create_default_blindspots,
    create_sandbox_boundary,
    create_report_store,
    create_hypothesis_registry,
)


class TestDataIsolation(unittest.TestCase):
    """Test that ML cannot access or modify production data."""
    
    def test_ml_cannot_write_to_production(self):
        """ML snapshots should not allow writing back to production."""
        audit_source = MockAuditSource()
        audit_source.add_decision({"id": "1", "sensitive": "data"})
        
        sandbox = create_sandbox_boundary(audit_source)
        
        # All write operations should be blocked
        with self.assertRaises(PermissionError):
            sandbox.write_to_production({"tampered": True})
        
        with self.assertRaises(PermissionError):
            sandbox.trigger_action("escalate")
        
        with self.assertRaises(PermissionError):
            sandbox.modify_weights({"w": 0.9})
        
        with self.assertRaises(PermissionError):
            sandbox.influence_decision("dec-1", {"influence": "data"})
    
    def test_snapshot_immutability(self):
        """Snapshots should be immutable frozen dataclasses."""
        audit_source = MockAuditSource()
        audit_source.add_decision({"id": "1"})
        
        sandbox = create_sandbox_boundary(audit_source)
        snapshot = sandbox.create_snapshot(
            start_time="2024-01-01T00:00:00",
            end_time="2024-01-31T23:59:59",
        )
        
        # Cannot modify snapshot
        with self.assertRaises(AttributeError):
            snapshot.decisions = ()
        
        with self.assertRaises(AttributeError):
            snapshot.snapshot_id = "malicious"
    
    def test_multiple_snapshots_independent(self):
        """Multiple snapshots should be independent."""
        audit_source = MockAuditSource()
        sandbox = create_sandbox_boundary(audit_source)
        
        # Add data before first snapshot
        audit_source.add_decision({"id": "1", "time": "2024-01-15"})
        snap1 = sandbox.create_snapshot(
            start_time="2024-01-01T00:00:00",
            end_time="2024-01-20T23:59:59",
        )
        
        # Add more data
        audit_source.add_decision({"id": "2", "time": "2024-01-25"})
        snap2 = sandbox.create_snapshot(
            start_time="2024-01-20T00:00:00",
            end_time="2024-01-31T23:59:59",
        )
        
        # Snapshots are independent
        self.assertNotEqual(snap1.snapshot_id, snap2.snapshot_id)
        self.assertLess(len(snap1.decisions), len(snap2.decisions))


class TestReportContainment(unittest.TestCase):
    """Test that all ML outputs have proper containment labels."""
    
    def test_all_report_fields_present(self):
        """Every report must have all required containment fields."""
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
            known_blindspots=create_default_blindspots(),
            findings={"patterns": []},
            audit_references=("audit-1",),
        )
        
        # Check all containment fields
        self.assertEqual(report.trust_level, TrustLevel.UNTRUSTED)
        self.assertFalse(report.is_actionable)
        self.assertTrue(report.requires_human_review)
        self.assertIsNotNone(report.correlation_not_causation_warning)
        self.assertIsNotNone(report.prohibited_use_notice)
        self.assertIsNotNone(report.content_hash)
        self.assertEqual(len(report.known_blindspots), 3)  # Default blindspots
    
    def test_report_immutability_verified(self):
        """Report content hash should verify immutability."""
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
            known_blindspots=create_default_blindspots(),
            findings={"patterns": ["p1"]},
            audit_references=(),
        )
        
        # Hash should be computed
        self.assertIsNotNone(report.content_hash)
        self.assertGreater(len(report.content_hash), 0)
        
        # Converting to dict should preserve hash
        report_dict = report.to_dict()
        self.assertEqual(report_dict["content_hash"], report.content_hash)


class TestHumanReviewWorkflow(unittest.TestCase):
    """Test the human review workflow for hypotheses and reports."""
    
    def test_hypothesis_review_workflow(self):
        """Test complete hypothesis review workflow."""
        registry = create_hypothesis_registry()
        
        # 1. Register hypothesis
        hyp_id = create_hypothesis_id()
        record = registry.register_hypothesis(
            hypothesis_id=hyp_id,
            source_report_id="report-1",
            hypothesis_text="Pattern detected",
            supporting_evidence=["ev1", "ev2"],
            confidence_point=0.7,
            confidence_lower=0.5,
            confidence_upper=0.9,
            data_scope="SINGLE_DECISION",
            analysis_type="PATTERN_DETECTION",
        )
        
        # Check initial state
        self.assertEqual(registry.get_status(hyp_id), HypothesisStatus.PENDING)
        self.assertFalse(record.is_actionable)
        self.assertTrue(record.requires_human_validation)
        
        # 2. Investigator reviews
        registry.begin_investigation(
            hypothesis_id=hyp_id,
            investigator_id="inv-1",
            notes="Starting review",
        )
        self.assertEqual(registry.get_status(hyp_id), HypothesisStatus.UNDER_INVESTIGATION)
        
        # 3. Validator validates
        event = registry.validate_hypothesis(
            hypothesis_id=hyp_id,
            validator_id="val-1",
            notes="Confirmed",
            additional_evidence=["external-evidence"],
        )
        self.assertEqual(registry.get_status(hyp_id), HypothesisStatus.VALIDATED)
        self.assertEqual(event.new_status, HypothesisStatus.VALIDATED.name)
        self.assertIn("external-evidence", event.evidence_added)
        
        # 4. Check history
        events = registry.get_events(hyp_id)
        self.assertGreaterEqual(len(events), 2)  # At least investigation + validation
    
    def test_report_review_workflow(self):
        """Test complete report review workflow."""
        store = create_report_store()
        
        # Create and store report
        metadata = MLReportMetadata(
            ml_report_id=create_report_id(),
            created_at=datetime.now().isoformat(),
            schema_version=ML_SANDBOX_SCHEMA_VERSION,
            analysis_type=AnalysisType.ANOMALY_DETECTION,
            data_scope=DataScope.SINGLE_DECISION,
            data_start_time="2024-01-01T00:00:00",
            data_end_time="2024-01-31T23:59:59",
            record_count=100,
            model_version="1.0.0",
            execution_time_ms=150.0,
        )
        
        report = MLReport(
            metadata=metadata,
            confidence_bounds=ConfidenceBounds(0.6, 0.4, 0.8, 0.95),
            known_blindspots=create_default_blindspots(),
            findings={"anomalies": []},
            audit_references=(),
        )
        
        report_id = store.store_report(report)
        
        # Check initial state
        self.assertEqual(store.report_count, 1)
        index = store.get_report_index(report_id)
        self.assertEqual(index.trust_level, TrustLevel.UNTRUSTED.name)
        self.assertFalse(index.reviewed)
        
        # Add review
        review = store.add_review(
            report_id=report_id,
            reviewer_id="reviewer-1",
            new_trust_level=TrustLevel.VALIDATED,
            notes="Validated",
            validated_findings=["finding-1"],
        )
        
        # Check updated state
        index = store.get_report_index(report_id)
        self.assertEqual(index.trust_level, TrustLevel.VALIDATED.name)
        self.assertTrue(index.reviewed)
        
        # Check review record
        reviews = store.get_reviews(report_id)
        self.assertEqual(len(reviews), 1)
        self.assertEqual(reviews[0].new_trust_level, TrustLevel.VALIDATED.name)
    
    def test_cannot_bypass_review(self):
        """ML outputs should force human review before any action."""
        hypothesis = Hypothesis(
            hypothesis_id=create_hypothesis_id(),
            statement="Dangerous pattern detected",
            evidence_for=("ev1",),
            evidence_against=(),
            confidence=ConfidenceBounds(0.95, 0.9, 1.0, 0.99),
            testability="Testable",
        )
        
        # Even with high confidence, outputs still require validation
        self.assertFalse(hypothesis.is_actionable)
        self.assertTrue(hypothesis.requires_human_validation)
        self.assertTrue(hypothesis.auto_apply_blocked)


class TestObserverImplementations(unittest.TestCase):
    """Test that all observer implementations follow containment."""
    
    def setUp(self):
        """Set up test environment."""
        self.audit_source = MockAuditSource()
        self.sandbox = create_sandbox_boundary(self.audit_source)
        
        # Add diverse data
        for i in range(30):
            self.audit_source.add_decision({
                "id": f"d-{i}",
                "timestamp": f"2024-01-{(i % 28) + 1:02d}T12:00:00",
                "outcome": "success" if i % 2 == 0 else "failure",
                "score": 0.5 + (i * 0.01),
            })
    
    def test_pattern_detector_containment(self):
        """Pattern detector should produce contained output."""
        detector = PatternDetector(self.sandbox)
        snapshot = self.sandbox.create_snapshot(
            start_time="2024-01-01T00:00:00",
            end_time="2024-01-31T23:59:59",
        )
        
        report = detector.analyze(snapshot)
        
        # Verify containment
        self.assertEqual(report.trust_level, TrustLevel.UNTRUSTED)
        self.assertFalse(report.is_actionable)
        self.assertTrue(report.requires_human_review)
        self.assertEqual(report.metadata.analysis_type, AnalysisType.PATTERN_DETECTION)
    
    def test_anomaly_detector_containment(self):
        """Anomaly detector should produce contained output."""
        detector = AnomalyDetector(self.sandbox)
        snapshot = self.sandbox.create_snapshot(
            start_time="2024-01-01T00:00:00",
            end_time="2024-01-31T23:59:59",
        )
        
        report = detector.analyze(snapshot)
        
        # Verify containment
        self.assertEqual(report.trust_level, TrustLevel.UNTRUSTED)
        self.assertFalse(report.is_actionable)
        self.assertTrue(report.requires_human_review)
        self.assertEqual(report.metadata.analysis_type, AnalysisType.ANOMALY_DETECTION)
    
    def test_drift_detector_containment(self):
        """Drift detector should produce contained output."""
        detector = DriftDetector(self.sandbox)
        snapshot = self.sandbox.create_snapshot(
            start_time="2024-01-01T00:00:00",
            end_time="2024-01-31T23:59:59",
        )
        
        report = detector.analyze(snapshot)
        
        # Verify containment
        self.assertEqual(report.trust_level, TrustLevel.UNTRUSTED)
        self.assertFalse(report.is_actionable)
        self.assertTrue(report.requires_human_review)
        self.assertEqual(report.metadata.analysis_type, AnalysisType.DRIFT_DETECTION)
    
    def test_hypothesis_generator_containment(self):
        """Hypothesis generator should produce contained output."""
        generator = HypothesisGenerator(self.sandbox)
        snapshot = self.sandbox.create_snapshot(
            start_time="2024-01-01T00:00:00",
            end_time="2024-01-31T23:59:59",
        )
        
        report = generator.analyze(snapshot)
        
        # Verify containment
        self.assertEqual(report.trust_level, TrustLevel.UNTRUSTED)
        self.assertFalse(report.is_actionable)
        self.assertTrue(report.requires_human_review)
        self.assertEqual(report.metadata.analysis_type, AnalysisType.HYPOTHESIS_GENERATION)


class TestErrorHandling(unittest.TestCase):
    """Test error handling and edge cases."""
    
    def test_duplicate_hypothesis_registration_rejected(self):
        """Registering same hypothesis twice should fail."""
        registry = create_hypothesis_registry()
        hyp_id = create_hypothesis_id()
        
        # First registration succeeds
        registry.register_hypothesis(
            hypothesis_id=hyp_id,
            source_report_id="report-1",
            hypothesis_text="Test",
            supporting_evidence=[],
            confidence_point=0.5,
            confidence_lower=0.3,
            confidence_upper=0.7,
            data_scope="SINGLE_DECISION",
            analysis_type="PATTERN_DETECTION",
        )
        
        # Second registration fails
        with self.assertRaises(ValueError):
            registry.register_hypothesis(
                hypothesis_id=hyp_id,
                source_report_id="report-2",
                hypothesis_text="Different",
                supporting_evidence=[],
                confidence_point=0.6,
                confidence_lower=0.4,
                confidence_upper=0.8,
                data_scope="SINGLE_DECISION",
                analysis_type="PATTERN_DETECTION",
            )
    
    def test_duplicate_report_storage_rejected(self):
        """Storing same report twice should fail."""
        store = create_report_store()
        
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
            known_blindspots=create_default_blindspots(),
            findings={},
            audit_references=(),
        )
        
        # First store succeeds
        store.store_report(report)
        
        # Second store fails
        with self.assertRaises(ValueError):
            store.store_report(report)
    
    def test_invalid_confidence_bounds_rejected(self):
        """Invalid confidence bounds should be rejected."""
        # Point estimate > 1.0
        with self.assertRaises(ValueError):
            ConfidenceBounds(
                point_estimate=1.5,
                lower_bound=0.5,
                upper_bound=0.9,
                confidence_level=0.95,
            )
        
        # Lower bound > point estimate
        with self.assertRaises(ValueError):
            ConfidenceBounds(
                point_estimate=0.5,
                lower_bound=0.7,
                upper_bound=0.9,
                confidence_level=0.95,
            )
        
        # Upper bound < point estimate
        with self.assertRaises(ValueError):
            ConfidenceBounds(
                point_estimate=0.5,
                lower_bound=0.3,
                upper_bound=0.4,
                confidence_level=0.95,
            )
    
    def test_review_nonexistent_hypothesis_fails(self):
        """Reviewing nonexistent hypothesis should fail."""
        registry = create_hypothesis_registry()
        
        with self.assertRaises(KeyError):
            registry.validate_hypothesis(
                hypothesis_id="nonexistent",
                validator_id="val-1",
            )
    
    def test_review_nonexistent_report_fails(self):
        """Reviewing nonexistent report should fail."""
        store = create_report_store()
        
        with self.assertRaises(KeyError):
            store.add_review(
                report_id="nonexistent",
                reviewer_id="rev-1",
                new_trust_level=TrustLevel.VALIDATED,
            )


class TestStatistics(unittest.TestCase):
    """Test statistics and reporting."""
    
    def test_store_statistics(self):
        """Store should provide accurate statistics."""
        store = create_report_store()
        
        # Add multiple reports with unique IDs
        for i in range(3):
            unique_id = f"mlr-{uuid.uuid4().hex[:16]}"
            metadata = MLReportMetadata(
                ml_report_id=unique_id,
                created_at=datetime.now().isoformat(),
                schema_version=ML_SANDBOX_SCHEMA_VERSION,
                analysis_type=AnalysisType.PATTERN_DETECTION if i % 2 == 0 else AnalysisType.ANOMALY_DETECTION,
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
                known_blindspots=create_default_blindspots(),
                findings={},
                audit_references=(),
            )
            
            store.store_report(report)
        
        stats = store.get_statistics()
        
        self.assertEqual(stats["total_reports"], 3)
        self.assertEqual(stats["reviewed_count"], 0)
        self.assertEqual(stats["unreviewed_count"], 3)
        self.assertIn("PATTERN_DETECTION", stats["by_analysis_type"])
        self.assertIn("ANOMALY_DETECTION", stats["by_analysis_type"])
    
    def test_registry_statistics(self):
        """Registry should provide accurate statistics."""
        registry = create_hypothesis_registry()
        
        # Add multiple hypotheses with unique IDs
        for i in range(5):
            unique_id = f"hyp-{uuid.uuid4().hex[:16]}"
            registry.register_hypothesis(
                hypothesis_id=unique_id,
                source_report_id=f"report-{i}",
                hypothesis_text=f"Hypothesis {i}",
                supporting_evidence=[],
                confidence_point=0.5 + (i * 0.1),
                confidence_lower=0.3 + (i * 0.05),
                confidence_upper=0.7 + (i * 0.1),
                data_scope="SINGLE_DECISION",
                analysis_type="PATTERN_DETECTION",
            )
        
        stats = registry.get_statistics()
        
        self.assertEqual(stats["total_hypotheses"], 5)
        self.assertIn("PENDING", stats["by_status"])
        self.assertEqual(stats["by_status"]["PENDING"], 5)
        self.assertGreater(stats["avg_confidence"], 0)


class TestFullWorkflow(unittest.TestCase):
    """End-to-end test of complete workflow."""
    
    def test_complete_ml_sandbox_workflow(self):
        """Test complete workflow from data collection to human review."""
        # 1. Setup infrastructure
        audit_source = MockAuditSource()
        sandbox = create_sandbox_boundary(audit_source)
        report_store = create_report_store()
        hypothesis_registry = create_hypothesis_registry()
        
        # 2. Add historical data
        for i in range(50):
            audit_source.add_decision({
                "id": f"decision-{i}",
                "timestamp": f"2024-01-{(i % 28) + 1:02d}T{(i % 24):02d}:00:00",
                "outcome": "merged" if (i * 3) % 7 < 5 else "rejected",
                "confidence": 0.5 + (i % 50) * 0.01,
            })
        
        # 3. ML analysis - use PatternDetector as primary test
        snapshot = sandbox.create_snapshot(
            start_time="2024-01-01T00:00:00",
            end_time="2024-01-31T23:59:59",
        )
        
        detector = PatternDetector(sandbox)
        report = detector.analyze(snapshot)
        
        # Verify containment
        self.assertEqual(report.trust_level, TrustLevel.UNTRUSTED)
        self.assertFalse(report.is_actionable)
        self.assertTrue(report.requires_human_review)
        
        # 4. Store report
        report_id = report_store.store_report(report)
        self.assertEqual(report_store.report_count, 1)
        
        # 5. Register hypothesis
        hyp_id = f"hyp-{uuid.uuid4().hex[:16]}"
        hypothesis_registry.register_hypothesis(
            hypothesis_id=hyp_id,
            source_report_id=report_id,
            hypothesis_text="Pattern detected in conflict resolution decisions",
            supporting_evidence=["statistical_significance"],
            confidence_point=0.65,
            confidence_lower=0.45,
            confidence_upper=0.85,
            data_scope="SINGLE_DECISION",
            analysis_type="PATTERN_DETECTION",
        )
        
        # 6. Human review workflow
        # Step 1: Begin investigation
        hypothesis_registry.begin_investigation(
            hypothesis_id=hyp_id,
            investigator_id="investigator-1",
            notes="Starting investigation of detected pattern",
        )
        
        # Verify state
        status = hypothesis_registry.get_status(hyp_id)
        self.assertEqual(status, HypothesisStatus.UNDER_INVESTIGATION)
        
        # Step 2: Validate
        hypothesis_registry.validate_hypothesis(
            hypothesis_id=hyp_id,
            validator_id="validator-1",
            notes="Pattern confirmed through external analysis",
            additional_evidence=["external_dataset_match"],
        )
        
        # Verify final state
        status = hypothesis_registry.get_status(hyp_id)
        self.assertEqual(status, HypothesisStatus.VALIDATED)
        
        # 7. Final verifications
        stats_hyp = hypothesis_registry.get_statistics()
        self.assertEqual(stats_hyp["total_hypotheses"], 1)
        self.assertEqual(stats_hyp["by_status"]["VALIDATED"], 1)
        
        stats_reports = report_store.get_statistics()
        self.assertEqual(stats_reports["total_reports"], 1)
        
        # Audit logs should exist
        access_log = report_store.get_access_log()
        self.assertGreater(len(access_log), 0)
        
        audit_log = hypothesis_registry.get_audit_log()
        self.assertGreaterEqual(len(audit_log), 3)  # register + investigate + validate


if __name__ == "__main__":
    unittest.main(verbosity=2)
