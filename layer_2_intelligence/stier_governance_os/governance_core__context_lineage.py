"""
Context Lineage Tracking

Tracks complete context lifecycle:
- Context source collection
- Context assembly and merging
- Context enrichment and augmentation
- Context window management
- Context truncation and compression
- Token counting and optimization

Integration: Context managers, RAG systems
"""

from datetime import datetime
from typing import Dict, Any, Optional, List
import asyncio

from .lineage import LineageTracker
from .schemas import LineageType, LineageNode


class ContextLineage:
    """
    Context assembly and management lineage tracking.
    
    Tracks the complete journey of context from source collection
    through assembly, enrichment, and window management.
    
    Lineage stages:
    1. context_sources_collected - Context sources identified
    2. context_assembled - Context assembled from sources
    3. context_enriched - Context enriched with additional data
    4. context_window_managed - Context window managed (sizing)
    5. context_truncated - Context truncated to fit window
    6. context_compressed - Context compressed/optimized
    
    Integration:
    - RAG systems (retrieval augmented generation)
    - Context managers
    - Token counters
    - Window managers
    """
    
    def __init__(self, max_depth: int = 50):
        """
        Initialize context lineage tracker.
        
        Args:
            max_depth: Maximum depth for lineage graph traversal
        """
        self._tracker = LineageTracker(
            max_depth=max_depth,
            enable_checksums=True
        )
        self._lock = asyncio.Lock()
    
    async def track_context_sources_collected(
        self,
        context_id: str,
        sources: List[Dict[str, Any]],
        collection_method: str,
        source_count: int,
        collection_time_ms: float,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track context sources collection event.
        
        Args:
            context_id: Unique context ID
            sources: List of source metadata (type, id, relevance)
            collection_method: Method used to collect sources (e.g., "semantic_search", "keyword", "hybrid")
            source_count: Number of sources collected
            collection_time_ms: Collection time in milliseconds
            parent_node_id: Optional parent node ID
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "sources": sources,
                "collection_method": collection_method,
                "source_count": source_count,
                "collection_time_ms": collection_time_ms
            }
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.CONTEXT,
                entity_type="context_sources_collected",
                entity_id=context_id,
                metadata=metadata,
                source="context_manager",
                operation="collect_sources"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def track_context_assembled(
        self,
        context_id: str,
        assembly_method: str,
        total_tokens: int,
        total_characters: int,
        sections: List[Dict[str, Any]],
        assembly_time_ms: float,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track context assembly event.
        
        Args:
            context_id: Unique context ID
            assembly_method: Method used to assemble context (e.g., "concatenate", "interleave", "prioritize")
            total_tokens: Total tokens in assembled context
            total_characters: Total characters in assembled context
            sections: List of context sections (source, tokens, position)
            assembly_time_ms: Assembly time in milliseconds
            parent_node_id: Parent node ID (from context_sources_collected)
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "assembly_method": assembly_method,
                "total_tokens": total_tokens,
                "total_characters": total_characters,
                "sections": sections,
                "section_count": len(sections),
                "assembly_time_ms": assembly_time_ms
            }
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.CONTEXT,
                entity_type="context_assembled",
                entity_id=context_id,
                metadata=metadata,
                source="context_assembler",
                operation="assemble_context"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def track_context_enriched(
        self,
        context_id: str,
        enrichment_type: str,
        enrichment_sources: List[str],
        tokens_added: int,
        enrichment_time_ms: float,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track context enrichment event.
        
        Args:
            context_id: Unique context ID
            enrichment_type: Type of enrichment (e.g., "memory", "knowledge_graph", "web_search")
            enrichment_sources: Sources used for enrichment
            tokens_added: Number of tokens added through enrichment
            enrichment_time_ms: Enrichment time in milliseconds
            parent_node_id: Parent node ID (from context_assembled)
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "enrichment_type": enrichment_type,
                "enrichment_sources": enrichment_sources,
                "tokens_added": tokens_added,
                "enrichment_time_ms": enrichment_time_ms
            }
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.CONTEXT,
                entity_type="context_enriched",
                entity_id=context_id,
                metadata=metadata,
                source="context_enricher",
                operation="enrich_context"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def track_context_window_managed(
        self,
        context_id: str,
        window_size: int,
        current_tokens: int,
        max_tokens: int,
        window_strategy: str,
        fits_window: bool,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track context window management event.
        
        Args:
            context_id: Unique context ID
            window_size: Current window size in tokens
            current_tokens: Current context tokens
            max_tokens: Maximum allowed tokens
            window_strategy: Window management strategy (e.g., "sliding", "fixed", "dynamic")
            fits_window: Whether context fits in window
            parent_node_id: Parent node ID (from context_enriched or context_assembled)
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "window_size": window_size,
                "current_tokens": current_tokens,
                "max_tokens": max_tokens,
                "window_strategy": window_strategy,
                "fits_window": fits_window,
                "overflow_tokens": max(0, current_tokens - max_tokens)
            }
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.CONTEXT,
                entity_type="context_window_managed",
                entity_id=context_id,
                metadata=metadata,
                source="window_manager",
                operation="manage_window"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def track_context_truncated(
        self,
        context_id: str,
        truncation_method: str,
        tokens_before: int,
        tokens_after: int,
        tokens_removed: int,
        truncation_reason: str,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track context truncation event.
        
        Args:
            context_id: Unique context ID
            truncation_method: Truncation method (e.g., "head", "tail", "middle", "priority")
            tokens_before: Tokens before truncation
            tokens_after: Tokens after truncation
            tokens_removed: Number of tokens removed
            truncation_reason: Reason for truncation
            parent_node_id: Parent node ID (from context_window_managed)
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "truncation_method": truncation_method,
                "tokens_before": tokens_before,
                "tokens_after": tokens_after,
                "tokens_removed": tokens_removed,
                "truncation_reason": truncation_reason,
                "retention_percentage": (tokens_after / tokens_before * 100) if tokens_before > 0 else 0
            }
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.CONTEXT,
                entity_type="context_truncated",
                entity_id=context_id,
                metadata=metadata,
                source="context_truncator",
                operation="truncate_context"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def track_context_compressed(
        self,
        context_id: str,
        compression_method: str,
        tokens_before: int,
        tokens_after: int,
        compression_ratio: float,
        quality_score: Optional[float] = None,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track context compression event.
        
        Args:
            context_id: Unique context ID
            compression_method: Compression method (e.g., "summarization", "embeddings", "llmlingua")
            tokens_before: Tokens before compression
            tokens_after: Tokens after compression
            compression_ratio: Compression ratio (tokens_after / tokens_before)
            quality_score: Quality score after compression (0.0-1.0)
            parent_node_id: Parent node ID (from context_window_managed or context_truncated)
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "compression_method": compression_method,
                "tokens_before": tokens_before,
                "tokens_after": tokens_after,
                "compression_ratio": compression_ratio,
                "quality_score": quality_score,
                "tokens_saved": tokens_before - tokens_after
            }
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.CONTEXT,
                entity_type="context_compressed",
                entity_id=context_id,
                metadata=metadata,
                source="context_compressor",
                operation="compress_context"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def get_context_lineage(
        self,
        context_id: str
    ) -> Dict[str, Any]:
        """
        Get complete lineage for a context.
        
        Args:
            context_id: Context ID
            
        Returns:
            Dictionary with:
            - graph: Complete lineage graph
            - timeline: Chronological list of operations
            - token_flow: Token counts through pipeline
            - sources: Context sources used
            - final_tokens: Final token count
        """
        async with self._lock:
            graph = await self._tracker.get_lineage(context_id)
            
            # Build timeline and token flow
            timeline = []
            token_flow = []
            sources = []
            final_tokens = 0
            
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
                    
                    # Track token flow
                    if "total_tokens" in node.metadata:
                        token_flow.append({
                            "stage": node.entity_type,
                            "tokens": node.metadata["total_tokens"]
                        })
                        final_tokens = node.metadata["total_tokens"]
                    elif "tokens_after" in node.metadata:
                        token_flow.append({
                            "stage": node.entity_type,
                            "tokens": node.metadata["tokens_after"]
                        })
                        final_tokens = node.metadata["tokens_after"]
                    
                    # Extract sources
                    if node.entity_type == "context_sources_collected" and "sources" in node.metadata:
                        sources = node.metadata["sources"]
            
            return {
                "graph": graph,
                "timeline": timeline,
                "token_flow": token_flow,
                "sources": sources,
                "source_count": len(sources),
                "final_tokens": final_tokens
            }
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get context lineage statistics.
        
        Returns:
            Dictionary with lineage statistics
        """
        return self._tracker.get_statistics()
