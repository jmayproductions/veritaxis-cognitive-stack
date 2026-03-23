# -*- coding: utf-8 -*-
"""
═══════════════════════════════════════════════════════════════════════════════
 HARDENING VALIDATORS - PERFORMANCE TESTS
═══════════════════════════════════════════════════════════════════════════════
 Performance benchmarking and overhead measurement for Phase 1B validation.
"""

import pytest
import tempfile
import time
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.hardening import (
    SecurePathValidator,
    SafeScriptGenerator,
    BoundedParameterValidator,
    MeshObjectValidator,
    RateLimiter,
    GISCoordinateValidator,
    SafeSubprocessExecutor,
    HardeningManager,
)


# ═══════════════════════════════════════════════════════════════════════════════
# PERFORMANCE BENCHMARKING UTILITIES
# ═══════════════════════════════════════════════════════════════════════════════

class PerformanceMonitor:
    """Monitor performance metrics."""
    
    def __init__(self):
        self.metrics = {}
    
    def benchmark(self, name, func, iterations=1000):
        """Benchmark a function."""
        times = []
        for _ in range(iterations):
            start = time.perf_counter()
            func()
            end = time.perf_counter()
            times.append(end - start)
        
        return {
            "name": name,
            "min": min(times),
            "max": max(times),
            "avg": sum(times) / len(times),
            "total": sum(times),
            "iterations": iterations,
            "avg_ms": (sum(times) / len(times)) * 1000,
        }
    
    def compare_overhead(self, baseline_time, tested_time):
        """Calculate overhead percentage."""
        if baseline_time == 0:
            return float('inf')
        return ((tested_time - baseline_time) / baseline_time) * 100


# ═══════════════════════════════════════════════════════════════════════════════
# PERFORMANCE TEST 1: Path Validation Overhead
# ═══════════════════════════════════════════════════════════════════════════════

class TestPathValidationPerformance:
    """Performance tests for path validation."""
    
    @pytest.fixture
    def monitor(self):
        return PerformanceMonitor()
    
    @pytest.fixture
    def validator(self):
        return SecurePathValidator(allowed_roots=[tempfile.gettempdir()])
    
    @pytest.fixture
    def temp_path(self):
        """Get a path inside allowed temp directory."""
        import os
        return os.path.join(tempfile.gettempdir(), "test.fbx")
    
    def test_path_validation_throughput(self, validator, monitor, temp_path):
        """Test path validation throughput."""
        result = monitor.benchmark(
            "path_validation",
            lambda: validator.validate_export_path(temp_path),
            iterations=1000
        )
        
        # Should complete 1000 operations in reasonable time
        assert result["avg_ms"] < 2.0  # Less than 2ms per operation
        assert result["total"] < 2.0  # Total < 2 seconds
    
    def test_path_validation_memory_efficiency(self, validator, temp_path):
        """Test path validation memory efficiency."""
        import tracemalloc
        
        tracemalloc.start()
        for _ in range(100):
            validator.validate_export_path(temp_path)
        
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        
        # Should use minimal memory
        assert peak < 1024 * 1024  # Less than 1MB


# ═══════════════════════════════════════════════════════════════════════════════
# PERFORMANCE TEST 2: Script Generation Overhead
# ═══════════════════════════════════════════════════════════════════════════════

class TestScriptGenerationPerformance:
    """Performance tests for script generation."""
    
    @pytest.fixture
    def monitor(self):
        return PerformanceMonitor()
    
    def test_blender_script_generation_speed(self, monitor):
        """Test Blender script generation speed."""
        test_data = {
            "object_names": ["Cube", "Sphere", "Cylinder"],
            "output_path": "/tmp/export.fbx",
        }
        
        result = monitor.benchmark(
            "blender_script_generation",
            lambda: SafeScriptGenerator.generate_blender_export_script(test_data),
            iterations=100
        )
        
        # Should complete 100 operations quickly
        assert result["avg_ms"] < 5.0  # Less than 5ms per operation
    
    def test_unreal_script_generation_speed(self, monitor):
        """Test Unreal script generation speed."""
        asset_data = [
            {"asset_path": "/Game/Models/Test1"},
            {"asset_path": "/Game/Models/Test2"},
        ]
        
        result = monitor.benchmark(
            "unreal_script_generation",
            lambda: SafeScriptGenerator.generate_unreal_script(asset_data),
            iterations=100
        )
        
        # Should complete 100 operations quickly
        assert result["avg_ms"] < 5.0  # Less than 5ms per operation
    
    def test_script_generation_scales_with_data_size(self, monitor):
        """Test how script generation scales with data size."""
        small_data = {
            "object_names": ["Cube"],
            "output_path": "/tmp/export.fbx",
        }
        
        large_data = {
            "object_names": [f"Object_{i}" for i in range(100)],
            "output_path": "/tmp/export.fbx",
        }
        
        small_result = monitor.benchmark(
            "small_script",
            lambda: SafeScriptGenerator.generate_blender_export_script(small_data),
            iterations=100
        )
        
        large_result = monitor.benchmark(
            "large_script",
            lambda: SafeScriptGenerator.generate_blender_export_script(large_data),
            iterations=100
        )
        
        # Overhead should be sub-linear
        overhead_ratio = large_result["avg"] / small_result["avg"]
        assert overhead_ratio < 20  # Should scale well


# ═══════════════════════════════════════════════════════════════════════════════
# PERFORMANCE TEST 3: Parameter Validation Overhead
# ═══════════════════════════════════════════════════════════════════════════════

class TestParameterValidationPerformance:
    """Performance tests for parameter validation."""
    
    @pytest.fixture
    def monitor(self):
        return PerformanceMonitor()
    
    @pytest.fixture
    def validator(self):
        return BoundedParameterValidator()
    
    def test_parameter_validation_throughput(self, validator, monitor):
        """Test parameter validation throughput."""
        result = monitor.benchmark(
            "parameter_validation",
            lambda: validator.validate_parameter("subdivisions", 64),
            iterations=1000
        )
        
        # Should complete 1000 operations quickly
        assert result["avg_ms"] < 1.0  # Less than 1ms per operation
        assert result["total"] < 1.0  # Total < 1 second
    
    def test_parameter_validation_multiple_params(self, validator, monitor):
        """Test validation of multiple parameters."""
        def validate_multiple():
            validator.validate_parameter("subdivisions", 64)
            validator.validate_parameter("scale", 1.0)
            validator.validate_parameter("octaves", 8)
        
        result = monitor.benchmark(
            "multiple_parameter_validation",
            validate_multiple,
            iterations=100
        )
        
        # Should handle multiple validations efficiently
        assert result["avg_ms"] < 5.0  # Less than 5ms for 3 validations


# ═══════════════════════════════════════════════════════════════════════════════
# PERFORMANCE TEST 4: Rate Limiter Overhead
# ═══════════════════════════════════════════════════════════════════════════════

class TestRateLimiterPerformance:
    """Performance tests for rate limiter."""
    
    @pytest.fixture
    def monitor(self):
        return PerformanceMonitor()
    
    @pytest.fixture
    def limiter(self):
        return RateLimiter(max_per_second=1000)
    
    def test_rate_limit_check_throughput(self, limiter, monitor):
        """Test rate limit check throughput."""
        result = monitor.benchmark(
            "rate_limit_check",
            lambda: limiter.check_rate_limit("user_1"),
            iterations=1000
        )
        
        # Should check limits very quickly
        assert result["avg_ms"] < 0.5  # Less than 0.5ms per check
        assert result["total"] < 0.5  # Total < 0.5 seconds
    
    def test_rate_limiter_multi_user_performance(self, limiter, monitor):
        """Test rate limiter with multiple users."""
        def check_multiple_users():
            for i in range(10):
                limiter.check_rate_limit(f"user_{i}")
        
        result = monitor.benchmark(
            "multi_user_rate_limiting",
            check_multiple_users,
            iterations=100
        )
        
        # Should handle multiple users efficiently
        assert result["avg_ms"] < 5.0  # Less than 5ms for 10 users


# ═══════════════════════════════════════════════════════════════════════════════
# PERFORMANCE TEST 5: GIS Validation Overhead
# ═══════════════════════════════════════════════════════════════════════════════

class TestGisValidationPerformance:
    """Performance tests for GIS validation."""
    
    @pytest.fixture
    def monitor(self):
        return PerformanceMonitor()
    
    @pytest.fixture
    def validator(self):
        return GISCoordinateValidator()
    
    def test_crs_validation_throughput(self, validator, monitor):
        """Test CRS validation throughput."""
        result = monitor.benchmark(
            "crs_validation",
            lambda: validator.validate_crs_code("EPSG:4326"),
            iterations=1000
        )
        
        # Should validate quickly
        assert result["avg_ms"] < 1.0  # Less than 1ms per operation
    
    def test_coordinate_validation_throughput(self, validator, monitor):
        """Test coordinate validation throughput."""
        result = monitor.benchmark(
            "coordinate_validation",
            lambda: validator.validate_coordinates(40.0, -74.0),
            iterations=1000
        )
        
        # Should validate coordinates quickly
        assert result["avg_ms"] < 1.0  # Less than 1ms per operation


# ═══════════════════════════════════════════════════════════════════════════════
# PERFORMANCE TEST 6: Overall Hardening Overhead
# ═══════════════════════════════════════════════════════════════════════════════

class TestOverallHardeningOverhead:
    """Test overall overhead of hardening system."""
    
    @pytest.fixture
    def monitor(self):
        return PerformanceMonitor()
    
    def test_hardening_manager_overhead(self, monitor):
        """Test HardeningManager overhead."""
        manager = HardeningManager()
        
        # Simulate a typical validation workflow
        def typical_workflow():
            try:
                manager.validator_paths.validate_export_path("test.fbx")
                manager.validator_params.validate_parameter("subdivisions", 64)
                manager.validator_coords.validate_crs_code("EPSG:4326")
            except:
                pass  # Expected failures
        
        result = monitor.benchmark(
            "hardening_manager",
            typical_workflow,
            iterations=100
        )
        
        # Overall manager overhead should be minimal
        assert result["avg_ms"] < 10.0  # Less than 10ms per workflow


# ═══════════════════════════════════════════════════════════════════════════════
# PERFORMANCE TEST 7: Overhead Under Load
# ═══════════════════════════════════════════════════════════════════════════════

class TestPerformanceUnderLoad:
    """Test performance under load conditions."""
    
    def test_path_validator_sustained_throughput(self):
        """Test sustained path validation throughput."""
        validator = SecurePathValidator(allowed_roots=[tempfile.gettempdir()])
        temp_dir = tempfile.gettempdir()
        
        start = time.perf_counter()
        operations = 0
        duration = 1.0  # Run for 1 second
        
        while time.perf_counter() - start < duration:
            try:
                # Use path inside allowed directory
                import os
                test_path = os.path.join(temp_dir, f"file_{operations}.fbx")
                validator.validate_export_path(test_path)
                operations += 1
            except:
                pass
        
        ops_per_second = operations / duration
        
        # Should sustain >500 ops/sec
        assert ops_per_second > 500
    
    def test_rate_limiter_under_high_load(self):
        """Test rate limiter under high load."""
        limiter = RateLimiter(max_per_second=100)
        
        allowed_ops = 0
        rejected_ops = 0
        
        # Attempt 10x the limit (but within 60s window limit of 6000)
        for _ in range(1000):
            allowed, _ = limiter.check_rate_limit("user")
            if allowed:
                allowed_ops += 1
            else:
                rejected_ops += 1
        
        # With 100 ops/sec and 60s window, limit is 6000
        # 1000 ops << 6000, so most should be allowed
        assert allowed_ops >= 900  # Most should pass


# ═══════════════════════════════════════════════════════════════════════════════
# PERFORMANCE TEST 8: Memory Impact
# ═══════════════════════════════════════════════════════════════════════════════

class TestMemoryImpact:
    """Test memory impact of hardening validators."""
    
    def test_path_validator_memory_usage(self):
        """Test path validator memory footprint."""
        import tracemalloc
        
        tracemalloc.start()
        baseline = tracemalloc.get_traced_memory()[0]
        
        validators = []
        for _ in range(100):
            validators.append(SecurePathValidator(
                allowed_roots=[tempfile.gettempdir()]
            ))
        
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        
        memory_per_validator = (peak - baseline) / 100
        
        # Each validator should use <25KB (includes Path objects, regex patterns)
        assert memory_per_validator < 25 * 1024


# ═══════════════════════════════════════════════════════════════════════════════
# PYTEST CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
