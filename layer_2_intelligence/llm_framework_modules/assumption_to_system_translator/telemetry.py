"""
Data model for telemetry, signals, and early-warning design (PROMPT 5).
Defines what the system must observe about itself to detect failures early.
"""

from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum


class SeverityLevel(Enum):
    """Log event severity levels."""
    DEBUG = "Debug"
    INFO = "Info"
    WARNING = "Warning"
    ERROR = "Error"
    CRITICAL = "Critical"


class AuditImportance(Enum):
    """Audit retention importance."""
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class AggregationMethod(Enum):
    """Metric aggregation methods."""
    SUM = "Sum"
    AVG = "Average"
    MIN = "Min"
    MAX = "Max"
    COUNT = "Count"
    P50 = "P50"
    P95 = "P95"
    P99 = "P99"


@dataclass
class Signal:
    """
    Observable signal from system.
    
    Signals are measurable indicators that show normal vs risky behavior.
    """
    signal_name: str
    description: str
    data_type: str  # e.g., "float", "boolean", "enum", "count"
    normal_range: str  # Expected behavior in healthy state
    failure_threshold: str  # When to consider this a failure signal
    associated_failure_ids: List[str]  # Links to FailureTaxonomy from PROMPT 3
    
    def to_dict(self) -> dict:
        return {
            "signal_name": self.signal_name,
            "description": self.description,
            "data_type": self.data_type,
            "normal_range": self.normal_range,
            "failure_threshold": self.failure_threshold,
            "associated_failure_ids": self.associated_failure_ids
        }


@dataclass
class LogEvent:
    """
    Event that must be logged.
    
    Events capture discrete occurrences that need tracking.
    """
    event_name: str
    trigger_condition: str
    required_fields: List[str]
    severity_level: SeverityLevel
    
    def to_dict(self) -> dict:
        return {
            "event_name": self.event_name,
            "trigger_condition": self.trigger_condition,
            "required_fields": self.required_fields,
            "severity_level": self.severity_level.value
        }


@dataclass
class Metric:
    """
    Metric to track and aggregate.
    
    Metrics are numerical measurements aggregated over time.
    """
    metric_name: str
    definition: str
    aggregation_method: AggregationMethod
    alert_threshold: str
    
    def to_dict(self) -> dict:
        return {
            "metric_name": self.metric_name,
            "definition": self.definition,
            "aggregation_method": self.aggregation_method.value,
            "alert_threshold": self.alert_threshold
        }


@dataclass
class ConfidenceIndicator:
    """
    Indicator of system confidence/certainty.
    
    Shows when the system should lower its confidence in its outputs.
    """
    indicator_name: str
    meaning: str
    when_to_degrade: str
    
    def to_dict(self) -> dict:
        return {
            "indicator_name": self.indicator_name,
            "meaning": self.meaning,
            "when_to_degrade": self.when_to_degrade
        }


@dataclass
class RetentionRequirement:
    """
    Data retention and audit requirements.
    
    Defines what must be kept and for how long.
    """
    what_to_retain: str
    minimum_retention_days: int
    audit_importance: AuditImportance
    reason: Optional[str] = None
    
    def to_dict(self) -> dict:
        return {
            "what_to_retain": self.what_to_retain,
            "minimum_retention_days": self.minimum_retention_days,
            "audit_importance": self.audit_importance.value,
            "reason": self.reason
        }


@dataclass
class TelemetryDomain:
    """
    Complete telemetry specification for a domain.
    
    A domain is a logical grouping (Inputs, Logic, Outputs, Performance, Safety, Business).
    This defines all observability requirements for that domain.
    """
    
    # Identity
    telemetry_id: str  # T1, T2, etc.
    domain_name: str  # e.g., "Inputs", "Logic", "Performance"
    
    # Observability components
    signals: List[Signal] = field(default_factory=list)
    events: List[LogEvent] = field(default_factory=list)
    metrics: List[Metric] = field(default_factory=list)
    confidence_indicators: List[ConfidenceIndicator] = field(default_factory=list)
    retention_requirements: List[RetentionRequirement] = field(default_factory=list)
    
    # Metadata
    covers_failure_ids: List[str] = field(default_factory=list)  # All failures this domain monitors
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "telemetry_id": self.telemetry_id,
            "domain_name": self.domain_name,
            "signals": [s.to_dict() for s in self.signals],
            "events": [e.to_dict() for e in self.events],
            "metrics": [m.to_dict() for m in self.metrics],
            "confidence_indicators": [c.to_dict() for c in self.confidence_indicators],
            "retention_requirements": [r.to_dict() for r in self.retention_requirements],
            "covers_failure_ids": self.covers_failure_ids
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "TelemetryDomain":
        """Create from dictionary."""
        return cls(
            telemetry_id=data["telemetry_id"],
            domain_name=data["domain_name"],
            signals=[
                Signal(**s) for s in data.get("signals", [])
            ],
            events=[
                LogEvent(
                    event_name=e["event_name"],
                    trigger_condition=e["trigger_condition"],
                    required_fields=e["required_fields"],
                    severity_level=SeverityLevel(e["severity_level"])
                )
                for e in data.get("events", [])
            ],
            metrics=[
                Metric(
                    metric_name=m["metric_name"],
                    definition=m["definition"],
                    aggregation_method=AggregationMethod(m["aggregation_method"]),
                    alert_threshold=m["alert_threshold"]
                )
                for m in data.get("metrics", [])
            ],
            confidence_indicators=[
                ConfidenceIndicator(**c) for c in data.get("confidence_indicators", [])
            ],
            retention_requirements=[
                RetentionRequirement(
                    what_to_retain=r["what_to_retain"],
                    minimum_retention_days=r["minimum_retention_days"],
                    audit_importance=AuditImportance(r["audit_importance"]),
                    reason=r.get("reason")
                )
                for r in data.get("retention_requirements", [])
            ],
            covers_failure_ids=data.get("covers_failure_ids", [])
        )
    
    def to_spec(self) -> str:
        """Convert to specification format."""
        spec = f"Telemetry Domain: {self.domain_name}\n\n"
        
        # Signals
        if self.signals:
            spec += "Signals:\n"
            for signal in self.signals:
                spec += f"- {signal.signal_name}:\n"
                spec += f"  - Description: {signal.description}\n"
                spec += f"  - Data Type: {signal.data_type}\n"
                spec += f"  - Normal Range: {signal.normal_range}\n"
                spec += f"  - Failure Threshold: {signal.failure_threshold}\n"
                spec += f"  - Associated Failure Case IDs: {', '.join(signal.associated_failure_ids)}\n\n"
        
        # Events
        if self.events:
            spec += "Events to Log:\n"
            for event in self.events:
                spec += f"- {event.event_name}:\n"
                spec += f"  - Trigger Condition: {event.trigger_condition}\n"
                spec += f"  - Required Fields: {', '.join(event.required_fields)}\n"
                spec += f"  - Severity Level: {event.severity_level.value}\n\n"
        
        # Metrics
        if self.metrics:
            spec += "Metrics to Track:\n"
            for metric in self.metrics:
                spec += f"- {metric.metric_name}:\n"
                spec += f"  - Definition: {metric.definition}\n"
                spec += f"  - Aggregation Method: {metric.aggregation_method.value}\n"
                spec += f"  - Alert Threshold: {metric.alert_threshold}\n\n"
        
        # Confidence indicators
        if self.confidence_indicators:
            spec += "Confidence / Certainty Indicators:\n"
            for indicator in self.confidence_indicators:
                spec += f"- {indicator.indicator_name}:\n"
                spec += f"  - Meaning: {indicator.meaning}\n"
                spec += f"  - When to Degrade Confidence: {indicator.when_to_degrade}\n\n"
        
        # Retention
        if self.retention_requirements:
            spec += "Retention & Audit Requirements:\n"
            for req in self.retention_requirements:
                spec += f"- What must be retained: {req.what_to_retain}\n"
                spec += f"  - Minimum retention period: {req.minimum_retention_days} days\n"
                spec += f"  - Audit importance: {req.audit_importance.value}\n"
                if req.reason:
                    spec += f"  - Reason: {req.reason}\n"
                spec += "\n"
        
        return spec
    
    def __str__(self) -> str:
        """String representation."""
        return f"[{self.telemetry_id}] {self.domain_name}: {len(self.signals)} signals, {len(self.events)} events, {len(self.metrics)} metrics"
    
    def signal_to_noise_ratio(self) -> float:
        """Calculate signal-to-noise ratio (lower is better)."""
        total_observability = len(self.signals) + len(self.events) + len(self.metrics)
        if total_observability == 0:
            return 0.0
        
        # Good telemetry covers failures efficiently
        if not self.covers_failure_ids:
            return float('inf')  # No coverage is worst
        
        return total_observability / len(self.covers_failure_ids)
    
    def has_critical_logging(self) -> bool:
        """Check if domain logs critical events."""
        return any(e.severity_level == SeverityLevel.CRITICAL for e in self.events)
    
    def requires_long_retention(self) -> bool:
        """Check if domain requires long-term retention."""
        return any(r.minimum_retention_days > 90 for r in self.retention_requirements)
