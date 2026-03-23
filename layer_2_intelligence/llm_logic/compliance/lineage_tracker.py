"""
Lineage Tracker

Tracks prompt lineage and transformations (provenance).
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional
import json
import logging


class TransformationType(Enum):
    """Types of prompt transformations"""
    ORIGINAL = "original"  # Original prompt
    REWRITE = "rewrite"  # Rewritten for clarity
    TRANSLATION = "translation"  # Translated to another language
    SUMMARIZATION = "summarization"  # Summarized version
    EXPANSION = "expansion"  # Expanded with more detail
    CHAIN = "chain"  # Chained from previous output
    TEMPLATE = "template"  # Generated from template
    AUGMENTATION = "augmentation"  # Augmented with context


@dataclass
class LineageNode:
    """A node in the lineage tree"""
    node_id: str
    prompt_id: str
    prompt_text: str
    transformation: TransformationType
    parent_id: Optional[str] = None
    children: List[str] = field(default_factory=list)
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'node_id': self.node_id,
            'prompt_id': self.prompt_id,
            'prompt_text': self.prompt_text,
            'transformation': self.transformation.value,
            'parent_id': self.parent_id,
            'children': self.children,
            'created_at': self.created_at.isoformat(),
            'metadata': self.metadata,
        }


@dataclass
class PromptLineage:
    """Complete lineage for a prompt"""
    root_id: str
    nodes: Dict[str, LineageNode]
    created_at: datetime = field(default_factory=datetime.now)
    
    def get_chain(self, node_id: str) -> List[LineageNode]:
        """Get chain from root to node"""
        chain = []
        current_id = node_id
        
        while current_id:
            if current_id not in self.nodes:
                break
            node = self.nodes[current_id]
            chain.insert(0, node)
            current_id = node.parent_id
        
        return chain
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'root_id': self.root_id,
            'nodes': {nid: node.to_dict() for nid, node in self.nodes.items()},
            'created_at': self.created_at.isoformat(),
        }


class LineageTracker:
    """
    Tracks prompt lineage and transformations.
    
    Features:
    - Track prompt provenance (original → transformations)
    - Build lineage trees
    - Query lineage chains
    - Export lineage graphs
    """
    
    def __init__(
        self,
        storage_path: str = "./lineage",
    ):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        # Active lineages
        self._lineages: Dict[str, PromptLineage] = {}
        
        # Node lookup
        self._nodes: Dict[str, LineageNode] = {}
        
        # Statistics
        self.total_prompts = 0
        self.total_transformations = 0
        
        self.logger = logging.getLogger(__name__)
    
    def track_prompt(
        self,
        prompt_id: str,
        prompt_text: str,
        parent_id: Optional[str] = None,
        transformation: Optional[str] = None,
        metadata: Optional[Dict] = None,
    ) -> str:
        """
        Track a prompt in the lineage.
        
        Args:
            prompt_id: Unique prompt identifier
            prompt_text: Prompt text
            parent_id: Parent prompt ID if derived
            transformation: Type of transformation
            metadata: Additional metadata
            
        Returns:
            node_id: Lineage node identifier
        """
        from uuid import uuid4
        
        # Determine transformation type
        if transformation:
            trans_type = TransformationType(transformation)
        elif parent_id:
            trans_type = TransformationType.CHAIN
        else:
            trans_type = TransformationType.ORIGINAL
        
        # Create node
        node = LineageNode(
            node_id=str(uuid4()),
            prompt_id=prompt_id,
            prompt_text=prompt_text,
            transformation=trans_type,
            parent_id=parent_id,
            metadata=metadata or {},
        )
        
        # Register node
        self._nodes[node.node_id] = node
        
        # Determine lineage
        if parent_id and parent_id in self._nodes:
            # Add to existing lineage
            parent_node = self._nodes[parent_id]
            parent_node.children.append(node.node_id)
            
            # Find root
            root_id = self._find_root(parent_id)
            if root_id in self._lineages:
                self._lineages[root_id].nodes[node.node_id] = node
                self.total_transformations += 1
        else:
            # Create new lineage
            lineage = PromptLineage(
                root_id=node.node_id,
                nodes={node.node_id: node},
            )
            self._lineages[node.node_id] = lineage
            self.total_prompts += 1
        
        # Save to disk
        self._save_lineage(node.node_id)
        
        self.logger.debug(f"Tracked prompt: {prompt_id} (transformation: {trans_type.value})")
        
        return node.node_id
    
    def _find_root(self, node_id: str) -> str:
        """Find root node ID for a given node"""
        current_id = node_id
        while current_id:
            if current_id not in self._nodes:
                break
            node = self._nodes[current_id]
            if not node.parent_id:
                return current_id
            current_id = node.parent_id
        return node_id
    
    def get_lineage(self, prompt_id: str) -> Optional[Dict]:
        """
        Get complete lineage for a prompt.
        
        Args:
            prompt_id: Prompt identifier
            
        Returns:
            lineage: Lineage tree or None
        """
        # Find node
        node = None
        for n in self._nodes.values():
            if n.prompt_id == prompt_id:
                node = n
                break
        
        if not node:
            return None
        
        # Find root and lineage
        root_id = self._find_root(node.node_id)
        if root_id not in self._lineages:
            return None
        
        lineage = self._lineages[root_id]
        
        return {
            'root_id': lineage.root_id,
            'current_node': node.to_dict(),
            'chain': [n.to_dict() for n in lineage.get_chain(node.node_id)],
            'full_tree': lineage.to_dict(),
        }
    
    def _save_lineage(self, root_id: str):
        """Save lineage to disk"""
        if root_id not in self._lineages:
            return
        
        lineage = self._lineages[root_id]
        lineage_file = self.storage_path / f"lineage_{root_id}.json"
        
        with open(lineage_file, 'w') as f:
            json.dump(lineage.to_dict(), f, indent=2)
    
    def get_statistics(self) -> Dict:
        """Get lineage statistics"""
        return {
            'total_prompts': self.total_prompts,
            'total_transformations': self.total_transformations,
            'active_lineages': len(self._lineages),
            'total_nodes': len(self._nodes),
        }
