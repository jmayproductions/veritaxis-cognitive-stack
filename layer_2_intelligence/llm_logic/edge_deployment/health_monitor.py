"""
Health Monitoring & Heartbeat
==============================

Device health monitoring with heartbeat and failover policies.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta


class HealthStatus(Enum):
    """Overall health status."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    CRITICAL = "critical"
    FAILED = "failed"
    UNKNOWN = "unknown"


class HealthMetric(Enum):
    """Types of health metrics."""
    CPU_USAGE = "cpu_usage"
    MEMORY_USAGE = "memory_usage"
    DISK_USAGE = "disk_usage"
    NETWORK_LATENCY = "network_latency"
    INFERENCE_LATENCY = "inference_latency"
    ERROR_RATE = "error_rate"
    QUEUE_DEPTH = "queue_depth"
    BATTERY_LEVEL = "battery_level"
    TEMPERATURE = "temperature"


@dataclass
class DeviceHealthReport:
    """Comprehensive device health report."""
    device_id: str
    timestamp: datetime
    status: HealthStatus
    
    # Resource metrics
    cpu_usage_percent: float
    memory_usage_percent: float
    disk_usage_percent: float
    
    # Performance metrics
    avg_inference_latency_ms: float
    error_rate_percent: float
    network_latency_ms: Optional[float] = None
    
    # Queue metrics
    sync_queue_depth: int = 0
    inference_queue_depth: int = 0
    
    # Hardware
    battery_level_percent: Optional[float] = None
    temperature_celsius: Optional[float] = None
    
    # Uptime
    uptime_seconds: int = 0
    last_reboot: Optional[datetime] = None
    
    # Issues
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_warning(self, message: str):
        """Add health warning."""
        self.warnings.append(f"{datetime.now()}: {message}")
    
    def add_error(self, message: str):
        """Add health error."""
        self.errors.append(f"{datetime.now()}: {message}")
    
    def has_issues(self) -> bool:
        """Check if device has any issues."""
        return len(self.warnings) > 0 or len(self.errors) > 0


class FailoverPolicy(Enum):
    """Failover policies for degraded devices."""
    CONTINUE = "continue"  # Continue operation
    FALLBACK_MODEL = "fallback_model"  # Switch to simpler model
    REDUCE_LOAD = "reduce_load"  # Reduce processing load
    RESTART = "restart"  # Restart device/service
    DISABLE = "disable"  # Disable device completely
    ALERT_ONLY = "alert_only"  # Just alert, no action


@dataclass
class HeartbeatManager:
    """
    Manages device heartbeat signals.
    
    Sends periodic health signals and detects failures.
    """
    device_id: str
    interval_seconds: int = 300  # 5 minutes default
    timeout_seconds: int = 900  # 15 minutes default
    
    last_heartbeat: Optional[datetime] = None
    consecutive_failures: int = 0
    max_failures: int = 3
    
    is_alive: bool = True
    
    def send_heartbeat(self, health_report: DeviceHealthReport) -> bool:
        """Send heartbeat with health data."""
        self.last_heartbeat = datetime.now()
        self.consecutive_failures = 0
        self.is_alive = True
        
        # Would actually send to server
        return True
    
    def check_timeout(self) -> bool:
        """Check if heartbeat has timed out."""
        if not self.last_heartbeat:
            return True
        
        elapsed = (datetime.now() - self.last_heartbeat).total_seconds()
        if elapsed > self.timeout_seconds:
            self.consecutive_failures += 1
            if self.consecutive_failures >= self.max_failures:
                self.is_alive = False
            return True
        
        return False
    
    def get_status(self) -> Dict[str, Any]:
        """Get heartbeat status."""
        return {
            "device_id": self.device_id,
            "is_alive": self.is_alive,
            "last_heartbeat": self.last_heartbeat,
            "consecutive_failures": self.consecutive_failures,
            "seconds_since_heartbeat": (
                (datetime.now() - self.last_heartbeat).total_seconds()
                if self.last_heartbeat else None
            )
        }


class HealthMonitor:
    """
    Monitors device health and applies failover policies.
    
    Features:
    - Real-time health metrics collection
    - Threshold-based alerting
    - Automatic failover
    - Health history tracking
    """
    
    def __init__(
        self,
        device_id: str,
        heartbeat_interval: int = 300,
        failover_policy: FailoverPolicy = FailoverPolicy.FALLBACK_MODEL
    ):
        self.device_id = device_id
        self.failover_policy = failover_policy
        
        self.heartbeat = HeartbeatManager(
            device_id=device_id,
            interval_seconds=heartbeat_interval
        )
        
        # Health thresholds
        self.thresholds = {
            HealthMetric.CPU_USAGE: 85.0,
            HealthMetric.MEMORY_USAGE: 90.0,
            HealthMetric.DISK_USAGE: 95.0,
            HealthMetric.INFERENCE_LATENCY: 1000.0,  # ms
            HealthMetric.ERROR_RATE: 5.0,  # percent
            HealthMetric.TEMPERATURE: 80.0,  # celsius
        }
        
        # History
        self.health_history: List[DeviceHealthReport] = []
        self.max_history_size = 1000
        
        # Current state
        self.current_status = HealthStatus.UNKNOWN
        self.failover_active = False
    
    def collect_metrics(self) -> DeviceHealthReport:
        """Collect current health metrics."""
        
        # Placeholder: would actually collect system metrics
        # Real implementation would use psutil or similar
        
        report = DeviceHealthReport(
            device_id=self.device_id,
            timestamp=datetime.now(),
            status=HealthStatus.HEALTHY,
            cpu_usage_percent=45.0,
            memory_usage_percent=62.0,
            disk_usage_percent=55.0,
            avg_inference_latency_ms=85.0,
            error_rate_percent=0.5,
            uptime_seconds=86400
        )
        
        # Check thresholds and update status
        self._check_thresholds(report)
        
        # Store in history
        self.health_history.append(report)
        if len(self.health_history) > self.max_history_size:
            self.health_history.pop(0)
        
        self.current_status = report.status
        
        return report
    
    def _check_thresholds(self, report: DeviceHealthReport):
        """Check metrics against thresholds."""
        
        if report.cpu_usage_percent > self.thresholds[HealthMetric.CPU_USAGE]:
            report.add_warning(
                f"CPU usage {report.cpu_usage_percent}% exceeds threshold "
                f"{self.thresholds[HealthMetric.CPU_USAGE]}%"
            )
            report.status = HealthStatus.DEGRADED
        
        if report.memory_usage_percent > self.thresholds[HealthMetric.MEMORY_USAGE]:
            report.add_warning(
                f"Memory usage {report.memory_usage_percent}% exceeds threshold "
                f"{self.thresholds[HealthMetric.MEMORY_USAGE]}%"
            )
            report.status = HealthStatus.DEGRADED
        
        if report.disk_usage_percent > self.thresholds[HealthMetric.DISK_USAGE]:
            report.add_error(
                f"Disk usage {report.disk_usage_percent}% exceeds threshold "
                f"{self.thresholds[HealthMetric.DISK_USAGE]}%"
            )
            report.status = HealthStatus.CRITICAL
        
        if report.avg_inference_latency_ms > self.thresholds[HealthMetric.INFERENCE_LATENCY]:
            report.add_warning(
                f"Inference latency {report.avg_inference_latency_ms}ms exceeds threshold "
                f"{self.thresholds[HealthMetric.INFERENCE_LATENCY]}ms"
            )
        
        if report.error_rate_percent > self.thresholds[HealthMetric.ERROR_RATE]:
            report.add_error(
                f"Error rate {report.error_rate_percent}% exceeds threshold "
                f"{self.thresholds[HealthMetric.ERROR_RATE]}%"
            )
            report.status = HealthStatus.CRITICAL
        
        if report.temperature_celsius and report.temperature_celsius > self.thresholds[HealthMetric.TEMPERATURE]:
            report.add_error(
                f"Temperature {report.temperature_celsius}°C exceeds threshold "
                f"{self.thresholds[HealthMetric.TEMPERATURE]}°C"
            )
            report.status = HealthStatus.CRITICAL
    
    def send_heartbeat(self) -> bool:
        """Collect metrics and send heartbeat."""
        report = self.collect_metrics()
        return self.heartbeat.send_heartbeat(report)
    
    def check_failover_needed(self) -> bool:
        """Check if failover should be triggered."""
        if self.current_status == HealthStatus.CRITICAL:
            return True
        
        if self.heartbeat.check_timeout():
            return True
        
        # Check for sustained degradation
        if len(self.health_history) >= 3:
            recent = self.health_history[-3:]
            if all(r.status == HealthStatus.DEGRADED for r in recent):
                return True
        
        return False
    
    def trigger_failover(self) -> Dict[str, Any]:
        """Trigger failover based on policy."""
        
        if self.failover_active:
            return {
                "success": False,
                "reason": "Failover already active"
            }
        
        action_taken = None
        
        if self.failover_policy == FailoverPolicy.FALLBACK_MODEL:
            action_taken = "Switched to fallback model"
        elif self.failover_policy == FailoverPolicy.REDUCE_LOAD:
            action_taken = "Reduced processing load by 50%"
        elif self.failover_policy == FailoverPolicy.RESTART:
            action_taken = "Initiated device restart"
        elif self.failover_policy == FailoverPolicy.DISABLE:
            action_taken = "Disabled device"
        elif self.failover_policy == FailoverPolicy.ALERT_ONLY:
            action_taken = "Sent alert to administrators"
        else:
            action_taken = "Continuing with warning"
        
        self.failover_active = True
        
        return {
            "success": True,
            "policy": self.failover_policy.value,
            "action": action_taken,
            "timestamp": datetime.now(),
            "current_status": self.current_status.value
        }
    
    def get_health_summary(self) -> Dict[str, Any]:
        """Get comprehensive health summary."""
        
        if not self.health_history:
            latest_report = None
        else:
            latest_report = self.health_history[-1]
        
        return {
            "device_id": self.device_id,
            "current_status": self.current_status.value,
            "failover_active": self.failover_active,
            "failover_policy": self.failover_policy.value,
            "heartbeat": self.heartbeat.get_status(),
            "latest_metrics": {
                "cpu_usage": latest_report.cpu_usage_percent if latest_report else None,
                "memory_usage": latest_report.memory_usage_percent if latest_report else None,
                "disk_usage": latest_report.disk_usage_percent if latest_report else None,
                "inference_latency": latest_report.avg_inference_latency_ms if latest_report else None,
                "error_rate": latest_report.error_rate_percent if latest_report else None,
            },
            "issues": {
                "warnings": latest_report.warnings if latest_report else [],
                "errors": latest_report.errors if latest_report else [],
            },
            "history_count": len(self.health_history)
        }
    
    def set_threshold(self, metric: HealthMetric, value: float):
        """Update health threshold."""
        self.thresholds[metric] = value
    
    def reset_failover(self):
        """Reset failover state."""
        self.failover_active = False
        self.heartbeat.consecutive_failures = 0
