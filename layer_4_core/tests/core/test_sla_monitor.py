"""
Tests for SLA monitoring system.
"""

import pytest
from datetime import datetime, timedelta
from decimal import Decimal

from mayskull.core.enterprise.sla_monitor import (
    SLAMonitor,
    SLA,
    SLATarget,
    SLAMetricType,
    SLAStatus,
    ViolationSeverity,
    ComplianceStatus,
    AlertChannel,
    AlertConfig,
    MetricMeasurement,
    SLAViolation,
)


class TestSLATargets:
    """Test SLA target evaluation."""
    
    def test_target_evaluation_gte(self):
        """Test >= operator evaluation."""
        target = SLATarget(
            metric_type=SLAMetricType.AVAILABILITY,
            target_value=Decimal("99.9"),
            threshold_value=Decimal("99.5"),
            operator=">=",
            unit="%",
        )
        
        # Compliant
        assert target.evaluate(Decimal("99.95")) == ComplianceStatus.COMPLIANT
        
        # At risk
        assert target.evaluate(Decimal("99.7")) == ComplianceStatus.AT_RISK
        
        # Violated
        assert target.evaluate(Decimal("99.0")) == ComplianceStatus.VIOLATED
    
    def test_target_evaluation_lte(self):
        """Test <= operator evaluation."""
        target = SLATarget(
            metric_type=SLAMetricType.RESPONSE_TIME,
            target_value=Decimal("200"),
            threshold_value=Decimal("250"),
            operator="<=",
            unit="ms",
        )
        
        # Compliant
        assert target.evaluate(Decimal("150")) == ComplianceStatus.COMPLIANT
        
        # At risk
        assert target.evaluate(Decimal("230")) == ComplianceStatus.AT_RISK
        
        # Violated
        assert target.evaluate(Decimal("300")) == ComplianceStatus.VIOLATED
    
    def test_target_to_dict(self):
        """Test target serialization."""
        target = SLATarget(
            metric_type=SLAMetricType.AVAILABILITY,
            target_value=Decimal("99.9"),
            threshold_value=Decimal("99.5"),
            operator=">=",
            unit="%",
            description="Uptime target",
        )
        
        data = target.to_dict()
        assert data["metric_type"] == "availability"
        assert data["target_value"] == "99.9"
        assert data["operator"] == ">="


class TestSLA:
    """Test SLA management."""
    
    def test_sla_creation(self):
        """Test creating an SLA."""
        sla = SLA(
            sla_id="sla_001",
            name="Gold Tier SLA",
            tenant_id="tenant_123",
            description="Premium service level",
        )
        
        assert sla.sla_id == "sla_001"
        assert sla.status == SLAStatus.ACTIVE
        assert len(sla.targets) == 0
    
    def test_sla_add_target(self):
        """Test adding targets to SLA."""
        sla = SLA(sla_id="sla_001", name="Test SLA")
        
        target = SLATarget(
            metric_type=SLAMetricType.AVAILABILITY,
            target_value=Decimal("99.9"),
            threshold_value=Decimal("99.5"),
        )
        
        sla.add_target(target)
        assert len(sla.targets) == 1
    
    def test_sla_is_active(self):
        """Test SLA active status check."""
        now = datetime.utcnow()
        
        # Active SLA
        sla = SLA(
            sla_id="sla_001",
            name="Active SLA",
            status=SLAStatus.ACTIVE,
            start_date=now - timedelta(days=1),
            end_date=now + timedelta(days=30),
        )
        assert sla.is_active() is True
        
        # Expired SLA
        sla.end_date = now - timedelta(days=1)
        assert sla.is_active() is False
        
        # Suspended SLA
        sla.status = SLAStatus.SUSPENDED
        assert sla.is_active() is False


class TestSLAMonitor:
    """Test SLA monitoring functionality."""
    
    @pytest.fixture
    def monitor(self):
        """Create SLA monitor instance."""
        return SLAMonitor()
    
    @pytest.fixture
    def availability_sla(self):
        """Create availability SLA."""
        sla = SLA(
            sla_id="sla_availability",
            name="99.9% Uptime SLA",
            status=SLAStatus.ACTIVE,
        )
        
        target = SLATarget(
            metric_type=SLAMetricType.AVAILABILITY,
            target_value=Decimal("99.9"),
            threshold_value=Decimal("99.5"),
            operator=">=",
            unit="%",
        )
        sla.add_target(target)
        
        return sla
    
    def test_add_sla(self, monitor, availability_sla):
        """Test adding SLA."""
        monitor.add_sla(availability_sla)
        
        retrieved = monitor.get_sla(availability_sla.sla_id)
        assert retrieved is not None
        assert retrieved.sla_id == availability_sla.sla_id
    
    def test_list_slas(self, monitor):
        """Test listing SLAs with filters."""
        # Add multiple SLAs
        sla1 = SLA(sla_id="sla_001", name="SLA 1", tenant_id="tenant_1")
        sla2 = SLA(sla_id="sla_002", name="SLA 2", tenant_id="tenant_2")
        sla3 = SLA(sla_id="sla_003", name="SLA 3", tenant_id="tenant_1", status=SLAStatus.SUSPENDED)
        
        monitor.add_sla(sla1)
        monitor.add_sla(sla2)
        monitor.add_sla(sla3)
        
        # List all
        all_slas = monitor.list_slas()
        assert len(all_slas) == 3
        
        # Filter by tenant
        tenant1_slas = monitor.list_slas(tenant_id="tenant_1")
        assert len(tenant1_slas) == 2
        
        # Filter by status
        active_slas = monitor.list_slas(status=SLAStatus.ACTIVE)
        assert len(active_slas) == 2
    
    def test_update_sla_status(self, monitor, availability_sla):
        """Test updating SLA status."""
        monitor.add_sla(availability_sla)
        
        result = monitor.update_sla_status(availability_sla.sla_id, SLAStatus.SUSPENDED)
        assert result is True
        
        sla = monitor.get_sla(availability_sla.sla_id)
        assert sla.status == SLAStatus.SUSPENDED


class TestMetricMeasurement:
    """Test metric measurement and recording."""
    
    @pytest.fixture
    def monitor(self):
        """Create monitor with SLA."""
        monitor = SLAMonitor()
        
        sla = SLA(
            sla_id="sla_response_time",
            name="Response Time SLA",
            status=SLAStatus.ACTIVE,
        )
        
        target = SLATarget(
            metric_type=SLAMetricType.RESPONSE_TIME,
            target_value=Decimal("200"),
            threshold_value=Decimal("250"),
            operator="<=",
            unit="ms",
        )
        sla.add_target(target)
        
        monitor.add_sla(sla)
        return monitor
    
    def test_record_measurement(self, monitor):
        """Test recording a measurement."""
        measurement = monitor.record_measurement(
            sla_id="sla_response_time",
            metric_type=SLAMetricType.RESPONSE_TIME,
            value=Decimal("150"),
            tenant_id="tenant_123",
        )
        
        assert measurement.measurement_id is not None
        assert measurement.value == Decimal("150")
        assert measurement.tenant_id == "tenant_123"
    
    def test_get_measurements(self, monitor):
        """Test retrieving measurements."""
        # Record multiple measurements
        monitor.record_measurement(
            sla_id="sla_response_time",
            metric_type=SLAMetricType.RESPONSE_TIME,
            value=Decimal("150"),
        )
        monitor.record_measurement(
            sla_id="sla_response_time",
            metric_type=SLAMetricType.RESPONSE_TIME,
            value=Decimal("180"),
        )
        
        measurements = monitor.get_measurements(sla_id="sla_response_time")
        assert len(measurements) == 2
    
    def test_measurements_filtered_by_time(self, monitor):
        """Test filtering measurements by time."""
        now = datetime.utcnow()
        
        # Create measurements with different timestamps
        m1 = monitor.record_measurement(
            sla_id="sla_response_time",
            metric_type=SLAMetricType.RESPONSE_TIME,
            value=Decimal("150"),
        )
        m1.timestamp = now - timedelta(hours=2)
        
        m2 = monitor.record_measurement(
            sla_id="sla_response_time",
            metric_type=SLAMetricType.RESPONSE_TIME,
            value=Decimal("180"),
        )
        
        # Filter recent measurements
        recent = monitor.get_measurements(
            sla_id="sla_response_time",
            start_time=now - timedelta(hours=1),
        )
        assert len(recent) == 1
        assert recent[0].measurement_id == m2.measurement_id


class TestViolations:
    """Test SLA violation detection and management."""
    
    @pytest.fixture
    def monitor(self):
        """Create monitor with SLA."""
        monitor = SLAMonitor()
        
        sla = SLA(
            sla_id="sla_availability",
            name="Availability SLA",
            status=SLAStatus.ACTIVE,
        )
        
        target = SLATarget(
            metric_type=SLAMetricType.AVAILABILITY,
            target_value=Decimal("99.9"),
            threshold_value=Decimal("99.5"),
            operator=">=",
            unit="%",
        )
        sla.add_target(target)
        
        monitor.add_sla(sla)
        return monitor
    
    def test_violation_detection_compliant(self, monitor):
        """Test that compliant measurements don't create violations."""
        # Record compliant measurement
        monitor.record_measurement(
            sla_id="sla_availability",
            metric_type=SLAMetricType.AVAILABILITY,
            value=Decimal("99.95"),
        )
        
        violations = monitor.get_violations(sla_id="sla_availability")
        assert len(violations) == 0
    
    def test_violation_detection_at_risk(self, monitor):
        """Test detection of at-risk status."""
        # Record at-risk measurement
        monitor.record_measurement(
            sla_id="sla_availability",
            metric_type=SLAMetricType.AVAILABILITY,
            value=Decimal("99.7"),
        )
        
        violations = monitor.get_violations(sla_id="sla_availability")
        assert len(violations) == 1
        assert violations[0].severity == ViolationSeverity.LOW
    
    def test_violation_detection_violated(self, monitor):
        """Test detection of violations."""
        # Record violated measurement
        monitor.record_measurement(
            sla_id="sla_availability",
            metric_type=SLAMetricType.AVAILABILITY,
            value=Decimal("98.0"),
        )
        
        violations = monitor.get_violations(sla_id="sla_availability")
        assert len(violations) == 1
        assert violations[0].severity == ViolationSeverity.HIGH
        assert violations[0].actual_value == Decimal("98.0")
        assert violations[0].resolved is False
    
    def test_resolve_violation(self, monitor):
        """Test resolving a violation."""
        # Create violation
        monitor.record_measurement(
            sla_id="sla_availability",
            metric_type=SLAMetricType.AVAILABILITY,
            value=Decimal("98.0"),
        )
        
        violations = monitor.get_violations(sla_id="sla_availability")
        violation_id = violations[0].violation_id
        
        # Resolve it
        result = monitor.resolve_violation(violation_id, "System restored")
        assert result is True
        
        violation = monitor.get_violations()[0]
        assert violation.resolved is True
        assert violation.resolved_at is not None
        assert violation.notes == "System restored"
    
    def test_get_violations_filtered(self, monitor):
        """Test filtering violations."""
        # Create multiple violations
        monitor.record_measurement(
            sla_id="sla_availability",
            metric_type=SLAMetricType.AVAILABILITY,
            value=Decimal("99.7"),
            tenant_id="tenant_1",
        )
        monitor.record_measurement(
            sla_id="sla_availability",
            metric_type=SLAMetricType.AVAILABILITY,
            value=Decimal("98.0"),
            tenant_id="tenant_2",
        )
        
        # Filter by severity
        high_severity = monitor.get_violations(severity=ViolationSeverity.HIGH)
        assert len(high_severity) == 1
        
        # Filter by tenant
        tenant1_violations = monitor.get_violations(tenant_id="tenant_1")
        assert len(tenant1_violations) == 1
        
        # Filter by resolved status
        unresolved = monitor.get_violations(resolved=False)
        assert len(unresolved) == 2


class TestAlerts:
    """Test alert configuration and triggering."""
    
    @pytest.fixture
    def monitor(self):
        """Create monitor with SLA."""
        monitor = SLAMonitor()
        
        sla = SLA(
            sla_id="sla_test",
            name="Test SLA",
            status=SLAStatus.ACTIVE,
        )
        
        target = SLATarget(
            metric_type=SLAMetricType.AVAILABILITY,
            target_value=Decimal("99.9"),
            threshold_value=Decimal("99.5"),
            operator=">=",
        )
        sla.add_target(target)
        
        monitor.add_sla(sla)
        return monitor
    
    def test_add_alert_config(self, monitor):
        """Test adding alert configuration."""
        config = AlertConfig(
            config_id="alert_001",
            sla_id="sla_test",
            channels=[AlertChannel.EMAIL, AlertChannel.SLACK],
            severity_threshold=ViolationSeverity.MEDIUM,
            recipients=["admin@example.com"],
        )
        
        monitor.add_alert_config(config)
        assert config.config_id in monitor._alert_configs
    
    def test_alert_severity_threshold(self):
        """Test alert severity threshold logic."""
        config = AlertConfig(
            config_id="alert_001",
            sla_id="sla_test",
            channels=[AlertChannel.EMAIL],
            severity_threshold=ViolationSeverity.MEDIUM,
        )
        
        # Should alert for MEDIUM and above
        assert config.should_alert(ViolationSeverity.CRITICAL) is True
        assert config.should_alert(ViolationSeverity.HIGH) is True
        assert config.should_alert(ViolationSeverity.MEDIUM) is True
        
        # Should not alert for below threshold
        assert config.should_alert(ViolationSeverity.LOW) is False
        assert config.should_alert(ViolationSeverity.INFO) is False
    
    def test_alert_disabled(self):
        """Test disabled alerts."""
        config = AlertConfig(
            config_id="alert_001",
            sla_id="sla_test",
            channels=[AlertChannel.EMAIL],
            enabled=False,
        )
        
        assert config.should_alert(ViolationSeverity.CRITICAL) is False
    
    def test_alert_triggered_on_violation(self, monitor):
        """Test that alerts are triggered on violations."""
        alerts_triggered = []
        
        def test_handler(violation, config):
            alerts_triggered.append((violation.violation_id, config.config_id))
        
        # Register handler
        monitor.register_alert_handler(AlertChannel.EMAIL, test_handler)
        
        # Add alert config
        config = AlertConfig(
            config_id="alert_001",
            sla_id="sla_test",
            channels=[AlertChannel.EMAIL],
            severity_threshold=ViolationSeverity.MEDIUM,
        )
        monitor.add_alert_config(config)
        
        # Trigger violation
        monitor.record_measurement(
            sla_id="sla_test",
            metric_type=SLAMetricType.AVAILABILITY,
            value=Decimal("98.0"),
        )
        
        # Check alert was triggered
        assert len(alerts_triggered) == 1
    
    def test_alert_cooldown(self, monitor):
        """Test alert cooldown period."""
        alerts_triggered = []
        
        def test_handler(violation, config):
            alerts_triggered.append(violation.violation_id)
        
        monitor.register_alert_handler(AlertChannel.EMAIL, test_handler)
        
        # Add config with short cooldown
        config = AlertConfig(
            config_id="alert_001",
            sla_id="sla_test",
            channels=[AlertChannel.EMAIL],
            cooldown_minutes=30,
        )
        monitor.add_alert_config(config)
        
        # Trigger first violation
        monitor.record_measurement(
            sla_id="sla_test",
            metric_type=SLAMetricType.AVAILABILITY,
            value=Decimal("98.0"),
        )
        
        # Trigger second violation immediately (should be suppressed by cooldown)
        monitor.record_measurement(
            sla_id="sla_test",
            metric_type=SLAMetricType.AVAILABILITY,
            value=Decimal("97.0"),
        )
        
        # Only first alert should have been sent
        assert len(alerts_triggered) == 1


class TestComplianceReporting:
    """Test compliance reporting."""
    
    @pytest.fixture
    def monitor(self):
        """Create monitor with SLA and measurements."""
        monitor = SLAMonitor()
        
        sla = SLA(
            sla_id="sla_report",
            name="Report Test SLA",
            status=SLAStatus.ACTIVE,
        )
        
        # Add multiple targets
        sla.add_target(SLATarget(
            metric_type=SLAMetricType.AVAILABILITY,
            target_value=Decimal("99.9"),
            threshold_value=Decimal("99.5"),
            operator=">=",
        ))
        sla.add_target(SLATarget(
            metric_type=SLAMetricType.RESPONSE_TIME,
            target_value=Decimal("200"),
            threshold_value=Decimal("250"),
            operator="<=",
        ))
        
        monitor.add_sla(sla)
        return monitor
    
    def test_generate_compliance_report(self, monitor):
        """Test generating compliance report."""
        # Record measurements
        monitor.record_measurement(
            sla_id="sla_report",
            metric_type=SLAMetricType.AVAILABILITY,
            value=Decimal("99.95"),
        )
        monitor.record_measurement(
            sla_id="sla_report",
            metric_type=SLAMetricType.RESPONSE_TIME,
            value=Decimal("180"),
        )
        
        # Generate report
        start = datetime.utcnow() - timedelta(hours=1)
        end = datetime.utcnow()
        
        report = monitor.generate_compliance_report(
            sla_id="sla_report",
            start_time=start,
            end_time=end,
        )
        
        assert report.report_id is not None
        assert report.overall_status == ComplianceStatus.COMPLIANT
        assert len(report.target_results) == 2
        assert report.measurements_count == 2
        assert report.violation_count == 0
    
    def test_report_with_violations(self, monitor):
        """Test report with violations."""
        # Record violating measurement
        monitor.record_measurement(
            sla_id="sla_report",
            metric_type=SLAMetricType.AVAILABILITY,
            value=Decimal("98.0"),
        )
        
        start = datetime.utcnow() - timedelta(hours=1)
        end = datetime.utcnow()
        
        report = monitor.generate_compliance_report(
            sla_id="sla_report",
            start_time=start,
            end_time=end,
        )
        
        assert report.overall_status == ComplianceStatus.VIOLATED
        assert report.violation_count == 1


class TestStatistics:
    """Test monitoring statistics."""
    
    def test_get_statistics(self):
        """Test getting monitoring statistics."""
        monitor = SLAMonitor()
        
        # Add SLAs
        for i in range(3):
            sla = SLA(
                sla_id=f"sla_{i}",
                name=f"SLA {i}",
                status=SLAStatus.ACTIVE,
            )
            sla.add_target(SLATarget(
                metric_type=SLAMetricType.AVAILABILITY,
                target_value=Decimal("99.9"),
                threshold_value=Decimal("99.5"),
            ))
            monitor.add_sla(sla)
        
        # Record measurements (some violating)
        monitor.record_measurement(
            sla_id="sla_0",
            metric_type=SLAMetricType.AVAILABILITY,
            value=Decimal("99.95"),
        )
        monitor.record_measurement(
            sla_id="sla_1",
            metric_type=SLAMetricType.AVAILABILITY,
            value=Decimal("98.0"),
        )
        
        # Get statistics
        stats = monitor.get_statistics()
        
        assert stats["total_slas"] == 3
        assert stats["active_slas"] == 3
        assert stats["total_measurements"] == 2
        assert stats["total_violations"] == 1
        assert stats["violations_by_severity"][ViolationSeverity.HIGH.value] == 1
    
    def test_statistics_filtered_by_tenant(self):
        """Test statistics filtered by tenant."""
        monitor = SLAMonitor()
        
        # Add SLAs for different tenants
        sla1 = SLA(sla_id="sla_1", name="SLA 1", tenant_id="tenant_1")
        sla2 = SLA(sla_id="sla_2", name="SLA 2", tenant_id="tenant_2")
        
        monitor.add_sla(sla1)
        monitor.add_sla(sla2)
        
        # Get tenant-specific stats
        stats = monitor.get_statistics(tenant_id="tenant_1")
        
        assert stats["total_slas"] == 1
