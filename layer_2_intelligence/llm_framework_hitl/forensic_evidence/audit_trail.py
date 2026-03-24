"""
Audit Trail Engine

Immutable audit logging and compliance tracking.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json
import hashlib


class EventSeverity(Enum):
    """Audit event severity levels"""
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"
    COMPLIANCE = "compliance"


class EventCategory(Enum):
    """Audit event categories"""
    ACCESS = "access"
    MODIFICATION = "modification"
    TRANSFER = "transfer"
    VERIFICATION = "verification"
    COLLECTION = "collection"
    DELETION = "deletion"
    EXPORT = "export"
    SYSTEM = "system"


@dataclass
class AuditEvent:
    """Immutable audit event"""
    event_id: str
    timestamp: datetime
    category: EventCategory
    severity: EventSeverity
    actor: str
    action: str
    resource: str
    outcome: str
    details: Dict[str, Any] = field(default_factory=dict)
    previous_event_hash: Optional[str] = None
    event_hash: Optional[str] = None
    
    def compute_hash(self) -> str:
        """Compute event hash for chain integrity"""
        data = {
            'event_id': self.event_id,
            'timestamp': self.timestamp.isoformat(),
            'category': self.category.value,
            'severity': self.severity.value,
            'actor': self.actor,
            'action': self.action,
            'resource': self.resource,
            'outcome': self.outcome,
            'details': self.details,
            'previous_event_hash': self.previous_event_hash
        }
        json_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(json_str.encode('utf-8')).hexdigest()


class AuditLogger:
    """
    Immutable audit trail logger.
    
    Features:
    - Append-only audit log
    - Event chaining for tamper detection
    - Category-based filtering
    - Severity-based alerting
    """
    
    def __init__(self, audit_id: str):
        self.audit_id = audit_id
        self.events: List[AuditEvent] = []
        self.event_count = 0
        self.last_event_hash: Optional[str] = None
    
    def log_event(
        self,
        category: EventCategory,
        severity: EventSeverity,
        actor: str,
        action: str,
        resource: str,
        outcome: str,
        details: Optional[Dict[str, Any]] = None
    ) -> AuditEvent:
        """Log an audit event"""
        event = AuditEvent(
            event_id=f"{self.audit_id}_{self.event_count}",
            timestamp=datetime.now(),
            category=category,
            severity=severity,
            actor=actor,
            action=action,
            resource=resource,
            outcome=outcome,
            details=details or {},
            previous_event_hash=self.last_event_hash
        )
        
        # Compute event hash
        event.event_hash = event.compute_hash()
        
        # Append to log
        self.events.append(event)
        self.last_event_hash = event.event_hash
        self.event_count += 1
        
        return event
    
    def verify_chain_integrity(self) -> bool:
        """Verify audit trail has not been tampered with"""
        if not self.events:
            return True
        
        previous_hash = None
        
        for event in self.events:
            # Check previous hash matches
            if event.previous_event_hash != previous_hash:
                return False
            
            # Verify event hash
            computed_hash = event.compute_hash()
            if computed_hash != event.event_hash:
                return False
            
            previous_hash = event.event_hash
        
        return True
    
    def get_events(
        self,
        category: Optional[EventCategory] = None,
        severity: Optional[EventSeverity] = None,
        actor: Optional[str] = None,
        resource: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> List[AuditEvent]:
        """Query audit events by criteria"""
        results = []
        
        for event in self.events:
            # Apply filters
            if category and event.category != category:
                continue
            
            if severity and event.severity != severity:
                continue
            
            if actor and event.actor != actor:
                continue
            
            if resource and event.resource != resource:
                continue
            
            if start_time and event.timestamp < start_time:
                continue
            
            if end_time and event.timestamp > end_time:
                continue
            
            results.append(event)
        
        return results
    
    def get_event_timeline(self, resource: str) -> List[AuditEvent]:
        """Get timeline of events for a resource"""
        return sorted(
            [e for e in self.events if e.resource == resource],
            key=lambda e: e.timestamp
        )


class ComplianceRule:
    """Compliance rule definition"""
    
    def __init__(
        self,
        rule_id: str,
        name: str,
        description: str,
        required_events: List[str],
        frequency: str = "always"
    ):
        self.rule_id = rule_id
        self.name = name
        self.description = description
        self.required_events = required_events
        self.frequency = frequency
    
    def check_compliance(self, events: List[AuditEvent]) -> bool:
        """Check if events satisfy compliance rule"""
        event_actions = {e.action for e in events}
        required_set = set(self.required_events)
        
        return required_set.issubset(event_actions)


@dataclass
class ComplianceViolation:
    """Compliance violation record"""
    violation_id: str
    rule_id: str
    resource: str
    detected_at: datetime
    severity: EventSeverity
    description: str
    missing_events: List[str] = field(default_factory=list)


class ComplianceTracker:
    """
    Compliance tracking and enforcement.
    
    Features:
    - Define compliance rules
    - Monitor for violations
    - Generate compliance reports
    - Track remediation
    """
    
    def __init__(self):
        self.rules: Dict[str, ComplianceRule] = {}
        self.violations: List[ComplianceViolation] = []
        self.compliance_checks = 0
    
    def add_rule(self, rule: ComplianceRule) -> None:
        """Add compliance rule"""
        self.rules[rule.rule_id] = rule
    
    def check_compliance(
        self,
        resource: str,
        events: List[AuditEvent]
    ) -> List[ComplianceViolation]:
        """Check compliance for a resource"""
        violations = []
        self.compliance_checks += 1
        
        for rule in self.rules.values():
            is_compliant = rule.check_compliance(events)
            
            if not is_compliant:
                # Find missing events
                event_actions = {e.action for e in events}
                missing = set(rule.required_events) - event_actions
                
                violation = ComplianceViolation(
                    violation_id=f"violation_{len(self.violations)}",
                    rule_id=rule.rule_id,
                    resource=resource,
                    detected_at=datetime.now(),
                    severity=EventSeverity.COMPLIANCE,
                    description=f"Compliance rule '{rule.name}' violated",
                    missing_events=list(missing)
                )
                
                violations.append(violation)
                self.violations.append(violation)
        
        return violations
    
    def get_violations(
        self,
        resource: Optional[str] = None,
        rule_id: Optional[str] = None,
        severity: Optional[EventSeverity] = None
    ) -> List[ComplianceViolation]:
        """Query compliance violations"""
        results = []
        
        for violation in self.violations:
            if resource and violation.resource != resource:
                continue
            
            if rule_id and violation.rule_id != rule_id:
                continue
            
            if severity and violation.severity != severity:
                continue
            
            results.append(violation)
        
        return results
    
    def get_compliance_report(self) -> Dict[str, Any]:
        """Generate compliance summary report"""
        total_rules = len(self.rules)
        total_violations = len(self.violations)
        
        violations_by_rule = {}
        for violation in self.violations:
            rule_id = violation.rule_id
            violations_by_rule[rule_id] = violations_by_rule.get(rule_id, 0) + 1
        
        return {
            'total_rules': total_rules,
            'total_violations': total_violations,
            'compliance_checks': self.compliance_checks,
            'violations_by_rule': violations_by_rule,
            'compliance_rate': 1.0 - (total_violations / max(1, self.compliance_checks))
        }


class AuditTrailEngine:
    """
    Comprehensive audit trail management.
    
    Features:
    - Multi-logger support
    - Compliance tracking
    - Chain integrity verification
    - Audit reporting
    """
    
    def __init__(self, case_id: str):
        self.case_id = case_id
        self.loggers: Dict[str, AuditLogger] = {}
        self.compliance_tracker = ComplianceTracker()
        self.default_logger = self._create_logger("default")
        
        # Statistics
        self.stats = {
            'total_events': 0,
            'by_category': {},
            'by_severity': {},
            'integrity_checks': 0,
            'chain_violations': 0
        }
    
    def _create_logger(self, audit_id: str) -> AuditLogger:
        """Create a new audit logger"""
        logger = AuditLogger(f"{self.case_id}_{audit_id}")
        self.loggers[audit_id] = logger
        return logger
    
    def get_logger(self, audit_id: str = "default") -> AuditLogger:
        """Get or create audit logger"""
        if audit_id not in self.loggers:
            return self._create_logger(audit_id)
        return self.loggers[audit_id]
    
    def log(
        self,
        category: EventCategory,
        severity: EventSeverity,
        actor: str,
        action: str,
        resource: str,
        outcome: str,
        details: Optional[Dict[str, Any]] = None,
        audit_id: str = "default"
    ) -> AuditEvent:
        """Log audit event"""
        logger = self.get_logger(audit_id)
        event = logger.log_event(category, severity, actor, action, resource, outcome, details)
        
        # Update stats
        self.stats['total_events'] += 1
        self.stats['by_category'][category.value] = self.stats['by_category'].get(category.value, 0) + 1
        self.stats['by_severity'][severity.value] = self.stats['by_severity'].get(severity.value, 0) + 1
        
        return event
    
    def verify_all_chains(self) -> Dict[str, bool]:
        """Verify integrity of all audit chains"""
        results = {}
        
        for audit_id, logger in self.loggers.items():
            is_valid = logger.verify_chain_integrity()
            results[audit_id] = is_valid
            
            self.stats['integrity_checks'] += 1
            if not is_valid:
                self.stats['chain_violations'] += 1
        
        return results
    
    def search_events(
        self,
        category: Optional[EventCategory] = None,
        severity: Optional[EventSeverity] = None,
        actor: Optional[str] = None,
        resource: Optional[str] = None,
        audit_id: Optional[str] = None
    ) -> List[AuditEvent]:
        """Search across all audit logs"""
        all_events = []
        
        # Determine which loggers to search
        loggers = [self.loggers[audit_id]] if audit_id and audit_id in self.loggers else self.loggers.values()
        
        for logger in loggers:
            events = logger.get_events(
                category=category,
                severity=severity,
                actor=actor,
                resource=resource
            )
            all_events.extend(events)
        
        # Sort by timestamp
        return sorted(all_events, key=lambda e: e.timestamp, reverse=True)
    
    def add_compliance_rule(self, rule: ComplianceRule) -> None:
        """Add compliance rule"""
        self.compliance_tracker.add_rule(rule)
    
    def check_resource_compliance(self, resource: str) -> List[ComplianceViolation]:
        """Check compliance for a specific resource"""
        # Get all events for resource
        events = self.search_events(resource=resource)
        
        # Check compliance
        return self.compliance_tracker.check_compliance(resource, events)
    
    def generate_audit_report(
        self,
        resource: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Generate comprehensive audit report"""
        events = self.search_events(resource=resource)
        
        # Filter by time if provided
        if start_time:
            events = [e for e in events if e.timestamp >= start_time]
        if end_time:
            events = [e for e in events if e.timestamp <= end_time]
        
        # Analyze events
        actors = {e.actor for e in events}
        categories = {}
        for e in events:
            categories[e.category.value] = categories.get(e.category.value, 0) + 1
        
        # Get compliance info
        compliance_report = self.compliance_tracker.get_compliance_report()
        
        # Chain integrity
        chain_status = self.verify_all_chains()
        
        return {
            'resource': resource or 'all',
            'time_range': {
                'start': start_time.isoformat() if start_time else None,
                'end': end_time.isoformat() if end_time else None
            },
            'event_count': len(events),
            'unique_actors': len(actors),
            'events_by_category': categories,
            'compliance': compliance_report,
            'chain_integrity': all(chain_status.values()),
            'chain_details': chain_status,
            'statistics': self.stats
        }
    
    def export_audit_trail(
        self,
        audit_id: str = "default",
        format: str = "json"
    ) -> str:
        """Export audit trail for archival"""
        logger = self.get_logger(audit_id)
        
        export_data = {
            'audit_id': audit_id,
            'case_id': self.case_id,
            'event_count': logger.event_count,
            'last_event_hash': logger.last_event_hash,
            'events': [
                {
                    'event_id': e.event_id,
                    'timestamp': e.timestamp.isoformat(),
                    'category': e.category.value,
                    'severity': e.severity.value,
                    'actor': e.actor,
                    'action': e.action,
                    'resource': e.resource,
                    'outcome': e.outcome,
                    'details': e.details,
                    'event_hash': e.event_hash,
                    'previous_event_hash': e.previous_event_hash
                }
                for e in logger.events
            ]
        }
        
        if format == "json":
            return json.dumps(export_data, indent=2)
        
        return str(export_data)
