"""
Tests for performance profiler
"""

import pytest
import time
from mayskull.performance.profiler import (
    PerformanceProfiler,
    ProfileResult,
    SystemMonitor,
    get_profiler,
    profile
)


class TestPerformanceProfiler:
    """Test performance profiler"""
    
    def test_profile_context_manager(self):
        """Test profiling with context manager"""
        profiler = PerformanceProfiler()
        
        with profiler.profile("test_operation"):
            # Simulate work
            time.sleep(0.01)
            result = sum(range(1000))
        
        # Verify profile captured
        profile_result = profiler.get_profile("test_operation")
        assert profile_result is not None
        assert profile_result.name == "test_operation"
        assert profile_result.duration_seconds > 0
        assert profile_result.call_count == 1
    
    def test_multiple_calls(self):
        """Test profiling same operation multiple times"""
        profiler = PerformanceProfiler()
        
        for i in range(3):
            with profiler.profile("repeated_op"):
                time.sleep(0.01)
        
        profile_result = profiler.get_profile("repeated_op")
        assert profile_result.call_count == 3
        assert profile_result.duration_seconds > 0.03  # At least 3 * 0.01s
    
    def test_profile_function(self):
        """Test profiling a function call"""
        profiler = PerformanceProfiler()
        
        def test_func(x, y):
            time.sleep(0.01)
            return x + y
        
        result = profiler.profile_function(test_func, 5, 3)
        assert result == 8
        
        # Check profile captured
        func_name = f"{test_func.__module__}.{test_func.__name__}"
        profile_result = profiler.get_profile(func_name)
        assert profile_result is not None
    
    def test_get_slowest(self):
        """Test getting slowest operations"""
        profiler = PerformanceProfiler()
        
        with profiler.profile("fast_op"):
            time.sleep(0.01)
        
        with profiler.profile("slow_op"):
            time.sleep(0.05)
        
        slowest = profiler.get_slowest(limit=2)
        assert len(slowest) == 2
        assert slowest[0].name == "slow_op"  # Slowest first
        assert slowest[1].name == "fast_op"
    
    def test_memory_tracking(self):
        """Test memory usage tracking"""
        profiler = PerformanceProfiler()
        
        with profiler.profile("memory_test"):
            # Allocate some memory
            data = [i ** 2 for i in range(100000)]
        
        profile_result = profiler.get_profile("memory_test")
        assert profile_result is not None
        assert profile_result.memory_mb > 0
        # Memory delta might be positive or negative
    
    def test_generate_report(self):
        """Test report generation"""
        profiler = PerformanceProfiler()
        
        with profiler.profile("op1"):
            time.sleep(0.01)
        
        with profiler.profile("op2"):
            time.sleep(0.02)
        
        report = profiler.generate_report()
        
        assert 'summary' in report
        assert 'slowest_operations' in report
        assert 'memory_intensive' in report
        assert 'cpu_intensive' in report
        assert 'all_profiles' in report
        
        assert report['summary']['total_operations'] == 2
        assert report['summary']['total_calls'] == 2
    
    def test_reset(self):
        """Test resetting profiler"""
        profiler = PerformanceProfiler()
        
        with profiler.profile("test_op"):
            pass
        
        assert len(profiler.profiles) == 1
        
        profiler.reset()
        assert len(profiler.profiles) == 0
    
    def test_profile_decorator(self):
        """Test profile decorator"""
        
        @profile("decorated_func")
        def my_function(x):
            time.sleep(0.01)
            return x * 2
        
        result = my_function(5)
        assert result == 10
        
        # Check profile captured
        profiler = get_profiler()
        profile_result = profiler.get_profile("decorated_func")
        assert profile_result is not None
        assert profile_result.call_count >= 1


class TestSystemMonitor:
    """Test system monitor"""
    
    def test_sample(self):
        """Test taking a system sample"""
        monitor = SystemMonitor()
        
        sample = monitor.sample()
        
        assert 'timestamp' in sample
        assert 'cpu_percent' in sample
        assert 'memory_mb' in sample
        assert 'memory_percent' in sample
        assert 'num_threads' in sample
    
    def test_get_stats(self):
        """Test getting monitoring stats"""
        monitor = SystemMonitor()
        
        # Take multiple samples
        for _ in range(3):
            monitor.sample()
            time.sleep(0.01)
        
        stats = monitor.get_stats()
        
        assert stats['sample_count'] == 3
        assert 'cpu' in stats
        assert 'memory' in stats
        assert 'latest' in stats
        
        assert 'min' in stats['cpu']
        assert 'max' in stats['cpu']
        assert 'avg' in stats['cpu']


class TestProfileResult:
    """Test ProfileResult dataclass"""
    
    def test_to_dict(self):
        """Test converting profile result to dict"""
        result = ProfileResult(
            name="test_op",
            duration_seconds=1.5,
            cpu_percent=45.2,
            memory_mb=128.5,
            memory_delta_mb=10.2,
            call_count=3
        )
        
        data = result.to_dict()
        
        assert data['name'] == "test_op"
        assert data['duration_seconds'] == 1.5
        assert data['duration_ms'] == 1500.0
        assert data['cpu_percent'] == 45.2
        assert data['memory_mb'] == 128.5
        assert data['memory_delta_mb'] == 10.2
        assert data['call_count'] == 3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
