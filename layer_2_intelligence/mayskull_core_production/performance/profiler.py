"""
MaySkull Performance - Profiling Tools
CPU profiling, memory profiling, and performance analysis.
"""

import time
import sys
import psutil
from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass, field
from contextlib import contextmanager
import logging

logger = logging.getLogger(__name__)


@dataclass
class ProfileResult:
    """Performance profile result"""
    name: str
    duration_seconds: float
    cpu_percent: float
    memory_mb: float
    memory_delta_mb: float
    call_count: int = 1
    peak_memory_mb: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'duration_seconds': round(self.duration_seconds, 4),
            'duration_ms': round(self.duration_seconds * 1000, 2),
            'cpu_percent': round(self.cpu_percent, 2),
            'memory_mb': round(self.memory_mb, 2),
            'memory_delta_mb': round(self.memory_delta_mb, 2),
            'peak_memory_mb': round(self.peak_memory_mb, 2),
            'call_count': self.call_count,
            'metadata': self.metadata
        }


class PerformanceProfiler:
    """
    Performance profiling toolkit.
    
    Features:
    - Function execution timing
    - CPU usage tracking
    - Memory profiling
    - Call count tracking
    - Bottleneck identification
    - Performance regression detection
    """
    
    def __init__(self):
        self.profiles: Dict[str, ProfileResult] = {}
        self.process = psutil.Process()
        self.baseline_memory = self._get_memory_usage()
    
    def _get_memory_usage(self) -> float:
        """Get current memory usage in MB"""
        return self.process.memory_info().rss / 1024 / 1024
    
    def _get_cpu_percent(self) -> float:
        """Get current CPU usage percent"""
        return self.process.cpu_percent(interval=0.1)
    
    @contextmanager
    def profile(self, name: str, metadata: Optional[Dict[str, Any]] = None):
        """
        Context manager for profiling code blocks.
        
        Usage:
            with profiler.profile("my_function"):
                # code to profile
                pass
        """
        # Capture start metrics
        start_time = time.time()
        start_memory = self._get_memory_usage()
        peak_memory = start_memory
        
        # Force garbage collection for accurate memory measurement
        import gc
        gc.collect()
        
        try:
            # Sample CPU during execution
            cpu_samples = []
            
            yield
            
            # Capture end metrics
            end_time = time.time()
            end_memory = self._get_memory_usage()
            peak_memory = max(peak_memory, end_memory)
            
            # Calculate CPU (average over execution)
            cpu_percent = self._get_cpu_percent()
            
            duration = end_time - start_time
            memory_delta = end_memory - start_memory
            
            # Create or update profile result
            if name in self.profiles:
                existing = self.profiles[name]
                existing.call_count += 1
                existing.duration_seconds += duration
                existing.memory_delta_mb += memory_delta
                existing.cpu_percent = (existing.cpu_percent + cpu_percent) / 2
                existing.peak_memory_mb = max(existing.peak_memory_mb, peak_memory)
            else:
                self.profiles[name] = ProfileResult(
                    name=name,
                    duration_seconds=duration,
                    cpu_percent=cpu_percent,
                    memory_mb=end_memory,
                    memory_delta_mb=memory_delta,
                    peak_memory_mb=peak_memory,
                    metadata=metadata or {}
                )
            
            logger.debug(
                f"Profile {name}: {duration*1000:.2f}ms, "
                f"mem_delta={memory_delta:.2f}MB, cpu={cpu_percent:.1f}%"
            )
            
        except Exception as e:
            logger.error(f"Profiling error in {name}: {e}")
            raise
    
    def profile_function(self, func: Callable, *args, **kwargs) -> Any:
        """
        Profile a function call.
        
        Args:
            func: Function to profile
            *args: Function arguments
            **kwargs: Function keyword arguments
        
        Returns:
            Function result
        """
        func_name = f"{func.__module__}.{func.__name__}"
        
        with self.profile(func_name):
            result = func(*args, **kwargs)
        
        return result
    
    def get_profile(self, name: str) -> Optional[ProfileResult]:
        """Get profile result by name"""
        return self.profiles.get(name)
    
    def get_all_profiles(self) -> List[ProfileResult]:
        """Get all profile results"""
        return list(self.profiles.values())
    
    def get_slowest(self, limit: int = 10) -> List[ProfileResult]:
        """Get slowest operations"""
        sorted_profiles = sorted(
            self.profiles.values(),
            key=lambda p: p.duration_seconds / p.call_count,
            reverse=True
        )
        return sorted_profiles[:limit]
    
    def get_memory_hogs(self, limit: int = 10) -> List[ProfileResult]:
        """Get operations with highest memory usage"""
        sorted_profiles = sorted(
            self.profiles.values(),
            key=lambda p: abs(p.memory_delta_mb),
            reverse=True
        )
        return sorted_profiles[:limit]
    
    def get_cpu_intensive(self, limit: int = 10) -> List[ProfileResult]:
        """Get most CPU-intensive operations"""
        sorted_profiles = sorted(
            self.profiles.values(),
            key=lambda p: p.cpu_percent,
            reverse=True
        )
        return sorted_profiles[:limit]
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate comprehensive performance report"""
        if not self.profiles:
            return {'message': 'No profiling data collected'}
        
        total_duration = sum(p.duration_seconds for p in self.profiles.values())
        total_calls = sum(p.call_count for p in self.profiles.values())
        
        return {
            'summary': {
                'total_operations': len(self.profiles),
                'total_calls': total_calls,
                'total_duration_seconds': round(total_duration, 4),
                'current_memory_mb': round(self._get_memory_usage(), 2),
                'baseline_memory_mb': round(self.baseline_memory, 2),
                'memory_growth_mb': round(self._get_memory_usage() - self.baseline_memory, 2)
            },
            'slowest_operations': [
                p.to_dict() for p in self.get_slowest(5)
            ],
            'memory_intensive': [
                p.to_dict() for p in self.get_memory_hogs(5)
            ],
            'cpu_intensive': [
                p.to_dict() for p in self.get_cpu_intensive(5)
            ],
            'all_profiles': [
                p.to_dict() for p in self.profiles.values()
            ]
        }
    
    def export_report(self, filename: str = "performance_report.json"):
        """Export report to JSON file"""
        import json
        from pathlib import Path
        
        report = self.generate_report()
        
        output_dir = Path("profiling_results")
        output_dir.mkdir(exist_ok=True)
        
        output_file = output_dir / filename
        
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"Performance report exported to {output_file}")
    
    def reset(self):
        """Reset all profiling data"""
        self.profiles.clear()
        self.baseline_memory = self._get_memory_usage()
        logger.info("Profiling data reset")
    
    def detect_regressions(
        self,
        baseline: Dict[str, ProfileResult],
        threshold_percent: float = 20.0
    ) -> List[Dict[str, Any]]:
        """
        Detect performance regressions compared to baseline.
        
        Args:
            baseline: Baseline profile results
            threshold_percent: Regression threshold (e.g., 20% slower)
        
        Returns:
            List of regressions found
        """
        regressions = []
        
        for name, current in self.profiles.items():
            if name in baseline:
                baseline_profile = baseline[name]
                
                # Calculate average durations
                current_avg = current.duration_seconds / current.call_count
                baseline_avg = baseline_profile.duration_seconds / baseline_profile.call_count
                
                # Check for regression
                if current_avg > baseline_avg:
                    percent_increase = ((current_avg - baseline_avg) / baseline_avg) * 100
                    
                    if percent_increase > threshold_percent:
                        regressions.append({
                            'operation': name,
                            'baseline_ms': round(baseline_avg * 1000, 2),
                            'current_ms': round(current_avg * 1000, 2),
                            'increase_percent': round(percent_increase, 2),
                            'severity': 'high' if percent_increase > 50 else 'medium'
                        })
        
        return regressions


class SystemMonitor:
    """
    System-wide resource monitoring.
    
    Tracks:
    - CPU usage
    - Memory usage
    - Disk I/O
    - Network I/O
    - Thread count
    """
    
    def __init__(self):
        self.process = psutil.Process()
        self.samples: List[Dict[str, Any]] = []
    
    def sample(self) -> Dict[str, Any]:
        """Take a system resource sample"""
        sample = {
            'timestamp': time.time(),
            'cpu_percent': self.process.cpu_percent(interval=0.1),
            'memory_mb': self.process.memory_info().rss / 1024 / 1024,
            'memory_percent': self.process.memory_percent(),
            'num_threads': self.process.num_threads(),
            'open_files': len(self.process.open_files()),
            'connections': len(self.process.connections())
        }
        
        # Add system-wide metrics
        try:
            sample['system_cpu_percent'] = psutil.cpu_percent(interval=0.1)
            sample['system_memory_percent'] = psutil.virtual_memory().percent
            sample['system_disk_usage_percent'] = psutil.disk_usage('/').percent
        except:
            pass
        
        self.samples.append(sample)
        
        return sample
    
    def get_stats(self) -> Dict[str, Any]:
        """Get monitoring statistics"""
        if not self.samples:
            return {}
        
        cpu_values = [s['cpu_percent'] for s in self.samples]
        memory_values = [s['memory_mb'] for s in self.samples]
        
        return {
            'sample_count': len(self.samples),
            'cpu': {
                'min': round(min(cpu_values), 2),
                'max': round(max(cpu_values), 2),
                'avg': round(sum(cpu_values) / len(cpu_values), 2)
            },
            'memory': {
                'min_mb': round(min(memory_values), 2),
                'max_mb': round(max(memory_values), 2),
                'avg_mb': round(sum(memory_values) / len(memory_values), 2)
            },
            'latest': self.samples[-1]
        }


# Global profiler instance
_global_profiler: Optional[PerformanceProfiler] = None


def get_profiler() -> PerformanceProfiler:
    """Get or create global profiler"""
    global _global_profiler
    if _global_profiler is None:
        _global_profiler = PerformanceProfiler()
    return _global_profiler


# Decorator for easy profiling
def profile(name: Optional[str] = None):
    """Decorator to profile function execution"""
    def decorator(func):
        func_name = name or f"{func.__module__}.{func.__name__}"
        
        def wrapper(*args, **kwargs):
            profiler = get_profiler()
            with profiler.profile(func_name):
                return func(*args, **kwargs)
        
        return wrapper
    return decorator
