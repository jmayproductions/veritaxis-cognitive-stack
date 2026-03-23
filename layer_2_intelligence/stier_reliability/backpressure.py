"""
Backpressure Handling
====================

Adaptive mechanisms for handling system overload:

1. Load Shedding: Drop requests when system overloaded
2. Adaptive Throttling: Slow down requests based on load
3. Queue Management: Bounded queues with overflow strategies

Features:
- Multiple backpressure strategies
- Automatic load detection
- Graceful degradation
- Priority-based handling
- Statistics tracking

Example:
```python
from S_TIER_LLM_CORE.reliability import LoadShedder

shedder = LoadShedder(
    max_queue_size=1000,
    max_latency_ms=500,
    cpu_threshold=0.8,
)

if shedder.should_accept():
    with shedder.track_request():
        process_request()
else:
    return "System overloaded, try again"
```
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Optional, Callable, Any
from contextlib import contextmanager
import threading
import time
import logging
import psutil

logger = logging.getLogger(__name__)


# ============================================================================
# ENUMS
# ============================================================================

class BackpressureStrategy(Enum):
    """Backpressure handling strategies."""
    DROP_NEWEST = "drop_newest"      # Drop incoming requests
    DROP_OLDEST = "drop_oldest"      # Drop oldest queued requests
    REJECT = "reject"                # Reject new requests
    THROTTLE = "throttle"            # Slow down processing


class LoadLevel(Enum):
    """System load levels."""
    NORMAL = "normal"        # < 50% capacity
    ELEVATED = "elevated"    # 50-75% capacity
    HIGH = "high"           # 75-90% capacity
    CRITICAL = "critical"   # > 90% capacity


# ============================================================================
# BASE CLASS
# ============================================================================

class BackpressureHandler(ABC):
    """
    Abstract base class for backpressure handlers.
    
    Implementations must provide load detection and
    adaptive request handling.
    """
    
    def __init__(self, name: str = "default"):
        """
        Initialize backpressure handler.
        
        Args:
            name: Identifier for this handler
        """
        self.name = name
        self._lock = threading.RLock()
        
        # Statistics
        self.stats = {
            "total_requests": 0,
            "accepted_requests": 0,
            "rejected_requests": 0,
            "dropped_requests": 0,
        }
    
    @abstractmethod
    def should_accept(self) -> bool:
        """
        Check if new request should be accepted.
        
        Returns:
            True if request should be accepted
        """
        pass
    
    @abstractmethod
    def get_load_level(self) -> LoadLevel:
        """
        Get current system load level.
        
        Returns:
            Current load level
        """
        pass
    
    @contextmanager
    def track_request(self):
        """
        Context manager to track request lifecycle.
        
        Example:
            with handler.track_request():
                process_request()
        """
        self._on_request_start()
        try:
            yield
            self._on_request_success()
        except Exception as e:
            self._on_request_error(e)
            raise
    
    @abstractmethod
    def _on_request_start(self):
        """Called when request starts."""
        pass
    
    @abstractmethod
    def _on_request_success(self):
        """Called when request succeeds."""
        pass
    
    @abstractmethod
    def _on_request_error(self, error: Exception):
        """Called when request fails."""
        pass
    
    def get_stats(self) -> dict:
        """Get handler statistics."""
        with self._lock:
            return {
                **self.stats,
                "rejection_rate": (
                    self.stats["rejected_requests"] / self.stats["total_requests"]
                    if self.stats["total_requests"] > 0 else 0
                ),
                "load_level": self.get_load_level().value,
            }


# ============================================================================
# LOAD SHEDDER
# ============================================================================

class LoadShedder(BackpressureHandler):
    """
    Load shedding backpressure handler.
    
    Monitors system metrics (queue size, latency, CPU) and
    drops requests when thresholds exceeded.
    
    Features:
    - Queue size monitoring
    - Latency tracking
    - CPU utilization monitoring
    - Configurable thresholds
    - Graceful degradation
    
    Thread Safety:
        Thread-safe for concurrent use.
    """
    
    def __init__(
        self,
        max_queue_size: int = 1000,
        max_latency_ms: float = 500.0,
        cpu_threshold: float = 0.8,
        memory_threshold: float = 0.8,
        strategy: BackpressureStrategy = BackpressureStrategy.REJECT,
        name: str = "load_shedder",
    ):
        """
        Initialize load shedder.
        
        Args:
            max_queue_size: Maximum pending requests
            max_latency_ms: Maximum acceptable latency
            cpu_threshold: CPU utilization threshold (0-1)
            memory_threshold: Memory utilization threshold (0-1)
            strategy: Backpressure strategy
            name: Identifier for this handler
            
        Raises:
            ValueError: If parameters are invalid
        """
        super().__init__(name)
        
        # Validate parameters
        if max_queue_size <= 0:
            logger.error(f"❌ LoadShedder validation failed: max_queue_size must be > 0 (got: {max_queue_size})")
            raise ValueError("max_queue_size must be > 0")
        if max_latency_ms < 0:
            logger.error(f"❌ LoadShedder validation failed: max_latency_ms must be >= 0 (got: {max_latency_ms})")
            raise ValueError("max_latency_ms must be >= 0")
        if not (0 <= cpu_threshold <= 1):
            logger.error(f"❌ LoadShedder validation failed: cpu_threshold must be in [0, 1] (got: {cpu_threshold})")
            raise ValueError("cpu_threshold must be in [0, 1]")
        if not (0 <= memory_threshold <= 1):
            logger.error(f"❌ LoadShedder validation failed: memory_threshold must be in [0, 1] (got: {memory_threshold})")
            raise ValueError("memory_threshold must be in [0, 1]")
        if not isinstance(strategy, BackpressureStrategy):
            logger.error(f"❌ LoadShedder validation failed: strategy must be BackpressureStrategy (got: {type(strategy).__name__})")
            raise ValueError("strategy must be BackpressureStrategy")
        
        self.max_queue_size = max_queue_size
        self.max_latency_ms = max_latency_ms
        self.cpu_threshold = cpu_threshold
        self.memory_threshold = memory_threshold
        self.strategy = strategy
        
        # State tracking
        self.queue_size = 0
        self.active_requests = 0
        self.recent_latencies = []  # Last 100 latencies
        self.max_recent_latencies = 100
    
    def should_accept(self) -> bool:
        """Check if new request should be accepted."""
        with self._lock:
            self.stats["total_requests"] += 1
            
            # Check queue size
            if self.queue_size >= self.max_queue_size:
                self.stats["rejected_requests"] += 1
                logger.warning(f"🚫 Load shedder '{self.name}': Queue full ({self.queue_size})")
                return False
            
            # Check CPU
            cpu_percent = psutil.cpu_percent(interval=0.1) / 100.0
            if cpu_percent >= self.cpu_threshold:
                self.stats["rejected_requests"] += 1
                logger.warning(f"🚫 Load shedder '{self.name}': CPU high ({cpu_percent:.1%})")
                return False
            
            # Check memory
            memory_percent = psutil.virtual_memory().percent / 100.0
            if memory_percent >= self.memory_threshold:
                self.stats["rejected_requests"] += 1
                logger.warning(f"🚫 Load shedder '{self.name}': Memory high ({memory_percent:.1%})")
                return False
            
            # Check latency
            if self.recent_latencies:
                avg_latency = sum(self.recent_latencies) / len(self.recent_latencies)
                if avg_latency >= self.max_latency_ms:
                    self.stats["rejected_requests"] += 1
                    logger.warning(f"🚫 Load shedder '{self.name}': Latency high ({avg_latency:.1f}ms)")
                    return False
            
            self.stats["accepted_requests"] += 1
            return True
    
    def get_load_level(self) -> LoadLevel:
        """Get current system load level."""
        with self._lock:
            # Calculate load factors
            queue_load = self.queue_size / self.max_queue_size if self.max_queue_size > 0 else 0
            cpu_load = psutil.cpu_percent(interval=0.1) / 100.0
            memory_load = psutil.virtual_memory().percent / 100.0
            
            # Average load
            avg_load = (queue_load + cpu_load + memory_load) / 3
            
            # Determine level
            if avg_load >= 0.9:
                return LoadLevel.CRITICAL
            elif avg_load >= 0.75:
                return LoadLevel.HIGH
            elif avg_load >= 0.5:
                return LoadLevel.ELEVATED
            else:
                return LoadLevel.NORMAL
    
    def _on_request_start(self):
        """Called when request starts."""
        with self._lock:
            self.queue_size += 1
            self.active_requests += 1
    
    def _on_request_success(self):
        """Called when request succeeds."""
        with self._lock:
            self.queue_size -= 1
            self.active_requests -= 1
    
    def _on_request_error(self, error: Exception):
        """Called when request fails."""
        with self._lock:
            self.queue_size -= 1
            self.active_requests -= 1
    
    def record_latency(self, latency_ms: float):
        """
        Record request latency.
        
        Args:
            latency_ms: Latency in milliseconds
        """
        with self._lock:
            self.recent_latencies.append(latency_ms)
            if len(self.recent_latencies) > self.max_recent_latencies:
                self.recent_latencies.pop(0)


# ============================================================================
# ADAPTIVE THROTTLER
# ============================================================================

class AdaptiveThrottler(BackpressureHandler):
    """
    Adaptive throttling backpressure handler.
    
    Dynamically adjusts processing rate based on system load.
    Uses AIMD (Additive Increase Multiplicative Decrease) algorithm.
    
    Features:
    - Automatic rate adjustment
    - Load-based throttling
    - Configurable aggressiveness
    - Smooth transitions
    
    Thread Safety:
        Thread-safe for concurrent use.
    """
    
    def __init__(
        self,
        initial_rate: float = 100.0,
        min_rate: float = 10.0,
        max_rate: float = 1000.0,
        increase_step: float = 10.0,
        decrease_factor: float = 0.5,
        target_cpu: float = 0.7,
        name: str = "adaptive_throttler",
    ):
        """
        Initialize adaptive throttler.
        
        Args:
            initial_rate: Starting requests per second
            min_rate: Minimum requests per second
            max_rate: Maximum requests per second
            increase_step: Rate increase per adjustment
            decrease_factor: Rate decrease multiplier
            target_cpu: Target CPU utilization (0-1)
            name: Identifier for this handler
            
        Raises:
            ValueError: If parameters are invalid
        """
        super().__init__(name)
        
        # Validate parameters
        if min_rate <= 0:
            logger.error(f"❌ AdaptiveThrottler validation failed: min_rate must be > 0 (got: {min_rate})")
            raise ValueError("min_rate must be > 0")
        if max_rate <= 0:
            logger.error(f"❌ AdaptiveThrottler validation failed: max_rate must be > 0 (got: {max_rate})")
            raise ValueError("max_rate must be > 0")
        if initial_rate <= 0:
            logger.error(f"❌ AdaptiveThrottler validation failed: initial_rate must be > 0 (got: {initial_rate})")
            raise ValueError("initial_rate must be > 0")
        if min_rate > max_rate:
            logger.error(f"❌ AdaptiveThrottler validation failed: min_rate must be <= max_rate (got: {min_rate} > {max_rate})")
            raise ValueError("min_rate must be <= max_rate")
        if initial_rate < min_rate or initial_rate > max_rate:
            logger.error(f"❌ AdaptiveThrottler validation failed: initial_rate must be in [min_rate, max_rate] (got: {initial_rate})")
            raise ValueError("initial_rate must be in [min_rate, max_rate]")
        if increase_step <= 0:
            logger.error(f"❌ AdaptiveThrottler validation failed: increase_step must be > 0 (got: {increase_step})")
            raise ValueError("increase_step must be > 0")
        if not (0 < decrease_factor < 1):
            logger.error(f"❌ AdaptiveThrottler validation failed: decrease_factor must be in (0, 1) (got: {decrease_factor})")
            raise ValueError("decrease_factor must be in (0, 1)")
        if not (0 < target_cpu < 1):
            logger.error(f"❌ AdaptiveThrottler validation failed: target_cpu must be in (0, 1) (got: {target_cpu})")
            raise ValueError("target_cpu must be in (0, 1)")
        
        self.min_rate = min_rate
        self.max_rate = max_rate
        self.increase_step = increase_step
        self.decrease_factor = decrease_factor
        self.target_cpu = target_cpu
        
        # Current state
        self.current_rate = initial_rate
        self.last_request_time = 0.0
        self.tokens = 0.0
    
    def should_accept(self) -> bool:
        """Check if new request should be accepted."""
        with self._lock:
            self.stats["total_requests"] += 1
            
            now = time.time()
            
            # Refill tokens based on current rate
            if self.last_request_time > 0:
                elapsed = now - self.last_request_time
                self.tokens += elapsed * self.current_rate
                self.tokens = min(self.tokens, self.current_rate)
            else:
                self.tokens = self.current_rate
            
            self.last_request_time = now
            
            # Check if tokens available
            if self.tokens >= 1.0:
                self.tokens -= 1.0
                self.stats["accepted_requests"] += 1
                self._adjust_rate()
                return True
            
            self.stats["rejected_requests"] += 1
            return False
    
    def _adjust_rate(self):
        """Adjust rate based on current CPU load."""
        cpu_percent = psutil.cpu_percent(interval=0.1) / 100.0
        
        if cpu_percent < self.target_cpu:
            # Below target: increase rate (additive)
            self.current_rate = min(
                self.max_rate,
                self.current_rate + self.increase_step
            )
        elif cpu_percent > self.target_cpu:
            # Above target: decrease rate (multiplicative)
            self.current_rate = max(
                self.min_rate,
                self.current_rate * self.decrease_factor
            )
    
    def get_load_level(self) -> LoadLevel:
        """Get current system load level."""
        cpu_percent = psutil.cpu_percent(interval=0.1) / 100.0
        
        if cpu_percent >= 0.9:
            return LoadLevel.CRITICAL
        elif cpu_percent >= 0.75:
            return LoadLevel.HIGH
        elif cpu_percent >= 0.5:
            return LoadLevel.ELEVATED
        else:
            return LoadLevel.NORMAL
    
    def _on_request_start(self):
        """Called when request starts."""
        pass
    
    def _on_request_success(self):
        """Called when request succeeds."""
        pass
    
    def _on_request_error(self, error: Exception):
        """Called when request fails."""
        pass
    
    def get_current_rate(self) -> float:
        """Get current requests per second rate."""
        return self.current_rate


__all__ = [
    "BackpressureHandler",
    "BackpressureStrategy",
    "LoadLevel",
    "LoadShedder",
    "AdaptiveThrottler",
]
