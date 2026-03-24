"""
Integration tests for MaySkull AI OS components.
Tests cross-component interactions and end-to-end workflows.
"""

import pytest
import asyncio
from pathlib import Path


class TestInferenceIntegration:
    """Integration tests for inference pipeline"""
    
    def test_inference_with_routing(self):
        """Test inference request with routing"""
        from mayskull.routing.advanced_strategies import get_router, ModelEndpoint, RoutingStrategy
        
        # Setup router with mock endpoints
        router = get_router()
        router.register_endpoint(ModelEndpoint(
            model_id="gpt-4",
            provider="openai",
            cost_per_1k_tokens=0.03,
            avg_latency_ms=1500,
            quality_score=0.95
        ))
        router.register_endpoint(ModelEndpoint(
            model_id="claude-3",
            provider="anthropic",
            cost_per_1k_tokens=0.015,
            avg_latency_ms=1200,
            quality_score=0.92
        ))
        
        # Test cost-optimized routing
        router.strategy = RoutingStrategy.COST_OPTIMIZED
        selected = router.select_model("test prompt")
        assert selected in ["gpt-4", "claude-3"]
        assert selected == "claude-3"  # Should select cheaper option
    
    def test_inference_with_caching(self):
        """Test inference with cache layer"""
        from mayskull.caching.advanced_cache import get_cache
        
        cache = get_cache()
        
        # Store result
        prompt = "What is AI?"
        result = "Artificial Intelligence explanation..."
        cache.set(prompt, result, ttl=60)
        
        # Retrieve from cache
        cached_result = cache.get(prompt)
        assert cached_result == result
        
        # Check cache hit
        stats = cache.get_stats()
        assert stats['hits'] >= 1


class TestObservabilityIntegration:
    """Integration tests for observability"""
    
    def test_tracing_with_profiling(self):
        """Test distributed tracing with performance profiling"""
        from mayskull.observability.tracing import get_tracer, SpanKind
        from mayskull.performance.profiler import get_profiler
        
        tracer = get_tracer()
        profiler = get_profiler()
        
        # Create traced and profiled operation
        with tracer.span("test_operation", SpanKind.INTERNAL) as span:
            with profiler.profile("test_operation"):
                # Simulate work
                result = sum(range(1000))
                span.set_attribute("result", result)
        
        # Verify trace
        current_span = tracer.get_current_span()
        assert current_span is None  # Should be closed
        
        # Verify profile
        profile_result = profiler.get_profile("test_operation")
        assert profile_result is not None
        assert profile_result.call_count >= 1


class TestDeploymentIntegration:
    """Integration tests for deployment features"""
    
    def test_rollback_with_backup(self):
        """Test rollback with disaster recovery backup"""
        from mayskull.deployment.rollback import RollbackManager
        from mayskull.deployment.disaster_recovery import DisasterRecoveryManager, BackupType
        
        # Create backup
        dr_manager = DisasterRecoveryManager(backup_dir=".mayskull/test_integration_backups")
        backup = dr_manager.create_backup(BackupType.FULL)
        assert backup['status'] == 'completed'
        
        # Create rollback snapshot
        rollback_manager = RollbackManager(snapshots_dir=".mayskull/test_integration_snapshots")
        snapshot = rollback_manager.create_snapshot("1.0.0", "Integration test snapshot")
        assert snapshot is not None
    
    def test_multi_region_with_routing(self):
        """Test multi-region deployment with routing"""
        from mayskull.deployment.multi_region import get_region_manager, RegionEndpoint, Region, HealthStatus
        from mayskull.routing.advanced_strategies import get_router
        
        # Setup regions
        manager = get_region_manager()
        manager.register_region(RegionEndpoint(
            region=Region.US_EAST_1,
            endpoint_url="https://us-east.mayskull.ai",
            latency_ms=50,
            health_status=HealthStatus.HEALTHY
        ))
        manager.register_region(RegionEndpoint(
            region=Region.EU_WEST_1,
            endpoint_url="https://eu-west.mayskull.ai",
            latency_ms=150,
            health_status=HealthStatus.HEALTHY
        ))
        
        # Select region (should prefer US for lower latency)
        selected = manager.select_region(prefer_latency=True)
        assert selected == Region.US_EAST_1


class TestComplianceIntegration:
    """Integration tests for compliance and governance"""
    
    def test_compliance_with_retention(self):
        """Test compliance verification with retention policies"""
        from mayskull.compliance.verifier import ComplianceVerifier, ComplianceFramework
        from mayskull.governance.retention_policy import DataRetentionEngine, DataCategory
        
        # Verify GDPR compliance
        verifier = ComplianceVerifier()
        gdpr_result = verifier.verify_gdpr_requirements()
        assert gdpr_result['framework'] == ComplianceFramework.GDPR
        
        # Check retention policies
        retention_engine = DataRetentionEngine()
        user_data_policy = retention_engine.get_policy("USER_DATA_RETENTION")
        assert user_data_policy is not None
        assert user_data_policy.category == DataCategory.USER_DATA
    
    def test_audit_trail_with_compliance(self):
        """Test audit trail integration with compliance"""
        from mayskull.compliance.verifier import ComplianceVerifier
        
        verifier = ComplianceVerifier()
        
        # Generate compliance report
        report = verifier.generate_compliance_report()
        assert 'generated_at' in report
        assert 'frameworks' in report
        assert 'overall_summary' in report


class TestCacheRoutingPipeline:
    """Test complete cache → routing → inference pipeline"""
    
    def test_full_pipeline(self):
        """Test end-to-end request pipeline"""
        from mayskull.caching.advanced_cache import get_cache
        from mayskull.routing.advanced_strategies import get_router, ModelEndpoint
        from mayskull.observability.tracing import get_tracer
        
        cache = get_cache()
        router = get_router()
        tracer = get_tracer()
        
        # Setup router
        router.register_endpoint(ModelEndpoint(
            model_id="test-model",
            provider="test",
            cost_per_1k_tokens=0.01,
            avg_latency_ms=100,
            quality_score=0.9
        ))
        
        with tracer.span("full_pipeline_test"):
            # Check cache
            prompt = "integration test prompt"
            cached = cache.get(prompt)
            
            if not cached:
                # Route request
                model_id = router.select_model(prompt)
                assert model_id == "test-model"
                
                # Simulate inference
                result = f"Response from {model_id}"
                
                # Cache result
                cache.set(prompt, result)
                cached = result
            
            assert cached is not None


class TestPerformanceMonitoring:
    """Test performance monitoring integration"""
    
    def test_profiling_with_monitoring(self):
        """Test profiler with system monitor"""
        from mayskull.performance.profiler import get_profiler, SystemMonitor
        
        profiler = get_profiler()
        monitor = SystemMonitor()
        
        # Take baseline sample
        baseline = monitor.sample()
        assert 'cpu_percent' in baseline
        assert 'memory_mb' in baseline
        
        # Profile operation
        with profiler.profile("monitored_operation"):
            # Simulate work
            data = [i ** 2 for i in range(10000)]
        
        # Take post-operation sample
        post_sample = monitor.sample()
        
        # Verify monitoring
        stats = monitor.get_stats()
        assert stats['sample_count'] >= 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
