"""
Ontology Management
===================

Ontologies, concepts, and taxonomies.
"""

from typing import Dict, List, Optional, Any, Set
from dataclasses import dataclass, field
from enum import Enum
import uuid


class ConceptType(Enum):
    """Types of concepts"""
    CLASS = "class"  # Class/category
    INSTANCE = "instance"  # Instance of class
    PROPERTY = "property"  # Property/attribute
    RELATION = "relation"  # Relationship type
    EVENT = "event"  # Event type
    PROCESS = "process"  # Process type


class RelationType(Enum):
    """Types of relationships"""
    IS_A = "is_a"  # Subclass/instance
    PART_OF = "part_of"  # Component
    HAS_A = "has_a"  # Possession
    RELATED_TO = "related_to"  # General relation
    CAUSES = "causes"  # Causation
    ENABLES = "enables"  # Enablement
    PRECEDES = "precedes"  # Temporal


@dataclass
class Concept:
    """Concept in ontology"""
    concept_id: str
    name: str
    concept_type: ConceptType = ConceptType.CLASS
    
    # Description
    description: str = ""
    
    # Properties
    properties: Dict[str, Any] = field(default_factory=dict)
    
    # Relations to other concepts
    parent_concepts: List[str] = field(default_factory=list)  # Superclasses
    child_concepts: List[str] = field(default_factory=list)  # Subclasses
    
    # Instances (for classes)
    instances: List[str] = field(default_factory=list)
    
    # Constraints
    constraints: List[str] = field(default_factory=list)
    
    def add_property(self, name: str, value: Any):
        """Add property to concept"""
        self.properties[name] = value
    
    def add_parent(self, parent_id: str):
        """Add parent concept"""
        if parent_id not in self.parent_concepts:
            self.parent_concepts.append(parent_id)
    
    def add_child(self, child_id: str):
        """Add child concept"""
        if child_id not in self.child_concepts:
            self.child_concepts.append(child_id)


@dataclass
class Relationship:
    """Relationship between concepts"""
    relation_id: str
    
    # Relation components
    source_id: str  # Source concept
    target_id: str  # Target concept
    relation_type: RelationType
    
    # Properties
    properties: Dict[str, Any] = field(default_factory=dict)
    
    # Strength/confidence
    strength: float = 1.0
    
    # Directionality
    bidirectional: bool = False
    
    def to_triple(self) -> tuple:
        """Convert to (source, relation, target) triple"""
        return (self.source_id, self.relation_type.value, self.target_id)


class Taxonomy:
    """
    Taxonomy (hierarchical classification)
    
    Special case of ontology focused on IS-A relations
    """
    
    def __init__(self, name: str = "taxonomy"):
        self.name = name
        
        # Hierarchy
        self.root: Optional[str] = None
        self.concepts: Dict[str, Concept] = {}
        
        # Parent-child mappings
        self.parent_map: Dict[str, str] = {}  # child -> parent
        self.children_map: Dict[str, List[str]] = {}  # parent -> children
    
    def set_root(self, concept: Concept):
        """Set root concept"""
        self.root = concept.concept_id
        self.concepts[concept.concept_id] = concept
    
    def add_concept(
        self,
        concept: Concept,
        parent_id: Optional[str] = None
    ):
        """Add concept to taxonomy"""
        self.concepts[concept.concept_id] = concept
        
        if parent_id:
            # Set parent
            self.parent_map[concept.concept_id] = parent_id
            
            # Add to children
            if parent_id not in self.children_map:
                self.children_map[parent_id] = []
            self.children_map[parent_id].append(concept.concept_id)
            
            # Update concept relations
            concept.add_parent(parent_id)
            if parent_id in self.concepts:
                self.concepts[parent_id].add_child(concept.concept_id)
    
    def get_ancestors(self, concept_id: str) -> List[str]:
        """Get all ancestors of concept"""
        ancestors = []
        current = concept_id
        
        while current in self.parent_map:
            parent = self.parent_map[current]
            ancestors.append(parent)
            current = parent
        
        return ancestors
    
    def get_descendants(self, concept_id: str) -> List[str]:
        """Get all descendants of concept"""
        descendants = []
        
        def collect_descendants(cid: str):
            children = self.children_map.get(cid, [])
            descendants.extend(children)
            for child in children:
                collect_descendants(child)
        
        collect_descendants(concept_id)
        return descendants
    
    def get_siblings(self, concept_id: str) -> List[str]:
        """Get siblings of concept"""
        if concept_id not in self.parent_map:
            return []
        
        parent = self.parent_map[concept_id]
        siblings = self.children_map.get(parent, [])
        
        return [s for s in siblings if s != concept_id]
    
    def is_ancestor(self, ancestor_id: str, descendant_id: str) -> bool:
        """Check if one concept is ancestor of another"""
        ancestors = self.get_ancestors(descendant_id)
        return ancestor_id in ancestors


class Ontology:
    """
    Ontology
    
    Formal representation of knowledge domain
    """
    
    def __init__(self, name: str, domain: str = "general"):
        self.name = name
        self.domain = domain
        
        # Concepts
        self.concepts: Dict[str, Concept] = {}
        
        # Relationships
        self.relationships: Dict[str, Relationship] = {}
        
        # Indexes
        self.concept_by_type: Dict[ConceptType, Set[str]] = {}
        self.relations_by_type: Dict[RelationType, Set[str]] = {}
        
        # Statistics
        self.stats = {
            'total_concepts': 0,
            'total_relationships': 0,
            'by_concept_type': {},
            'by_relation_type': {}
        }
    
    def add_concept(self, concept: Concept) -> str:
        """Add concept to ontology"""
        self.concepts[concept.concept_id] = concept
        
        # Update type index
        if concept.concept_type not in self.concept_by_type:
            self.concept_by_type[concept.concept_type] = set()
        self.concept_by_type[concept.concept_type].add(concept.concept_id)
        
        # Update statistics
        self.stats['total_concepts'] = len(self.concepts)
        type_key = concept.concept_type.value
        self.stats['by_concept_type'][type_key] = (
            self.stats['by_concept_type'].get(type_key, 0) + 1
        )
        
        return concept.concept_id
    
    def add_relationship(self, relationship: Relationship) -> str:
        """Add relationship to ontology"""
        self.relationships[relationship.relation_id] = relationship
        
        # Update source and target concepts
        if relationship.source_id in self.concepts:
            source = self.concepts[relationship.source_id]
            if relationship.relation_type == RelationType.IS_A:
                source.add_parent(relationship.target_id)
        
        if relationship.target_id in self.concepts:
            target = self.concepts[relationship.target_id]
            if relationship.relation_type == RelationType.IS_A:
                target.add_child(relationship.source_id)
        
        # Update type index
        if relationship.relation_type not in self.relations_by_type:
            self.relations_by_type[relationship.relation_type] = set()
        self.relations_by_type[relationship.relation_type].add(relationship.relation_id)
        
        # Update statistics
        self.stats['total_relationships'] = len(self.relationships)
        type_key = relationship.relation_type.value
        self.stats['by_relation_type'][type_key] = (
            self.stats['by_relation_type'].get(type_key, 0) + 1
        )
        
        return relationship.relation_id
    
    def get_concept(self, concept_id: str) -> Optional[Concept]:
        """Get concept by ID"""
        return self.concepts.get(concept_id)
    
    def find_concepts(
        self,
        concept_type: Optional[ConceptType] = None,
        name_pattern: Optional[str] = None
    ) -> List[Concept]:
        """Find concepts matching criteria"""
        results = []
        
        # Filter by type
        if concept_type:
            candidate_ids = self.concept_by_type.get(concept_type, set())
        else:
            candidate_ids = set(self.concepts.keys())
        
        # Filter by name pattern
        for concept_id in candidate_ids:
            concept = self.concepts[concept_id]
            
            if name_pattern:
                if name_pattern.lower() in concept.name.lower():
                    results.append(concept)
            else:
                results.append(concept)
        
        return results
    
    def get_relationships(
        self,
        source_id: Optional[str] = None,
        target_id: Optional[str] = None,
        relation_type: Optional[RelationType] = None
    ) -> List[Relationship]:
        """Get relationships matching criteria"""
        results = []
        
        # Filter by relation type
        if relation_type:
            candidate_ids = self.relations_by_type.get(relation_type, set())
        else:
            candidate_ids = set(self.relationships.keys())
        
        # Filter by source/target
        for relation_id in candidate_ids:
            relation = self.relationships[relation_id]
            
            if source_id and relation.source_id != source_id:
                continue
            
            if target_id and relation.target_id != target_id:
                continue
            
            results.append(relation)
        
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get ontology statistics"""
        return self.stats.copy()


class OntologyBuilder:
    """
    Build ontologies from specifications
    
    Helps construct complex ontologies
    """
    
    def __init__(self):
        self.ontologies: Dict[str, Ontology] = {}
        
        # Statistics
        self.stats = {
            'total_ontologies': 0,
            'total_concepts_created': 0,
            'total_relationships_created': 0
        }
    
    def create_ontology(
        self,
        name: str,
        domain: str = "general"
    ) -> Ontology:
        """Create new ontology"""
        ontology = Ontology(name, domain)
        self.ontologies[name] = ontology
        
        self.stats['total_ontologies'] = len(self.ontologies)
        
        return ontology
    
    def add_concept_hierarchy(
        self,
        ontology: Ontology,
        hierarchy: Dict[str, List[str]]
    ):
        """
        Add concept hierarchy to ontology
        
        Args:
            hierarchy: Dict mapping parent names to child names
        """
        # Create all concepts first
        all_concepts = set()
        for parent, children in hierarchy.items():
            all_concepts.add(parent)
            all_concepts.update(children)
        
        concept_ids = {}
        for concept_name in all_concepts:
            concept = Concept(
                concept_id=f"concept_{uuid.uuid4().hex[:8]}",
                name=concept_name,
                concept_type=ConceptType.CLASS
            )
            concept_id = ontology.add_concept(concept)
            concept_ids[concept_name] = concept_id
            self.stats['total_concepts_created'] += 1
        
        # Create IS-A relationships
        for parent_name, children in hierarchy.items():
            parent_id = concept_ids[parent_name]
            
            for child_name in children:
                child_id = concept_ids[child_name]
                
                relationship = Relationship(
                    relation_id=f"rel_{uuid.uuid4().hex[:8]}",
                    source_id=child_id,
                    target_id=parent_id,
                    relation_type=RelationType.IS_A
                )
                
                ontology.add_relationship(relationship)
                self.stats['total_relationships_created'] += 1
    
    def add_properties(
        self,
        ontology: Ontology,
        concept_id: str,
        properties: Dict[str, Any]
    ):
        """Add properties to concept"""
        concept = ontology.get_concept(concept_id)
        
        if concept:
            for name, value in properties.items():
                concept.add_property(name, value)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get builder statistics"""
        return self.stats.copy()
