"""
Tests for compliance and reporting system.
"""

import pytest
from datetime import datetime, timedelta

from mayskull.core.enterprise.compliance import (
    ComplianceManager,
    AuditEvent,
    AuditEventType,
    AuditSeverity,
    ComplianceRequirement,
    ComplianceFramework,
    ComplianceStatus,
    ComplianceCheck,
    DataRetentionPolicy,
    DataClassification,
    DataRecord,
    RetentionStatus,
    ComplianceReport,
)


class TestAuditTrail:
    """Test audit trail functionality."""
    
    @pytest.fixture
    def manager(self):
        """Create compliance manager."""
        return ComplianceManager()
    
    def test_log_audit_event(self, manager):
        """Test logging audit event."""
        event = manager.log_audit_event(
            event_type=AuditEventType.ACCESS,
            actor_id="user_123",
            action="view_document",
            resource_type="document",
            resource_id="doc_456",
            result="success",
            severity=AuditSeverity.INFO,
        )
        
        assert event.event_id is not None
        assert event.actor_id == "user_123"
        assert event.action == "view_document"
    
    def test_get_audit_events_all(self, manager):
        """Test getting all audit events."""
        manager.log_audit_event(
            event_type=AuditEventType.ACCESS,
            actor_id="user_123",
            action="view",
        )
        manager.log_audit_event(
            event_type=AuditEventType.MODIFICATION,
            actor_id="user_456",
            action="edit",
        )
        
        events = manager.get_audit_events()
        assert len(events) == 2
    
    def test_get_audit_events_filtered_by_type(self, manager):
        """Test filtering events by type."""
        manager.log_audit_event(
            event_type=AuditEventType.ACCESS,
            actor_id="user_123",
            action="view",
        )
        manager.log_audit_event(
            event_type=AuditEventType.MODIFICATION,
            actor_id="user_123",
            action="edit",
        )
        
        access_events = manager.get_audit_events(event_type=AuditEventType.ACCESS)
        assert len(access_events) == 1
        assert access_events[0].event_type == AuditEventType.ACCESS
    
    def test_get_audit_events_filtered_by_actor(self, manager):
        """Test filtering events by actor."""
        manager.log_audit_event(
            event_type=AuditEventType.ACCESS,
            actor_id="user_123",
            action="view",
        )
        manager.log_audit_event(
            event_type=AuditEventType.ACCESS,
            actor_id="user_456",
            action="view",
        )
        
        user_events = manager.get_audit_events(actor_id="user_123")
        assert len(user_events) == 1
        assert user_events[0].actor_id == "user_123"
    
    def test_get_audit_events_filtered_by_severity(self, manager):
        """Test filtering events by severity."""
        manager.log_audit_event(
            event_type=AuditEventType.ACCESS,
            actor_id="user_123",
            action="view",
            severity=AuditSeverity.INFO,
        )
        manager.log_audit_event(
            event_type=AuditEventType.DELETION,
            actor_id="user_123",
            action="delete",
            severity=AuditSeverity.HIGH,
        )
        
        high_severity = manager.get_audit_events(severity=AuditSeverity.HIGH)
        assert len(high_severity) == 1
        assert high_severity[0].severity == AuditSeverity.HIGH
    
    def test_get_audit_events_filtered_by_time(self, manager):
        """Test filtering events by time."""
        now = datetime.utcnow()
        
        event1 = manager.log_audit_event(
            event_type=AuditEventType.ACCESS,
            actor_id="user_123",
            action="view",
        )
        event1.timestamp = now - timedelta(hours=2)
        
        event2 = manager.log_audit_event(
            event_type=AuditEventType.ACCESS,
            actor_id="user_123",
            action="view",
        )
        
        recent = manager.get_audit_events(start_time=now - timedelta(hours=1))
        assert len(recent) == 1
    
    def test_audit_event_hash(self, manager):
        """Test audit event hash generation."""
        event = manager.log_audit_event(
            event_type=AuditEventType.ACCESS,
            actor_id="user_123",
            action="view",
        )
        
        hash1 = event.hash()
        assert hash1 is not None
        assert len(hash1) == 64  # SHA-256 hex digest
    
    def test_verify_audit_integrity(self, manager):
        """Test audit trail integrity verification."""
        manager.log_audit_event(
            event_type=AuditEventType.ACCESS,
            actor_id="user_123",
            action="view",
        )
        
        assert manager.verify_audit_integrity() is True


class TestComplianceRequirements:
    """Test compliance requirements management."""
    
    @pytest.fixture
    def manager(self):
        """Create compliance manager."""
        return ComplianceManager()
    
    def test_add_requirement(self, manager):
        """Test adding compliance requirement."""
        requirement = ComplianceRequirement(
            requirement_id="req_001",
            framework=ComplianceFramework.SOC2,
            title="Access Control",
            description="Implement role-based access control",
            control_id="CC6.1",
            mandatory=True,
        )
        
        manager.add_requirement(requirement)
        
        retrieved = manager.get_requirement("req_001")
        assert retrieved is not None
        assert retrieved.title == "Access Control"
    
    def test_list_requirements_all(self, manager):
        """Test listing all requirements."""
        req1 = ComplianceRequirement(
            requirement_id="req_001",
            framework=ComplianceFramework.SOC2,
            title="Access Control",
            description="Test",
            control_id="CC6.1",
        )
        req2 = ComplianceRequirement(
            requirement_id="req_002",
            framework=ComplianceFramework.GDPR,
            title="Data Protection",
            description="Test",
            control_id="Art.5",
        )
        
        manager.add_requirement(req1)
        manager.add_requirement(req2)
        
        all_reqs = manager.list_requirements()
        assert len(all_reqs) == 2
    
    def test_list_requirements_by_framework(self, manager):
        """Test filtering requirements by framework."""
        req1 = ComplianceRequirement(
            requirement_id="req_001",
            framework=ComplianceFramework.SOC2,
            title="Test",
            description="Test",
            control_id="CC6.1",
        )
        req2 = ComplianceRequirement(
            requirement_id="req_002",
            framework=ComplianceFramework.GDPR,
            title="Test",
            description="Test",
            control_id="Art.5",
        )
        
        manager.add_requirement(req1)
        manager.add_requirement(req2)
        
        soc2_reqs = manager.list_requirements(framework=ComplianceFramework.SOC2)
        assert len(soc2_reqs) == 1
        assert soc2_reqs[0].framework == ComplianceFramework.SOC2
    
    def test_list_requirements_mandatory_only(self, manager):
        """Test filtering mandatory requirements."""
        req1 = ComplianceRequirement(
            requirement_id="req_001",
            framework=ComplianceFramework.SOC2,
            title="Test",
            description="Test",
            control_id="CC6.1",
            mandatory=True,
        )
        req2 = ComplianceRequirement(
            requirement_id="req_002",
            framework=ComplianceFramework.SOC2,
            title="Test",
            description="Test",
            control_id="CC6.2",
            mandatory=False,
        )
        
        manager.add_requirement(req1)
        manager.add_requirement(req2)
        
        mandatory = manager.list_requirements(mandatory_only=True)
        assert len(mandatory) == 1
        assert mandatory[0].mandatory is True


class TestComplianceChecks:
    """Test compliance checking."""
    
    @pytest.fixture
    def manager(self):
        """Create compliance manager with requirement."""
        mgr = ComplianceManager()
        
        requirement = ComplianceRequirement(
            requirement_id="req_001",
            framework=ComplianceFramework.SOC2,
            title="Access Control",
            description="Test",
            control_id="CC6.1",
        )
        mgr.add_requirement(requirement)
        
        return mgr
    
    def test_perform_check_compliant(self, manager):
        """Test performing compliant check."""
        check = manager.perform_check(
            requirement_id="req_001",
            checked_by="auditor_123",
            status=ComplianceStatus.COMPLIANT,
            findings=[],
            evidence=["access_control_config.json"],
        )
        
        assert check.check_id is not None
        assert check.status == ComplianceStatus.COMPLIANT
        assert check.remediation_needed is False
    
    def test_perform_check_non_compliant(self, manager):
        """Test performing non-compliant check."""
        check = manager.perform_check(
            requirement_id="req_001",
            checked_by="auditor_123",
            status=ComplianceStatus.NON_COMPLIANT,
            findings=["Missing role definitions"],
        )
        
        assert check.status == ComplianceStatus.NON_COMPLIANT
        assert check.remediation_needed is True
        assert len(check.findings) == 1
    
    def test_check_creates_audit_event(self, manager):
        """Test that compliance check creates audit event."""
        initial_events = len(manager.get_audit_events())
        
        manager.perform_check(
            requirement_id="req_001",
            checked_by="auditor_123",
            status=ComplianceStatus.COMPLIANT,
        )
        
        events = manager.get_audit_events()
        assert len(events) == initial_events + 1
    
    def test_get_checks_filtered_by_status(self, manager):
        """Test filtering checks by status."""
        manager.perform_check(
            requirement_id="req_001",
            checked_by="auditor_123",
            status=ComplianceStatus.COMPLIANT,
        )
        manager.perform_check(
            requirement_id="req_001",
            checked_by="auditor_123",
            status=ComplianceStatus.NON_COMPLIANT,
        )
        
        non_compliant = manager.get_checks(status=ComplianceStatus.NON_COMPLIANT)
        assert len(non_compliant) == 1


class TestDataRetention:
    """Test data retention functionality."""
    
    @pytest.fixture
    def manager(self):
        """Create compliance manager with policy."""
        mgr = ComplianceManager()
        
        policy = DataRetentionPolicy(
            policy_id="policy_001",
            name="PII Retention",
            data_type="user_data",
            classification=DataClassification.PII,
            retention_days=90,
            auto_delete=True,
        )
        mgr.add_retention_policy(policy)
        
        return mgr
    
    def test_add_retention_policy(self, manager):
        """Test adding retention policy."""
        policy = manager.get_retention_policy("policy_001")
        assert policy is not None
        assert policy.name == "PII Retention"
    
    def test_list_retention_policies(self, manager):
        """Test listing retention policies."""
        policies = manager.list_retention_policies()
        assert len(policies) == 1
    
    def test_register_data_record(self, manager):
        """Test registering data record."""
        record = manager.register_data_record(
            data_type="user_data",
            classification=DataClassification.PII,
            policy_id="policy_001",
        )
        
        assert record.record_id is not None
        assert record.status == RetentionStatus.ACTIVE
    
    def test_get_data_records_filtered(self, manager):
        """Test filtering data records."""
        manager.register_data_record(
            data_type="user_data",
            classification=DataClassification.PII,
            policy_id="policy_001",
        )
        manager.register_data_record(
            data_type="log_data",
            classification=DataClassification.INTERNAL,
            policy_id="policy_001",
        )
        
        pii_records = manager.get_data_records(classification=DataClassification.PII)
        assert len(pii_records) == 1
    
    def test_process_retention_archives_expired(self, manager):
        """Test processing retention archives expired data."""
        record = manager.register_data_record(
            data_type="user_data",
            classification=DataClassification.PII,
            policy_id="policy_001",
        )
        
        # Make record old
        record.created_at = datetime.utcnow() - timedelta(days=100)
        
        results = manager.process_retention()
        
        assert results["archived"] == 1
        assert record.status == RetentionStatus.ARCHIVED
    
    def test_process_retention_schedules_deletion(self, manager):
        """Test processing retention schedules deletion."""
        record = manager.register_data_record(
            data_type="user_data",
            classification=DataClassification.PII,
            policy_id="policy_001",
        )
        
        # Make record old and archived
        record.created_at = datetime.utcnow() - timedelta(days=100)
        record.status = RetentionStatus.ARCHIVED
        
        results = manager.process_retention()
        
        assert results["scheduled"] == 1
        assert record.status == RetentionStatus.PENDING_DELETION
    
    def test_process_retention_respects_legal_hold(self, manager):
        """Test that legal hold prevents processing."""
        record = manager.register_data_record(
            data_type="user_data",
            classification=DataClassification.PII,
            policy_id="policy_001",
        )
        
        # Make record old and put on legal hold
        record.created_at = datetime.utcnow() - timedelta(days=100)
        record.legal_hold = True
        
        results = manager.process_retention()
        
        assert results["archived"] == 0
        assert record.status == RetentionStatus.ACTIVE


class TestComplianceReporting:
    """Test compliance reporting."""
    
    @pytest.fixture
    def manager(self):
        """Create compliance manager with data."""
        mgr = ComplianceManager()
        
        # Add requirements
        req1 = ComplianceRequirement(
            requirement_id="req_001",
            framework=ComplianceFramework.SOC2,
            title="Access Control",
            description="Test",
            control_id="CC6.1",
        )
        req2 = ComplianceRequirement(
            requirement_id="req_002",
            framework=ComplianceFramework.SOC2,
            title="Encryption",
            description="Test",
            control_id="CC6.2",
        )
        
        mgr.add_requirement(req1)
        mgr.add_requirement(req2)
        
        # Add checks
        mgr.perform_check("req_001", "auditor", ComplianceStatus.COMPLIANT)
        mgr.perform_check("req_002", "auditor", ComplianceStatus.NON_COMPLIANT, 
                         findings=["Weak encryption"])
        
        return mgr
    
    def test_generate_compliance_report(self, manager):
        """Test generating compliance report."""
        report = manager.generate_compliance_report(
            framework=ComplianceFramework.SOC2,
            period_start=datetime.utcnow() - timedelta(days=30),
            period_end=datetime.utcnow(),
            generated_by="system",
        )
        
        assert report.report_id is not None
        assert report.framework == ComplianceFramework.SOC2
        assert report.total_requirements == 2
        assert report.compliant_count == 1
        assert report.non_compliant_count == 1
    
    def test_report_compliance_rate(self, manager):
        """Test compliance rate calculation."""
        report = manager.generate_compliance_report(
            framework=ComplianceFramework.SOC2,
            period_start=datetime.utcnow() - timedelta(days=30),
            period_end=datetime.utcnow(),
        )
        
        rate = report.compliance_rate()
        assert rate == 50.0  # 1/2 = 50%
    
    def test_report_overall_status(self, manager):
        """Test report overall status determination."""
        report = manager.generate_compliance_report(
            framework=ComplianceFramework.SOC2,
            period_start=datetime.utcnow() - timedelta(days=30),
            period_end=datetime.utcnow(),
        )
        
        # Has non-compliant items
        assert report.overall_status == ComplianceStatus.NON_COMPLIANT
    
    def test_list_reports(self, manager):
        """Test listing reports."""
        manager.generate_compliance_report(
            framework=ComplianceFramework.SOC2,
            period_start=datetime.utcnow() - timedelta(days=30),
            period_end=datetime.utcnow(),
        )
        
        reports = manager.list_reports()
        assert len(reports) == 1


class TestStatistics:
    """Test compliance statistics."""
    
    def test_get_statistics(self):
        """Test getting comprehensive statistics."""
        manager = ComplianceManager()
        
        # Add audit events
        manager.log_audit_event(
            event_type=AuditEventType.ACCESS,
            actor_id="user_123",
            action="view",
        )
        manager.log_audit_event(
            event_type=AuditEventType.MODIFICATION,
            actor_id="user_123",
            action="edit",
        )
        
        # Add requirements
        req = ComplianceRequirement(
            requirement_id="req_001",
            framework=ComplianceFramework.SOC2,
            title="Test",
            description="Test",
            control_id="CC6.1",
        )
        manager.add_requirement(req)
        
        # Add checks
        manager.perform_check("req_001", "auditor", ComplianceStatus.COMPLIANT)
        
        # Add retention policy and records
        policy = DataRetentionPolicy(
            policy_id="policy_001",
            name="Test Policy",
            data_type="test",
            classification=DataClassification.INTERNAL,
            retention_days=90,
        )
        manager.add_retention_policy(policy)
        manager.register_data_record("test", DataClassification.INTERNAL, "policy_001")
        
        # Get statistics
        stats = manager.get_statistics()
        
        assert stats["audit"]["total_events"] == 3  # 2 manual + 1 from perform_check
        assert stats["compliance"]["total_requirements"] == 1
        assert stats["compliance"]["total_checks"] == 1
        assert stats["retention"]["total_records"] == 1
        assert stats["retention"]["total_policies"] == 1
