"""
Correlation Engine
==================

Entity correlation and relationship analysis.
"""

from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from collections import defaultdict


class EntityType(Enum):
    """Entity types"""
    PERSON = "person"
    ORGANIZATION = "organization"
    LOCATION = "location"
    EVENT = "event"
    PRODUCT = "product"
    TECHNOLOGY = "technology"
    IP_ADDRESS = "ip_address"
    DOMAIN = "domain"
    EMAIL = "email"
    PHONE = "phone"
    UNKNOWN = "unknown"


class RelationshipType(Enum):
    """Relationship types"""
    ASSOCIATED_WITH = "associated_with"
    WORKS_FOR = "works_for"
    LOCATED_AT = "located_at"
    OWNS = "owns"
    COMMUNICATES_WITH = "communicates_with"
    CONNECTED_TO = "connected_to"
    CONTROLS = "controls"
    PART_OF = "part_of"
    MENTIONS = "mentions"
    LINKED_TO = "linked_to"


@dataclass
class Entity:
    """An extracted entity"""
    entity_id: str
    entity_type: EntityType
    value: str  # Entity name/identifier
    
    # Attributes
    attributes: Dict[str, Any] = field(default_factory=dict)
    aliases: List[str] = field(default_factory=list)
    
    # Tracking
    first_seen: datetime = field(default_factory=datetime.now)
    last_seen: datetime = field(default_factory=datetime.now)
    occurrences: int = 1
    
    # Sources
    source_ids: List[str] = field(default_factory=list)
    
    # Confidence
    confidence: float = 0.5
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Relationship:
    """Relationship between entities"""
    relationship_id: str
    relationship_type: RelationshipType
    
    # Entities
    source_entity_id: str
    target_entity_id: str
    
    # Strength
    strength: float = 0.5  # 0.0 to 1.0
    
    # Evidence
    evidence_ids: List[str] = field(default_factory=list)
    
    # Temporal
    first_observed: datetime = field(default_factory=datetime.now)
    last_observed: datetime = field(default_factory=datetime.now)
    
    # Direction
    directed: bool = True  # True if relationship has direction
    
    metadata: Dict[str, Any] = field(default_factory=dict)


class EntityResolver:
    """
    Entity resolution and deduplication
    
    Identifies when multiple mentions refer to same entity
    """
    
    def __init__(self):
        self.entities: Dict[str, Entity] = {}
        self.entity_clusters: List[Set[str]] = []  # Groups of duplicate entities
    
    def add_entity(
        self,
        entity_id: str,
        entity_type: EntityType,
        value: str,
        attributes: Optional[Dict[str, Any]] = None
    ) -> Entity:
        """Add entity"""
        if entity_id in self.entities:
            # Update existing
            entity = self.entities[entity_id]
            entity.occurrences += 1
            entity.last_seen = datetime.now()
        else:
            # Create new
            entity = Entity(
                entity_id=entity_id,
                entity_type=entity_type,
                value=value,
                attributes=attributes or {}
            )
            self.entities[entity_id] = entity
        
        return entity
    
    def find_similar_entities(
        self,
        entity_id: str,
        similarity_threshold: float = 0.8
    ) -> List[Tuple[str, float]]:
        """
        Find entities similar to given entity
        
        Returns list of (entity_id, similarity_score) tuples
        """
        if entity_id not in self.entities:
            return []
        
        target_entity = self.entities[entity_id]
        similar = []
        
        for eid, entity in self.entities.items():
            if eid == entity_id:
                continue
            
            # Must be same type
            if entity.entity_type != target_entity.entity_type:
                continue
            
            # Calculate similarity
            similarity = self._calculate_similarity(target_entity, entity)
            
            if similarity >= similarity_threshold:
                similar.append((eid, similarity))
        
        # Sort by similarity (descending)
        similar.sort(key=lambda x: x[1], reverse=True)
        
        return similar
    
    def _calculate_similarity(
        self,
        entity1: Entity,
        entity2: Entity
    ) -> float:
        """Calculate similarity between entities"""
        # Simple string similarity
        val1 = entity1.value.lower()
        val2 = entity2.value.lower()
        
        # Exact match
        if val1 == val2:
            return 1.0
        
        # Check aliases
        for alias in entity1.aliases:
            if alias.lower() == val2 or alias.lower() in entity2.aliases:
                return 0.95
        
        # Substring match
        if val1 in val2 or val2 in val1:
            return 0.7
        
        # Default: low similarity
        return 0.0
    
    def merge_entities(
        self,
        entity_ids: List[str],
        primary_id: Optional[str] = None
    ) -> Entity:
        """
        Merge multiple entities into one
        
        Args:
            entity_ids: Entity IDs to merge
            primary_id: Which entity to use as primary
        
        Returns:
            Merged entity
        """
        if not entity_ids:
            raise ValueError("Must provide entity IDs to merge")
        
        # Use first as primary if not specified
        primary_id = primary_id or entity_ids[0]
        
        if primary_id not in self.entities:
            raise ValueError(f"Primary entity {primary_id} not found")
        
        primary = self.entities[primary_id]
        
        # Merge attributes from other entities
        for eid in entity_ids:
            if eid == primary_id or eid not in self.entities:
                continue
            
            entity = self.entities[eid]
            
            # Add as alias
            if entity.value not in primary.aliases:
                primary.aliases.append(entity.value)
            
            # Merge attributes
            primary.attributes.update(entity.attributes)
            
            # Merge sources
            for source_id in entity.source_ids:
                if source_id not in primary.source_ids:
                    primary.source_ids.append(source_id)
            
            # Update occurrences
            primary.occurrences += entity.occurrences
            
            # Update temporal
            if entity.first_seen < primary.first_seen:
                primary.first_seen = entity.first_seen
            if entity.last_seen > primary.last_seen:
                primary.last_seen = entity.last_seen
        
        # Record cluster
        self.entity_clusters.append(set(entity_ids))
        
        return primary


class NetworkAnalyzer:
    """
    Network analysis for entity relationships
    """
    
    def __init__(self):
        self.adjacency: Dict[str, Set[str]] = defaultdict(set)  # entity -> connected entities
        self.relationships: List[Relationship] = []
    
    def add_relationship(self, relationship: Relationship):
        """Add relationship to network"""
        self.relationships.append(relationship)
        
        # Update adjacency
        self.adjacency[relationship.source_entity_id].add(relationship.target_entity_id)
        
        if not relationship.directed:
            # Bidirectional
            self.adjacency[relationship.target_entity_id].add(relationship.source_entity_id)
    
    def get_connections(self, entity_id: str) -> Set[str]:
        """Get all entities connected to given entity"""
        return self.adjacency.get(entity_id, set())
    
    def get_degree(self, entity_id: str) -> int:
        """Get degree (number of connections) for entity"""
        return len(self.adjacency.get(entity_id, set()))
    
    def find_path(
        self,
        start_entity: str,
        end_entity: str,
        max_depth: int = 5
    ) -> Optional[List[str]]:
        """
        Find path between entities (BFS)
        
        Returns list of entity IDs forming path
        """
        if start_entity == end_entity:
            return [start_entity]
        
        # BFS
        queue = [(start_entity, [start_entity])]
        visited = {start_entity}
        
        while queue:
            current, path = queue.pop(0)
            
            if len(path) > max_depth:
                continue
            
            for neighbor in self.adjacency.get(current, set()):
                if neighbor == end_entity:
                    return path + [neighbor]
                
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        
        return None  # No path found
    
    def find_communities(self) -> List[Set[str]]:
        """
        Find communities (connected components)
        
        Returns list of entity sets (communities)
        """
        communities = []
        visited = set()
        
        for entity_id in self.adjacency:
            if entity_id in visited:
                continue
            
            # BFS to find community
            community = set()
            queue = [entity_id]
            
            while queue:
                current = queue.pop(0)
                if current in visited:
                    continue
                
                visited.add(current)
                community.add(current)
                
                for neighbor in self.adjacency.get(current, set()):
                    if neighbor not in visited:
                        queue.append(neighbor)
            
            communities.append(community)
        
        return communities
    
    def calculate_centrality(self) -> Dict[str, float]:
        """
        Calculate degree centrality for all entities
        
        Returns dict of {entity_id: centrality_score}
        """
        centrality = {}
        
        # Get all entities
        all_entities = set(self.adjacency.keys())
        for connections in self.adjacency.values():
            all_entities.update(connections)
        
        n = len(all_entities)
        
        for entity_id in all_entities:
            degree = self.get_degree(entity_id)
            # Normalize by max possible degree
            centrality[entity_id] = degree / (n - 1) if n > 1 else 0
        
        return centrality


class LinkAnalysis:
    """
    Link analysis for intelligence correlation
    """
    
    def __init__(self):
        self.links: List[Dict[str, Any]] = []
    
    def analyze_connections(
        self,
        entities: List[Entity],
        intelligence_items: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Analyze connections between entities through intelligence items
        
        Args:
            entities: List of entities
            intelligence_items: Intelligence items mentioning entities
        
        Returns:
            Connection analysis
        """
        # Build co-occurrence matrix
        co_occurrences = defaultdict(lambda: defaultdict(int))
        
        for item in intelligence_items:
            mentioned_entities = item.get('entities', [])
            
            # Count co-occurrences
            for i, e1 in enumerate(mentioned_entities):
                for e2 in mentioned_entities[i+1:]:
                    co_occurrences[e1][e2] += 1
                    co_occurrences[e2][e1] += 1
        
        # Find strong connections
        strong_connections = []
        threshold = 2  # Minimum co-occurrences
        
        for e1, connections in co_occurrences.items():
            for e2, count in connections.items():
                if count >= threshold:
                    strong_connections.append({
                        'entity_1': e1,
                        'entity_2': e2,
                        'co_occurrence_count': count,
                        'strength': min(1.0, count / 10)  # Normalize
                    })
        
        return {
            'total_entities': len(entities),
            'connections_found': len(strong_connections),
            'strong_connections': strong_connections
        }


class CorrelationEngine:
    """
    Main correlation engine
    
    Correlates entities and intelligence across sources
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        # Components
        self.entity_resolver = EntityResolver()
        self.network_analyzer = NetworkAnalyzer()
        self.link_analyzer = LinkAnalysis()
        
        # Relationships
        self.relationships: Dict[str, Relationship] = {}
    
    def add_entity(
        self,
        entity_id: str,
        entity_type: EntityType,
        value: str,
        attributes: Optional[Dict[str, Any]] = None
    ) -> Entity:
        """Add entity"""
        return self.entity_resolver.add_entity(
            entity_id,
            entity_type,
            value,
            attributes
        )
    
    def add_relationship(
        self,
        source_entity_id: str,
        target_entity_id: str,
        relationship_type: RelationshipType,
        strength: float = 0.5,
        evidence_ids: Optional[List[str]] = None
    ) -> Relationship:
        """Add relationship between entities"""
        relationship_id = f"REL-{len(self.relationships) + 1:04d}"
        
        relationship = Relationship(
            relationship_id=relationship_id,
            relationship_type=relationship_type,
            source_entity_id=source_entity_id,
            target_entity_id=target_entity_id,
            strength=strength,
            evidence_ids=evidence_ids or []
        )
        
        self.relationships[relationship_id] = relationship
        self.network_analyzer.add_relationship(relationship)
        
        return relationship
    
    def find_related_entities(
        self,
        entity_id: str,
        max_distance: int = 2
    ) -> List[Tuple[str, int]]:
        """
        Find entities related to given entity
        
        Returns list of (entity_id, distance) tuples
        """
        related = []
        visited = {entity_id}
        queue = [(entity_id, 0)]
        
        while queue:
            current_id, distance = queue.pop(0)
            
            if distance >= max_distance:
                continue
            
            # Get connected entities
            connections = self.network_analyzer.get_connections(current_id)
            
            for connected_id in connections:
                if connected_id not in visited:
                    visited.add(connected_id)
                    related.append((connected_id, distance + 1))
                    queue.append((connected_id, distance + 1))
        
        return related
    
    def get_entity_network(
        self,
        entity_id: str
    ) -> Dict[str, Any]:
        """Get network around entity"""
        connections = self.network_analyzer.get_connections(entity_id)
        
        # Get relationships
        related_relationships = []
        for rel in self.relationships.values():
            if rel.source_entity_id == entity_id or rel.target_entity_id == entity_id:
                related_relationships.append(rel)
        
        return {
            'entity_id': entity_id,
            'direct_connections': len(connections),
            'connected_entities': list(connections),
            'relationships': related_relationships,
            'degree_centrality': self.network_analyzer.calculate_centrality().get(entity_id, 0)
        }
