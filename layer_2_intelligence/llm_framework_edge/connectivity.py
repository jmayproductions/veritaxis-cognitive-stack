"""
Connectivity Monitor
====================

Tracks network state and triggers sync when connectivity restored.
Designed for edge devices with intermittent connectivity.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Callable, List, Optional, Dict, Any
import threading
import time
import logging
import socket

logger = logging.getLogger(__name__)


class ConnectivityState(Enum):
    """Network connectivity state."""
    ONLINE = "online"              # Full connectivity
    OFFLINE = "offline"            # No connectivity
    LIMITED = "limited"            # Partial (e.g., LAN only)
    METERED = "metered"            # Connectivity but metered/expensive
    UNKNOWN = "unknown"            # State not yet determined


@dataclass
class ConnectivityConfig:
    """Configuration for connectivity monitoring."""
    
    # Probe settings
    probe_hosts: List[str] = field(default_factory=lambda: [
        "8.8.8.8",        # Google DNS
        "1.1.1.1",        # Cloudflare DNS
    ])
    probe_port: int = 53           # DNS port
    probe_timeout: float = 3.0     # Seconds
    
    # Polling
    poll_interval_online: float = 60.0     # Check every 60s when online
    poll_interval_offline: float = 10.0    # Check every 10s when offline
    
    # State change
    required_successes: int = 2    # Confirmations to go online
    required_failures: int = 2     # Failures to go offline
    
    # Metered detection
    metered_threshold_ms: float = 500.0    # Latency indicating metered


@dataclass
class ConnectivityMetrics:
    """Metrics for connectivity monitoring."""
    
    last_check: Optional[datetime] = None
    last_online: Optional[datetime] = None
    last_offline: Optional[datetime] = None
    total_checks: int = 0
    successful_checks: int = 0
    failed_checks: int = 0
    state_changes: int = 0
    avg_latency_ms: float = 0.0
    
    # Offline duration tracking
    total_offline_duration: timedelta = field(default_factory=timedelta)
    current_offline_start: Optional[datetime] = None


class ConnectivityMonitor:
    """
    Monitors network connectivity for edge devices.
    
    Features:
    - Multi-host probing for reliability
    - Hysteresis to prevent flapping
    - Metered connection detection
    - Callback registration for state changes
    - Thread-safe operation
    
    Example:
        monitor = ConnectivityMonitor()
        monitor.on_state_change(lambda old, new: print(f"{old} -> {new}"))
        monitor.start()
        
        if monitor.is_online:
            sync_manager.sync()
    """
    
    def __init__(self, config: Optional[ConnectivityConfig] = None):
        self.config = config or ConnectivityConfig()
        self.state = ConnectivityState.UNKNOWN
        self.metrics = ConnectivityMetrics()
        
        # State tracking
        self._consecutive_successes = 0
        self._consecutive_failures = 0
        self._latencies: List[float] = []
        
        # Callbacks
        self._state_callbacks: List[Callable[[ConnectivityState, ConnectivityState], None]] = []
        self._online_callbacks: List[Callable[[], None]] = []
        self._offline_callbacks: List[Callable[[], None]] = []
        
        # Threading
        self._lock = threading.RLock()
        self._stop_event = threading.Event()
        self._monitor_thread: Optional[threading.Thread] = None
        
        logger.info("[OK] ConnectivityMonitor initialized")
    
    @property
    def is_online(self) -> bool:
        """Check if currently online."""
        return self.state == ConnectivityState.ONLINE
    
    @property
    def is_offline(self) -> bool:
        """Check if currently offline."""
        return self.state == ConnectivityState.OFFLINE
    
    @property
    def can_sync(self) -> bool:
        """Check if sync operations are advisable."""
        return self.state in (ConnectivityState.ONLINE, ConnectivityState.LIMITED)
    
    def on_state_change(
        self,
        callback: Callable[[ConnectivityState, ConnectivityState], None]
    ) -> None:
        """Register callback for any state change."""
        with self._lock:
            self._state_callbacks.append(callback)
    
    def on_online(self, callback: Callable[[], None]) -> None:
        """Register callback for going online."""
        with self._lock:
            self._online_callbacks.append(callback)
    
    def on_offline(self, callback: Callable[[], None]) -> None:
        """Register callback for going offline."""
        with self._lock:
            self._offline_callbacks.append(callback)
    
    def check_connectivity(self) -> ConnectivityState:
        """
        Perform a connectivity check.
        
        Returns:
            Current ConnectivityState
        """
        self.metrics.total_checks += 1
        self.metrics.last_check = datetime.utcnow()
        
        success = False
        latency_ms = 0.0
        
        for host in self.config.probe_hosts:
            try:
                start = time.perf_counter()
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(self.config.probe_timeout)
                result = sock.connect_ex((host, self.config.probe_port))
                sock.close()
                
                if result == 0:
                    latency_ms = (time.perf_counter() - start) * 1000
                    success = True
                    break
                    
            except (socket.error, socket.timeout, OSError) as e:
                logger.debug(f"Probe to {host} failed: {e}")
                continue
        
        # Update metrics
        if success:
            self.metrics.successful_checks += 1
            self._consecutive_successes += 1
            self._consecutive_failures = 0
            self._latencies.append(latency_ms)
            if len(self._latencies) > 10:
                self._latencies.pop(0)
            self.metrics.avg_latency_ms = sum(self._latencies) / len(self._latencies)
        else:
            self.metrics.failed_checks += 1
            self._consecutive_failures += 1
            self._consecutive_successes = 0
        
        # Determine new state with hysteresis
        new_state = self._determine_state(success, latency_ms)
        
        if new_state != self.state:
            self._transition_state(new_state)
        
        return self.state
    
    def _determine_state(self, success: bool, latency_ms: float) -> ConnectivityState:
        """Determine state from check result with hysteresis."""
        if success and self._consecutive_successes >= self.config.required_successes:
            if latency_ms > self.config.metered_threshold_ms:
                return ConnectivityState.METERED
            return ConnectivityState.ONLINE
        elif not success and self._consecutive_failures >= self.config.required_failures:
            return ConnectivityState.OFFLINE
        
        # Not enough evidence to change state
        return self.state if self.state != ConnectivityState.UNKNOWN else ConnectivityState.UNKNOWN
    
    def _transition_state(self, new_state: ConnectivityState) -> None:
        """Handle state transition."""
        old_state = self.state
        self.state = new_state
        self.metrics.state_changes += 1
        
        now = datetime.utcnow()
        
        # Track offline duration
        if new_state == ConnectivityState.OFFLINE:
            self.metrics.last_offline = now
            self.metrics.current_offline_start = now
        elif old_state == ConnectivityState.OFFLINE:
            if self.metrics.current_offline_start:
                duration = now - self.metrics.current_offline_start
                self.metrics.total_offline_duration += duration
            self.metrics.current_offline_start = None
        
        if new_state == ConnectivityState.ONLINE:
            self.metrics.last_online = now
        
        logger.info(f"[INFO] Connectivity: {old_state.value} -> {new_state.value}")
        
        # Fire callbacks
        with self._lock:
            for callback in self._state_callbacks:
                try:
                    callback(old_state, new_state)
                except Exception as e:
                    logger.error(f"[ERROR] State callback failed: {e}")
            
            if new_state == ConnectivityState.ONLINE and old_state != ConnectivityState.ONLINE:
                for callback in self._online_callbacks:
                    try:
                        callback()
                    except Exception as e:
                        logger.error(f"[ERROR] Online callback failed: {e}")
            
            if new_state == ConnectivityState.OFFLINE:
                for callback in self._offline_callbacks:
                    try:
                        callback()
                    except Exception as e:
                        logger.error(f"[ERROR] Offline callback failed: {e}")
    
    def start(self) -> None:
        """Start background connectivity monitoring."""
        if self._monitor_thread and self._monitor_thread.is_alive():
            logger.warning("[WARN] Monitor already running")
            return
        
        self._stop_event.clear()
        self._monitor_thread = threading.Thread(
            target=self._monitor_loop,
            name="ConnectivityMonitor",
            daemon=True
        )
        self._monitor_thread.start()
        logger.info("[OK] Connectivity monitoring started")
    
    def stop(self) -> None:
        """Stop background monitoring."""
        self._stop_event.set()
        if self._monitor_thread:
            self._monitor_thread.join(timeout=5.0)
        logger.info("[OK] Connectivity monitoring stopped")
    
    def _monitor_loop(self) -> None:
        """Background monitoring loop."""
        while not self._stop_event.is_set():
            try:
                self.check_connectivity()
            except Exception as e:
                logger.error(f"[ERROR] Connectivity check failed: {e}")
            
            # Adaptive polling interval
            interval = (
                self.config.poll_interval_online
                if self.is_online
                else self.config.poll_interval_offline
            )
            self._stop_event.wait(interval)
    
    def get_status(self) -> Dict[str, Any]:
        """Get connectivity status summary."""
        return {
            "state": self.state.value,
            "is_online": self.is_online,
            "can_sync": self.can_sync,
            "last_check": self.metrics.last_check.isoformat() if self.metrics.last_check else None,
            "avg_latency_ms": round(self.metrics.avg_latency_ms, 2),
            "total_offline_seconds": self.metrics.total_offline_duration.total_seconds(),
            "state_changes": self.metrics.state_changes,
        }
