# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Compliance Logger
# ═══════════════════════════════════════════════════════════════════════════════

"""
Compliance-focused logging.

Specialized logging for compliance and regulatory requirements.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Callable


class LogLevel(Enum):
    """Log levels."""
    TRACE = "trace"
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"
    COMPLIANCE = "compliance"


class ComplianceArea(Enum):
    """Compliance areas."""
    DATA_PROTECTION = "data_protection"
    ACCESS_CONTROL = "access_control"
    AUDIT = "audit"
    SECURITY = "security"
    PRIVACY = "privacy"
    CONSENT = "consent"
    RETENTION = "retention"


@dataclass
class ComplianceLogEntry:
    """Compliance log entry."""
    id: str
    timestamp: datetime
    level: LogLevel
    area: ComplianceArea
    framework: str
    requirement: str
    action: str
    actor: str
    outcome: str
    details: Dict[str, Any]
    evidence: Optional[str] = None


class ComplianceLogger:
    """
    Compliance logger.
    
    Specialized logging for compliance requirements.
    """
    
    def __init__(self):
        self._entries: List[ComplianceLogEntry] = []
        self._entry_counter = 0
        
        # Handlers by level
        self._handlers: Dict[LogLevel, List[Callable]] = {
            level: [] for level in LogLevel
        }
        
        # Required frameworks
        self._frameworks: Dict[str, Dict[str, Any]] = {}
        
        # Statistics
        self._stats = {
            "total_entries": 0,
            "by_level": {},
            "by_area": {},
            "by_framework": {},
        }
    
    def register_framework(
        self,
        framework_id: str,
        name: str,
        requirements: List[str],
    ) -> None:
        """Register compliance framework."""
        self._frameworks[framework_id] = {
            "name": name,
            "requirements": requirements,
            "logged": {},
        }
    
    def log(
        self,
        level: LogLevel,
        area: ComplianceArea,
        framework: str,
        requirement: str,
        action: str,
        actor: str,
        outcome: str,
        details: Dict[str, Any],
        evidence: Optional[str] = None,
    ) -> ComplianceLogEntry:
        """Log compliance event."""
        self._entry_counter += 1
        
        entry = ComplianceLogEntry(
            id=f"CL-{self._entry_counter:08d}",
            timestamp=datetime.now(),
            level=level,
            area=area,
            framework=framework,
            requirement=requirement,
            action=action,
            actor=actor,
            outcome=outcome,
            details=details,
            evidence=evidence,
        )
        
        self._entries.append(entry)
        self._update_stats(entry)
        self._update_framework(entry)
        self._notify_handlers(entry)
        
        return entry
    
    def log_compliance(
        self,
        area: ComplianceArea,
        framework: str,
        requirement: str,
        action: str,
        actor: str,
        compliant: bool,
        details: Dict[str, Any],
    ) -> ComplianceLogEntry:
        """Log compliance check result."""
        return self.log(
            level=LogLevel.COMPLIANCE,
            area=area,
            framework=framework,
            requirement=requirement,
            action=action,
            actor=actor,
            outcome="compliant" if compliant else "violation",
            details=details,
        )
    
    def log_data_access(
        self,
        framework: str,
        data_type: str,
        accessor: str,
        purpose: str,
        authorized: bool,
    ) -> ComplianceLogEntry:
        """Log data access event."""
        return self.log(
            level=LogLevel.INFO if authorized else LogLevel.WARNING,
            area=ComplianceArea.DATA_PROTECTION,
            framework=framework,
            requirement="data_access_logging",
            action="data_access",
            actor=accessor,
            outcome="authorized" if authorized else "unauthorized",
            details={
                "data_type": data_type,
                "purpose": purpose,
            },
        )
    
    def log_consent(
        self,
        framework: str,
        subject: str,
        purpose: str,
        granted: bool,
        method: str,
    ) -> ComplianceLogEntry:
        """Log consent event."""
        return self.log(
            level=LogLevel.INFO,
            area=ComplianceArea.CONSENT,
            framework=framework,
            requirement="consent_management",
            action="consent_" + ("grant" if granted else "withdraw"),
            actor=subject,
            outcome="consent_recorded",
            details={
                "purpose": purpose,
                "method": method,
                "granted": granted,
            },
        )
    
    def log_retention(
        self,
        framework: str,
        data_type: str,
        action: str,
        retention_period: str,
        actor: str,
    ) -> ComplianceLogEntry:
        """Log retention event."""
        return self.log(
            level=LogLevel.INFO,
            area=ComplianceArea.RETENTION,
            framework=framework,
            requirement="data_retention",
            action=action,
            actor=actor,
            outcome="retention_applied",
            details={
                "data_type": data_type,
                "retention_period": retention_period,
            },
        )
    
    def _update_stats(self, entry: ComplianceLogEntry) -> None:
        """Update statistics."""
        self._stats["total_entries"] += 1
        
        level_key = entry.level.value
        self._stats["by_level"][level_key] = (
            self._stats["by_level"].get(level_key, 0) + 1
        )
        
        area_key = entry.area.value
        self._stats["by_area"][area_key] = (
            self._stats["by_area"].get(area_key, 0) + 1
        )
        
        self._stats["by_framework"][entry.framework] = (
            self._stats["by_framework"].get(entry.framework, 0) + 1
        )
    
    def _update_framework(self, entry: ComplianceLogEntry) -> None:
        """Update framework tracking."""
        if entry.framework in self._frameworks:
            req = entry.requirement
            if req not in self._frameworks[entry.framework]["logged"]:
                self._frameworks[entry.framework]["logged"][req] = []
            self._frameworks[entry.framework]["logged"][req].append(entry.id)
    
    def _notify_handlers(self, entry: ComplianceLogEntry) -> None:
        """Notify registered handlers."""
        for handler in self._handlers.get(entry.level, []):
            try:
                handler(entry)
            except Exception:
                pass
    
    def add_handler(
        self,
        level: LogLevel,
        handler: Callable[[ComplianceLogEntry], None],
    ) -> None:
        """Add handler for log level."""
        self._handlers[level].append(handler)
    
    def query(
        self,
        area: Optional[ComplianceArea] = None,
        framework: Optional[str] = None,
        level: Optional[LogLevel] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100,
    ) -> List[ComplianceLogEntry]:
        """Query compliance logs."""
        results = self._entries
        
        if area:
            results = [e for e in results if e.area == area]
        
        if framework:
            results = [e for e in results if e.framework == framework]
        
        if level:
            results = [e for e in results if e.level == level]
        
        if start_time:
            results = [e for e in results if e.timestamp >= start_time]
        
        if end_time:
            results = [e for e in results if e.timestamp <= end_time]
        
        return results[-limit:]
    
    def get_framework_coverage(self, framework_id: str) -> Dict[str, Any]:
        """Get logging coverage for framework."""
        if framework_id not in self._frameworks:
            return {"error": "Framework not registered"}
        
        fw = self._frameworks[framework_id]
        logged = set(fw["logged"].keys())
        required = set(fw["requirements"])
        
        return {
            "framework": fw["name"],
            "total_requirements": len(required),
            "logged_requirements": len(logged & required),
            "coverage": len(logged & required) / len(required) if required else 0,
            "missing": list(required - logged),
        }
    
    def get_violations(
        self,
        framework: Optional[str] = None,
        limit: int = 100,
    ) -> List[ComplianceLogEntry]:
        """Get violation entries."""
        violations = [
            e for e in self._entries
            if e.outcome == "violation"
        ]
        
        if framework:
            violations = [e for e in violations if e.framework == framework]
        
        return violations[-limit:]
    
    def export(
        self,
        format: str = "json",
        start: int = 0,
        count: Optional[int] = None,
    ) -> Any:
        """Export log entries."""
        entries = self._entries[start:start + count if count else None]
        
        if format == "json":
            return [
                {
                    "id": e.id,
                    "timestamp": e.timestamp.isoformat(),
                    "level": e.level.value,
                    "area": e.area.value,
                    "framework": e.framework,
                    "requirement": e.requirement,
                    "action": e.action,
                    "actor": e.actor,
                    "outcome": e.outcome,
                    "details": e.details,
                    "evidence": e.evidence,
                }
                for e in entries
            ]
        
        return entries
    
    def get_stats(self) -> Dict[str, Any]:
        """Get logger statistics."""
        return {
            **self._stats,
            "frameworks_registered": len(self._frameworks),
            "violations": len(self.get_violations()),
        }
