"""
Model Lineage Tracking

Tracks complete model lifecycle:
- Model selection process (ModelIntelligenceCore integration)
- Model configuration and parameters
- Model execution and inference
- Model output generation
- Model performance metrics

Integration: ModelIntelligenceCore
"""

from datetime import datetime
from typing import Dict, Any, Optional, List
import asyncio

from .lineage import LineageTracker
from .schemas import LineageType, LineageNode


class ModelLineage:
    """
    Model lifecycle lineage tracking.
    
    Tracks the complete journey of model operations from selection
    through execution to output generation.
    
    Lineage stages:
    1. model_selected - Model selection decision (from ModelIntelligenceCore)
    2. model_configured - Model configuration and parameters
    3. model_executed - Model inference execution
    4. model_output_generated - Model output generation
    5. model_completed - Model operation completion
    
    Integration with ModelIntelligenceCore:
    - Tracks model profiling results
    - Records model selection reasoning
    - Captures model performance metrics
    """
    
    def __init__(self, max_depth: int = 50):
        """
        Initialize model lineage tracker.
        
        Args:
            max_depth: Maximum depth for lineage graph traversal
        """
        self._tracker = LineageTracker(
            max_depth=max_depth,
            enable_checksums=True
        )
        self._lock = asyncio.Lock()
    
    async def track_model_selected(
        self,
        model_id: str,
        model_name: str,
        selection_reason: str,
        alternatives_considered: Optional[List[str]] = None,
        model_profile: Optional[Dict[str, Any]] = None,
        selection_criteria: Optional[Dict[str, Any]] = None,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track model selection event.
        
        Args:
            model_id: Unique model operation ID
            model_name: Name of selected model (e.g., "gpt-4", "claude-3")
            selection_reason: Reason for selecting this model
            alternatives_considered: List of alternative models considered
            model_profile: Model profile from ModelIntelligenceCore
            selection_criteria: Criteria used for selection
            parent_node_id: Optional parent node ID (e.g., from request lineage)
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "model_name": model_name,
                "selection_reason": selection_reason,
                "alternatives_considered": alternatives_considered or [],
                "selection_criteria": selection_criteria or {}
            }
            
            attributes = {}
            if model_profile:
                attributes["model_profile"] = model_profile
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.MODEL,
                entity_type="model_selected",
                entity_id=model_id,
                metadata=metadata,
                attributes=attributes,
                source="model_intelligence_core",
                operation="select_model"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def track_model_configured(
        self,
        model_id: str,
        model_name: str,
        configuration: Dict[str, Any],
        parameters: Optional[Dict[str, Any]] = None,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track model configuration event.
        
        Args:
            model_id: Unique model operation ID
            model_name: Name of model being configured
            configuration: Model configuration settings
            parameters: Model hyperparameters
            parent_node_id: Parent node ID (from model_selected)
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "model_name": model_name,
                "configuration": configuration
            }
            
            attributes = {}
            if parameters:
                attributes["parameters"] = parameters
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.MODEL,
                entity_type="model_configured",
                entity_id=model_id,
                metadata=metadata,
                attributes=attributes,
                source="model_orchestrator",
                operation="configure_model"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def track_model_executed(
        self,
        model_id: str,
        model_name: str,
        input_tokens: Optional[int] = None,
        execution_time_ms: Optional[float] = None,
        execution_metadata: Optional[Dict[str, Any]] = None,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track model execution event.
        
        Args:
            model_id: Unique model operation ID
            model_name: Name of model executed
            input_tokens: Number of input tokens
            execution_time_ms: Execution time in milliseconds
            execution_metadata: Additional execution metadata
            parent_node_id: Parent node ID (from model_configured)
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "model_name": model_name,
                "input_tokens": input_tokens,
                "execution_time_ms": execution_time_ms
            }
            
            if execution_metadata:
                metadata.update(execution_metadata)
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.MODEL,
                entity_type="model_executed",
                entity_id=model_id,
                metadata=metadata,
                source="model_executor",
                operation="execute_model"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def track_model_output_generated(
        self,
        model_id: str,
        model_name: str,
        output_tokens: Optional[int] = None,
        output_length: Optional[int] = None,
        finish_reason: Optional[str] = None,
        quality_metrics: Optional[Dict[str, Any]] = None,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track model output generation event.
        
        Args:
            model_id: Unique model operation ID
            model_name: Name of model that generated output
            output_tokens: Number of output tokens
            output_length: Length of output in characters
            finish_reason: Reason for completion (e.g., "stop", "length")
            quality_metrics: Output quality metrics
            parent_node_id: Parent node ID (from model_executed)
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "model_name": model_name,
                "output_tokens": output_tokens,
                "output_length": output_length,
                "finish_reason": finish_reason
            }
            
            attributes = {}
            if quality_metrics:
                attributes["quality_metrics"] = quality_metrics
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.MODEL,
                entity_type="model_output_generated",
                entity_id=model_id,
                metadata=metadata,
                attributes=attributes,
                source="model_executor",
                operation="generate_output"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def track_model_completed(
        self,
        model_id: str,
        model_name: str,
        status: str,
        total_time_ms: float,
        total_input_tokens: Optional[int] = None,
        total_output_tokens: Optional[int] = None,
        cost_estimate: Optional[float] = None,
        performance_metrics: Optional[Dict[str, Any]] = None,
        parent_node_id: Optional[str] = None
    ) -> LineageNode:
        """
        Track model operation completion event.
        
        Args:
            model_id: Unique model operation ID
            model_name: Name of model
            status: Completion status (e.g., "success", "error")
            total_time_ms: Total operation time in milliseconds
            total_input_tokens: Total input tokens
            total_output_tokens: Total output tokens
            cost_estimate: Estimated cost in USD
            performance_metrics: Performance metrics
            parent_node_id: Parent node ID (from model_output_generated)
            
        Returns:
            Created LineageNode
        """
        async with self._lock:
            metadata = {
                "model_name": model_name,
                "status": status,
                "total_time_ms": total_time_ms,
                "total_input_tokens": total_input_tokens,
                "total_output_tokens": total_output_tokens,
                "cost_estimate": cost_estimate
            }
            
            attributes = {}
            if performance_metrics:
                attributes["performance_metrics"] = performance_metrics
            
            node = await self._tracker.create_node(
                lineage_type=LineageType.MODEL,
                entity_type="model_completed",
                entity_id=model_id,
                metadata=metadata,
                attributes=attributes,
                source="model_orchestrator",
                operation="complete_model_operation"
            )
            
            if parent_node_id:
                await self._tracker.link_nodes(parent_node_id, node.node_id)
            
            return node
    
    async def get_model_lineage(
        self,
        model_id: str
    ) -> Dict[str, Any]:
        """
        Get complete lineage for a model operation.
        
        Args:
            model_id: Model operation ID
            
        Returns:
            Dictionary with:
            - graph: Complete lineage graph
            - timeline: Chronological list of stages
            - total_time_ms: Total operation time
            - model_name: Name of model used
            - token_counts: Input/output token counts
            - cost_estimate: Estimated cost
        """
        async with self._lock:
            graph = await self._tracker.get_lineage(model_id)
            
            # Build timeline from nodes
            timeline = []
            total_time_ms = 0.0
            model_name = None
            total_input_tokens = 0
            total_output_tokens = 0
            cost_estimate = 0.0
            
            if graph and graph.nodes:
                # Sort nodes by timestamp
                sorted_nodes = sorted(
                    graph.nodes.values(),
                    key=lambda n: n.timestamp
                )
                
                for node in sorted_nodes:
                    timeline.append({
                        "stage": node.entity_type,
                        "timestamp": node.timestamp.isoformat(),
                        "metadata": node.metadata
                    })
                    
                    # Extract model name
                    if not model_name and "model_name" in node.metadata:
                        model_name = node.metadata["model_name"]
                    
                    # Accumulate metrics
                    if "execution_time_ms" in node.metadata:
                        total_time_ms += node.metadata["execution_time_ms"]
                    
                    if "input_tokens" in node.metadata:
                        total_input_tokens += node.metadata["input_tokens"] or 0
                    
                    if "output_tokens" in node.metadata:
                        total_output_tokens += node.metadata["output_tokens"] or 0
                    
                    if "cost_estimate" in node.metadata:
                        cost_estimate = node.metadata["cost_estimate"] or 0.0
                    
                    # Get final total_time_ms from completed stage
                    if node.entity_type == "model_completed" and "total_time_ms" in node.metadata:
                        total_time_ms = node.metadata["total_time_ms"]
            
            return {
                "graph": graph,
                "timeline": timeline,
                "total_time_ms": total_time_ms,
                "model_name": model_name,
                "token_counts": {
                    "input": total_input_tokens,
                    "output": total_output_tokens,
                    "total": total_input_tokens + total_output_tokens
                },
                "cost_estimate": cost_estimate
            }
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get model lineage statistics.
        
        Returns:
            Dictionary with lineage statistics
        """
        return self._tracker.get_statistics()
