"""
MaySkull Deployment - Multi-Region Support
Geographic distribution, failover, and latency-based routing.
"""

import time
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class Region(str, Enum):
    """Supported regions"""
    US_EAST_1 = "us-east-1"
    US_WEST_2 = "us-west-2"
    EU_WEST_1 = "eu-west-1"
    EU_CENTRAL_1 = "eu-central-1"
    AP_SOUTHEAST_1 = "ap-southeast-1"
    AP_NORTHEAST_1 = "ap-northeast-1"


class HealthStatus(str, Enum):
    """Region health status"""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


@dataclass
class RegionEndpoint:
    """Regional deployment endpoint"""
    region: Region
    endpoint_url: str
    latency_ms: float = 0.0
    health_status: HealthStatus = HealthStatus.HEALTHY
    active_connections: int = 0
    max_connections: int = 1000
    last_health_check: Optional[float] = None
    
    @property
    def is_available(self) -> bool:
        """Check if region is available"""
        return self.health_status in [HealthStatus.HEALTHY, HealthStatus.DEGRADED]
    
    @property
    def load_percentage(self) -> float:
        """Current load percentage"""
        return (self.active_connections / self.max_connections * 100) if self.max_connections > 0 else 0


class MultiRegionManager:
    """
    Multi-region deployment manager.
    
    Features:
    - Geographic distribution
    - Automatic failover
    - Latency-based routing
    - Health checking
    - Region affinity
    - Cross-region replication
    """
    
    def __init__(self, primary_region: Region = Region.US_EAST_1):
        self.primary_region = primary_region
        self.regions: Dict[Region, RegionEndpoint] = {}
        self.region_preferences: Dict[str, List[Region]] = {}
        self.health_check_interval = 30.0  # seconds
    
    def register_region(self, endpoint: RegionEndpoint):
        """Register a regional endpoint"""
        self.regions[endpoint.region] = endpoint
        logger.info(f"Registered region: {endpoint.region} at {endpoint.endpoint_url}")
    
    def select_region(
        self,
        user_location: Optional[str] = None,
        prefer_latency: bool = True
    ) -> Region:
        """
        Select best region for request.
        
        Args:
            user_location: User's geographic location (country code or region)
            prefer_latency: Prioritize low latency over load balancing
        
        Returns:
            Selected region
        """
        available = [
            ep for ep in self.regions.values()
            if ep.is_available and ep.load_percentage < 90
        ]
        
        if not available:
            # All overloaded or unhealthy - use primary
            logger.warning("All regions overloaded, using primary")
            return self.primary_region
        
        # User location-based routing
        if user_location and user_location in self.region_preferences:
            preferred_regions = self.region_preferences[user_location]
            for region in preferred_regions:
                if region in [ep.region for ep in available]:
                    logger.debug(f"Selected region {region} based on user location {user_location}")
                    return region
        
        # Latency-based routing
        if prefer_latency:
            available.sort(key=lambda e: e.latency_ms)
            selected = available[0]
            logger.debug(f"Selected region {selected.region} based on latency ({selected.latency_ms:.0f}ms)")
            return selected.region
        
        # Load-based routing
        available.sort(key=lambda e: e.load_percentage)
        selected = available[0]
        logger.debug(f"Selected region {selected.region} based on load ({selected.load_percentage:.1f}%)")
        return selected.region
    
    def set_region_preference(self, location: str, regions: List[Region]):
        """Set preferred regions for a location"""
        self.region_preferences[location] = regions
        logger.info(f"Set region preference for {location}: {[r.value for r in regions]}")
    
    def health_check(self, region: Region) -> HealthStatus:
        """
        Perform health check on region.
        
        In production, this would:
        - Ping the endpoint
        - Check response time
        - Verify service availability
        """
        if region not in self.regions:
            return HealthStatus.UNHEALTHY
        
        endpoint = self.regions[region]
        
        try:
            # Simulate health check
            # In production: actual HTTP health check
            start = time.time()
            # response = requests.get(f"{endpoint.endpoint_url}/health", timeout=5)
            elapsed = time.time() - start
            
            # Update latency
            endpoint.latency_ms = elapsed * 1000
            endpoint.last_health_check = time.time()
            
            # Determine status based on latency and load
            if endpoint.latency_ms > 5000 or endpoint.load_percentage > 95:
                endpoint.health_status = HealthStatus.UNHEALTHY
            elif endpoint.latency_ms > 1000 or endpoint.load_percentage > 80:
                endpoint.health_status = HealthStatus.DEGRADED
            else:
                endpoint.health_status = HealthStatus.HEALTHY
            
            logger.debug(f"Health check {region}: {endpoint.health_status}")
            return endpoint.health_status
            
        except Exception as e:
            logger.error(f"Health check failed for {region}: {e}")
            endpoint.health_status = HealthStatus.UNHEALTHY
            return HealthStatus.UNHEALTHY
    
    def health_check_all(self):
        """Perform health checks on all regions"""
        for region in self.regions.keys():
            self.health_check(region)
    
    def failover(self, failed_region: Region) -> Region:
        """
        Failover to another region.
        
        Args:
            failed_region: Region that has failed
        
        Returns:
            Failover target region
        """
        logger.warning(f"Initiating failover from {failed_region}")
        
        # Mark region as unhealthy
        if failed_region in self.regions:
            self.regions[failed_region].health_status = HealthStatus.UNHEALTHY
        
        # Find healthy region with capacity
        available = [
            ep for ep in self.regions.values()
            if ep.region != failed_region and ep.is_available and ep.load_percentage < 80
        ]
        
        if not available:
            logger.error("No healthy regions available for failover")
            return self.primary_region
        
        # Prefer primary region if available
        if self.primary_region in [ep.region for ep in available]:
            logger.info(f"Failover to primary region: {self.primary_region}")
            return self.primary_region
        
        # Otherwise select lowest load
        available.sort(key=lambda e: e.load_percentage)
        target = available[0]
        
        logger.info(f"Failover to region: {target.region} (load={target.load_percentage:.1f}%)")
        return target.region
    
    def replicate_data(self, source_region: Region, target_regions: List[Region]):
        """
        Replicate data across regions.
        
        In production:
        - Sync database state
        - Replicate model artifacts
        - Update cache
        """
        logger.info(f"Replicating data from {source_region} to {len(target_regions)} regions")
        
        # Placeholder for actual replication
        for target in target_regions:
            if target in self.regions:
                logger.debug(f"Replication: {source_region} -> {target}")
                # Actual replication logic here
    
    def get_region_stats(self) -> Dict[str, Any]:
        """Get multi-region statistics"""
        return {
            'primary_region': self.primary_region,
            'total_regions': len(self.regions),
            'healthy_regions': sum(1 for ep in self.regions.values() if ep.health_status == HealthStatus.HEALTHY),
            'regions': {
                region: {
                    'status': ep.health_status,
                    'latency_ms': ep.latency_ms,
                    'load': ep.load_percentage,
                    'connections': ep.active_connections
                }
                for region, ep in self.regions.items()
            }
        }
    
    def update_connection_count(self, region: Region, count: int):
        """Update active connection count for region"""
        if region in self.regions:
            self.regions[region].active_connections = count


# Global manager instance
_global_manager: Optional[MultiRegionManager] = None


def get_region_manager(primary_region: Region = Region.US_EAST_1) -> MultiRegionManager:
    """Get or create global region manager"""
    global _global_manager
    if _global_manager is None:
        _global_manager = MultiRegionManager(primary_region)
    return _global_manager
