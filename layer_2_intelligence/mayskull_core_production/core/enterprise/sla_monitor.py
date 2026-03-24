"""
SLA Monitoring Module
====================

Service Level Agreement monitoring with violation tracking and alerting.

Features:
- SLA definitions with multiple metrics
- Real-time compliance monitoring
- Violation detection and alerting
- Historical tracking and reporting
- Multi-tenant SLA management
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal
from enum import Enum
from typing import Dict, List, Optional, Set, Callable, Any
import uuid


class SLAMetricType(Enum):
    """Types of SLA metrics that can be monitored."""
    AVAILABILITY = "availability"  # System uptime percentage
    RESPONSE_TIME = "response_time"  # Average response time in ms
    THROUGHPUT = "throughput"  # Requests per second
    ERROR_RATE = "error_rate"  # Percentage of failed requests
    LATENCY_P95 = "latency_p95"  # 95th percentile latency
    LATENCY_P99 = "latency_p99"  # 99th percentile latency
    SUCCESS_RATE = "success_rate"  # Percentage of successful requests
    RESOLUTION_TIME = "resolution_time"  # Average issue resolution time in hours
    CUSTOM = "custom"  # Custom metric


class SLAStatus(Enum):
    """Status of an SLA."""
    ACTIVE = "active"
    SUSPENDED = "suspended"
    EXPIRED = "expired"
    DRAFT = "draft"


class ViolationSeverity(Enum):
    """Severity levels for SLA violations."""
    CRITICAL = "critical"  # Major breach requiring immediate action
    HIGH = "high"  # Significant violation
    MEDIUM = "medium"  # Minor violation
    LOW = "low"  # Warning level
    INFO = "info"  # Informational only


class ComplianceStatus(Enum):
    """Compliance status for SLA monitoring."""
    COMPLIANT = "compliant"  # Meeting all SLA targets
    AT_RISK = "at_risk"  # Close to violation threshold
    VIOLATED = "violated"  # SLA violated
    UNKNOWN = "unknown"  # Insufficient data


class AlertChannel(Enum):
    """Channels for sending SLA alerts."""
    EMAIL = "email"
    WEBHOOK = "webhook"
    SMS = "sms"
    SLACK = "slack"
    PAGERDUTY = "pagerduty"
    CUSTOM = "custom"


@dataclass
class SLATarget:
    """
    A specific target for an SLA metric.
    
    Defines the target value and threshold for a metric.
    """
    metric_type: SLAMetricType
    target_value: Decimal
    threshold_value: Decimal  # Warning threshold before violation
    operator: str = ">="  # Comparison operator: >=, <=, ==, >, <
    unit: str = "%"  # Unit of measurement
    description: str = ""
    
    def evaluate(self, actual_value: Decimal) -> ComplianceStatus:
        """
        Evaluate compliance based on actual value.
        
        Args:
            actual_value: The measured value to evaluate
            
        Returns:
            Compliance status
        """
        if self.operator == ">=":
            if actual_value >= self.target_value:
                return ComplianceStatus.COMPLIANT
            elif actual_value >= self.threshold_value:
                return ComplianceStatus.AT_RISK
            else:
                return ComplianceStatus.VIOLATED
        elif self.operator == "<=":
            if actual_value <= self.target_value:
                return ComplianceStatus.COMPLIANT
            elif actual_value <= self.threshold_value:
                return ComplianceStatus.AT_RISK
            else:
                return ComplianceStatus.VIOLATED
        elif self.operator == "==":
            if actual_value == self.target_value:
                return ComplianceStatus.COMPLIANT
            else:
                return ComplianceStatus.VIOLATED
        elif self.operator == ">":
            if actual_value > self.target_value:
                return ComplianceStatus.COMPLIANT
            elif actual_value > self.threshold_value:
                return ComplianceStatus.AT_RISK
            else:
                return ComplianceStatus.VIOLATED
        elif self.operator == "<":
            if actual_value < self.target_value:
                return ComplianceStatus.COMPLIANT
            elif actual_value < self.threshold_value:
                return ComplianceStatus.AT_RISK
            else:
                return ComplianceStatus.VIOLATED
        
        return ComplianceStatus.UNKNOWN
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "metric_type": self.metric_type.value,
            "target_value": str(self.target_value),
            "threshold_value": str(self.threshold_value),
            "operator": self.operator,
            "unit": self.unit,
            "description": self.description,
        }


@dataclass
class SLA:
    """
    Service Level Agreement definition.
    
    Defines commitments and targets for service quality.
    """
    sla_id: str
    name: str
    tenant_id: Optional[str] = None  # None for global SLAs
    targets: List[SLATarget] = field(default_factory=list)
    status: SLAStatus = SLAStatus.ACTIVE
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    description: str = ""
    tags: Set[str] = field(default_factory=set)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def is_active(self) -> bool:
        """Check if SLA is currently active."""
        if self.status != SLAStatus.ACTIVE:
            return False
        
        now = datetime.utcnow()
        if self.start_date and now < self.start_date:
            return False
        if self.end_date and now > self.end_date:
            return False
        
        return True
    
    def add_target(self, target: SLATarget) -> None:
        """Add a target to the SLA."""
        self.targets.append(target)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "sla_id": self.sla_id,
            "name": self.name,
            "tenant_id": self.tenant_id,
            "targets": [t.to_dict() for t in self.targets],
            "status": self.status.value,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "description": self.description,
            "tags": list(self.tags),
            "metadata": self.metadata,
        }


@dataclass
class MetricMeasurement:
    """
    A measurement of an SLA metric.
    
    Records actual values for monitoring.
    """
    measurement_id: str
    sla_id: str
    metric_type: SLAMetricType
    value: Decimal
    timestamp: datetime
    tenant_id: Optional[str] = None
    source: str = "system"
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "measurement_id": self.measurement_id,
            "sla_id": self.sla_id,
            "metric_type": self.metric_type.value,
            "value": str(self.value),
            "timestamp": self.timestamp.isoformat(),
            "tenant_id": self.tenant_id,
            "source": self.source,
            "metadata": self.metadata,
        }


@dataclass
class SLAViolation:
    """
    An SLA violation record.
    
    Tracks when SLA targets are not met.
    """
    violation_id: str
    sla_id: str
    target: SLATarget
    actual_value: Decimal
    expected_value: Decimal
    severity: ViolationSeverity
    timestamp: datetime
    tenant_id: Optional[str] = None
    resolved: bool = False
    resolved_at: Optional[datetime] = None
    notes: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def resolve(self, notes: str = "") -> None:
        """Mark violation as resolved."""
        self.resolved = True
        self.resolved_at = datetime.utcnow()
        if notes:
            self.notes = notes
    
    def duration(self) -> Optional[timedelta]:
        """Get duration of violation."""
        if not self.resolved or not self.resolved_at:
            return None
        return self.resolved_at - self.timestamp
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "violation_id": self.violation_id,
            "sla_id": self.sla_id,
            "target": self.target.to_dict(),
            "actual_value": str(self.actual_value),
            "expected_value": str(self.expected_value),
            "severity": self.severity.value,
            "timestamp": self.timestamp.isoformat(),
            "tenant_id": self.tenant_id,
            "resolved": self.resolved,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
            "notes": self.notes,
            "metadata": self.metadata,
        }


@dataclass
class AlertConfig:
    """
    Configuration for SLA violation alerts.
    
    Defines how and when to send alerts.
    """
    config_id: str
    sla_id: str
    channels: List[AlertChannel]
    severity_threshold: ViolationSeverity = ViolationSeverity.MEDIUM
    recipients: List[str] = field(default_factory=list)
    enabled: bool = True
    cooldown_minutes: int = 30  # Minimum time between duplicate alerts
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def should_alert(self, severity: ViolationSeverity) -> bool:
        """Check if alert should be sent for given severity."""
        if not self.enabled:
            return False
        
        severity_order = {
            ViolationSeverity.INFO: 0,
            ViolationSeverity.LOW: 1,
            ViolationSeverity.MEDIUM: 2,
            ViolationSeverity.HIGH: 3,
            ViolationSeverity.CRITICAL: 4,
        }
        
        return severity_order[severity] >= severity_order[self.severity_threshold]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "config_id": self.config_id,
            "sla_id": self.sla_id,
            "channels": [c.value for c in self.channels],
            "severity_threshold": self.severity_threshold.value,
            "recipients": self.recipients,
            "enabled": self.enabled,
            "cooldown_minutes": self.cooldown_minutes,
            "metadata": self.metadata,
        }


@dataclass
class ComplianceReport:
    """
    SLA compliance report for a period.
    
    Provides summary of SLA performance.
    """
    report_id: str
    sla_id: str
    period_start: datetime
    period_end: datetime
    overall_status: ComplianceStatus
    target_results: Dict[str, ComplianceStatus]  # metric_type -> status
    violation_count: int
    uptime_percentage: Decimal
    measurements_count: int
    tenant_id: Optional[str] = None
    generated_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "report_id": self.report_id,
            "sla_id": self.sla_id,
            "period_start": self.period_start.isoformat(),
            "period_end": self.period_end.isoformat(),
            "overall_status": self.overall_status.value,
            "target_results": {k: v.value for k, v in self.target_results.items()},
            "violation_count": self.violation_count,
            "uptime_percentage": str(self.uptime_percentage),
            "measurements_count": self.measurements_count,
            "tenant_id": self.tenant_id,
            "generated_at": self.generated_at.isoformat(),
            "metadata": self.metadata,
        }


class SLAMonitor:
    """
    SLA monitoring and violation tracking system.
    
    Monitors service level agreements and alerts on violations.
    """
    
    def __init__(self):
        """Initialize SLA monitor."""
        self._slas: Dict[str, SLA] = {}
        self._measurements: List[MetricMeasurement] = []
        self._violations: Dict[str, SLAViolation] = {}
        self._alert_configs: Dict[str, AlertConfig] = {}
        self._alert_handlers: Dict[AlertChannel, Callable] = {}
        self._last_alert_times: Dict[str, datetime] = {}  # For cooldown tracking
    
    # SLA Management
    
    def add_sla(self, sla: SLA) -> None:
        """
        Add or update an SLA definition.
        
        Args:
            sla: SLA to add
        """
        self._slas[sla.sla_id] = sla
    
    def get_sla(self, sla_id: str) -> Optional[SLA]:
        """Get SLA by ID."""
        return self._slas.get(sla_id)
    
    def list_slas(
        self,
        tenant_id: Optional[str] = None,
        status: Optional[SLAStatus] = None,
        active_only: bool = False,
    ) -> List[SLA]:
        """
        List SLAs with optional filtering.
        
        Args:
            tenant_id: Filter by tenant
            status: Filter by status
            active_only: Only return currently active SLAs
            
        Returns:
            List of matching SLAs
        """
        slas = list(self._slas.values())
        
        if tenant_id is not None:
            slas = [s for s in slas if s.tenant_id == tenant_id]
        
        if status is not None:
            slas = [s for s in slas if s.status == status]
        
        if active_only:
            slas = [s for s in slas if s.is_active()]
        
        return slas
    
    def update_sla_status(self, sla_id: str, status: SLAStatus) -> bool:
        """Update SLA status."""
        sla = self.get_sla(sla_id)
        if sla:
            sla.status = status
            return True
        return False
    
    # Metric Measurement
    
    def record_measurement(
        self,
        sla_id: str,
        metric_type: SLAMetricType,
        value: Decimal,
        tenant_id: Optional[str] = None,
        source: str = "system",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> MetricMeasurement:
        """
        Record a metric measurement.
        
        Args:
            sla_id: SLA being measured
            metric_type: Type of metric
            value: Measured value
            tenant_id: Optional tenant ID
            source: Source of measurement
            metadata: Additional data
            
        Returns:
            The recorded measurement
        """
        measurement = MetricMeasurement(
            measurement_id=f"meas_{uuid.uuid4().hex[:12]}",
            sla_id=sla_id,
            metric_type=metric_type,
            value=value,
            timestamp=datetime.utcnow(),
            tenant_id=tenant_id,
            source=source,
            metadata=metadata or {},
        )
        
        self._measurements.append(measurement)
        
        # Check for violations
        self._check_compliance(measurement)
        
        return measurement
    
    def get_measurements(
        self,
        sla_id: Optional[str] = None,
        metric_type: Optional[SLAMetricType] = None,
        tenant_id: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> List[MetricMeasurement]:
        """
        Get measurements with optional filtering.
        
        Args:
            sla_id: Filter by SLA
            metric_type: Filter by metric type
            tenant_id: Filter by tenant
            start_time: Filter by start time
            end_time: Filter by end time
            
        Returns:
            List of matching measurements
        """
        measurements = self._measurements
        
        if sla_id is not None:
            measurements = [m for m in measurements if m.sla_id == sla_id]
        
        if metric_type is not None:
            measurements = [m for m in measurements if m.metric_type == metric_type]
        
        if tenant_id is not None:
            measurements = [m for m in measurements if m.tenant_id == tenant_id]
        
        if start_time is not None:
            measurements = [m for m in measurements if m.timestamp >= start_time]
        
        if end_time is not None:
            measurements = [m for m in measurements if m.timestamp <= end_time]
        
        return measurements
    
    # Violation Management
    
    def _check_compliance(self, measurement: MetricMeasurement) -> None:
        """
        Check measurement against SLA targets and create violations if needed.
        
        Args:
            measurement: The measurement to check
        """
        sla = self.get_sla(measurement.sla_id)
        if not sla or not sla.is_active():
            return
        
        # Find matching targets
        for target in sla.targets:
            if target.metric_type != measurement.metric_type:
                continue
            
            status = target.evaluate(measurement.value)
            
            if status == ComplianceStatus.VIOLATED:
                self._create_violation(
                    sla=sla,
                    target=target,
                    actual_value=measurement.value,
                    severity=ViolationSeverity.HIGH,
                    tenant_id=measurement.tenant_id,
                )
            elif status == ComplianceStatus.AT_RISK:
                # Create info-level violation for at-risk status
                self._create_violation(
                    sla=sla,
                    target=target,
                    actual_value=measurement.value,
                    severity=ViolationSeverity.LOW,
                    tenant_id=measurement.tenant_id,
                )
    
    def _create_violation(
        self,
        sla: SLA,
        target: SLATarget,
        actual_value: Decimal,
        severity: ViolationSeverity,
        tenant_id: Optional[str] = None,
    ) -> SLAViolation:
        """Create a violation record and trigger alerts."""
        violation = SLAViolation(
            violation_id=f"viol_{uuid.uuid4().hex[:12]}",
            sla_id=sla.sla_id,
            target=target,
            actual_value=actual_value,
            expected_value=target.target_value,
            severity=severity,
            timestamp=datetime.utcnow(),
            tenant_id=tenant_id,
        )
        
        self._violations[violation.violation_id] = violation
        
        # Trigger alerts
        self._trigger_alerts(violation)
        
        return violation
    
    def get_violations(
        self,
        sla_id: Optional[str] = None,
        tenant_id: Optional[str] = None,
        severity: Optional[ViolationSeverity] = None,
        resolved: Optional[bool] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> List[SLAViolation]:
        """
        Get violations with optional filtering.
        
        Args:
            sla_id: Filter by SLA
            tenant_id: Filter by tenant
            severity: Filter by severity
            resolved: Filter by resolution status
            start_time: Filter by start time
            end_time: Filter by end time
            
        Returns:
            List of matching violations
        """
        violations = list(self._violations.values())
        
        if sla_id is not None:
            violations = [v for v in violations if v.sla_id == sla_id]
        
        if tenant_id is not None:
            violations = [v for v in violations if v.tenant_id == tenant_id]
        
        if severity is not None:
            violations = [v for v in violations if v.severity == severity]
        
        if resolved is not None:
            violations = [v for v in violations if v.resolved == resolved]
        
        if start_time is not None:
            violations = [v for v in violations if v.timestamp >= start_time]
        
        if end_time is not None:
            violations = [v for v in violations if v.timestamp <= end_time]
        
        return violations
    
    def resolve_violation(self, violation_id: str, notes: str = "") -> bool:
        """
        Resolve a violation.
        
        Args:
            violation_id: ID of violation to resolve
            notes: Optional resolution notes
            
        Returns:
            True if resolved, False if not found
        """
        violation = self._violations.get(violation_id)
        if violation:
            violation.resolve(notes)
            return True
        return False
    
    # Alert Management
    
    def add_alert_config(self, config: AlertConfig) -> None:
        """Add alert configuration for an SLA."""
        self._alert_configs[config.config_id] = config
    
    def register_alert_handler(
        self,
        channel: AlertChannel,
        handler: Callable[[SLAViolation, AlertConfig], None],
    ) -> None:
        """
        Register a handler for alert channel.
        
        Args:
            channel: Alert channel
            handler: Function to call when alert is triggered
        """
        self._alert_handlers[channel] = handler
    
    def _trigger_alerts(self, violation: SLAViolation) -> None:
        """Trigger alerts for a violation."""
        # Find alert configs for this SLA
        configs = [
            c for c in self._alert_configs.values()
            if c.sla_id == violation.sla_id and c.should_alert(violation.severity)
        ]
        
        for config in configs:
            # Check cooldown
            cooldown_key = f"{config.config_id}_{violation.sla_id}"
            last_alert = self._last_alert_times.get(cooldown_key)
            
            if last_alert:
                elapsed = (datetime.utcnow() - last_alert).total_seconds() / 60
                if elapsed < config.cooldown_minutes:
                    continue  # Still in cooldown
            
            # Send alerts on configured channels
            for channel in config.channels:
                handler = self._alert_handlers.get(channel)
                if handler:
                    try:
                        handler(violation, config)
                        self._last_alert_times[cooldown_key] = datetime.utcnow()
                    except Exception:
                        # Log error but don't fail
                        pass
    
    # Reporting
    
    def generate_compliance_report(
        self,
        sla_id: str,
        start_time: datetime,
        end_time: datetime,
        tenant_id: Optional[str] = None,
    ) -> ComplianceReport:
        """
        Generate compliance report for an SLA over a period.
        
        Args:
            sla_id: SLA to report on
            start_time: Start of reporting period
            end_time: End of reporting period
            tenant_id: Optional tenant filter
            
        Returns:
            Compliance report
        """
        sla = self.get_sla(sla_id)
        if not sla:
            raise ValueError(f"SLA not found: {sla_id}")
        
        # Get measurements for period
        measurements = self.get_measurements(
            sla_id=sla_id,
            tenant_id=tenant_id,
            start_time=start_time,
            end_time=end_time,
        )
        
        # Get violations for period
        violations = self.get_violations(
            sla_id=sla_id,
            tenant_id=tenant_id,
            start_time=start_time,
            end_time=end_time,
        )
        
        # Calculate compliance for each target
        target_results: Dict[str, ComplianceStatus] = {}
        for target in sla.targets:
            target_measurements = [
                m for m in measurements if m.metric_type == target.metric_type
            ]
            
            if not target_measurements:
                target_results[target.metric_type.value] = ComplianceStatus.UNKNOWN
                continue
            
            # Use most recent measurement
            latest = max(target_measurements, key=lambda m: m.timestamp)
            target_results[target.metric_type.value] = target.evaluate(latest.value)
        
        # Determine overall status
        statuses = list(target_results.values())
        if ComplianceStatus.VIOLATED in statuses:
            overall_status = ComplianceStatus.VIOLATED
        elif ComplianceStatus.AT_RISK in statuses:
            overall_status = ComplianceStatus.AT_RISK
        elif ComplianceStatus.UNKNOWN in statuses:
            overall_status = ComplianceStatus.UNKNOWN
        else:
            overall_status = ComplianceStatus.COMPLIANT
        
        # Calculate uptime (simplified - actual uptime percentage)
        uptime = Decimal("100.0")
        if violations:
            # Reduce uptime based on violations
            critical_violations = [v for v in violations if v.severity == ViolationSeverity.CRITICAL]
            uptime -= Decimal(len(critical_violations)) * Decimal("0.1")
            uptime = max(uptime, Decimal("0"))
        
        return ComplianceReport(
            report_id=f"report_{uuid.uuid4().hex[:12]}",
            sla_id=sla_id,
            period_start=start_time,
            period_end=end_time,
            overall_status=overall_status,
            target_results=target_results,
            violation_count=len(violations),
            uptime_percentage=uptime,
            measurements_count=len(measurements),
            tenant_id=tenant_id,
        )
    
    def get_statistics(
        self,
        tenant_id: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """
        Get monitoring statistics.
        
        Args:
            tenant_id: Optional tenant filter
            start_time: Optional start time
            end_time: Optional end time
            
        Returns:
            Statistics dictionary
        """
        slas = self.list_slas(tenant_id=tenant_id)
        violations = self.get_violations(
            tenant_id=tenant_id,
            start_time=start_time,
            end_time=end_time,
        )
        measurements = self.get_measurements(
            tenant_id=tenant_id,
            start_time=start_time,
            end_time=end_time,
        )
        
        # Count by severity
        violations_by_severity = {}
        for severity in ViolationSeverity:
            count = len([v for v in violations if v.severity == severity])
            violations_by_severity[severity.value] = count
        
        # Count active vs resolved
        active_violations = len([v for v in violations if not v.resolved])
        resolved_violations = len([v for v in violations if v.resolved])
        
        return {
            "total_slas": len(slas),
            "active_slas": len([s for s in slas if s.is_active()]),
            "total_measurements": len(measurements),
            "total_violations": len(violations),
            "active_violations": active_violations,
            "resolved_violations": resolved_violations,
            "violations_by_severity": violations_by_severity,
        }
