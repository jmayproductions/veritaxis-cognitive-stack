"""
GovernanceCore - Prompt Lineage Tracking
=======================================

Tracks prompt engineering, transformations, and templates.
"""

import asyncio
from typing import Any, Dict, List, Optional

from .schemas import LineageType, LineageNode
from .lineage import LineageTracker


class PromptLineage:
    """Prompt lineage tracking."""
    
    def __init__(self, lineage_tracker: Optional[LineageTracker] = None):
        self.tracker = lineage_tracker or LineageTracker()
        self._lock = asyncio.Lock()
    
    async def track_prompt_template(
        self,
        prompt_id: str,
        template: str,
        template_version: str = "1.0.0",
        variables: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> LineageNode:
        """Track prompt template."""
        async with self._lock:
            return await self.tracker.create_node(
                lineage_type=LineageType.PROMPT,
                entity_type="prompt_template",
                entity_id=prompt_id,
                entity_version=template_version,
                metadata={
                    "template": template,
                    "variables": variables or [],
                    **(metadata or {})
                },
                source="prompt_manager",
                operation="create_template",
                operator="system"
            )
    
    async def track_prompt_rendered(
        self,
        prompt_id: str,
        rendered_prompt: str,
        variables_used: Dict[str, Any],
        parent_node_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> LineageNode:
        """Track prompt rendering."""
        async with self._lock:
            node = await self.tracker.create_node(
                lineage_type=LineageType.PROMPT,
                entity_type="prompt_rendered",
                entity_id=prompt_id,
                metadata={
                    "rendered_prompt": rendered_prompt,
                    "variables_used": variables_used,
                    "prompt_length": len(rendered_prompt),
                    **(metadata or {})
                },
                parent_nodes=[parent_node_id],
                source="prompt_manager",
                operation="render_prompt",
                operator="system"
            )
            
            await self.tracker.link_nodes(parent_node_id, node.node_id)
            return node
    
    async def track_prompt_transformed(
        self,
        prompt_id: str,
        transformation_type: str,
        transformed_prompt: str,
        parent_node_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> LineageNode:
        """Track prompt transformation."""
        async with self._lock:
            node = await self.tracker.create_node(
                lineage_type=LineageType.PROMPT,
                entity_type="prompt_transformed",
                entity_id=prompt_id,
                metadata={
                    "transformation_type": transformation_type,
                    "transformed_prompt": transformed_prompt,
                    **(metadata or {})
                },
                parent_nodes=[parent_node_id],
                source="prompt_transformer",
                operation=transformation_type,
                operator="system"
            )
            
            await self.tracker.link_nodes(parent_node_id, node.node_id)
            return node
