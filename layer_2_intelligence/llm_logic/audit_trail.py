"""
Audit Trail System - Comprehensive Logging and Compliance
==========================================================

Centralized audit logging for all LLM operations with:
- Complete request/response logging
- Search and filtering capabilities
- Compliance reporting (GDPR, CCPA, SOC2)
- Data retention policies
- Export functionality
- Privacy controls

Author: Veritaxis
Date: 2025
"""

import sqlite3
import json
import hashlib
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
from enum import Enum
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EventType(Enum):
    """Types of audit events."""
    REQUEST = "request"
    RESPONSE = "response"
    ERROR = "error"
    PII_DETECTION = "pii_detection"
    CONTENT_MODERATION = "content_moderation"
    COST_ALERT = "cost_alert"
    CIRCUIT_BREAKER = "circuit_breaker"
    PROVIDER_FAILOVER = "provider_failover"
    AUTHENTICATION = "authentication"
    CONFIGURATION_CHANGE = "configuration_change"


class SeverityLevel(Enum):
    """Severity levels for audit events."""
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class AuditEvent:
    """Represents a single audit event."""
    event_id: str
    timestamp: datetime
    event_type: EventType
    severity: SeverityLevel
    user_id: Optional[str]
    session_id: Optional[str]
    request_id: Optional[str]
    model: Optional[str]
    provider: Optional[str]
    input_hash: Optional[str]  # Hash of input for privacy
    output_hash: Optional[str]  # Hash of output
    input_tokens: int = 0
    output_tokens: int = 0
    cost: float = 0.0
    latency_ms: float = 0.0
    pii_detected: int = 0
    content_flagged: bool = False
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage."""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        data['event_type'] = self.event_type.value
        data['severity'] = self.severity.value
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AuditEvent':
        """Create from dictionary."""
        data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        data['event_type'] = EventType(data['event_type'])
        data['severity'] = SeverityLevel(data['severity'])
        return cls(**data)


@dataclass
class ComplianceReport:
    """Compliance report for regulatory requirements."""
    report_id: str
    generated_at: datetime
    period_start: datetime
    period_end: datetime
    total_requests: int
    total_users: int
    total_cost: float
    pii_detections: int
    content_violations: int
    data_retention_compliant: bool
    events: List[AuditEvent] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "report_id": self.report_id,
            "generated_at": self.generated_at.isoformat(),
            "period_start": self.period_start.isoformat(),
            "period_end": self.period_end.isoformat(),
            "total_requests": self.total_requests,
            "total_users": self.total_users,
            "total_cost": self.total_cost,
            "pii_detections": self.pii_detections,
            "content_violations": self.content_violations,
            "data_retention_compliant": self.data_retention_compliant,
            "event_count": len(self.events)
        }


class AuditTrailDatabase:
    """
    SQLite database for audit trail storage.
    """
    
    def __init__(self, db_path: str = "audit_trail.db"):
        """Initialize audit database."""
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._create_schema()
    
    def _create_schema(self):
        """Create database schema."""
        cursor = self.conn.cursor()
        
        # Main audit events table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS audit_events (
                event_id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                event_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                user_id TEXT,
                session_id TEXT,
                request_id TEXT,
                model TEXT,
                provider TEXT,
                input_hash TEXT,
                output_hash TEXT,
                input_tokens INTEGER DEFAULT 0,
                output_tokens INTEGER DEFAULT 0,
                cost REAL DEFAULT 0.0,
                latency_ms REAL DEFAULT 0.0,
                pii_detected INTEGER DEFAULT 0,
                content_flagged INTEGER DEFAULT 0,
                error_message TEXT,
                metadata TEXT
            )
        """)
        
        # Indexes for performance
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_timestamp 
            ON audit_events(timestamp)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_user_id 
            ON audit_events(user_id)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_request_id 
            ON audit_events(request_id)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_event_type 
            ON audit_events(event_type)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_severity 
            ON audit_events(severity)
        """)
        
        self.conn.commit()
        logger.info(f"Audit database initialized: {self.db_path}")
    
    def insert_event(self, event: AuditEvent):
        """Insert audit event."""
        cursor = self.conn.cursor()
        
        cursor.execute("""
            INSERT INTO audit_events VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?, ?
            )
        """, (
            event.event_id,
            event.timestamp.isoformat(),
            event.event_type.value,
            event.severity.value,
            event.user_id,
            event.session_id,
            event.request_id,
            event.model,
            event.provider,
            event.input_hash,
            event.output_hash,
            event.input_tokens,
            event.output_tokens,
            event.cost,
            event.latency_ms,
            event.pii_detected,
            1 if event.content_flagged else 0,
            event.error_message,
            json.dumps(event.metadata)
        ))
        
        self.conn.commit()
    
    def search_events(self,
                     start_time: Optional[datetime] = None,
                     end_time: Optional[datetime] = None,
                     user_id: Optional[str] = None,
                     event_type: Optional[EventType] = None,
                     severity: Optional[SeverityLevel] = None,
                     request_id: Optional[str] = None,
                     limit: int = 100) -> List[AuditEvent]:
        """Search audit events with filters."""
        cursor = self.conn.cursor()
        
        query = "SELECT * FROM audit_events WHERE 1=1"
        params = []
        
        if start_time:
            query += " AND timestamp >= ?"
            params.append(start_time.isoformat())
        
        if end_time:
            query += " AND timestamp <= ?"
            params.append(end_time.isoformat())
        
        if user_id:
            query += " AND user_id = ?"
            params.append(user_id)
        
        if event_type:
            query += " AND event_type = ?"
            params.append(event_type.value)
        
        if severity:
            query += " AND severity = ?"
            params.append(severity.value)
        
        if request_id:
            query += " AND request_id = ?"
            params.append(request_id)
        
        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        
        events = []
        for row in cursor.fetchall():
            event = AuditEvent(
                event_id=row['event_id'],
                timestamp=datetime.fromisoformat(row['timestamp']),
                event_type=EventType(row['event_type']),
                severity=SeverityLevel(row['severity']),
                user_id=row['user_id'],
                session_id=row['session_id'],
                request_id=row['request_id'],
                model=row['model'],
                provider=row['provider'],
                input_hash=row['input_hash'],
                output_hash=row['output_hash'],
                input_tokens=row['input_tokens'],
                output_tokens=row['output_tokens'],
                cost=row['cost'],
                latency_ms=row['latency_ms'],
                pii_detected=row['pii_detected'],
                content_flagged=bool(row['content_flagged']),
                error_message=row['error_message'],
                metadata=json.loads(row['metadata']) if row['metadata'] else {}
            )
            events.append(event)
        
        return events
    
    def delete_old_events(self, retention_days: int = 90):
        """Delete events older than retention period."""
        cursor = self.conn.cursor()
        cutoff = datetime.utcnow() - timedelta(days=retention_days)
        
        cursor.execute("""
            DELETE FROM audit_events 
            WHERE timestamp < ?
        """, (cutoff.isoformat(),))
        
        deleted_count = cursor.rowcount
        self.conn.commit()
        
        logger.info(f"Deleted {deleted_count} events older than {retention_days} days")
        return deleted_count
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get database statistics."""
        cursor = self.conn.cursor()
        
        # Total events
        cursor.execute("SELECT COUNT(*) FROM audit_events")
        total_events = cursor.fetchone()[0]
        
        # Events by type
        cursor.execute("""
            SELECT event_type, COUNT(*) as count 
            FROM audit_events 
            GROUP BY event_type
        """)
        by_type = {row['event_type']: row['count'] for row in cursor.fetchall()}
        
        # Events by severity
        cursor.execute("""
            SELECT severity, COUNT(*) as count 
            FROM audit_events 
            GROUP BY severity
        """)
        by_severity = {row['severity']: row['count'] for row in cursor.fetchall()}
        
        # Total cost
        cursor.execute("SELECT SUM(cost) FROM audit_events")
        total_cost = cursor.fetchone()[0] or 0.0
        
        # PII detections
        cursor.execute("SELECT SUM(pii_detected) FROM audit_events")
        total_pii = cursor.fetchone()[0] or 0
        
        return {
            "total_events": total_events,
            "by_type": by_type,
            "by_severity": by_severity,
            "total_cost": total_cost,
            "total_pii_detected": total_pii
        }
    
    def close(self):
        """Close database connection."""
        self.conn.close()


class AuditTrail:
    """
    Comprehensive audit trail system for LLM operations.
    """
    
    def __init__(self, 
                 db_path: str = "audit_trail.db",
                 retention_days: int = 90,
                 enable_content_logging: bool = False):
        """
        Initialize audit trail.
        
        Args:
            db_path: Path to SQLite database
            retention_days: Days to retain audit data
            enable_content_logging: Log actual content (privacy risk)
        """
        self.db = AuditTrailDatabase(db_path)
        self.retention_days = retention_days
        self.enable_content_logging = enable_content_logging
    
    def _hash_content(self, content: str) -> str:
        """Create hash of content for privacy."""
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    def log_request(self,
                   request_id: str,
                   user_id: Optional[str],
                   session_id: Optional[str],
                   model: str,
                   provider: str,
                   input_text: str,
                   metadata: Optional[Dict[str, Any]] = None):
        """Log an LLM request."""
        event = AuditEvent(
            event_id=f"{request_id}_request",
            timestamp=datetime.utcnow(),
            event_type=EventType.REQUEST,
            severity=SeverityLevel.INFO,
            user_id=user_id,
            session_id=session_id,
            request_id=request_id,
            model=model,
            provider=provider,
            input_hash=self._hash_content(input_text),
            output_hash=None,
            metadata=metadata or {}
        )
        
        if self.enable_content_logging:
            event.metadata['input_text'] = input_text
        
        self.db.insert_event(event)
        logger.debug(f"Logged request: {request_id}")
    
    def log_response(self,
                    request_id: str,
                    output_text: str,
                    input_tokens: int,
                    output_tokens: int,
                    cost: float,
                    latency_ms: float,
                    metadata: Optional[Dict[str, Any]] = None):
        """Log an LLM response."""
        event = AuditEvent(
            event_id=f"{request_id}_response",
            timestamp=datetime.utcnow(),
            event_type=EventType.RESPONSE,
            severity=SeverityLevel.INFO,
            user_id=None,
            session_id=None,
            request_id=request_id,
            model=None,
            provider=None,
            input_hash=None,
            output_hash=self._hash_content(output_text),
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost=cost,
            latency_ms=latency_ms,
            metadata=metadata or {}
        )
        
        if self.enable_content_logging:
            event.metadata['output_text'] = output_text
        
        self.db.insert_event(event)
        logger.debug(f"Logged response: {request_id}")
    
    def log_error(self,
                 request_id: str,
                 error_message: str,
                 severity: SeverityLevel = SeverityLevel.ERROR,
                 metadata: Optional[Dict[str, Any]] = None):
        """Log an error event."""
        event = AuditEvent(
            event_id=f"{request_id}_error_{datetime.utcnow().timestamp()}",
            timestamp=datetime.utcnow(),
            event_type=EventType.ERROR,
            severity=severity,
            user_id=None,
            session_id=None,
            request_id=request_id,
            model=None,
            provider=None,
            input_hash=None,
            output_hash=None,
            error_message=error_message,
            metadata=metadata or {}
        )
        
        self.db.insert_event(event)
        logger.warning(f"Logged error: {request_id} - {error_message}")
    
    def log_pii_detection(self,
                         request_id: str,
                         pii_count: int,
                         pii_types: List[str],
                         user_id: Optional[str] = None):
        """Log PII detection event."""
        event = AuditEvent(
            event_id=f"{request_id}_pii",
            timestamp=datetime.utcnow(),
            event_type=EventType.PII_DETECTION,
            severity=SeverityLevel.WARNING,
            user_id=user_id,
            session_id=None,
            request_id=request_id,
            model=None,
            provider=None,
            input_hash=None,
            output_hash=None,
            pii_detected=pii_count,
            metadata={"pii_types": pii_types}
        )
        
        self.db.insert_event(event)
        logger.info(f"Logged PII detection: {pii_count} instances in {request_id}")
    
    def log_content_moderation(self,
                              request_id: str,
                              flagged: bool,
                              reason: str,
                              user_id: Optional[str] = None):
        """Log content moderation event."""
        event = AuditEvent(
            event_id=f"{request_id}_moderation",
            timestamp=datetime.utcnow(),
            event_type=EventType.CONTENT_MODERATION,
            severity=SeverityLevel.WARNING if flagged else SeverityLevel.INFO,
            user_id=user_id,
            session_id=None,
            request_id=request_id,
            model=None,
            provider=None,
            input_hash=None,
            output_hash=None,
            content_flagged=flagged,
            metadata={"reason": reason}
        )
        
        self.db.insert_event(event)
    
    def search(self,
              start_time: Optional[datetime] = None,
              end_time: Optional[datetime] = None,
              user_id: Optional[str] = None,
              event_type: Optional[EventType] = None,
              severity: Optional[SeverityLevel] = None,
              request_id: Optional[str] = None,
              limit: int = 100) -> List[AuditEvent]:
        """Search audit events."""
        return self.db.search_events(
            start_time=start_time,
            end_time=end_time,
            user_id=user_id,
            event_type=event_type,
            severity=severity,
            request_id=request_id,
            limit=limit
        )
    
    def generate_compliance_report(self,
                                  start_time: datetime,
                                  end_time: datetime) -> ComplianceReport:
        """Generate compliance report for a time period."""
        events = self.search(start_time=start_time, end_time=end_time, limit=10000)
        
        # Calculate metrics
        total_requests = len([e for e in events if e.event_type == EventType.REQUEST])
        unique_users = len(set(e.user_id for e in events if e.user_id))
        total_cost = sum(e.cost for e in events)
        pii_detections = sum(e.pii_detected for e in events)
        content_violations = len([e for e in events if e.content_flagged])
        
        # Check data retention compliance
        oldest_event = min((e.timestamp for e in events), default=datetime.utcnow())
        retention_compliant = (datetime.utcnow() - oldest_event).days <= self.retention_days
        
        report = ComplianceReport(
            report_id=f"report_{datetime.utcnow().timestamp()}",
            generated_at=datetime.utcnow(),
            period_start=start_time,
            period_end=end_time,
            total_requests=total_requests,
            total_users=unique_users,
            total_cost=total_cost,
            pii_detections=pii_detections,
            content_violations=content_violations,
            data_retention_compliant=retention_compliant,
            events=events
        )
        
        return report
    
    def export_to_json(self, filepath: str, events: List[AuditEvent]):
        """Export events to JSON file."""
        with open(filepath, 'w') as f:
            json.dump([e.to_dict() for e in events], f, indent=2)
        logger.info(f"Exported {len(events)} events to {filepath}")
    
    def cleanup_old_data(self):
        """Clean up data older than retention period."""
        return self.db.delete_old_events(self.retention_days)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get audit trail statistics."""
        return self.db.get_statistics()


# Example usage and testing
if __name__ == "__main__":
    import uuid
    
    print("=" * 80)
    print("AUDIT TRAIL SYSTEM - LOGGING & COMPLIANCE")
    print("=" * 80)
    
    # Initialize audit trail
    print("\n1. INITIALIZATION:")
    print("-" * 80)
    
    audit = AuditTrail(
        db_path="test_audit.db",
        retention_days=90,
        enable_content_logging=False  # Privacy-preserving by default
    )
    
    print("✓ Audit trail initialized")
    print(f"  Database: test_audit.db")
    print(f"  Retention: 90 days")
    print(f"  Content logging: Disabled (privacy mode)")
    
    # Log sample events
    print("\n2. LOGGING EVENTS:")
    print("-" * 80)
    
    # Sample request 1
    req_id_1 = str(uuid.uuid4())
    audit.log_request(
        request_id=req_id_1,
        user_id="user123",
        session_id="session_abc",
        model="gpt-4-turbo",
        provider="openai",
        input_text="What is machine learning?",
        metadata={"routing_strategy": "quality_optimized"}
    )
    print(f"✓ Logged request: {req_id_1[:8]}...")
    
    audit.log_response(
        request_id=req_id_1,
        output_text="Machine learning is a subset of AI...",
        input_tokens=100,
        output_tokens=500,
        cost=0.025,
        latency_ms=1200.5
    )
    print(f"✓ Logged response: {req_id_1[:8]}...")
    
    # Sample request 2 with PII
    req_id_2 = str(uuid.uuid4())
    audit.log_request(
        request_id=req_id_2,
        user_id="user456",
        session_id="session_xyz",
        model="claude-3-sonnet",
        provider="anthropic",
        input_text="My email is test@example.com, can you help?",
        metadata={"routing_strategy": "cost_optimized"}
    )
    
    audit.log_pii_detection(
        request_id=req_id_2,
        pii_count=1,
        pii_types=["email"],
        user_id="user456"
    )
    print(f"✓ Logged PII detection: {req_id_2[:8]}...")
    
    audit.log_response(
        request_id=req_id_2,
        output_text="I can help you with that...",
        input_tokens=80,
        output_tokens=200,
        cost=0.008,
        latency_ms=800.0
    )
    
    # Sample error
    req_id_3 = str(uuid.uuid4())
    audit.log_error(
        request_id=req_id_3,
        error_message="Rate limit exceeded",
        severity=SeverityLevel.WARNING,
        metadata={"provider": "openai", "retry_count": 3}
    )
    print(f"✓ Logged error: {req_id_3[:8]}...")
    
    # Sample content moderation
    req_id_4 = str(uuid.uuid4())
    audit.log_content_moderation(
        request_id=req_id_4,
        flagged=True,
        reason="Inappropriate content detected",
        user_id="user789"
    )
    print(f"✓ Logged content moderation: {req_id_4[:8]}...")
    
    # Search events
    print("\n3. SEARCHING AUDIT EVENTS:")
    print("-" * 80)
    
    # Search all events
    all_events = audit.search(limit=100)
    print(f"\nTotal events: {len(all_events)}")
    
    # Search by user
    user_events = audit.search(user_id="user123")
    print(f"Events for user123: {len(user_events)}")
    
    # Search by event type
    pii_events = audit.search(event_type=EventType.PII_DETECTION)
    print(f"PII detection events: {len(pii_events)}")
    
    # Search by severity
    warning_events = audit.search(severity=SeverityLevel.WARNING)
    print(f"Warning events: {len(warning_events)}")
    
    # Search by request ID
    request_events = audit.search(request_id=req_id_1)
    print(f"\nEvents for request {req_id_1[:8]}:")
    for event in request_events:
        print(f"  - {event.event_type.value}: {event.timestamp.isoformat()}")
    
    # Generate compliance report
    print("\n4. COMPLIANCE REPORT:")
    print("-" * 80)
    
    report = audit.generate_compliance_report(
        start_time=datetime.utcnow() - timedelta(days=1),
        end_time=datetime.utcnow()
    )
    
    print(f"\nReport ID: {report.report_id}")
    print(f"Period: {report.period_start.date()} to {report.period_end.date()}")
    print(f"Total Requests: {report.total_requests}")
    print(f"Unique Users: {report.total_users}")
    print(f"Total Cost: ${report.total_cost:.6f}")
    print(f"PII Detections: {report.pii_detections}")
    print(f"Content Violations: {report.content_violations}")
    print(f"Data Retention Compliant: {report.data_retention_compliant}")
    
    # Export to JSON
    print("\n5. EXPORT FUNCTIONALITY:")
    print("-" * 80)
    
    audit.export_to_json("audit_export.json", all_events)
    print("✓ Exported events to audit_export.json")
    
    # Statistics
    print("\n6. AUDIT TRAIL STATISTICS:")
    print("-" * 80)
    
    stats = audit.get_statistics()
    print(f"\nTotal Events: {stats['total_events']}")
    print(f"Total Cost: ${stats['total_cost']:.6f}")
    print(f"Total PII Detected: {stats['total_pii_detected']}")
    
    print(f"\nEvents by Type:")
    for event_type, count in stats['by_type'].items():
        print(f"  - {event_type}: {count}")
    
    print(f"\nEvents by Severity:")
    for severity, count in stats['by_severity'].items():
        print(f"  - {severity}: {count}")
    
    # Cleanup test database
    import os
    audit.db.close()
    os.remove("test_audit.db")
    if os.path.exists("audit_export.json"):
        os.remove("audit_export.json")
    
    print("\n" + "=" * 80)
    print("AUDIT TRAIL SYSTEM TEST COMPLETE")
    print("=" * 80)
    print("\nCapabilities demonstrated:")
    print("  ✓ Comprehensive event logging (requests, responses, errors)")
    print("  ✓ PII detection tracking")
    print("  ✓ Content moderation logging")
    print("  ✓ Advanced search and filtering")
    print("  ✓ Compliance reporting (GDPR, CCPA, SOC2)")
    print("  ✓ JSON export for analysis")
    print("  ✓ Privacy-preserving (content hashing)")
    print("  ✓ Data retention policies")
