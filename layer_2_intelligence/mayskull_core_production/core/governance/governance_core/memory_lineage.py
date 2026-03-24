"""
Memory Lineage Tracking

Tracks complete memory lifecycle:
- Memory storage operations
- Memory retrieval and query operations
- Memory updates and modifications
- Memory decay and cleanup
- Memory routing decisions

Integration: MemoryCore
"""

from datetime import datetime
from typing import Dict, Any, Optional, List
import asyncio

from .lineage import LineageTracker
from .schemas import LineageType, LineageNode


class MemoryLineage:
    """
    Memory operations lineage tracking.
    
    Tracks the complete journey of memory operations from storage
    through retrieval, updates, and decay.
    
    Lineage stages:
    1. memory_stored - Memory content stored
    2. memory_retrieved - Memory content retrieved
    3. memory_queried - Memory search/query operation
    4. memory_updated - Memory content updated
    5. memory_decayed - Memory content decayed/expired
    6. memory_routed - Memory routing decision
    
    Integration with MemoryCore:
    - Tracks all 8 memory types (episodic, semantic, working, procedural, etc.)
    - Records memory routing decisions (MemoryRouter)
    - Captures memory decay operations
    - Tracks context assembly from memory
    """
    
    def __init__(self, max_depth: int = 50):
        """
        Initialize memory lineage tracker.
        
        Args:
            max_depth: Maximum depth for lineage graph traversal
        """
        self._tracker = LineageTracker(
            max_depth=max_depth,
            enable_checksums=True
        )
        self._lock = asyncio.Lock()
    
    async def track_memory_stored(
        self,
        memory_id: str,
        memory_type: str,
        content_hash: str,
        content_length: int,
        storage_location: str,
        metadata: Optional[Dict[str, Any]] = None,
        ttl_seconds: Optional[int] = None,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track memory storage event.
        
        Args:
            memory_id: Unique memory ID
            memory_type: Type of memory (episodic, semantic, working, etc.)
            content_hash: Hash of stored content (for integrity)
            content_length: Length of content in characters/tokens
            storage_location: Storage backend (e.g., "redis", "postgres")
            metadata: Additional storage metadata
            ttl_seconds: Time-to-live in seconds
            parent_node_id: Optional parent node ID
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            node_metadata = {
                "memory_type": memory_type,
                "content_hash": content_hash,
                "content_length": content_length,
                "storage_location": storage_location,
                "ttl_seconds": ttl_seconds
            }
            
            if metadata:
                node_metadata["additional_metadata"] = metadata
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.MEMORY,
                entity_type="memory_stored",
                entity_id=memory_id,
                metadata=node_metadata,
                source="memory_core",
                operation="store_memory"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def track_memory_retrieved(
        self,
        memory_id: str,
        memory_type: str,
        retrieval_method: str,
        retrieval_time_ms: float,
        content_hash: str,
        access_count: Optional[int] = None,
        relevance_score: Optional[float] = None,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track memory retrieval event.
        
        Args:
            memory_id: Unique memory ID
            memory_type: Type of memory
            retrieval_method: Method used for retrieval (e.g., "direct", "search", "semantic")
            retrieval_time_ms: Retrieval time in milliseconds
            content_hash: Hash of retrieved content (for verification)
            access_count: Number of times this memory has been accessed
            relevance_score: Relevance score for this retrieval
            parent_node_id: Optional parent node ID
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "memory_type": memory_type,
                "retrieval_method": retrieval_method,
                "retrieval_time_ms": retrieval_time_ms,
                "content_hash": content_hash,
                "access_count": access_count,
                "relevance_score": relevance_score
            }
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.MEMORY,
                entity_type="memory_retrieved",
                entity_id=memory_id,
                metadata=metadata,
                source="memory_core",
                operation="retrieve_memory"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def track_memory_queried(
        self,
        query_id: str,
        query: str,
        memory_types: List[str],
        results_count: int,
        query_time_ms: float,
        search_method: str,
        filters: Optional[Dict[str, Any]] = None,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track memory query/search event.
        
        Args:
            query_id: Unique query ID
            query: Query string
            memory_types: Types of memory searched
            results_count: Number of results returned
            query_time_ms: Query time in milliseconds
            search_method: Search method (e.g., "semantic", "keyword", "hybrid")
            filters: Query filters applied
            parent_node_id: Optional parent node ID
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "query": query,
                "memory_types": memory_types,
                "results_count": results_count,
                "query_time_ms": query_time_ms,
                "search_method": search_method
            }
            
            if filters:
                metadata["filters"] = filters
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.MEMORY,
                entity_type="memory_queried",
                entity_id=query_id,
                metadata=metadata,
                source="memory_core",
                operation="query_memory"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def track_memory_updated(
        self,
        memory_id: str,
        memory_type: str,
        update_type: str,
        old_content_hash: str,
        new_content_hash: str,
        update_reason: Optional[str] = None,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track memory update event.
        
        Args:
            memory_id: Unique memory ID
            memory_type: Type of memory
            update_type: Type of update (e.g., "content", "metadata", "strengthen", "weaken")
            old_content_hash: Hash of old content
            new_content_hash: Hash of new content
            update_reason: Reason for update
            parent_node_id: Optional parent node ID
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "memory_type": memory_type,
                "update_type": update_type,
                "old_content_hash": old_content_hash,
                "new_content_hash": new_content_hash,
                "update_reason": update_reason
            }
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.MEMORY,
                entity_type="memory_updated",
                entity_id=memory_id,
                metadata=metadata,
                source="memory_core",
                operation="update_memory"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def track_memory_decayed(
        self,
        memory_id: str,
        memory_type: str,
        decay_reason: str,
        decay_method: str,
        final_strength: Optional[float] = None,
        deleted: bool = False,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track memory decay event.
        
        Args:
            memory_id: Unique memory ID
            memory_type: Type of memory
            decay_reason: Reason for decay (e.g., "ttl_expired", "low_relevance", "manual")
            decay_method: Decay method (e.g., "exponential", "linear", "immediate")
            final_strength: Final memory strength (0.0-1.0)
            deleted: Whether memory was deleted (vs. just weakened)
            parent_node_id: Optional parent node ID
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "memory_type": memory_type,
                "decay_reason": decay_reason,
                "decay_method": decay_method,
                "final_strength": final_strength,
                "deleted": deleted
            }
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.MEMORY,
                entity_type="memory_decayed",
                entity_id=memory_id,
                metadata=metadata,
                source="memory_core",
                operation="decay_memory"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def track_memory_routed(
        self,
        routing_id: str,
        request_type: str,
        memory_types_evaluated: List[str],
        selected_memory_type: str,
        routing_reason: str,
        routing_confidence: float,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track memory routing decision (MemoryRouter).
        
        Args:
            routing_id: Unique routing decision ID
            request_type: Type of request (e.g., "store", "retrieve", "query")
            memory_types_evaluated: Memory types evaluated for routing
            selected_memory_type: Selected memory type
            routing_reason: Reason for routing decision
            routing_confidence: Confidence in routing decision (0.0-1.0)
            parent_node_id: Optional parent node ID
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "request_type": request_type,
                "memory_types_evaluated": memory_types_evaluated,
                "selected_memory_type": selected_memory_type,
                "routing_reason": routing_reason,
                "routing_confidence": routing_confidence
            }
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.MEMORY,
                entity_type="memory_routed",
                entity_id=routing_id,
                metadata=metadata,
                source="memory_router",
                operation="route_memory_request"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def get_memory_lineage(
        self,
        memory_id: str
    ) -> Dict[str, Any]:
        """
        Get complete lineage for a memory.
        
        Args:
            memory_id: Memory ID
            
        Returns:
            Dictionary with:
            - graph: Complete lineage graph
            - timeline: Chronological list of operations
            - memory_type: Type of memory
            - operation_counts: Counts of each operation type
            - total_access_count: Total number of accesses
        """
        async with self._lock:
            graph = await self._tracker.get_lineage(memory_id)
            
            # Build timeline and statistics
            timeline = []
            memory_type = None
            operation_counts = {}
            total_access_count = 0
            
            if graph and graph.nodes:
                # Sort nodes by timestamp
                sorted_nodes = sorted(
                    graph.nodes.values(),
                    key=lambda n: n.timestamp
                )
                
                for node in sorted_nodes:
                    timeline.append({
                        "operation": node.entity_type,
                        "timestamp": node.timestamp.isoformat(),
                        "metadata": node.metadata
                    })
                    
                    # Extract memory type
                    if not memory_type and "memory_type" in node.metadata:
                        memory_type = node.metadata["memory_type"]
                    
                    # Count operations
                    op_type = node.entity_type
                    operation_counts[op_type] = operation_counts.get(op_type, 0) + 1
                    
                    # Count accesses
                    if node.entity_type == "memory_retrieved":
                        total_access_count += 1
            
            return {
                "graph": graph,
                "timeline": timeline,
                "memory_type": memory_type,
                "operation_counts": operation_counts,
                "total_access_count": total_access_count
            }
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get memory lineage statistics.
        
        Returns:
            Dictionary with lineage statistics
        """
        return self._tracker.get_statistics()
