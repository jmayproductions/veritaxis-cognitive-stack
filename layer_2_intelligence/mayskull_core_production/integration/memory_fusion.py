"""
MaySkull Memory Fusion v1.0.0

Single memory topology with unified visibility,
permissions, and cross-module memory access.
"""

from datetime import datetime
from typing import Dict, List, Optional, Any, Set, Tuple
from uuid import UUID, uuid4
from dataclasses import dataclass, field
import threading
import asyncio
from collections import defaultdict

from .schemas import (
    MemoryRegion, MemoryTopology, FusionState, FusionResult,
    NodeType, GraphNode
)


class MemoryFusionEngine:
    """
    MaySkull Memory Fusion Engine
    
    Provides:
    - Single memory topology
    - Shared memory index
    - Cross-module memory visibility rules
    - Unified memory permissions
    - Memory graph model
    """
    
    def __init__(self):
        self.topology = MemoryTopology(
            topology_id=uuid4(),
            metadata={"created_at": datetime.utcnow().isoformat()}
        )
        self._indices: Dict[str, Dict[str, Any]] = {}
        self._cache: Dict[str, Any] = {}
        self._cache_ttl: Dict[str, datetime] = {}
        self._lock = threading.RLock()
        self._async_lock = asyncio.Lock()
        self._event_handlers: Dict[str, List] = defaultdict(list)
    
    # =========================================================================
    # REGION MANAGEMENT
    # =========================================================================
    
    def create_region(
        self,
        name: str,
        region_type: str,
        capacity_bytes: int,
        owner_namespace: str = "global",
        visibility: str = "private",
        permissions: Optional[Dict[str, List[str]]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> MemoryRegion:
        """Create a memory region"""
        with self._lock:
            region = MemoryRegion(
                region_id=uuid4(),
                name=name,
                region_type=region_type,
                capacity_bytes=capacity_bytes,
                owner_namespace=owner_namespace,
                visibility=visibility,
                permissions=permissions or {},
                metadata=metadata or {}
            )
            
            self.topology.regions[region.region_id] = region
            self.topology.region_graph[region.region_id] = set()
            
            self._emit_event("region_created", region)
            return region
    
    def get_region(self, region_id: UUID) -> Optional[MemoryRegion]:
        """Get region by ID"""
        return self.topology.regions.get(region_id)
    
    def get_region_by_name(self, name: str) -> Optional[MemoryRegion]:
        """Get region by name"""
        for region in self.topology.regions.values():
            if region.name == name:
                return region
        return None
    
    def list_regions(
        self,
        owner_namespace: Optional[str] = None,
        region_type: Optional[str] = None
    ) -> List[MemoryRegion]:
        """List regions with optional filters"""
        regions = list(self.topology.regions.values())
        
        if owner_namespace:
            regions = [r for r in regions if r.owner_namespace == owner_namespace]
        if region_type:
            regions = [r for r in regions if r.region_type == region_type]
        
        return regions
    
    def resize_region(self, region_id: UUID, new_capacity: int) -> bool:
        """Resize a memory region"""
        with self._lock:
            region = self.topology.regions.get(region_id)
            if not region:
                return False
            
            if new_capacity < region.used_bytes:
                return False  # Cannot shrink below used
            
            region.capacity_bytes = new_capacity
            self._emit_event("region_resized", region)
            return True
    
    def delete_region(self, region_id: UUID) -> bool:
        """Delete a memory region"""
        with self._lock:
            if region_id not in self.topology.regions:
                return False
            
            region = self.topology.regions[region_id]
            
            # Remove from graph
            del self.topology.region_graph[region_id]
            for linked in self.topology.region_graph.values():
                linked.discard(region_id)
            
            # Remove from index map
            for index_name, rid in list(self.topology.index_map.items()):
                if rid == region_id:
                    del self.topology.index_map[index_name]
            
            del self.topology.regions[region_id]
            self._emit_event("region_deleted", region)
            return True
    
    # =========================================================================
    # REGION LINKING
    # =========================================================================
    
    def link_regions(
        self,
        source_id: UUID,
        target_id: UUID,
        bidirectional: bool = False
    ) -> bool:
        """Link two memory regions"""
        with self._lock:
            if source_id not in self.topology.regions or target_id not in self.topology.regions:
                return False
            
            self.topology.region_graph[source_id].add(target_id)
            if bidirectional:
                self.topology.region_graph[target_id].add(source_id)
            
            return True
    
    def unlink_regions(
        self,
        source_id: UUID,
        target_id: UUID,
        bidirectional: bool = False
    ) -> bool:
        """Unlink two memory regions"""
        with self._lock:
            if source_id not in self.topology.region_graph:
                return False
            
            self.topology.region_graph[source_id].discard(target_id)
            if bidirectional and target_id in self.topology.region_graph:
                self.topology.region_graph[target_id].discard(source_id)
            
            return True
    
    def get_linked_regions(self, region_id: UUID) -> List[MemoryRegion]:
        """Get all regions linked from a region"""
        linked_ids = self.topology.region_graph.get(region_id, set())
        return [
            self.topology.regions[rid]
            for rid in linked_ids
            if rid in self.topology.regions
        ]
    
    # =========================================================================
    # MEMORY OPERATIONS
    # =========================================================================
    
    def write(
        self,
        region_id: UUID,
        key: str,
        value: Any,
        namespace: str = "default",
        ttl_seconds: Optional[int] = None
    ) -> bool:
        """Write to memory region"""
        with self._lock:
            region = self.topology.regions.get(region_id)
            if not region:
                return False
            
            if not self._check_permission(region, namespace, "write"):
                return False
            
            cache_key = f"{region_id}:{namespace}:{key}"
            self._cache[cache_key] = value
            
            if ttl_seconds:
                from datetime import timedelta
                self._cache_ttl[cache_key] = datetime.utcnow() + timedelta(seconds=ttl_seconds)
            
            # Update usage estimate
            import sys
            try:
                size = sys.getsizeof(value)
                region.used_bytes += size
            except:
                pass
            
            self._emit_event("memory_write", {"region_id": region_id, "key": key})
            return True
    
    def read(
        self,
        region_id: UUID,
        key: str,
        namespace: str = "default"
    ) -> Optional[Any]:
        """Read from memory region"""
        region = self.topology.regions.get(region_id)
        if not region:
            return None
        
        if not self._check_permission(region, namespace, "read"):
            return None
        
        cache_key = f"{region_id}:{namespace}:{key}"
        
        # Check TTL
        if cache_key in self._cache_ttl:
            if datetime.utcnow() > self._cache_ttl[cache_key]:
                del self._cache[cache_key]
                del self._cache_ttl[cache_key]
                return None
        
        return self._cache.get(cache_key)
    
    def delete(
        self,
        region_id: UUID,
        key: str,
        namespace: str = "default"
    ) -> bool:
        """Delete from memory region"""
        with self._lock:
            region = self.topology.regions.get(region_id)
            if not region:
                return False
            
            if not self._check_permission(region, namespace, "write"):
                return False
            
            cache_key = f"{region_id}:{namespace}:{key}"
            if cache_key in self._cache:
                del self._cache[cache_key]
                self._cache_ttl.pop(cache_key, None)
                return True
            
            return False
    
    def scan(
        self,
        region_id: UUID,
        pattern: str = "*",
        namespace: str = "default",
        limit: int = 100
    ) -> List[Tuple[str, Any]]:
        """Scan memory region for matching keys"""
        region = self.topology.regions.get(region_id)
        if not region:
            return []
        
        if not self._check_permission(region, namespace, "read"):
            return []
        
        import fnmatch
        prefix = f"{region_id}:{namespace}:"
        results = []
        
        for cache_key, value in self._cache.items():
            if cache_key.startswith(prefix):
                key = cache_key[len(prefix):]
                if pattern == "*" or fnmatch.fnmatch(key, pattern):
                    results.append((key, value))
                    if len(results) >= limit:
                        break
        
        return results
    
    # =========================================================================
    # ASYNC OPERATIONS
    # =========================================================================
    
    async def write_async(
        self,
        region_id: UUID,
        key: str,
        value: Any,
        namespace: str = "default",
        ttl_seconds: Optional[int] = None
    ) -> bool:
        """Async write to memory region"""
        async with self._async_lock:
            return self.write(region_id, key, value, namespace, ttl_seconds)
    
    async def read_async(
        self,
        region_id: UUID,
        key: str,
        namespace: str = "default"
    ) -> Optional[Any]:
        """Async read from memory region"""
        return self.read(region_id, key, namespace)
    
    async def batch_write_async(
        self,
        region_id: UUID,
        items: Dict[str, Any],
        namespace: str = "default"
    ) -> int:
        """Async batch write"""
        async with self._async_lock:
            count = 0
            for key, value in items.items():
                if self.write(region_id, key, value, namespace):
                    count += 1
            return count
    
    # =========================================================================
    # PERMISSIONS
    # =========================================================================
    
    def set_permission(
        self,
        region_id: UUID,
        namespace: str,
        permissions: List[str]
    ) -> bool:
        """Set permissions for a namespace on a region"""
        with self._lock:
            region = self.topology.regions.get(region_id)
            if not region:
                return False
            
            region.permissions[namespace] = permissions
            
            # Update global permission matrix
            if namespace not in self.topology.permission_matrix:
                self.topology.permission_matrix[namespace] = {}
            self.topology.permission_matrix[namespace][str(region_id)] = permissions
            
            return True
    
    def revoke_permission(
        self,
        region_id: UUID,
        namespace: str
    ) -> bool:
        """Revoke all permissions for a namespace"""
        with self._lock:
            region = self.topology.regions.get(region_id)
            if not region:
                return False
            
            region.permissions.pop(namespace, None)
            
            if namespace in self.topology.permission_matrix:
                self.topology.permission_matrix[namespace].pop(str(region_id), None)
            
            return True
    
    def _check_permission(
        self,
        region: MemoryRegion,
        namespace: str,
        operation: str
    ) -> bool:
        """Check if namespace has permission for operation"""
        if region.visibility == "public":
            return True
        
        if namespace == region.owner_namespace:
            return True
        
        perms = region.permissions.get(namespace, [])
        return operation in perms or "*" in perms
    
    def get_accessible_regions(
        self,
        namespace: str,
        operation: str = "read"
    ) -> List[MemoryRegion]:
        """Get all regions accessible to a namespace"""
        accessible = []
        for region in self.topology.regions.values():
            if self._check_permission(region, namespace, operation):
                accessible.append(region)
        return accessible
    
    # =========================================================================
    # INDEXING
    # =========================================================================
    
    def create_index(
        self,
        index_name: str,
        region_id: UUID,
        key_extractor: Optional[str] = None
    ) -> bool:
        """Create an index on a memory region"""
        with self._lock:
            region = self.topology.regions.get(region_id)
            if not region:
                return False
            
            self.topology.index_map[index_name] = region_id
            region.indices.append(index_name)
            
            self._indices[index_name] = {
                "region_id": region_id,
                "key_extractor": key_extractor,
                "entries": {}
            }
            
            return True
    
    def update_index(
        self,
        index_name: str,
        key: str,
        value: Any
    ) -> bool:
        """Update an index entry"""
        with self._lock:
            if index_name not in self._indices:
                return False
            
            self._indices[index_name]["entries"][key] = value
            return True
    
    def query_index(
        self,
        index_name: str,
        key: str
    ) -> Optional[Any]:
        """Query an index"""
        index = self._indices.get(index_name)
        if not index:
            return None
        
        return index["entries"].get(key)
    
    def delete_index(self, index_name: str) -> bool:
        """Delete an index"""
        with self._lock:
            if index_name not in self._indices:
                return False
            
            region_id = self.topology.index_map.get(index_name)
            if region_id:
                region = self.topology.regions.get(region_id)
                if region and index_name in region.indices:
                    region.indices.remove(index_name)
            
            del self._indices[index_name]
            self.topology.index_map.pop(index_name, None)
            return True
    
    # =========================================================================
    # MEMORY FUSION
    # =========================================================================
    
    def fuse_regions(
        self,
        region_ids: List[UUID],
        fused_name: str,
        preserve_data: bool = True
    ) -> FusionResult:
        """Fuse multiple memory regions into one"""
        fusion_id = uuid4()
        result = FusionResult(
            fusion_id=fusion_id,
            fusion_type="memory",
            state=FusionState.FUSING,
            source_systems=[str(rid) for rid in region_ids],
            target_system=fused_name
        )
        
        try:
            with self._lock:
                # Calculate total capacity
                total_capacity = sum(
                    self.topology.regions[rid].capacity_bytes
                    for rid in region_ids
                    if rid in self.topology.regions
                )
                
                # Create fused region
                fused_region = self.create_region(
                    name=fused_name,
                    region_type="fused",
                    capacity_bytes=total_capacity,
                    visibility="private",
                    metadata={
                        "fused": True,
                        "source_regions": [str(rid) for rid in region_ids],
                        "fusion_id": str(fusion_id)
                    }
                )
                
                if preserve_data:
                    # Copy data from source regions
                    for region_id in region_ids:
                        prefix = f"{region_id}:"
                        for cache_key, value in list(self._cache.items()):
                            if cache_key.startswith(prefix):
                                new_key = cache_key.replace(prefix, f"{fused_region.region_id}:", 1)
                                self._cache[new_key] = value
                
                # Link fused region to sources
                for region_id in region_ids:
                    self.link_regions(fused_region.region_id, region_id)
                    result.nodes_fused += 1
                
                result.state = FusionState.ACTIVE
                result.completed_at = datetime.utcnow()
                
        except Exception as e:
            result.state = FusionState.FAILED
            result.errors.append(str(e))
        
        return result
    
    # =========================================================================
    # STATISTICS
    # =========================================================================
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get memory topology statistics"""
        total_capacity = sum(r.capacity_bytes for r in self.topology.regions.values())
        total_used = sum(r.used_bytes for r in self.topology.regions.values())
        
        return {
            "topology_id": str(self.topology.topology_id),
            "total_regions": len(self.topology.regions),
            "total_capacity_bytes": total_capacity,
            "total_used_bytes": total_used,
            "utilization_percent": (total_used / total_capacity * 100) if total_capacity > 0 else 0,
            "total_indices": len(self._indices),
            "total_cached_items": len(self._cache),
            "regions_by_type": self._count_by_type(),
            "regions_by_visibility": self._count_by_visibility()
        }
    
    def _count_by_type(self) -> Dict[str, int]:
        counts: Dict[str, int] = defaultdict(int)
        for region in self.topology.regions.values():
            counts[region.region_type] += 1
        return dict(counts)
    
    def _count_by_visibility(self) -> Dict[str, int]:
        counts: Dict[str, int] = defaultdict(int)
        for region in self.topology.regions.values():
            counts[region.visibility] += 1
        return dict(counts)
    
    # =========================================================================
    # EVENTS
    # =========================================================================
    
    def on(self, event: str, handler) -> None:
        """Register event handler"""
        self._event_handlers[event].append(handler)
    
    def _emit_event(self, event: str, data: Any) -> None:
        """Emit event to handlers"""
        for handler in self._event_handlers.get(event, []):
            try:
                handler(data)
            except:
                pass
