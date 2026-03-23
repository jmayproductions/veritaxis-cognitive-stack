"""
Epstein Knowledge Graph — in-memory entity-relationship graph.
Lifted from epstein_extract/tools/knowledge_graph.py schema.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class EntityNode:
    name: str
    entity_type: str        # PERSON, ORGANIZATION, LOCATION, etc.
    aliases: List[str] = field(default_factory=list)
    document_count: int = 0
    metadata: Dict = field(default_factory=dict)


@dataclass
class RelationshipEdge:
    source: str
    target: str
    relationship_type: str  # ASSOCIATE, EMPLOYER, EMPLOYEE, LOCATION, etc.
    document_source: str = ""
    metadata: Dict = field(default_factory=dict)


class EpsteinKnowledgeGraph:
    """
    In-memory knowledge graph for forensic entity mapping.

    Usage:
        kg = EpsteinKnowledgeGraph()
        kg.add_entity("Jeffrey Epstein", "PERSON")
        kg.add_entity("Little Saint James", "LOCATION")
        kg.add_relationship("Jeffrey Epstein", "Little Saint James", "OWNS")
        paths = kg.find_paths("Jeffrey Epstein", "Ghislaine Maxwell")
    """

    def __init__(self) -> None:
        self.entities: Dict[str, EntityNode] = {}
        self.edges: List[RelationshipEdge] = []
        self._adjacency: Dict[str, List[str]] = {}

    def add_entity(self, name: str, entity_type: str = "PERSON",
                   aliases: Optional[List[str]] = None, **metadata) -> EntityNode:
        node = EntityNode(
            name=name,
            entity_type=entity_type,
            aliases=aliases or [],
            metadata=metadata,
        )
        self.entities[name] = node
        if name not in self._adjacency:
            self._adjacency[name] = []
        return node

    def add_relationship(self, source: str, target: str, relationship_type: str,
                         document_source: str = "", **metadata) -> RelationshipEdge:
        for n in (source, target):
            if n not in self.entities:
                self.add_entity(n)
        edge = RelationshipEdge(
            source=source, target=target,
            relationship_type=relationship_type,
            document_source=document_source,
            metadata=metadata,
        )
        self.edges.append(edge)
        self._adjacency.setdefault(source, []).append(target)
        return edge

    def neighbors(self, name: str) -> List[str]:
        return self._adjacency.get(name, [])

    def find_paths(self, start: str, end: str, max_depth: int = 4) -> List[List[str]]:
        """BFS path finder between two entities."""
        if start not in self.entities or end not in self.entities:
            return []
        found: List[List[str]] = []
        queue = [[start]]
        visited: set = {start}
        while queue:
            path = queue.pop(0)
            if len(path) > max_depth + 1:
                break
            node = path[-1]
            if node == end:
                found.append(path)
                continue
            for neighbor in self._adjacency.get(node, []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(path + [neighbor])
        return found

    def summary(self) -> Dict:
        return {
            "entities": len(self.entities),
            "relationships": len(self.edges),
            "entity_types": list({e.entity_type for e in self.entities.values()}),
        }
