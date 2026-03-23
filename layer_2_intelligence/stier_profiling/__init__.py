"""
Performance Profiling Utilities
================================

Tools for profiling and analyzing system performance.

Provides:
- Code profiling (cProfile wrapper)
- Memory profiling
- Timing decorators
- Performance reports

Features:
- Low overhead decorators
- Detailed performance reports
- Memory leak detection
- Hotspot identification

Example:
```python
from S_TIER_LLM_CORE.profiling import profile_function, ProfileReport

@profile_function
def expensive_operation():
    # ... complex logic ...
    pass

expensive_operation()

# Get report
report = ProfileReport.get_latest()
print(report.summary())
```
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable, Any, TypeVar, ParamSpec
from functools import wraps
from contextlib import contextmanager
import cProfile
import pstats
import io
import time
import tracemalloc
import logging

logger = logging.getLogger(__name__)

P = ParamSpec('P')
T = TypeVar('T')


# ============================================================================
# PROFILE REPORT
# ============================================================================

@dataclass
class ProfileReport:
    """Performance profile report."""
    
    function_name: str
    duration_seconds: float
    call_count: int
    memory_peak_mb: Optional[float] = None
    top_functions: List[tuple] = field(default_factory=list)
    
    _latest_report: Optional['ProfileReport'] = None
    
    @classmethod
    def get_latest(cls) -> Optional['ProfileReport']:
        """Get the most recent profile report."""
        return cls._latest_report
    
    @classmethod
    def _set_latest(cls, report: 'ProfileReport'):
        """Set the latest report."""
        cls._latest_report = report
    
    def summary(self) -> str:
        """Generate human-readable summary."""
        lines = [
            f"Performance Profile: {self.function_name}",
            f"{'=' * 60}",
            f"Duration: {self.duration_seconds:.4f}s",
            f"Calls: {self.call_count}",
        ]
        
        if self.memory_peak_mb is not None:
            lines.append(f"Peak Memory: {self.memory_peak_mb:.2f} MB")
        
        if self.top_functions:
            lines.append(f"\nTop {len(self.top_functions)} Functions:")
            lines.append(f"{'Function':<50} {'Calls':<10} {'Time (s)':<12}")
            lines.append("-" * 72)
            
            for func, calls, time_spent in self.top_functions[:10]:
                lines.append(f"{func:<50} {calls:<10} {time_spent:<12.4f}")
        
        return "\n".join(lines)


# ============================================================================
# PROFILING DECORATORS
# ============================================================================

def profile_function(
    enable_memory: bool = False,
    sort_by: str = "cumulative",
    top_n: int = 10,
) -> Callable[[Callable[P, T]], Callable[P, T]]:
    """
    Decorator to profile function performance.
    
    Args:
        enable_memory: Whether to track memory usage
        sort_by: How to sort profile results
        top_n: Number of top functions to include
    
    Returns:
        Decorated function
    
    Example:
        @profile_function(enable_memory=True)
        def my_function():
            # ... code ...
            pass
    """
    def decorator(func: Callable[P, T]) -> Callable[P, T]:
        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            # Setup profiler
            profiler = cProfile.Profile()
            
            # Setup memory tracking
            if enable_memory:
                tracemalloc.start()
            
            # Profile execution
            start_time = time.time()
            profiler.enable()
            
            try:
                result = func(*args, **kwargs)
            finally:
                profiler.disable()
                end_time = time.time()
                
                # Get memory stats
                memory_peak = None
                if enable_memory:
                    current, peak = tracemalloc.get_traced_memory()
                    memory_peak = peak / (1024 * 1024)  # Convert to MB
                    tracemalloc.stop()
                
                # Process profile stats
                stats_stream = io.StringIO()
                stats = pstats.Stats(profiler, stream=stats_stream)
                stats.sort_stats(sort_by)
                
                # Extract top functions
                top_functions = []
                for func_info, (cc, nc, tt, ct, callers) in list(stats.stats.items())[:top_n]:
                    filename, line, func_name = func_info
                    func_display = f"{func_name} ({filename}:{line})"
                    top_functions.append((func_display, nc, ct))
                
                # Create report
                report = ProfileReport(
                    function_name=func.__name__,
                    duration_seconds=end_time - start_time,
                    call_count=stats.total_calls,
                    memory_peak_mb=memory_peak,
                    top_functions=top_functions,
                )
                
                ProfileReport._set_latest(report)
                
                logger.info(f"⏱️  Profiled {func.__name__}: {report.duration_seconds:.4f}s")
            
            return result
        
        return wrapper
    return decorator


def time_function(func: Callable[P, T]) -> Callable[P, T]:
    """
    Simple decorator to time function execution.
    
    Args:
        func: Function to time
    
    Returns:
        Decorated function
    """
    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
        start = time.time()
        result = func(*args, **kwargs)
        duration = time.time() - start
        
        logger.info(f"⏱️  {func.__name__} took {duration:.4f}s")
        return result
    
    return wrapper


# ============================================================================
# CONTEXT MANAGERS
# ============================================================================

@contextmanager
def profile_block(
    name: str,
    enable_memory: bool = False,
):
    """
    Context manager to profile code block.
    
    Args:
        name: Name for this profile
        enable_memory: Whether to track memory
    
    Example:
        with profile_block("data_processing"):
            # ... code to profile ...
            pass
    """
    profiler = cProfile.Profile()
    
    if enable_memory:
        tracemalloc.start()
    
    start_time = time.time()
    profiler.enable()
    
    try:
        yield
    finally:
        profiler.disable()
        end_time = time.time()
        
        memory_peak = None
        if enable_memory:
            current, peak = tracemalloc.get_traced_memory()
            memory_peak = peak / (1024 * 1024)
            tracemalloc.stop()
        
        stats = pstats.Stats(profiler)
        
        report = ProfileReport(
            function_name=name,
            duration_seconds=end_time - start_time,
            call_count=stats.total_calls,
            memory_peak_mb=memory_peak,
        )
        
        ProfileReport._set_latest(report)
        
        logger.info(f"⏱️  Profile block '{name}': {report.duration_seconds:.4f}s")


@contextmanager
def time_block(name: str):
    """
    Context manager to time code block.
    
    Args:
        name: Name for this timer
    
    Example:
        with time_block("database_query"):
            # ... code to time ...
            pass
    """
    start = time.time()
    try:
        yield
    finally:
        duration = time.time() - start
        logger.info(f"⏱️  {name} took {duration:.4f}s")


# ============================================================================
# PERFORMANCE TRACKER
# ============================================================================

class PerformanceTracker:
    """
    Track performance metrics over time.
    
    Features:
    - Track function execution times
    - Calculate statistics (min, max, avg, p95, p99)
    - Identify performance regressions
    
    Thread Safety:
        Not thread-safe. Use locks if needed.
    """
    
    def __init__(self, name: str):
        """
        Initialize tracker.
        
        Args:
            name: Identifier for this tracker
        """
        self.name = name
        self.measurements: List[float] = []
    
    def record(self, duration: float):
        """
        Record a measurement.
        
        Args:
            duration: Duration in seconds
        """
        self.measurements.append(duration)
    
    def get_stats(self) -> Dict[str, float]:
        """
        Get statistics.
        
        Returns:
            Dictionary of statistics
        """
        if not self.measurements:
            return {}
        
        sorted_times = sorted(self.measurements)
        n = len(sorted_times)
        
        return {
            "count": n,
            "min": sorted_times[0],
            "max": sorted_times[-1],
            "mean": sum(sorted_times) / n,
            "median": sorted_times[n // 2],
            "p95": sorted_times[int(n * 0.95)] if n > 1 else sorted_times[0],
            "p99": sorted_times[int(n * 0.99)] if n > 1 else sorted_times[0],
        }
    
    def reset(self):
        """Clear all measurements."""
        self.measurements.clear()


__all__ = [
    "ProfileReport",
    "profile_function",
    "time_function",
    "profile_block",
    "time_block",
    "PerformanceTracker",
]
