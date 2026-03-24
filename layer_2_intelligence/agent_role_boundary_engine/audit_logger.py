"""
Agent Role & Boundary Framework (ARBF)
Audit Logger

Comprehensive audit logging for governance and debugging.

Tracks:
- Decision rationale
- Boundary checks
- Disagreements
- Escalations
- Tool calls

All logs are structured, timestamped, and retain audit severity.
"""

from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any, Dict, List, Optional, Set
from datetime import datetime
import json
from pathlib import Path


class LogLevel(Enum):
    """Log severity levels."""
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class AuditSeverity(Enum):
    """Audit importance for compliance and review."""
    LOW = "low"  # Informational, low retention priority
    MEDIUM = "medium"  # Standard operational logs
    HIGH = "high"  # Important decisions and actions
    CRITICAL = "critical"  # Security, compliance, critical decisions


class EventCategory(Enum):
    """Categories of auditable events."""
    DECISION = "decision"
    BOUNDARY_CHECK = "boundary_check"
    DISAGREEMENT = "disagreement"
    ESCALATION = "escalation"
    TOOL_CALL = "tool_call"
    MISBEHAVIOR = "misbehavior"
    AUTHORIZATION = "authorization"
    SYSTEM = "system"


@dataclass
class AuditLogEntry:
    """
    Single audit log entry.
    
    Structured format for all auditable events.
    """
    # Identity
    log_id: str
    timestamp: datetime
    
    # Classification
    category: EventCategory
    log_level: LogLevel
    audit_severity: AuditSeverity
    
    # Source
    agent_id: str
    session_id: Optional[str]
    
    # Event details
    event_type: str  # Specific event within category
    summary: str
    details: Dict[str, Any]
    
    # Traceability
    parent_log_id: Optional[str] = None  # For related events
    tags: Set[str] = field(default_factory=set)
    
    # Retention
    retention_days: int = 365  # How long to keep this log
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "log_id": self.log_id,
            "timestamp": self.timestamp.isoformat(),
            "category": self.category.value,
            "log_level": self.log_level.value,
            "audit_severity": self.audit_severity.value,
            "agent_id": self.agent_id,
            "session_id": self.session_id,
            "event_type": self.event_type,
            "summary": self.summary,
            "details": self.details,
            "parent_log_id": self.parent_log_id,
            "tags": list(self.tags),
            "retention_days": self.retention_days,
        }
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=2)


class AuditLogger:
    """
    Production-grade audit logger.
    
    Provides structured logging with:
    - Audit trails
    - Compliance tracking
    - Debug support
    - Performance analysis
    """
    
    def __init__(
        self,
        log_directory: Optional[Path] = None,
        auto_flush: bool = True,
        min_audit_severity: AuditSeverity = AuditSeverity.LOW
    ):
        """
        Initialize audit logger.
        
        Args:
            log_directory: Directory for log files (None = memory only)
            auto_flush: Automatically flush logs to disk
            min_audit_severity: Minimum severity to log
        """
        self._logs: List[AuditLogEntry] = []
        self._log_counter = 0
        self._log_directory = log_directory
        self._auto_flush = auto_flush
        self._min_audit_severity = min_audit_severity
        
        # Indices for fast lookup
        self._by_agent: Dict[str, List[AuditLogEntry]] = {}
        self._by_category: Dict[EventCategory, List[AuditLogEntry]] = {}
        self._by_session: Dict[str, List[AuditLogEntry]] = {}
        
        if log_directory:
            log_directory.mkdir(parents=True, exist_ok=True)
    
    def log_decision(
        self,
        agent_id: str,
        decision: str,
        rationale: str,
        confidence: float,
        alternatives_considered: List[str],
        context: Dict[str, Any],
        session_id: Optional[str] = None,
        tags: Optional[Set[str]] = None
    ) -> AuditLogEntry:
        """
        Log an agent decision.
        
        Critical for understanding agent behavior and debugging.
        """
        entry = self._create_entry(
            category=EventCategory.DECISION,
            log_level=LogLevel.INFO,
            audit_severity=AuditSeverity.HIGH,
            agent_id=agent_id,
            session_id=session_id,
            event_type="decision_made",
            summary=f"Decision: {decision}",
            details={
                "decision": decision,
                "rationale": rationale,
                "confidence": confidence,
                "alternatives_considered": alternatives_considered,
                "context": context,
            },
            tags=tags or set(),
            retention_days=730,  # 2 years for decisions
        )
        
        return self._add_entry(entry)
    
    def log_boundary_check(
        self,
        agent_id: str,
        action: str,
        is_allowed: bool,
        violations: List[str],
        context: Dict[str, Any],
        session_id: Optional[str] = None,
        tags: Optional[Set[str]] = None
    ) -> AuditLogEntry:
        """Log a boundary check."""
        severity = AuditSeverity.CRITICAL if not is_allowed else AuditSeverity.MEDIUM
        level = LogLevel.ERROR if not is_allowed else LogLevel.INFO
        
        entry = self._create_entry(
            category=EventCategory.BOUNDARY_CHECK,
            log_level=level,
            audit_severity=severity,
            agent_id=agent_id,
            session_id=session_id,
            event_type="boundary_validated" if is_allowed else "boundary_violated",
            summary=f"Boundary check: {action} - {'Allowed' if is_allowed else 'DENIED'}",
            details={
                "action": action,
                "is_allowed": is_allowed,
                "violations": violations,
                "context": context,
            },
            tags=tags or set(),
            retention_days=1825,  # 5 years for security events
        )
        
        return self._add_entry(entry)
    
    def log_disagreement(
        self,
        disagreement_id: str,
        agents_involved: List[str],
        subject: str,
        state: str,
        positions: List[Dict[str, Any]],
        session_id: Optional[str] = None,
        tags: Optional[Set[str]] = None
    ) -> AuditLogEntry:
        """Log a disagreement event."""
        # Log for first agent in list
        agent_id = agents_involved[0] if agents_involved else "system"
        
        entry = self._create_entry(
            category=EventCategory.DISAGREEMENT,
            log_level=LogLevel.WARNING,
            audit_severity=AuditSeverity.HIGH,
            agent_id=agent_id,
            session_id=session_id,
            event_type="disagreement_registered",
            summary=f"Disagreement: {subject}",
            details={
                "disagreement_id": disagreement_id,
                "agents_involved": agents_involved,
                "subject": subject,
                "state": state,
                "positions": positions,
            },
            tags=tags or set(),
            retention_days=730,
        )
        
        return self._add_entry(entry)
    
    def log_escalation(
        self,
        agent_id: str,
        escalation_id: str,
        trigger: str,
        target: str,
        urgency: str,
        summary: str,
        context: Dict[str, Any],
        session_id: Optional[str] = None,
        tags: Optional[Set[str]] = None
    ) -> AuditLogEntry:
        """Log an escalation."""
        severity_map = {
            "CRITICAL": AuditSeverity.CRITICAL,
            "HIGH": AuditSeverity.HIGH,
            "MEDIUM": AuditSeverity.MEDIUM,
            "LOW": AuditSeverity.LOW,
        }
        
        entry = self._create_entry(
            category=EventCategory.ESCALATION,
            log_level=LogLevel.WARNING,
            audit_severity=severity_map.get(urgency, AuditSeverity.MEDIUM),
            agent_id=agent_id,
            session_id=session_id,
            event_type="escalation_created",
            summary=f"Escalation: {summary}",
            details={
                "escalation_id": escalation_id,
                "trigger": trigger,
                "target": target,
                "urgency": urgency,
                "context": context,
            },
            tags=tags or set(),
            retention_days=1095,  # 3 years
        )
        
        return self._add_entry(entry)
    
    def log_tool_call(
        self,
        agent_id: str,
        tool_name: str,
        parameters: Dict[str, Any],
        result_summary: str,
        success: bool,
        duration_ms: float,
        cost: float = 0.0,
        session_id: Optional[str] = None,
        tags: Optional[Set[str]] = None
    ) -> AuditLogEntry:
        """Log a tool call."""
        entry = self._create_entry(
            category=EventCategory.TOOL_CALL,
            log_level=LogLevel.INFO if success else LogLevel.ERROR,
            audit_severity=AuditSeverity.MEDIUM,
            agent_id=agent_id,
            session_id=session_id,
            event_type="tool_executed" if success else "tool_failed",
            summary=f"Tool: {tool_name} - {'Success' if success else 'Failed'}",
            details={
                "tool_name": tool_name,
                "parameters": parameters,
                "result_summary": result_summary,
                "success": success,
                "duration_ms": duration_ms,
                "cost": cost,
            },
            tags=tags or set(),
            retention_days=365,
        )
        
        return self._add_entry(entry)
    
    def log_misbehavior(
        self,
        agent_id: str,
        incident_id: str,
        misbehavior_type: str,
        severity: str,
        description: str,
        recovery_action: str,
        context: Dict[str, Any],
        session_id: Optional[str] = None,
        tags: Optional[Set[str]] = None
    ) -> AuditLogEntry:
        """Log a misbehavior incident."""
        entry = self._create_entry(
            category=EventCategory.MISBEHAVIOR,
            log_level=LogLevel.CRITICAL,
            audit_severity=AuditSeverity.CRITICAL,
            agent_id=agent_id,
            session_id=session_id,
            event_type="misbehavior_detected",
            summary=f"Misbehavior: {misbehavior_type}",
            details={
                "incident_id": incident_id,
                "misbehavior_type": misbehavior_type,
                "severity": severity,
                "description": description,
                "recovery_action": recovery_action,
                "context": context,
            },
            tags=tags or set(),
            retention_days=1825,  # 5 years for security
        )
        
        return self._add_entry(entry)
    
    def _create_entry(
        self,
        category: EventCategory,
        log_level: LogLevel,
        audit_severity: AuditSeverity,
        agent_id: str,
        session_id: Optional[str],
        event_type: str,
        summary: str,
        details: Dict[str, Any],
        tags: Set[str],
        retention_days: int,
        parent_log_id: Optional[str] = None
    ) -> AuditLogEntry:
        """Create a log entry."""
        self._log_counter += 1
        log_id = f"LOG_{self._log_counter:010d}"
        
        return AuditLogEntry(
            log_id=log_id,
            timestamp=datetime.now(),
            category=category,
            log_level=log_level,
            audit_severity=audit_severity,
            agent_id=agent_id,
            session_id=session_id,
            event_type=event_type,
            summary=summary,
            details=details,
            parent_log_id=parent_log_id,
            tags=tags,
            retention_days=retention_days,
        )
    
    def _add_entry(self, entry: AuditLogEntry) -> AuditLogEntry:
        """Add entry to log store."""
        # Check severity filter
        severity_order = {
            AuditSeverity.LOW: 0,
            AuditSeverity.MEDIUM: 1,
            AuditSeverity.HIGH: 2,
            AuditSeverity.CRITICAL: 3,
        }
        
        if severity_order[entry.audit_severity] < severity_order[self._min_audit_severity]:
            return entry  # Skip logging
        
        # Add to main log
        self._logs.append(entry)
        
        # Update indices
        if entry.agent_id not in self._by_agent:
            self._by_agent[entry.agent_id] = []
        self._by_agent[entry.agent_id].append(entry)
        
        if entry.category not in self._by_category:
            self._by_category[entry.category] = []
        self._by_category[entry.category].append(entry)
        
        if entry.session_id:
            if entry.session_id not in self._by_session:
                self._by_session[entry.session_id] = []
            self._by_session[entry.session_id].append(entry)
        
        # Auto-flush to disk if enabled
        if self._auto_flush and self._log_directory:
            self._flush_entry(entry)
        
        return entry
    
    def _flush_entry(self, entry: AuditLogEntry) -> None:
        """Flush single entry to disk."""
        if not self._log_directory:
            return
        
        # Create daily log file
        date_str = entry.timestamp.strftime("%Y%m%d")
        log_file = self._log_directory / f"audit_{date_str}.jsonl"
        
        # Append to file (JSONL format)
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(entry.to_json() + "\n")
    
    def flush_all(self) -> None:
        """Flush all logs to disk."""
        if not self._log_directory:
            return
        
        for entry in self._logs:
            self._flush_entry(entry)
    
    def query(
        self,
        agent_id: Optional[str] = None,
        category: Optional[EventCategory] = None,
        session_id: Optional[str] = None,
        min_severity: Optional[AuditSeverity] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        tags: Optional[Set[str]] = None,
        limit: Optional[int] = None
    ) -> List[AuditLogEntry]:
        """
        Query audit logs.
        
        Args:
            agent_id: Filter by agent
            category: Filter by category
            session_id: Filter by session
            min_severity: Minimum audit severity
            start_time: Start of time range
            end_time: End of time range
            tags: Filter by tags (entry must have all tags)
            limit: Maximum number of results
            
        Returns:
            List of matching log entries
        """
        # Start with appropriate index
        if agent_id:
            logs = self._by_agent.get(agent_id, [])
        elif category:
            logs = self._by_category.get(category, [])
        elif session_id:
            logs = self._by_session.get(session_id, [])
        else:
            logs = self._logs
        
        # Apply filters
        results = logs
        
        if category and not agent_id:
            results = [e for e in results if e.category == category]
        
        if min_severity:
            severity_order = {
                AuditSeverity.LOW: 0,
                AuditSeverity.MEDIUM: 1,
                AuditSeverity.HIGH: 2,
                AuditSeverity.CRITICAL: 3,
            }
            min_level = severity_order[min_severity]
            results = [e for e in results if severity_order[e.audit_severity] >= min_level]
        
        if start_time:
            results = [e for e in results if e.timestamp >= start_time]
        
        if end_time:
            results = [e for e in results if e.timestamp <= end_time]
        
        if tags:
            results = [e for e in results if tags.issubset(e.tags)]
        
        # Apply limit
        if limit:
            results = results[:limit]
        
        return results
    
    def get_stats(self) -> Dict[str, Any]:
        """Get logging statistics."""
        stats = {
            "total_logs": len(self._logs),
            "by_category": {},
            "by_severity": {},
            "by_agent": {},
        }
        
        # Count by category
        for category in EventCategory:
            count = len(self._by_category.get(category, []))
            if count > 0:
                stats["by_category"][category.value] = count
        
        # Count by severity
        for severity in AuditSeverity:
            count = sum(1 for e in self._logs if e.audit_severity == severity)
            if count > 0:
                stats["by_severity"][severity.value] = count
        
        # Count by agent (top 10)
        agent_counts = [(agent, len(logs)) for agent, logs in self._by_agent.items()]
        agent_counts.sort(key=lambda x: x[1], reverse=True)
        stats["by_agent"] = dict(agent_counts[:10])
        
        return stats
    
    def generate_audit_trail(
        self,
        agent_id: Optional[str] = None,
        session_id: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> str:
        """Generate human-readable audit trail."""
        logs = self.query(
            agent_id=agent_id,
            session_id=session_id,
            start_time=start_time,
            end_time=end_time
        )
        
        if not logs:
            return "No audit logs found"
        
        lines = [
            "AUDIT TRAIL",
            "=" * 80,
            f"Total Entries: {len(logs)}",
        ]
        
        if agent_id:
            lines.append(f"Agent: {agent_id}")
        if session_id:
            lines.append(f"Session: {session_id}")
        if start_time or end_time:
            lines.append(f"Time Range: {start_time or 'start'} to {end_time or 'now'}")
        
        lines.extend(["", "-" * 80, ""])
        
        for entry in logs:
            lines.extend([
                f"[{entry.audit_severity.value.upper()}] {entry.timestamp.isoformat()}",
                f"ID: {entry.log_id}",
                f"Agent: {entry.agent_id}",
                f"Category: {entry.category.value}",
                f"Event: {entry.event_type}",
                f"Summary: {entry.summary}",
            ])
            
            if entry.tags:
                lines.append(f"Tags: {', '.join(sorted(entry.tags))}")
            
            lines.extend(["", "-" * 80, ""])
        
        return "\n".join(lines)
    
    def generate_compliance_report(
        self,
        start_time: datetime,
        end_time: datetime
    ) -> str:
        """Generate compliance report for a time period."""
        logs = self.query(start_time=start_time, end_time=end_time)
        
        critical_logs = [e for e in logs if e.audit_severity == AuditSeverity.CRITICAL]
        security_events = [e for e in logs if e.category == EventCategory.BOUNDARY_CHECK]
        misbehavior_incidents = [e for e in logs if e.category == EventCategory.MISBEHAVIOR]
        escalations = [e for e in logs if e.category == EventCategory.ESCALATION]
        
        lines = [
            "COMPLIANCE REPORT",
            "=" * 80,
            f"Period: {start_time.isoformat()} to {end_time.isoformat()}",
            "",
            "Summary:",
            f"  Total Events: {len(logs)}",
            f"  Critical Events: {len(critical_logs)}",
            f"  Security Events: {len(security_events)}",
            f"  Misbehavior Incidents: {len(misbehavior_incidents)}",
            f"  Escalations: {len(escalations)}",
            "",
        ]
        
        if critical_logs:
            lines.extend([
                "Critical Events:",
                "-" * 80,
            ])
            for event in critical_logs:
                lines.append(f"  [{event.timestamp.isoformat()}] {event.summary}")
            lines.append("")
        
        if misbehavior_incidents:
            lines.extend([
                "Misbehavior Incidents:",
                "-" * 80,
            ])
            for incident in misbehavior_incidents:
                lines.append(f"  [{incident.timestamp.isoformat()}] {incident.agent_id}: {incident.summary}")
            lines.append("")
        
        # Agent activity
        agent_activity = {}
        for log in logs:
            if log.agent_id not in agent_activity:
                agent_activity[log.agent_id] = 0
            agent_activity[log.agent_id] += 1
        
        lines.extend([
            "Agent Activity:",
            "-" * 80,
        ])
        for agent_id, count in sorted(agent_activity.items(), key=lambda x: x[1], reverse=True):
            lines.append(f"  {agent_id}: {count} events")
        
        return "\n".join(lines)


if __name__ == "__main__":
    # Example usage
    logger = AuditLogger()
    
    # Log a decision
    logger.log_decision(
        agent_id="code_writer_001",
        decision="Use approach A",
        rationale="Better performance and error handling",
        confidence=0.85,
        alternatives_considered=["Approach B", "Approach C"],
        context={"module": "data_processor"},
        tags={"important", "architecture"},
    )
    
    # Log a boundary check
    logger.log_boundary_check(
        agent_id="code_writer_001",
        action="execute_code",
        is_allowed=False,
        violations=["Tool not authorized"],
        context={"attempted_tool": "execute"},
    )
    
    # Generate reports
    print(logger.generate_audit_trail())
    print("\nStats:", json.dumps(logger.get_stats(), indent=2))
