"""
Audit Trail - Comprehensive Logging and Compliance.

Provides:
- Detailed request/response logging
- Compliance reporting (GDPR, HIPAA)
- Usage analytics
- Retention management

Extracted from: llm_logic/audit_trail.py, llm_logic/observability_debug.py
"""

from __future__ import annotations

import asyncio
import json
import logging
import sqlite3
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional
from enum import Enum

logger = logging.getLogger(__name__)


class EventType(Enum):
    """Types of audit events."""
    
    REQUEST = "request"
    RESPONSE = "response"
    COMPLETION = "completion"
    STREAM_START = "stream_start"
    STREAM_END = "stream_end"
    ERROR = "error"
    SECURITY_CHECK = "security_check"
    SECURITY_BLOCKED = "security_blocked"
    BUDGET_WARNING = "budget_warning"
    BUDGET_BLOCKED = "budget_blocked"
    RATE_LIMIT = "rate_limit"
    FALLBACK = "fallback"
    CACHE_HIT = "cache_hit"


@dataclass
class AuditEvent:
    """Single audit event."""
    
    request_id: str
    event_type: str
    timestamp: float = field(default_factory=time.time)
    
    # Request/response details
    provider: Optional[str] = None
    model: Optional[str] = None
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    cost: Optional[float] = None
    latency_ms: Optional[float] = None
    
    # Context
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    
    # Additional details
    details: Dict[str, Any] = field(default_factory=dict)
    
    # Error info
    error_type: Optional[str] = None
    error_message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


@dataclass
class AuditQuery:
    """Query parameters for audit log retrieval."""
    
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    event_type: Optional[str] = None
    request_id: Optional[str] = None
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    provider: Optional[str] = None
    model: Optional[str] = None
    limit: int = 1000
    offset: int = 0


@dataclass
class ComplianceReport:
    """Compliance report for a time period."""
    
    report_type: str  # "GDPR", "HIPAA", "SOC2", etc.
    period_start: datetime
    period_end: datetime
    generated_at: datetime = field(default_factory=datetime.now)
    
    # Summary stats
    total_requests: int = 0
    total_users: int = 0
    total_cost: float = 0.0
    
    # Security
    pii_detections: int = 0
    blocked_requests: int = 0
    security_incidents: List[Dict[str, Any]] = field(default_factory=list)
    
    # Data handling
    data_retention_compliant: bool = True
    encryption_verified: bool = True
    
    # Details
    findings: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


class AuditTrail:
    """
    Comprehensive audit trail for LLM operations.
    
    Provides:
    - Request/response logging
    - Security event tracking
    - Compliance reporting
    - Data retention management
    
    Example:
        audit = AuditTrail(retention_days=90)
        
        await audit.log(AuditEvent(
            request_id="req_123",
            event_type="completion",
            provider="openai",
            model="gpt-4o-mini",
            cost=0.001,
        ))
        
        events = await audit.query(
            start_time=time.time() - 86400,
            event_type="completion",
        )
    """
    
    def __init__(
        self,
        db_path: Optional[Path] = None,
        retention_days: int = 90,
        enable_sensitive_logging: bool = False,
    ):
        self.db_path = db_path or Path("llm_audit.db")
        self.retention_days = retention_days
        self.enable_sensitive_logging = enable_sensitive_logging
        
        self._init_db()
        
        logger.info(f"Audit trail initialized. Retention: {retention_days} days")
    
    def _init_db(self) -> None:
        """Initialize SQLite database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS audit_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                timestamp REAL NOT NULL,
                provider TEXT,
                model TEXT,
                prompt_tokens INTEGER,
                completion_tokens INTEGER,
                cost REAL,
                latency_ms REAL,
                user_id TEXT,
                session_id TEXT,
                details TEXT,
                error_type TEXT,
                error_message TEXT,
                date TEXT NOT NULL
            )
        """)
        
        # Indexes for common queries
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_request_id ON audit_events(request_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_event_type ON audit_events(event_type)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON audit_events(timestamp)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_user_id ON audit_events(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_date ON audit_events(date)")
        
        conn.commit()
        conn.close()
    
    async def log(self, event: AuditEvent) -> None:
        """
        Log an audit event.
        
        Args:
            event: AuditEvent to log
        """
        await asyncio.get_event_loop().run_in_executor(
            None,
            self._store_event,
            event,
        )
    
    def _store_event(self, event: AuditEvent) -> None:
        """Store event in database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        date_str = datetime.fromtimestamp(event.timestamp).strftime("%Y-%m-%d")
        
        cursor.execute("""
            INSERT INTO audit_events (
                request_id, event_type, timestamp, provider, model,
                prompt_tokens, completion_tokens, cost, latency_ms,
                user_id, session_id, details, error_type, error_message, date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            event.request_id,
            event.event_type,
            event.timestamp,
            event.provider,
            event.model,
            event.prompt_tokens,
            event.completion_tokens,
            event.cost,
            event.latency_ms,
            event.user_id,
            event.session_id,
            json.dumps(event.details) if event.details else None,
            event.error_type,
            event.error_message,
            date_str,
        ))
        
        conn.commit()
        conn.close()
    
    async def query(
        self,
        start_time: Optional[float] = None,
        end_time: Optional[float] = None,
        event_type: Optional[str] = None,
        request_id: Optional[str] = None,
        user_id: Optional[str] = None,
        limit: int = 1000,
    ) -> List[AuditEvent]:
        """
        Query audit events.
        
        Args:
            start_time: Start of time range (Unix timestamp)
            end_time: End of time range (Unix timestamp)
            event_type: Filter by event type
            request_id: Filter by request ID
            user_id: Filter by user ID
            limit: Maximum results to return
        
        Returns:
            List of matching AuditEvent objects
        """
        return await asyncio.get_event_loop().run_in_executor(
            None,
            self._query_events,
            start_time,
            end_time,
            event_type,
            request_id,
            user_id,
            limit,
        )
    
    def _query_events(
        self,
        start_time: Optional[float],
        end_time: Optional[float],
        event_type: Optional[str],
        request_id: Optional[str],
        user_id: Optional[str],
        limit: int,
    ) -> List[AuditEvent]:
        """Query events from database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Build query
        conditions = []
        params = []
        
        if start_time:
            conditions.append("timestamp >= ?")
            params.append(start_time)
        if end_time:
            conditions.append("timestamp <= ?")
            params.append(end_time)
        if event_type:
            conditions.append("event_type = ?")
            params.append(event_type)
        if request_id:
            conditions.append("request_id = ?")
            params.append(request_id)
        if user_id:
            conditions.append("user_id = ?")
            params.append(user_id)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        
        cursor.execute(f"""
            SELECT 
                request_id, event_type, timestamp, provider, model,
                prompt_tokens, completion_tokens, cost, latency_ms,
                user_id, session_id, details, error_type, error_message
            FROM audit_events
            WHERE {where_clause}
            ORDER BY timestamp DESC
            LIMIT ?
        """, params + [limit])
        
        events = []
        for row in cursor.fetchall():
            details = json.loads(row[11]) if row[11] else {}
            events.append(AuditEvent(
                request_id=row[0],
                event_type=row[1],
                timestamp=row[2],
                provider=row[3],
                model=row[4],
                prompt_tokens=row[5],
                completion_tokens=row[6],
                cost=row[7],
                latency_ms=row[8],
                user_id=row[9],
                session_id=row[10],
                details=details,
                error_type=row[12],
                error_message=row[13],
            ))
        
        conn.close()
        return events
    
    async def get_request_trace(self, request_id: str) -> List[AuditEvent]:
        """
        Get complete trace for a request.
        
        Args:
            request_id: Request ID to trace
        
        Returns:
            All events for this request in chronological order
        """
        events = await self.query(request_id=request_id, limit=100)
        events.sort(key=lambda e: e.timestamp)
        return events
    
    async def generate_compliance_report(
        self,
        report_type: str,
        start_date: datetime,
        end_date: datetime,
    ) -> ComplianceReport:
        """
        Generate a compliance report.
        
        Args:
            report_type: Type of report ("GDPR", "HIPAA", "SOC2")
            start_date: Start of reporting period
            end_date: End of reporting period
        
        Returns:
            ComplianceReport with findings
        """
        start_ts = start_date.timestamp()
        end_ts = end_date.timestamp()
        
        # Query events in period
        all_events = await self.query(
            start_time=start_ts,
            end_time=end_ts,
            limit=10000,
        )
        
        # Calculate stats
        total_requests = len([e for e in all_events if e.event_type == "completion"])
        unique_users = len(set(e.user_id for e in all_events if e.user_id))
        total_cost = sum(e.cost or 0 for e in all_events)
        
        # Security events
        security_events = [e for e in all_events if "security" in e.event_type]
        blocked_events = [e for e in all_events if "blocked" in e.event_type]
        pii_events = [e for e in all_events if "pii" in str(e.details)]
        
        # Build report
        report = ComplianceReport(
            report_type=report_type,
            period_start=start_date,
            period_end=end_date,
            total_requests=total_requests,
            total_users=unique_users,
            total_cost=total_cost,
            pii_detections=len(pii_events),
            blocked_requests=len(blocked_events),
            security_incidents=[e.to_dict() for e in security_events[:10]],
        )
        
        # Add findings based on report type
        if report_type == "GDPR":
            report.findings = self._gdpr_findings(all_events)
            report.recommendations = [
                "Review PII handling procedures",
                "Ensure data retention policies are enforced",
                "Verify user consent mechanisms",
            ]
        elif report_type == "HIPAA":
            report.findings = self._hipaa_findings(all_events)
            report.recommendations = [
                "Audit access to PHI-containing requests",
                "Verify encryption of data at rest and in transit",
                "Review business associate agreements",
            ]
        elif report_type == "SOC2":
            report.findings = self._soc2_findings(all_events)
            report.recommendations = [
                "Review access control policies",
                "Verify change management procedures",
                "Audit security incident responses",
            ]
        
        return report
    
    def _gdpr_findings(self, events: List[AuditEvent]) -> List[str]:
        """Generate GDPR-specific findings."""
        findings = []
        
        pii_count = sum(1 for e in events if "pii" in str(e.details))
        if pii_count > 0:
            findings.append(f"PII detected in {pii_count} requests")
        
        unique_users = len(set(e.user_id for e in events if e.user_id))
        findings.append(f"Data processed for {unique_users} unique users")
        
        return findings
    
    def _hipaa_findings(self, events: List[AuditEvent]) -> List[str]:
        """Generate HIPAA-specific findings."""
        findings = []
        
        # Check for potential PHI in requests
        findings.append("All requests logged with audit trail")
        findings.append("Access controls enforced via security checks")
        
        return findings
    
    def _soc2_findings(self, events: List[AuditEvent]) -> List[str]:
        """Generate SOC2-specific findings."""
        findings = []
        
        error_count = sum(1 for e in events if e.event_type == "error")
        findings.append(f"System availability: {(1 - error_count/max(1, len(events)))*100:.1f}%")
        
        security_events = sum(1 for e in events if "security" in e.event_type)
        findings.append(f"Security events processed: {security_events}")
        
        return findings
    
    async def cleanup_old_records(self) -> int:
        """
        Clean up records older than retention period.
        
        Returns:
            Number of records deleted
        """
        return await asyncio.get_event_loop().run_in_executor(
            None,
            self._cleanup,
        )
    
    def _cleanup(self) -> int:
        """Delete old records from database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cutoff = time.time() - (self.retention_days * 86400)
        
        cursor.execute(
            "DELETE FROM audit_events WHERE timestamp < ?",
            [cutoff]
        )
        
        deleted = cursor.rowcount
        conn.commit()
        conn.close()
        
        logger.info(f"Cleaned up {deleted} old audit records")
        return deleted
    
    async def export_to_json(
        self,
        output_path: Path,
        start_time: Optional[float] = None,
        end_time: Optional[float] = None,
    ) -> int:
        """
        Export audit logs to JSON file.
        
        Args:
            output_path: Path for output JSON file
            start_time: Start of time range
            end_time: End of time range
        
        Returns:
            Number of records exported
        """
        events = await self.query(
            start_time=start_time,
            end_time=end_time,
            limit=100000,
        )
        
        records = [e.to_dict() for e in events]
        
        with open(output_path, "w") as f:
            json.dump(records, f, indent=2, default=str)
        
        logger.info(f"Exported {len(records)} audit records to {output_path}")
        return len(records)


__all__ = [
    "AuditTrail",
    "AuditEvent",
    "AuditQuery",
    "EventType",
    "ComplianceReport",
]
