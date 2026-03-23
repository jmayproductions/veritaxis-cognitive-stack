"""
Knowledge Base & Knowledge Graph
=================================

Semantic knowledge representation.
"""

from typing import Dict, List, Optional, Any, Set, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime


class ConceptType(Enum):
    """Types of concepts"""
    ENTITY = "entity"  # Concrete entity
    ABSTRACT = "abstract"  # Abstract concept
    EVENT = "event"  # Event or action
    PROPERTY = "property"  # Attribute
    RELATION = "relation"  # Relationship
    CLASS = "class"  # Category
    INSTANCE = "instance"  # Specific instance


@dataclass
class Concept:
    """Semantic concept"""
    concept_id: str
    name: str
    concept_type: ConceptType
    
    # Attributes
    properties: Dict[str, Any] = field(default_factory=dict)
    
    # Hierarchical relationships
    parent_concepts: List[str] = field(default_factory=list)  # Is-a
    child_concepts: List[str] = field(default_factory=list)  # Has-a
    
    # Synonyms and aliases
    aliases: List[str] = field(default_factory=list)
    
    # Metadata
    description: str = ""
    confidence: float = 1.0
    source: str = "system"
    created_at: datetime = field(default_factory=datetime.now)
    
    def __hash__(self):
        return hash(self.concept_id)


@dataclass
class Triple:
    """RDF-style triple (subject, predicate, object)"""
    subject: str  # Concept ID
    predicate: str  # Relation type
    object: str  # Concept ID or value
    
    # Metadata
    confidence: float = 1.0
    source: str = "system"
    timestamp: datetime = field(default_factory=datetime.now)
    
    def __str__(self) -> str:
        return f"({self.subject}, {self.predicate}, {self.object})"
    
    def __hash__(self):
        return hash((self.subject, self.predicate, self.object))


class KnowledgeGraph:
    """Semantic knowledge graph"""
    
    def __init__(self):
        self.concepts: Dict[str, Concept] = {}
        self.triples: Set[Triple] = set()
        
        # Indices for efficient querying
        self.subject_index: Dict[str, List[Triple]] = {}
        self.predicate_index: Dict[str, List[Triple]] = {}
        self.object_index: Dict[str, List[Triple]] = {}
    
    def add_concept(self, concept: Concept):
        """Add concept to graph"""
        self.concepts[concept.concept_id] = concept
    
    def add_triple(self, triple: Triple):
        """Add triple to graph"""
        self.triples.add(triple)
        
        # Update indices
        if triple.subject not in self.subject_index:
            self.subject_index[triple.subject] = []
        self.subject_index[triple.subject].append(triple)
        
        if triple.predicate not in self.predicate_index:
            self.predicate_index[triple.predicate] = []
        self.predicate_index[triple.predicate].append(triple)
        
        if triple.object not in self.object_index:
            self.object_index[triple.object] = []
        self.object_index[triple.object].append(triple)
    
    def get_concept(self, concept_id: str) -> Optional[Concept]:
        """Get concept by ID"""
        return self.concepts.get(concept_id)
    
    def find_concepts(
        self,
        name: Optional[str] = None,
        concept_type: Optional[ConceptType] = None
    ) -> List[Concept]:
        """Find concepts by criteria"""
        results = list(self.concepts.values())
        
        if name:
            results = [
                c for c in results
                if name.lower() in c.name.lower() or
                any(name.lower() in alias.lower() for alias in c.aliases)
            ]
        
        if concept_type:
            results = [c for c in results if c.concept_type == concept_type]
        
        return results
    
    def query_by_subject(self, subject: str) -> List[Triple]:
        """Get all triples with given subject"""
        return self.subject_index.get(subject, [])
    
    def query_by_predicate(self, predicate: str) -> List[Triple]:
        """Get all triples with given predicate"""
        return self.predicate_index.get(predicate, [])
    
    def query_by_object(self, obj: str) -> List[Triple]:
        """Get all triples with given object"""
        return self.object_index.get(obj, [])
    
    def query(
        self,
        subject: Optional[str] = None,
        predicate: Optional[str] = None,
        obj: Optional[str] = None
    ) -> List[Triple]:
        """Query triples with optional filters"""
        results = list(self.triples)
        
        if subject:
            results = [t for t in results if t.subject == subject]
        
        if predicate:
            results = [t for t in results if t.predicate == predicate]
        
        if obj:
            results = [t for t in results if t.object == obj]
        
        return results
    
    def get_neighbors(
        self,
        concept_id: str,
        max_hops: int = 1
    ) -> Set[str]:
        """Get neighboring concepts within max_hops"""
        neighbors = set()
        current_level = {concept_id}
        
        for _ in range(max_hops):
            next_level = set()
            
            for cid in current_level:
                # Outgoing edges
                for triple in self.query_by_subject(cid):
                    if triple.object in self.concepts:
                        next_level.add(triple.object)
                
                # Incoming edges
                for triple in self.query_by_object(cid):
                    if triple.subject in self.concepts:
                        next_level.add(triple.subject)
            
            neighbors.update(next_level)
            current_level = next_level
        
        neighbors.discard(concept_id)  # Remove self
        return neighbors
    
    def find_path(
        self,
        start: str,
        end: str,
        max_length: int = 5
    ) -> Optional[List[str]]:
        """Find path between concepts (BFS)"""
        if start not in self.concepts or end not in self.concepts:
            return None
        
        if start == end:
            return [start]
        
        visited = set()
        queue = [(start, [start])]
        
        while queue:
            current, path = queue.pop(0)
            
            if len(path) > max_length:
                continue
            
            if current in visited:
                continue
            
            visited.add(current)
            
            # Get neighbors
            for triple in self.query_by_subject(current):
                neighbor = triple.object
                
                if neighbor == end:
                    return path + [neighbor]
                
                if neighbor in self.concepts and neighbor not in visited:
                    queue.append((neighbor, path + [neighbor]))
        
        return None


class Ontology:
    """Ontology management"""
    
    def __init__(self, name: str):
        self.name = name
        self.graph = KnowledgeGraph()
        
        # Ontology metadata
        self.namespaces: Dict[str, str] = {}
        self.schema_version = "1.0"
    
    def define_class(
        self,
        class_name: str,
        parent_class: Optional[str] = None,
        properties: Optional[Dict[str, Any]] = None
    ) -> Concept:
        """Define class in ontology"""
        concept = Concept(
            concept_id=f"class:{class_name}",
            name=class_name,
            concept_type=ConceptType.CLASS,
            properties=properties or {}
        )
        
        if parent_class:
            concept.parent_concepts.append(f"class:{parent_class}")
            
            # Add subclass triple
            self.graph.add_triple(Triple(
                subject=concept.concept_id,
                predicate="subClassOf",
                object=f"class:{parent_class}"
            ))
        
        self.graph.add_concept(concept)
        return concept
    
    def create_instance(
        self,
        instance_name: str,
        class_name: str,
        properties: Optional[Dict[str, Any]] = None
    ) -> Concept:
        """Create instance of class"""
        concept = Concept(
            concept_id=f"instance:{instance_name}",
            name=instance_name,
            concept_type=ConceptType.INSTANCE,
            properties=properties or {},
            parent_concepts=[f"class:{class_name}"]
        )
        
        # Add instanceOf triple
        self.graph.add_triple(Triple(
            subject=concept.concept_id,
            predicate="instanceOf",
            object=f"class:{class_name}"
        ))
        
        self.graph.add_concept(concept)
        return concept
    
    def get_instances(self, class_name: str) -> List[Concept]:
        """Get all instances of class"""
        class_id = f"class:{class_name}"
        triples = self.graph.query_by_predicate("instanceOf")
        
        instance_ids = [
            t.subject for t in triples
            if t.object == class_id
        ]
        
        return [
            self.graph.get_concept(iid)
            for iid in instance_ids
            if self.graph.get_concept(iid)
        ]
    
    def get_subclasses(self, class_name: str) -> List[Concept]:
        """Get all subclasses"""
        class_id = f"class:{class_name}"
        triples = self.graph.query_by_predicate("subClassOf")
        
        subclass_ids = [
            t.subject for t in triples
            if t.object == class_id
        ]
        
        return [
            self.graph.get_concept(cid)
            for cid in subclass_ids
            if self.graph.get_concept(cid)
        ]


class TaxonomyBuilder:
    """Build taxonomic hierarchies"""
    
    def __init__(self):
        self.hierarchies: Dict[str, List[Tuple[str, str]]] = {}
    
    def add_hierarchy(
        self,
        hierarchy_name: str,
        parent: str,
        child: str
    ):
        """Add parent-child relationship"""
        if hierarchy_name not in self.hierarchies:
            self.hierarchies[hierarchy_name] = []
        
        self.hierarchies[hierarchy_name].append((parent, child))
    
    def get_ancestors(
        self,
        hierarchy_name: str,
        concept: str
    ) -> List[str]:
        """Get all ancestors of concept"""
        if hierarchy_name not in self.hierarchies:
            return []
        
        ancestors = []
        current = concept
        
        # Build parent map
        parent_map = {}
        for parent, child in self.hierarchies[hierarchy_name]:
            parent_map[child] = parent
        
        # Traverse up
        while current in parent_map:
            parent = parent_map[current]
            ancestors.append(parent)
            current = parent
        
        return ancestors
    
    def get_descendants(
        self,
        hierarchy_name: str,
        concept: str
    ) -> List[str]:
        """Get all descendants of concept"""
        if hierarchy_name not in self.hierarchies:
            return []
        
        descendants = []
        
        # Build children map
        children_map: Dict[str, List[str]] = {}
        for parent, child in self.hierarchies[hierarchy_name]:
            if parent not in children_map:
                children_map[parent] = []
            children_map[parent].append(child)
        
        # BFS traversal
        queue = children_map.get(concept, [])
        visited = set()
        
        while queue:
            current = queue.pop(0)
            
            if current in visited:
                continue
            
            visited.add(current)
            descendants.append(current)
            
            # Add children
            queue.extend(children_map.get(current, []))
        
        return descendants
    
    def get_level(
        self,
        hierarchy_name: str,
        concept: str
    ) -> int:
        """Get level in hierarchy (0 = root)"""
        ancestors = self.get_ancestors(hierarchy_name, concept)
        return len(ancestors)


class KnowledgeBase:
    """
    Knowledge Base Management
    
    Combines:
    - Knowledge graph
    - Ontology
    - Taxonomy
    """
    
    def __init__(self, name: str = "default"):
        self.name = name
        self.graph = KnowledgeGraph()
        self.ontology = Ontology(name)
        self.taxonomy = TaxonomyBuilder()
        
        # Statistics
        self.stats = {
            'total_concepts': 0,
            'total_triples': 0,
            'total_classes': 0,
            'total_instances': 0
        }
    
    def add_concept(self, concept: Concept):
        """Add concept to knowledge base"""
        self.graph.add_concept(concept)
        self.ontology.graph.add_concept(concept)
        self.stats['total_concepts'] += 1
    
    def add_triple(self, triple: Triple):
        """Add triple to knowledge base"""
        self.graph.add_triple(triple)
        self.ontology.graph.add_triple(triple)
        self.stats['total_triples'] += 1
    
    def define_class(
        self,
        class_name: str,
        parent_class: Optional[str] = None
    ) -> Concept:
        """Define class"""
        concept = self.ontology.define_class(class_name, parent_class)
        self.stats['total_classes'] += 1
        return concept
    
    def create_instance(
        self,
        instance_name: str,
        class_name: str
    ) -> Concept:
        """Create instance"""
        concept = self.ontology.create_instance(instance_name, class_name)
        self.stats['total_instances'] += 1
        return concept
    
    def query(
        self,
        subject: Optional[str] = None,
        predicate: Optional[str] = None,
        obj: Optional[str] = None
    ) -> List[Triple]:
        """Query knowledge base"""
        return self.graph.query(subject, predicate, obj)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get knowledge base statistics"""
        return self.stats.copy()
