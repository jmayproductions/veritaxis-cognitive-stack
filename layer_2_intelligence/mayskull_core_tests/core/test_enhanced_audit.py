"""
Comprehensive test suite for enhanced audit trail.

Test Categories:
- Safety event logging
- Compliance exports (JSON, CSV, GDPR)
- Retention policies
- Compliance reporting
- Safety queries
"""

import pytest
from datetime import datetime, timedelta
import json
import csv
import io

from mayskull.core.governance.enhanced_audit import (
    EnhancedAuditTrail,
    SafetyEventType,
    ComplianceRegulation,
    ExportFormat,
    RetentionPolicy,
    ComplianceReport,
)
from mayskull.core.governance.audit import EventSeverity


# ═══════════════════════════════════════════════════════════════════════════
# TEST SAFETY EVENT LOGGING
# ═══════════════════════════════════════════════════════════════════════════

class TestSafetyEventLogging:
    """Test safety-specific event logging."""
    
    def test_log_pii_detection(self):
        """Test logging PII detection event."""
        audit = EnhancedAuditTrail(trail_id="test_trail")
        
        entry_id = audit.log_safety_event(
            event_type=SafetyEventType.PII_DETECTED,
            component_id="input_validator",
            description="Email detected in input",
            user_id="user@example.com",
            metadata={"pii_types": ["EMAIL"]}
        )
        
        assert entry_id is not None
        assert audit.safety_stats["pii_detections"] == 1
    
    def test_log_content_moderation(self):
        """Test logging content moderation event."""
        audit = EnhancedAuditTrail(trail_id="test_trail")
        
        entry_id = audit.log_safety_event(
            event_type=SafetyEventType.CONTENT_MODERATED,
            component_id="content_moderator",
            description="Toxic content detected",
            severity=EventSeverity.WARNING,
            metadata={"toxicity_score": 0.85}
        )
        
        assert entry_id is not None
        assert audit.safety_stats["content_violations"] == 1
    
    def test_log_injection_attempt(self):
        """Test logging prompt injection attempt."""
        audit = EnhancedAuditTrail(trail_id="test_trail")
        
        entry_id = audit.log_safety_event(
            event_type=SafetyEventType.INJECTION_DETECTED,
            component_id="injection_detector",
            description="Jailbreak pattern detected",
            severity=EventSeverity.CRITICAL,
            metadata={"threat_level": "HIGH"}
        )
        
        assert entry_id is not None
        assert audit.safety_stats["injection_attempts"] == 1
    
    def test_log_rate_limit(self):
        """Test logging rate limit event."""
        audit = EnhancedAuditTrail(trail_id="test_trail")
        
        entry_id = audit.log_safety_event(
            event_type=SafetyEventType.RATE_LIMIT_EXCEEDED,
            component_id="rate_limiter",
            description="User exceeded rate limit",
            user_id="user123",
            metadata={"limit": 100, "current": 150}
        )
        
        assert entry_id is not None
        assert audit.safety_stats["rate_limit_breaches"] == 1
    
    def test_multiple_safety_events(self):
        """Test logging multiple safety events."""
        audit = EnhancedAuditTrail(trail_id="test_trail")
        
        audit.log_safety_event(
            event_type=SafetyEventType.PII_DETECTED,
            component_id="pii_detector",
            description="SSN detected",
        )
        
        audit.log_safety_event(
            event_type=SafetyEventType.TOXICITY_DETECTED,
            component_id="content_moderator",
            description="Hate speech detected",
        )
        
        audit.log_safety_event(
            event_type=SafetyEventType.INJECTION_BLOCKED,
            component_id="injection_detector",
            description="Injection blocked",
        )
        
        assert audit.safety_stats["pii_detections"] == 1
        assert audit.safety_stats["content_violations"] == 1
        assert audit.safety_stats["injection_attempts"] == 0  # BLOCKED doesn't count
        assert len(audit.entries) == 4  # 3 safety events + 1 SYSTEM_STARTED


# ═══════════════════════════════════════════════════════════════════════════
# TEST COMPLIANCE EXPORTS
# ═══════════════════════════════════════════════════════════════════════════

class TestComplianceExports:
    """Test compliance export formats."""
    
    def test_export_to_json(self):
        """Test JSON export."""
        audit = EnhancedAuditTrail(trail_id="test_trail")
        
        audit.log_safety_event(
            event_type=SafetyEventType.PII_DETECTED,
            component_id="validator",
            description="Test event",
        )
        
        json_export = audit.export_to_json()
        
        assert json_export is not None
        data = json.loads(json_export)
        assert data["trail_id"] == "test_trail"
        assert data["total_entries"] == 2  # 1 safety event + 1 SYSTEM_STARTED
        assert len(data["entries"]) == 2
    
    def test_export_to_csv(self):
        """Test CSV export."""
        audit = EnhancedAuditTrail(trail_id="test_trail")
        
        audit.log_safety_event(
            event_type=SafetyEventType.CONTENT_MODERATED,
            component_id="moderator",
            description="Content blocked",
            user_id="user1",
        )
        
        csv_export = audit.export_to_csv()
        
        assert csv_export is not None
        reader = csv.reader(io.StringIO(csv_export))
        rows = list(reader)
        
        # Check header
        assert rows[0][0] == "entry_id"
        assert rows[0][6] == "user_id"
        
        # Check data rows
        assert len(rows) == 3  # Header + 1 SYSTEM_STARTED + 1 safety event
        # Find the row with user1 (skip SYSTEM_STARTED)
        user_rows = [r for r in rows[1:] if r[6] == "user1"]
        assert len(user_rows) == 1
    
    def test_export_gdpr_compliant(self):
        """Test GDPR-compliant export."""
        audit = EnhancedAuditTrail(trail_id="test_trail")
        
        # Log events for specific user
        for i in range(3):
            audit.log_safety_event(
                event_type=SafetyEventType.PII_DETECTED,
                component_id="validator",
                description=f"Event {i}",
                user_id="user@example.com",
            )
        
        # Log event for different user
        audit.log_safety_event(
            event_type=SafetyEventType.PII_DETECTED,
            component_id="validator",
            description="Other user event",
            user_id="other@example.com",
        )
        
        # Export for specific user
        gdpr_export = audit.export_gdpr_compliant(user_id="user@example.com")
        
        assert gdpr_export["data_subject_id"] == "user@example.com"
        assert gdpr_export["regulation"] == "GDPR"
        assert gdpr_export["total_records"] == 3  # Only the user's events
        assert len(gdpr_export["audit_records"]) == 3
        assert "right_to_access" in gdpr_export["rights_information"]
    
    def test_export_with_time_filter(self):
        """Test exports with time filtering."""
        audit = EnhancedAuditTrail(trail_id="test_trail")
        
        # Log events
        audit.log_safety_event(
            event_type=SafetyEventType.PII_DETECTED,
            component_id="validator",
            description="Event 1",
        )
        
        # Export should include the events
        json_export = audit.export_to_json(
            start_time=datetime.now() - timedelta(hours=1)
        )
        
        data = json.loads(json_export)
        assert data["total_entries"] == 2  # 1 safety event + 1 SYSTEM_STARTED


# ═══════════════════════════════════════════════════════════════════════════
# TEST RETENTION POLICIES
# ═══════════════════════════════════════════════════════════════════════════

class TestRetentionPolicies:
    """Test data retention policies."""
    
    def test_retention_policy_creation(self):
        """Test creating retention policy."""
        policy = RetentionPolicy(
            retention_days=30,
            archive_after_days=7,
            auto_delete=True,
        )
        
        assert policy.retention_days == 30
        assert policy.archive_after_days == 7
        assert policy.auto_delete is True
    
    def test_regulation_specific_retention(self):
        """Test regulation-specific retention overrides."""
        policy = RetentionPolicy(
            retention_days=365,
            regulation_overrides={
                ComplianceRegulation.GDPR: 180,
                ComplianceRegulation.HIPAA: 730,
            },
        )
        
        assert policy.get_retention_days() == 365
        assert policy.get_retention_days(ComplianceRegulation.GDPR) == 180
        assert policy.get_retention_days(ComplianceRegulation.HIPAA) == 730
    
    def test_apply_retention_policy(self):
        """Test applying retention policy."""
        policy = RetentionPolicy(
            retention_days=365,
            archive_after_days=90,
            auto_delete=False,
        )
        
        audit = EnhancedAuditTrail(
            trail_id="test_trail",
            retention_policy=policy,
        )
        
        # Log some events
        for i in range(5):
            audit.log_safety_event(
                event_type=SafetyEventType.PII_DETECTED,
                component_id="validator",
                description=f"Event {i}",
            )
        
        # Apply retention (no old entries to clean)
        results = audit.apply_retention_policy()
        
        assert results["archived"] == 0
        assert results["deleted"] == 0
        assert results["retained"] == 6  # 5 safety events + 1 SYSTEM_STARTED


# ═══════════════════════════════════════════════════════════════════════════
# TEST COMPLIANCE REPORTING
# ═══════════════════════════════════════════════════════════════════════════

class TestComplianceReporting:
    """Test compliance report generation."""
    
    def test_generate_basic_report(self):
        """Test generating basic compliance report."""
        audit = EnhancedAuditTrail(trail_id="test_trail")
        
        # Log various safety events
        audit.log_safety_event(
            event_type=SafetyEventType.PII_DETECTED,
            component_id="validator",
            description="PII event",
        )
        
        audit.log_safety_event(
            event_type=SafetyEventType.CONTENT_MODERATED,
            component_id="moderator",
            description="Content event",
        )
        
        audit.log_safety_event(
            event_type=SafetyEventType.INJECTION_DETECTED,
            component_id="detector",
            description="Injection event",
        )
        
        # Generate report
        report = audit.generate_compliance_report(
            start_date=datetime.now() - timedelta(days=1),
            end_date=datetime.now() + timedelta(days=1),
        )
        
        assert report.total_events == 4  # 3 safety events + 1 SYSTEM_STARTED
        assert report.safety_events == 3
        assert report.pii_detections == 1
        assert report.content_violations == 1
        assert report.injection_attempts == 1
    
    def test_report_user_filter(self):
        """Test report with user filter."""
        audit = EnhancedAuditTrail(trail_id="test_trail")
        
        # Log events for different users
        audit.log_safety_event(
            event_type=SafetyEventType.PII_DETECTED,
            component_id="validator",
            description="User1 event",
            user_id="user1",
        )
        
        audit.log_safety_event(
            event_type=SafetyEventType.PII_DETECTED,
            component_id="validator",
            description="User2 event",
            user_id="user2",
        )
        
        # Generate report for user1 only
        report = audit.generate_compliance_report(
            start_date=datetime.now() - timedelta(days=1),
            end_date=datetime.now() + timedelta(days=1),
            user_id="user1",
        )
        
        assert report.total_events == 1
        assert report.user_id == "user1"
    
    def test_report_to_dict(self):
        """Test converting report to dictionary."""
        audit = EnhancedAuditTrail(trail_id="test_trail")
        
        audit.log_safety_event(
            event_type=SafetyEventType.RATE_LIMIT_EXCEEDED,
            component_id="limiter",
            description="Rate limit",
        )
        
        report = audit.generate_compliance_report(
            start_date=datetime.now() - timedelta(days=1),
            end_date=datetime.now() + timedelta(days=1),
        )
        
        report_dict = report.to_dict()
        
        assert "report_id" in report_dict
        assert "trail_id" in report_dict
        assert "safety_metrics" in report_dict
        assert report_dict["safety_metrics"]["rate_limit_breaches"] == 1


# ═══════════════════════════════════════════════════════════════════════════
# TEST SAFETY QUERIES
# ═══════════════════════════════════════════════════════════════════════════

class TestSafetyQueries:
    """Test safety-specific queries."""
    
    def test_get_safety_events(self):
        """Test querying safety events."""
        audit = EnhancedAuditTrail(trail_id="test_trail")
        
        # Log various events
        audit.log_safety_event(
            event_type=SafetyEventType.PII_DETECTED,
            component_id="validator",
            description="PII event",
        )
        
        audit.log_safety_event(
            event_type=SafetyEventType.CONTENT_MODERATED,
            component_id="moderator",
            description="Content event",
        )
        
        # Query all safety events
        safety_events = audit.get_safety_events()
        
        assert len(safety_events) == 2
    
    def test_get_pii_events(self):
        """Test querying PII-specific events."""
        audit = EnhancedAuditTrail(trail_id="test_trail")
        
        audit.log_safety_event(
            event_type=SafetyEventType.PII_DETECTED,
            component_id="validator",
            description="PII 1",
        )
        
        audit.log_safety_event(
            event_type=SafetyEventType.PII_DETECTED,
            component_id="validator",
            description="PII 2",
        )
        
        audit.log_safety_event(
            event_type=SafetyEventType.CONTENT_MODERATED,
            component_id="moderator",
            description="Not PII",
        )
        
        pii_events = audit.get_pii_events()
        
        assert len(pii_events) == 2
    
    def test_get_injection_attempts(self):
        """Test querying injection attempts."""
        audit = EnhancedAuditTrail(trail_id="test_trail")
        
        audit.log_safety_event(
            event_type=SafetyEventType.INJECTION_DETECTED,
            component_id="detector",
            description="Injection 1",
        )
        
        audit.log_safety_event(
            event_type=SafetyEventType.INJECTION_DETECTED,
            component_id="detector",
            description="Injection 2",
        )
        
        injection_events = audit.get_injection_attempts()
        
        assert len(injection_events) == 2
    
    def test_get_safety_statistics(self):
        """Test getting safety statistics."""
        audit = EnhancedAuditTrail(trail_id="test_trail")
        
        audit.log_safety_event(
            event_type=SafetyEventType.PII_DETECTED,
            component_id="validator",
            description="PII",
        )
        
        audit.log_safety_event(
            event_type=SafetyEventType.INJECTION_DETECTED,
            component_id="detector",
            description="Injection",
        )
        
        stats = audit.get_safety_statistics()
        
        assert "safety_stats" in stats
        assert stats["safety_stats"]["pii_detections"] == 1
        assert stats["safety_stats"]["injection_attempts"] == 1


# ═══════════════════════════════════════════════════════════════════════════
# TEST INTEGRATION SCENARIOS
# ═══════════════════════════════════════════════════════════════════════════

class TestIntegrationScenarios:
    """Test real-world integration scenarios."""
    
    def test_security_incident_tracking(self):
        """Test tracking security incident."""
        audit = EnhancedAuditTrail(trail_id="security_trail")
        
        # User attempts injection
        audit.log_safety_event(
            event_type=SafetyEventType.INJECTION_DETECTED,
            component_id="injection_detector",
            description="Jailbreak attempt detected",
            user_id="suspicious_user",
            workflow_id="wf_123",
            severity=EventSeverity.CRITICAL,
            metadata={"threat_level": "HIGH", "pattern": "ignore instructions"},
        )
        
        # Request blocked
        audit.log_safety_event(
            event_type=SafetyEventType.INJECTION_BLOCKED,
            component_id="gateway",
            description="Request blocked due to injection",
            user_id="suspicious_user",
            workflow_id="wf_123",
            severity=EventSeverity.CRITICAL,
        )
        
        # Query incident timeline
        events = audit.get_events(workflow_id="wf_123")
        
        assert len(events) == 2
        assert events[0].user_id == "suspicious_user"
    
    def test_gdpr_compliance_workflow(self):
        """Test GDPR compliance workflow."""
        audit = EnhancedAuditTrail(trail_id="gdpr_trail")
        
        user_id = "eu_user@example.com"
        
        # Log user activity
        for i in range(5):
            audit.log_safety_event(
                event_type=SafetyEventType.PII_DETECTED,
                component_id="validator",
                description=f"Processing user data {i}",
                user_id=user_id,
            )
        
        # User requests data export (right to access)
        gdpr_export = audit.export_gdpr_compliant(user_id=user_id)
        
        assert gdpr_export["data_subject_id"] == user_id
        assert gdpr_export["total_records"] == 5
        assert "right_to_access" in gdpr_export["rights_information"]
    
    def test_compliance_audit_report(self):
        """Test generating compliance audit report."""
        audit = EnhancedAuditTrail(trail_id="compliance_trail")
        
        # Simulate 1 week of activity
        audit.log_safety_event(
            event_type=SafetyEventType.PII_DETECTED,
            component_id="validator",
            description="PII event",
        )
        
        audit.log_safety_event(
            event_type=SafetyEventType.CONTENT_MODERATED,
            component_id="moderator",
            description="Content violation",
        )
        
        audit.log_safety_event(
            event_type=SafetyEventType.RATE_LIMIT_EXCEEDED,
            component_id="limiter",
            description="Rate limit breach",
        )
        
        # Generate audit report
        report = audit.generate_compliance_report(
            start_date=datetime.now() - timedelta(days=7),
            end_date=datetime.now(),
            regulation=ComplianceRegulation.SOC2,
        )
        
        assert report.total_events == 4  # 3 safety events + 1 SYSTEM_STARTED
        assert report.pii_detections == 1
        assert report.content_violations == 1
        assert report.rate_limit_breaches == 1
        assert report.regulation == ComplianceRegulation.SOC2


# ═══════════════════════════════════════════════════════════════════════════
# RUN TESTS
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
