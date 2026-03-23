"""
Scraping Monitor
================

Comprehensive monitoring and logging for web scraping:
- Real-time metrics tracking
- Performance monitoring
- Health checks
- Error logging and alerting
- Resource usage tracking

Based on: Python Web Scraping 2E best practices
"""

from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
from collections import deque, defaultdict
import time
import logging
import threading


logger = logging.getLogger(__name__)


class HealthStatus(Enum):
    """System health status"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    CRITICAL = "critical"


class AlertLevel(Enum):
    """Alert severity levels"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class ScrapingMetrics:
    """Real-time scraping metrics"""
    
    # Request metrics
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    retried_requests: int = 0
    
    # Response metrics
    total_bytes_downloaded: int = 0
    total_response_time: float = 0.0
    
    # URL metrics
    urls_queued: int = 0
    urls_in_progress: int = 0
    urls_completed: int = 0
    
    # Storage metrics
    items_saved: int = 0
    duplicates_detected: int = 0
    validation_errors: int = 0
    
    # Rate metrics
    requests_per_minute: float = 0.0
    items_per_minute: float = 0.0
    
    # Performance metrics
    avg_response_time: float = 0.0
    avg_processing_time: float = 0.0
    
    # Error metrics
    error_count_by_type: Dict[str, int] = field(default_factory=dict)
    
    # Timing
    start_time: datetime = field(default_factory=datetime.now)
    last_update: datetime = field(default_factory=datetime.now)
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate"""
        if self.total_requests == 0:
            return 0.0
        return self.successful_requests / self.total_requests
    
    @property
    def runtime_seconds(self) -> float:
        """Calculate total runtime"""
        return (datetime.now() - self.start_time).total_seconds()
    
    @property
    def runtime_formatted(self) -> str:
        """Format runtime as HH:MM:SS"""
        total_seconds = int(self.runtime_seconds)
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'total_requests': self.total_requests,
            'successful_requests': self.successful_requests,
            'failed_requests': self.failed_requests,
            'success_rate': self.success_rate,
            'total_bytes_downloaded': self.total_bytes_downloaded,
            'urls_queued': self.urls_queued,
            'urls_in_progress': self.urls_in_progress,
            'urls_completed': self.urls_completed,
            'items_saved': self.items_saved,
            'requests_per_minute': self.requests_per_minute,
            'avg_response_time': self.avg_response_time,
            'runtime': self.runtime_formatted,
            'error_count_by_type': dict(self.error_count_by_type)
        }


@dataclass
class Alert:
    """Monitoring alert"""
    
    level: AlertLevel
    message: str
    timestamp: datetime = field(default_factory=datetime.now)
    context: Dict[str, Any] = field(default_factory=dict)
    resolved: bool = False
    resolved_at: Optional[datetime] = None


class ScrapingMonitor:
    """
    Comprehensive monitoring for web scraping operations.
    
    Features:
    - Real-time metrics tracking
    - Performance monitoring
    - Health checks
    - Alert generation
    - Resource usage tracking
    - Progress reporting
    
    Example:
        monitor = ScrapingMonitor(
            alert_thresholds={
                'error_rate': 0.20,  # Alert if >20% errors
                'response_time': 5.0  # Alert if >5s avg response
            }
        )
        
        # Record request
        monitor.record_request(
            success=True,
            response_time=1.2,
            bytes_downloaded=1024
        )
        
        # Check health
        health = monitor.get_health_status()
        
        # Get alerts
        alerts = monitor.get_active_alerts()
    """
    
    def __init__(
        self,
        alert_thresholds: Optional[Dict[str, float]] = None,
        history_window: int = 100,  # Number of recent requests to track
        health_check_interval: float = 60.0  # Seconds
    ):
        """
        Initialize monitoring system.
        
        Args:
            alert_thresholds: Thresholds for generating alerts
            history_window: Number of recent requests to keep in memory
            health_check_interval: How often to run health checks
        """
        self.metrics = ScrapingMetrics()
        
        # Alert configuration
        self.alert_thresholds = alert_thresholds or {
            'error_rate': 0.25,  # Alert if >25% errors
            'response_time': 10.0,  # Alert if >10s avg response
            'queue_size': 10000,  # Alert if queue >10k
            'memory_mb': 1024  # Alert if >1GB memory
        }
        
        self.alerts: List[Alert] = []
        self.alert_history: deque = deque(maxlen=100)
        
        # Performance tracking
        self.history_window = history_window
        self.recent_response_times: deque = deque(maxlen=history_window)
        self.recent_processing_times: deque = deque(maxlen=history_window)
        self.recent_successes: deque = deque(maxlen=history_window)
        
        # Rate tracking
        self.request_timestamps: deque = deque(maxlen=1000)
        self.item_timestamps: deque = deque(maxlen=1000)
        
        # Health monitoring
        self.health_check_interval = health_check_interval
        self.last_health_check = datetime.now()
        self.health_status = HealthStatus.HEALTHY
        
        # Thread safety
        self.lock = threading.Lock()
        
        logger.info(
            f"ScrapingMonitor initialized: "
            f"history_window={history_window}, "
            f"health_check_interval={health_check_interval}s"
        )
    
    def record_request(
        self,
        success: bool,
        response_time: float,
        bytes_downloaded: int = 0,
        error_type: Optional[str] = None,
        retry: bool = False
    ):
        """
        Record a request execution.
        
        Args:
            success: Whether request succeeded
            response_time: Response time in seconds
            bytes_downloaded: Bytes downloaded
            error_type: Type of error if failed
            retry: Whether this was a retry
        """
        with self.lock:
            # Update counts
            self.metrics.total_requests += 1
            
            if success:
                self.metrics.successful_requests += 1
                self.recent_successes.append(True)
            else:
                self.metrics.failed_requests += 1
                self.recent_successes.append(False)
                
                if error_type:
                    if error_type not in self.metrics.error_count_by_type:
                        self.metrics.error_count_by_type[error_type] = 0
                    self.metrics.error_count_by_type[error_type] += 1
            
            if retry:
                self.metrics.retried_requests += 1
            
            # Update performance metrics
            self.metrics.total_response_time += response_time
            self.metrics.total_bytes_downloaded += bytes_downloaded
            
            self.recent_response_times.append(response_time)
            
            # Calculate averages
            if self.metrics.total_requests > 0:
                self.metrics.avg_response_time = (
                    self.metrics.total_response_time / self.metrics.total_requests
                )
            
            # Track request timestamp for rate calculation
            self.request_timestamps.append(datetime.now())
            
            # Update last update time
            self.metrics.last_update = datetime.now()
            
            # Check for alerts
            self._check_alerts()
    
    def record_url_status(
        self,
        queued: int = 0,
        in_progress: int = 0,
        completed: int = 0
    ):
        """Record URL queue status"""
        with self.lock:
            if queued >= 0:
                self.metrics.urls_queued = queued
            if in_progress >= 0:
                self.metrics.urls_in_progress = in_progress
            if completed > self.metrics.urls_completed:
                self.metrics.urls_completed = completed
            
            self.metrics.last_update = datetime.now()
    
    def record_storage(
        self,
        saved: bool = False,
        duplicate: bool = False,
        validation_error: bool = False
    ):
        """Record storage operation"""
        with self.lock:
            if saved:
                self.metrics.items_saved += 1
                self.item_timestamps.append(datetime.now())
            
            if duplicate:
                self.metrics.duplicates_detected += 1
            
            if validation_error:
                self.metrics.validation_errors += 1
            
            self.metrics.last_update = datetime.now()
    
    def record_processing_time(self, processing_time: float):
        """Record data processing time"""
        with self.lock:
            self.recent_processing_times.append(processing_time)
            
            if len(self.recent_processing_times) > 0:
                self.metrics.avg_processing_time = (
                    sum(self.recent_processing_times) / len(self.recent_processing_times)
                )
    
    def calculate_rates(self):
        """Calculate request and item rates"""
        with self.lock:
            now = datetime.now()
            one_minute_ago = now - timedelta(minutes=1)
            
            # Calculate requests per minute
            recent_requests = sum(
                1 for ts in self.request_timestamps
                if ts > one_minute_ago
            )
            self.metrics.requests_per_minute = recent_requests
            
            # Calculate items per minute
            recent_items = sum(
                1 for ts in self.item_timestamps
                if ts > one_minute_ago
            )
            self.metrics.items_per_minute = recent_items
    
    def get_health_status(self, force_check: bool = False) -> HealthStatus:
        """
        Get current health status.
        
        Args:
            force_check: Force health check even if interval not elapsed
        
        Returns:
            Current health status
        """
        now = datetime.now()
        elapsed = (now - self.last_health_check).total_seconds()
        
        if force_check or elapsed >= self.health_check_interval:
            self._run_health_check()
            self.last_health_check = now
        
        return self.health_status
    
    def _run_health_check(self):
        """Run comprehensive health check"""
        with self.lock:
            issues = []
            
            # Check error rate
            if self.metrics.total_requests > 10:
                error_rate = 1.0 - self.metrics.success_rate
                if error_rate > 0.50:
                    issues.append(("Critical error rate", AlertLevel.CRITICAL))
                elif error_rate > self.alert_thresholds.get('error_rate', 0.25):
                    issues.append(("High error rate", AlertLevel.ERROR))
            
            # Check response time
            if len(self.recent_response_times) > 10:
                avg_response = sum(self.recent_response_times) / len(self.recent_response_times)
                threshold = self.alert_thresholds.get('response_time', 10.0)
                
                if avg_response > threshold * 2:
                    issues.append(("Extremely slow responses", AlertLevel.CRITICAL))
                elif avg_response > threshold:
                    issues.append(("Slow responses", AlertLevel.WARNING))
            
            # Check queue size
            if self.metrics.urls_queued > self.alert_thresholds.get('queue_size', 10000):
                issues.append(("Large queue size", AlertLevel.WARNING))
            
            # Check stagnation
            if self.metrics.total_requests > 0:
                time_since_update = (datetime.now() - self.metrics.last_update).total_seconds()
                if time_since_update > 300:  # 5 minutes
                    issues.append(("No activity", AlertLevel.WARNING))
            
            # Determine overall health
            if any(level == AlertLevel.CRITICAL for _, level in issues):
                self.health_status = HealthStatus.CRITICAL
            elif any(level == AlertLevel.ERROR for _, level in issues):
                self.health_status = HealthStatus.UNHEALTHY
            elif any(level == AlertLevel.WARNING for _, level in issues):
                self.health_status = HealthStatus.DEGRADED
            else:
                self.health_status = HealthStatus.HEALTHY
            
            # Generate alerts for new issues
            for message, level in issues:
                self._create_alert(level, message)
    
    def _check_alerts(self):
        """Check metrics against thresholds"""
        # Check recent error rate
        if len(self.recent_successes) >= 10:
            recent_error_rate = 1.0 - (sum(self.recent_successes) / len(self.recent_successes))
            threshold = self.alert_thresholds.get('error_rate', 0.25)
            
            if recent_error_rate > threshold:
                self._create_alert(
                    AlertLevel.WARNING,
                    f"High recent error rate: {recent_error_rate:.1%}",
                    {'error_rate': recent_error_rate, 'threshold': threshold}
                )
        
        # Check response time
        if len(self.recent_response_times) >= 10:
            recent_avg = sum(self.recent_response_times) / len(self.recent_response_times)
            threshold = self.alert_thresholds.get('response_time', 10.0)
            
            if recent_avg > threshold:
                self._create_alert(
                    AlertLevel.WARNING,
                    f"Slow response times: {recent_avg:.2f}s",
                    {'avg_response_time': recent_avg, 'threshold': threshold}
                )
    
    def _create_alert(
        self,
        level: AlertLevel,
        message: str,
        context: Optional[Dict[str, Any]] = None
    ):
        """Create and log alert"""
        alert = Alert(
            level=level,
            message=message,
            context=context or {}
        )
        
        # Check if similar alert already exists
        similar_exists = any(
            a.message == message and not a.resolved
            for a in self.alerts
        )
        
        if not similar_exists:
            self.alerts.append(alert)
            self.alert_history.append(alert)
            
            # Log alert
            log_level = {
                AlertLevel.INFO: logging.INFO,
                AlertLevel.WARNING: logging.WARNING,
                AlertLevel.ERROR: logging.ERROR,
                AlertLevel.CRITICAL: logging.CRITICAL
            }[level]
            
            logger.log(log_level, f"ALERT [{level.value}]: {message}")
    
    def get_active_alerts(self) -> List[Alert]:
        """Get active (unresolved) alerts"""
        return [a for a in self.alerts if not a.resolved]
    
    def resolve_alert(self, alert: Alert):
        """Mark alert as resolved"""
        alert.resolved = True
        alert.resolved_at = datetime.now()
    
    def get_metrics(self) -> ScrapingMetrics:
        """Get current metrics snapshot"""
        with self.lock:
            self.calculate_rates()
            return self.metrics
    
    def get_summary(self) -> str:
        """Get formatted summary string"""
        self.calculate_rates()
        
        summary = (
            "SCRAPING MONITOR\n"
            "=================\n"
            f"Runtime:             {self.metrics.runtime_formatted}\n"
            f"Health Status:       {self.health_status.value.upper()}\n"
            "\n"
            "REQUESTS\n"
            f"  Total:             {self.metrics.total_requests:,}\n"
            f"  Successful:        {self.metrics.successful_requests:,}"
            f" ({self.metrics.success_rate:6.1%})\n"
            f"  Failed:            {self.metrics.failed_requests:,}\n"
            f"  Rate:              {self.metrics.requests_per_minute:0.1f} req/min\n"
            "\n"
            "URLS\n"
            f"  Queued:            {self.metrics.urls_queued:,}\n"
            f"  In Progress:       {self.metrics.urls_in_progress:,}\n"
            f"  Completed:         {self.metrics.urls_completed:,}\n"
            "\n"
            "STORAGE\n"
            f"  Items Saved:       {self.metrics.items_saved:,}\n"
            f"  Duplicates:        {self.metrics.duplicates_detected:,}\n"
            f"  Validation Errors: {self.metrics.validation_errors:,}\n"
            "\n"
            "PERFORMANCE\n"
            f"  Avg Response Time: {self.metrics.avg_response_time:0.2f}s\n"
            f"  Avg Processing:    {self.metrics.avg_processing_time:0.2f}s\n"
            f"  Total Downloaded:  {self.metrics.total_bytes_downloaded / 1024 / 1024:0.1f} MB\n"
            "\n"
            f"ALERTS\n"
            f"  Active Alerts:     {len(self.get_active_alerts())}\n"
        )
        return summary
    
    def print_summary(self):
        """Print summary to console"""
        print(self.get_summary())
    
    def reset(self):
        """Reset all metrics"""
        with self.lock:
            self.metrics = ScrapingMetrics()
            self.recent_response_times.clear()
            self.recent_processing_times.clear()
            self.recent_successes.clear()
            self.request_timestamps.clear()
            self.item_timestamps.clear()
            
            # Keep alerts
            logger.info("Metrics reset")


# Example usage
if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create monitor
    monitor = ScrapingMonitor(
        alert_thresholds={
            'error_rate': 0.15,
            'response_time': 3.0
        }
    )
    
    # Simulate scraping
    print("=== Simulating Scraping Operations ===\n")
    
    import random
    
    for i in range(50):
        # Simulate request
        success = random.random() > 0.1  # 90% success rate
        response_time = random.uniform(0.5, 2.0)
        bytes_downloaded = random.randint(1000, 10000)
        
        monitor.record_request(
            success=success,
            response_time=response_time,
            bytes_downloaded=bytes_downloaded,
            error_type="HTTP_ERROR" if not success else None
        )
        
        # Simulate URL status
        monitor.record_url_status(
            queued=100 - i,
            in_progress=min(5, 50 - i),
            completed=i
        )
        
        # Simulate storage
        if success:
            monitor.record_storage(
                saved=random.random() > 0.1,
                duplicate=random.random() < 0.1
            )
        
        # Small delay
        time.sleep(0.05)
    
    # Print final summary
    print("\n" + "="*66)
    monitor.print_summary()
    
    # Show alerts
    active_alerts = monitor.get_active_alerts()
    if active_alerts:
        print("\n=== Active Alerts ===")
        for alert in active_alerts:
            print(f"[{alert.level.value.upper()}] {alert.message}")
            if alert.context:
                print(f"  Context: {alert.context}")
    
    # Get metrics as dict
    print("\n=== Metrics (JSON) ===")
    import json
    print(json.dumps(monitor.get_metrics().to_dict(), indent=2))
