# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Audit Rules
# ═══════════════════════════════════════════════════════════════════════════════

"""
Audit rules engine.

Defines and manages audit requirements and schedules.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional


class AuditFrequency(Enum):
    """Audit frequency options."""
    CONTINUOUS = "continuous"
    HOURLY = "hourly"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    ANNUAL = "annual"
    ON_DEMAND = "on_demand"


class AuditScope(Enum):
    """Scope of audit."""
    FULL = "full"
    TARGETED = "targeted"
    SAMPLE = "sample"
    EXCEPTION = "exception"


@dataclass
class AuditRule:
    """Audit rule definition."""
    id: str
    name: str
    description: str
    scope: AuditScope
    frequency: AuditFrequency
    targets: List[str] = field(default_factory=list)
    retention_days: int = 365
    automated: bool = True
    evidence_required: List[str] = field(default_factory=list)


@dataclass
class AuditSchedule:
    """Scheduled audit instance."""
    rule_id: str
    scheduled_time: datetime
    completed: bool = False
    findings: List[str] = field(default_factory=list)


class AuditRules:
    """
    Audit rules engine.
    
    Manages audit rules and schedules.
    """
    
    def __init__(self):
        self._rules: Dict[str, AuditRule] = {}
        self._schedules: List[AuditSchedule] = []
        self._findings: List[Dict[str, Any]] = []
        
        # Initialize default audit rules
        self._init_default_rules()
        
        # Statistics
        self._stats = {
            "total_audits": 0,
            "findings": 0,
            "overdue_audits": 0,
        }
    
    def _init_default_rules(self) -> None:
        """Initialize default audit rules."""
        self.add_rule(AuditRule(
            id="access_audit",
            name="Access Control Audit",
            description="Audit of access control and permissions",
            scope=AuditScope.FULL,
            frequency=AuditFrequency.DAILY,
            targets=["access_logs", "permission_changes"],
            evidence_required=["access_logs", "permission_matrix"],
        ))
        
        self.add_rule(AuditRule(
            id="data_handling_audit",
            name="Data Handling Audit",
            description="Audit of data processing activities",
            scope=AuditScope.SAMPLE,
            frequency=AuditFrequency.WEEKLY,
            targets=["data_flows", "processing_records"],
            evidence_required=["processing_logs", "consent_records"],
        ))
        
        self.add_rule(AuditRule(
            id="ai_decision_audit",
            name="AI Decision Audit",
            description="Audit of AI decision-making",
            scope=AuditScope.TARGETED,
            frequency=AuditFrequency.DAILY,
            targets=["ai_decisions", "model_outputs"],
            evidence_required=["decision_logs", "explanation_records"],
        ))
    
    def get_due_audits(self) -> List[AuditSchedule]:
        """Get audits that are due."""
        now = datetime.now()
        due = []
        
        for schedule in self._schedules:
            if not schedule.completed and schedule.scheduled_time <= now:
                due.append(schedule)
                self._stats["overdue_audits"] += 1
        
        return due
    
    def schedule_audit(
        self,
        rule_id: str,
        scheduled_time: Optional[datetime] = None,
    ) -> AuditSchedule:
        """Schedule an audit."""
        if rule_id not in self._rules:
            raise ValueError(f"Audit rule not found: {rule_id}")
        
        schedule = AuditSchedule(
            rule_id=rule_id,
            scheduled_time=scheduled_time or datetime.now(),
        )
        self._schedules.append(schedule)
        
        return schedule
    
    def execute_audit(
        self,
        rule_id: str,
        evidence: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Execute an audit and record findings."""
        if rule_id not in self._rules:
            return {"success": False, "error": "Rule not found"}
        
        rule = self._rules[rule_id]
        self._stats["total_audits"] += 1
        
        # Check required evidence
        missing_evidence = []
        for req in rule.evidence_required:
            if req not in evidence:
                missing_evidence.append(req)
        
        # Analyze evidence
        findings: List[str] = []
        
        if missing_evidence:
            findings.append(f"Missing evidence: {', '.join(missing_evidence)}")
        
        # Check for anomalies in evidence
        for key, value in evidence.items():
            if isinstance(value, dict):
                if value.get("anomalies"):
                    findings.append(f"Anomalies in {key}: {value['anomalies']}")
                if value.get("violations"):
                    findings.append(f"Violations in {key}: {value['violations']}")
        
        # Record findings
        for finding in findings:
            self._findings.append({
                "rule_id": rule_id,
                "finding": finding,
                "timestamp": datetime.now().isoformat(),
            })
            self._stats["findings"] += 1
        
        # Mark schedule as completed
        for schedule in self._schedules:
            if schedule.rule_id == rule_id and not schedule.completed:
                schedule.completed = True
                schedule.findings = findings
                break
        
        return {
            "success": True,
            "rule_id": rule_id,
            "findings_count": len(findings),
            "findings": findings,
            "evidence_complete": len(missing_evidence) == 0,
        }
    
    def add_rule(self, rule: AuditRule) -> None:
        """Add an audit rule."""
        self._rules[rule.id] = rule
    
    def get_rule(self, rule_id: str) -> Optional[AuditRule]:
        """Get an audit rule by ID."""
        return self._rules.get(rule_id)
    
    def get_findings(
        self,
        rule_id: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """Get audit findings."""
        findings = self._findings
        
        if rule_id:
            findings = [f for f in findings if f["rule_id"] == rule_id]
        
        return findings[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get audit rules statistics."""
        return {
            **self._stats,
            "total_rules": len(self._rules),
            "scheduled_audits": len(self._schedules),
            "completed_audits": len([s for s in self._schedules if s.completed]),
            "by_frequency": {
                f.value: len([r for r in self._rules.values() if r.frequency == f])
                for f in AuditFrequency
            },
        }
