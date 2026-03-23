"""
GovernanceCore - Request Lineage Tracking
========================================

Tracks complete request lifecycle and provenance.
"""

import asyncio
from datetime import datetime
from typing import Any, Dict, List, Optional

from .schemas import LineageType, LineageNode
from .lineage import LineageTracker


class RequestLineage:
    """
    Request lineage tracking.
    
    Tracks:
    - Request origin
    - Request transformations
    - Request routing
    - Request processing stages
    - Request completion
    """
    
    def __init__(self, lineage_tracker: Optional[LineageTracker] = None):
        """Initialize request lineage tracker."""
        self.tracker = lineage_tracker or LineageTracker()
        self._lock = asyncio.Lock()
    
    async def track_request_received(
        self,
        request_id: str,
        source: str,
        endpoint: str,
        method: str = "POST",
        headers: Optional[Dict[str, str]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> LineageNode:
        """
        Track request reception.
        
        Args:
            request_id: Request identifier
            source: Request source (IP, user, service)
            endpoint: API endpoint
            method: HTTP method
            headers: Request headers
            metadata: Additional metadata
            
        Returns:
            Lineage node
        """
        async with self._lock:
            return await self.tracker.create_node(
                lineage_type=LineageType.REQUEST,
                entity_type="request_received",
                entity_id=request_id,
                metadata={
                    "source": source,
                    "endpoint": endpoint,
                    "method": method,
                    "headers": headers or {},
                    **(metadata or {})
                },
                source="api_gateway",
                operation="receive_request",
                operator="system"
            )
    
    async def track_request_validated(
        self,
        request_id: str,
        validation_result: Dict[str, Any],
        parent_node_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> LineageNode:
        """Track request validation."""
        async with self._lock:
            node = await self.tracker.create_node(
                lineage_type=LineageType.REQUEST,
                entity_type="request_validated",
                entity_id=request_id,
                metadata={
                    "validation_result": validation_result,
                    **(metadata or {})
                },
                parent_nodes=[parent_node_id],
                source="validation_service",
                operation="validate_request",
                operator="system"
            )
            
            await self.tracker.link_nodes(parent_node_id, node.node_id)
            return node
    
    async def track_request_routed(
        self,
        request_id: str,
        target: str,
        routing_decision: Dict[str, Any],
        parent_node_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> LineageNode:
        """Track request routing."""
        async with self._lock:
            node = await self.tracker.create_node(
                lineage_type=LineageType.REQUEST,
                entity_type="request_routed",
                entity_id=request_id,
                metadata={
                    "target": target,
                    "routing_decision": routing_decision,
                    **(metadata or {})
                },
                parent_nodes=[parent_node_id],
                source="router",
                operation="route_request",
                operator="cognitive_router"
            )
            
            await self.tracker.link_nodes(parent_node_id, node.node_id)
            return node
    
    async def track_request_processed(
        self,
        request_id: str,
        processor: str,
        processing_result: Dict[str, Any],
        parent_node_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> LineageNode:
        """Track request processing."""
        async with self._lock:
            node = await self.tracker.create_node(
                lineage_type=LineageType.REQUEST,
                entity_type="request_processed",
                entity_id=request_id,
                metadata={
                    "processor": processor,
                    "processing_result": processing_result,
                    **(metadata or {})
                },
                parent_nodes=[parent_node_id],
                source=processor,
                operation="process_request",
                operator=processor
            )
            
            await self.tracker.link_nodes(parent_node_id, node.node_id)
            return node
    
    async def track_request_completed(
        self,
        request_id: str,
        status: str,
        duration_ms: float,
        parent_node_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> LineageNode:
        """Track request completion."""
        async with self._lock:
            node = await self.tracker.create_node(
                lineage_type=LineageType.REQUEST,
                entity_type="request_completed",
                entity_id=request_id,
                metadata={
                    "status": status,
                    "duration_ms": duration_ms,
                    **(metadata or {})
                },
                parent_nodes=[parent_node_id],
                source="api_gateway",
                operation="complete_request",
                operator="system"
            )
            
            await self.tracker.link_nodes(parent_node_id, node.node_id)
            return node
    
    async def get_request_lineage(
        self,
        request_id: str
    ) -> Dict[str, Any]:
        """
        Get complete request lineage.
        
        Args:
            request_id: Request identifier
            
        Returns:
            Request lineage graph and timeline
        """
        graph = await self.tracker.get_lineage(
            request_id,
            lineage_type=LineageType.REQUEST
        )
        
        # Build timeline
        timeline = sorted(
            graph.nodes.values(),
            key=lambda n: n.timestamp
        )
        
        return {
            "request_id": request_id,
            "graph": graph,
            "timeline": [
                {
                    "timestamp": node.timestamp.isoformat(),
                    "entity_type": node.entity_type,
                    "source": node.source,
                    "operation": node.operation,
                    "metadata": node.metadata
                }
                for node in timeline
            ],
            "total_stages": len(timeline),
            "duration_ms": (
                (timeline[-1].timestamp - timeline[0].timestamp).total_seconds() * 1000
                if timeline else 0
            )
        }
