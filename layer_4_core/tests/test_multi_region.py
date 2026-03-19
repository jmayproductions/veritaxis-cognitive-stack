"""
Tests for multi-region deployment
"""

import pytest
from mayskull.deployment.multi_region import (
    MultiRegionManager,
    RegionEndpoint,
    Region,
    HealthStatus,
    get_region_manager
)


class TestMultiRegionManager:
    """Test multi-region deployment manager"""
    
    def setup_method(self):
        """Setup test manager with regions"""
        self.manager = MultiRegionManager()
        
        # Register test regions
        self.manager.register_region(RegionEndpoint(
            region=Region.US_EAST_1,
            endpoint_url="https://us-east.test.ai",
            latency_ms=50,
            health_status=HealthStatus.HEALTHY
        ))
        
        self.manager.register_region(RegionEndpoint(
            region=Region.US_WEST_2,
            endpoint_url="https://us-west.test.ai",
            latency_ms=80,
            health_status=HealthStatus.HEALTHY
        ))
        
        self.manager.register_region(RegionEndpoint(
            region=Region.EU_WEST_1,
            endpoint_url="https://eu-west.test.ai",
            latency_ms=150,
            health_status=HealthStatus.HEALTHY
        ))
    
    def test_register_region(self):
        """Test registering a region"""
        manager = MultiRegionManager()
        
        manager.register_region(RegionEndpoint(
            region=Region.AP_SOUTHEAST_1,
            endpoint_url="https://ap-southeast.test.ai",
            latency_ms=200
        ))
        
        assert Region.AP_SOUTHEAST_1 in manager.regions
        endpoint = manager.regions[Region.AP_SOUTHEAST_1]
        assert endpoint.endpoint_url == "https://ap-southeast.test.ai"
    
    def test_select_closest_region(self):
        """Test selecting closest region by latency"""
        selected = self.manager.select_region(prefer_latency=True)
        
        # Should select US-EAST-1 (lowest latency)
        assert selected == Region.US_EAST_1
    
    def test_get_endpoint(self):
        """Test getting region endpoint"""
        endpoint = self.manager.regions[Region.US_EAST_1]
        
        assert endpoint is not None
        assert endpoint.endpoint_url == "https://us-east.test.ai"
        assert endpoint.latency_ms == 50
    
    def test_failover_to_healthy_region(self):
        """Test failover when primary region is unhealthy"""
        # Mark US-EAST-1 as unhealthy
        self.manager.regions[Region.US_EAST_1].health_status = HealthStatus.UNHEALTHY
        
        # Select region
        selected = self.manager.select_region(prefer_latency=True)
        
        # Should failover to next healthy region
        assert selected == Region.US_WEST_2
    
    def test_health_check(self):
        """Test health check functionality"""
        # All regions should be healthy initially
        health = self.manager.health_check(Region.US_EAST_1)
        assert health == HealthStatus.HEALTHY
    
    def test_get_healthy_regions(self):
        """Test getting list of healthy regions"""
        healthy = [r for r, ep in self.manager.regions.items() if ep.is_available]
        
        assert len(healthy) == 3
        assert Region.US_EAST_1 in healthy
        assert Region.US_WEST_2 in healthy
        assert Region.EU_WEST_1 in healthy
    
    def test_update_latency(self):
        """Test updating region latency"""
        self.manager.regions[Region.US_EAST_1].latency_ms = 75
        
        endpoint = self.manager.regions[Region.US_EAST_1]
        assert endpoint.latency_ms == 75
    
    def test_no_healthy_regions(self):
        """Test behavior when no regions are healthy"""
        # Mark all regions unhealthy
        for region in self.manager.regions.values():
            region.health_status = HealthStatus.UNHEALTHY
        
        # Should return primary region as fallback
        selected = self.manager.select_region()
        assert selected == self.manager.primary_region
    
    def test_global_manager(self):
        """Test global manager instance"""
        manager1 = get_region_manager()
        manager2 = get_region_manager()
        
        assert manager1 is manager2


class TestRegionEndpoint:
    """Test RegionEndpoint dataclass"""
    
    def test_endpoint_creation(self):
        """Test creating a region endpoint"""
        endpoint = RegionEndpoint(
            region=Region.US_EAST_1,
            endpoint_url="https://test.ai",
            latency_ms=100,
            health_status=HealthStatus.HEALTHY
        )
        
        assert endpoint.region == Region.US_EAST_1
        assert endpoint.endpoint_url == "https://test.ai"
        assert endpoint.latency_ms == 100
        assert endpoint.health_status == HealthStatus.HEALTHY


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
