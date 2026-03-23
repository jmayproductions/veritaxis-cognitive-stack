"""
Knowledge Graph
===============

Graph-based knowledge representation.
"""

from typing import Dict, List, Optional, Any, Set, Tuple
from dataclasses import dataclass, field
from enum import Enum
import uuid


class EntityType(Enum):
    """Types of entities"""
    PERSON = "person"
    ORGANIZATION = "organization"
    LOCATION = "location"
    EVENT = "event"
    CONCEPT = "concept"
    OBJECT = "object"
    ABSTRACT = "abstract"


@dataclass
class Entity:
    """Entity in knowledge graph"""
    entity_id: str
    name: str
    entity_type: EntityType
    
    # Properties
    properties: Dict[str, Any] = field(default_factory=dict)
    
    # Aliases
    aliases: List[str] = field(default_factory=list)
    
    def add_property(self, key: str, value: Any):
        """Add property to entity"""
        self.properties[key] = value
    
    def add_alias(self, alias: str):
        """Add alias for entity"""
        if alias not in self.aliases:
            self.aliases.append(alias)


@dataclass
class Triple:
    """
    Knowledge triple (subject, predicate, object)
    
    Fundamental unit of knowledge graph
    """
    triple_id: str
    
    # Triple components
    subject: str  # Entity ID
    predicate: str  # Relation name
    object: str  # Entity ID or literal value
    
    # Metadata
    confidence: float = 1.0
    source: str = ""
    
    # Properties
    properties: Dict[str, Any] = field(default_factory=dict)
    
    def to_tuple(self) -> Tuple[str, str, str]:
        """Convert to tuple"""
        return (self.subject, self.predicate, self.object)


@dataclass
class GraphQuery:
    """Query for knowledge graph"""
    query_id: str
    
    # Pattern matching
    subject_pattern: Optional[str] = None
    predicate_pattern: Optional[str] = None
    object_pattern: Optional[str] = None
    
    # Filters
    entity_type: Optional[EntityType] = None
    min_confidence: float = 0.0
    
    # Property filters
    property_filters: Dict[str, Any] = field(default_factory=dict)


class KnowledgeGraph:
    """
    Knowledge graph
    
    Graph-based knowledge representation with entities and relations
    """
    
    def __init__(self, name: str = "kg"):
        self.name = name
        
        # Entities
        self.entities: Dict[str, Entity] = {}
        
        # Triples
        self.triples: Dict[str, Triple] = {}
        
        # Adjacency for graph traversal
        self.outgoing: Dict[str, List[str]] = {}  # entity -> triple_ids
        self.incoming: Dict[str, List[str]] = {}  # entity -> triple_ids
        
        # Indexes
        self.entity_by_type: Dict[EntityType, Set[str]] = {}
        self.entity_by_name: Dict[str, str] = {}  # name -> entity_id
        
        # Statistics
        self.stats = {
            'total_entities': 0,
            'total_triples': 0,
            'by_entity_type': {}
        }
    
    def add_entity(self, entity: Entity) -> str:
        """Add entity to graph"""
        self.entities[entity.entity_id] = entity
        
        # Update name index
        self.entity_by_name[entity.name.lower()] = entity.entity_id
        for alias in entity.aliases:
            self.entity_by_name[alias.lower()] = entity.entity_id
        
        # Update type index
        if entity.entity_type not in self.entity_by_type:
            self.entity_by_type[entity.entity_type] = set()
        self.entity_by_type[entity.entity_type].add(entity.entity_id)
        
        # Update statistics
        self.stats['total_entities'] = len(self.entities)
        type_key = entity.entity_type.value
        self.stats['by_entity_type'][type_key] = (
            self.stats['by_entity_type'].get(type_key, 0) + 1
        )
        
        return entity.entity_id
    
    def add_triple(self, triple: Triple) -> str:
        """Add triple to graph"""
        self.triples[triple.triple_id] = triple
        
        # Update adjacency
        if triple.subject not in self.outgoing:
            self.outgoing[triple.subject] = []
        self.outgoing[triple.subject].append(triple.triple_id)
        
        # Check if object is entity
        if triple.object in self.entities:
            if triple.object not in self.incoming:
                self.incoming[triple.object] = []
            self.incoming[triple.object].append(triple.triple_id)
        
        # Update statistics
        self.stats['total_triples'] = len(self.triples)
        
        return triple.triple_id
    
    def get_entity(self, entity_id: str) -> Optional[Entity]:
        """Get entity by ID"""
        return self.entities.get(entity_id)
    
    def find_entity(self, name: str) -> Optional[Entity]:
        """Find entity by name"""
        entity_id = self.entity_by_name.get(name.lower())
        if entity_id:
            return self.entities[entity_id]
        return None
    
    def get_triples(
        self,
        subject: Optional[str] = None,
        predicate: Optional[str] = None,
        object: Optional[str] = None
    ) -> List[Triple]:
        """Get triples matching pattern"""
        results = []
        
        # Use indexes if possible
        if subject:
            candidate_ids = self.outgoing.get(subject, [])
        elif object and object in self.entities:
            candidate_ids = self.incoming.get(object, [])
        else:
            candidate_ids = list(self.triples.keys())
        
        # Filter
        for triple_id in candidate_ids:
            triple = self.triples[triple_id]
            
            if subject and triple.subject != subject:
                continue
            
            if predicate and triple.predicate != predicate:
                continue
            
            if object and triple.object != object:
                continue
            
            results.append(triple)
        
        return results
    
    def get_neighbors(
        self,
        entity_id: str,
        direction: str = "outgoing"
    ) -> List[str]:
        """Get neighboring entities"""
        neighbors = set()
        
        if direction in ["outgoing", "both"]:
            triple_ids = self.outgoing.get(entity_id, [])
            for triple_id in triple_ids:
                triple = self.triples[triple_id]
                if triple.object in self.entities:
                    neighbors.add(triple.object)
        
        if direction in ["incoming", "both"]:
            triple_ids = self.incoming.get(entity_id, [])
            for triple_id in triple_ids:
                triple = self.triples[triple_id]
                neighbors.add(triple.subject)
        
        return list(neighbors)
    
    def query(self, query: GraphQuery) -> List[Triple]:
        """Query knowledge graph"""
        results = []
        
        for triple in self.triples.values():
            # Check confidence
            if triple.confidence < query.min_confidence:
                continue
            
            # Check patterns
            if query.subject_pattern:
                if not self._matches_pattern(triple.subject, query.subject_pattern):
                    continue
            
            if query.predicate_pattern:
                if not self._matches_pattern(triple.predicate, query.predicate_pattern):
                    continue
            
            if query.object_pattern:
                if not self._matches_pattern(triple.object, query.object_pattern):
                    continue
            
            # Check entity type
            if query.entity_type:
                subject_entity = self.entities.get(triple.subject)
                if not subject_entity or subject_entity.entity_type != query.entity_type:
                    continue
            
            # Check property filters
            match = True
            for key, value in query.property_filters.items():
                if triple.properties.get(key) != value:
                    match = False
                    break
            
            if match:
                results.append(triple)
        
        return results
    
    def _matches_pattern(self, value: str, pattern: str) -> bool:
        """Check if value matches pattern"""
        if pattern == "*":
            return True
        return value == pattern
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get graph statistics"""
        return self.stats.copy()


class GraphTraversal:
    """Graph traversal algorithms"""
    
    def __init__(self, graph: KnowledgeGraph):
        self.graph = graph
    
    def breadth_first_search(
        self,
        start_entity: str,
        max_depth: int = 3
    ) -> List[str]:
        """BFS traversal from entity"""
        visited = set()
        queue = [(start_entity, 0)]
        result = []
        
        while queue:
            entity_id, depth = queue.pop(0)
            
            if entity_id in visited or depth > max_depth:
                continue
            
            visited.add(entity_id)
            result.append(entity_id)
            
            # Add neighbors
            neighbors = self.graph.get_neighbors(entity_id)
            for neighbor in neighbors:
                if neighbor not in visited:
                    queue.append((neighbor, depth + 1))
        
        return result
    
    def depth_first_search(
        self,
        start_entity: str,
        max_depth: int = 3
    ) -> List[str]:
        """DFS traversal from entity"""
        visited = set()
        result = []
        
        def dfs_helper(entity_id: str, depth: int):
            if entity_id in visited or depth > max_depth:
                return
            
            visited.add(entity_id)
            result.append(entity_id)
            
            neighbors = self.graph.get_neighbors(entity_id)
            for neighbor in neighbors:
                dfs_helper(neighbor, depth + 1)
        
        dfs_helper(start_entity, 0)
        return result


class PathFinder:
    """Find paths in knowledge graph"""
    
    def __init__(self, graph: KnowledgeGraph):
        self.graph = graph
    
    def find_path(
        self,
        start: str,
        end: str,
        max_length: int = 5
    ) -> Optional[List[str]]:
        """Find path between two entities"""
        # BFS to find shortest path
        queue = [(start, [start])]
        visited = {start}
        
        while queue:
            entity_id, path = queue.pop(0)
            
            if len(path) > max_length:
                continue
            
            if entity_id == end:
                return path
            
            neighbors = self.graph.get_neighbors(entity_id)
            for neighbor in neighbors:
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        
        return None
    
    def find_all_paths(
        self,
        start: str,
        end: str,
        max_length: int = 5
    ) -> List[List[str]]:
        """Find all paths between two entities"""
        paths = []
        
        def dfs_paths(current: str, path: List[str]):
            if len(path) > max_length:
                return
            
            if current == end:
                paths.append(path.copy())
                return
            
            neighbors = self.graph.get_neighbors(current)
            for neighbor in neighbors:
                if neighbor not in path:  # Avoid cycles
                    dfs_paths(neighbor, path + [neighbor])
        
        dfs_paths(start, [start])
        return paths
