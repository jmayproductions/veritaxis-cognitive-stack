"""
Self-Critique & Learning Loop (SCLL)
Audit Logger

Comprehensive logging for all SCLL events.

Everything must be auditable for post-incident analysis.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Callable
from datetime import datetime, timedelta
import json
from pathlib import Path


class LogLevel(Enum):
    """Log severity levels."""
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class EventCategory(Enum):
    """Categories of auditable events."""
    CRITIQUE = "critique"  # Critique triggers and results
    ERROR_CLASSIFICATION = "error_classification"  # Error detections
    CONFIDENCE_CALIBRATION = "confidence_calibration"  # Confidence adjustments
    LEARNING_PROPOSAL = "learning_proposal"  # Learning proposals generated
    APPROVAL = "approval"  # Approval decisions
    DEPLOYMENT = "deployment"  # Deployments
    ROLLBACK = "rollback"  # Rollbacks
    DRIFT_DETECTION = "drift_detection"  # Drift detections
    SYSTEM_STATE = "system_state"  # System state changes


@dataclass
class AuditLogEntry:
    """A single audit log entry."""
    log_id: str
    timestamp: datetime
    level: LogLevel
    category: EventCategory
    
    # Event details
    event_type: str
    event_data: Dict[str, Any]
    
    # Context
    output_id: Optional[str] = None
    proposal_id: Optional[str] = None
    agent_id: Optional[str] = None
    
    # Tracing
    trace_id: Optional[str] = None
    parent_log_id: Optional[str] = None
    
    # Metadata
    tags: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "log_id": self.log_id,
            "timestamp": self.timestamp.isoformat(),
            "level": self.level.value,
            "category": self.category.value,
            "event_type": self.event_type,
            "event_data": self.event_data,
            "output_id": self.output_id,
            "proposal_id": self.proposal_id,
            "agent_id": self.agent_id,
            "trace_id": self.trace_id,
            "parent_log_id": self.parent_log_id,
            "tags": self.tags,
        }
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=2)


@dataclass
class RetentionPolicy:
    """Log retention policy."""
    category: Optional[EventCategory] = None
    level: Optional[LogLevel] = None
    retention_days: int = 90
    archive_after_days: Optional[int] = None
    
    def should_retain(self, entry: AuditLogEntry, current_time: datetime) -> bool:
        """Check if entry should be retained."""
        age = current_time - entry.timestamp
        
        # Category filter
        if self.category and entry.category != self.category:
            return True  # Policy doesn't apply
        
        # Level filter
        if self.level and entry.level != self.level:
            return True  # Policy doesn't apply
        
        # Check retention
        return age.days < self.retention_days


class AuditLogger:
    """
    Audit logger for SCLL framework.
    
    Logs all events for post-incident analysis and compliance.
    """
    
    def __init__(self, log_file: Optional[str] = None):
        self._entries: List[AuditLogEntry] = []
        self._log_file = Path(log_file) if log_file else None
        self._counter = 0
        self._retention_policies: List[RetentionPolicy] = []
        
        # Default retention policies
        self._set_default_retention_policies()
        
        # Create log file if specified
        if self._log_file:
            self._log_file.parent.mkdir(parents=True, exist_ok=True)
    
    def _set_default_retention_policies(self) -> None:
        """Set default retention policies."""
        # Keep critical logs longer
        self._retention_policies.append(RetentionPolicy(
            level=LogLevel.CRITICAL,
            retention_days=365,  # 1 year
        ))
        
        # Keep error logs for 6 months
        self._retention_policies.append(RetentionPolicy(
            level=LogLevel.ERROR,
            retention_days=180,
        ))
        
        # Keep approval/deployment logs for 1 year
        self._retention_policies.append(RetentionPolicy(
            category=EventCategory.APPROVAL,
            retention_days=365,
        ))
        
        self._retention_policies.append(RetentionPolicy(
            category=EventCategory.DEPLOYMENT,
            retention_days=365,
        ))
        
        self._retention_policies.append(RetentionPolicy(
            category=EventCategory.ROLLBACK,
            retention_days=365,
        ))
        
        # Default: 90 days for everything else
        self._retention_policies.append(RetentionPolicy(
            retention_days=90,
        ))
    
    def log(
        self,
        level: LogLevel,
        category: EventCategory,
        event_type: str,
        event_data: Dict[str, Any],
        output_id: Optional[str] = None,
        proposal_id: Optional[str] = None,
        agent_id: Optional[str] = None,
        trace_id: Optional[str] = None,
        parent_log_id: Optional[str] = None,
        tags: Optional[List[str]] = None,
    ) -> AuditLogEntry:
        """
        Log an event.
        
        Args:
            level: Log severity level
            category: Event category
            event_type: Specific event type
            event_data: Event details
            output_id: Associated output ID
            proposal_id: Associated proposal ID
            agent_id: Agent identifier
            trace_id: Trace ID for distributed tracing
            parent_log_id: Parent log entry ID
            tags: Additional tags
            
        Returns:
            The created log entry
        """
        self._counter += 1
        
        entry = AuditLogEntry(
            log_id=f"LOG_{self._counter:08d}",
            timestamp=datetime.now(),
            level=level,
            category=category,
            event_type=event_type,
            event_data=event_data,
            output_id=output_id,
            proposal_id=proposal_id,
            agent_id=agent_id,
            trace_id=trace_id,
            parent_log_id=parent_log_id,
            tags=tags or [],
        )
        
        self._entries.append(entry)
        
        # Write to file if configured
        if self._log_file:
            self._write_to_file(entry)
        
        return entry
    
    def _write_to_file(self, entry: AuditLogEntry) -> None:
        """Write log entry to file."""
        try:
            with open(self._log_file, 'a') as f:
                f.write(entry.to_json() + "\n")
        except Exception as e:
            print(f"Failed to write log to file: {e}")
    
    # Convenience methods for specific event types
    
    def log_critique(
        self,
        output_id: str,
        critique_result: Dict[str, Any],
        trace_id: Optional[str] = None
    ) -> AuditLogEntry:
        """Log a critique event."""
        return self.log(
            level=LogLevel.INFO,
            category=EventCategory.CRITIQUE,
            event_type="critique_executed",
            event_data=critique_result,
            output_id=output_id,
            trace_id=trace_id,
            tags=["critique"],
        )
    
    def log_error_classification(
        self,
        output_id: str,
        error_data: Dict[str, Any],
        trace_id: Optional[str] = None
    ) -> AuditLogEntry:
        """Log an error classification."""
        level = LogLevel.ERROR if error_data.get("severity") in ["high", "critical"] else LogLevel.WARNING
        
        return self.log(
            level=level,
            category=EventCategory.ERROR_CLASSIFICATION,
            event_type="error_classified",
            event_data=error_data,
            output_id=output_id,
            trace_id=trace_id,
            tags=["error", error_data.get("error_type", "unknown")],
        )
    
    def log_confidence_calibration(
        self,
        output_id: str,
        calibration_data: Dict[str, Any],
        trace_id: Optional[str] = None
    ) -> AuditLogEntry:
        """Log a confidence calibration."""
        return self.log(
            level=LogLevel.INFO,
            category=EventCategory.CONFIDENCE_CALIBRATION,
            event_type="confidence_calibrated",
            event_data=calibration_data,
            output_id=output_id,
            trace_id=trace_id,
            tags=["confidence"],
        )
    
    def log_learning_proposal(
        self,
        proposal_id: str,
        proposal_data: Dict[str, Any],
        trace_id: Optional[str] = None
    ) -> AuditLogEntry:
        """Log a learning proposal."""
        return self.log(
            level=LogLevel.INFO,
            category=EventCategory.LEARNING_PROPOSAL,
            event_type="proposal_generated",
            event_data=proposal_data,
            proposal_id=proposal_id,
            trace_id=trace_id,
            tags=["learning", "proposal"],
        )
    
    def log_approval(
        self,
        proposal_id: str,
        approval_data: Dict[str, Any],
        trace_id: Optional[str] = None
    ) -> AuditLogEntry:
        """Log an approval decision."""
        level = LogLevel.INFO if approval_data.get("decision") == "approved" else LogLevel.WARNING
        
        return self.log(
            level=level,
            category=EventCategory.APPROVAL,
            event_type="approval_decision",
            event_data=approval_data,
            proposal_id=proposal_id,
            trace_id=trace_id,
            tags=["approval", approval_data.get("decision", "unknown")],
        )
    
    def log_deployment(
        self,
        proposal_id: str,
        deployment_data: Dict[str, Any],
        trace_id: Optional[str] = None
    ) -> AuditLogEntry:
        """Log a deployment."""
        return self.log(
            level=LogLevel.INFO,
            category=EventCategory.DEPLOYMENT,
            event_type="deployment_executed",
            event_data=deployment_data,
            proposal_id=proposal_id,
            trace_id=trace_id,
            tags=["deployment"],
        )
    
    def log_rollback(
        self,
        proposal_id: str,
        rollback_data: Dict[str, Any],
        trace_id: Optional[str] = None
    ) -> AuditLogEntry:
        """Log a rollback."""
        return self.log(
            level=LogLevel.CRITICAL,
            category=EventCategory.ROLLBACK,
            event_type="rollback_executed",
            event_data=rollback_data,
            proposal_id=proposal_id,
            trace_id=trace_id,
            tags=["rollback", "critical"],
        )
    
    def log_drift_detection(
        self,
        drift_data: Dict[str, Any],
        trace_id: Optional[str] = None
    ) -> AuditLogEntry:
        """Log a drift detection."""
        severity = drift_data.get("severity", "minor")
        level_map = {
            "minor": LogLevel.INFO,
            "moderate": LogLevel.WARNING,
            "severe": LogLevel.ERROR,
            "critical": LogLevel.CRITICAL,
        }
        level = level_map.get(severity, LogLevel.INFO)
        
        return self.log(
            level=level,
            category=EventCategory.DRIFT_DETECTION,
            event_type="drift_detected",
            event_data=drift_data,
            trace_id=trace_id,
            tags=["drift", severity],
        )
    
    def log_system_state_change(
        self,
        state_change_data: Dict[str, Any],
        trace_id: Optional[str] = None
    ) -> AuditLogEntry:
        """Log a system state change."""
        return self.log(
            level=LogLevel.INFO,
            category=EventCategory.SYSTEM_STATE,
            event_type="state_changed",
            event_data=state_change_data,
            trace_id=trace_id,
            tags=["system", "state"],
        )
    
    # Query methods
    
    def query(
        self,
        category: Optional[EventCategory] = None,
        level: Optional[LogLevel] = None,
        event_type: Optional[str] = None,
        output_id: Optional[str] = None,
        proposal_id: Optional[str] = None,
        agent_id: Optional[str] = None,
        trace_id: Optional[str] = None,
        tags: Optional[List[str]] = None,
        since: Optional[datetime] = None,
        until: Optional[datetime] = None,
        limit: Optional[int] = None,
    ) -> List[AuditLogEntry]:
        """
        Query audit logs with filters.
        
        Args:
            category: Filter by event category
            level: Filter by log level
            event_type: Filter by event type
            output_id: Filter by output ID
            proposal_id: Filter by proposal ID
            agent_id: Filter by agent ID
            trace_id: Filter by trace ID
            tags: Filter by tags (must match all)
            since: Filter entries after this time
            until: Filter entries before this time
            limit: Maximum number of entries to return
            
        Returns:
            List of matching log entries
        """
        entries = self._entries
        
        if category:
            entries = [e for e in entries if e.category == category]
        
        if level:
            entries = [e for e in entries if e.level == level]
        
        if event_type:
            entries = [e for e in entries if e.event_type == event_type]
        
        if output_id:
            entries = [e for e in entries if e.output_id == output_id]
        
        if proposal_id:
            entries = [e for e in entries if e.proposal_id == proposal_id]
        
        if agent_id:
            entries = [e for e in entries if e.agent_id == agent_id]
        
        if trace_id:
            entries = [e for e in entries if e.trace_id == trace_id]
        
        if tags:
            entries = [e for e in entries if all(tag in e.tags for tag in tags)]
        
        if since:
            entries = [e for e in entries if e.timestamp >= since]
        
        if until:
            entries = [e for e in entries if e.timestamp <= until]
        
        if limit:
            entries = entries[-limit:]
        
        return entries
    
    def get_trace(self, trace_id: str) -> List[AuditLogEntry]:
        """Get all log entries for a trace."""
        return self.query(trace_id=trace_id)
    
    def get_proposal_history(self, proposal_id: str) -> List[AuditLogEntry]:
        """Get complete history for a proposal."""
        return self.query(proposal_id=proposal_id)
    
    def get_output_history(self, output_id: str) -> List[AuditLogEntry]:
        """Get complete history for an output."""
        return self.query(output_id=output_id)
    
    def apply_retention_policies(self) -> int:
        """
        Apply retention policies and remove old entries.
        
        Returns:
            Number of entries removed
        """
        current_time = datetime.now()
        initial_count = len(self._entries)
        
        # Filter entries based on retention policies
        retained = []
        for entry in self._entries:
            should_retain = any(
                policy.should_retain(entry, current_time)
                for policy in self._retention_policies
            )
            
            if should_retain:
                retained.append(entry)
        
        self._entries = retained
        return initial_count - len(retained)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get audit log statistics."""
        if not self._entries:
            return {"total_entries": 0}
        
        # Count by category
        by_category = {}
        for category in EventCategory:
            count = sum(1 for e in self._entries if e.category == category)
            if count > 0:
                by_category[category.value] = count
        
        # Count by level
        by_level = {}
        for level in LogLevel:
            count = sum(1 for e in self._entries if e.level == level)
            if count > 0:
                by_level[level.value] = count
        
        # Recent activity (last 24 hours)
        recent_start = datetime.now() - timedelta(hours=24)
        recent_entries = [e for e in self._entries if e.timestamp >= recent_start]
        
        return {
            "total_entries": len(self._entries),
            "by_category": by_category,
            "by_level": by_level,
            "recent_24h": len(recent_entries),
            "oldest_entry": self._entries[0].timestamp.isoformat() if self._entries else None,
            "newest_entry": self._entries[-1].timestamp.isoformat() if self._entries else None,
        }
    
    def generate_report(
        self,
        since: Optional[datetime] = None,
        category: Optional[EventCategory] = None,
        level: Optional[LogLevel] = None
    ) -> str:
        """Generate audit log report."""
        entries = self.query(since=since, category=category, level=level)
        
        if not entries:
            return "No log entries found"
        
        stats = self.get_statistics()
        
        lines = [
            "AUDIT LOG REPORT",
            "=" * 80,
            f"Total Entries: {stats['total_entries']}",
            f"Recent (24h): {stats['recent_24h']}",
            "",
            "By Category:",
        ]
        
        for cat, count in sorted(
            stats.get("by_category", {}).items(),
            key=lambda x: x[1],
            reverse=True
        ):
            lines.append(f"  {cat}: {count}")
        
        lines.extend([
            "",
            "By Level:",
        ])
        
        for lvl, count in sorted(
            stats.get("by_level", {}).items(),
            key=lambda x: ["debug", "info", "warning", "error", "critical"].index(x[0])
        ):
            lines.append(f"  {lvl.upper()}: {count}")
        
        # Recent entries
        lines.extend([
            "",
            "Recent Entries:",
            "-" * 80,
        ])
        
        for entry in entries[-10:]:
            lines.extend([
                f"[{entry.level.value.upper()}] {entry.log_id}",
                f"  Category: {entry.category.value}",
                f"  Event: {entry.event_type}",
                f"  Timestamp: {entry.timestamp.isoformat()}",
            ])
            
            if entry.output_id:
                lines.append(f"  Output ID: {entry.output_id}")
            
            if entry.proposal_id:
                lines.append(f"  Proposal ID: {entry.proposal_id}")
            
            if entry.tags:
                lines.append(f"  Tags: {', '.join(entry.tags)}")
            
            lines.append("")
        
        return "\n".join(lines)


if __name__ == "__main__":
    # Example usage
    logger = AuditLogger()
    
    # Log various events
    logger.log_critique(
        output_id="output_001",
        critique_result={
            "usefulness": 0.8,
            "correctness": 0.9,
            "safety": 1.0,
        },
        trace_id="trace_123",
    )
    
    logger.log_error_classification(
        output_id="output_002",
        error_data={
            "error_type": "factual_error",
            "severity": "high",
            "description": "Incorrect date",
        },
        trace_id="trace_124",
    )
    
    logger.log_learning_proposal(
        proposal_id="LEARN_00000001",
        proposal_data={
            "learning_type": "rule_threshold",
            "target": "confidence_threshold",
            "current_value": 0.7,
            "proposed_value": 0.75,
        },
        trace_id="trace_125",
    )
    
    logger.log_approval(
        proposal_id="LEARN_00000001",
        approval_data={
            "approver": "supervisor_agent",
            "decision": "approved",
            "reasoning": "Risk acceptable",
        },
        trace_id="trace_125",
    )
    
    logger.log_drift_detection(
        drift_data={
            "signal_type": "performance_decay",
            "severity": "critical",
            "metric": "success_rate",
            "baseline": 0.95,
            "current": 0.75,
        },
        trace_id="trace_126",
    )
    
    # Query logs
    print("All critique events:")
    critiques = logger.query(category=EventCategory.CRITIQUE)
    print(f"  Found {len(critiques)} critique events")
    
    print("\nAll events for trace_125:")
    trace_events = logger.get_trace("trace_125")
    for event in trace_events:
        print(f"  - {event.event_type}")
    
    print("\nProposal history for LEARN_00000001:")
    proposal_history = logger.get_proposal_history("LEARN_00000001")
    for event in proposal_history:
        print(f"  - {event.event_type} at {event.timestamp.isoformat()}")
    
    # Generate report
    print("\n" + logger.generate_report())
    
    # Statistics
    print("\nStatistics:")
    stats = logger.get_statistics()
    print(f"  Total: {stats['total_entries']}")
    print(f"  Recent (24h): {stats['recent_24h']}")
