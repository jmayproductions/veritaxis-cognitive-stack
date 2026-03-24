"""
Test suite for Adversarial Defense System.

Tests core functionality:
1. Threat detection and classification
2. Trust scoring and source tracking
3. Anomaly detection
4. Feedback analysis and quarantine
5. Integration with DecisionOS
"""

import pytest
from datetime import datetime, timedelta, timezone

from mayskull.core.governance import (
    # Enums
    ThreatType,
    QuarantineStatus,
    AnomalyType,
    InfluenceCapReason,
    # Models
    FeedbackSource,
    TrustScore,
    DefenseConfig,
    FeedbackAnalysis,
    QuarantinedFeedback,
    DetectedAttack,
    # Analyzers
    ThreatDetector,
    FeedbackAnalyzer,
    SourceTracker,
    AnomalyDetector,
    # Utilities
    compute_influence_cap,
    apply_trust_decay,
    # DecisionOS
    DecisionEngine,
    ConfigBuilder,
)


class TestThreatEnums:
    """Test adversarial defense enumerations."""
    
    def test_threat_types(self):
        """Test that all threat types are defined."""
        expected = [
            'FEEDBACK_POISONING', 'SYBIL_FEEDBACK', 'DELAY_ATTACK',
            'SELECTIVE_REPORTING', 'COLLUSIVE_CONFIRMATION',
            'REWARD_HACKING', 'DATA_STARVATION'
        ]
        actual = [t.name for t in ThreatType]
        assert set(expected) == set(actual)
    
    def test_quarantine_statuses(self):
        """Test that all quarantine statuses are defined."""
        expected = ['ACTIVE', 'QUARANTINED', 'REJECTED', 'CLEARED']
        actual = [s.name for s in QuarantineStatus]
        assert set(expected) == set(actual)
    
    def test_anomaly_types(self):
        """Test that anomaly types are defined."""
        expected = [
            'OUTLIER_TIMING', 'OUTLIER_CONTENT', 'FREQUENCY_SPIKE',
            'SOURCE_CORRELATION', 'SOURCE_DRIFT', 'NEW_SOURCE',
            'BIAS_PATTERN', 'SELECTIVE_PATTERN', 'COLLUSION_PATTERN'
        ]
        actual = [a.name for a in AnomalyType]
        assert set(expected) == set(actual)


class TestFeedbackSource:
    """Test feedback source model."""
    
    def test_create_feedback_source(self):
        """Test creating a feedback source."""
        now = datetime.now(timezone.utc)
        source = FeedbackSource(
            source_id="test-source-1",
            source_type="agent",
            first_seen=now,
            last_seen=now,
            identity_hash="hash_123"
        )
        assert source.source_id == "test-source-1"
        assert source.source_type == "agent"
        assert source.identity_hash == "hash_123"


class TestTrustScore:
    """Test trust scoring model."""
    
    def test_create_trust_score(self):
        """Test creating a trust score."""
        score = TrustScore(
            trust_value=0.7,
            accuracy_component=0.8,
            consistency_component=0.7
        )
        assert score.trust_value == 0.7
        assert score.accuracy_component == 0.8
        assert score.consistency_component == 0.7
    
    def test_trust_score_bounds(self):
        """Test that trust scores are bounded."""
        score = TrustScore(
            trust_value=0.5
        )
        computed = score.compute_trust_value()
        assert 0.0 <= computed <= 1.0


class TestDefenseConfig:
    """Test defense configuration model."""
    
    def test_create_default_config(self):
        """Test creating default defense config."""
        config = DefenseConfig()
        assert config is not None
        assert hasattr(config, 'min_trust_threshold')
        assert hasattr(config, 'auto_quarantine_threshold')
        assert config.initial_trust == 0.5
    
    def test_config_has_thresholds(self):
        """Test that config has required thresholds."""
        config = DefenseConfig()
        # Verify critical thresholds exist
        assert 0.0 <= config.min_trust_threshold <= 1.0
        assert 0.0 <= config.auto_quarantine_threshold <= 1.0
        assert config.trust_decay_rate > 0


class TestSourceTracker:
    """Test source tracking functionality."""
    
    def test_create_source_tracker(self):
        """Test creating a source tracker."""
        config = DefenseConfig()
        tracker = SourceTracker(config)
        assert tracker is not None
    
    def test_track_new_source(self):
        """Test tracking a new source."""
        config = DefenseConfig()
        tracker = SourceTracker(config)
        
        # Register the source (not track_source)
        source = tracker.register_source(
            source_id="new-source",
            source_type="user",
            identity_hash="hash_new"
        )
        
        assert "new-source" in tracker.sources
        assert source.source_id == "new-source"


class TestAnomalyDetector:
    """Test anomaly detection functionality."""
    
    def test_create_anomaly_detector(self):
        """Test creating an anomaly detector."""
        config = DefenseConfig()
        detector = AnomalyDetector(config)
        assert detector is not None
    
    def test_detector_has_config(self):
        """Test that detector stores config."""
        config = DefenseConfig()
        detector = AnomalyDetector(config)
        assert detector.config is not None


class TestThreatDetector:
    """Test threat detection functionality."""
    
    def test_create_threat_detector(self):
        """Test creating a threat detector."""
        config = DefenseConfig()
        detector = ThreatDetector(config)
        assert detector is not None
    
    def test_detector_initialization(self):
        """Test threat detector initialization."""
        config = DefenseConfig()
        detector = ThreatDetector(config)
        assert hasattr(detector, 'config')


class TestFeedbackAnalyzer:
    """Test main feedback analyzer."""
    
    def test_create_feedback_analyzer(self):
        """Test creating feedback analyzer."""
        config = DefenseConfig()
        analyzer = FeedbackAnalyzer(config)
        assert analyzer is not None
    
    def test_analyzer_has_components(self):
        """Test that analyzer has required components."""
        config = DefenseConfig()
        analyzer = FeedbackAnalyzer(config)
        
        # Verify analyzer has source tracker
        assert hasattr(analyzer, 'source_tracker')
        
        # Verify analyzer has threat detector
        assert hasattr(analyzer, 'threat_detector')


class TestUtilityFunctions:
    """Test adversarial defense utility functions."""
    
    def test_compute_influence_cap(self):
        """Test influence cap computation."""
        trust_score = 0.3  # Low trust
        
        config = DefenseConfig()
        cap = compute_influence_cap(
            trust_score=trust_score,
            has_anomalies=False,
            is_new_source=False,
            is_quarantined=False,
            config=config
        )
        
        # Low trust should result in capped influence
        assert 0.0 <= cap <= 1.0
    
    def test_apply_trust_decay(self):
        """Test trust score decay over time."""
        initial_trust = 0.8
        trust_score = TrustScore(
            trust_value=initial_trust,
            last_decay_timestamp=datetime.now(timezone.utc) - timedelta(days=10)
        )
        
        config = DefenseConfig()
        current_time = datetime.now(timezone.utc)
        decayed = apply_trust_decay(
            trust_score=trust_score,
            current_time=current_time,
            config=config
        )
        
        # Decayed trust should be less than initial
        assert decayed < initial_trust
        assert 0.0 <= decayed <= 1.0


class TestIntegrationWithDecisionOS:
    """Test adversarial defense integration with DecisionOS."""
    
    def test_defense_analyzer_initialization(self):
        """Test that defense analyzer is initialized in DecisionOS."""
        from mayskull.core.governance.decision_contracts import Capability
        
        config = (
            ConfigBuilder()
            .enable_adversarial_defense()
            .build()
        )
        engine = DecisionEngine(config)
        engine.initialize()
        
        # Check that defense orchestrator is initialized
        assert engine._defense_orchestrator is not None
        assert isinstance(engine._defense_orchestrator, FeedbackAnalyzer)
    
    def test_defense_analyzer_has_config(self):
        """Test that defense analyzer has proper config."""
        from mayskull.core.governance.decision_contracts import Capability
        
        config = (
            ConfigBuilder()
            .enable_adversarial_defense()
            .build()
        )
        engine = DecisionEngine(config)
        engine.initialize()
        
        analyzer = engine._defense_orchestrator
        assert analyzer.config is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
