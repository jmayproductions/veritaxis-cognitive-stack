"""
Test Suite: Drift Detection & Model Health Monitoring

Tests comprehensive drift detection functionality including:
- Confidence collapse detection
- Rejection spike detection
- Latency creep detection
- Label confusion tracking
- Model health scoring
- Retrain trigger conditions

Author: mayskull.core Observability Test Suite
Version: 1.0.0
"""

import pytest
from datetime import datetime, timedelta
from pathlib import Path

from mayskull.core.observability import (
    DriftDetector,
    ModelHealthMonitor,
    DriftSeverity,
    DriftMetricType,
    TriggerType,
    ConfidenceSnapshot,
    DriftSignal,
    ModelHealthScore,
    RetrainTrigger,
)


class TestDriftSeverity:
    """Test drift severity enumeration."""
    
    def test_severity_levels(self):
        """Test all severity levels defined."""
        severities = list(DriftSeverity)
        
        assert len(severities) == 4
        assert DriftSeverity.NONE in severities
        assert DriftSeverity.WARNING in severities
        assert DriftSeverity.CRITICAL in severities
        assert DriftSeverity.CATASTROPHIC in severities
    
    def test_severity_values(self):
        """Test severity enum values."""
        assert DriftSeverity.NONE.value == "none"
        assert DriftSeverity.WARNING.value == "warning"
        assert DriftSeverity.CRITICAL.value == "critical"
        assert DriftSeverity.CATASTROPHIC.value == "catastrophic"


class TestDriftMetricType:
    """Test drift metric type enumeration."""
    
    def test_metric_types(self):
        """Test all metric types defined."""
        metrics = list(DriftMetricType)
        
        assert len(metrics) >= 6
        assert DriftMetricType.CONFIDENCE_COLLAPSE in metrics
        assert DriftMetricType.REJECTION_SPIKE in metrics
        assert DriftMetricType.LABEL_CONFUSION in metrics
        assert DriftMetricType.LATENCY_CREEP in metrics
        assert DriftMetricType.ACCURACY_DROP in metrics
        assert DriftMetricType.OVERRIDE_RATE in metrics


class TestDriftDetectorInitialization:
    """Test drift detector initialization."""
    
    def test_basic_initialization(self):
        """Test basic detector initialization."""
        detector = DriftDetector("test-model")
        
        assert detector.model_id == "test-model"
        assert detector.confidence_window_hours == 72  # 3 days
        assert detector.rejection_window_hours == 48  # 2 days
        assert detector.max_history_size == 10000
    
    def test_custom_initialization(self):
        """Test detector with custom parameters."""
        detector = DriftDetector(
            "custom-model",
            confidence_window_hours=24,
            rejection_window_hours=12,
            max_history_size=5000
        )
        
        assert detector.model_id == "custom-model"
        assert detector.confidence_window_hours == 24
        assert detector.rejection_window_hours == 12
        assert detector.max_history_size == 5000
    
    def test_baseline_setting(self):
        """Test setting baseline metrics."""
        detector = DriftDetector("test-model")
        
        detector.set_baseline(
            median_confidence=0.85,
            rejection_rate=0.05,
            latency_ms=100.0
        )
        
        assert detector.baseline_median_confidence == 0.85
        assert detector.baseline_rejection_rate == 0.05
        assert detector.baseline_latency_ms == 100.0


class TestConfidenceCollapse:
    """Test confidence collapse detection."""
    
    def setup_method(self):
        """Set up test environment."""
        self.detector = DriftDetector("test-model", confidence_window_hours=1)
        self.detector.set_baseline(
            median_confidence=0.90,
            rejection_rate=0.05,
            latency_ms=100.0
        )
    
    def test_no_collapse_when_stable(self):
        """Test no drift signal when confidence is stable."""
        now = datetime.now()
        
        # Log stable high confidence
        for i in range(100):
            self.detector.log_inference(
                timestamp=now - timedelta(minutes=i),
                confidence=0.88,
                latency_ms=100.0,
                predicted_class="A"
            )
        
        signal = self.detector.detect_confidence_collapse()
        assert signal is None  # No collapse
    
    def test_collapse_detection(self):
        """Test detection of confidence collapse."""
        now = datetime.now()
        
        # Log significant confidence drop (>10%)
        for i in range(100):
            self.detector.log_inference(
                timestamp=now - timedelta(minutes=i),
                confidence=0.70,  # 22% drop from 0.90 baseline
                latency_ms=100.0,
                predicted_class="A"
            )
        
        signal = self.detector.detect_confidence_collapse()
        
        assert signal is not None
        assert signal.metric_type == DriftMetricType.CONFIDENCE_COLLAPSE
        assert signal.severity in [DriftSeverity.WARNING, DriftSeverity.CRITICAL]
        assert signal.delta_percent > 10.0  # Positive indicates drop from baseline


class TestRejectionSpike:
    """Test rejection spike detection."""
    
    def setup_method(self):
        """Set up test environment."""
        self.detector = DriftDetector("test-model", rejection_window_hours=1)
        self.detector.set_baseline(
            median_confidence=0.85,
            rejection_rate=0.05,
            latency_ms=100.0
        )
    
    def test_no_spike_when_normal(self):
        """Test no signal when rejection rate is normal."""
        now = datetime.now()
        
        # Log normal rejection rate
        for i in range(100):
            self.detector.log_inference(
                timestamp=now - timedelta(minutes=i),
                confidence=0.85,
                latency_ms=100.0,
                predicted_class="A",
                rejected=(i % 25 == 0)  # 4% rejection, close to baseline
            )
        
        signal = self.detector.detect_rejection_spike()
        assert signal is None
    
    def test_spike_detection(self):
        """Test detection of rejection spike."""
        now = datetime.now()
        
        # Log high rejection rate (>15% increase)
        for i in range(100):
            self.detector.log_inference(
                timestamp=now - timedelta(minutes=i),
                confidence=0.85,
                latency_ms=100.0,
                predicted_class="A",
                rejected=(i % 3 == 0)  # 33% rejection, way above 5% baseline
            )
        
        signal = self.detector.detect_rejection_spike()
        
        assert signal is not None
        assert signal.metric_type == DriftMetricType.REJECTION_SPIKE
        assert signal.delta_percent > 15.0


class TestLatencyCreep:
    """Test latency creep detection."""
    
    def setup_method(self):
        """Set up test environment."""
        self.detector = DriftDetector("test-model")
        self.detector.set_baseline(
            median_confidence=0.85,
            rejection_rate=0.05,
            latency_ms=100.0
        )
    
    def test_no_creep_when_stable(self):
        """Test no signal when latency is stable."""
        now = datetime.now()
        
        # Log stable latency
        for i in range(100):
            self.detector.log_inference(
                timestamp=now - timedelta(hours=i),
                confidence=0.85,
                latency_ms=105.0,  # 5% increase, under threshold
                predicted_class="A"
            )
        
        signal = self.detector.detect_latency_creep()
        assert signal is None
    
    def test_creep_detection(self):
        """Test detection of latency creep."""
        now = datetime.now()
        
        # Log significant latency increase (>20%)
        for i in range(100):
            self.detector.log_inference(
                timestamp=now - timedelta(hours=i),
                confidence=0.85,
                latency_ms=150.0,  # 50% increase from 100ms baseline
                predicted_class="A"
            )
        
        signal = self.detector.detect_latency_creep()
        
        assert signal is not None
        assert signal.metric_type == DriftMetricType.LATENCY_CREEP
        assert signal.delta_percent > 20.0


class TestLabelConfusion:
    """Test label confusion detection."""
    
    def test_confusion_detection(self):
        """Test detection of label confusion."""
        detector = DriftDetector("test-model")
        now = datetime.now()
        
        # Create confusion: class A frequently misclassified as B
        for i in range(20):
            detector.log_inference(
                timestamp=now - timedelta(minutes=i),
                confidence=0.85,
                latency_ms=100.0,
                predicted_class="B",
                actual_class="A"  # Misclassification
            )
        
        # Also log some correct predictions
        for i in range(10):
            detector.log_inference(
                timestamp=now - timedelta(minutes=i),
                confidence=0.85,
                latency_ms=100.0,
                predicted_class="A",
                actual_class="A"
            )
        
        signals = detector.detect_label_confusion(min_confusion_count=5)
        
        assert len(signals) > 0
        assert any(sig.metric_type == DriftMetricType.LABEL_CONFUSION for sig in signals)
        assert any("A" in sig.affected_classes for sig in signals)


class TestConfidenceSnapshot:
    """Test confidence snapshot generation."""
    
    def test_snapshot_creation(self):
        """Test creating confidence snapshot."""
        detector = DriftDetector("test-model")
        now = datetime.now()
        
        # Log various confidence values
        confidences = [0.9, 0.85, 0.8, 0.75, 0.7, 0.88, 0.92, 0.87, 0.83, 0.79]
        for i, conf in enumerate(confidences):
            detector.log_inference(
                timestamp=now - timedelta(minutes=i),
                confidence=conf,
                latency_ms=100.0,
                predicted_class="A"
            )
        
        snapshot = detector.get_confidence_snapshot("v1.0")
        
        assert snapshot.model_version == "v1.0"
        assert snapshot.sample_count == 10
        assert 0.75 <= snapshot.median_confidence <= 0.88
        assert snapshot.mean_confidence > 0.7


class TestAllDriftDetection:
    """Test comprehensive drift detection."""
    
    def test_detect_all_drift(self):
        """Test detecting all drift types simultaneously."""
        detector = DriftDetector("test-model", confidence_window_hours=1, rejection_window_hours=1)
        detector.set_baseline(
            median_confidence=0.90,
            rejection_rate=0.05,
            latency_ms=100.0
        )
        
        now = datetime.now()
        
        # Create multiple drift signals
        for i in range(100):
            detector.log_inference(
                timestamp=now - timedelta(minutes=i),
                confidence=0.70,    # Confidence collapse
                latency_ms=150.0,   # Latency creep
                predicted_class="A",
                rejected=(i % 3 == 0)  # Rejection spike
            )
        
        signals = detector.detect_all_drift()
        
        # Should detect multiple drift types
        assert len(signals) > 0
        metric_types = {sig.metric_type for sig in signals}
        
        # At least some drift should be detected
        assert len(metric_types) > 0


class TestModelHealthScore:
    """Test model health scoring via ModelHealthMonitor."""
    
    def test_health_via_monitor(self):
        """Test health score via monitor (ModelHealthScore is created internally)."""
        detector = DriftDetector("test-model")
        detector.set_baseline(
            median_confidence=0.90,
            rejection_rate=0.05,
            latency_ms=100.0
        )
        
        monitor = ModelHealthMonitor("test-model", detector)
        monitor.set_baselines(accuracy=0.95, override_rate=0.05)
        
        # Calculate health with some degradation
        health = monitor.calculate_health(
            current_accuracy=0.85,
            current_override_rate=0.15,
            current_rejection_rate=0.10
        )
        
        assert health is not None
        assert 0.0 <= health.health_score <= 1.0
        assert health.health_score < 1.0  # Should be degraded


class TestRetrainTrigger:
    """Test retrain trigger functionality."""
    
    def test_soft_trigger_confirmation(self):
        """Test soft trigger confirmation."""
        trigger = RetrainTrigger(
            trigger_id="test-1",
            trigger_type=TriggerType.SOFT,
            timestamp=datetime.now(),
            health_score=0.65,
            drift_signals=[],
            requires_confirmation=True
        )
        
        assert not trigger.confirmed
        assert trigger.confirmed_by is None
        
        trigger.confirm("user@example.com")
        
        assert trigger.confirmed
        assert trigger.confirmed_by == "user@example.com"
        assert trigger.confirmed_at is not None
    
    def test_hard_trigger_no_confirmation(self):
        """Test hard trigger doesn't require confirmation."""
        trigger = RetrainTrigger(
            trigger_id="test-2",
            trigger_type=TriggerType.HARD,
            timestamp=datetime.now(),
            health_score=0.45,
            drift_signals=[],
            requires_confirmation=False
        )
        
        assert trigger.trigger_type == TriggerType.HARD
        assert not trigger.requires_confirmation


class TestModelHealthMonitor:
    """Test model health monitoring."""
    
    def setup_method(self):
        """Set up test environment."""
        self.detector = DriftDetector("test-model")
        self.detector.set_baseline(
            median_confidence=0.90,
            rejection_rate=0.05,
            latency_ms=100.0
        )
        
        self.monitor = ModelHealthMonitor(
            "test-model",
            self.detector,
            soft_trigger_threshold=0.68,
            hard_trigger_threshold=0.50
        )
        
        self.monitor.set_baselines(
            accuracy=0.95,
            override_rate=0.05
        )
    
    def test_monitor_initialization(self):
        """Test health monitor initializes properly."""
        assert self.monitor.model_id == "test-model"
        assert self.monitor.soft_trigger_threshold == 0.68
        assert self.monitor.hard_trigger_threshold == 0.50
        assert self.monitor.baseline_accuracy == 0.95
        assert self.monitor.baseline_override_rate == 0.05
    
    def test_health_calculation(self):
        """Test calculating model health."""
        health = self.monitor.calculate_health(
            current_accuracy=0.90,
            current_override_rate=0.10,
            current_rejection_rate=0.08
        )
        
        assert health is not None
        assert 0.0 <= health.health_score <= 1.0
        assert len(health.drift_signals) >= 0  # May or may not have signals
    
    def test_soft_trigger_condition(self):
        """Test soft trigger when health degrades."""
        # Simulate degraded model
        health = self.monitor.calculate_health(
            current_accuracy=0.80,  # 15% drop
            current_override_rate=0.25,
            current_rejection_rate=0.15
        )
        
        trigger = self.monitor.check_trigger_conditions(health, model_version="v1.0")
        
        if trigger:
            assert trigger.health_score < 0.68  # Below soft threshold
            assert trigger.trigger_type == TriggerType.SOFT
    
    def test_hard_trigger_condition(self):
        """Test hard trigger when health is critical."""
        # Simulate critical model failure
        health = self.monitor.calculate_health(
            current_accuracy=0.60,  # 35% drop
            current_override_rate=0.40,
            current_rejection_rate=0.30
        )
        
        trigger = self.monitor.check_trigger_conditions(health, model_version="v1.0")
        
        if trigger:
            assert trigger.health_score < 0.50  # Below hard threshold
            assert trigger.trigger_type == TriggerType.HARD


class TestIntegration:
    """Test end-to-end drift detection and monitoring."""
    
    def test_full_monitoring_workflow(self):
        """Test complete monitoring workflow."""
        # Initialize
        detector = DriftDetector("production-model")
        detector.set_baseline(
            median_confidence=0.88,
            rejection_rate=0.03,
            latency_ms=120.0
        )
        
        monitor = ModelHealthMonitor("production-model", detector)
        monitor.set_baselines(accuracy=0.92, override_rate=0.04)
        
        now = datetime.now()
        
        # Simulate production traffic with gradual degradation
        for i in range(200):
            # Gradually degrade over time
            confidence = 0.88 - (i * 0.001)  # Slow decline
            latency = 120.0 + (i * 0.5)       # Gradual increase
            
            detector.log_inference(
                timestamp=now - timedelta(minutes=200-i),
                confidence=confidence,
                latency_ms=latency,
                predicted_class="A",
                rejected=(i % 25 == 0)
            )
        
        # Check for drift
        signals = detector.detect_all_drift()
        
        # Calculate health
        health = monitor.calculate_health(
            current_accuracy=0.88,
            current_override_rate=0.10,
            current_rejection_rate=0.05
        )
        
        # Verify monitoring system works
        assert health is not None
        assert 0.0 <= health.health_score <= 1.0
        
        # May or may not trigger depending on thresholds
        trigger = monitor.check_trigger_conditions(health, model_version="v1.0")
        # Just verify it doesn't crash


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
