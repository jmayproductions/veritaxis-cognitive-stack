"""
Health Monitoring and Telemetry Module for Living System Documentation

Provides:
- System health checks
- Performance monitoring
- Error tracking
- Usage analytics
- Diagnostic reports
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum
import time
import json
from pathlib import Path


class HealthStatus(Enum):
    """Health status indicators"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    CRITICAL = "critical"
    UNKNOWN = "unknown"


@dataclass
class HealthMetric:
    """Individual health metric"""
    name: str
    value: float
    threshold: float
    status: HealthStatus
    timestamp: datetime = field(default_factory=datetime.now)
    
    def is_within_threshold(self) -> bool:
        """Check if metric is within acceptable threshold"""
        return self.value <= self.threshold


@dataclass
class PerformanceMetric:
    """Performance measurement"""
    operation: str
    duration_ms: float
    timestamp: datetime = field(default_factory=datetime.now)
    success: bool = True
    error: Optional[str] = None


@dataclass
class ErrorRecord:
    """Error tracking record"""
    error_type: str
    message: str
    timestamp: datetime = field(default_factory=datetime.now)
    count: int = 1
    last_occurrence: datetime = field(default_factory=datetime.now)


@dataclass
class HealthReport:
    """Comprehensive health report"""
    timestamp: datetime
    overall_status: HealthStatus
    metrics: List[HealthMetric]
    performance: List[PerformanceMetric]
    errors: List[ErrorRecord]
    uptime_seconds: float
    total_operations: int
    success_rate: float
    recommendations: List[str] = field(default_factory=list)


class HealthMonitor:
    """Framework health monitoring system"""
    
    def __init__(self):
        """Initialize health monitor"""
        self.start_time = datetime.now()
        self.metrics: List[HealthMetric] = []
        self.performance_metrics: List[PerformanceMetric] = []
        self.errors: Dict[str, ErrorRecord] = {}
        self.operation_count = 0
        self.success_count = 0
        
        # Initialize default metrics
        self._init_default_metrics()
    
    def _init_default_metrics(self):
        """Initialize default health metrics"""
        self.metrics = [
            HealthMetric(
                name="memory_usage_percent",
                value=0.0,
                threshold=80.0,
                status=HealthStatus.HEALTHY
            ),
            HealthMetric(
                name="cpu_usage_percent",
                value=0.0,
                threshold=75.0,
                status=HealthStatus.HEALTHY
            ),
            HealthMetric(
                name="disk_usage_percent",
                value=0.0,
                threshold=85.0,
                status=HealthStatus.HEALTHY
            ),
            HealthMetric(
                name="error_rate_percent",
                value=0.0,
                threshold=5.0,
                status=HealthStatus.HEALTHY
            ),
            HealthMetric(
                name="average_response_time_ms",
                value=0.0,
                threshold=5000.0,
                status=HealthStatus.HEALTHY
            ),
        ]
    
    def record_operation(self, success: bool = True, operation: str = "unknown"):
        """Record operation execution"""
        self.operation_count += 1
        if success:
            self.success_count += 1
    
    def record_performance(self, operation: str, duration_ms: float, success: bool = True, error: Optional[str] = None):
        """Record performance metric"""
        metric = PerformanceMetric(
            operation=operation,
            duration_ms=duration_ms,
            success=success,
            error=error
        )
        self.performance_metrics.append(metric)
        self.record_operation(success, operation)
    
    def record_error(self, error_type: str, message: str):
        """Record error occurrence"""
        if error_type in self.errors:
            self.errors[error_type].count += 1
            self.errors[error_type].last_occurrence = datetime.now()
        else:
            self.errors[error_type] = ErrorRecord(
                error_type=error_type,
                message=message,
                count=1
            )
    
    def update_metric(self, name: str, value: float):
        """Update metric value"""
        for metric in self.metrics:
            if metric.name == name:
                metric.value = value
                metric.status = HealthStatus.HEALTHY if metric.is_within_threshold() else HealthStatus.DEGRADED
                metric.timestamp = datetime.now()
                break
    
    def check_memory_usage(self) -> float:
        """Check memory usage percentage"""
        try:
            import psutil
            memory = psutil.virtual_memory()
            percent = memory.percent
            self.update_metric("memory_usage_percent", percent)
            return percent
        except (ImportError, Exception):
            # Fallback if psutil not available
            return 0.0
    
    def check_disk_usage(self) -> float:
        """Check disk usage percentage"""
        try:
            import psutil
            disk = psutil.disk_usage('/')
            percent = disk.percent
            self.update_metric("disk_usage_percent", percent)
            return percent
        except (ImportError, Exception):
            # Fallback if psutil not available
            return 0.0
    
    def get_uptime_seconds(self) -> float:
        """Get uptime in seconds"""
        return (datetime.now() - self.start_time).total_seconds()
    
    def get_success_rate(self) -> float:
        """Get operation success rate"""
        if self.operation_count == 0:
            return 100.0
        return (self.success_count / self.operation_count) * 100
    
    def get_average_response_time(self) -> float:
        """Calculate average response time"""
        if not self.performance_metrics:
            return 0.0
        
        total_time = sum(m.duration_ms for m in self.performance_metrics if m.success)
        successful_count = sum(1 for m in self.performance_metrics if m.success)
        
        if successful_count == 0:
            return 0.0
        
        avg_time = total_time / successful_count
        self.update_metric("average_response_time_ms", avg_time)
        return avg_time
    
    def calculate_error_rate(self) -> float:
        """Calculate error rate percentage"""
        if self.operation_count == 0:
            return 0.0
        
        error_count = self.operation_count - self.success_count
        error_rate = (error_count / self.operation_count) * 100
        self.update_metric("error_rate_percent", error_rate)
        return error_rate
    
    def get_overall_status(self) -> HealthStatus:
        """Determine overall health status"""
        statuses = [m.status for m in self.metrics]
        
        if HealthStatus.CRITICAL in statuses:
            return HealthStatus.CRITICAL
        elif HealthStatus.DEGRADED in statuses:
            return HealthStatus.DEGRADED
        else:
            return HealthStatus.HEALTHY
    
    def generate_health_report(self) -> HealthReport:
        """Generate comprehensive health report"""
        # Update metrics
        self.check_memory_usage()
        self.check_disk_usage()
        self.get_average_response_time()
        self.calculate_error_rate()
        
        # Generate recommendations
        recommendations = self._generate_recommendations()
        
        report = HealthReport(
            timestamp=datetime.now(),
            overall_status=self.get_overall_status(),
            metrics=self.metrics.copy(),
            performance=self.performance_metrics.copy(),
            errors=list(self.errors.values()),
            uptime_seconds=self.get_uptime_seconds(),
            total_operations=self.operation_count,
            success_rate=self.get_success_rate(),
            recommendations=recommendations
        )
        
        return report
    
    def _generate_recommendations(self) -> List[str]:
        """Generate recommendations based on health"""
        recommendations = []
        
        # Check memory
        memory_metric = next((m for m in self.metrics if m.name == "memory_usage_percent"), None)
        if memory_metric and memory_metric.value > 70:
            recommendations.append("High memory usage detected. Consider optimizing data structures or increasing available RAM.")
        
        # Check error rate
        error_metric = next((m for m in self.metrics if m.name == "error_rate_percent"), None)
        if error_metric and error_metric.value > 3:
            recommendations.append("Elevated error rate detected. Review error logs and investigate root causes.")
        
        # Check response time
        time_metric = next((m for m in self.metrics if m.name == "average_response_time_ms"), None)
        if time_metric and time_metric.value > 3000:
            recommendations.append("Slow response times detected. Consider performance optimization or caching strategies.")
        
        # Check for specific errors
        if "FileNotFoundError" in self.errors:
            recommendations.append("File not found errors occurring. Verify file paths and permissions.")
        
        if "TimeoutError" in self.errors:
            recommendations.append("Timeout errors detected. Consider increasing timeout thresholds or optimizing operations.")
        
        if not recommendations:
            recommendations.append("System operating normally. No issues detected.")
        
        return recommendations
    
    def export_report_json(self, filepath: Path) -> None:
        """Export health report as JSON"""
        report = self.generate_health_report()
        
        data = {
            "timestamp": report.timestamp.isoformat(),
            "overall_status": report.overall_status.value,
            "uptime_seconds": report.uptime_seconds,
            "total_operations": report.total_operations,
            "success_rate_percent": report.success_rate,
            "metrics": [
                {
                    "name": m.name,
                    "value": m.value,
                    "threshold": m.threshold,
                    "status": m.status.value,
                    "timestamp": m.timestamp.isoformat()
                }
                for m in report.metrics
            ],
            "errors": [
                {
                    "type": e.error_type,
                    "message": e.message,
                    "count": e.count,
                    "last_occurrence": e.last_occurrence.isoformat()
                }
                for e in report.errors
            ],
            "recommendations": report.recommendations
        }
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    
    def print_health_summary(self) -> str:
        """Get health summary as formatted string"""
        report = self.generate_health_report()
        
        lines = [
            "═" * 60,
            "LIVING SYSTEM DOCUMENTATION - HEALTH REPORT",
            "═" * 60,
            f"Status: {report.overall_status.value.upper()}",
            f"Timestamp: {report.timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "SYSTEM METRICS:",
            f"  Uptime: {report.uptime_seconds:.0f} seconds ({report.uptime_seconds/3600:.1f} hours)",
            f"  Total Operations: {report.total_operations}",
            f"  Success Rate: {report.success_rate:.1f}%",
            "",
            "HEALTH METRICS:",
        ]
        
        for metric in report.metrics:
            status_symbol = "✓" if metric.status == HealthStatus.HEALTHY else "⚠" if metric.status == HealthStatus.DEGRADED else "✗"
            lines.append(f"  {status_symbol} {metric.name}: {metric.value:.1f}% (threshold: {metric.threshold}%)")
        
        if report.errors:
            lines.extend(["", "ERRORS DETECTED:"])
            for error in sorted(report.errors, key=lambda e: e.count, reverse=True):
                lines.append(f"  • {error.error_type} (x{error.count}): {error.message}")
        
        if report.recommendations:
            lines.extend(["", "RECOMMENDATIONS:"])
            for i, rec in enumerate(report.recommendations, 1):
                lines.append(f"  {i}. {rec}")
        
        lines.append("═" * 60)
        
        return "\n".join(lines)
    
    def reset_metrics(self):
        """Reset all metrics"""
        self.start_time = datetime.now()
        self.metrics.clear()
        self.performance_metrics.clear()
        self.errors.clear()
        self.operation_count = 0
        self.success_count = 0
        self._init_default_metrics()


class PerformanceProfiler:
    """Performance profiling utility"""
    
    def __init__(self):
        """Initialize profiler"""
        self.timers: Dict[str, List[float]] = {}
    
    def start_timer(self, operation: str) -> float:
        """Start timing an operation"""
        return time.time()
    
    def end_timer(self, operation: str, start_time: float) -> float:
        """End timing and record"""
        elapsed = (time.time() - start_time) * 1000  # Convert to ms
        
        if operation not in self.timers:
            self.timers[operation] = []
        
        self.timers[operation].append(elapsed)
        return elapsed
    
    def get_stats(self, operation: str) -> Dict[str, float]:
        """Get timing statistics for operation"""
        if operation not in self.timers:
            return {}
        
        times = self.timers[operation]
        return {
            "count": len(times),
            "total_ms": sum(times),
            "average_ms": sum(times) / len(times) if times else 0,
            "min_ms": min(times) if times else 0,
            "max_ms": max(times) if times else 0,
        }
    
    def print_report(self) -> str:
        """Print profiling report"""
        lines = ["Performance Profiling Report", "─" * 50]
        
        for operation in sorted(self.timers.keys()):
            stats = self.get_stats(operation)
            lines.append(f"\n{operation}:")
            lines.append(f"  Count: {stats['count']}")
            lines.append(f"  Average: {stats['average_ms']:.2f}ms")
            lines.append(f"  Min: {stats['min_ms']:.2f}ms")
            lines.append(f"  Max: {stats['max_ms']:.2f}ms")
            lines.append(f"  Total: {stats['total_ms']:.2f}ms")
        
        return "\n".join(lines)


# Global health monitor instance
_health_monitor: Optional[HealthMonitor] = None


def get_health_monitor() -> HealthMonitor:
    """Get or create global health monitor"""
    global _health_monitor
    if _health_monitor is None:
        _health_monitor = HealthMonitor()
    return _health_monitor


def record_operation(success: bool = True, operation: str = "unknown"):
    """Record operation with global monitor"""
    monitor = get_health_monitor()
    monitor.record_operation(success, operation)


def record_performance(operation: str, duration_ms: float, success: bool = True, error: Optional[str] = None):
    """Record performance with global monitor"""
    monitor = get_health_monitor()
    monitor.record_performance(operation, duration_ms, success, error)


def record_error(error_type: str, message: str):
    """Record error with global monitor"""
    monitor = get_health_monitor()
    monitor.record_error(error_type, message)


if __name__ == "__main__":
    # Example usage
    monitor = get_health_monitor()
    
    # Simulate operations
    monitor.record_operation(True, "schema_analysis")
    monitor.record_operation(True, "markdown_generation")
    monitor.record_operation(False, "pdf_export")
    
    monitor.record_performance("schema_analysis", 50.5, True)
    monitor.record_performance("markdown_generation", 120.3, True)
    monitor.record_performance("pdf_export", 1500.0, False, "WeasyPrint not installed")
    
    monitor.record_error("ImportError", "WeasyPrint not installed")
    
    # Print report
    print(monitor.print_health_summary())
