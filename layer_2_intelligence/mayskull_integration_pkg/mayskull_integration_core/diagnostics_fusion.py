"""
MaySkull Diagnostics Fusion v1.0.0 - Unified diagnostics and observability
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any, Callable
from uuid import UUID, uuid4
from enum import Enum
import threading
import logging
import time

logger = logging.getLogger(__name__)

class DiagnosticLevel(Enum):
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

class HealthStatus(Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"

@dataclass
class DiagnosticEvent:
    event_id: UUID
    source: str
    level: DiagnosticLevel
    message: str
    data: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.utcnow)

@dataclass
class HealthCheck:
    check_id: UUID
    name: str
    check_fn: Callable[[], bool]
    interval_seconds: int = 30
    last_check: Optional[datetime] = None
    last_status: HealthStatus = HealthStatus.UNKNOWN

@dataclass
class Metric:
    name: str
    value: float
    labels: Dict[str, str] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.utcnow)

class DiagnosticsFusion:
    """Unified diagnostics across all MaySkull systems"""
    
    def __init__(self):
        self._lock = threading.RLock()
        self._events: List[DiagnosticEvent] = []
        self._health_checks: Dict[UUID, HealthCheck] = {}
        self._metrics: Dict[str, List[Metric]] = {}
        self._max_events = 10000
        logger.info("MaySkull DiagnosticsFusion initialized")
    
    def emit(self, source: str, level: DiagnosticLevel, message: str, data: Optional[Dict] = None) -> DiagnosticEvent:
        with self._lock:
            event = DiagnosticEvent(event_id=uuid4(), source=source, level=level, message=message, data=data or {})
            self._events.append(event)
            if len(self._events) > self._max_events:
                self._events = self._events[-self._max_events:]
            
            if level in (DiagnosticLevel.ERROR, DiagnosticLevel.CRITICAL):
                logger.error(f"[{source}] {message}")
            return event
    
    def register_health_check(self, name: str, check_fn: Callable[[], bool], interval: int = 30) -> HealthCheck:
        with self._lock:
            check = HealthCheck(check_id=uuid4(), name=name, check_fn=check_fn, interval_seconds=interval)
            self._health_checks[check.check_id] = check
            return check
    
    def run_health_checks(self) -> Dict[str, HealthStatus]:
        results = {}
        for check in self._health_checks.values():
            try:
                is_healthy = check.check_fn()
                check.last_status = HealthStatus.HEALTHY if is_healthy else HealthStatus.UNHEALTHY
            except Exception as e:
                check.last_status = HealthStatus.UNHEALTHY
                self.emit("health_check", DiagnosticLevel.ERROR, f"Health check {check.name} failed: {e}")
            check.last_check = datetime.utcnow()
            results[check.name] = check.last_status
        return results
    
    def get_system_health(self) -> HealthStatus:
        statuses = self.run_health_checks()
        if not statuses:
            return HealthStatus.UNKNOWN
        if all(s == HealthStatus.HEALTHY for s in statuses.values()):
            return HealthStatus.HEALTHY
        if any(s == HealthStatus.UNHEALTHY for s in statuses.values()):
            return HealthStatus.UNHEALTHY
        return HealthStatus.DEGRADED
    
    def record_metric(self, name: str, value: float, labels: Optional[Dict[str, str]] = None) -> None:
        with self._lock:
            metric = Metric(name=name, value=value, labels=labels or {})
            if name not in self._metrics:
                self._metrics[name] = []
            self._metrics[name].append(metric)
            if len(self._metrics[name]) > 1000:
                self._metrics[name] = self._metrics[name][-1000:]
    
    def get_metric(self, name: str, last_n: int = 100) -> List[Metric]:
        with self._lock:
            return self._metrics.get(name, [])[-last_n:]
    
    def get_events(self, level: Optional[DiagnosticLevel] = None, source: Optional[str] = None, last_n: int = 100) -> List[DiagnosticEvent]:
        with self._lock:
            events = self._events
            if level:
                events = [e for e in events if e.level == level]
            if source:
                events = [e for e in events if e.source == source]
            return events[-last_n:]
    
    def get_stats(self) -> Dict[str, Any]:
        with self._lock:
            return {
                "total_events": len(self._events),
                "total_health_checks": len(self._health_checks),
                "total_metrics": len(self._metrics),
                "system_health": self.get_system_health().value
            }
