"""
Document Hierarchy Builder

Build hierarchical tree structure from document elements.
"""

from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum


class NodeType(Enum):
    """Types of document nodes"""
    ROOT = "root"
    SECTION = "section"
    SUBSECTION = "subsection"
    CONTENT = "content"


@dataclass
class DocumentNode:
    """Node in document tree"""
    type: NodeType
    content: str
    level: int = 0
    children: List['DocumentNode'] = field(default_factory=list)
    parent: Optional['DocumentNode'] = None
    metadata: dict = field(default_factory=dict)
    
    def add_child(self, child: 'DocumentNode'):
        """Add child node"""
        child.parent = self
        self.children.append(child)
    
    def depth(self) -> int:
        """Get depth of tree from this node"""
        if not self.children:
            return 0
        return 1 + max(child.depth() for child in self.children)


@dataclass
class DocumentTree:
    """Hierarchical document structure"""
    root: DocumentNode
    
    def traverse(self) -> List[DocumentNode]:
        """Depth-first traversal"""
        nodes = []
        
        def _traverse(node: DocumentNode):
            nodes.append(node)
            for child in node.children:
                _traverse(child)
        
        _traverse(self.root)
        return nodes
    
    def get_toc(self) -> List[str]:
        """Get table of contents"""
        toc = []
        
        def _build_toc(node: DocumentNode, indent: int = 0):
            if node.type != NodeType.ROOT:
                toc.append('  ' * indent + node.content)
            for child in node.children:
                _build_toc(child, indent + 1)
        
        _build_toc(self.root)
        return toc


class HierarchyBuilder:
    """Build document hierarchy from structure"""
    
    def build(self, structure: 'DocumentStructure') -> DocumentTree:
        """
        Build hierarchy from document structure.
        
        Args:
            structure: Document structure
            
        Returns:
            Document tree
        """
        root = DocumentNode(
            type=NodeType.ROOT,
            content="Document",
            level=0
        )
        
        current_parents = {0: root}
        
        for element in structure.elements:
            if element.type == "heading":
                level = element.metadata.get('level', 1)
                node = DocumentNode(
                    type=NodeType.SECTION if level == 1 else NodeType.SUBSECTION,
                    content=element.content,
                    level=level,
                    metadata=element.metadata
                )
                
                # Find parent (closest lower level)
                parent_level = level - 1
                while parent_level >= 0:
                    if parent_level in current_parents:
                        current_parents[parent_level].add_child(node)
                        break
                    parent_level -= 1
                
                current_parents[level] = node
                
                # Clear deeper levels
                keys_to_remove = [k for k in current_parents.keys() if k > level]
                for key in keys_to_remove:
                    del current_parents[key]
            
            else:
                # Content node
                node = DocumentNode(
                    type=NodeType.CONTENT,
                    content=element.content[:100] + "..." if len(element.content) > 100 else element.content,
                    level=max(current_parents.keys()),
                    metadata={'element_type': element.type}
                )
                
                # Add to deepest current level
                deepest_level = max(current_parents.keys())
                current_parents[deepest_level].add_child(node)
        
        return DocumentTree(root=root)
