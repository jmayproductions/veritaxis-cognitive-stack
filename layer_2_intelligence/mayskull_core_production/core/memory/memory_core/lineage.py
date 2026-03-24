"""
Memory Lineage Tracker

Tracks memory provenance, transformations, and relationships across the memory lifecycle.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any
from collections import defaultdict
import hashlib
import logging

from .schemas import (
    MemoryLineage,
    MemoryEntry,
)


class MemoryLineageTracker:
    """
    Memory lineage and provenance tracking.
    
    Features:
    - Creation tracking
    - Transformation tracking
    - Consolidation tracking
    - Relationship mapping
    - Provenance verification
    - Lineage queries
    - Graph traversal
    
    Tracked Operations:
    - created: Memory creation
    - updated: Content updates
    - accessed: Access events
    - consolidated: Consolidation between types
    - merged: Duplicate merging
    - split: Memory splitting
    - derived: Derived memories
    - deleted: Soft deletion
    
    Integration:
    - All memory operations generate lineage events
    - Consolidation engine tracks consolidation paths
    - Supports forensic analysis
    - Enables memory debugging
    """
    
    def __init__(
        self,
        enable_checksums: bool = True,
        max_lineage_depth: int = 100,
    ):
        """
        Initialize lineage tracker.
        
        Args:
            enable_checksums: Enable content checksums
            max_lineage_depth: Maximum lineage depth for queries
        """
        self._enable_checksums = enable_checksums
        self._max_depth = max_lineage_depth
        
        # Lineage storage: memory_id -> List[MemoryLineage]
        self._lineage: Dict[str, List[MemoryLineage]] = defaultdict(list)
        
        # Relationship graph: memory_id -> Set[related_memory_ids]
        self._relationships: Dict[str, set] = defaultdict(set)
        
        # Locks
        self._lock = asyncio.Lock()
        
        # Statistics
        self._stats = {
            "total_events": 0,
            "by_operation": defaultdict(int),
        }
        
        self._logger = logging.getLogger(__name__)
    
    async def track_event(
        self,
        memory_id: str,
        operation: str,
        actor: str = "system",
        source_ids: Optional[List[str]] = None,
        target_ids: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        content_snapshot: Optional[Dict[str, Any]] = None,
    ) -> MemoryLineage:
        """
        Track a lineage event.
        
        Args:
            memory_id: Memory identifier
            operation: Operation type
            actor: Who/what performed the operation
            source_ids: Source memory IDs
            target_ids: Target memory IDs
            metadata: Additional metadata
            content_snapshot: Optional content snapshot
            
        Returns:
            Lineage record
        """
        # Compute checksum if enabled
        checksum = None
        if self._enable_checksums and content_snapshot:
            checksum = self._compute_checksum(content_snapshot)
        
        # Create lineage record
        lineage = MemoryLineage(
            memory_id=memory_id,
            operation=operation,
            actor=actor,
            source_ids=source_ids or [],
            target_ids=target_ids or [],
            metadata=metadata or {},
            checksum=checksum,
        )
        
        async with self._lock:
            # Store lineage
            self._lineage[memory_id].append(lineage)
            
            # Update relationships
            for source_id in lineage.source_ids:
                self._relationships[memory_id].add(source_id)
                self._relationships[source_id].add(memory_id)
            
            for target_id in lineage.target_ids:
                self._relationships[memory_id].add(target_id)
                self._relationships[target_id].add(memory_id)
            
            # Update stats
            self._stats["total_events"] += 1
            self._stats["by_operation"][operation] += 1
        
        self._logger.debug(f"Tracked lineage event: {memory_id} - {operation}")
        
        return lineage
    
    async def get_lineage(
        self,
        memory_id: str,
        operations: Optional[List[str]] = None,
    ) -> List[MemoryLineage]:
        """
        Get lineage history for a memory.
        
        Args:
            memory_id: Memory identifier
            operations: Optional filter by operations
            
        Returns:
            List of lineage records
        """
        async with self._lock:
            lineage = self._lineage.get(memory_id, [])
            
            if operations:
                lineage = [l for l in lineage if l.operation in operations]
            
            return lineage
    
    async def get_provenance_chain(
        self,
        memory_id: str,
        max_depth: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Get complete provenance chain for a memory.
        
        Args:
            memory_id: Memory identifier
            max_depth: Maximum depth to traverse
            
        Returns:
            Provenance chain as graph
        """
        max_depth = max_depth or self._max_depth
        
        visited = set()
        chain = []
        
        await self._traverse_lineage(memory_id, chain, visited, 0, max_depth)
        
        return {
            "root_memory_id": memory_id,
            "chain_length": len(chain),
            "lineage": chain,
        }
    
    async def _traverse_lineage(
        self,
        memory_id: str,
        chain: List[Dict[str, Any]],
        visited: set,
        depth: int,
        max_depth: int,
    ) -> None:
        """Recursively traverse lineage."""
        if depth >= max_depth or memory_id in visited:
            return
        
        visited.add(memory_id)
        
        lineage = self._lineage.get(memory_id, [])
        
        for record in lineage:
            chain.append({
                "memory_id": memory_id,
                "operation": record.operation,
                "timestamp": record.timestamp.isoformat(),
                "actor": record.actor,
                "source_ids": record.source_ids,
                "target_ids": record.target_ids,
                "depth": depth,
            })
            
            # Traverse sources
            for source_id in record.source_ids:
                await self._traverse_lineage(source_id, chain, visited, depth + 1, max_depth)
    
    async def verify_integrity(
        self,
        memory_id: str,
        current_content: Dict[str, Any],
    ) -> bool:
        """
        Verify memory integrity using checksums.
        
        Args:
            memory_id: Memory identifier
            current_content: Current memory content
            
        Returns:
            True if integrity verified
        """
        if not self._enable_checksums:
            return True
        
        async with self._lock:
            lineage = self._lineage.get(memory_id, [])
            
            if not lineage:
                return True
            
            # Get last checksum
            last_record = lineage[-1]
            
            if not last_record.checksum:
                return True
            
            # Compute current checksum
            current_checksum = self._compute_checksum(current_content)
            
            # Compare
            return current_checksum == last_record.checksum
    
    def _compute_checksum(self, content: Dict[str, Any]) -> str:
        """Compute SHA-256 checksum of content."""
        content_str = str(sorted(content.items()))
        return hashlib.sha256(content_str.encode()).hexdigest()[:16]
    
    async def get_related_memories(
        self,
        memory_id: str,
        max_distance: int = 1,
    ) -> List[str]:
        """
        Get related memories within distance.
        
        Args:
            memory_id: Memory identifier
            max_distance: Maximum relationship distance
            
        Returns:
            List of related memory IDs
        """
        async with self._lock:
            if max_distance == 1:
                return list(self._relationships.get(memory_id, set()))
            
            # BFS for multi-hop relationships
            visited = set()
            queue = [(memory_id, 0)]
            related = []
            
            while queue:
                current_id, distance = queue.pop(0)
                
                if current_id in visited or distance > max_distance:
                    continue
                
                visited.add(current_id)
                
                if distance > 0:
                    related.append(current_id)
                
                # Add neighbors
                for neighbor_id in self._relationships.get(current_id, set()):
                    if neighbor_id not in visited:
                        queue.append((neighbor_id, distance + 1))
            
            return related
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get lineage tracker statistics."""
        async with self._lock:
            return {
                **self._stats,
                "total_memories_tracked": len(self._lineage),
                "total_relationships": sum(len(v) for v in self._relationships.values()) // 2,
            }
